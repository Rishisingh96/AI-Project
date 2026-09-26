import re
import logging
from typing import Dict, List, Any
from datetime import datetime

# Configure logging
logger = logging.getLogger(__name__)


def extract_email(text: str) -> str:
    """Extract email address from text."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> str:
    """Extract phone number from text."""
    phone_pattern = r'\+?[1-9]\d{1,14}'
    match = re.search(phone_pattern, text)
    return match.group(0) if match else None


def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.\,\-\(\)]', '', text)
    return text


def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate basic similarity between two texts (0 to 1).
    Uses word overlap method for stage 1.
    """
    if not text1 or not text2:
        return 0.0
    
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    return intersection / union if union > 0 else 0.0


def parse_jd_content(jd_text: str) -> Dict[str, Any]:
    """
    Parse job description to extract key information.
    Returns structured data.
    """
    jd_text = clean_text(jd_text)
    
    return {
        "raw_content": jd_text,
        "length": len(jd_text),
        "timestamp": datetime.now().isoformat(),
        "email": extract_email(jd_text),
        "phone": extract_phone(jd_text)
    }


def format_analysis_result(analysis: Dict) -> Dict:
    """Format LLM analysis result for API response."""
    return {
        "status": "success",
        "data": analysis,
        "timestamp": datetime.now().isoformat()
    }


def log_action(action: str, details: str = ""):
    """Log user actions for debugging."""
    logger.info(f"[{action}] {details}")


def validate_api_key(api_key: str) -> bool:
    """Validate API key format."""
    return api_key and len(api_key) > 10


def error_response(error_msg: str, status_code: int = 400) -> Dict:
    """Generate standardized error response."""
    return {
        "status": "error",
        "message": error_msg,
        "timestamp": datetime.now().isoformat()
    }
