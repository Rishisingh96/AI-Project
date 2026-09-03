from pydantic import BaseModel


class Profile(BaseModel):

    name: str

    registration_number: str

    father_name: str

    mother_name: str

    mobile_number: str

    email: str

    address: str