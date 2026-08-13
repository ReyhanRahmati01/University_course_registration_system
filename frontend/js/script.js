async function apiCall(path, method = "GET", body = null) {
    const url = path;
    try {
        const opts = {
            method,
            headers: {
                "Accept": "application/json"
            }
        };
        if (body) {
            opts.headers["Content-Type"] = "application/json";
            opts.body = JSON.stringify(body);
        }
        const res = await fetch(url, opts);
        const data = await res.json().catch(() => ({}));
        return { ok: res.ok, data };
    } catch {
        return { ok: false, data: { detail: "خطا در ارتباط با سرور" } };
    }
}

function extractError(data) {
    if (!data || !data.detail) return "خطای ناشناخته";
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) {
        return data.detail.map(err => {
            if (err.field && err.message) return err.field + ": " + err.message;
            const fieldNames = {
                first_name: "نام", last_name: "نام خانوادگی",
                student_number: "شماره دانشجویی", major: "رشته",
                personnel_code: "شماره پرسنلی", department: "دانشکده",
                title: "عنوان درس", code: "کد درس",
                unit: "تعداد واحد", capacity: "ظرفیت"
            };
            const field = err.loc ? err.loc[err.loc.length - 1] : "";
            const name = fieldNames[field] || field;
            return name + ": " + (err.msg || "خطا");
        }).join("\n");
    }
    return "خطای ناشناخته";
}

function showMsg(id, text, isOk) {
    const el = document.getElementById(id);
    if (el) {
        el.innerText = text;
        el.style.color = isOk ? "green" : "red";
    }
}

function renderTable(selector, items, cols, deleteFn, editFn) {
    const tbody = document.querySelector(selector + " tbody");
    if (tbody) {
        tbody.innerHTML = (items || []).map(item => {
            const cells = cols.map(c => `<td>${item[c] || ''}</td>`).join('');
            let actions = '';
            if (editFn) actions += `<button onclick="${editFn}('${item[cols[0]]}')">ویرایش</button> `;
            if (deleteFn) actions += `<button onclick="${deleteFn}('${item[cols[0]]}')">حذف</button>`;
            const actTd = actions ? `<td>${actions}</td>` : '';
            return `<tr>${cells}${actTd}</tr>`;
        }).join('');
    }
}

let editingStudent = null;
let editingProfessor = null;
let editingCourse = null;

function setEditMode(submitBtnId, cancelBtnId) {
    document.getElementById(submitBtnId).textContent = "ذخیره تغییرات";
    document.getElementById(cancelBtnId).style.display = "";
}

async function editStudent(id) {
    const { ok, data } = await apiCall("/students/" + id);
    if (!ok) return showMsg("msg-student", extractError(data), false);

    editingStudent = id;
    document.getElementById("st-first-name").value = data.first_name;
    document.getElementById("st-last-name").value = data.last_name;
    document.getElementById("st-number").value = data.student_number;
    document.getElementById("st-major").value = data.major;
    setEditMode("btn-student-submit", "btn-student-cancel");
    showMsg("msg-student", `در حال ویرایش: ${data.first_name} ${data.last_name}`, true);
}

function cancelStudentEdit() {
    editingStudent = null;
    document.getElementById("btn-student-submit").textContent = "ثبت دانشجو";
    document.getElementById("btn-student-cancel").style.display = "none";
    document.getElementById("form-student").reset();
}

async function editProfessor(id) {
    const { ok, data } = await apiCall("/professors/" + id);
    if (!ok) return showMsg("msg-professor", extractError(data), false);

    editingProfessor = id;
    document.getElementById("prof-first-name").value = data.first_name;
    document.getElementById("prof-last-name").value = data.last_name;
    document.getElementById("prof-code").value = data.personnel_code;
    document.getElementById("prof-department").value = data.department;
    setEditMode("btn-professor-submit", "btn-professor-cancel");
    showMsg("msg-professor", `در حال ویرایش: ${data.first_name} ${data.last_name}`, true);
}

function cancelProfessorEdit() {
    editingProfessor = null;
    document.getElementById("btn-professor-submit").textContent = "ثبت استاد";
    document.getElementById("btn-professor-cancel").style.display = "none";
    document.getElementById("form-professor").reset();
}

async function editCourse(id) {
    const { ok, data } = await apiCall("/courses/" + id);
    if (!ok) return showMsg("msg-course", extractError(data), false);

    editingCourse = id;
    document.getElementById("course-title").value = data.title;
    document.getElementById("course-code").value = data.code;
    document.getElementById("course-unit").value = data.unit;
    document.getElementById("course-capacity").value = data.capacity;
    document.getElementById("course-major").value = data.major;
    setEditMode("btn-course-submit", "btn-course-cancel");
    showMsg("msg-course", `در حال ویرایش: ${data.title}`, true);
}

