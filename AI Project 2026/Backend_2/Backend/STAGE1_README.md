# Cold Email Agent - Stage 1: JD Analysis & Resume Matching

## Overview
Stage 1 focuses on **Job Description (JD) Analysis** using Google Gemini AI and **Resume Matching** using advanced ML techniques (Fuzzy Matching + Semantic Similarity + Skill Matching).

## Components Implemented

### 1. **config.py**
- Environment variable management
- API keys and configuration settings
- Application constants

### 2. **utils/helpers.py**
- Text cleaning and normalization
- Email/phone extraction
- Similarity calculations
- Error handling utilities
- Action logging

### 3. **Services/llm.py** - LLM Service
- Google Gemini API integration
- Job description analysis
- Skill extraction
- Email template generation (for Stage 2)

### 4. **Services/jd_analyzer.py** - JD Analyzer
- Analyzes job descriptions using LLM
- Validates JD content
- Extracts key requirements
- Determines job seniority level (Junior/Mid/Senior)

### 5. **Services/resume_matcher.py** - Resume Matcher ✨ NEW
- Fuzzy string matching for keyword extraction
- Semantic similarity using SentenceTransformer embeddings
- Skill-based matching with confidence scores
- Combined scoring algorithm (30% Fuzzy + 35% Semantic + 35% Skill)

### 6. **main.py** - FastAPI Application
Core endpoints:

#### JD Analysis Endpoints:
- `POST /analyze-jd` - Complete JD analysis
- `POST /validate-jd` - Validate JD format
- `POST /extract-requirements` - Extract skills and requirements

#### Resume Matching Endpoints: ✨ NEW
- `POST /match-resume` - Single resume matching
- `POST /analyze-and-match` - JD analysis + resume matching combined
- `POST /batch-match-resumes` - Match multiple resumes against one JD

#### Utility Endpoints:
- `GET /health` - Health check
- `GET /info` - Application information
- `GET /` - Root endpoint with all available endpoints

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

Make sure these packages are installed:
- fastapi
- uvicorn
- pydantic
- google-genai
- python-dotenv
- rapidfuzz (Resume matching)
- sentence-transformers (Semantic similarity)
- scikit-learn (ML algorithms)
- numpy (Numerical operations)

### 2. Set Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your Google API key
GOOGLE_API_KEY=your_actual_api_key_here
```

### 3. Run the Application
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Test the API (Optional)
```bash
python test_api.py
```

This will run comprehensive tests on all endpoints and show you example outputs.

## Resume Matching Algorithm

The resume matcher uses **3 weighted techniques** for accurate matching:

### 1. Fuzzy String Matching (30% weight)
- Direct keyword matching between resume and JD
- Uses token_set_ratio for better accuracy
- Handles typos and variations

### 2. Semantic Similarity (35% weight)
- AI-powered contextual understanding
- Uses `all-MiniLM-L6-v2` SentenceTransformer model
- Calculates cosine similarity between text embeddings
- Understands context beyond exact keywords

### 3. Skill-Based Matching (35% weight)
- Extracts technical skills from both documents
- Matches required skills with resume skills
- Provides confidence scores for partial matches
- Identifies missing critical skills

**Final Score Formula:**
```
Overall Score = (Fuzzy × 0.30) + (Semantic × 0.35) + (Skill Match × 0.35)
```

## Match Score Interpretation

| Score Range | Interpretation | Recommendation |
|------------|-----------------|-----------------|
| 80-100% | Excellent match | HIGHLY RECOMMENDED |
| 60-79% | Good match | RECOMMENDED |
| 40-59% | Moderate match | MODERATE FIT |
| 0-39% | Poor match | NOT RECOMMENDED |

## API Usage Examples

### 1. Analyze a Job Description
```bash
curl -X POST "http://localhost:8000/analyze-jd" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "We are looking for a Senior Python Developer...",
    "company_name": "TechCorp",
    "job_title": "Senior Python Developer"
  }'
```

### 2. Match a Resume to Job Description ✨ NEW
```bash
curl -X POST "http://localhost:8000/match-resume" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Senior Developer with 6 years Python experience...",
    "job_description_text": "We need a Senior Python Developer with 5+ years..."
  }'
