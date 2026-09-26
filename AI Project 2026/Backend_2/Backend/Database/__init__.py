"""MongoDB document and repository layer."""

from .schemas import CandidateDocument, CandidateInput

__all__ = ["CandidateDocument", "CandidateInput", "CandidateRepository"]


def __getattr__(name: str):
	if name == "CandidateRepository":
		from .candidate_repository import CandidateRepository

		return CandidateRepository
	raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
