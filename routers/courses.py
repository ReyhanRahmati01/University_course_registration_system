from fastapi import APIRouter
from schemas.course_schema import CourseCreate, CourseUpdate, CourseResponse
import services.course_services as service
import services.selection_services as sel_service

router = APIRouter(prefix="/courses", tags=["courses"])


@router.post("/", response_model=CourseResponse)
def create_course(course_data: CourseCreate):
    return service.create_course(course_data).to_dict()


@router.get("/", response_model=list[CourseResponse])
def get_all_courses():
    courses = service.get_all_courses()
    return [c.to_dict() for c in courses]


@router.get("/{course_code}", response_model=CourseResponse)
def get_course_by_code(course_code: str):
    return service.get_course_by_id(course_code).to_dict()


@router.put("/{course_code}", response_model=CourseResponse)
def update_course(course_code: str, update_data: CourseUpdate):
    return service.update_course(course_code, update_data).to_dict()


@router.delete("/{course_code}")
def delete_course(course_code: str):
    service.delete_course(course_code)
    return {"message": "درس با موفقیت حذف شد."}


@router.post("/{course_code}/professor/{professor_id}")
def change_professor(course_code: str, professor_id: str):
    sel_service.change_professor_for_course(professor_id, course_code)
    return {"message": "استاد درس با موفقیت تعویض شد."}
