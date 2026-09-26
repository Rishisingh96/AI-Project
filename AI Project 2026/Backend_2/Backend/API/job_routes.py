"""
Job description, resume matching,
cold email generation and email sending APIs.
"""

from fastapi import (
    APIRouter,
    HTTPException,
)

from pydantic import BaseModel, EmailStr

from Services.resume_selector import (
    ResumeSelector,
)

from Services.jd_extractor import (
    extract_jd_metadata,
)

from Services.llm import (
    LLMService,
)

from Services.email_service import (
    EmailService,
)


router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


# =========================================================
# REQUEST MODELS
# =========================================================


class JobRequest(BaseModel):

    company_name: str | None = None

    job_title: str | None = None

    jd_text: str


class SendEmailRequest(BaseModel):

    to_email: EmailStr

    subject: str

    body: str


# =========================================================
# HELPER
# =========================================================


def build_candidate_profile_context(
    candidate
) -> str:
    """
    Convert candidate profile information into a clean
    text block for Gemini.
    """

    parts = []

    # Candidate summary

    profile_summary = getattr(
        candidate,
        "profile_summary",
        None
    )

    if profile_summary:

        parts.append(
            f"Profile Summary: {profile_summary}"
        )

    # Skills

    skills = getattr(
        candidate,
        "skills",
        []
    )

    if skills:

        parts.append(
            "Skills: " +
            ", ".join(
                str(skill)
                for skill in skills
            )
        )

    # Experience years

    experience_years = getattr(
        candidate,
        "experience_years",
        None
    )

    if experience_years is not None:

        parts.append(
            f"Experience: {experience_years} years"
        )

    # Current company

    current_company = getattr(
        candidate,
        "current_company",
        None
    )

    if current_company:

        parts.append(
            f"Current Company: {current_company}"
        )

    # Current position

    current_position = getattr(
        candidate,
        "current_position",
        None
    )

    if current_position:

        parts.append(
            f"Current Position: {current_position}"
        )

    # Achievements

    achievements = getattr(
        candidate,
        "achievements",
        []
    )

    if achievements:

        parts.append(
            "Achievements: " +
            "; ".join(
                str(item)
                for item in achievements
            )
        )

    # Education

    education = getattr(
        candidate,
        "education",
        []
    )

    if education:

        education_text = []

        for item in education:

            if isinstance(item, dict):

                values = [
                    f"{key}: {value}"
                    for key, value in item.items()
                    if value
                ]

                if values:

                    education_text.append(
                        ", ".join(values)
                    )

            else:

                education_text.append(
                    str(item)
                )

        if education_text:

            parts.append(
                "Education: " +
                "; ".join(education_text)
            )

    # Previous experience

    experience = getattr(
        candidate,
        "experience",
        []
    )

    if experience:

        experience_text = []

        for item in experience:

            if isinstance(item, dict):

                values = [
                    f"{key}: {value}"
                    for key, value in item.items()
                    if value
                ]

                if values:

                    experience_text.append(
                        ", ".join(values)
                    )

            else:

                experience_text.append(
                    str(item)
                )

        if experience_text:

            parts.append(
                "Previous Experience: " +
                "; ".join(experience_text)
            )

    return "\n".join(parts)


# =========================================================
# 1. ANALYZE JOB DESCRIPTION
# =========================================================


@router.post("/analyze")
async def analyze_job(
    request: JobRequest
):

    jd_analyzer = router.jd_analyzer

    validation = jd_analyzer.validate_jd(
        request.jd_text
    )

    if not validation["valid"]:

        raise HTTPException(
            status_code=400,
            detail=validation["errors"]
        )

    analysis = jd_analyzer.analyze(
        request.jd_text
    )

    metadata = extract_jd_metadata(
        jd_text=request.jd_text,
        company_name=request.company_name,
        job_title=request.job_title,
    )

    return {

        "status": "success",

        "company_name": metadata.get(
            "company_name"
        ),

        "job_title": metadata.get(
            "job_title"
        ),

        "hr_email": metadata.get(
            "hr_email"
        ),

        "analysis": analysis,
    }


# =========================================================
# 2. MATCH RESUMES + GENERATE COLD EMAIL
# =========================================================


