from fastapi import APIRouter
from schemas.student_schema import StudentCreate, StudentUpdate, StudentResponse
from schemas.course_schema import CourseResponse
import services.student_services as service
import services.selection_services as sel_service

router = APIRouter(prefix="/students", tags=["students"])


@router.post("/", response_model=StudentResponse)
def create_student(student_data: StudentCreate):
    return service.create_student(student_data).to_dict()


@router.get("/", response_model=list[StudentResponse])
def get_all_students():
    students = service.get_all_students()
    return [s.to_dict() for s in students]


@router.get("/{student_id}", response_model=StudentResponse)
def get_student_by_id(student_id: str):
    return service.get_student_by_id(student_id).to_dict()


@router.put("/{student_id}", response_model=StudentResponse)
def update_student(student_id: str, update_data: StudentUpdate):
    return service.update_student(student_id, update_data).to_dict()


@router.delete("/{student_id}")
def delete_student(student_id: str):
    service.delete_student(student_id)
    return {"message": "دانشجو با موفقیت حذف شد."}


@router.get("/{student_id}/courses", response_model=list[CourseResponse])
def get_student_courses(student_id: str):
    courses = sel_service.get_student_courses(student_id)
    return [c.to_dict() for c in courses]


@router.post("/{student_id}/courses/{course_code}")
def select_course(student_id: str, course_code: str):
    sel_service.select_course_for_student(student_id, course_code)
    return {"message": "درس با موفقیت برای دانشجو انتخاب شد."}


@router.delete("/{student_id}/courses/{course_code}")
def drop_course(student_id: str, course_code: str):
    sel_service.drop_course_for_student(student_id, course_code)
    return {"message": "درس با موفقیت از لیست دروس دانشجو حذف شد."}
