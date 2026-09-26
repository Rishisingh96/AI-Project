"""
JD metadata extraction utilities.

Extracts:
- company name
- job title
- recruiter / HR email

The functions are dependency-free so they can be used
by the existing matching API without changing the matcher.
"""

import re
from typing import Optional, Dict


# =========================================================
# EMAIL
# =========================================================

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


# =========================================================
# GENERIC / INVALID COMPANY VALUES
# =========================================================

INVALID_COMPANY_NAMES = {
    "we",
    "we are",
    "we're",
    "our",
    "our company",
    "company",
    "the company",
    "organization",
    "organisation",
    "employer",
    "team",
    "technology team",
    "growing technology team",
    "hiring team",
    "recruitment team",
    "recruiting team",
    "hr team",
    "human resources",
}


# =========================================================
# GENERIC EMAIL DOMAINS
# =========================================================

IGNORED_EMAIL_DOMAINS = {
    "gmail.com",
    "googlemail.com",
    "yahoo.com",
    "yahoo.co.in",
    "outlook.com",
    "hotmail.com",
    "live.com",
    "msn.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
    "rediffmail.com",
    "aol.com",
}


# =========================================================
# CLEAN VALUE
# =========================================================

def _clean(value: Optional[str]) -> Optional[str]:
    """
    Clean extracted text.
    """

    if not value:
        return None

    value = re.sub(r"\s+", " ", value).strip()

    value = value.strip(
        " \t\r\n:;-|,."
    )

    if not value:
        return None

    return value


# =========================================================
# VALIDATE COMPANY NAME
# =========================================================

def _is_valid_company_name(value: Optional[str]) -> bool:
    """
    Prevent generic words such as 'We', 'Our', 'Company'
    from being returned as company names.
    """

    if not value:
        return False

    cleaned = _clean(value)

    if not cleaned:
        return False

    lower_value = cleaned.lower()

    # Exact invalid values
    if lower_value in INVALID_COMPANY_NAMES:
        return False

    # Common sentence starts which are not company names
    invalid_starts = (
        "we ",
        "our ",
        "the ",
        "this ",
        "looking ",
        "hiring ",
        "we are ",
        "we're ",
    )

    if lower_value.startswith(invalid_starts):
        return False

    # Company name should not be an excessively long sentence
    if len(cleaned.split()) > 10:
        return False

    return True


# =========================================================
# EMAIL EXTRACTION
# =========================================================

def extract_email(text: str) -> Optional[str]:
    """
    Extract recruiter / HR email from JD.

    HR/recruitment related emails get priority.
    """

    if not text:
        return None

    matches = EMAIL_PATTERN.findall(text)

    if not matches:
        return None

    preferred_words = (
        "hr",
        "hiring",
        "recruit",
        "recruiter",
        "recruitment",
        "careers",
        "career",
        "jobs",
        "job",
        "talent",
        "people",
        "admin",
    )

    # First preference: HR/recruitment-looking email
    for email in matches:

        local_part = email.split("@", 1)[0].lower()

        if any(
            word in local_part
            for word in preferred_words
        ):
            return email

    # Otherwise return first email
    return matches[0]


# =========================================================
# EXTRACT BY LABEL
# =========================================================

def _extract_by_label(
    text: str,
    labels
) -> Optional[str]:
    """
    Extract values from formats such as:

    Company: ABC Technologies
    Company Name: ABC Technologies
    Job Title: AI/ML Engineer
    Position: AI/ML Engineer
    """

    if not text:
        return None

    label_pattern = "|".join(
        re.escape(label)
        for label in labels
    )

    pattern = re.compile(
        rf"(?im)^\s*"
        rf"(?:{label_pattern})"
        rf"\s*[:\-]\s*"
        rf"(.+?)"
        rf"\s*$"
    )

    match = pattern.search(text)

    if not match:
        return None

    return _clean(match.group(1))


# =========================================================
# COMPANY NAME EXTRACTION
# =========================================================

