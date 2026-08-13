class CourseSelectionException(Exception):
    pass

class InvalidFieldException(CourseSelectionException, ValueError):
    pass

class StudentNotFoundException(CourseSelectionException):
    pass

class DuplicateStudentException(CourseSelectionException):
    pass

class ProfessorNotFoundException(CourseSelectionException):
    pass

class DuplicateProfessorException(CourseSelectionException):
    pass

class CourseNotFoundException(CourseSelectionException):
    pass

class DuplicateCourseException(CourseSelectionException):
    pass

class CourseFullException(CourseSelectionException):
    pass

class CourseAlreadySelectedException(CourseSelectionException):
    pass

class CourseNotSelectedException(CourseSelectionException):
    pass

class ProfessorAlreadyAssignedException(CourseSelectionException):
    pass
