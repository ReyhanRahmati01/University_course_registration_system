from exceptions.custom_exceptions import InvalidFieldException

class Person:
    def __init__(self, ID: int, first_name: str, last_name: str):
        if not ID or not first_name or not last_name:
            raise InvalidFieldException("تمام فیلدها (شناسه، نام، نام خانوادگی) باید وارد شوند و نمی‌توانند خالی باشند.")
        self.ID = ID
        self.first_name = first_name
        self.last_name = last_name

    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def to_dict(self) -> dict:
        return {
            "ID": self.ID,
            "first_name": self.first_name,
            "last_name": self.last_name
        }
