"""Automatically select the best resume for a job description."""

import logging

from Services.resume_matcher import (
    ResumeMatchRequest,
    ResumeMatcher,
)

logger = logging.getLogger(__name__)


class ResumeSelector:

    MIN_ACCEPTABLE_SCORE = 30.0

    def __init__(
        self,
        matcher: ResumeMatcher
    ):
        self.matcher = matcher

    def select_best_resume(
        self,
        resumes,
        job_description: str
    ):

        if not resumes:
            raise ValueError(
                "No resumes are available for this candidate."
            )

        if not job_description or not job_description.strip():
            raise ValueError(
                "Job description is empty."
            )

        job_description = job_description.strip()

        results = []
        failed_resumes = []

        for resume in resumes:

            if not resume.resume_text:
                logger.warning(
                    "Skipping resume %s because resume text is empty.",
                    resume.filename
                )
                failed_resumes.append(
                    {
                        "filename": resume.filename,
                        "reason": "Resume text is empty."
                    }
                )
                continue

            resume_text = resume.resume_text.strip()

            if len(resume_text) < 10:
                logger.warning(
                    "Skipping resume %s because extracted text is too short.",
                    resume.filename
                )
                failed_resumes.append(
                    {
                        "filename": resume.filename,
                        "reason": "Extracted resume text is too short."
                    }
                )
                continue

            try:

                request = ResumeMatchRequest(
                    resume_text=resume_text,
                    job_description_text=job_description,
                )

                match_result = self.matcher.match(
                    request
                )

                results.append(
                    {
                        "resume": resume,
                        "match": match_result,
                    }
                )

                logger.info(
                    "Resume matched successfully: %s -> %.2f%%",
                    resume.filename,
                    match_result.overall_match_score
                )

            except Exception as exc:

                logger.exception(
                    "Failed to match resume %s: %s",
                    resume.filename,
                    exc
                )

                failed_resumes.append(
                    {
                        "filename": resume.filename,
                        "reason": str(exc)
                    }
                )

        if not results:

            raise ValueError(
                "No resume could be successfully matched. "
                f"Failed resumes: {failed_resumes}"
            )

        # Highest score first
        results.sort(
            key=lambda item: (
                item["match"].overall_match_score
            ),
            reverse=True,
        )

        best_result = results[0]

        best_score = (
            best_result["match"].overall_match_score
        )

        if best_score >= 50:
            logger.info(
                "Best resume selected: %s -> %.2f%%",
                best_result["resume"].filename,
                best_score
            )

        elif best_score >= self.MIN_ACCEPTABLE_SCORE:
            logger.info(
                "Best available resume selected with moderate score: "
                "%s -> %.2f%%",
                best_result["resume"].filename,
                best_score
            )

        else:
            logger.warning(
                "No strong resume match found. "
                "Best available resume: %s -> %.2f%%",
                best_result["resume"].filename,
                best_score
            )

        return best_result, results