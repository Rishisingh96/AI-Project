"""Resume management APIs."""

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile,
)

from Database.schemas import ResumeDocument
from Services.resume_parser import ResumeParser

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone


router = APIRouter(
    prefix="/profile",
    tags=["Resumes"]
)

resume_parser = ResumeParser()


@router.post(
    "/{candidate_id}/resumes",
    status_code=201
)
async def upload_resume(
    candidate_id: str,
    resume: UploadFile = File(...)
):

    repository = (
        router.candidate_repository
    )

    candidate = repository.get_by_id(
        candidate_id
    )

    if candidate is None:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    if not resume.filename:

        raise HTTPException(
            status_code=400,
            detail="Resume filename is required."
        )

    if not resume_parser.validate_file(
        resume.filename
    ):

        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    upload_dir = Path(
        "uploads/resumes"
    )

    upload_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    extension = Path(
        resume.filename
    ).suffix.lower()

    resume_id = (
        f"resume_{uuid4().hex[:12]}"
    )

    file_path = (
        upload_dir /
        f"{resume_id}{extension}"
    )

    content = await resume.read()

    if not content:

        raise HTTPException(
            status_code=400,
            detail="Uploaded resume is empty."
        )

    with open(
        file_path,
        "wb"
    ) as file:

        file.write(content)

    try:

        text = resume_parser.extract_text(
            str(file_path)
        )

    except Exception as exc:

        file_path.unlink(
            missing_ok=True
        )

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    resume_document = ResumeDocument(
        resume_id=resume_id,
        filename=resume.filename,
        file_type=extension.replace(
            ".",
            ""
        ),
        file_path=str(file_path),
        resume_text=text,
        uploaded_at=datetime.now(
            timezone.utc
        ),
    )

    repository.add_resume(
        candidate_id,
        resume_document
    )

    return {
        "status": "success",
        "resume": resume_document
    }


@router.get(
    "/{candidate_id}/resumes"
)
async def list_resumes(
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

    return {
        "candidate_id": candidate_id,
        "count": len(candidate.resumes),
        "resumes": candidate.resumes
    }


@router.delete(
    "/{candidate_id}/resumes/{resume_id}"
)
async def delete_resume(
    candidate_id: str,
    resume_id: str
):

    repository = (
        router.candidate_repository
    )

    candidate = repository.get_by_id(
        candidate_id
    )

    if candidate is None:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    resume = next(
        (
            item
            for item in candidate.resumes
            if item.resume_id == resume_id
        ),
        None
    )

    if resume is None:

        raise HTTPException(
            status_code=404,
            detail="Resume not found."
        )

    deleted = repository.remove_resume(
        candidate_id,
        resume_id
    )

    if not deleted:

        raise HTTPException(
            status_code=500,
            detail="Could not remove resume."
        )

    if resume.file_path:

        Path(
            resume.file_path
        ).unlink(
            missing_ok=True
        )

    return {
        "status": "success",
        "resume_id": resume_id
    }