@router.post(
    "/{candidate_id}/match"
)
async def match_candidate_resumes(
    candidate_id: str,
    request: JobRequest
):

    repository = router.candidate_repository

    # -----------------------------------------------------
    # 1. Get candidate
    # -----------------------------------------------------

    candidate = repository.get_by_id(
        candidate_id
    )

    if candidate is None:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    # -----------------------------------------------------
    # 2. Check resumes
    # -----------------------------------------------------

    if not candidate.resumes:

        raise HTTPException(
            status_code=400,
            detail="Candidate has no resumes."
        )

    # -----------------------------------------------------
    # 3. Validate JD
    # -----------------------------------------------------

    jd_analyzer = router.jd_analyzer

    validation = jd_analyzer.validate_jd(
        request.jd_text
    )

    if not validation["valid"]:

        raise HTTPException(
            status_code=400,
            detail=validation["errors"]
        )

    # -----------------------------------------------------
    # 4. Extract metadata
    # -----------------------------------------------------

    metadata = extract_jd_metadata(
        jd_text=request.jd_text,
        company_name=request.company_name,
        job_title=request.job_title,
    )

    company_name = metadata.get(
        "company_name"
    )

    job_title = metadata.get(
        "job_title"
    )

    hr_email = metadata.get(
        "hr_email"
    )

    # -----------------------------------------------------
    # 5. Match resumes
    # -----------------------------------------------------

    selector = ResumeSelector(
        router.resume_matcher
    )

    best, all_results = (
        selector.select_best_resume(
            candidate.resumes,
            request.jd_text
        )
    )

    if not best:

        raise HTTPException(
            status_code=500,
            detail=(
                "Could not select a suitable resume."
            )
        )

    selected_resume = best["resume"]

    selected_match = best["match"]

    # -----------------------------------------------------
    # 6. Save selected resume
    # -----------------------------------------------------

    repository.select_resume(
        candidate_id,
        selected_resume.resume_id
    )

    # -----------------------------------------------------
    # 7. Build ranking
    # -----------------------------------------------------

    response_results = []

    seen_resume_keys = set()

    for item in all_results:

        resume = item["resume"]

        match = item["match"]

        # -----------------------------------------------
        # Prevent exact duplicate resume entries
        # -----------------------------------------------

        resume_key = (
            resume.filename,
            round(
                float(
                    match.overall_match_score
                ),
                2
            )
        )

        if resume_key in seen_resume_keys:

            continue

        seen_resume_keys.add(
            resume_key
        )

        response_results.append(
            {
                "resume_id": (
                    resume.resume_id
                ),

                "filename": (
                    resume.filename
                ),

                "match_score": round(
                    float(
                        match.overall_match_score
                    ),
                    2
                ),

                "semantic_score": round(
                    float(
                        match.semantic_match_score
                    ),
                    2
                ),

                "skill_score": round(
                    float(
                        match.skill_match_score
                    ),
                    2
                ),

                "experience_score": round(
                    float(
                        match.experience_match_score
                    ),
                    2
                ),

                "matched_skills": [
                    skill.skill
                    for skill in match.matched_skills
                ],

                "missing_skills": (
                    match.missing_skills
                ),

                "summary": (
                    match.summary
                ),
            }
        )

    response_results.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    # -----------------------------------------------------
    # 8. Candidate name
    # -----------------------------------------------------

    candidate_name = (
        getattr(
            candidate,
            "name",
            None
        )
        or "Candidate"
    )

    # -----------------------------------------------------
    # 9. Candidate profile context
    # -----------------------------------------------------

    profile_context = (
        build_candidate_profile_context(
            candidate
        )
    )

    # -----------------------------------------------------
    # 10. Generate cold email
    # -----------------------------------------------------

    email_draft = {

        "status": "not_generated",

        "recipient": hr_email,

        "subject": "",

        "body": "",

        "error": None,
    }

    if not company_name:

        email_draft["error"] = (
            "Company name could not be extracted."
        )

    elif not job_title:

        email_draft["error"] = (
            "Job title could not be extracted."
        )

    elif not hr_email:

        email_draft["error"] = (
            "Recruiter/HR email could not "
            "be found in the JD."
        )

    elif not selected_resume.resume_text:

        email_draft["error"] = (
            "Selected resume does not contain "
            "extractable text."
        )

    else:

        try:

            llm_service = LLMService()

            email_result = (
                llm_service.generate_personalized_email(

                    candidate_name=(
                        candidate_name
                    ),

                    company_name=(
                        company_name
                    ),

                    job_title=(
                        job_title
                    ),

                    jd_text=(
                        request.jd_text
                    ),

                    resume_text=(
                        selected_resume.resume_text
                    ),

                    match_score=(
                        selected_match.overall_match_score
                    ),

                    recruiter_name=(
                        "Hiring Team"
                    ),

                    profile_context=(
                        profile_context
                    )
                )
            )

            if (
                email_result.get("status")
                == "success"
            ):

                email_draft = {

                    "status": "generated",

                    "recipient": hr_email,

                    "subject": (
                        email_result.get(
                            "subject",
                            ""
                        )
                    ),

                    "body": (
                        email_result.get(
                            "body",
                            ""
                        )
                    ),

                    "error": None,
                }

                # -----------------------------------------
                # Optional warning from fallback
                # -----------------------------------------

                if email_result.get(
                    "generation_warning"
                ):

                    email_draft["warning"] = (
                        email_result.get(
                            "generation_warning"
                        )
                    )

            else:

                email_draft = {

                    "status": "failed",

                    "recipient": hr_email,

                    "subject": "",

                    "body": "",

                    "error": (
                        email_result.get(
                            "error",
                            "Email generation failed."
                        )
                    ),
                }

        except Exception as exc:

            email_draft = {

                "status": "failed",

                "recipient": hr_email,

                "subject": "",

                "body": "",

                "error": str(exc),
            }

    # -----------------------------------------------------
    # 11. Final response
    # -----------------------------------------------------

    return {

        "status": "success",

        "metadata": {

            "company_name": company_name,

            "job_title": job_title,

            "hr_email": hr_email,
        },

        "selected_resume": {

            "resume_id": (
                selected_resume.resume_id
            ),

            "filename": (
                selected_resume.filename
            ),

            "match_score": round(
                float(
                    selected_match.overall_match_score
                ),
                2
            ),
        },

        "resume_ranking": (
            response_results
        ),

        "cold_email": email_draft,

        "ready_to_send": (
            email_draft["status"]
            == "generated"
            and bool(hr_email)
        ),
    }