def extract_company_name(
    text: str
) -> Optional[str]:
    """
    Extract company name from common job-description formats.
    """

    if not text:
        return None

    # -----------------------------------------------------
    # 1. Explicit company labels
    # -----------------------------------------------------

    company = _extract_by_label(
        text,
        [
            "company",
            "company name",
            "organization",
            "organisation",
            "employer",
            "hiring company",
            "company/organization",
            "company / organization",
        ],
    )

    if _is_valid_company_name(company):
        return company

    # -----------------------------------------------------
    # 2. Sentence:
    #
    # ABC Technologies is looking for an AI/ML Engineer
    # -----------------------------------------------------

    patterns = [

        r"(?im)^\s*"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"\s+(?:is|are)"
        r"\s+looking\s+for\b",

        # ABC Technologies is hiring an AI Engineer

        r"(?im)^\s*"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"\s+(?:is|are)"
        r"\s+hiring\b",

        # ABC Technologies is looking to hire...

        r"(?im)^\s*"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"\s+(?:is|are)"
        r"\s+looking\s+to\s+hire\b",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text
        )

        if not match:
            continue

        value = _clean(
            match.group(1)
        )

        if _is_valid_company_name(value):
            return value

    # -----------------------------------------------------
    # 3. "Join ABC Technologies"
    # -----------------------------------------------------

    join_patterns = [

        r"(?im)\bjoin\s+"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"(?:\s+as\b|\s+for\b|\s+to\b|\s+in\b|[.!?,])",

        r"(?im)\bcareer(?:s)?\s+at\s+"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"(?:[.!?,]|$)",
    ]

    for pattern in join_patterns:

        match = re.search(
            pattern,
            text
        )

        if not match:
            continue

        value = _clean(
            match.group(1)
        )

        if _is_valid_company_name(value):
            return value

    # -----------------------------------------------------
    # 4. "at ABC Technologies"
    # -----------------------------------------------------

    at_pattern = re.compile(
        r"(?i)\bat\s+"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"(?:\s+we\b|\s+we are\b|\s+is hiring\b|"
        r"\s+is looking\b|[.!?,])"
    )

    for match in at_pattern.finditer(text):

        value = _clean(
            match.group(1)
        )

        if _is_valid_company_name(value):
            return value

    # -----------------------------------------------------
    # 5. "with ABC Technologies"
    # -----------------------------------------------------

    with_pattern = re.compile(
        r"(?i)\bwith\s+"
        r"([A-Z][A-Za-z0-9&.,'()\- ]{1,80}?)"
        r"(?:\s+we\b|\s+we are\b|\s+is hiring\b|"
        r"\s+is looking\b|[.!?,])"
    )

    for match in with_pattern.finditer(text):

        value = _clean(
            match.group(1)
        )

        if _is_valid_company_name(value):
            return value

    # -----------------------------------------------------
    # 6. Extract company from business email domain
    # -----------------------------------------------------

    email = extract_email(text)

    if email:

        domain = email.split(
            "@",
            1
        )[1].lower()

        if domain not in IGNORED_EMAIL_DOMAINS:

            # Example:
            # hr@techvision.com
            # -> techvision

            company_part = domain.split(
                ".",
                1
            )[0]

            company_part = company_part.replace(
                "-",
                " "
            )

            company_part = company_part.replace(
                "_",
                " "
            )

            company_part = company_part.strip()

            if company_part:

                company_name = company_part.title()

                if _is_valid_company_name(
                    company_name
                ):
                    return company_name

    return None


# =========================================================
# JOB TITLE EXTRACTION
# =========================================================

