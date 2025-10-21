# Tasks: HR API for LLM Function Calling

**Input**: Design documents from `specs/001-hr-api-prototype/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Per constitution Principle III (No Test Code), NO test tasks are included. Manual verification via Swagger UI only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions
- **Single project**: All files at repository root `hr-api/`
- Paths: `hr-api/main.py`, `hr-api/models.py`, `hr-api/database.py`, `hr-api/seed_data.py`, `hr-api/requirements.txt`
- NO tests/ directory (per constitution)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project directory `hr-api/` at repository root
- [X] T002 Create requirements.txt with dependencies: fastapi>=0.110.0, uvicorn[standard]>=0.27.0
- [X] T003 [P] Create empty main.py file for FastAPI app in hr-api/main.py
- [X] T004 [P] Create empty models.py file for Pydantic schemas in hr-api/models.py
- [X] T005 [P] Create empty database.py file for SQLite functions in hr-api/database.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**?좑툘 CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Implement database connection context manager in hr-api/database.py using sqlite3
- [X] T007 Create database schema with 3 tables (employees, departments, leaves) in hr-api/database.py
- [X] T008 Implement seed_data.py script to generate hr_data.db with sample data (20 employees, 5 departments, 30 leaves)
- [X] T009 Initialize FastAPI app with title, description, version in hr-api/main.py
- [X] T010 [P] Define base Pydantic models: EmployeeBase, DepartmentBase in hr-api/models.py
- [X] T011 Run seed_data.py to create hr_data.db database file
- [X] T012 Verify database created successfully with correct schema and sample data

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Employee Search (Priority: P1) ?렞 MVP

**Goal**: Enable searching for employees by name, department, or position

**Independent Test**: Query `/api/employees` via Swagger UI with various parameters (name="源", department="媛쒕컻?", position="怨쇱옣") and verify correct results

### Implementation for User Story 1

- [X] T013 [P] [US1] Define EmployeeResponse Pydantic model in hr-api/models.py
- [X] T014 [P] [US1] Define EmployeeSearchParams model with optional name, department, position fields in hr-api/models.py
- [X] T015 [US1] Implement get_employees() query function in hr-api/database.py with optional filters (name LIKE, department=, position=)
- [X] T016 [US1] Implement GET /api/employees endpoint in hr-api/main.py with query parameters and response model
- [X] T017 [US1] Add docstring to /api/employees endpoint explaining search functionality
- [X] T018 [US1] Implement get_employee_by_id() query function in hr-api/database.py
- [X] T019 [US1] Implement GET /api/employees/{id} endpoint in hr-api/main.py
- [X] T020 [US1] Add error handling for employee not found (404) in GET /api/employees/{id}
- [X] T021 [US1] Add print() debugging for database queries in US1 endpoints

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently via Swagger UI

---

## Phase 4: User Story 2 - Department Information (Priority: P2)

**Goal**: Enable viewing department structure, hierarchy, and members

**Independent Test**: Query `/api/departments` and `/api/departments/{id}/members` via Swagger UI to verify hierarchy display and member lists

### Implementation for User Story 2

- [X] T022 [P] [US2] Define DepartmentResponse Pydantic model with hierarchy fields in hr-api/models.py
- [X] T023 [P] [US2] Define DepartmentMemberResponse model with department_name, employee_count, members list in hr-api/models.py
- [X] T024 [US2] Implement get_departments() query function in hr-api/database.py with JOIN to get parent_name and head_employee_name
- [X] T025 [US2] Implement calculate_employee_count() helper function in hr-api/database.py
- [X] T026 [US2] Implement GET /api/departments endpoint in hr-api/main.py returning list of departments with hierarchy
- [X] T027 [US2] Add docstring to /api/departments endpoint explaining hierarchy structure
- [X] T028 [US2] Implement get_department_members() query function in hr-api/database.py with department_id filter
- [X] T029 [US2] Implement GET /api/departments/{id}/members endpoint in hr-api/main.py
- [X] T030 [US2] Add error handling for department not found (404) in /api/departments/{id}/members
- [X] T031 [US2] Add print() debugging for department queries

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Leave/Vacation Balance (Priority: P3)

**Goal**: Enable checking leave balance for employees (total, used, remaining days)

**Independent Test**: Query `/api/leaves/balance/{employee_id}` via Swagger UI and verify calculation: total=15, used=sum(approved), remaining=15-used

### Implementation for User Story 3

- [X] T032 [P] [US3] Define LeaveBalanceResponse Pydantic model in hr-api/models.py with total_days, used_days, remaining_days
- [X] T033 [US3] Implement calculate_leave_balance() function in hr-api/database.py that sums approved leaves for year 2025
- [X] T034 [US3] Implement GET /api/leaves/balance/{employee_id} endpoint in hr-api/main.py
- [X] T035 [US3] Add business logic to calculate remaining_days (15 - used_days) in endpoint
- [X] T036 [US3] Add error handling for employee not found (404) in leave balance endpoint
- [X] T037 [US3] Handle edge case: employee with no leave records returns used=0, remaining=15
- [X] T038 [US3] Add docstring to leave balance endpoint explaining calculation
- [X] T039 [US3] Add print() debugging for leave balance queries

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Leave Calendar (Priority: P4)

**Goal**: Enable viewing who is on leave during specific date ranges, optionally filtered by department

**Independent Test**: Query `/api/leaves/calendar` with start_date, end_date, and department filters via Swagger UI and verify correct leave records returned

### Implementation for User Story 4

- [X] T040 [P] [US4] Define LeaveCalendarItem Pydantic model in hr-api/models.py with all leave fields plus employee details
- [X] T041 [P] [US4] Define LeaveCalendarResponse model with filters and leaves list in hr-api/models.py
- [X] T042 [US4] Implement get_leave_calendar() query function in hr-api/database.py with date range and department filters
- [X] T043 [US4] Add JOIN to employees and departments tables in get_leave_calendar() to include employee_name and department
- [X] T044 [US4] Implement GET /api/leaves/calendar endpoint in hr-api/main.py with optional query parameters
- [X] T045 [US4] Add validation: return 400 error if end_date < start_date
- [X] T046 [US4] Handle empty results gracefully (return empty list, not error)
- [X] T047 [US4] Add docstring to leave calendar endpoint explaining filters
- [X] T048 [US4] Add print() debugging for leave calendar queries

**Checkpoint**: At this point, User Stories 1, 2, 3, AND 4 should all work independently

---

## Phase 7: User Story 5 - Headcount Statistics (Priority: P5)

**Goal**: Enable viewing employee headcount statistics (total, by department, by position, new joiners)

**Independent Test**: Query `/api/stats/headcount` and `/api/stats/joiners` via Swagger UI and verify counts match sample data (20 total employees, correct distribution)

### Implementation for User Story 5

- [X] T049 [P] [US5] Define HeadcountStats Pydantic model in hr-api/models.py with total, by_department, by_position dicts
- [X] T050 [P] [US5] Define JoinersStats Pydantic model in hr-api/models.py with year, month, by_year, by_month fields
- [X] T051 [US5] Implement get_headcount_stats() query function in hr-api/database.py with GROUP BY department and position
- [X] T052 [US5] Implement GET /api/stats/headcount endpoint in hr-api/main.py
- [X] T053 [US5] Add docstring to headcount endpoint explaining statistics breakdown
- [X] T054 [US5] Implement get_joiners_stats() query function in hr-api/database.py with optional year/month filters
- [X] T055 [US5] Add GROUP BY year logic and GROUP BY year-month logic in get_joiners_stats()
- [X] T056 [US5] Implement GET /api/stats/joiners endpoint in hr-api/main.py with optional year and month query parameters
- [X] T057 [US5] Add validation: return 400 if month provided without year
- [X] T058 [US5] Add docstring to joiners endpoint explaining year/month filtering
- [X] T059 [US5] Add print() debugging for statistics queries

**Checkpoint**: All user stories (1-5) should now be independently functional

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final touches that affect multiple user stories

- [X] T060 [P] Add CORS middleware to main.py if needed for browser testing
- [X] T061 [P] Review all endpoint docstrings for clarity and completeness
- [X] T062 [P] Add error handling for database connection failures across all endpoints
- [X] T063 Test all endpoints via Swagger UI following quickstart.md manual test procedures
- [X] T064 Verify all responses return within 500ms performance target
- [X] T065 Verify Korean text (names, departments, positions) displays correctly in all responses
- [X] T066 Verify OpenAPI schema at /openapi.json matches contracts/openapi.yaml
- [X] T067 Final verification: all 8 endpoints working, Swagger UI functional, ready for demo

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 ??P2 ??P3 ??P4 ??P5)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1 (uses separate endpoints)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent of US1/US2
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Independent of US1/US2/US3
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Independent of all other stories

### Within Each User Story

- Pydantic models [P] before database functions
- Database functions before endpoints
- Endpoints before error handling
- Core functionality before edge cases
- Story complete before moving to next priority

### Parallel Opportunities

- **Setup Phase (T003-T005)**: All 3 empty file creations can run in parallel
- **Foundational Phase (T010)**: Pydantic base models can be created in parallel with other foundational tasks
- **User Story Phases**: After Foundational completes, ALL user stories (US1-US5) can start in parallel
  - Within each story:
    - **US1**: T013-T014 (both Pydantic models) can run in parallel
    - **US2**: T022-T023 (both Pydantic models) can run in parallel
    - **US3**: T032 (Pydantic model) runs solo
    - **US4**: T040-T041 (both Pydantic models) can run in parallel
    - **US5**: T049-T050 (both Pydantic models) can run in parallel
- **Polish Phase**: T060-T062 (CORS, docstrings, error handling) can run in parallel

---

## Parallel Example: Starting Implementation

```bash
# After Phase 2 (Foundational) completes, launch all user stories in parallel:

