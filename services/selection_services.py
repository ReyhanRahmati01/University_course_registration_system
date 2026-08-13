import data.storage as storage
from services.student_services import get_student_by_id
from services.course_services import get_course_by_id
from services.professor_services import get_professor_by_id
from exceptions.custom_exceptions import (
    CourseFullException, 
    CourseAlreadySelectedException, 
    CourseNotSelectedException,
    ProfessorAlreadyAssignedException
)

def select_course_for_student(student_number: str, course_code: str):
    student = get_student_by_id(student_number)
    course = get_course_by_id(course_code)
    student_number = student.student_number
    
    if course_code in student.selected_courses:
        raise CourseAlreadySelectedException("این درس قبلاً توسط دانشجو انتخاب شده است.")
        
    if course.is_full():
        raise CourseFullException("ظرفیت این درس تکمیل است.")
        
    student.select_course(course_code)
    course.add_student(student_number)
    storage.save_all()

def drop_course_for_student(student_number: str, course_code: str):
    student = get_student_by_id(student_number)
    course = get_course_by_id(course_code)
    student_number = student.student_number
    
    if course_code not in student.selected_courses:
        raise CourseNotSelectedException("این درس در لیست دروس انتخابی دانشجو نیست.")
        
    student.drop_course(course_code)
    course.remove_student(student_number)
    storage.save_all()

def get_student_courses(student_number: str) -> list:
    student = get_student_by_id(student_number)
    return [storage.courses_db[code] for code in student.selected_courses if code in storage.courses_db]

def assign_professor_to_course(personnel_code: str, course_code: str):
    professor = get_professor_by_id(personnel_code)
    course = get_course_by_id(course_code)

    course.assign_professor(professor)
    professor.assign_course(course_code)
    storage.save_all()

def change_professor_for_course(personnel_code: str, course_code: str):
    professor = get_professor_by_id(personnel_code)
    course = get_course_by_id(course_code)

    old_prof = course.professor
    if old_prof is not None and old_prof.personnel_code == personnel_code:
        raise ProfessorAlreadyAssignedException("این استاد همان استاد فعلی درس است!")

    if old_prof is not None:
        if course_code in old_prof.courses:
            old_prof.courses.remove(course_code)
        course.professor = None

    course.assign_professor(professor)
    professor.assign_course(course_code)
    storage.save_all()
