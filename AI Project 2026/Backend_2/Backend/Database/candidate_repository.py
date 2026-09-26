"""MongoDB repository for candidate profiles."""

from datetime import datetime, timezone
from typing import Any, Optional, Protocol
from uuid import uuid4

from .schemas import (
    CandidateDocument,
    CandidateInput,
    ResumeDocument,
)


class CandidateCollection(Protocol):

    def create_index(
        self,
        keys: Any,
        **kwargs: Any
    ) -> Any:
        ...

    def insert_one(
        self,
        document: dict[str, Any]
    ) -> Any:
        ...

    def find_one(
        self,
        filter: dict[str, Any]
    ) -> Optional[dict[str, Any]]:
        ...

    def find(
        self,
        filter: dict[str, Any]
    ) -> Any:
        ...

    def update_one(
        self,
        filter: dict[str, Any],
        update: dict[str, Any]
    ) -> Any:
        ...

    def delete_one(
        self,
        filter: dict[str, Any]
    ) -> Any:
        ...


class CandidateRepository:

    def __init__(
        self,
        collection: CandidateCollection
    ):
        self.collection = collection

    def ensure_indexes(self) -> None:

        self.collection.create_index(
            "email",
            unique=True
        )

        self.collection.create_index(
            "candidate_id",
            unique=True
        )

    def create(
        self,
        candidate_input: CandidateInput,
        resumes: Optional[list[ResumeDocument]] = None
    ) -> CandidateDocument:

        now = datetime.now(timezone.utc)

        candidate = CandidateDocument(
            candidate_id=f"cand_{uuid4().hex[:12]}",
            **candidate_input.model_dump(),
            resumes=resumes or [],
            created_at=now,
            updated_at=now,
        )

        self.collection.insert_one(
            candidate.to_mongo()
        )

        return candidate

    def get_by_id(
        self,
        candidate_id: str
    ) -> Optional[CandidateDocument]:

        document = self.collection.find_one(
            {
                "candidate_id": candidate_id
            }
        )

        if not document:
            return None

        return CandidateDocument.from_mongo(
            document
        )

    def get_by_email(
        self,
        email: str
    ) -> Optional[CandidateDocument]:

        document = self.collection.find_one(
            {
                "email": email
            }
        )

        if not document:
            return None

        return CandidateDocument.from_mongo(
            document
        )

    def list_all(
        self,
        limit: int = 100
    ) -> list[CandidateDocument]:

        if limit < 1:
            raise ValueError(
                "limit must be greater than zero"
            )

        documents = (
            self.collection
            .find({})
            .limit(limit)
        )

        return [
            CandidateDocument.from_mongo(
                document
            )
            for document in documents
        ]

    def update(
        self,
        candidate_id: str,
        candidate_input: CandidateInput
    ) -> bool:

        update_data = candidate_input.model_dump()

        update_data["updated_at"] = (
            datetime.now(timezone.utc)
        )

        result = self.collection.update_one(
            {
                "candidate_id": candidate_id
            },
            {
                "$set": update_data
            }
        )

        return result.matched_count == 1

    def delete(
        self,
        candidate_id: str
    ) -> bool:

        result = self.collection.delete_one(
            {
                "candidate_id": candidate_id
            }
        )

        return result.deleted_count == 1

    def add_resume(
        self,
        candidate_id: str,
        resume: ResumeDocument
    ) -> bool:

        result = self.collection.update_one(
            {
                "candidate_id": candidate_id
            },
            {
                "$push": {
                    "resumes": resume.model_dump(
                        mode="python"
                    )
                },
                "$set": {
                    "updated_at": datetime.now(
                        timezone.utc
                    )
                }
            }
        )

        return result.matched_count == 1

    def remove_resume(
        self,
        candidate_id: str,
        resume_id: str
    ) -> bool:

        result = self.collection.update_one(
            {
                "candidate_id": candidate_id
            },
            {
                "$pull": {
                    "resumes": {
                        "resume_id": resume_id
                    }
                },
                "$set": {
                    "updated_at": datetime.now(
                        timezone.utc
                    )
                }
            }
        )

        return result.matched_count == 1

    def select_resume(
        self,
        candidate_id: str,
        resume_id: str
    ) -> bool:

        result = self.collection.update_one(
            {
                "candidate_id": candidate_id
            },
            {
                "$set": {
                    "selected_resume_id": resume_id,
                    "updated_at": datetime.now(
                        timezone.utc
                    )
                }
            }
        )

        return result.matched_count == 1