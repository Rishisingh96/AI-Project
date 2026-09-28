# from pydantic import BaseModel, Field
# from langchain_google_genai import ChatGoogleGenerativeAI
# from dotenv import load_dotenv
# import os

# load_dotenv()

# class Person(BaseModel):
#     name: str = Field(description="Person's full name")
#     age: int = Field(description="Person's age in years", ge=0, le=150)
#     email: str = Field(description="Person's email address")

# model = ChatGoogleGenerativeAI(
#     model="gemini-1.5-flash",
#     temperature=0.7,
#     api_key=os.getenv("GOOGLE_API_KEY")
# )

# structured_llm =model.with_structured_output(Person)

# result = structured_llm.invoke("Extract info: Sarah is 28 years old, email: sarah@example.com")
# print(result)
# # Output: name='Sarah' age=28 email='sarah@example.com'

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os

load_dotenv()

class Employee(BaseModel):
    employee_id: str = Field(description="Unique employee ID", min_length=3, max_length=10)
    name: str = Field(description="Employee full name")
    department: str = Field(description="Department name")
    salary: float = Field(description="Annual salary in USD", gt=0)
    hire_date: date = Field(description="Date when employee was hired")
    is_active: bool = Field(default=True, description="Whether employee is currently active")
    manager_id: Optional[str] = Field(None, description="ID of the manager")

    @field_validator('employee_id')
    @classmethod
    def employee_id_must_start_with_emp(cls, v):
        if not v.startswith('EMP'):
            raise ValueError('Employee ID must start with EMP')
        return v

model = ChatGoogleGenerativeAI(
    temperature=0.7,
    api_key=os.getenv("GOOGLE_API_KEY")
)
structured_llm = model.with_structured_output(Employee)

text = """
New employee joined:
ID: EMP001
Name: Jane Smith
Department: Engineering
Salary: $85000
Hire date: 2024-01-15
"""

result = structured_llm.invoke(f"Extract employee information: {text}")
print(result)
