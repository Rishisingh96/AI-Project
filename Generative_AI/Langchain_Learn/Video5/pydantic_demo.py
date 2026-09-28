# =========== Fist Code =========================
# from pydantic import BaseModel

# class Student(BaseModel):
 
#     name:str = 'Rishi Singh'

# new_student = {}

# student = Student(**new_student)

# print(student.name)


# =========== Second Code =========================

from pydantic import BaseModel
from typing import Optional 

class Student(BaseModel):

    name: str = 'Rishi singh'
    age: Optional[int] = None
 
new_student = {}

student = Student(**new_student)

print(student.name)