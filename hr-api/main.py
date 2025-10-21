from __future__ import annotations

import sqlite3
from datetime import date
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from database import (
    calculate_leave_balance,
    get_department,
    get_department_members,
    get_departments,
    get_employee_by_id,
    get_employees,
    get_headcount_stats,
    get_joiners_stats,
    get_leave_calendar,
)
from models import (
    DepartmentMemberResponse,
    DepartmentResponse,
    EmployeeResponse,
    EmployeeSearchParams,
    HeadcountStats,
    JoinersStats,
    LeaveBalanceResponse,
    LeaveCalendarItem,
    LeaveCalendar,
)

app = FastAPI(
    title="HR API",
    description="HR API for LLM function calling - employee, department, and leave queries",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/employees", response_model=List[EmployeeResponse])
def search_employees(params: EmployeeSearchParams = Depends()) -> List[EmployeeResponse]:
    """Search for employees by name, department, or position."""
    try:
        employees = get_employees(params.name, params.department, params.position)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    print(f"[US1] search_employees filters={params.dict()} count={len(employees)}")
    return [EmployeeResponse(**employee) for employee in employees]


@app.get("/api/employees/{employee_id}", response_model=EmployeeResponse)
def read_employee(employee_id: int) -> EmployeeResponse:
    """Retrieve a single employee profile by unique identifier."""
    try:
        employee = get_employee_by_id(employee_id)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    print(f"[US1] read_employee employee_id={employee_id} found=True")
    return EmployeeResponse(**employee)


@app.get("/api/departments", response_model=List[DepartmentResponse])
def list_departments() -> List[DepartmentResponse]:
    """Return the department hierarchy including parent names and team leads."""
    try:
        departments = get_departments()
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    print(f"[US2] list_departments count={len(departments)}")
    return [DepartmentResponse(**department) for department in departments]


@app.get("/api/departments/{department_id}/members", response_model=DepartmentMemberResponse)
def list_department_members(department_id: int) -> DepartmentMemberResponse:
    """Return department details with member roster for the requested team."""
    try:
        department = get_department(department_id)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    if department is None:
        raise HTTPException(status_code=404, detail="Department not found")

    try:
        members = get_department_members(department_id)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    print(
        "[US2] list_department_members department_id=%s member_count=%s"
        % (department_id, len(members))
    )
    return DepartmentMemberResponse(
        department_id=department["id"],
        department_name=department["name"],
        employee_count=len(members),
        members=[EmployeeResponse(**member) for member in members],
    )


@app.get("/api/leaves/balance/{employee_id}", response_model=LeaveBalanceResponse)
def read_leave_balance(employee_id: int) -> LeaveBalanceResponse:
    """Calculate annual leave balance for the requested employee (year 2025)."""
    try:
        balance = calculate_leave_balance(employee_id)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    if balance is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    print(
        "[US3] read_leave_balance employee_id=%s used=%.2f remaining=%.2f"
        % (employee_id, balance["used_days"], balance["remaining_days"])
    )
    return LeaveBalanceResponse(**balance)


@app.get("/api/leaves/calendar", response_model=LeaveCalendar)
def read_leave_calendar(
    start_date: Optional[str] = Query(None, description="Start of leave date range (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End of leave date range (YYYY-MM-DD)"),
    department: Optional[str] = Query(None, description="Department name to filter leave records"),
) -> LeaveCalendar:
    """List leave records for a given date range and optional department filter."""
    parsed_start: Optional[date] = None
    parsed_end: Optional[date] = None
    if start_date:
        try:
            parsed_start = date.fromisoformat(start_date)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid start_date format") from exc
    if end_date:
        try:
            parsed_end = date.fromisoformat(end_date)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid end_date format") from exc
    if parsed_start and parsed_end and parsed_end < parsed_start:
        raise HTTPException(status_code=400, detail="end_date must be on or after start_date")

    try:
        leaves = get_leave_calendar(start_date, end_date, department)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc

    print(
        "[US4] read_leave_calendar start=%s end=%s department=%s count=%s"
        % (start_date, end_date, department, len(leaves))
    )
    return LeaveCalendar(
        total_leaves=len(leaves),
        leaves=[LeaveCalendarItem(**leave) for leave in leaves],
    )


@app.get("/api/stats/headcount", response_model=HeadcountStats)
def read_headcount_stats() -> HeadcountStats:
    """Retrieve headcount totals and grouped statistics by department and position."""
    try:
        stats = get_headcount_stats()
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    print(
        "[US5] read_headcount_stats total=%s departments=%s positions=%s"
        % (
            stats["total_headcount"],
            len(stats["by_department"]),
            len(stats["by_position"]),
        )
    )
    return HeadcountStats(**stats)


@app.get("/api/stats/joiners", response_model=JoinersStats)
def read_joiners_stats(
    year: Optional[int] = Query(None, description="Filter joiners by year"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Filter joiners by month (requires year)"),
) -> JoinersStats:
    """Return new joiner statistics by year and optional month."""
    if month is not None and year is None:
        raise HTTPException(status_code=400, detail="month filter requires year")

    try:
        stats = get_joiners_stats(year, month)
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    print(
        "[US5] read_joiners_stats year=%s month=%s total=%s"
        % (stats["year"], stats["month"], stats["total_joiners"])
    )
    return JoinersStats(**stats)

