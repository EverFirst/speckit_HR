# Research: HR API for LLM Function Calling

**Date**: 2025-10-21
**Feature**: HR API Prototype
**Purpose**: Resolve technical unknowns and establish best practices for FastAPI + SQLite prototype

## Overview

This research phase validates the technical approach for a rapid-prototype HR API using FastAPI and SQLite with no ORM. All research findings prioritize speed and simplicity per constitution Principle I (Prototype-First Development).

## Research Areas

### 1. FastAPI + SQLite Integration (No ORM)

**Decision**: Use Python's built-in `sqlite3` module with raw SQL queries

**Rationale**:
- Zero additional dependencies (sqlite3 is Python standard library)
- Maximum simplicity for prototype - no ORM learning curve
- Direct SQL gives full control for simple CRUD operations
- FastAPI dependency injection pattern works well with database connections
- Sufficient performance for 20-employee demo dataset

**Alternatives Considered**:
- SQLAlchemy Core (not ORM): Adds dependency, overkill for 3 tables
- Tortoise ORM: Adds async complexity unnecessary for local demo
- Raw sqlite3 with context managers: **SELECTED** - simplest approach

**Implementation Pattern**:
```python
# database.py
import sqlite3
from contextlib import contextmanager

@contextmanager
def get_db():
    conn = sqlite3.connect('hr_data.db')
    conn.row_factory = sqlite3.Row  # Enable column access by name
    try:
        yield conn
    finally:
        conn.close()

# Usage in endpoint
with get_db() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE name LIKE ?", (f"%{name}%",))
    rows = cursor.fetchall()
```

