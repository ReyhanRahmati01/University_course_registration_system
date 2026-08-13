from fastapi import APIRouter
from schemas.professor_schema import ProfessorCreate, ProfessorUpdate, ProfessorResponse
from schemas.course_schema import CourseResponse
import services.professor_services as service
import services.selection_services as sel_service

router = APIRouter(prefix="/professors", tags=["professors"])


@router.post("/", response_model=ProfessorResponse)
def create_professor(professor_data: ProfessorCreate):
    return service.create_professor(professor_data).to_dict()


@router.get("/", response_model=list[ProfessorResponse])
def get_all_professors():
    professors = service.get_all_professors()
    return [p.to_dict() for p in professors]


@router.get("/{professor_id}", response_model=ProfessorResponse)
def get_professor_by_id(professor_id: str):
    return service.get_professor_by_id(professor_id).to_dict()


@router.put("/{professor_id}", response_model=ProfessorResponse)
def update_professor(professor_id: str, update_data: ProfessorUpdate):
    return service.update_professor(professor_id, update_data).to_dict()


@router.delete("/{professor_id}")
def delete_professor(professor_id: str):
    service.delete_professor(professor_id)
    return {"message": "استاد با موفقیت حذف شد."}


@router.get("/{professor_id}/courses", response_model=list[CourseResponse])
def get_professor_courses(professor_id: str):
    courses = service.get_professor_courses(professor_id)
    return [c.to_dict() for c in courses]


@router.post("/{professor_id}/courses/{course_code}")
def assign_course(professor_id: str, course_code: str):
    sel_service.assign_professor_to_course(professor_id, course_code)
    return {"message": "درس با موفقیت به استاد تخصیص داده شد."}
