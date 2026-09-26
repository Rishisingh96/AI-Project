# Cold Email Agent - API Usage Examples

## Base URL
```
http://localhost:8000
```

---

## 1. Health Check
**Endpoint:** `GET /health`

```bash
curl -X GET "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "app_name": "Cold Email Agent",
  "version": "1.0.0"
}
```

---

## 2. Get API Information
**Endpoint:** `GET /info`

```bash
curl -X GET "http://localhost:8000/info"
```

**Response:**
```json
{
  "app_name": "Cold Email Agent",
  "version": "1.0.0",
  "current_stage": "Stage 1: JD Analysis & Resume Matching",
  "features": [
    "Job Description Analysis",
    "Skill Extraction",
    "Requirements Identification",
    "Job Level Determination",
    "Resume Matching (Fuzzy + Semantic + Skill-based)",
    "Match Score Calculation"
  ],
  "next_stage": "Stage 2: Email Generation & Personalization"
}
```

---

## 3. Analyze Job Description
**Endpoint:** `POST /analyze-jd`

Analyzes a job description and extracts key information.

```bash
curl -X POST "http://localhost:8000/analyze-jd" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "We are looking for a Senior Python Developer with 5+ years of experience...",
    "company_name": "TechCorp",
    "job_title": "Senior Python Developer"
  }'
```

**Response:**
```json
{
  "status": "success",
  "job_analysis": "Senior level position requiring Python expertise...",
  "skills_extracted": "Python, Django, PostgreSQL, AWS, Docker",
  "job_level": "Senior",
  "key_requirements": ["Python", "Django", "PostgreSQL", "AWS", "Docker"],
  "jd_length": 450,
  "processing_status": "completed"
}
```

---

## 4. Validate Job Description
**Endpoint:** `POST /validate-jd`

Validates JD format without full analysis.

```bash
curl -X POST "http://localhost:8000/validate-jd" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "We need a Java developer"
  }'
```

**Response:**
```json
{
  "valid": false,
  "errors": ["Job description must be at least 50 characters long"]
}
```

---

## 5. Extract Requirements
**Endpoint:** `POST /extract-requirements`

Extracts key skills and requirements from job description.

```bash
curl -X POST "http://localhost:8000/extract-requirements" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Senior Python Developer needed. Skills: Python, React, AWS, Docker, PostgreSQL. Must have 5+ years experience."
  }'
```

**Response:**
```json
{
  "status": "success",
  "requirements": ["Python", "React", "AWS", "Docker", "PostgreSQL"],
  "job_level": "Senior",
  "count": 5
}
```

---

## 6. Match Resume to Job
**Endpoint:** `POST /match-resume`

Matches a resume against a job description using multiple techniques.

```bash
curl -X POST "http://localhost:8000/match-resume" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Senior Developer with 6 years experience in Python, Django, React. Expert in AWS and Docker. PostgreSQL database management. Strong in problem solving and team collaboration.",
    "job_description_text": "Senior Python Developer needed. Skills: Python, React, AWS, Docker, PostgreSQL. Must have 5+ years experience. Strong communication required."
  }'
```

**Response:**
```json
{
  "overall_match_score": 85.50,
  "fuzzy_match_score": 78.25,
  "semantic_match_score": 89.30,
  "matched_skills": [
    {
      "skill": "Python",
      "found_in_resume": true,
      "confidence_score": 1.0
    },
    {
      "skill": "React",
      "found_in_resume": true,
      "confidence_score": 1.0
    },
    {
      "skill": "AWS",
      "found_in_resume": true,
      "confidence_score": 1.0
    }
  ],
  "missing_skills": [],
  "summary": "Excellent match! (86%) Resume has 100% of required skills."
}
```

---

## 7. Analyze JD and Match Resume Together
**Endpoint:** `POST /analyze-and-match`

Performs complete JD analysis and resume matching in one call.

```bash
curl -X POST "http://localhost:8000/analyze-and-match" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Senior Python Developer needed with 5+ years experience. Skills: Python, Django, PostgreSQL, AWS, Docker.",
    "resume_text": "Senior Developer with 6 years in Python, Django, React. Expert in AWS, Docker, and PostgreSQL.",
    "company_name": "TechCorp",
    "job_title": "Senior Python Developer"
  }'
```

