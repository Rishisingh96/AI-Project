from fastapi import FastAPI

from api.models import Profile
from api.excel import save_profile_to_excel


app = FastAPI(
    title="SSC Automation API",
    version="1.0.0"
)


@app.get("/")
def home():

    return {
        "message": "SSC Automation API is running"
    }


@app.post("/api/profile")
def create_profile(profile: Profile):

    profile_data = profile.model_dump()

    excel_file = save_profile_to_excel(
        profile_data
    )

    return {
        "success": True,
        "message": "Profile saved successfully",
        "data": profile_data,
        "excel_file": excel_file
    }


@app.get("/api/profile")
def get_profile():

    return {
        "message": "GET profile endpoint"
    }