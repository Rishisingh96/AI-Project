import os
from dotenv import load_dotenv

load_dotenv()

# Google Gemini API Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL_NAME = "gemini-1.5-flash"  # Updated to available model

# MongoDB Configuration
# Support the existing DATABASE_URL name while keeping the Mongo-specific name.
MONGODB_URI = os.getenv("MONGODB_URI") or os.getenv(
	"DATABASE_URL", "mongodb://localhost:27017"
)
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "cold_email_agent")

# Application Configuration
APP_NAME = "Cold Email Agent"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/app.log")

# Agent Configuration
MAX_RESUMES_PER_USER = 10
MAX_JD_LENGTH = 5000  # characters
MIN_MATCH_SCORE = 0.6  # 60% match threshold

#SMTP Configuration
SMTP_HOST = os.getenv(
    "SMTP_HOST",
    ""
)

SMTP_PORT = int(
    os.getenv(
        "SMTP_PORT",
        "587"
    )
)

SMTP_USERNAME = os.getenv(
    "SMTP_USERNAME",
    ""
)

SMTP_PASSWORD = os.getenv(
    "SMTP_PASSWORD",
    ""
)

SMTP_FROM_EMAIL = os.getenv(
    "SMTP_FROM_EMAIL",
    ""
)
