from __future__ import annotations

from typing import Iterable, Optional, Tuple

from database import DB_PATH, get_connection, initialize_schema

DEPARTMENTS = (
    {"id": 1, "name": "경영지원", "parent_id": None},
    {"id": 2, "name": "개발팀", "parent_id": 1},
    {"id": 3, "name": "마케팅팀", "parent_id": 1},
    {"id": 4, "name": "영업팀", "parent_id": 1},
    {"id": 5, "name": "인사팀", "parent_id": 1},
)

EMPLOYEES = (
    {"id": 1, "employee_number": "EMP001", "name": "김도현", "email": "kimdh@company.com", "phone": "010-1000-1001", "department_id": 1, "position": "부장", "join_date": "2015-03-02", "status": "active"},
    {"id": 2, "employee_number": "EMP002", "name": "이서연", "email": "leesy@company.com", "phone": "010-1000-1002", "department_id": 1, "position": "차장", "join_date": "2016-07-11", "status": "active"},
    {"id": 3, "employee_number": "EMP003", "name": "박민준", "email": "parkmj@company.com", "phone": "010-1000-1003", "department_id": 1, "position": "대리", "join_date": "2018-02-20", "status": "active"},
    {"id": 4, "employee_number": "EMP004", "name": "최지우", "email": "choejw@company.com", "phone": "010-1000-1004", "department_id": 1, "position": "사원", "join_date": "2024-09-02", "status": "active"},
    {"id": 5, "employee_number": "EMP005", "name": "정하늘", "email": "junghanuel@company.com", "phone": "010-1000-2001", "department_id": 2, "position": "부장", "join_date": "2014-05-19", "status": "active"},
    {"id": 6, "employee_number": "EMP006", "name": "오세훈", "email": "ohsh@company.com", "phone": "010-1000-2002", "department_id": 2, "position": "차장", "join_date": "2017-11-06", "status": "active"},
    {"id": 7, "employee_number": "EMP007", "name": "장민서", "email": "jangms@company.com", "phone": "010-1000-2003", "department_id": 2, "position": "과장", "join_date": "2019-04-15", "status": "active"},
    {"id": 8, "employee_number": "EMP008", "name": "윤가현", "email": "yoongh@company.com", "phone": "010-1000-2004", "department_id": 2, "position": "사원", "join_date": "2022-12-01", "status": "active"},
    {"id": 9, "employee_number": "EMP009", "name": "한유진", "email": "hanyj@company.com", "phone": "010-1000-3001", "department_id": 3, "position": "부장", "join_date": "2013-01-14", "status": "active"},
    {"id": 10, "employee_number": "EMP010", "name": "서민재", "email": "seomj@company.com", "phone": "010-1000-3002", "department_id": 3, "position": "과장", "join_date": "2018-09-03", "status": "active"},
    {"id": 11, "employee_number": "EMP011", "name": "배지민", "email": "baejm@company.com", "phone": "010-1000-3003", "department_id": 3, "position": "대리", "join_date": "2020-06-22", "status": "active"},
    {"id": 12, "employee_number": "EMP012", "name": "문하린", "email": "moonhr@company.com", "phone": "010-1000-3004", "department_id": 3, "position": "사원", "join_date": "2023-10-10", "status": "active"},
    {"id": 13, "employee_number": "EMP013", "name": "노준호", "email": "nojh@company.com", "phone": "010-1000-4001", "department_id": 4, "position": "부장", "join_date": "2012-12-05", "status": "active"},
    {"id": 14, "employee_number": "EMP014", "name": "권예린", "email": "kwonye@company.com", "phone": "010-1000-4002", "department_id": 4, "position": "과장", "join_date": "2017-08-28", "status": "active"},
    {"id": 15, "employee_number": "EMP015", "name": "임태환", "email": "limth@company.com", "phone": "010-1000-4003", "department_id": 4, "position": "대리", "join_date": "2019-05-27", "status": "active"},
    {"id": 16, "employee_number": "EMP016", "name": "양서윤", "email": "yangsy@company.com", "phone": "010-1000-4004", "department_id": 4, "position": "사원", "join_date": "2024-01-08", "status": "active"},
    {"id": 17, "employee_number": "EMP017", "name": "조예찬", "email": "joyc@company.com", "phone": "010-1000-5001", "department_id": 5, "position": "부장", "join_date": "2015-04-07", "status": "active"},
    {"id": 18, "employee_number": "EMP018", "name": "하은재", "email": "haej@company.com", "phone": "010-1000-5002", "department_id": 5, "position": "차장", "join_date": "2018-11-12", "status": "active"},
    {"id": 19, "employee_number": "EMP019", "name": "신도윤", "email": "shindy@company.com", "phone": "010-1000-5003", "department_id": 5, "position": "대리", "join_date": "2021-02-15", "status": "active"},
    {"id": 20, "employee_number": "EMP020", "name": "백나연", "email": "baekny@company.com", "phone": "010-1000-5004", "department_id": 5, "position": "사원", "join_date": "2024-05-20", "status": "active"},
)

DEPARTMENT_HEADS = {
    1: 1,
    2: 5,
    3: 9,
    4: 13,
    5: 17,
}

