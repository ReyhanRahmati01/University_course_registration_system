from exceptions.custom_exceptions import InvalidFieldException, ProfessorAlreadyAssignedException

class Course:
    def __init__(self, id: int, title: str, code: str, unit: int, capacity: int, major: str, professor=None, students: list = None):
        if not title or not code or not major:
            raise InvalidFieldException("عنوان، کد درس و رشته تحصیلی باید وارد شوند و نمی‌توانند خالی باشند.")
        self.id = id
        self.title = title
        self.code = code
        self.unit = unit
        self.capacity = capacity
        self.major = major
        self.professor = professor
        self.students = students if students is not None else []

    def is_full(self) -> bool:
        return len(self.students) >= self.capacity

    def add_student(self, student_number: str):
        if student_number not in self.students:
            self.students.append(student_number)

    def remove_student(self, student_number: str):
        if student_number in self.students:
            self.students.remove(student_number)

    def assign_professor(self, professor):
        if self.professor is not None and self.professor.ID == professor.ID:
            raise ProfessorAlreadyAssignedException("این درس قبلاً به این استاد اختصاص داده شده است!")
        if self.professor is not None and self.professor.ID != professor.ID:
            raise ProfessorAlreadyAssignedException("این درس به استاد دیگری اختصاص داده شده است!")
        self.professor = professor

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "code": self.code,
            "unit": self.unit,
            "capacity": self.capacity,
            "major": self.major,
            "professor": self.professor.personnel_code if self.professor else None,
            "students": self.students
        }
