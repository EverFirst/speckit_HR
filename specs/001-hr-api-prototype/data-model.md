# Data Model: HR API for LLM Function Calling

**Date**: 2025-10-21
**Feature**: HR API Prototype
**Source**: Derived from spec.md entities and functional requirements

## Overview

This document defines the database schema and Pydantic models for the HR API prototype. The design uses 3 core tables (employees, departments, leaves) with simple relationships optimized for read-only queries.

## Database Schema (SQLite)

### Table: employees

Stores employee information including contact details and employment status.

```sql
CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_number TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    department_id INTEGER NOT NULL,
    position TEXT NOT NULL CHECK(position IN ('사원', '대리', '과장', '차장', '부장')),
    join_date TEXT NOT NULL,  -- ISO format: YYYY-MM-DD
    status TEXT NOT NULL CHECK(status IN ('active', 'resigned', 'terminated')),
    FOREIGN KEY (department_id) REFERENCES departments(id)
);
```

**Fields**:
- `id`: Auto-increment integer primary key
- `employee_number`: Unique identifier (e.g., "EMP001"), used for external references
- `name`: Full name in Korean (e.g., "김철수")
- `email`: Company email (e.g., "kimcs@company.com")
- `phone`: Korean mobile format (e.g., "010-1234-5678")
- `department_id`: Foreign key to departments table
- `position`: Korean position title (사원/대리/과장/차장/부장)
- `join_date`: Employee start date (YYYY-MM-DD format)
- `status`: Employment status (active, resigned, terminated)

**Constraints**:
- `employee_number` must be unique
- `position` must be one of 5 valid Korean titles
- `status` must be one of 3 valid statuses
- `department_id` must reference existing department

**Sample Data**:
- 20 employees total
- Distribution: 사원(5), 대리(6), 과장(5), 차장(3), 부장(1)
- All with status='active' for demo purposes
- Join dates ranging from 2015-2025

---

### Table: departments

Stores organizational structure with parent-child hierarchy.

```sql
CREATE TABLE departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    parent_id INTEGER,  -- NULL for top-level departments
    head_employee_id INTEGER,  -- Team leader
    FOREIGN KEY (parent_id) REFERENCES departments(id),
    FOREIGN KEY (head_employee_id) REFERENCES employees(id)
);
```

**Fields**:
- `id`: Auto-increment integer primary key
- `name`: Department name in Korean (e.g., "개발팀", "마케팅팀")
- `parent_id`: Parent department ID (NULL for top-level), allows hierarchy
- `head_employee_id`: Employee ID of department head/team leader

**Constraints**:
- `name` must be unique
- `parent_id` can be NULL (for top-level departments)
- Maximum hierarchy depth: 2 levels (per spec assumptions)
- `head_employee_id` should reference valid employee

**Sample Data**:
- 5 departments total
- Structure: 1 parent (경영지원팀) + 4 children (개발팀, 마케팅팀, 영업팀, 인사팀)
- Each department has a designated head employee

**Hierarchy Example**:
```
경영지원팀 (parent_id=NULL)
├── 개발팀 (parent_id=1)
├── 마케팅팀 (parent_id=1)
├── 영업팀 (parent_id=1)
└── 인사팀 (parent_id=1)
```

---

### Table: leaves

Stores leave/vacation records with dates and approval status.

```sql
CREATE TABLE leaves (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    leave_type TEXT NOT NULL CHECK(leave_type IN ('연차', '반차', '병가')),
    start_date TEXT NOT NULL,  -- ISO format: YYYY-MM-DD
    end_date TEXT NOT NULL,    -- ISO format: YYYY-MM-DD
    days_count REAL NOT NULL,  -- Full days (1.0 for 연차, 0.5 for 반차)
    status TEXT NOT NULL CHECK(status IN ('승인', '신청')),
    year INTEGER NOT NULL,     -- Year for balance calculation (e.g., 2025)
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);
```

**Fields**:
- `id`: Auto-increment integer primary key
- `employee_id`: Foreign key to employees table
- `leave_type`: Type of leave (연차=annual, 반차=half-day, 병가=sick)
- `start_date`: Leave start date (YYYY-MM-DD)
- `end_date`: Leave end date (YYYY-MM-DD, same as start for single day)
- `days_count`: Number of days (1.0 for full day, 0.5 for half day)
- `status`: Approval status (승인=approved, 신청=pending)
- `year`: Year for grouping/balance calculation

**Constraints**:
- `leave_type` must be one of 3 valid types
- `status` must be either 승인 or 신청
- `end_date` must be >= `start_date`
- `days_count` should match leave_type (1.0 for 연차/병가, 0.5 for 반차)

**Sample Data**:
- 30 leave records total
- Mix of past and future dates
- Mix of approved (승인) and pending (신청)
- All records for year 2025
- Some employees have multiple leaves, some have none

**Business Rules**:
- Only approved leaves (status='승인') count toward used days in balance calculation
- Leave balance: total=15, used=SUM(days_count WHERE status='승인' AND year=2025), remaining=15-used
- Default 15 days per employee per year (not pro-rated for mid-year joiners)

---

## Pydantic Models (API Request/Response)

### Employee Models

```python
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date

class EmployeeBase(BaseModel):
    employee_number: str
    name: str
    email: str  # Or EmailStr for validation
    phone: str
    department: str  # Department name (not ID)
    position: str
    join_date: date
    status: str

class EmployeeSearchParams(BaseModel):
    """Query parameters for employee search"""
    name: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None

class EmployeeResponse(EmployeeBase):
    """Response model for employee data"""
    id: int

    class Config:
        from_attributes = True  # Enables ORM mode for sqlite3.Row
```