LEAVES = (
    {"employee_id": 1, "leave_type": "연차", "start_date": "2025-02-03", "end_date": "2025-02-03", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 1, "leave_type": "반차", "start_date": "2025-03-15", "end_date": "2025-03-15", "days_count": 0.5, "status": "승인", "year": 2025},
    {"employee_id": 1, "leave_type": "병가", "start_date": "2025-04-20", "end_date": "2025-04-20", "days_count": 1.0, "status": "신청", "year": 2025},
    {"employee_id": 2, "leave_type": "연차", "start_date": "2025-01-22", "end_date": "2025-01-22", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 2, "leave_type": "연차", "start_date": "2025-05-13", "end_date": "2025-05-13", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 2, "leave_type": "반차", "start_date": "2025-06-05", "end_date": "2025-06-05", "days_count": 0.5, "status": "신청", "year": 2025},
    {"employee_id": 5, "leave_type": "연차", "start_date": "2025-02-14", "end_date": "2025-02-14", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 5, "leave_type": "반차", "start_date": "2025-03-28", "end_date": "2025-03-28", "days_count": 0.5, "status": "승인", "year": 2025},
    {"employee_id": 5, "leave_type": "연차", "start_date": "2025-07-19", "end_date": "2025-07-19", "days_count": 1.0, "status": "신청", "year": 2025},
    {"employee_id": 6, "leave_type": "연차", "start_date": "2025-01-30", "end_date": "2025-01-30", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 6, "leave_type": "병가", "start_date": "2025-04-08", "end_date": "2025-04-09", "days_count": 2.0, "status": "승인", "year": 2025},
    {"employee_id": 6, "leave_type": "반차", "start_date": "2025-08-02", "end_date": "2025-08-02", "days_count": 0.5, "status": "신청", "year": 2025},
    {"employee_id": 7, "leave_type": "연차", "start_date": "2025-03-04", "end_date": "2025-03-04", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 7, "leave_type": "반차", "start_date": "2025-09-12", "end_date": "2025-09-12", "days_count": 0.5, "status": "승인", "year": 2025},
    {"employee_id": 7, "leave_type": "연차", "start_date": "2025-10-21", "end_date": "2025-10-21", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 8, "leave_type": "연차", "start_date": "2025-05-06", "end_date": "2025-05-06", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 8, "leave_type": "반차", "start_date": "2025-05-20", "end_date": "2025-05-20", "days_count": 0.5, "status": "승인", "year": 2025},
    {"employee_id": 8, "leave_type": "연차", "start_date": "2025-12-02", "end_date": "2025-12-02", "days_count": 1.0, "status": "신청", "year": 2025},
    {"employee_id": 9, "leave_type": "연차", "start_date": "2025-02-10", "end_date": "2025-02-10", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 9, "leave_type": "연차", "start_date": "2025-04-16", "end_date": "2025-04-16", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 9, "leave_type": "병가", "start_date": "2025-07-03", "end_date": "2025-07-03", "days_count": 1.0, "status": "신청", "year": 2025},
    {"employee_id": 10, "leave_type": "연차", "start_date": "2025-01-18", "end_date": "2025-01-18", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 10, "leave_type": "반차", "start_date": "2025-06-17", "end_date": "2025-06-17", "days_count": 0.5, "status": "승인", "year": 2025},
    {"employee_id": 10, "leave_type": "연차", "start_date": "2025-11-05", "end_date": "2025-11-05", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 13, "leave_type": "연차", "start_date": "2025-03-22", "end_date": "2025-03-22", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 13, "leave_type": "병가", "start_date": "2025-04-30", "end_date": "2025-04-30", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 13, "leave_type": "연차", "start_date": "2025-09-18", "end_date": "2025-09-18", "days_count": 1.0, "status": "신청", "year": 2025},
    {"employee_id": 14, "leave_type": "연차", "start_date": "2025-02-27", "end_date": "2025-02-27", "days_count": 1.0, "status": "승인", "year": 2025},
    {"employee_id": 14, "leave_type": "반차", "start_date": "2025-05-09", "end_date": "2025-05-09", "days_count": 0.5, "status": "승인", "year": 2025},
    {"employee_id": 14, "leave_type": "연차", "start_date": "2025-07-25", "end_date": "2025-07-25", "days_count": 1.0, "status": "승인", "year": 2025},
)


def _department_rows() -> Iterable[Tuple[int, str, Optional[int], Optional[int]]]:
    for dept in DEPARTMENTS:
        yield dept["id"], dept["name"], dept["parent_id"], None


def _employee_rows() -> Iterable[Tuple[int, str, str, str, str, int, str, str, str]]:
    for emp in EMPLOYEES:
        yield (
            emp["id"],
            emp["employee_number"],
            emp["name"],
            emp["email"],
            emp["phone"],
            emp["department_id"],
            emp["position"],
            emp["join_date"],
            emp["status"],
        )


def _leave_rows() -> Iterable[Tuple[int, str, str, str, float, str, int]]:
    for leave in LEAVES:
        yield (
            leave["employee_id"],
            leave["leave_type"],
            leave["start_date"],
            leave["end_date"],
            leave["days_count"],
            leave["status"],
            leave["year"],
        )


def reset_database() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()


def seed() -> None:
    reset_database()
    initialize_schema()
    with get_connection() as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executemany(
            "INSERT INTO departments (id, name, parent_id, head_employee_id) VALUES (?, ?, ?, ?)",
            list(_department_rows()),
        )
        conn.executemany(
            """
            INSERT INTO employees (
                id, employee_number, name, email, phone, department_id, position, join_date, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            list(_employee_rows()),
        )
        for dept_id, head_id in DEPARTMENT_HEADS.items():
            conn.execute(
                "UPDATE departments SET head_employee_id = ? WHERE id = ?",
                (head_id, dept_id),
            )
        conn.executemany(
            """
            INSERT INTO leaves (
                employee_id, leave_type, start_date, end_date, days_count, status, year
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            list(_leave_rows()),
        )
        conn.commit()
    print("Seed data created in hr_data.db")


if __name__ == "__main__":
    seed()

