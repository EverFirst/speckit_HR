# Quickstart Guide: HR API Prototype

**Feature**: HR API for LLM Function Calling
**Date**: 2025-10-21
**Target Audience**: Developers implementing or testing the prototype

## Overview

This guide provides step-by-step instructions to set up, run, and manually test the HR API prototype. Expected setup time: **5 minutes**.

## Prerequisites

- Python 3.11 or higher installed
- Terminal/command prompt access
- Text editor (optional, for viewing code)

**No additional tools required** - no Docker, no database servers, no test frameworks.

## Quick Start (5 Steps)

### Step 1: Navigate to Project Directory

```bash
cd hr-api/
```

### Step 2: Install Dependencies

```bash
pip install fastapi uvicorn
```

**Expected output**:
```
Successfully installed fastapi-0.110.0 uvicorn-0.27.0 ...
```

**Alternative** (using requirements.txt):
```bash
pip install -r requirements.txt
```

### Step 3: Initialize Database with Sample Data

```bash
python seed_data.py
```

**Expected output**:
```
Database initialized successfully!
Created 5 departments
Created 20 employees
Created 30 leave records
Database ready at: hr_data.db
```

**What this does**:
- Creates `hr_data.db` SQLite file
- Populates 3 tables: employees, departments, leaves
- 20 employees across 5 departments with Korean names
- 30 leave records (mix of past/future, approved/pending)

### Step 4: Start the API Server

```bash
uvicorn main:app --reload
```

**Expected output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Server is now running** at: `http://localhost:8000`

### Step 5: Open Swagger UI

Open your web browser and navigate to:

```
http://localhost:8000/docs
```

You should see the **Swagger UI** with 8 API endpoints organized into 4 groups:
- Employees (2 endpoints)
- Departments (2 endpoints)
- Leaves (2 endpoints)
- Statistics (2 endpoints)

**You're ready to test!** Proceed to Manual Testing section below.

---

## Project Structure

After setup, your directory should look like this:

```
hr-api/
├── main.py              # FastAPI app (all 8 endpoints)
├── models.py            # Pydantic request/response models
├── database.py          # SQLite connection & query functions
├── seed_data.py         # Database initialization script
├── requirements.txt     # Dependencies (fastapi, uvicorn)
└── hr_data.db           # SQLite database (created by seed_data.py)
```

**File count**: 5 Python files + 1 database file
**Lines of code**: ~500 total (estimated)

---

## Manual Testing via Swagger UI

### Testing User Story 1: Employee Search (P1)

**Endpoint**: `GET /api/employees`

**Test Case 1**: Search by partial name
1. Click on `GET /api/employees`
2. Click "Try it out"
3. Enter `name`: `김`
4. Click "Execute"
5. **Expected**: Returns all employees with "김" in their name (e.g., 김철수, 김영희)

**Test Case 2**: Filter by department
1. Enter `department`: `개발팀`
2. Click "Execute"
3. **Expected**: Returns all employees in 개발팀 department

**Test Case 3**: Filter by position
1. Enter `position`: `과장`
2. Click "Execute"
3. **Expected**: Returns all employees with 과장 position (should be 5 employees)

**Test Case 4**: Combine filters
1. Enter `department`: `개발팀` AND `position`: `대리`
2. Click "Execute"
3. **Expected**: Returns 대리-level employees in 개발팀 only

**Test Case 5**: No results
1. Enter `name`: `존재하지않는이름`
2. Click "Execute"
3. **Expected**: Returns empty array `[]` (not an error)

**Success Criteria**: ✅ All 5 test cases pass

---

### Testing User Story 2: Department Information (P2)

**Endpoint**: `GET /api/departments`

**Test Case 1**: List all departments
1. Click on `GET /api/departments`
2. Click "Try it out"
3. Click "Execute"
4. **Expected**: Returns 5 departments with hierarchy info:
   - 경영지원팀 (parent_id=null)
   - 개발팀 (parent_id=1)
   - 마케팅팀 (parent_id=1)
   - 영업팀 (parent_id=1)
   - 인사팀 (parent_id=1)
5. Each department shows: employee_count, head_employee_name