function cancelCourseEdit() {
    editingCourse = null;
    document.getElementById("btn-course-submit").textContent = "ثبت درس";
    document.getElementById("btn-course-cancel").style.display = "none";
    document.getElementById("form-course").reset();
}

async function loadSummary() {
    const { ok, data } = await apiCall("/summary");
    if (ok) {
        document.getElementById("sum-students").innerText = data.total_students ?? 0;
        document.getElementById("sum-professors").innerText = data.total_professors ?? 0;
        document.getElementById("sum-courses").innerText = data.total_courses ?? 0;
    }
}

document.getElementById("btn-refresh-summary")?.addEventListener("click", loadSummary);

async function loadStudents() {
    const { ok, data } = await apiCall("/students/");
    if (ok) {
        renderTable("#tbl-students", data, ["student_number", "first_name", "last_name", "major"], "deleteStudent", "editStudent");
        loadSummary();
    }
}

async function deleteStudent(id) {
    if (!confirm("آیا از حذف این دانشجو مطمئن هستید؟")) return;
    const { ok, data } = await apiCall("/students/" + id, "DELETE");
    showMsg("msg-student", ok ? "دانشجو با موفقیت حذف شد." : extractError(data), ok);
    if (ok) loadStudents();
}

document.getElementById("form-student")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = {
        first_name: document.getElementById("st-first-name").value,
        last_name: document.getElementById("st-last-name").value,
        student_number: document.getElementById("st-number").value.trim(),
        major: document.getElementById("st-major").value
    };
    let resp;
    if (editingStudent) {
        resp = await apiCall("/students/" + editingStudent, "PUT", body);
    } else {
        resp = await apiCall("/students/", "POST", body);
    }
    const { ok, data } = resp;
    showMsg("msg-student", ok ? (editingStudent ? "دانشجو با موفقیت ویرایش شد." : "دانشجو با موفقیت ثبت شد.") : extractError(data), ok);
    if (ok) {
        cancelStudentEdit();
        loadStudents();
    }
});
document.getElementById("btn-student-cancel")?.addEventListener("click", () => {
    cancelStudentEdit();
    showMsg("msg-student", "ویرایش لغو شد.", true);
});
document.getElementById("btn-get-students")?.addEventListener("click", loadStudents);

async function loadProfessors() {
    const { ok, data } = await apiCall("/professors/");
    if (ok) {
        renderTable("#tbl-professors", data, ["personnel_code", "first_name", "last_name", "department"], "deleteProfessor", "editProfessor");
        loadSummary();
    }
}

async function deleteProfessor(id) {
    if (!confirm("آیا از حذف این استاد مطمئن هستید؟")) return;
    const { ok, data } = await apiCall("/professors/" + id, "DELETE");
    showMsg("msg-professor", ok ? "استاد با موفقیت حذف شد." : extractError(data), ok);
    if (ok) loadProfessors();
}

document.getElementById("form-professor")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = {
        first_name: document.getElementById("prof-first-name").value,
        last_name: document.getElementById("prof-last-name").value,
        personnel_code: document.getElementById("prof-code").value.trim(),
        department: document.getElementById("prof-department").value
    };
    let resp;
    if (editingProfessor) {
        resp = await apiCall("/professors/" + editingProfessor, "PUT", body);
    } else {
        resp = await apiCall("/professors/", "POST", body);
    }
    const { ok, data } = resp;
    showMsg("msg-professor", ok ? (editingProfessor ? "استاد با موفقیت ویرایش شد." : "استاد با موفقیت ثبت شد.") : extractError(data), ok);
    if (ok) {
        cancelProfessorEdit();
        loadProfessors();
    }
});
document.getElementById("btn-professor-cancel")?.addEventListener("click", () => {
    cancelProfessorEdit();
    showMsg("msg-professor", "ویرایش لغو شد.", true);
});
document.getElementById("btn-get-professors")?.addEventListener("click", loadProfessors);

async function loadCourses() {
    const { ok, data } = await apiCall("/courses/");
    if (ok) {
        renderTable("#tbl-courses", data, ["code", "title", "unit", "capacity"], "deleteCourse", "editCourse");
        loadSummary();
    }
}

async function deleteCourse(id) {
    if (!confirm("آیا از حذف این درس مطمئن هستید؟")) return;
    const { ok, data } = await apiCall("/courses/" + id, "DELETE");
    showMsg("msg-course", ok ? "درس با موفقیت حذف شد." : extractError(data), ok);
    if (ok) loadCourses();
}

