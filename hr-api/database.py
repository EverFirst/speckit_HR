from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

DB_PATH = Path(__file__).resolve().parent / "hr_data.db"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def initialize_schema() -> None:
    """Create core tables if they do not already exist."""
    schema = """
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_number TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        department_id INTEGER NOT NULL,
        position TEXT NOT NULL CHECK(position IN ('사원', '대리', '과장', '차장', '부장')),
        join_date TEXT NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('active', 'resigned', 'terminated')),
        FOREIGN KEY (department_id) REFERENCES departments(id)
    );

    CREATE TABLE IF NOT EXISTS departments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        parent_id INTEGER,
        head_employee_id INTEGER,
        FOREIGN KEY (parent_id) REFERENCES departments(id),
        FOREIGN KEY (head_employee_id) REFERENCES employees(id)
    );

    CREATE TABLE IF NOT EXISTS leaves (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        leave_type TEXT NOT NULL CHECK(leave_type IN ('연차', '반차', '병가')),
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        days_count REAL NOT NULL,
        status TEXT NOT NULL CHECK(status IN ('승인', '신청')),
        year INTEGER NOT NULL,
        FOREIGN KEY (employee_id) REFERENCES employees(id)
    );
    """
    with get_connection() as conn:
        conn.executescript(schema)
        conn.commit()


def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {key: row[key] for key in row.keys()}


def get_employees(
    name: Optional[str] = None,
    department: Optional[str] = None,
    position: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Return employees filtered by optional criteria."""
    query = """
    SELECT
        e.id,
        e.employee_number,
        e.name,
        e.email,
        e.phone,
        e.department_id,
        d.name AS department_name,
        e.position,
        e.join_date,
        e.status
    FROM employees e
    JOIN departments d ON e.department_id = d.id
    WHERE 1=1
    """
    params: List[Any] = []

    if name:
        query += " AND e.name LIKE ?"
        params.append(f"%{name}%")
    if department:
        query += " AND d.name = ?"
        params.append(department)
    if position:
        query += " AND e.position = ?"
        params.append(position)

    query += " ORDER BY e.id"

    with get_connection() as conn:
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]


def get_employee_by_id(employee_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            SELECT
                e.id,
                e.employee_number,
                e.name,
                e.email,
                e.phone,
                e.department_id,
                d.name AS department_name,
                e.position,
                e.join_date,
                e.status
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            WHERE e.id = ?
            """,
            (employee_id,),
        )
        row = cursor.fetchone()
        return row_to_dict(row) if row else None


def calculate_employee_count(department_id: int) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT COUNT(*) AS employee_count FROM employees WHERE department_id = ?",
            (department_id,),
        )
        row = cursor.fetchone()
        return int(row["employee_count"] if row else 0)


def get_departments() -> List[Dict[str, Any]]:
    query = """
    SELECT
        d.id,
        d.name,
        d.parent_id,
        parent.name AS parent_name,
        d.head_employee_id,
        head.name AS head_employee_name
    FROM departments d
    LEFT JOIN departments parent ON d.parent_id = parent.id
    LEFT JOIN employees head ON d.head_employee_id = head.id
    ORDER BY d.id
    """
    with get_connection() as conn:
        cursor = conn.execute(query)
        rows = cursor.fetchall()

    departments: List[Dict[str, Any]] = []
    for row in rows:
        record = row_to_dict(row)
        record["employee_count"] = calculate_employee_count(int(record["id"]))
        departments.append(record)
    return departments


def get_department(department_id: int) -> Optional[Dict[str, Any]]:
    query = """
    SELECT
        d.id,
        d.name,
        d.parent_id,
        parent.name AS parent_name,
        d.head_employee_id,
        head.name AS head_employee_name
    FROM departments d
    LEFT JOIN departments parent ON d.parent_id = parent.id
    LEFT JOIN employees head ON d.head_employee_id = head.id
    WHERE d.id = ?
    """
    with get_connection() as conn:
        cursor = conn.execute(query, (department_id,))
        row = cursor.fetchone()
        if row is None:
            return None

    record = row_to_dict(row)
    record["employee_count"] = calculate_employee_count(department_id)
    return record


def get_department_members(department_id: int) -> List[Dict[str, Any]]:
    query = """
    SELECT
        e.id,
        e.employee_number,
        e.name,
        e.email,
        e.phone,
        e.department_id,
        d.name AS department_name,
        e.position,
        e.join_date,
        e.status
    FROM employees e
    JOIN departments d ON e.department_id = d.id
    WHERE e.department_id = ?
    ORDER BY e.name
    """
    with get_connection() as conn:
        cursor = conn.execute(query, (department_id,))
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]