**Response:**
```json
{
  "jd_analysis": {
    "status": "success",
    "job_analysis": "Senior level position...",
    "skills_extracted": "Python, Django, PostgreSQL, AWS, Docker",
    "job_level": "Senior",
    "key_requirements": ["Python", "Django", "PostgreSQL", "AWS", "Docker"],
    "jd_length": 120,
    "processing_status": "completed"
  },
  "resume_match": {
    "overall_match_score": 85.50,
    "fuzzy_match_score": 78.25,
    "semantic_match_score": 89.30,
    "matched_skills": [...],
    "missing_skills": [],
    "summary": "Excellent match! (86%) Resume has 100% of required skills."
  },
  "combined_score": 84.75,
  "recommendation": "HIGHLY RECOMMENDED - Excellent fit for this position"
}
```

---

## 8. Batch Match Multiple Resumes
**Endpoint:** `POST /batch-match-resumes`

Matches multiple resumes against a single job description and ranks them.

```bash
curl -X POST "http://localhost:8000/batch-match-resumes" \
  -H "Content-Type: application/json" \
  -d '{
    "job_description_text": "Senior Python Developer needed. Skills: Python, Django, AWS, Docker, PostgreSQL.",
    "resumes": [
      {
        "name": "John Doe",
        "resume_text": "6 years experience in Python, Django, AWS. Expert in Docker and PostgreSQL."
      },
      {
        "name": "Jane Smith",
        "resume_text": "3 years experience in Python. Basic knowledge of React and Node.js. No cloud experience."
      },
      {
        "name": "Bob Johnson",
        "resume_text": "8 years senior developer. Python, Django, AWS, Docker, PostgreSQL expert. Great communication."
      }
    ]
  }'
```

**Response:**
```json
{
  "job_description": "Senior Python Developer needed. Skills: Python, Django, AWS, Docker, ...",
  "total_resumes": 3,
  "results": [
    {
      "name": "Bob Johnson",
      "match_score": 92.50,
      "matched_skills_count": 5,
      "missing_skills_count": 0,
      "summary": "Excellent match! (93%) Resume has 100% of required skills."
    },
    {
      "name": "John Doe",
      "match_score": 85.30,
      "matched_skills_count": 5,
      "missing_skills_count": 0,
      "summary": "Excellent match! (85%) Resume has 100% of required skills."
    },
    {
      "name": "Jane Smith",
      "match_score": 45.20,
      "matched_skills_count": 1,
      "missing_skills_count": 4,
      "summary": "Poor match (45%). Resume is missing key skills required for this position."
    }
  ],
  "top_candidate": {
    "name": "Bob Johnson",
    "match_score": 92.50,
    "matched_skills_count": 5,
    "missing_skills_count": 0,
    "summary": "Excellent match! (93%) Resume has 100% of required skills."
  },
  "average_match_score": 74.33
}
```

---

## Python Client Example

```python
import requests

BASE_URL = "http://localhost:8000"

# Single Resume Matching
def match_resume(resume_text, jd_text):
    response = requests.post(
        f"{BASE_URL}/match-resume",
        json={
            "resume_text": resume_text,
            "job_description_text": jd_text
        }
    )
    return response.json()

# Batch Matching
def batch_match(jd_text, resumes):
    response = requests.post(
        f"{BASE_URL}/batch-match-resumes",
        json={
            "job_description_text": jd_text,
            "resumes": resumes
        }
    )
    return response.json()

# Combined Analysis
def analyze_and_match(jd_text, resume_text, company_name, job_title):
    response = requests.post(
        f"{BASE_URL}/analyze-and-match",
        json={
            "jd_text": jd_text,
            "resume_text": resume_text,
            "company_name": company_name,
            "job_title": job_title
        }
    )
    return response.json()

# Usage
if __name__ == "__main__":
    jd = "Senior Python Developer needed..."
    resume = "6 years experience in Python..."
    
    result = match_resume(resume, jd)
    print(f"Match Score: {result['overall_match_score']}%")
    print(f"Summary: {result['summary']}")
```

---

## Response Status Codes

| Code | Meaning |
|------|---------|
| 200  | Success |
| 400  | Bad Request (validation error) |
| 500  | Internal Server Error |

---

## Matching Algorithm

Resume matching uses **3 weighted techniques**:

1. **Fuzzy String Matching (30%)**
   - Direct keyword matching between resume and JD
   - Uses token_set_ratio for better accuracy

2. **Semantic Similarity (35%)**
   - AI-powered contextual understanding
   - Uses SentenceTransformers embeddings
   - Calculates cosine similarity

3. **Skill Matching (35%)**
   - Compares extracted skills between resume and JD
   - Finds partial matches with confidence scores

**Final Score = (Fuzzy × 0.30) + (Semantic × 0.35) + (Skill Match × 0.35)**

---

## Match Score Interpretation

| Score | Interpretation |
|-------|-----------------|
| 80-100 | Excellent match |
| 60-79 | Good match |
| 40-59 | Moderate match |
| 0-39 | Poor match |