document.getElementById("form-course")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const body = {
        title: document.getElementById("course-title").value,
        code: document.getElementById("course-code").value.trim(),
        unit: parseInt(document.getElementById("course-unit").value),
        capacity: parseInt(document.getElementById("course-capacity").value),
        major: document.getElementById("course-major").value
    };
    let resp;
    if (editingCourse) {
        resp = await apiCall("/courses/" + editingCourse, "PUT", body);
    } else {
        resp = await apiCall("/courses/", "POST", body);
    }
    const { ok, data } = resp;
    showMsg("msg-course", ok ? (editingCourse ? "درس با موفقیت ویرایش شد." : "درس با موفقیت ثبت شد.") : extractError(data), ok);
    if (ok) {
        cancelCourseEdit();
        loadCourses();
    }
});
document.getElementById("btn-course-cancel")?.addEventListener("click", () => {
    cancelCourseEdit();
    showMsg("msg-course", "ویرایش لغو شد.", true);
});
document.getElementById("btn-get-courses")?.addEventListener("click", loadCourses);

async function handleSelection(method, defaultMsg) {
    const stId = document.getElementById("sel-student-id").value.trim();
    const cId = document.getElementById("sel-course-id").value.trim();
    if (!stId || !cId) return showMsg("msg-selection", "لطفاً شماره دانشجویی و کد درس را وارد کنید.", false);

    const { ok, data } = await apiCall(`/students/${stId}/courses/${cId}`, method);
    showMsg("msg-selection", ok ? (data.message || defaultMsg) : extractError(data), ok);
    if (ok) loadSummary();
}

document.getElementById("btn-select-course")?.addEventListener("click", () => handleSelection("POST", "درس با موفقیت انتخاب شد."));
document.getElementById("btn-remove-course")?.addEventListener("click", () => handleSelection("DELETE", "درس با موفقیت حذف شد."));

document.getElementById("btn-assign-course")?.addEventListener("click", async () => {
    const profId = document.getElementById("assign-prof-id").value;
    const cId = document.getElementById("assign-course-id").value;
    if (!profId || !cId) return showMsg("msg-assign", "لطفاً شماره استادی و کد درس را وارد کنید.", false);

    const { ok, data } = await apiCall(`/professors/${profId}/courses/${cId}`, "POST");
    showMsg("msg-assign", ok ? (data.message || "درس با موفقیت به استاد تخصیص داده شد.") : extractError(data), ok);
    if (ok) loadSummary();
});

document.getElementById("btn-change-professor")?.addEventListener("click", async () => {
    const cId = document.getElementById("change-course-id").value;
    const profId = document.getElementById("change-prof-id").value;
    if (!cId || !profId) return showMsg("msg-change", "لطفاً کد درس و کد پرسنلی استاد جدید را وارد کنید.", false);

    const { ok, data } = await apiCall(`/courses/${cId}/professor/${profId}`, "POST");
    showMsg("msg-change", ok ? (data.message || "استاد درس با موفقیت تعویض شد.") : extractError(data), ok);
    if (ok) loadSummary();
});

document.getElementById("btn-show-st-courses")?.addEventListener("click", async () => {
    const stId = document.getElementById("st-courses-id").value.trim();
    if (!stId) return showMsg("msg-st-courses", "لطفاً شماره دانشجویی را وارد کنید.", false);

    const { ok, data } = await apiCall(`/students/${stId}/courses`);
    if (ok) {
        if (!data.length) return showMsg("msg-st-courses", "هیچ درسی برای این دانشجو یافت نشد.", true);
        showMsg("msg-st-courses", "لیست دروس دریافت شد.", true);
        renderTable("#tbl-st-courses", data, ["code", "title", "unit", "capacity"]);
    } else {
        showMsg("msg-st-courses", extractError(data), false);
    }
});

document.getElementById("btn-show-prof-courses")?.addEventListener("click", async () => {
    const profId = document.getElementById("prof-courses-id").value.trim();
    if (!profId) return showMsg("msg-prof-courses", "لطفاً شماره استادی را وارد کنید.", false);

    const { ok, data } = await apiCall(`/professors/${profId}/courses`);
    if (ok) {
        if (!data.length) return showMsg("msg-prof-courses", "هیچ درسی برای این استاد یافت نشد.", true);
        showMsg("msg-prof-courses", "لیست دروس دریافت شد.", true);
        renderTable("#tbl-prof-courses", data, ["code", "title", "unit", "capacity"]);
    } else {
        showMsg("msg-prof-courses", extractError(data), false);
    }
});

async function loadInitialData() {
    const { ok, data } = await apiCall("/api/welcome");
    if (ok && data.message) {
        const el = document.getElementById("welcome-message");
        if (el) el.innerText = data.message;
    }
    loadSummary();
    loadStudents();
    loadProfessors();
    loadCourses();
}

document.addEventListener("DOMContentLoaded", loadInitialData);
