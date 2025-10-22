from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel


class EmployeeBase(BaseModel):
    id: int
    employee_number: str
    name: str
    email: str
    phone: str
    department_id: int
    position: str
    join_date: str
    status: str


class DepartmentBase(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None
    head_employee_id: Optional[int] = None


class EmployeeResponse(EmployeeBase):
    department_name: str


class EmployeeSearchParams(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None


class DepartmentResponse(DepartmentBase):
    parent_name: Optional[str] = None
    head_employee_name: Optional[str] = None
    employee_count: int


class DepartmentMemberResponse(BaseModel):
    department_id: int
    department_name: str
    employee_count: int
    members: List[EmployeeResponse]


class LeaveBalanceResponse(BaseModel):
    employee_id: int
    employee_name: str
    total_days: float
    used_days: float
    remaining_days: float


class LeaveCalendarItem(BaseModel):
    leave_id: int
    employee_id: int
    employee_number: str
    employee_name: str
    department: str
    leave_type: str
    start_date: str
    end_date: str
    days_count: float
    status: str


class LeaveCalendar(BaseModel):
    total_leaves: int
    leaves: List[LeaveCalendarItem]


class HeadcountStats(BaseModel):
    total_headcount: int
    by_department: Dict[str, int]
    by_position: Dict[str, int]
    active_employees: int


class JoinersStats(BaseModel):
    year: Optional[int] = None
    month: Optional[int] = None
    total_joiners: int
    by_year: Optional[Dict[int, int]] = None
    by_month: Optional[Dict[str, int]] = None


__all__ = [
    "EmployeeBase",
    "DepartmentBase",
    "EmployeeResponse",
    "EmployeeSearchParams",
    "DepartmentResponse",
    "DepartmentMemberResponse",
    "LeaveBalanceResponse",
    "LeaveCalendarItem",
    "LeaveCalendar",
    "HeadcountStats",
    "JoinersStats",
]