**Endpoint**: `GET /api/departments/{id}/members`

**Test Case 2**: Get department members
1. Click on `GET /api/departments/{id}/members`
2. Click "Try it out"
3. Enter `id`: `2` (개발팀)
4. Click "Execute"
5. **Expected**: Returns all employees in 개발팀 with employee details

**Test Case 3**: Empty department
1. Create a scenario where a department has 0 employees (if exists)
2. Enter that department's `id`
3. Click "Execute"
4. **Expected**: Returns `employee_count: 0` and empty `members` array

**Test Case 4**: Non-existent department
1. Enter `id`: `999`
2. Click "Execute"
3. **Expected**: Returns `404 Not Found` with error message

**Success Criteria**: ✅ All 4 test cases pass

---

### Testing User Story 3: Leave Balance (P3)

**Endpoint**: `GET /api/leaves/balance/{employee_id}`

**Test Case 1**: Employee with leaves
1. Click on `GET /api/leaves/balance/{employee_id}`
2. Click "Try it out"
3. Enter `employee_id`: `1`
4. Click "Execute"
5. **Expected**: Returns:
   - `total_days`: 15
   - `used_days`: [sum of approved leaves for 2025]
   - `remaining_days`: 15 - used_days
   - `year`: 2025

**Test Case 2**: Employee with no leaves
1. Enter `employee_id` for an employee with no leave records
2. Click "Execute"
3. **Expected**: Returns:
   - `total_days`: 15
   - `used_days`: 0
   - `remaining_days`: 15

**Test Case 3**: Non-existent employee
1. Enter `employee_id`: `999`
2. Click "Execute"
3. **Expected**: Returns `404 Not Found`

**Success Criteria**: ✅ All 3 test cases pass

---

### Testing User Story 4: Leave Calendar (P4)

**Endpoint**: `GET /api/leaves/calendar`

**Test Case 1**: Filter by date range
1. Click on `GET /api/leaves/calendar`
2. Click "Try it out"
3. Enter `start_date`: `2025-10-01`
4. Enter `end_date`: `2025-10-31`
5. Click "Execute"
6. **Expected**: Returns all leave records between Oct 1-31, 2025

**Test Case 2**: Filter by department
1. Enter `department`: `마케팅팀`
2. Click "Execute"
3. **Expected**: Returns only leave records for 마케팅팀 employees

**Test Case 3**: Combine filters
1. Enter `start_date`: `2025-10-01`, `end_date`: `2025-10-31`, `department`: `개발팀`
2. Click "Execute"
3. **Expected**: Returns October leaves for 개발팀 only

**Test Case 4**: No filters
1. Leave all parameters empty
2. Click "Execute"
3. **Expected**: Returns all 30 leave records (or error requesting date range)

**Test Case 5**: Invalid date range
1. Enter `start_date`: `2025-12-01`, `end_date`: `2025-11-01` (end before start)
2. Click "Execute"
3. **Expected**: Returns `400 Bad Request` with error message

**Success Criteria**: ✅ All 5 test cases pass

---

### Testing User Story 5: Headcount Statistics (P5)

**Endpoint**: `GET /api/stats/headcount`

**Test Case 1**: Get headcount stats
1. Click on `GET /api/stats/headcount`
2. Click "Try it out"
3. Click "Execute"
4. **Expected**: Returns:
   - `total_headcount`: 20
   - `by_department`: {"개발팀": X, "마케팅팀": Y, ...}
   - `by_position`: {"사원": 5, "대리": 6, "과장": 5, "차장": 3, "부장": 1}
   - `active_employees`: 20

**Endpoint**: `GET /api/stats/joiners`

**Test Case 2**: Get all joiners (no filter)
1. Click on `GET /api/stats/joiners`
2. Click "Try it out"
3. Click "Execute"
4. **Expected**: Returns:
   - `total_joiners`: 20
   - `by_year`: {2023: X, 2024: Y, 2025: Z}

**Test Case 3**: Filter by year
1. Enter `year`: `2025`
2. Click "Execute"
3. **Expected**: Returns joiners for 2025 with monthly breakdown in `by_month`

