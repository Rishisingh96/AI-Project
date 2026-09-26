"""Application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config import (
    APP_NAME,
    APP_VERSION,
    MONGODB_DATABASE,
    MONGODB_URI,
)

from Database.connection import MongoDBConnection
from Database.candidate_repository import CandidateRepository

from Services.resume_matcher import ResumeMatcher
from Services.jd_analyzer import JDAnalyzer

from API.candidate_routes import router as candidate_router
from API.resume_routes import router as resume_router
from API.job_routes import router as job_router
from API.auth_routes import router as auth_router


logging.basicConfig(
    level=logging.INFO
)

logger = logging.getLogger(
    __name__
)


@asynccontextmanager
async def lifespan(
    app: FastAPI
):

    mongo = MongoDBConnection(
        MONGODB_URI,
        MONGODB_DATABASE
    )

    try:

        mongo.connect()

        app.state.mongo = mongo

        candidate_repository = (
            CandidateRepository(
                mongo.collection(
                    "candidates"
                )
            )
        )

        candidate_repository.ensure_indexes()

        app.state.candidate_repository = (
            candidate_repository
        )

        logger.info(
            "MongoDB connected successfully."
        )

        yield

    finally:

        mongo.close()

        logger.info(
            "MongoDB connection closed."
        )


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "AI-powered Resume and Job Matching API"
    ),
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


resume_matcher = ResumeMatcher()

jd_analyzer = JDAnalyzer()


candidate_router.candidate_repository = None
resume_router.candidate_repository = None
job_router.candidate_repository = None

job_router.jd_analyzer = jd_analyzer
job_router.resume_matcher = resume_matcher


@app.get(
    "/health"
)
async def health():

    return {
        "status": "healthy",
        "app_name": APP_NAME,
        "version": APP_VERSION,
    }


@app.get(
    "/"
)
async def root():

    return {
        "message":
            "AI Resume and Job Matching API",
        "version":
            APP_VERSION,
        "docs":
            "/docs",
    }


@app.get(
    "/info"
)
async def info():

    return {
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "features": [
            "Candidate profile",
            "PDF resume upload",
            "DOCX resume upload",
            "Multiple resumes",
            "Automatic resume text extraction",
            "Job description analysis",
            "Resume matching",
            "Automatic best resume selection",
        ],
    }


@app.get(
    "/candidates"
)
async def list_candidates(
    limit: int = 100
):

    if limit < 1 or limit > 1000:

        raise HTTPException(
            status_code=400,
            detail=(
                "limit must be between "
                "1 and 1000"
            )
        )

    repository = (
        app.state.candidate_repository
    )

    candidates = repository.list_all(
        limit
    )

    return {
        "count": len(candidates),
        "candidates": candidates,
    }


app.include_router(
    candidate_router
)

app.include_router(
    resume_router
)

app.include_router(
    job_router
)

app.include_router(auth_router)


@app.middleware(
    "http"
)
async def inject_dependencies(
    request,
    call_next
):

    candidate_repository = getattr(
        app.state,
        "candidate_repository",
        None
    )

    candidate_router.candidate_repository = (
        candidate_repository
    )

    resume_router.candidate_repository = (
        candidate_repository
    )

    job_router.candidate_repository = (
        candidate_repository
    )

    response = await call_next(
        request
    )

    return response


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
    )