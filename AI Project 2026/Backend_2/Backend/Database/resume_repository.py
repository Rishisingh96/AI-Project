"""Resume related MongoDB operations."""

from datetime import datetime, timezone
from typing import Any

from .candidate_repository import CandidateRepository


class ResumeRepository:

    def __init__(
        self,
        candidate_repository: CandidateRepository
    ):
        self.candidate_repository = candidate_repository

    def add_resume(
        self,
        candidate_id: str,
        resume: Any
    ) -> bool:

        return self.candidate_repository.add_resume(
            candidate_id,
            resume
        )

    def delete_resume(
        self,
        candidate_id: str,
        resume_id: str
    ) -> bool:

        return self.candidate_repository.remove_resume(
            candidate_id,
            resume_id
        )

    def select_resume(
        self,
        candidate_id: str,
        resume_id: str
    ) -> bool:

        return self.candidate_repository.select_resume(
            candidate_id,
            resume_id
        )