# =========================================================
# 3. SEND COLD EMAIL
# =========================================================


@router.post(
    "/{candidate_id}/send-email"
)
async def send_cold_email(
    candidate_id: str,
    request: SendEmailRequest,
):

    repository = router.candidate_repository

    # -----------------------------------------------------
    # 1. Verify candidate
    # -----------------------------------------------------

    candidate = repository.get_by_id(
        candidate_id
    )

    if candidate is None:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found."
        )

    # -----------------------------------------------------
    # 2. Validate recipient
    # -----------------------------------------------------

    if not request.to_email:

        raise HTTPException(
            status_code=400,
            detail="Recipient email is required."
        )

    # -----------------------------------------------------
    # 3. Validate subject
    # -----------------------------------------------------

    if not request.subject.strip():

        raise HTTPException(
            status_code=400,
            detail="Email subject is required."
        )

    # -----------------------------------------------------
    # 4. Validate body
    # -----------------------------------------------------

    if not request.body.strip():

        raise HTTPException(
            status_code=400,
            detail="Email body is required."
        )

    # -----------------------------------------------------
    # 5. Create SMTP service
    # -----------------------------------------------------

    try:

        email_service = EmailService()

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "Email service configuration error: "
                f"{str(exc)}"
            )
        )

    # -----------------------------------------------------
    # 6. Candidate email
    # -----------------------------------------------------

    candidate_email = getattr(
        candidate,
        "email",
        None
    )

    # -----------------------------------------------------
    # 7. Send email
    # -----------------------------------------------------

    try:

        result = email_service.send_email(

            to_email=(
                str(request.to_email)
            ),

            subject=(
                request.subject.strip()
            ),

            body=(
                request.body.strip()
            ),

            reply_to=(
                str(candidate_email)
                if candidate_email
                else None
            ),
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Email sending failed: {str(exc)}"
            )
        )

    # -----------------------------------------------------
    # 8. Handle SMTP failure
    # -----------------------------------------------------

    if result.get("status") != "success":

        raise HTTPException(
            status_code=500,
            detail=result.get(
                "error",
                "Email could not be sent."
            )
        )

    # -----------------------------------------------------
    # 9. Success
    # -----------------------------------------------------

    return {

        "status": "success",

        "message": (
            "Cold email sent successfully."
        ),

        "recipient": (
            str(request.to_email)
        ),

        "subject": (
            request.subject
        ),
    }