def extract_job_title(
    text: str
) -> Optional[str]:
    """
    Extract job title from common JD formats.
    """

    if not text:
        return None

    # -----------------------------------------------------
    # 1. Explicit labels
    # -----------------------------------------------------

    title = _extract_by_label(
        text,
        [
            "job title",
            "job role",
            "role",
            "position",
            "designation",
            "opening",
            "job position",
            "position title",
        ],
    )

    if title:
        return title

    # -----------------------------------------------------
    # 2. We are hiring an AI/ML Engineer
    # -----------------------------------------------------

    patterns = [

        r"(?im)\bwe\s+are\s+hiring\s+"
        r"(?:an?\s+)?"
        r"([A-Za-z][A-Za-z0-9/&+().,#\- ]{2,80}?)"
        r"(?:\s+to\s+|\s+who\s+|\s+and\s+|[.!?\n]|$)",

        # We are hiring for the position of AI Engineer

        r"(?im)\bwe\s+are\s+hiring\s+"
        r"for\s+the\s+position\s+of\s+"
        r"([A-Za-z][A-Za-z0-9/&+().,#\- ]{2,80}?)"
        r"(?:\s+to\s+|\s+who\s+|\s+and\s+|[.!?\n]|$)",

        # Hiring an AI Engineer

        r"(?im)\bhiring\s+"
        r"(?:an?\s+)?"
        r"([A-Za-z][A-Za-z0-9/&+().,#\- ]{2,80}?)"
        r"(?:\s+to\s+|\s+who\s+|\s+and\s+|[.!?\n]|$)",

        # Looking for an AI Engineer

        r"(?im)\blooking\s+for\s+"
        r"(?:an?\s+)?"
        r"([A-Za-z][A-Za-z0-9/&+().,#\- ]{2,80}?)"
        r"(?:\s+to\s+|\s+who\s+|\s+and\s+|[.!?\n]|$)",

        # Seeking an AI Engineer

        r"(?im)\bseeking\s+"
        r"(?:an?\s+)?"
        r"([A-Za-z][A-Za-z0-9/&+().,#\- ]{2,80}?)"
        r"(?:\s+to\s+|\s+who\s+|\s+and\s+|[.!?\n]|$)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text
        )

        if not match:
            continue

        value = _clean(
            match.group(1)
        )

        if not value:
            continue

        if len(value.split()) <= 12:
            return value

    # -----------------------------------------------------
    # 3. Search first lines
    # -----------------------------------------------------

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    title_keywords = (
        "engineer",
        "developer",
        "analyst",
        "scientist",
        "manager",
        "designer",
        "intern",
        "architect",
        "consultant",
        "specialist",
        "administrator",
        "lead",
        "director",
        "executive",
        "associate",
        "recruiter",
    )

    for line in lines[:15]:

        cleaned = re.sub(
            r"^[#*\-\d.)\s]+",
            "",
            line
        ).strip()

        lower = cleaned.lower()

        if any(
            keyword in lower
            for keyword in title_keywords
        ):

            if 1 <= len(cleaned.split()) <= 10:

                # Don't return lines like:
                # "We are looking for an engineer..."
                if lower.startswith(
                    (
                        "we are ",
                        "we're ",
                        "looking for ",
                        "we seek ",
                    )
                ):
                    continue

                return cleaned

    return None


# =========================================================
# MAIN METADATA EXTRACTION
# =========================================================

def extract_jd_metadata(
    jd_text: str,
    company_name: Optional[str] = None,
    job_title: Optional[str] = None,
) -> Dict[str, Optional[str]]:
    """
    Manual frontend values take priority.

    If company/job title are blank,
    extract them automatically from JD.
    """

    jd_text = jd_text or ""

    # Manual values have highest priority
    final_company = (
        _clean(company_name)
        if company_name
        else None
    )

    final_title = (
        _clean(job_title)
        if job_title
        else None
    )

    # Automatic extraction
    if not final_company:

        final_company = extract_company_name(
            jd_text
        )

    if not final_title:

        final_title = extract_job_title(
            jd_text
        )

    hr_email = extract_email(
        jd_text
    )

    return {
        "company_name": final_company,
        "job_title": final_title,
        "hr_email": hr_email,
    }