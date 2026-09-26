import json
import logging
import re
from typing import Optional, Dict, Any

from google import genai

from config import GOOGLE_API_KEY, MODEL_NAME


logger = logging.getLogger(__name__)


class LLMService:
    """
    Service for interacting with Google Gemini LLM.

    Handles:
    - Job description analysis
    - Skill extraction
    - Email generation
    - Personalized cold email generation
    """

    def __init__(self, api_key: str = None):

        self.api_key = api_key or GOOGLE_API_KEY

        if not self.api_key:
            raise ValueError(
                "GOOGLE_API_KEY is not set in environment or config."
            )

        self.client = genai.Client(
            api_key=self.api_key
        )

        logger.info(
            "LLM Service initialized with model: %s",
            MODEL_NAME
        )

    # =========================================================
    # COMMON GENERATION METHOD
    # =========================================================

    def _generate(self, prompt: str) -> str:

        response = self.client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        return response.text or ""

    # =========================================================
    # JOB DESCRIPTION ANALYSIS
    # =========================================================

    def analyze_job_description(
        self,
        jd_text: str
    ) -> Dict[str, Any]:

        if not jd_text or not jd_text.strip():

            return {
                "status": "failed",
                "error": "Empty job description."
            }

        prompt = f"""
Analyze the following job description.

Extract:

1. Job Title
2. Required Skills
3. Experience Level
4. Key Responsibilities
5. Preferred Qualifications
6. Salary Range if mentioned
7. Job Type
8. Location or Remote Status

Return structured JSON.

Job Description:
{jd_text}
"""

        try:

            response_text = self._generate(
                prompt
            )

            return {
                "status": "success",
                "raw_analysis": response_text
            }

        except Exception as exc:

            logger.exception(
                "Error analyzing job description."
            )

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # SKILL EXTRACTION
    # =========================================================

    def extract_skills_from_jd(
        self,
        jd_text: str
    ) -> Dict[str, Any]:

        if not jd_text or not jd_text.strip():

            return {
                "status": "failed",
                "error": "Empty job description."
            }

        prompt = f"""
Extract skills from this job description.

Categorize them into:

- Technical Skills
- Soft Skills
- Tools/Technologies

Return JSON.

Job Description:
{jd_text}
"""

        try:

            response_text = self._generate(
                prompt
            )

            return {
                "status": "success",
                "skills": response_text
            }

        except Exception as exc:

            logger.exception(
                "Error extracting skills."
            )

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # GENERIC EMAIL TEMPLATE
    # =========================================================

    def generate_email_template(
        self,
        job_title: str,
        company_name: str,
        candidate_name: str,
        key_points: list
    ) -> Dict[str, Any]:

        prompt = f"""
Write a professional job application cold email.

Candidate:
{candidate_name}

Company:
{company_name}

Position:
{job_title}

Relevant strengths:
{", ".join(key_points)}

Requirements:

- Professional
- Natural
- Concise
- Personalized
- Do not exaggerate
- Do not invent information
- Mention relevant skills naturally
- Ask for an opportunity to discuss the role
- Return only the email body

"""

        try:

            response_text = self._generate(
                prompt
            )

            return {
                "status": "success",
                "email": response_text.strip()
            }

        except Exception as exc:

            logger.exception(
                "Error generating email template."
            )

            return {
                "status": "failed",
                "error": str(exc)
            }

    # =========================================================
    # PERSONALIZED COLD EMAIL
    # =========================================================

    def generate_personalized_email(
        self,
        candidate_name: str,
        company_name: str,
        job_title: str,
        jd_text: str,
        resume_text: str,
        match_score: float = 0.0,
        recruiter_name: str = "Hiring Team",
        profile_context: str = ""
    ) -> Dict[str, Any]:

        # -----------------------------------------------------
        # Validation
        # -----------------------------------------------------

        if not candidate_name:
            return {
                "status": "failed",
                "error": "Candidate name is required."
            }

        if not company_name:
            return {
                "status": "failed",
                "error": "Company name is required."
            }

        if not job_title:
            return {
                "status": "failed",
                "error": "Job title is required."
            }

        if not resume_text or not resume_text.strip():
            return {
                "status": "failed",
                "error": "Resume text is required."
            }

        if not jd_text or not jd_text.strip():
            return {
                "status": "failed",
                "error": "Job description is required."
            }

        # -----------------------------------------------------
        # Clean input
        # -----------------------------------------------------

        resume_clean = " ".join(
            resume_text.split()
        )

        jd_clean = " ".join(
            jd_text.split()
        )

        profile_clean = " ".join(
            profile_context.split()
        )

        # Keep enough context for meaningful personalization.
        # Previous version used only ~700 characters.
        resume_context = resume_clean[:3000]
        jd_context = jd_clean[:3000]
        profile_context = profile_clean[:2000]

        # -----------------------------------------------------
        # Prompt
        # -----------------------------------------------------

        prompt = f"""
You are an expert professional recruiter and career-email writer.

Write a highly personalized cold email for a candidate applying
for a specific job.

CANDIDATE
Name: {candidate_name}

COMPANY
{company_name}

JOB TITLE
{job_title}

RECRUITER
{recruiter_name}

CANDIDATE PROFILE
{profile_context or "No additional profile information available."}

RESUME
{resume_context}

JOB DESCRIPTION
{jd_context}

IMPORTANT INSTRUCTIONS

1. Write a real professional job application email.
2. Do NOT mention the candidate's match score.
3. Do NOT say "my match score is..." or anything similar.
4. Identify 2 or 3 specific skills, tools, projects, experiences,
   or achievements from the resume that are genuinely relevant
   to the job.
5. Connect those strengths directly to the job requirements.
6. Use only facts present in the resume or candidate profile.
7. Never invent:
   - companies
   - job titles
   - years of experience
   - achievements
   - certifications
   - skills
   - projects
8. Do not simply repeat the job description.
9. Show genuine interest in the specific role and company.
10. Keep the email around 120-180 words.
11. Avoid generic sentences such as:
    "I would appreciate the opportunity to discuss my background
    and suitability for the role."
    unless there is a more natural alternative.
12. Use a confident but polite tone.
13. If recruiter name is unknown, use "Hiring Team".
14. Do not include an attachment claim unless the resume is actually
    being attached by the application.
15. End with the candidate's actual name.
16. Return ONLY valid JSON.

Required JSON structure:

{{
    "subject": "...",
    "body": "..."
}}

Example style:

Subject:
Application for Data Analyst - Ruchita Jain

Body:
Dear Hiring Team,

I am writing to express my interest in the Data Analyst position
at Google. My experience with Python, SQL, Excel and Power BI
aligns well with the analytical requirements of the role.

In my work and projects, I have used these tools to work with
data, analyze information and create meaningful insights. I am
particularly interested in this opportunity because it combines
data analysis with practical business problem-solving.

I would be glad to discuss how my background could contribute
to the team.

Thank you for your consideration.

Best regards,
Ruchita Jain

The example above is only a style reference.
Use the actual information from the resume and job description.
Do not copy unsupported information from the example.
"""

        try:

            response_text = self._generate(
                prompt
            )

            cleaned = response_text.strip()

            # -------------------------------------------------
            # Remove markdown code fences if Gemini adds them
            # -------------------------------------------------

            cleaned = re.sub(
                r"^```(?:json)?\s*",
                "",
                cleaned,
                flags=re.IGNORECASE
            )

            cleaned = re.sub(
                r"\s*```$",
                "",
                cleaned
            )

            # -------------------------------------------------
            # Parse JSON
            # -------------------------------------------------

            parsed = json.loads(
                cleaned
            )

            subject = str(
                parsed.get("subject", "")
            ).strip()

            body = str(
                parsed.get("body", "")
            ).strip()

            if not subject or not body:

                raise ValueError(
                    "Gemini returned empty subject or body."
                )

            logger.info(
                "Personalized cold email generated successfully."
            )

            return {
                "status": "success",
                "subject": subject,
                "body": body,
                "template": {
                    "subject": subject,
                    "body": body
                }
            }

        except Exception as exc:

            logger.exception(
                "Error generating personalized cold email."
            )

            # -------------------------------------------------
            # Better fallback
            # -------------------------------------------------

            fallback_subject = (
                f"Application for {job_title} - "
                f"{candidate_name}"
            )

            fallback_body = (
                f"Dear {recruiter_name},\n\n"
                f"I am writing to express my interest in "
                f"the {job_title} opportunity at "
                f"{company_name}.\n\n"
                f"My background includes experience relevant "
                f"to this role, and I would welcome the "
                f"opportunity to discuss how my skills could "
                f"contribute to your team.\n\n"
                f"Thank you for your time and consideration.\n\n"
                f"Best regards,\n"
                f"{candidate_name}"
            )

            return {
                "status": "success",
                "subject": fallback_subject,
                "body": fallback_body,
                "template": {
                    "subject": fallback_subject,
                    "body": fallback_body
                },
                "generation_warning": str(exc)
            }

    # =========================================================
    # MODEL INFORMATION
    # =========================================================

    def get_model_info(
        self
    ) -> Dict[str, str]:

        return {
            "model": MODEL_NAME,
            "provider": "Google Gemini",
            "status": "active"
        }