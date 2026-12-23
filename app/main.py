from pathlib import Path
# from fastapi.responses import FileResponse
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import extract
from sqlalchemy.orm import Session 
from pydantic import BaseModel
from .llm import ask_llm
from .rag import search_rules

from . import models
from .database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="PayDesk AI")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class EmployeeIn(BaseModel):
    name: str
    phone: str | None = None
    monthly_salary: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/employees")
def add_employee(data: EmployeeIn, db: Session = Depends(get_db)):
    emp = models.Employee(**data.model_dump())
    db.add(emp)
    db.commit()
    db.refresh(emp)
    return emp


@app.get("/employees")
def list_employees(db: Session = Depends(get_db)):
    return db.query(models.Employee).all()

from datetime import date


class AttendanceIn(BaseModel):
    employee_id: int
    date: date
    status: str
    overtime_hours: float = 0


@app.post("/attendance")
def mark_attendance(data: AttendanceIn, db: Session = Depends(get_db)):
    row = models.Attendance(**data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@app.get("/salary/{employee_id}")
def calculate_salary(employee_id: int, year: int, month: int, db: Session = Depends(get_db)):
    emp = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    rows = db.query(models.Attendance).filter(
        models.Attendance.employee_id == employee_id,
        extract("year", models.Attendance.date) == year,
        extract("month", models.Attendance.date) == month,
    ).all()

    present = sum(1 for r in rows if r.status == "present")
    half = sum(1 for r in rows if r.status == "half-day")
    overtime = sum(r.overtime_hours or 0 for r in rows)

    per_day = emp.monthly_salary / 30
    paid_days = present + 0.5 * half
    base_pay = per_day * paid_days
    overtime_pay = (per_day / 8) * overtime * 2

    return {
        "employee": emp.name,
        "paid_days": paid_days,
        "overtime_hours": overtime,
        "base_pay": round(base_pay, 2),
        "overtime_pay": round(overtime_pay, 2),
        "total": round(base_pay + overtime_pay, 2),
    }

class AskIn(BaseModel):
    question: str
    year: int
    month: int


@app.post("/ask")
def ask(data: AskIn, db: Session = Depends(get_db)):
    employees = db.query(models.Employee).all()
    summary = [calculate_salary(e.id, data.year, data.month, db) for e in employees]
    rules = search_rules(data.question)
    rules_text = "\n".join(r["text"] for r in rules) or "कोई प्रासंगिक नियम नहीं मिला"
    system = (
        "तुम PayDesk AI हो, छोटे बिज़नेस मालिक के असिस्टेंट। "
        "सिर्फ़ नीचे दिए सैलरी डेटा और श्रम नियमों से, सरल हिंदी में जवाब दो। "
        "अगर सवाल श्रम नियमों (PF, ESI, ओवरटाइम, ग्रेच्युटी आदि) का है और नीचे नियम नहीं मिले, "
        "तो साफ़ बोलो कि मेरे पास इसकी जानकारी नहीं है। अपने मन से नियम या आँकड़े मत बनाओ। "
        f"सैलरी डेटा: {summary} "
        f"श्रम नियम: {rules_text}"
    )
    return {
        "answer": ask_llm(system, data.question),
        "sources": [{"topic": r["topic"], "distance": r["distance"]} for r in rules],
    }

STATIC_DIR = Path(__file__).parent / "static"


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")