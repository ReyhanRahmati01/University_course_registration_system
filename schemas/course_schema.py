from typing import Optional
from pydantic import BaseModel, Field


class CourseCreate(BaseModel):
    major: str = Field(..., min_length=2, max_length=80)
    title: str = Field(..., min_length=2, max_length=100)
    code: str = Field(..., min_length=2, max_length=20, pattern=r"^\S+$")
    unit: int = Field(..., ge=1, le=5)
    capacity: int = Field(..., ge=1, le=200)


class CourseUpdate(BaseModel):
    major: Optional[str] = Field(None, min_length=2, max_length=80)
    title: Optional[str] = Field(None, min_length=2, max_length=100)
    code: Optional[str] = Field(None, min_length=2, max_length=20, pattern=r"^\S+$")
    unit: Optional[int] = Field(None, ge=1, le=5)
    capacity: Optional[int] = Field(None, ge=1, le=200)

class CourseResponse(BaseModel):
    id: int
    title: str
    code: str
    unit: int
    capacity: int
    major: str
    professor: Optional[str] = None
    students: list[str]
