from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Employee, User
from security.permissions import require_roles

router = APIRouter(prefix="/employees", tags=["employees"])
hr_only = require_roles("hr", "admin")


class EmployeeIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=120)
    department: str = Field(min_length=1, max_length=50)
    designation: str = Field(min_length=1, max_length=80)
    salary: float = Field(gt=0)
    leave_balance: int = Field(20, ge=0)
    username: str | None = None


class EmployeeOut(EmployeeIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


def find(db: Session, employee_id: int) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(404, "Employee not found")
    return employee


def save(db: Session, employee: Employee) -> Employee:
    try:
        db.add(employee)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already exists")
    db.refresh(employee)
    return employee


@router.get("", response_model=list[EmployeeOut])
def list_all(user: User = Depends(hr_only), db: Session = Depends(get_db)):
    return db.query(Employee).order_by(Employee.id).all()


@router.get("/{employee_id}", response_model=EmployeeOut)
def get_one(employee_id: int, user: User = Depends(hr_only), db: Session = Depends(get_db)):
    return find(db, employee_id)


@router.post("", response_model=EmployeeOut, status_code=201)
def create(body: EmployeeIn, user: User = Depends(hr_only), db: Session = Depends(get_db)):
    return save(db, Employee(**body.model_dump()))


@router.put("/{employee_id}", response_model=EmployeeOut)
def update(employee_id: int, body: EmployeeIn, user: User = Depends(hr_only), db: Session = Depends(get_db)):
    employee = find(db, employee_id)
    for key, value in body.model_dump().items():
        setattr(employee, key, value)
    return save(db, employee)


@router.delete("/{employee_id}", status_code=204)
def delete(employee_id: int, user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    db.delete(find(db, employee_id))
    db.commit()
