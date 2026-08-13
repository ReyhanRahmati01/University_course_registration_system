from models.person import Person
from exceptions.custom_exceptions import InvalidFieldException

class Student(Person):
    def __init__(self, ID: int, first_name: str, last_name: str, student_number: str, major: str, selected_courses: list = None):
        super().__init__(ID, first_name, last_name)
        if not student_number or not major:
            raise InvalidFieldException("شماره دانشجویی و رشته تحصیلی باید وارد شوند و نمی‌توانند خالی باشند.")
        self.student_number = student_number
        self.major = major
        self.selected_courses = selected_courses if selected_courses is not None else []

    def select_course(self, course_code: str):
        if course_code not in self.selected_courses:
            self.selected_courses.append(course_code)

    def drop_course(self, course_code: str):
        if course_code in self.selected_courses:
            self.selected_courses.remove(course_code)

    def get_courses(self) -> list:
        return self.selected_courses

    def to_dict(self) -> dict:
        d = super().to_dict()
        d.update({
            "student_number": self.student_number,
            "major": self.major,
            "selected_courses": self.selected_courses
        })
        return d
