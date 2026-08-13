import json
import os
from models.student import Student
from models.professor import Professor
from models.course import Course

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(DATA_DIR, "students.json")
PROFESSORS_FILE = os.path.join(DATA_DIR, "professors.json")
COURSES_FILE = os.path.join(DATA_DIR, "courses.json")
COUNTERS_FILE = os.path.join(DATA_DIR, "counters.json")

students_db = {}
professors_db = {}
courses_db = {}

student_counter = 1
professor_counter = 1
course_counter = 1

def _read_json(file_path: str):
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _write_json(data, file_path: str):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def save_all():
    students_data = [s.to_dict() for s in students_db.values()]
    professors_data = [p.to_dict() for p in professors_db.values()]
    courses_data = [c.to_dict() for c in courses_db.values()]

    _write_json(students_data, STUDENTS_FILE)
    _write_json(professors_data, PROFESSORS_FILE)
    _write_json(courses_data, COURSES_FILE)

    counters = {
        "student_counter": student_counter,
        "professor_counter": professor_counter,
        "course_counter": course_counter
    }
    _write_json(counters, COUNTERS_FILE)

def load_all():
    global student_counter, professor_counter, course_counter
    global students_db, professors_db, courses_db

    students_db.clear()
    professors_db.clear()
    courses_db.clear()

    counters_data = _read_json(COUNTERS_FILE)
    if isinstance(counters_data, dict):
        student_counter = max(counters_data.get("student_counter", 1), 1)
        professor_counter = max(counters_data.get("professor_counter", 1), 1)
        course_counter = max(counters_data.get("course_counter", 1), 1)
    else:
        student_counter = 1
        professor_counter = 1
        course_counter = 1

    students_list = _read_json(STUDENTS_FILE)
    for s_dict in students_list:
        try:
            student = Student(
                ID=int(s_dict["ID"]),
                first_name=s_dict["first_name"],
                last_name=s_dict["last_name"],
                student_number=str(s_dict["student_number"]),
                major=s_dict["major"],
                selected_courses=s_dict.get("selected_courses", [])
            )
            students_db[student.student_number] = student
        except (KeyError, ValueError):
            continue

    professors_list = _read_json(PROFESSORS_FILE)
    for p_dict in professors_list:
        try:
            professor = Professor(
                ID=int(p_dict["ID"]),
                first_name=p_dict["first_name"],
                last_name=p_dict["last_name"],
                personnel_code=p_dict["personnel_code"],
                department=p_dict["department"],
                courses=p_dict.get("courses", [])
            )
            professors_db[professor.personnel_code] = professor
        except (KeyError, ValueError):
            continue

    courses_list = _read_json(COURSES_FILE)
    for c_dict in courses_list:
        try:
            professor_code = c_dict.get("professor")
            professor_obj = professors_db.get(professor_code) if professor_code else None
            course = Course(
                id=c_dict["id"],
                title=c_dict["title"],
                code=c_dict["code"],
                unit=c_dict["unit"],
                capacity=c_dict["capacity"],
                major=c_dict["major"],
                professor=professor_obj,
                students=[str(s) for s in c_dict.get("students", [])]
            )
            courses_db[course.code] = course
        except (KeyError, ValueError):
            continue

def reset_storage():
    global student_counter, professor_counter, course_counter
    student_counter = 1
    professor_counter = 1
    course_counter = 1
    students_db.clear()
    professors_db.clear()
    courses_db.clear()

    _write_json([], STUDENTS_FILE)
    _write_json([], PROFESSORS_FILE)
    _write_json([], COURSES_FILE)

    counters = {
        "student_counter": 1,
        "professor_counter": 1,
        "course_counter": 1
    }
    _write_json(counters, COUNTERS_FILE)
