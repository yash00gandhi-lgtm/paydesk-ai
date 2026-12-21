from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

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