```

**Response:**
```json
{
  "overall_match_score": 85.5,
  "fuzzy_match_score": 78.25,
  "semantic_match_score": 89.30,
  "matched_skills": [
    {"skill": "Python", "found_in_resume": true, "confidence_score": 1.0},
    {"skill": "Django", "found_in_resume": true, "confidence_score": 1.0}
  ],
  "missing_skills": ["Kubernetes"],
  "summary": "Excellent match! (86%) Resume has 85% of required skills."
}
```

### 3. Analyze JD and Match Resume Together ✨ NEW
```bash
curl -X POST "http://localhost:8000/analyze-and-match" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Senior Python Developer needed...",
    "resume_text": "6 years Python, Django, AWS experience...",
    "company_name": "TechCorp",
    "job_title": "Senior Python Developer"
  }'
```

**Response includes both JD analysis AND resume matching results with combined score.**

### 4. Batch Match Multiple Resumes ✨ NEW
```bash
curl -X POST "http://localhost:8000/batch-match-resumes" \
  -H "Content-Type: application/json" \
  -d '{
    "job_description_text": "Senior Python Developer needed...",
    "resumes": [
      {"name": "John Doe", "resume_text": "6 years Python..."},
      {"name": "Jane Smith", "resume_text": "3 years Python..."}
    ]
  }'
```

**Response:**
```json
{
  "total_resumes": 2,
  "results": [
    {"name": "John Doe", "match_score": 85.5, "matched_skills_count": 5},
    {"name": "Jane Smith", "match_score": 65.2, "matched_skills_count": 3}
  ],
  "top_candidate": {"name": "John Doe", "match_score": 85.5, ...},
  "average_match_score": 75.35
}
```

### 5. Extract Requirements
```bash
curl -X POST "http://localhost:8000/extract-requirements" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Python, React, AWS required..."
  }'
```

### 6. Validate JD
```bash
curl -X POST "http://localhost:8000/validate-jd" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Job description text here..."
  }'
```

## Detailed Response Formats

### Resume Match Response
```json
{
  "overall_match_score": 85.5,
  "fuzzy_match_score": 78.25,
  "semantic_match_score": 89.30,
  "matched_skills": [
    {
      "skill": "Python",
      "found_in_resume": true,
      "confidence_score": 1.0
    }
  ],
  "missing_skills": ["Kubernetes"],
  "summary": "Excellent match! (86%) Resume has 85% of required skills."
}
```

### Batch Match Response
```json
{
  "job_description": "Senior Python Developer needed...",
  "total_resumes": 3,
  "results": [
    {
      "name": "Candidate 1",
      "match_score": 90.5,
      "matched_skills_count": 5,
      "missing_skills_count": 0,
      "summary": "Excellent match!"
    }
  ],
  "top_candidate": { ... },
  "average_match_score": 75.33
}
```

## What's Included in This Stage

✅ Job Description validation
✅ LLM-powered JD analysis (using Google Gemini)
✅ Skill and requirement extraction
✅ Job seniority level detection
✅ Resume Matching with 3 techniques (Fuzzy + Semantic + Skill-based)
✅ Batch resume processing
✅ Combined JD analysis + resume matching
✅ FastAPI with proper error handling
✅ Logging and monitoring
✅ API documentation with Swagger UI
✅ Comprehensive test suite

## Next Stage (Stage 2)

The following will be added:
- Personalized email template generation
- Email body customization based on resume/JD
- Recipient database management
- Email sending integration

## File Structure
```
e:\AI agent\
├── config.py
├── main.py
├── requirements.txt
├── test_api.py (Run this to test all endpoints)
├── API_EXAMPLES.md (Detailed API documentation)
├── .env (create from .env.example)
├── STAGE1_README.md
├── Services/
│   ├── __init__.py
│   ├── llm.py
│   ├── jd_analyzer.py
│   └── resume_matcher.py ✨ NEW
├── utils/
│   ├── __init__.py
│   └── helpers.py
└── agent/
    └── __init__.py
```

## Notes
- The LLM service uses Google Gemini 1.5 Pro model
- Resume matching uses SentenceTransformer embeddings for semantic understanding
- Fuzzy matching handles typos and word variations
- Skill extraction uses predefined technical keywords
- All responses include proper error handling and logging
- The API runs on port 8000 by default

## Troubleshooting

1. **APIKeyNotFound**: Make sure GOOGLE_API_KEY is set in .env file
2. **Empty text error**: Resume and JD must be at least 50 characters
3. **ImportError**: Run `pip install -r requirements.txt`
4. **Model loading slow**: First run will download SentenceTransformer model (~100MB)

## Quick Start

1. Install dependencies: `pip install -r requirements.txt`
2. Set API key in `.env`: `GOOGLE_API_KEY=your_key`
3. Start server: `python main.py`
4. Test endpoints: `python test_api.py`
5. View docs: Visit `http://localhost:8000/docs`

---
**Stage 1 Complete** ✅ | JD Analysis + Resume Matching Ready

