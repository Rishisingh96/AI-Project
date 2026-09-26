"""Job description analysis and NLP preprocessing service."""

import html
import logging
import re
import unicodedata
from typing import Any

from Services.llm import LLMService
from utils.helpers import clean_text
from Services.jd_extractor import extract_jd_metadata


logger = logging.getLogger(__name__)


class JDAnalyzer:
    def __init__(self):
        try:
            self.llm = LLMService()
        except Exception as exc:
            logger.warning(
                "LLM service unavailable: %s",
                exc,
            )
            self.llm = None

    # ---------------------------------------------------------
    # NLP CLEANING
    # ---------------------------------------------------------

    def clean_jd(self, jd_text: str) -> str:
        """
        Clean and normalize raw job description text.

        Handles:
        - HTML entities
        - Unicode normalization
        - Fancy quotes and dashes
        - Bullets
        - Decorative emojis
        - Extra whitespace
        - Control characters
        - Repeated separators
        """

        if not jd_text:
            return ""

        text = str(jd_text)

        # Decode HTML entities
        text = html.unescape(text)

        # Normalize Unicode
        text = unicodedata.normalize("NFKC", text)

        # Normalize common Unicode punctuation
        replacements = {
            "\u2013": "-",
            "\u2014": "-",
            "\u2012": "-",
            "\u2212": "-",
            "\u2018": "'",
            "\u2019": "'",
            "\u201c": '"',
            "\u201d": '"',
            "\u00a0": " ",
            "\u200b": "",
            "\u200c": "",
            "\u200d": "",
            "\ufeff": "",
        }

        for old, new in replacements.items():
            text = text.replace(old, new)

        # Remove control characters
        text = "".join(
            char
            for char in text
            if char in "\n\r\t"
            or unicodedata.category(char)[0] != "C"
        )

        # Replace common bullet symbols with new lines
        text = re.sub(
            r"[•●◦▪▫◆◇►▸➤➢➔→]",
            "\n",
            text,
        )

        # Replace decorative emoji-like symbols
        text = re.sub(
            r"[📍💼🕐📩📧☎️🔹🔸⭐✨🔥]",
            "\n",
            text,
        )

        # Normalize pipe separators
        text = re.sub(
            r"\s*\|\s*",
            " | ",
            text,
        )

        # Normalize repeated hyphens
        text = re.sub(
            r"-{3,}",
            "-",
            text,
        )

        # Normalize spaces/tabs
        text = re.sub(
            r"[ \t]+",
            " ",
            text,
        )

        # Normalize blank lines
        text = re.sub(
            r"\n\s*\n+",
            "\n",
            text,
        )

        # Remove spaces at line boundaries
        lines = []

        for line in text.splitlines():
            line = line.strip()

            if line:
                lines.append(line)

        text = "\n".join(lines)

        return text.strip()

    # ---------------------------------------------------------
    # VALIDATION
    # ---------------------------------------------------------

    def validate_jd(self, jd_text: str) -> dict:
        cleaned = self.clean_jd(jd_text)

        if not cleaned:
            return {
                "valid": False,
                "message": "Job description is empty.",
                "errors": ["Empty content"],
            }

        errors = []

        if len(cleaned) < 50:
            errors.append(
                "Job description must contain at least 50 characters."
            )

        jd_keywords = [
            "requirement",
            "requirements",
            "required",
            "skills",
            "skill",
            "experience",
            "responsibilities",
            "responsibility",
            "position",
            "role",
            "job",
            "job description",
            "hiring",
            "candidate",
            "candidates",
            "qualification",
            "qualifications",
            "knowledge",
            "internship",
            "intern",
            "full-time",
            "full time",
            "fresher",
            "freshers",
            "python",
            "java",
            "javascript",
            "react",
            "developer",
            "engineer",
            "analyst",
            "machine learning",
            "deep learning",
            "artificial intelligence",
            "data science",
            "data analyst",
            "mlops",
            "devops",
        ]

        lower_text = cleaned.lower()

        if not any(
            keyword in lower_text
            for keyword in jd_keywords
        ):
            errors.append(
                "The text does not appear to be a job description."
            )

        return {
            "valid": not errors,
            "message": (
                "Validation passed"
                if not errors
                else "Validation failed"
            ),
            "errors": errors,
            "length": len(cleaned),
        }

    # ---------------------------------------------------------
    # DOMAIN DETECTION
    # ---------------------------------------------------------

    def detect_domain(self, jd_text: str) -> str:
        text = jd_text.lower()

        domain_keywords = {
            "Machine Learning / AI": [
                "machine learning",
                "deep learning",
                "artificial intelligence",
                "pytorch",
                "tensorflow",
                "scikit-learn",
                "ml model",
                "mlops",
            ],
            "Data Science": [
                "data science",
                "data scientist",
                "predictive modeling",
                "statistics",
                "machine learning model",
            ],
            "Data Analytics": [
                "data analyst",
                "data analysis",
                "power bi",
                "tableau",
                "excel",
                "dashboard",
                "business intelligence",
                "bi analyst",
            ],
            "Software Development": [
                "software developer",
                "software engineer",
                "application development",
                "backend developer",
                "frontend developer",
                "full stack developer",
            ],
            "Web Development": [
                "web developer",
                "frontend",
                "backend",
                "full stack",
                "react",
                "node.js",
                "django",
                "fastapi",
            ],
            "DevOps / Cloud": [
                "devops",
                "cloud engineer",
                "aws",
                "azure",
                "gcp",
                "kubernetes",
                "docker",
                "ci/cd",
            ],
            "Database": [
                "database administrator",
                "database engineer",
                "sql developer",
                "mongodb",
                "mysql",
                "postgresql",
            ],
        }

        scores = {}

        for domain, keywords in domain_keywords.items():
            score = sum(
                1
                for keyword in keywords
                if keyword in text
            )
            scores[domain] = score

        best_domain = max(
            scores,
            key=scores.get,
        )

        if scores[best_domain] == 0:
            return "General / Other"

        return best_domain

    # ---------------------------------------------------------
    # JOB TITLE EXTRACTION
    # ---------------------------------------------------------

    def extract_job_title(self, text: str) -> str:
        """
        Extract job title from common JD formats.
        """

        if not text:
            return ""

        # Explicit labels
        label_patterns = [
            r"(?im)^\s*(?:job title|job role|role|position|designation|opening|job position|position title)\s*[:\-]\s*(.+?)\s*$",
        ]

        for pattern in label_patterns:
            match = re.search(pattern, text)

            if match:
                title = match.group(1).strip()

                if 1 <= len(title.split()) <= 12:
                    return title.strip(" .:-|")

        # Sentence patterns
        patterns = [
            r"(?i)\bwe are hiring\s+(?:an?\s+|for\s+the\s+position\s+of\s+)?(.+?)(?=\s+to join\b|\s+who\b|\s+and\b|[.!?\n]|$)",

            r"(?i)\bwe're hiring\s+(?:an?\s+|for\s+the\s+position\s+of\s+)?(.+?)(?=\s+to join\b|\s+who\b|\s+and\b|[.!?\n]|$)",

            r"(?i)\bhiring\s+(?:an?\s+|for\s+the\s+position\s+of\s+)?(.+?)(?=\s+to join\b|\s+who\b|\s+and\b|[.!?\n]|$)",

            r"(?i)\blooking for\s+(?:an?\s+)?(.+?)(?=\s+to join\b|\s+who\b|\s+and\b|[.!?\n]|$)",

            r"(?i)\bseeking\s+(?:an?\s+)?(.+?)(?=\s+to join\b|\s+who\b|\s+and\b|[.!?\n]|$)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text)

            if match:
                title = match.group(1).strip()

                title = re.sub(
                    r"\s+",
                    " ",
                    title,
                )

                title = title.strip(" .:-|")

                if 1 <= len(title.split()) <= 12:
                    return title

        # Check first few lines
        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        title_keywords = (
            "engineer",
            "developer",
            "analyst",
            "scientist",
            "manager",
            "designer",
            "intern",
            "architect",
            "consultant",
            "specialist",
            "administrator",
            "lead",
            "director",
            "executive",
            "associate",
            "recruiter",
        )

        for line in lines[:15]:
            cleaned = re.sub(
                r"^[#*\-\d.)\s]+",
                "",
                line,
            ).strip()

            lower = cleaned.lower()

            if any(
                re.search(
                    rf"\b{re.escape(keyword)}\b",
                    lower,
                )
                for keyword in title_keywords
            ):
                if 1 <= len(cleaned.split()) <= 10:
                    return cleaned

        return ""

    # ---------------------------------------------------------
    # EXPERIENCE EXTRACTION
    # ---------------------------------------------------------

    def extract_experience_range(
        self,
        text: str,
    ) -> tuple[float, float]:

        if not text:
            return 0.0, 0.0

        lower_text = text.lower()

        # Example:
        # 2-4 years
        # 2 to 4 years
        range_pattern = re.search(
            r"\b(\d+(?:\.\d+)?)\s*(?:-|to)\s*(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\b",
            lower_text,
        )

        if range_pattern:
            minimum = float(range_pattern.group(1))
            maximum = float(range_pattern.group(2))

            return minimum, maximum

        # Example:
        # 3+ years
        plus_pattern = re.search(
            r"\b(\d+(?:\.\d+)?)\s*\+\s*(?:years?|yrs?)\b",
            lower_text,
        )

        if plus_pattern:
            minimum = float(
                plus_pattern.group(1)
            )

            return minimum, minimum

        # Example:
        # 2 years
        single_pattern = re.search(
            r"\b(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\b",
            lower_text,
        )

        if single_pattern:
            minimum = float(
                single_pattern.group(1)
            )

            return minimum, minimum

        return 0.0, 0.0

    def extract_required_experience(
        self,
        jd_text: str,
    ) -> float:

        minimum, maximum = (
            self.extract_experience_range(jd_text)
        )

        return maximum or minimum

    # ---------------------------------------------------------
    # LOCATION
    # ---------------------------------------------------------

    def extract_location(
        self,
        text: str,
    ) -> str:

        if not text:
            return "Not specified"

        # Explicit location
        match = re.search(
            r"(?im)\b(?:location|based in|work location|job location)\s*[:\-]?\s*(.+?)(?:\||$)",
            text,
        )

        if match:
            location = match.group(1).strip()

            location = location.split("\n")[0].strip()

            if location:
                return location

        # Remote
        if re.search(
            r"\bremote\b",
            text,
            re.IGNORECASE,
        ):
            return "Remote"

        return "Not specified"

    # ---------------------------------------------------------
    # EMPLOYMENT TYPE
    # ---------------------------------------------------------

    def extract_employment_type(
        self,
        text: str,
    ) -> str:

        employment_types = [
            ("Full-time", r"\bfull[\s-]?time\b"),
            ("Part-time", r"\bpart[\s-]?time\b"),
            ("Contract", r"\bcontract(?:ual)?\b"),
            ("Internship", r"\bintern(?:ship)?\b"),
            ("Freelance", r"\bfreelance\b"),
        ]

        for employment_type, pattern in employment_types:
            if re.search(
                pattern,
                text,
                re.IGNORECASE,
            ):
                return employment_type

        return "Not specified"

    # ---------------------------------------------------------
    # SKILLS
    # ---------------------------------------------------------

    def extract_key_requirements(
        self,
        jd_text: str,
    ) -> list[str]:

        text = self.clean_jd(jd_text).lower()

        keywords = {
            "python": "Python",
            "java": "Java",
            "javascript": "JavaScript",
            "typescript": "TypeScript",
            "sql": "SQL",
            "mongodb": "MongoDB",
            "mysql": "MySQL",
            "postgresql": "PostgreSQL",
            "fastapi": "FastAPI",
            "django": "Django",
            "react": "React",
            "node.js": "Node.js",
            "aws": "AWS",
            "azure": "Azure",
            "gcp": "GCP",
            "docker": "Docker",
            "kubernetes": "Kubernetes",
            "linux": "Linux",
            "git": "Git",
            "machine learning": "Machine Learning",
            "deep learning": "Deep Learning",
            "artificial intelligence": "Artificial Intelligence",
            "tensorflow": "TensorFlow",
            "pytorch": "PyTorch",
            "pandas": "Pandas",
            "numpy": "NumPy",
            "scikit-learn": "Scikit-learn",
            "power bi": "Power BI",
            "tableau": "Tableau",
            "excel": "Excel",
            "nlp": "NLP",
            "rest api": "REST API",
            "graphql": "GraphQL",
            "mlops": "MLOps",
            "devops": "DevOps",
            "onnx": "ONNX",
            "tensorrt": "TensorRT",
            "ci/cd": "CI/CD",
        }

        found = []

        for keyword, label in keywords.items():

            # Word boundary for single-word technologies
            if keyword in {
                "python",
                "java",
                "javascript",
                "typescript",
                "sql",
                "react",
                "git",
                "linux",
                "excel",
                "nlp",
            }:
                pattern = rf"\b{re.escape(keyword)}\b"

                if re.search(pattern, text):
                    found.append(label)

            else:
                if keyword in text:
                    found.append(label)

        return sorted(set(found))

    # ---------------------------------------------------------
    # JOB LEVEL
    # ---------------------------------------------------------

    def get_job_level(
        self,
        jd_text: str,
    ) -> str:

        text = self.clean_jd(jd_text).lower()

        if any(
            re.search(
                rf"\b{re.escape(value)}\b",
                text,
            )
            for value in [
                "senior",
                "lead",
                "principal",
            ]
        ):
            return "Senior"

        minimum, maximum = (
            self.extract_experience_range(text)
        )

        if maximum >= 5:
            return "Senior"

        if minimum >= 2:
            return "Mid-Level"

        if any(
            value in text
            for value in [
                "mid-level",
                "mid level",
                "experienced",
            ]
        ):
            return "Mid-Level"

        return "Junior"

    # ---------------------------------------------------------
    # OPENING EXTRACTION
    # ---------------------------------------------------------

    def extract_job_openings(
        self,
        jd_text: str,
    ) -> list[dict[str, Any]]:

        text = self.clean_jd(jd_text)

        openings = []

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        known_locations = [
            "Indore",
            "Bhopal",
            "Ujjain",
            "Pune",
            "Mumbai",
            "Delhi",
            "Bangalore",
            "Bengaluru",
            "Hyderabad",
            "Chennai",
            "Noida",
            "Gurgaon",
            "Gurugram",
        ]

        for line in lines:

            experience_match = re.search(
                r"\b(\d+(?:\.\d+)?)\s*(?:-|to)\s*(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\b",
                line,
                re.IGNORECASE,
            )

            plus_match = re.search(
                r"\b(\d+(?:\.\d+)?)\s*\+\s*(?:years?|yrs?)\b",
                line,
                re.IGNORECASE,
            )

            if not experience_match and not plus_match:
                continue

            minimum = 0.0
            maximum = 0.0

            if experience_match:
                minimum = float(
                    experience_match.group(1)
                )
                maximum = float(
                    experience_match.group(2)
                )

            elif plus_match:
                minimum = float(
                    plus_match.group(1)
                )
                maximum = minimum

            # Extract title before experience
            title_part = re.split(
                r"\s*[-|]\s*",
                line,
                maxsplit=1,
            )[0].strip()

            title_part = re.sub(
                r"^[#*\-\d.)\s]+",
                "",
                title_part,
            ).strip()

            # If title is just generic experience text,
            # don't treat it as a real opening.
            generic_experience = re.fullmatch(
                r"(?:minimum\s+)?\d+(?:\.\d+)?\s*(?:\+|to|-)?\s*\d*(?:\.\d+)?\s*(?:years?|yrs?)\s*(?:of\s+)?experience.*",
                title_part,
                re.IGNORECASE,
            )

            if generic_experience:
                continue

            location = "Not specified"

            if re.search(
                r"\bremote\b",
                line,
                re.IGNORECASE,
            ):
                location = "Remote"

            else:
                for city in known_locations:
                    if re.search(
                        rf"\b{re.escape(city)}\b",
                        line,
                        re.IGNORECASE,
                    ):
                        location = city
                        break

            employment_type = (
                self.extract_employment_type(line)
            )

            openings.append(
                {
                    "job_title": title_part,
                    "minimum_experience": minimum,
                    "maximum_experience": maximum,
                    "location": location,
                    "employment_type": employment_type,
                    "skills": self.extract_key_requirements(
                        line
                    ),
                }
            )

        return openings

    # ---------------------------------------------------------
    # MAIN ANALYSIS
    # ---------------------------------------------------------

    def analyze(
        self,
        jd_text: str,
        company_name: str | None = None,
        job_title: str | None = None,
    ) -> dict:

        cleaned = self.clean_jd(jd_text)

        validation = self.validate_jd(cleaned)

        if not validation["valid"]:
            return {
                "status": "error",
                "message": validation["message"],
                "errors": validation["errors"],
            }

        # -----------------------------------------------------
        # METADATA
        # -----------------------------------------------------

        metadata = extract_jd_metadata(
            jd_text=cleaned,
            company_name=company_name,
            job_title=job_title,
        )

        extracted_company = metadata.get(
            "company_name"
        )

        extracted_job_title = metadata.get(
            "job_title"
        )

        hr_email = metadata.get(
            "hr_email"
        )

        # -----------------------------------------------------
        # BASIC ANALYSIS
        # -----------------------------------------------------

        openings = self.extract_job_openings(
            cleaned
        )

        domain = self.detect_domain(
            cleaned
        )

        minimum_experience, maximum_experience = (
            self.extract_experience_range(
                cleaned
            )
        )

        requirements = (
            self.extract_key_requirements(
                cleaned
            )
        )

        # Metadata title first
        final_job_title = (
            extracted_job_title
            or self.extract_job_title(cleaned)
            or ""
        )

        location = self.extract_location(
            cleaned
        )

        employment_type = (
            self.extract_employment_type(
                cleaned
            )
        )

        job_level = self.get_job_level(
            cleaned
        )

        # -----------------------------------------------------
        # LLM ANALYSIS
        # -----------------------------------------------------

        if self.llm:
            try:
                analysis_result = (
                    self.llm.analyze_job_description(
                        cleaned
                    )
                )

                skills_result = (
                    self.llm.extract_skills_from_jd(
                        cleaned
                    )
                )

                if not analysis_result.get("error"):

                    return {
                        "status": "success",

                        # Metadata
                        "company_name": extracted_company,
                        "job_title": final_job_title,
                        "hr_email": hr_email,

                        # JD
                        "cleaned_jd": cleaned,
                        "domain": domain,

                        # LLM
                        "job_analysis": (
                            analysis_result.get(
                                "raw_analysis",
                                "",
                            )
                        ),

                        "skills_extracted": (
                            skills_result.get(
                                "skills",
                                "",
                            )
                        ),

                        # NLP
                        "key_requirements": requirements,
                        "job_level": job_level,

                        "required_experience": (
                            maximum_experience
                            or minimum_experience
                        ),

                        "minimum_experience": (
                            minimum_experience
                        ),

                        "maximum_experience": (
                            maximum_experience
                        ),

                        "location": location,
                        "employment_type": (
                            employment_type
                        ),

                        # Openings
                        "job_openings": openings,
                        "opening_count": len(openings),

                        # Stats
                        "jd_length": len(cleaned),

                        "processing_status":
                            "NLP + LLM analysis completed",
                    }

            except Exception as exc:
                logger.warning(
                    "LLM JD analysis failed: %s",
                    exc,
                )

        # -----------------------------------------------------
        # FALLBACK
        # -----------------------------------------------------

        return {
            "status": "success",

            # Metadata
            "company_name": extracted_company,
            "job_title": final_job_title,
            "hr_email": hr_email,

            # JD
            "cleaned_jd": cleaned,
            "domain": domain,

            # Fallback analysis
            "job_analysis": (
                f"Job description contains "
                f"{len(cleaned)} characters."
            ),

            "skills_extracted": (
                ", ".join(requirements)
            ),

            # NLP
            "key_requirements": requirements,
            "job_level": job_level,

            "required_experience": (
                maximum_experience
                or minimum_experience
            ),

            "minimum_experience": (
                minimum_experience
            ),

            "maximum_experience": (
                maximum_experience
            ),

            "location": location,
            "employment_type": employment_type,

            # Openings
            "job_openings": openings,
            "opening_count": len(openings),

            # Stats
            "jd_length": len(cleaned),

            "processing_status":
                "NLP analysis completed",
        }