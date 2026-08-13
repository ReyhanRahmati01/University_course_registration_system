from models.person import Person
from exceptions.custom_exceptions import InvalidFieldException

class Professor(Person):
    def __init__(self, ID: int, first_name: str, last_name: str, personnel_code: str, department: str, courses: list = None):
        super().__init__(ID, first_name, last_name)
        if not personnel_code or not department:
            raise InvalidFieldException("شماره استادی و دانشکده باید وارد شوند و نمی‌توانند خالی باشند.")
        self.personnel_code = personnel_code
        self.department = department
        self.courses = courses if courses is not None else []

    def assign_course(self, course_code: str):
        if course_code not in self.courses:
            self.courses.append(course_code)

    def get_courses(self) -> list:
        return self.courses

    def to_dict(self) -> dict:
        d = super().to_dict()
        d.update({
            "personnel_code": self.personnel_code,
            "department": self.department,
            "courses": self.courses
        })
        return d
