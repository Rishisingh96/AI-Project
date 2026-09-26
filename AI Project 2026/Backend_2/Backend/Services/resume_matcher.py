"""Resume matching service."""

import logging
import re
from typing import List

from pydantic import BaseModel, Field
from rapidfuzz import fuzz
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


logger = logging.getLogger(__name__)


TECH_SKILLS = [
    "python",
    "java",
    "javascript",
    "typescript",
    "react",
    "angular",
    "vue",
    "node.js",
    "nodejs",
    "django",
    "flask",
    "fastapi",
    "spring",
    "aws",
    "azure",
    "gcp",
    "docker",
    "kubernetes",
    "git",
    "sql",
    "mongodb",
    "postgresql",
    "postgres",
    "mysql",
    "html",
    "css",
    "rest api",
    "rest",
    "graphql",
    "jenkins",
    "devops",
    "linux",
    "machine learning",
    "artificial intelligence",
    "ai",
    "ml",
    "deep learning",
    "tensorflow",
    "pytorch",
    "pandas",
    "numpy",
    "scikit-learn",
    "sklearn",
    "nlp",
    "power bi",
    "tableau",
    "excel",
    "data analysis",
    "data science",
    "statistics",
    "communication",
    "leadership",
    "teamwork",
    "problem solving",
    "testing",
    "debugging",
    "code review",
]


class ResumeMatchRequest(BaseModel):

    resume_text: str = Field(
        min_length=10
    )

    job_description_text: str = Field(
        min_length=10
    )


class SkillMatch(BaseModel):

    skill: str

    found_in_resume: bool

    confidence_score: float


class ResumeMatchResponse(BaseModel):

    overall_match_score: float

    fuzzy_match_score: float

    semantic_match_score: float

    skill_match_score: float

    experience_match_score: float

    matched_skills: List[SkillMatch]

    missing_skills: List[str]

    summary: str


