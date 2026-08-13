import data.storage as storage
from models.professor import Professor
from schemas.professor_schema import ProfessorCreate, ProfessorUpdate
from exceptions.custom_exceptions import ProfessorNotFoundException, DuplicateProfessorException

def create_professor(professor_data: ProfessorCreate) -> Professor:
    if professor_data.personnel_code in storage.professors_db:
        raise DuplicateProfessorException("استادی با این شماره استادی قبلاً ثبت شده است.")
    
    professor = Professor(
        ID=storage.professor_counter,
        first_name=professor_data.first_name,
        last_name=professor_data.last_name,
        personnel_code=professor_data.personnel_code,
        department=professor_data.department
    )
    storage.professors_db[professor.personnel_code] = professor
    storage.professor_counter += 1
    storage.save_all()
    return professor

def get_all_professors() -> list[Professor]:
    return list(storage.professors_db.values())

def get_professor_by_id(personnel_code: str) -> Professor:
    if personnel_code not in storage.professors_db:
        raise ProfessorNotFoundException("استادی با این شماره استادی یافت نشد.")
    return storage.professors_db[personnel_code]

def update_professor(personnel_code: str, update_data: ProfessorUpdate) -> Professor:
    professor = get_professor_by_id(personnel_code)
    
    if update_data.personnel_code is not None and update_data.personnel_code != personnel_code:
        if update_data.personnel_code in storage.professors_db:
            raise DuplicateProfessorException("شماره استادی جدید تکراری است.")

    if update_data.first_name is not None: professor.first_name = update_data.first_name
    if update_data.last_name is not None: professor.last_name = update_data.last_name
    if update_data.department is not None: professor.department = update_data.department
        
    if update_data.personnel_code is not None and update_data.personnel_code != personnel_code:
        old_code = personnel_code
        new_code = update_data.personnel_code
        
        storage.professors_db.pop(old_code)
        professor.personnel_code = new_code
        storage.professors_db[new_code] = professor

    storage.save_all()
    return professor

def get_professor_courses(personnel_code: str) -> list:
    get_professor_by_id(personnel_code)
    return [c for c in storage.courses_db.values() if c.professor and c.professor.personnel_code == personnel_code]

def delete_professor(personnel_code: str):
    get_professor_by_id(personnel_code)
    storage.professors_db.pop(personnel_code)
    
    for course in storage.courses_db.values():
        if course.professor and course.professor.personnel_code == personnel_code:
            course.professor = None
            
    storage.save_all()
