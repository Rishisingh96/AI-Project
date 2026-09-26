"""Candidate profile APIs."""

from fastapi import (
    APIRouter,
    Form,
    HTTPException,
)

from Database.schemas import CandidateInput


router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)


@router.post(
    "",
    status_code=201
)
async def create_profile(
    candidate: CandidateInput
):

    repository = router.candidate_repository

    existing = repository.get_by_email(
        candidate.email
    )

    if existing:

        raise HTTPException(
            status_code=409,
            detail="Candidate with this email already exists."
        )

    candidate = repository.create(
        candidate,
        []
    )

    # return candidate
    return {
    "candidate_id": candidate.candidate_id,
    "name": candidate.name,
    "email": candidate.email,
    "phone": candidate.phone,
    "address": candidate.address,
    "profile_summary": candidate.profile_summary,
    "skills": candidate.skills,
    "experience_years": candidate.experience_years,
    "experience": candidate.experience,
    "current_company": candidate.current_company,
    "current_position": candidate.current_position,
    "achievements": candidate.achievements,
    "education": candidate.education,
    "resumes": candidate.resumes,
    "selected_resume_id": candidate.selected_resume_id,
    "created_at": candidate.created_at,
    "updated_at": candidate.updated_at,
}

@router.get(
    "/{candidate_id}"
)
async def get_profile(
    candidate_id: str
):

    candidate = (
        router.candidate_repository
        .get_by_id(candidate_id)
    )

    if candidate is None:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    return candidate


@router.put(
    "/{candidate_id}"
)
async def update_profile(
    candidate_id: str,
    candidate: CandidateInput
):

    repository = router.candidate_repository

    updated = repository.update(
        candidate_id,
        candidate
    )

    if not updated:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    return {
        "status": "success",
        "candidate_id": candidate_id
    }


@router.delete(
    "/{candidate_id}"
)
async def delete_profile(
    candidate_id: str
):

    deleted = (
        router.candidate_repository
        .delete(candidate_id)
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    return {
        "status": "success",
        "candidate_id": candidate_id
    }