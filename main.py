from contextlib import asynccontextmanager
import os
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

import data.storage as storage
from exceptions.custom_exceptions import CourseSelectionException
from routers.students import router as students_router
from routers.professors import router as professors_router
from routers.courses import router as courses_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    storage.load_all()
    yield
    storage.save_all()

app = FastAPI(title="سیستم انتخاب واحد دانشگاهی", lifespan=lifespan)

@app.exception_handler(CourseSelectionException)
def course_selection_exception_handler(request: Request, exc: CourseSelectionException):
    from exceptions.custom_exceptions import StudentNotFoundException, ProfessorNotFoundException, CourseNotFoundException
    status_code = 404 if isinstance(exc, (StudentNotFoundException, ProfessorNotFoundException, CourseNotFoundException)) else 400
    return JSONResponse(status_code=status_code, content={"detail": str(exc)})

FIELD_NAMES = {
    "first_name": "نام", "last_name": "نام خانوادگی",
    "student_number": "شماره دانشجویی", "major": "رشته",
    "personnel_code": "شماره پرسنلی", "department": "دانشکده",
    "title": "عنوان درس", "code": "کد درس",
    "unit": "تعداد واحد", "capacity": "ظرفیت", "id": "شناسه",
}

ERROR_MESSAGES = {
    "string_too_short": lambda ctx: f"باید حداقل {ctx.get('min_length', '')} کاراکتر باشد",
    "string_too_long": lambda ctx: f"باید حداکثر {ctx.get('max_length', '')} کاراکتر باشد",
    "int_too_small": lambda ctx: f"باید حداقل {ctx.get('ge', '')} باشد",
    "int_too_large": lambda ctx: f"باید حداکثر {ctx.get('le', '')} باشد",
    "missing": lambda ctx: "این فیلد الزامی است",
    "missing_field": lambda ctx: "این فیلد الزامی است",
    "string_type": lambda ctx: "باید متنی باشد",
    "int_type": lambda ctx: "باید عددی باشد",
    "int_parsing": lambda ctx: "باید عددی باشد",
    "int_parsing_size": lambda ctx: "باید عددی باشد",
    "too_short": lambda ctx: f"باید حداقل {ctx.get('min_length', '')} کاراکتر باشد",
    "too_long": lambda ctx: f"باید حداکثر {ctx.get('max_length', '')} کاراکتر باشد",
    "greater_than_equal": lambda ctx: f"باید حداقل {ctx.get('ge', '')} باشد",
    "less_than_equal": lambda ctx: f"باید حداکثر {ctx.get('le', '')} باشد",
    "value_error": lambda ctx: str(ctx.get("error", "")).replace("Value error, ", ""),
    "string_pattern_mismatch": lambda ctx: "فرمت وارد شده معتبر نیست",
    "enum": lambda ctx: "مقدار وارد شده مجاز نیست",
    "list_type": lambda ctx: "باید یک لیست باشد",
    "dict_type": lambda ctx: "باید یک دیکشنری باشد",
    "bool_type": lambda ctx: "باید بولین باشد",
    "float_type": lambda ctx: "باید عدد اعشاری باشد",
    "none_allowed": lambda ctx: "این فیلد باید خالی باشد",
}

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = err["loc"][-1] if err.get("loc") else ""
        name = FIELD_NAMES.get(field, field)
        err_type = err.get("type", "")
        ctx = err.get("ctx", {})
        translator = ERROR_MESSAGES.get(err_type)
        if translator:
            msg = translator(ctx)
        elif err_type == "value_error":
            raw = ctx.get("error", "")
            msg = str(raw).replace("Value error, ", "")
        else:
            msg = err.get("msg", "خطا")
        errors.append({"field": name, "message": msg})
    return JSONResponse(status_code=422, content={"detail": errors})

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students_router)
app.include_router(professors_router)
app.include_router(courses_router)

@app.get("/api/welcome")
def welcome_api():
    return {"message": "به سیستم انتخاب واحد دانشگاهی خوش آمدید!"}

@app.get("/summary")
@app.get("/api/summary")
def get_summary():
    students = list(storage.students_db.values())
    professors = list(storage.professors_db.values())
    courses = list(storage.courses_db.values())
    return {
        "total_students": len(students),
        "total_professors": len(professors),
        "total_courses": len(courses),
        "students": [s.to_dict() for s in students],
        "professors": [p.to_dict() for p in professors],
        "courses": [c.to_dict() for c in courses]
    }

@app.post("/api/reset")
def reset_database():
    storage.reset_storage()
    return {"message": "کل داده‌های سیستم با موفقیت بازنشانی شد."}

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")

@app.get("/")
def get_root(request: Request):
    accept = request.headers.get("accept", "")
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if "text/html" in accept and "application/json" not in accept and os.path.exists(index_path):
        return FileResponse(index_path, media_type="text/html")
    return {"message": "به سیستم انتخاب واحد دانشگاهی خوش آمدید"}

@app.get("/index.html")
def get_index():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path, media_type="text/html")
    return HTMLResponse("<h2>صفحه اصلی یافت نشد.</h2>")

@app.get("/script.js")
@app.get("/js/script.js")
def get_script_js():
    js_path = os.path.join(FRONTEND_DIR, "js", "script.js")
    if not os.path.exists(js_path):
        js_path = os.path.join(FRONTEND_DIR, "script.js")
    if os.path.exists(js_path):
        return FileResponse(js_path, media_type="application/javascript")
    return JSONResponse({"error": "فایل script.js یافت نشد"}, status_code=404)

if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
