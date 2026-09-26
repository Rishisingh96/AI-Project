"""Resume parsing service for PDF and DOCX files."""

import logging
from pathlib import Path

from docx import Document
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class ResumeParser:

    ALLOWED_EXTENSIONS = {
        ".pdf",
        ".docx",
    }

    def validate_file(
        self,
        filename: str
    ) -> bool:

        if not filename:
            return False

        extension = Path(
            filename
        ).suffix.lower()

        return extension in self.ALLOWED_EXTENSIONS

    def extract_text(
        self,
        file_path: str
    ) -> str:

        path = Path(file_path)

        if not path.exists():

            raise FileNotFoundError(
                f"Resume file not found: {file_path}"
            )

        extension = path.suffix.lower()

        if extension == ".pdf":

            return self._extract_pdf_text(
                path
            )

        if extension == ".docx":

            return self._extract_docx_text(
                path
            )

        raise ValueError(
            "Only PDF and DOCX files are supported."
        )

    def _extract_pdf_text(
        self,
        path: Path
    ) -> str:

        text_parts = []

        try:

            reader = PdfReader(
                str(path)
            )

            for page in reader.pages:

                page_text = (
                    page.extract_text()
                    or ""
                )

                if page_text.strip():

                    text_parts.append(
                        page_text.strip()
                    )

        except Exception as exc:

            logger.warning(
                "Normal PDF extraction failed: %s",
                exc
            )

        text = "\n".join(
            text_parts
        ).strip()

        # Normal PDF extraction worked.
        if text:

            logger.info(
                "PDF text extracted successfully: %s",
                path.name
            )

            return self._clean_text(
                text
            )

        # ------------------------------------------------
        # OCR FALLBACK
        # ------------------------------------------------

        logger.info(
            "No selectable text found in %s. "
            "Trying OCR.",
            path.name
        )

        try:

            return self._extract_pdf_with_ocr(
                path
            )

        except Exception as exc:

            logger.exception(
                "OCR extraction failed for %s",
                path.name
            )

            raise ValueError(
                "Could not extract text from the PDF. "
                "The PDF may be corrupted or unreadable."
            ) from exc

    def _extract_pdf_with_ocr(
        self,
        path: Path
    ) -> str:

        import io

        import fitz

        import pytesseract

        from PIL import Image

        document = fitz.open(
            str(path)
        )

        text_parts = []

        try:

            for page in document:

                pixmap = page.get_pixmap(
                    matrix=fitz.Matrix(
                        2,
                        2
                    )
                )

                image_bytes = (
                    pixmap.tobytes(
                        "png"
                    )
                )

                image = Image.open(
                    io.BytesIO(
                        image_bytes
                    )
                )

                page_text = (
                    pytesseract.image_to_string(
                        image
                    )
                )

                if page_text.strip():

                    text_parts.append(
                        page_text.strip()
                    )

        finally:

            document.close()

        text = "\n".join(
            text_parts
        ).strip()

        if not text:

            raise ValueError(
                "OCR could not extract any text "
                "from the PDF."
            )

        logger.info(
            "OCR extracted text successfully: "
            "%s characters from %s",
            len(text),
            path.name
        )

        return self._clean_text(
            text
        )

    def _extract_docx_text(
        self,
        path: Path
    ) -> str:

        try:

            document = Document(
                str(path)
            )

            paragraphs = []

            for paragraph in document.paragraphs:

                text = paragraph.text.strip()

                if text:

                    paragraphs.append(
                        text
                    )

            # Also extract table content.
            for table in document.tables:

                for row in table.rows:

                    row_text = []

                    for cell in row.cells:

                        cell_text = (
                            cell.text.strip()
                        )

                        if cell_text:

                            row_text.append(
                                cell_text
                            )

                    if row_text:

                        paragraphs.append(
                            " ".join(
                                row_text
                            )
                        )

            text = "\n".join(
                paragraphs
            ).strip()

            if not text:

                raise ValueError(
                    "No text could be extracted "
                    "from the DOCX file."
                )

            logger.info(
                "DOCX text extracted successfully: "
                "%s characters from %s",
                len(text),
                path.name
            )

            return self._clean_text(
                text
            )

        except ValueError:

            raise

        except Exception as exc:

            logger.exception(
                "DOCX extraction failed: %s",
                path.name
            )

            raise ValueError(
                "Could not extract text from the DOCX file."
            ) from exc

    def _clean_text(
        self,
        text: str
    ) -> str:

        lines = []

        for line in text.splitlines():

            line = line.strip()

            if line:

                lines.append(
                    line
                )

        return "\n".join(
            lines
        ).strip()