**Best Practices**:
- Use `sqlite3.Row` for dict-like access to results
- Parameterized queries to prevent SQL injection (even though it's a prototype)
- Context managers for automatic connection cleanup
- Print SQL errors for debugging (no logging framework)

---

### 2. Pydantic Models for Korean Text (UTF-8)

**Decision**: Use Pydantic `BaseModel` with standard `str` type for Korean fields

**Rationale**:
- Python 3.11+ handles UTF-8 natively
- SQLite stores text as UTF-8 by default
- Pydantic validation works seamlessly with Unicode strings
- No special encoding configuration needed for Korean characters (김, 이, 박, etc.)

**Alternatives Considered**:
- Custom validators for Korean text: Unnecessary complexity
- Explicit encoding declarations: Not needed in Python 3.11+
- Unicode normalization: Overkill for demo data

**Implementation Pattern**:
```python
# models.py
from pydantic import BaseModel

class Employee(BaseModel):
    employee_number: str
    name: str  # Handles Korean names like "김철수" natively
    department: str  # Handles "개발팀", "마케팅팀" etc.
    position: str  # Handles "사원", "대리", "과장", "차장", "부장"
```

**Best Practices**:
- No special handling required for Korean text in Pydantic
- Use ISO 8601 date format (YYYY-MM-DD) for dates
- Email validation via `EmailStr` type (optional for prototype)
- Phone format validation can be regex or simple string

---

### 3. RESTful URL Design for LLM Function Calling

**Decision**: Use descriptive, hierarchical URL patterns optimized for LLM understanding

**Rationale**:
- LLMs parse function names from OpenAPI schema - clear URLs improve function naming
- Hierarchical structure maps well to natural language queries
- Query parameters for filters (name, department) vs path parameters for IDs
- Descriptive endpoint names aid LLM function selection

**Alternatives Considered**:
- Flat URL structure `/api/search-employees`: Less intuitive hierarchy
- Generic `/api/query` with body params: Violates REST GET principles
- **Selected**: Hierarchical + descriptive: `/api/employees?name=김&department=개발팀`

**URL Schema**:
```
GET /api/employees              # Search/list employees (query params: name, department, position)
GET /api/employees/{id}         # Get single employee by ID

GET /api/departments            # List all departments with hierarchy
GET /api/departments/{id}/members  # Get members of specific department

GET /api/leaves/balance/{employee_id}  # Get leave balance by employee ID
GET /api/leaves/calendar        # Get leave calendar (query params: start_date, end_date, department)

GET /api/stats/headcount        # Get headcount statistics
GET /api/stats/joiners          # Get new joiners stats (query param: year, month)
```

**Best Practices**:
- Use plural nouns for collections (`/employees`, not `/employee`)
- Path parameters for resource IDs (`/{id}`)
- Query parameters for filters and optional search criteria
- Avoid verbs in URLs (RESTful principle)
- Clear hierarchy for nested resources (`/departments/{id}/members`)

---

### 4. Error Response Format for LLM Consumption

**Decision**: Use FastAPI's default `HTTPException` with simple detail messages

**Rationale**:
- FastAPI auto-generates consistent error schema: `{"detail": "message"}`
- Simple string messages are easier for LLMs to parse than structured error objects
- Matches constitution Principle V (Basic Error Handling Only)
- Swagger UI displays error examples automatically

**Alternatives Considered**:
- Structured error responses with codes/fields: Too complex for prototype
- Plain text errors: Breaks JSON consistency
- **Selected**: Simple JSON detail: `{"detail": "Employee not found"}`

**Implementation Pattern**:
```python
from fastapi import HTTPException

# 404 Not Found
if not employee:
    raise HTTPException(status_code=404, detail="Employee not found")

# 400 Bad Request
if end_date < start_date:
    raise HTTPException(status_code=400, detail="End date cannot be before start date")

# Database errors (catch and convert to 400)
try:
    cursor.execute(query)
except sqlite3.Error as e:
    print(f"Database error: {e}")
    raise HTTPException(status_code=400, detail="Invalid query parameters")
```

**Best Practices**:
- Return 404 for missing resources
- Return 400 for invalid input (bad dates, invalid filters)
- Avoid 500 errors - catch database exceptions and return 400
- Use print() for debugging (no logging framework)

---

### 5. Sample Data Generation Strategy

**Decision**: Hardcode realistic Korean sample data in `seed_data.py` script

**Rationale**:
- 20 employees is small enough to hardcode
- Ensures realistic Korean names, departments, and positions
- Repeatable data for consistent demo
- Simple script - no Faker library or complex generation

**Alternatives Considered**:
- Faker library for Korean names: Unnecessary dependency
- Random generation: Less realistic and repeatable
- **Selected**: Hardcoded realistic data with manual assignment

**Sample Data Breakdown**:
- **Departments (5)**: 경영지원팀 (parent), 개발팀, 마케팅팀, 영업팀, 인사팀
- **Positions Distribution**: 사원 (5), 대리 (6), 과장 (5), 차장 (3), 부장 (1)
- **Employees (20)**: Korean names (김철수, 이영희, 박지민, etc.)
- **Leaves (30)**: Mix of past/future, approved/pending, different types (연차/반차/병가)

**Implementation Pattern**:
```python
# seed_data.py
import sqlite3
from datetime import date, timedelta

employees = [
    (1, "EMP001", "김철수", "kimcs@company.com", "010-1234-5678", 1, "부장", "2015-03-01", "active"),
    (2, "EMP002", "이영희", "leeyh@company.com", "010-2345-6789", 2, "차장", "2017-06-15", "active"),
    # ... 18 more employees
]

departments = [
    (1, "경영지원팀", None, 1),  # Top-level, head=EMP001
    (2, "개발팀", 1, 5),        # Child of 경영지원팀, head=EMP005
    # ... 3 more departments
]

leaves = [
    (1, 2, "2025-10-15", "연차", "승인"),
    (2, 3, "2025-11-20", "반차", "신청"),
    # ... 28 more leave records
]
```

**Best Practices**:
- Use sequential IDs for predictability
- Ensure foreign key consistency (employee IDs match in leaves)
- Mix of approved (승인) and pending (신청) statuses
- Include some employees with no leaves
- Ensure at least 2-level department hierarchy

---

### 6. FastAPI OpenAPI Customization for LLM Function Calling

**Decision**: Use FastAPI's automatic OpenAPI generation with minimal customization

**Rationale**:
- FastAPI auto-generates OpenAPI 3.0 schema from endpoint signatures
- Pydantic models automatically documented in schema
- Endpoint docstrings become operation descriptions
- Minimal config needed - just add clear docstrings

**Alternatives Considered**:
- Manual OpenAPI YAML: Violates DRY principle, more maintenance
- Custom schema generation: Unnecessary complexity
- **Selected**: FastAPI defaults + docstrings: Zero config, maximum simplicity

**Implementation Pattern**:
```python
from fastapi import FastAPI, Query

app = FastAPI(
    title="HR API",
    description="HR API for LLM function calling - employee, department, and leave queries",
    version="1.0.0"
)

@app.get("/api/employees", response_model=List[Employee])
async def search_employees(
    name: Optional[str] = Query(None, description="Partial name match (case-insensitive)"),
    department: Optional[str] = Query(None, description="Exact department name"),
    position: Optional[str] = Query(None, description="Position: 사원/대리/과장/차장/부장")
):
    """
    Search for employees by name, department, or position.
    Returns list of employees with contact information and employment details.
    """
    # Implementation
```

**Best Practices**:
- Add `title`, `description`, `version` to FastAPI() constructor
- Use docstrings for endpoint descriptions (appears in Swagger UI)
- Use `Query()` with `description` parameter for query param docs
- Define response models with Pydantic for auto-schema generation
- Access Swagger UI at `/docs` (auto-generated by FastAPI)

---

## Technology Stack Summary

**Confirmed Dependencies** (for requirements.txt):
```
fastapi>=0.110.0
uvicorn[standard]>=0.27.0
```

**Python Standard Library** (no install needed):
- sqlite3 (database)
- datetime (date handling)
- contextlib (connection management)

**Explicitly Excluded**:
- ❌ SQLAlchemy
- ❌ Alembic
- ❌ pytest
- ❌ python-dotenv (no env vars needed)
- ❌ pydantic-settings (no config management)

---

## Performance Considerations

**Prototype Scope**:
- 20 employees, 5 departments, 30 leaves
- Expected: <500ms for all queries
- No indexes beyond SQLite's PRIMARY KEY defaults
- No query optimization needed at this scale

**If Scaling Beyond Prototype**:
- Add indexes on foreign keys (department_id, employee_id)
- Add index on employee name for LIKE queries
- Consider connection pooling
- **Not needed for demo**: Current approach sufficient

---

## Security Considerations

**Prototype Scope** (per constitution):
- ❌ NO authentication
- ❌ NO authorization
- ✅ Parameterized queries (prevents SQL injection)
- ✅ Input validation via Pydantic

**Production Considerations** (out of scope):
- Would need JWT/OAuth
- Would need row-level security
- Would need rate limiting
- **Not implemented**: This is a demo prototype

---

## Conclusion

All technical unknowns resolved. The research validates the chosen approach:

1. **FastAPI + sqlite3**: Zero additional dependencies, maximum simplicity
2. **Raw SQL**: No ORM needed for 3 tables, direct and fast
3. **Pydantic Models**: Native UTF-8 support for Korean text
4. **RESTful URLs**: Optimized for LLM function calling
5. **Simple Errors**: `{"detail": "message"}` format
6. **Hardcoded Data**: 20 realistic Korean employee records

**Ready to proceed to Phase 1**: Data model and API contracts design.

**No NEEDS CLARIFICATION items remaining** - all technical decisions finalized.