# Developer A (or Agent 1): User Story 1
Task: "T013 [P] [US1] Define EmployeeResponse Pydantic model"
Task: "T014 [P] [US1] Define EmployeeSearchParams model"
# ... continue with US1 tasks

# Developer B (or Agent 2): User Story 2
Task: "T022 [P] [US2] Define DepartmentResponse Pydantic model"
Task: "T023 [P] [US2] Define DepartmentMemberResponse model"
# ... continue with US2 tasks

# Developer C (or Agent 3): User Story 3
Task: "T032 [P] [US3] Define LeaveBalanceResponse Pydantic model"
# ... continue with US3 tasks
```

Each user story can be completed independently and demonstrated via Swagger UI without waiting for other stories.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T012) - CRITICAL, blocks all stories
3. Complete Phase 3: User Story 1 (T013-T021)
4. **STOP and VALIDATE**: Test User Story 1 independently via Swagger UI
5. Deploy/demo if ready - **You now have a working MVP!**

**MVP Deliverable**: Employee search API with 2 endpoints, fully testable, ready for LLM function calling

### Incremental Delivery

1. Complete Setup + Foundational ??Foundation ready
2. Add User Story 1 (T013-T021) ??Test independently ??Deploy/Demo (MVP!)
3. Add User Story 2 (T022-T031) ??Test independently ??Deploy/Demo
4. Add User Story 3 (T032-T039) ??Test independently ??Deploy/Demo
5. Add User Story 4 (T040-T048) ??Test independently ??Deploy/Demo
6. Add User Story 5 (T049-T059) ??Test independently ??Deploy/Demo
7. Add Polish (T060-T067) ??Final release

Each increment adds value without breaking previous stories.

### Parallel Team Strategy

With multiple developers or agents:

1. Team completes Setup + Foundational together (T001-T012)
2. Once Foundational is done (after T012 checkpoint):
   - Developer/Agent A: User Story 1 (T013-T021)
   - Developer/Agent B: User Story 2 (T022-T031)
   - Developer/Agent C: User Story 3 (T032-T039)
   - Developer/Agent D: User Story 4 (T040-T048)
   - Developer/Agent E: User Story 5 (T049-T059)
3. Stories complete independently, integrate naturally (no conflicts)
4. Team completes Polish together (T060-T067)

**Estimated Time**:
- Setup + Foundational: 2-3 hours
- Each user story: 1-2 hours
- Polish: 1 hour
- **Total (sequential)**: 8-12 hours
- **Total (parallel, 5 developers)**: 4-5 hours

---

## Manual Testing Checkpoints

After each user story phase, manually test via Swagger UI:

### US1 Testing (after T021):
- Search by name "源" ??returns employees
- Filter by department "媛쒕컻?" ??returns correct employees
- Filter by position "怨쇱옣" ??returns 5 employees
- No parameters ??returns all 20 employees

### US2 Testing (after T031):
- GET /api/departments ??returns 5 departments with hierarchy
- GET /api/departments/2/members ??returns 媛쒕컻? members
- Verify employee_count matches actual count

### US3 Testing (after T039):
- GET /api/leaves/balance/1 ??returns total=15, used=[calculated], remaining=[15-used]
- Employee with no leaves ??used=0, remaining=15

### US4 Testing (after T048):
- GET /api/leaves/calendar?start_date=2025-10-01&end_date=2025-10-31 ??returns October leaves
- Filter by department ??only that department's leaves
- Invalid date range ??returns 400 error

### US5 Testing (after T059):
- GET /api/stats/headcount ??total=20, by_department={...}, by_position={?ъ썝:5, ?由?6, ...}
- GET /api/stats/joiners ??by_year={...}
- GET /api/stats/joiners?year=2025 ??2025 joiners with monthly breakdown

---

## Notes

- **NO test tasks** per constitution Principle III - manual Swagger UI testing only
- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All file paths at project root: hr-api/
- Use print() for debugging (no logging framework)
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

## Task Summary

**Total Tasks**: 67
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 7 tasks
- Phase 3 (US1): 9 tasks
- Phase 4 (US2): 10 tasks
- Phase 5 (US3): 8 tasks
- Phase 6 (US4): 9 tasks
- Phase 7 (US5): 11 tasks
- Phase 8 (Polish): 8 tasks

**Parallel Opportunities**: 15 tasks marked [P]
**User Stories**: 5 independently testable stories
**Endpoints Delivered**: 8 API endpoints
**Files Created**: 5 Python files + 1 database

**Estimated Effort** (sequential): 8-12 hours
**Estimated Effort** (parallel, 5 devs): 4-5 hours


