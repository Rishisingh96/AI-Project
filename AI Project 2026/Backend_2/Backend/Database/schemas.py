"""Pydantic schemas for candidate and resume data."""

from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class ResumeDocument(BaseModel):
    """Resume stored inside a candidate document."""

    resume_id: str
    filename: str
    file_type: str
    file_path: Optional[str] = None

    resume_text: str = ""
    skills: list[str] = Field(default_factory=list)
    experience_years: Optional[int] = None

    match_score: Optional[float] = None

    uploaded_at: datetime = Field(default_factory=utc_now)

    model_config = ConfigDict(extra="ignore")


class CandidateInput(BaseModel):
    """Candidate profile data."""

    name: str = Field(min_length=1)
    email: EmailStr

    phone: Optional[str] = None
    address: Optional[str] = None
    profile_summary: Optional[str] = None

    skills: list[str] = Field(default_factory=list)

    experience_years: Optional[int] = Field(
        default=None,
        ge=0
    )

    experience: list[dict[str, str]] = Field(
        default_factory=list
    )

    current_company: Optional[str] = None
    current_position: Optional[str] = None

    achievements: list[str] = Field(
        default_factory=list
    )

    education: list[dict[str, str]] = Field(
        default_factory=list
    )


class CandidateDocument(CandidateInput):
    """Candidate document stored in MongoDB."""

    candidate_id: str

    resumes: list[ResumeDocument] = Field(
        default_factory=list
    )

    selected_resume_id: Optional[str] = None

    created_at: datetime = Field(
        default_factory=utc_now
    )

    updated_at: datetime = Field(
        default_factory=utc_now
    )

    model_config = ConfigDict(
        extra="ignore"
    )

    def to_mongo(self) -> dict[str, Any]:
        """Convert model to MongoDB-safe dictionary."""
        return self.model_dump(mode="python")

    @classmethod
    def from_mongo(
        cls,
        document: dict[str, Any]
    ) -> "CandidateDocument":

        values = dict(document)

        values.pop("_id", None)

        return cls.model_validate(values)