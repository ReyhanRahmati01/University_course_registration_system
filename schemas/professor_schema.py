from typing import Optional
from pydantic import BaseModel, Field


class ProfessorCreate(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)
    personnel_code: str = Field(..., min_length=3, max_length=20, pattern=r"^\S+$")
    department: str = Field(..., min_length=2, max_length=80)


class ProfessorUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=2, max_length=50)
    last_name: Optional[str] = Field(None, min_length=2, max_length=50)
    personnel_code: Optional[str] = Field(None, min_length=3, max_length=20, pattern=r"^\S+$")
    department: Optional[str] = Field(None, min_length=2, max_length=80)

class ProfessorResponse(BaseModel):
    ID: int
    first_name: str
    last_name: str
    personnel_code: str
    department: str
    courses: list[str]
