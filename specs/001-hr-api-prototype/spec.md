# Feature Specification: HR API for LLM Function Calling

**Feature Branch**: `001-hr-api-prototype`
**Created**: 2025-10-21
**Status**: Draft
**Input**: User description: "Build an HR API with the following features..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Employee Search (Priority: P1)

As a user, I want to search for employees by name, department, or position so that I can quickly find contact information and basic details.

**Why this priority**: Employee search is the foundational query capability that all other features depend on. It provides immediate value for basic HR inquiries and is the most frequently used operation in any HR system.

**Independent Test**: Can be fully tested by querying the API with various search parameters (name, department, position) via Swagger UI and verifying that correct employee records are returned with all required fields.

**Acceptance Scenarios**:

1. **Given** the system has 20 employees, **When** I search for partial name "김", **Then** return all employees whose name contains "김" with employee number, name, email, phone, department, position, join date, and status
2. **Given** the system has 5 departments, **When** I filter by department "개발팀", **Then** return all employees in the 개발팀 department
3. **Given** employees have various positions, **When** I filter by position "과장", **Then** return all employees with 과장 position
4. **Given** I search for a non-existent name, **When** the search executes, **Then** return an empty list (not an error)
5. **Given** I provide no search parameters, **When** the query executes, **Then** return all employees

---

### User Story 2 - Department Information (Priority: P2)

As a user, I want to view department structure and members so that I can understand the organization hierarchy.

**Why this priority**: Understanding organizational structure is essential for HR operations and team planning. This provides context for all employee-related queries but can be tested independently of employee search.

**Independent Test**: Can be tested independently by querying department endpoints via Swagger UI to retrieve hierarchy, headcount, and member lists without needing employee search functionality.

**Acceptance Scenarios**:

1. **Given** the system has 5 departments with parent-child relationships, **When** I request all departments, **Then** return all departments with their hierarchy relationships
2. **Given** each department has a team leader, **When** I view department details, **Then** show the department head (team leader) name and employee number
3. **Given** departments have varying employee counts, **When** I view department list, **Then** show accurate employee count for each department
4. **Given** I specify a department ID, **When** I request department members, **Then** return all employees assigned to that department
5. **Given** a department has no employees, **When** I view that department, **Then** show employee count as 0

---

### User Story 3 - Leave/Vacation Balance (Priority: P3)

As a user, I want to check leave balance for employees so that I can know how many vacation days are remaining.

**Why this priority**: Leave balance tracking is important for HR planning but less frequently queried than employee or department information. It can be demonstrated independently with sample leave data.

**Independent Test**: Can be tested by querying leave balance endpoints with employee IDs or names via Swagger UI and verifying that total, used, and remaining days are calculated correctly.

**Acceptance Scenarios**:

1. **Given** an employee has 15 total annual leave days and used 5, **When** I query their leave balance by employee ID, **Then** return total: 15, used: 5, remaining: 10
2. **Given** an employee name "박지민", **When** I query leave balance by name, **Then** return current year leave data for that employee
3. **Given** an employee has no leave records, **When** I query their balance, **Then** return total: 15 (default), used: 0, remaining: 15
4. **Given** multiple employees with the same name, **When** I search by name only, **Then** return leave balances for all matching employees
5. **Given** current year is 2025, **When** I query leave balance, **Then** show only 2025 leave data

---

### User Story 4 - Leave Calendar (Priority: P4)

As a user, I want to see who is on leave on specific dates so that I can plan meetings and work assignments.

**Why this priority**: Leave calendar is useful for planning but represents a more advanced query capability. It provides value for meeting coordination but is not essential for basic HR operations.

**Independent Test**: Can be tested by querying leave calendar with date ranges and department filters via Swagger UI to verify that correct leave records are returned with proper filtering.

**Acceptance Scenarios**:

1. **Given** employees have leave records, **When** I filter by date range "2025-10-01" to "2025-10-31", **Then** return all leave records within that period
2. **Given** I specify department "마케팅팀", **When** I query leave calendar, **Then** return only leave records for employees in 마케팅팀
3. **Given** leave records have various types (연차/반차/병가), **When** I view leave calendar, **Then** display leave type for each record
4. **Given** leave records have status (승인/신청), **When** I view leave calendar, **Then** display approval status for each record
5. **Given** no leaves exist in specified date range, **When** I query, **Then** return empty list (not error)
6. **Given** I query without date range, **When** the request executes, **Then** return all leave records (or return error requesting date range for performance)

---

### User Story 5 - Headcount Statistics (Priority: P5)

As a user, I want to see employee statistics so that I can understand company size and structure.

**Why this priority**: Statistics provide valuable insights for reporting but are the least critical for day-to-day HR operations. This is primarily for analytics and reporting purposes.

**Independent Test**: Can be tested by querying statistics endpoints via Swagger UI and verifying that counts are accurate based on sample data.

**Acceptance Scenarios**:

1. **Given** the system has 20 employees, **When** I request total headcount, **Then** return count: 20
2. **Given** employees are distributed across 5 departments, **When** I request headcount by department, **Then** return accurate count for each department
3. **Given** employees have various join dates, **When** I request new joiners by year, **Then** return count of employees who joined in each year
4. **Given** employees have various join dates, **When** I request new joiners by month for 2025, **Then** return count of employees who joined in each month of 2025
5. **Given** I request statistics for an empty department, **When** the query executes, **Then** return count: 0 for that department

---

### Edge Cases

- What happens when searching for employees with special characters in names (e.g., spaces, hyphens)?
- How does the system handle requests for non-existent department IDs (return 404 or empty list)?
- What if an employee is assigned to a department that no longer exists in the department table?
- How are leave balances calculated for employees who joined mid-year (pro-rated)?
- What happens when querying leave calendar with end date before start date (return error or swap dates)?
- How does the system handle concurrent requests for the same employee data?
- What if department hierarchy has circular references (parent points to child that points back to parent)?

