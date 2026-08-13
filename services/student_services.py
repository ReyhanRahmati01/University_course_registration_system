import data.storage as storage
from models.student import Student
from schemas.student_schema import StudentCreate, StudentUpdate
from exceptions.custom_exceptions import StudentNotFoundException, DuplicateStudentException

def create_student(student_data: StudentCreate) -> Student:
    if student_data.student_number in storage.students_db:
        raise DuplicateStudentException("دانشجویی با این شماره دانشجویی قبلاً ثبت شده است.")
    
    student = Student(
        ID=storage.student_counter,
        first_name=student_data.first_name,
        last_name=student_data.last_name,
        student_number=student_data.student_number,
        major=student_data.major
    )
    storage.students_db[student.student_number] = student
    storage.student_counter += 1
    storage.save_all()
    return student

def get_all_students() -> list[Student]:
    return list(storage.students_db.values())

def get_student_by_id(student_number) -> Student:
    student_number = str(student_number).strip()
    if student_number not in storage.students_db:
        raise StudentNotFoundException("دانشجویی با این شماره دانشجویی یافت نشد.")
    return storage.students_db[student_number]

def update_student(student_number: str, update_data: StudentUpdate) -> Student:
    student = get_student_by_id(student_number)
    old_number = student.student_number
    
    if update_data.student_number is not None and update_data.student_number != old_number:
        if update_data.student_number in storage.students_db:
            raise DuplicateStudentException("شماره دانشجویی جدید تکراری است.")

    if update_data.first_name is not None: student.first_name = update_data.first_name
    if update_data.last_name is not None: student.last_name = update_data.last_name
    if update_data.major is not None: student.major = update_data.major
        
    if update_data.student_number is not None and update_data.student_number != old_number:
        new_number = update_data.student_number
        
        storage.students_db.pop(old_number)
        student.student_number = new_number
        storage.students_db[new_number] = student
        
        for course in storage.courses_db.values():
            if old_number in course.students:
                course.remove_student(old_number)
                course.add_student(new_number)

    storage.save_all()
    return student

def delete_student(student_number: str):
    student = get_student_by_id(student_number)
    storage.students_db.pop(student.student_number)
    
    for course in storage.courses_db.values():
        if student.student_number in course.students:
            course.remove_student(student.student_number)
            
    storage.save_all()
