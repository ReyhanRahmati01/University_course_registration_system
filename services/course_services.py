import data.storage as storage
from models.course import Course
from schemas.course_schema import CourseCreate, CourseUpdate
from exceptions.custom_exceptions import CourseNotFoundException, DuplicateCourseException

def create_course(course_data: CourseCreate) -> Course:
    if course_data.code in storage.courses_db:
        raise DuplicateCourseException("درسی با این کد درس قبلاً ثبت شده است.")
            
    course = Course(
        id=storage.course_counter,
        title=course_data.title,
        code=course_data.code,
        unit=course_data.unit,
        capacity=course_data.capacity,
        major=course_data.major or "عمومی"
    )
    storage.courses_db[course.code] = course
    storage.course_counter += 1
    storage.save_all()
    return course

def get_all_courses() -> list[Course]:
    return list(storage.courses_db.values())

def get_course_by_id(course_code: str) -> Course:
    if course_code not in storage.courses_db:
        raise CourseNotFoundException("درسی با این کد یافت نشد.")
    return storage.courses_db[course_code]

def update_course(course_code: str, update_data: CourseUpdate) -> Course:
    course = get_course_by_id(course_code)
    
    if update_data.code is not None and update_data.code != course_code:
        if update_data.code in storage.courses_db:
            raise DuplicateCourseException("کد درس جدید تکراری است.")

    if update_data.title is not None: course.title = update_data.title
    if update_data.unit is not None: course.unit = update_data.unit
    if update_data.capacity is not None: course.capacity = update_data.capacity
    if update_data.major is not None: course.major = update_data.major
        
    if update_data.code is not None and update_data.code != course_code:
        old_code = course_code
        new_code = update_data.code
        
        storage.courses_db.pop(old_code)
        course.code = new_code
        storage.courses_db[new_code] = course
        
        for student in storage.students_db.values():
            if old_code in student.selected_courses:
                student.drop_course(old_code)
                student.select_course(new_code)
                  
        for professor in storage.professors_db.values():
            if old_code in professor.courses:
                professor.courses.remove(old_code)
                professor.assign_course(new_code)

    storage.save_all()
    return course

def delete_course(course_code: str):
    get_course_by_id(course_code)
    storage.courses_db.pop(course_code)
    
    for student in storage.students_db.values():
        if course_code in student.selected_courses:
            student.drop_course(course_code)
            
    for professor in storage.professors_db.values():
        if course_code in professor.courses:
            professor.courses.remove(course_code)
            
    storage.save_all()