**Test Case 4**: Filter by year and month
1. Enter `year`: `2025`, `month`: `10`
2. Click "Execute"
3. **Expected**: Returns count of employees who joined in Oct 2025

**Success Criteria**: ✅ All 4 test cases pass

---

## Verification Checklist

After completing manual tests, verify:

- [ ] All 5 user stories tested independently via Swagger UI
- [ ] All endpoints return correct data for valid requests
- [ ] Invalid requests return appropriate error codes (400, 404)
- [ ] All responses are in JSON format
- [ ] OpenAPI schema displays correctly in Swagger UI (`/docs`)
- [ ] Query responses complete within 500ms (check browser network tab)
- [ ] Korean text (names, departments, positions) displays correctly
- [ ] Database contains 20 employees, 5 departments, 30 leaves
- [ ] No authentication required (open API)

**If all items checked**: ✅ **API is ready for LLM function calling demo**

---

## Testing with LLM Function Calling

### Option 1: Using OpenAPI Schema

1. Navigate to `http://localhost:8000/openapi.json`
2. Copy the JSON schema
3. Provide schema to LLM (e.g., OpenAI GPT with function calling)
4. Ask natural language queries:
   - "Find all employees in the 개발팀 department"
   - "Show me the leave balance for employee 5"
   - "Who is on leave in November 2025?"
   - "What is the total headcount?"

### Option 2: Using Cursor/IDE LLM

1. Share the OpenAPI schema with your LLM-powered IDE
2. Ask it to generate API calls based on natural language
3. Verify it correctly maps queries to endpoints

**Expected LLM Behavior**:
- "Find employees named 김" → `GET /api/employees?name=김`
- "Get 개발팀 members" → `GET /api/departments/{id}/members` (with correct ID)
- "Check leave balance for EMP005" → `GET /api/leaves/balance/5`

---

## Troubleshooting

### Issue: "Module not found" error

**Solution**: Install dependencies
```bash
pip install fastapi uvicorn
```

### Issue: "Address already in use" (port 8000 busy)

**Solution**: Use different port
```bash
uvicorn main:app --reload --port 8001
```
Then access at `http://localhost:8001/docs`

### Issue: Korean characters display as "???"

**Solution**: Ensure your terminal/editor uses UTF-8 encoding
- Windows: `chcp 65001` in command prompt
- Most modern terminals default to UTF-8

### Issue: Database not found

**Solution**: Run seed script
```bash
python seed_data.py
```

### Issue: Empty results for all queries

**Solution**: Database may be empty - re-run seed script
```bash
rm hr_data.db  # Delete old database
python seed_data.py  # Recreate with sample data
```

### Issue: Swagger UI shows no endpoints

**Solution**: Check main.py exists and FastAPI app is correctly defined
```python
# main.py should have:
from fastapi import FastAPI
app = FastAPI()
```

---

## Next Steps

After successful manual testing:

1. **Demo to stakeholders**: Show Swagger UI and LLM function calling
2. **Generate tasks**: Run `/speckit.tasks` to create implementation task list
3. **Start implementation**: Follow tasks.md to build each endpoint
4. **Iterate**: Test manually after each endpoint implementation

**Reminder**: Per constitution, no automated tests required - manual Swagger UI testing is sufficient for this prototype.

---

## Performance Benchmarks

Expected response times (on typical dev machine):

| Endpoint | Expected Time | Sample Size |
|----------|---------------|-------------|
| GET /api/employees | < 100ms | 20 employees |
| GET /api/departments | < 50ms | 5 departments |
| GET /api/leaves/balance/{id} | < 150ms | Calculate sum |
| GET /api/leaves/calendar | < 200ms | 30 leave records |
| GET /api/stats/headcount | < 100ms | Aggregate query |
| GET /api/stats/joiners | < 100ms | Group by query |

**All should be well under 500ms target** for demo dataset.

---

## Summary

**Setup**: 5 minutes
**Test Coverage**: 5 user stories, 20+ test cases
**Success Criteria**: All endpoints work, responses < 500ms, Korean text supported
**Ready for**: LLM function calling demo

**You're all set!** The API is now ready for demonstration and LLM integration testing.