## Requirements *(mandatory)*

### Functional Requirements

**Employee Search (US-1):**

- **FR-001**: System MUST support partial name matching (case-insensitive) for employee search
- **FR-002**: System MUST allow filtering employees by exact department name
- **FR-003**: System MUST allow filtering employees by exact position (사원, 대리, 과장, 차장, 부장)
- **FR-004**: Employee search results MUST include: employee number, name, email, phone, department, position, join date, employment status
- **FR-005**: System MUST support combining multiple search filters (name AND department AND position)
- **FR-006**: System MUST return empty list (not error) when no employees match search criteria

**Department Information (US-2):**

- **FR-007**: System MUST maintain department parent-child hierarchy relationships
- **FR-008**: System MUST identify a team leader (department head) for each department
- **FR-009**: System MUST calculate and return employee count for each department
- **FR-010**: System MUST provide endpoint to list all members of a specific department
- **FR-011**: System MUST return department data including: department ID, name, parent department, team leader, employee count

**Leave Balance (US-3):**

- **FR-012**: System MUST support querying leave balance by employee ID
- **FR-013**: System MUST support querying leave balance by employee name
- **FR-014**: Leave balance MUST include: total annual days, used days, remaining days
- **FR-015**: System MUST show current year (2025) leave data by default
- **FR-016**: System MUST calculate remaining days as: total - used

**Leave Calendar (US-4):**

- **FR-017**: System MUST support filtering leave records by date range (start date and end date)
- **FR-018**: System MUST support filtering leave records by department
- **FR-019**: Leave calendar records MUST include: employee name, leave type (연차/반차/병가), start date, end date, status (승인/신청)
- **FR-020**: System MUST validate that end date is not before start date

**Headcount Statistics (US-5):**

- **FR-021**: System MUST provide total headcount across all departments
- **FR-022**: System MUST provide headcount breakdown by department
- **FR-023**: System MUST provide count of new joiners by year
- **FR-024**: System MUST provide count of new joiners by month for a specified year
- **FR-025**: Statistics MUST count only active employees (not terminated/resigned)

**General Requirements:**

- **FR-026**: All endpoints MUST return appropriate HTTP status codes: 200 (success), 400 (bad request), 404 (not found)
- **FR-027**: All endpoints MUST return JSON formatted responses
- **FR-028**: System MUST validate all input parameters and return 400 for invalid inputs
- **FR-029**: System MUST be read-only (no create, update, delete operations for employees)
- **FR-030**: System MUST auto-generate OpenAPI 3.0 schema via Swagger UI

### Key Entities

- **Employee**: Represents a company employee with attributes: employee number (unique), name, email, phone, department (foreign key), position (사원/대리/과장/차장/부장), join date, employment status (active/resigned/terminated)

- **Department**: Represents an organizational unit with attributes: department ID (unique), department name, parent department ID (nullable for top-level), team leader employee number (foreign key to Employee)

- **Leave Record**: Represents a leave/vacation request with attributes: leave ID (unique), employee number (foreign key), leave type (연차/반차/병가), start date, end date, days count, status (승인/신청), year

- **Leave Balance**: Represents annual leave allocation with attributes: employee number (foreign key), year, total days (default 15), used days (calculated from approved leaves), remaining days (calculated: total - used)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 5 user stories can be independently tested and verified via Swagger UI within 5 minutes
- **SC-002**: Employee search returns results within 500ms for database of 20 employees
- **SC-003**: OpenAPI schema is auto-generated and displays correctly in Swagger UI with all endpoints documented
- **SC-004**: Sample data includes at least 20 employees distributed across 5 departments with realistic Korean names and positions
- **SC-005**: Leave calendar queries for 1-month date range return results within 500ms
- **SC-006**: All API endpoints can be successfully called by an LLM using the OpenAPI schema (function calling compatibility)
- **SC-007**: Invalid requests return appropriate error messages within 100ms
- **SC-008**: Department hierarchy correctly represents at least 2 levels (parent departments and sub-departments)
- **SC-009**: Statistics endpoints return accurate counts matching the sample data
- **SC-010**: System can be started and ready to accept requests within 10 seconds

## Assumptions

- Default annual leave allocation is 15 days per employee per year
- Leave balance is not pro-rated for mid-year joiners (use full 15 days for simplicity)
- Korean names and positions are stored in UTF-8 encoding
- Date format for API requests/responses is ISO 8601 (YYYY-MM-DD)
- "Active" employment status means currently employed; other statuses include "resigned" and "terminated"
- Department hierarchy depth is limited to 3 levels maximum
- Employee numbers are auto-generated sequential integers
- Email format follows pattern: {name}@company.com
- Phone numbers follow Korean mobile format: 010-XXXX-XXXX
- Leave types are limited to three: 연차 (annual leave), 반차 (half-day leave), 병가 (sick leave)
- Leave status has two values: 승인 (approved), 신청 (pending)
- Only approved leaves (승인) count toward "used days" in leave balance
- Current year for leave queries defaults to 2025
- Concurrent request handling follows standard HTTP stateless request processing

## Out of Scope

The following features are explicitly excluded from this prototype:

- User authentication and authorization
- Leave request submission and approval workflow
- Employee creation, update, or deletion (CRUD operations)
- Performance reviews and ratings
- Payroll and compensation information
- File uploads (profile photos, documents)
- Real-time notifications
- Email integration
- Audit logging (except basic print statements for debugging)
- Multi-language support (Korean-only for employee data)
- Data export (CSV, Excel)
- Advanced search (fuzzy matching, phonetic search)
- Leave balance history tracking across multiple years
- Department reorganization/history tracking