---

### Department Models

```python
class DepartmentBase(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None
    parent_name: Optional[str] = None
    head_employee_id: Optional[int] = None
    head_employee_name: Optional[str] = None
    employee_count: int

class DepartmentResponse(DepartmentBase):
    """Response model for department data with hierarchy"""
    pass

class DepartmentMemberResponse(BaseModel):
    """Response for department members list"""
    department_name: str
    employee_count: int
    members: list[EmployeeBase]
```

---

### Leave Models

```python
class LeaveBalanceResponse(BaseModel):
    """Response model for leave balance"""
    employee_id: int
    employee_number: str
    name: str
    year: int
    total_days: int  # Default 15
    used_days: float  # Sum of approved leaves
    remaining_days: float  # Calculated: total - used

class LeaveCalendarItem(BaseModel):
    """Single leave record in calendar"""
    leave_id: int
    employee_id: int
    employee_number: str
    employee_name: str
    department: str
    leave_type: str  # 연차/반차/병가
    start_date: date
    end_date: date
    days_count: float
    status: str  # 승인/신청

class LeaveCalendarParams(BaseModel):
    """Query parameters for leave calendar"""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    department: Optional[str] = None

class LeaveCalendarResponse(BaseModel):
    """Response model for leave calendar"""
    filters: LeaveCalendarParams
    total_leaves: int
    leaves: list[LeaveCalendarItem]
```

---

### Statistics Models

```python
class HeadcountStats(BaseModel):
    """Response model for headcount statistics"""
    total_headcount: int
    by_department: dict[str, int]  # {"개발팀": 5, "마케팅팀": 3, ...}
    by_position: dict[str, int]    # {"사원": 5, "대리": 6, ...}
    active_employees: int

class JoinersStats(BaseModel):
    """Response model for new joiners statistics"""
    year: Optional[int] = None
    month: Optional[int] = None
    total_joiners: int
    by_year: Optional[dict[int, int]] = None    # {2023: 5, 2024: 8, 2025: 7}
    by_month: Optional[dict[str, int]] = None   # {"2025-01": 2, "2025-02": 1, ...}
```

---

## Relationships

```
employees.department_id ──→ departments.id
departments.parent_id ──→ departments.id (self-reference)
departments.head_employee_id ──→ employees.id
leaves.employee_id ──→ employees.id
```

**Cascade Behavior** (for prototype - not enforced in SQLite):
- If department deleted: Employees become orphaned (edge case documented in spec)
- If employee deleted: Leaves remain (but employee deletion is out of scope)
- No ON DELETE CASCADE configured (read-only API)

---

## Indexes

**Default Indexes** (created automatically by SQLite):
- PRIMARY KEY on `id` columns (all tables)
- UNIQUE index on `employees.employee_number`
- UNIQUE index on `departments.name`

**Additional Indexes** (not needed for prototype):
- None - 20 employees is too small to benefit from indexes
- If scaling: Add index on `employees.name` for LIKE queries
- If scaling: Add index on foreign keys (department_id, employee_id)

---

## Validation Rules

### Employee Validation
- `position` ∈ {사원, 대리, 과장, 차장, 부장}
- `status` ∈ {active, resigned, terminated}
- `join_date` format: YYYY-MM-DD
- `email` format: valid email (optional EmailStr validation)
- `phone` format: 010-XXXX-XXXX (Korean mobile)

### Department Validation
- `name` must be unique
- `parent_id` must reference existing department (or NULL)
- `head_employee_id` must reference existing employee
- Maximum hierarchy depth: 2 levels (enforced in seed data)

### Leave Validation
- `leave_type` ∈ {연차, 반차, 병가}
- `status` ∈ {승인, 신청}
- `end_date` >= `start_date`
- `days_count` consistency: 반차=0.5, 연차/병가=1.0 (or multi-day)
- `year` must match year extracted from `start_date`

---

## Calculated Fields

### Employee Count (per department)
```sql
SELECT COUNT(*) FROM employees WHERE department_id = ?
```

### Leave Balance (per employee)
```sql
-- Used days (approved leaves only)
SELECT COALESCE(SUM(days_count), 0)
FROM leaves
WHERE employee_id = ? AND year = 2025 AND status = '승인'

-- Remaining = 15 - used
```

### Headcount by Department
```sql
SELECT d.name, COUNT(e.id)
FROM departments d
LEFT JOIN employees e ON d.id = e.department_id
GROUP BY d.name
```

---

## Data Integrity Considerations

**Enforced** (via SQLite):
- Primary keys (uniqueness)
- Foreign keys (referential integrity)
- CHECK constraints (valid values for position, status, leave_type)
- NOT NULL constraints (required fields)

**Not Enforced** (business logic in Python):
- Leave balance not exceeding 15 days (read-only API, no enforcement needed)
- Department hierarchy depth (enforced in seed data only)
- Circular department references (prevented by careful seed data design)

**Edge Cases** (documented in spec):
- Orphaned employees (department deleted) - return error or show "Unknown"
- Mid-year joiners with full 15 days (per assumption: not pro-rated)
- Concurrent requests (SQLite handles with locking)

---

## Summary

**Tables**: 3 (employees, departments, leaves)
**Pydantic Models**: 11 (request/response models for all endpoints)
**Relationships**: 4 foreign keys (including self-reference)
**Sample Data**: 20 employees, 5 departments, 30 leaves
**Validation**: CHECK constraints + Pydantic validation
**Calculated Fields**: Employee count, leave balance, headcount stats

**Ready for Phase 1 Contracts**: Data model finalized, proceed to API endpoint definitions.