class ResumeMatcher:

    def __init__(self):

        try:

            self.model = SentenceTransformer(
                "all-MiniLM-L6-v2"
            )

            logger.info(
                "Resume embedding model loaded."
            )

        except Exception as exc:

            logger.error(
                "Failed to load embedding model: %s",
                exc
            )

            self.model = None

    def extract_keywords(
        self,
        text: str
    ) -> List[str]:

        if not text:
            return []

        text_lower = text.lower()

        found = []

        for skill in TECH_SKILLS:

            if skill in text_lower:

                found.append(skill)

        return found

    def calculate_fuzzy_score(
        self,
        resume_text: str,
        jd_text: str
    ) -> float:

        if not resume_text or not jd_text:
            return 0.0

        try:

            score = fuzz.token_set_ratio(
                resume_text.lower(),
                jd_text.lower()
            )

            return float(
                max(
                    0.0,
                    min(100.0, score)
                )
            )

        except Exception as exc:

            logger.error(
                "Fuzzy matching failed: %s",
                exc
            )

            return 0.0

    def calculate_semantic_score(
        self,
        resume_text: str,
        jd_text: str
    ) -> float:

        if not resume_text or not jd_text:
            return 0.0

        if self.model is None:
            return 0.0

        try:

            resume_embedding = self.model.encode(
                [resume_text],
                convert_to_numpy=True
            )

            jd_embedding = self.model.encode(
                [jd_text],
                convert_to_numpy=True
            )

            similarity = cosine_similarity(
                resume_embedding,
                jd_embedding
            )[0][0]

            similarity = max(
                0.0,
                min(
                    1.0,
                    float(similarity)
                )
            )

            return similarity * 100.0

        except Exception as exc:

            logger.error(
                "Semantic matching failed: %s",
                exc
            )

            return 0.0

    def extract_experience_years(
        self,
        text: str
    ) -> float:

        if not text:
            return 0.0

        patterns = [
            r"(\d+(?:\.\d+)?)\+?\s*years?",
            r"(\d+(?:\.\d+)?)\+?\s*yrs?",
        ]

        values = []

        for pattern in patterns:

            matches = re.findall(
                pattern,
                text.lower()
            )

            for match in matches:

                try:

                    values.append(
                        float(match)
                    )

                except ValueError:

                    pass

        if not values:
            return 0.0

        return max(values)

    def calculate_experience_score(
        self,
        resume_text: str,
        jd_text: str
    ) -> float:

        resume_years = (
            self.extract_experience_years(
                resume_text
            )
        )

        jd_years = (
            self.extract_experience_years(
                jd_text
            )
        )

        # If JD does not specify experience,
        # do not penalize the candidate.
        if jd_years <= 0:
            return 100.0

        # Candidate meets or exceeds requirement.
        if resume_years >= jd_years:
            return 100.0

        # No experience found.
        if resume_years <= 0:
            return 0.0

        score = (
            resume_years /
            jd_years
        ) * 100.0

        return min(
            100.0,
            max(
                0.0,
                score
            )
        )

    def match_skills(
        self,
        resume_text: str,
        jd_text: str
    ):

        resume_skills = set(
            self.extract_keywords(
                resume_text
            )
        )

        jd_skills = set(
            self.extract_keywords(
                jd_text
            )
        )

        matched = []

        missing = []

        for skill in sorted(jd_skills):

            if skill in resume_skills:

                matched.append(
                    SkillMatch(
                        skill=skill,
                        found_in_resume=True,
                        confidence_score=1.0,
                    )
                )

                continue

            best_score = 0.0

            for resume_skill in resume_skills:

                score = (
                    fuzz.ratio(
                        skill,
                        resume_skill
                    ) / 100.0
                )

                best_score = max(
                    best_score,
                    score
                )

            if best_score >= 0.75:

                matched.append(
                    SkillMatch(
                        skill=skill,
                        found_in_resume=True,
                        confidence_score=round(
                            best_score,
                            2
                        ),
                    )
                )

            else:

                missing.append(
                    skill
                )

        return matched, missing

    def match(
        self,
        request: ResumeMatchRequest
    ) -> ResumeMatchResponse:

        resume_text = (
            request.resume_text.strip()
        )

        jd_text = (
            request.job_description_text.strip()
        )

        if len(resume_text) < 10:

            raise ValueError(
                "Resume text is too short for matching."
            )

        if len(jd_text) < 10:

            raise ValueError(
                "Job description is too short for matching."
            )

        # ---------------------------------
        # Fuzzy matching
        # ---------------------------------

        fuzzy_score = (
            self.calculate_fuzzy_score(
                resume_text,
                jd_text
            )
        )

        # ---------------------------------
        # Semantic matching
        # ---------------------------------

        semantic_score = (
            self.calculate_semantic_score(
                resume_text,
                jd_text
            )
        )

        # ---------------------------------
        # Skill matching
        # ---------------------------------

        matched_skills, missing_skills = (
            self.match_skills(
                resume_text,
                jd_text
            )
        )

        total_skills = (
            len(matched_skills)
            + len(missing_skills)
        )

        if total_skills > 0:

            skill_score = (
                len(matched_skills)
                / total_skills
            ) * 100.0

        else:

            # If JD does not contain any
            # recognized technical skills,
            # do not give an artificial zero.
            skill_score = 100.0

        # ---------------------------------
        # Experience matching
        # ---------------------------------

        experience_score = (
            self.calculate_experience_score(
                resume_text,
                jd_text
            )
        )

        # ---------------------------------
        # Overall score
        # ---------------------------------

        overall_score = (
            semantic_score * 0.40
            + skill_score * 0.30
            + experience_score * 0.15
            + fuzzy_score * 0.15
        )

        overall_score = min(
            100.0,
            max(
                0.0,
                overall_score
            )
        )

        overall_score = round(
            overall_score,
            2
        )

        # ---------------------------------
        # Match summary
        # ---------------------------------

        if overall_score >= 80:

            summary = (
                f"Excellent match "
                f"({overall_score:.1f}%). "
                f"Strong alignment with the "
                f"job requirements."
            )

        elif overall_score >= 65:

            summary = (
                f"Good match "
                f"({overall_score:.1f}%). "
                f"Some requirements may be missing."
            )

        elif overall_score >= 50:

            summary = (
                f"Moderate match "
                f"({overall_score:.1f}%). "
                f"The candidate has some relevant "
                f"skills or experience."
            )

        elif overall_score >= 30:

            summary = (
                f"Low-to-moderate match "
                f"({overall_score:.1f}%). "
                f"The resume has some relevant "
                f"alignment but several requirements "
                f"may be missing."
            )

        else:

            summary = (
                f"Low match "
                f"({overall_score:.1f}%). "
                f"Several important requirements "
                f"are missing."
            )

        logger.info(
            "Resume matching completed: %.2f%%",
            overall_score
        )

        return ResumeMatchResponse(

            overall_match_score=overall_score,

            fuzzy_match_score=round(
                fuzzy_score,
                2
            ),

            semantic_match_score=round(
                semantic_score,
                2
            ),

            skill_match_score=round(
                skill_score,
                2
            ),

            experience_match_score=round(
                experience_score,
                2
            ),

            matched_skills=matched_skills,

            missing_skills=missing_skills,

            summary=summary,
        )