def calculate_leave_balance(employee_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        employee_cursor = conn.execute(
            "SELECT id, name FROM employees WHERE id = ?",
            (employee_id,)
        )
        employee_row = employee_cursor.fetchone()
        if employee_row is None:
            return None

        used_cursor = conn.execute(
            """
            SELECT COALESCE(SUM(days_count), 0) AS used_days
            FROM leaves
            WHERE employee_id = ? AND year = 2025 AND status = '승인'
            """,
            (employee_id,)
        )
        used_row = used_cursor.fetchone()
        used_days = float(used_row["used_days"]) if used_row else 0.0

    total_days = 15.0
    remaining_days = max(total_days - used_days, 0.0)
    return {
        "employee_id": int(employee_row["id"]),
        "employee_name": employee_row["name"],
        "total_days": total_days,
        "used_days": used_days,
        "remaining_days": remaining_days,
    }


def get_leave_calendar(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    department: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Return leave records filtered by optional date range and department."""
    query = """
    SELECT
        l.id AS leave_id,
        l.employee_id AS employee_id,
        e.employee_number,
        e.name AS employee_name,
        d.name AS department,
        l.leave_type,
        l.start_date,
        l.end_date,
        l.days_count,
        l.status
    FROM leaves l
    JOIN employees e ON l.employee_id = e.id
    JOIN departments d ON e.department_id = d.id
    WHERE 1=1
    """
    params: List[Any] = []

    if start_date and end_date:
        query += " AND l.start_date <= ? AND l.end_date >= ?"
        params.extend([end_date, start_date])
    elif start_date:
        query += " AND l.end_date >= ?"
        params.append(start_date)
    elif end_date:
        query += " AND l.start_date <= ?"
        params.append(end_date)

    if department:
        query += " AND d.name = ?"
        params.append(department)

    query += " ORDER BY l.start_date, l.employee_id"

    with get_connection() as conn:
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]


def get_headcount_stats() -> Dict[str, Any]:
    """Return headcount totals grouped by department and position for active employees."""
    with get_connection() as conn:
        total_row = conn.execute(
            "SELECT COUNT(*) AS total FROM employees WHERE status = 'active'"
        ).fetchone()
        total_active = int(total_row["total"] if total_row else 0)

        dept_rows = conn.execute(
            """
            SELECT
                d.name AS department,
                SUM(CASE WHEN e.status = 'active' THEN 1 ELSE 0 END) AS active_count
            FROM departments d
            LEFT JOIN employees e ON d.id = e.department_id
            GROUP BY d.id
            ORDER BY d.id
            """
        ).fetchall()
        by_department = {row["department"]: int(row["active_count"]) for row in dept_rows}

        position_rows = conn.execute(
            """
            SELECT position, COUNT(*) AS count
            FROM employees
            WHERE status = 'active'
            GROUP BY position
            ORDER BY position
            """
        ).fetchall()
        by_position = {row["position"]: int(row["count"]) for row in position_rows}

    return {
        "total_headcount": total_active,
        "by_department": by_department,
        "by_position": by_position,
        "active_employees": total_active,
    }


def get_joiners_stats(year: Optional[int] = None, month: Optional[int] = None) -> Dict[str, Any]:
    """Return joiner statistics filtered by optional year and month."""
    with get_connection() as conn:
        year_rows = conn.execute(
            """
            SELECT CAST(SUBSTR(join_date, 1, 4) AS INTEGER) AS join_year,
                   COUNT(*) AS count
            FROM employees
            WHERE status = 'active'
            GROUP BY join_year
            ORDER BY join_year
            """
        ).fetchall()
        all_year_counts = {int(row["join_year"]): int(row["count"]) for row in year_rows}

        if year is None:
            total = sum(all_year_counts.values())
            return {
                "year": None,
                "month": None,
                "total_joiners": total,
                "by_year": all_year_counts,
                "by_month": None,
            }

        month_rows = conn.execute(
            """
            SELECT SUBSTR(join_date, 1, 7) AS join_month,
                   COUNT(*) AS count
            FROM employees
            WHERE status = 'active' AND SUBSTR(join_date, 1, 4) = ?
            GROUP BY join_month
            ORDER BY join_month
            """,
            (f"{year:04d}",),
        ).fetchall()
        monthly_counts = {row["join_month"]: int(row["count"]) for row in month_rows}
        total_for_year = sum(monthly_counts.values())

        if month is None:
            return {
                "year": year,
                "month": None,
                "total_joiners": total_for_year,
                "by_year": {year: total_for_year},
                "by_month": monthly_counts,
            }

        month_key = f"{year:04d}-{month:02d}"
        total_for_month = monthly_counts.get(month_key, 0)
        return {
            "year": year,
            "month": month,
            "total_joiners": total_for_month,
            "by_year": {year: total_for_year},
            "by_month": {month_key: total_for_month},
        }
