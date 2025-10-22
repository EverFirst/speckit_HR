# Implementation Plan: HR API for LLM Function Calling

**Branch**: `001-hr-api-prototype` | **Date**: 2025-10-21 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/001-hr-api-prototype/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a prototype HR API that enables LLM function calling for querying employee information, department structure, leave/vacation data, and headcount statistics. The API will use FastAPI with SQLite for rapid development, focusing on 5 independently testable user stories prioritized from employee search (P1) to headcount statistics (P5). No authentication, testing frameworks, or production considerations - this is a demonstration prototype optimized for speed.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.110+, Pydantic (built-in), Uvicorn (dev server)
**Storage**: SQLite (single file: hr_data.db), raw SQL with sqlite3 module
**Testing**: Manual testing via Swagger UI only (NO pytest or test frameworks per constitution)
**Target Platform**: Local development server (Windows/Linux/Mac)
**Project Type**: Single API project (no frontend, no mobile)
**Performance Goals**: <500ms response time for queries with 20 employees, <100ms for error responses
**Constraints**: Read-only API, no auth, no ORM, single SQLite file, UTF-8 Korean text support
**Scale/Scope**: 20 employees, 5 departments, 30 leave records, 8 API endpoints

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Prototype-First Development ✅ PASS

- Fast implementation prioritized via simple 5-file structure (main.py, models.py, database.py, seed_data.py, requirements.txt)
- No over-engineering: raw SQL instead of ORM, single file for all endpoints
- Minimal viable structure only

### Principle II: RESTful API Design ✅ PASS

- All endpoints use GET method (read-only API)
- Standard HTTP status codes: 200, 400, 404
- Clean URL structure: `/api/employees`, `/api/departments`, `/api/leaves/balance/{id}`, `/api/stats/headcount`

### Principle III: No Test Code (NON-NEGOTIABLE) ✅ PASS

- NO test files or test directories
- NO pytest dependency
- Manual verification through Swagger UI only
- Phase 1 will document manual test procedures in quickstart.md

### Principle IV: Minimal Dependencies & Simple Stack ✅ PASS

**Included:**
- FastAPI 0.110+ (auto-generates OpenAPI 3.0)
- Pydantic (built into FastAPI for validation)
- Uvicorn (ASGI server for development)
- sqlite3 (Python standard library - no install needed)

**Explicitly Excluded:**
- ❌ NO authentication libraries
- ❌ NO logging frameworks (print() only)
- ❌ NO ORM (SQLAlchemy, etc.)
- ❌ NO Docker
- ❌ NO migration tools (Alembic, etc.)

### Principle V: Basic Error Handling Only ✅ PASS

- Try-catch for database errors and validation failures
- Simple error messages: `{"detail": "error message"}`
- Return 400 for bad input, 404 for not found, avoid 500 errors
- Use print() for debugging

### Technology Constraints ✅ PASS

- Single SQLite file (hr_data.db)
- Schema created by seed_data.py script
- No migrations (delete and recreate if schema changes)
- Swagger UI only (no external docs)
- Simple endpoint docstrings

### Excluded Concerns ✅ PASS

All explicitly excluded per constitution:
- ❌ Authentication/Authorization
- ❌ Logging frameworks
- ❌ Production deployment
- ❌ Performance optimization (caching, indexing beyond SQLite defaults)
- ❌ Database migrations
- ❌ Monitoring/observability
- ❌ Rate limiting
- ❌ CORS (unless needed during testing)

**Constitution Check Result**: ✅ ALL GATES PASSED - Proceed to Phase 0

---

## Post-Design Constitution Re-Check

*Re-evaluated after Phase 1 design (research, data model, contracts completed)*

### Design Artifacts Review

**Phase 0 (Research)**: ✅ COMPLIANT
- research.md validates FastAPI + sqlite3 approach with zero unnecessary dependencies
- Hardcoded sample data (no Faker library or complex generation)
- Raw SQL confirmed (no ORM)
- Simple error handling confirmed (`{"detail": "message"}`)

**Phase 1 (Data Model)**: ✅ COMPLIANT
- 3 simple tables (employees, departments, leaves)
- No complex relationships or advanced SQL features
- Pydantic models use standard types (no custom validators)
- No indexes beyond PRIMARY KEY defaults

**Phase 1 (Contracts)**: ✅ COMPLIANT
- 8 RESTful GET endpoints (read-only per spec)
- OpenAPI schema uses FastAPI defaults (no manual customization)
- Standard HTTP status codes: 200, 400, 404
- Simple error schema: `{"detail": "string"}`

**Phase 1 (Quickstart)**: ✅ COMPLIANT
- Manual testing via Swagger UI documented
- No mention of automated tests
- 5-minute setup time (fast implementation goal met)
- Clear verification checklist for manual testing

### Final Constitution Compliance

| Principle | Status | Evidence |
|-----------|--------|----------|
| I. Prototype-First Development | ✅ PASS | 5 files total, 5-min setup, hardcoded data |
| II. RESTful API Design | ✅ PASS | 8 GET endpoints, standard REST patterns |
| III. No Test Code | ✅ PASS | Zero test files, manual Swagger UI testing only |
| IV. Minimal Dependencies | ✅ PASS | Only fastapi + uvicorn, no ORM/migrations/Docker |
| V. Basic Error Handling | ✅ PASS | Simple `{"detail"}` format, try-catch only |

**All Design Artifacts Validated**: ✅ READY FOR IMPLEMENTATION

No complexity tracking violations - design fully compliant with constitution.

## Project Structure

### Documentation (this feature)

```
specs/001-hr-api-prototype/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── openapi.yaml     # API contract specification
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```
hr-api/
├── main.py              # FastAPI app with all 8 endpoints
├── models.py            # Pydantic request/response schemas
├── database.py          # SQLite connection, raw SQL queries
├── seed_data.py         # Generate 20 employees, 5 depts, 30 leaves
├── requirements.txt     # fastapi, uvicorn dependencies
└── hr_data.db           # SQLite database (generated by seed_data.py)
```

**Structure Decision**: Single project structure chosen per constitution and user requirements. No separate src/ directory needed for this small prototype - all files at project root for maximum simplicity. No tests/ directory per Principle III (No Test Code). This structure enables fast implementation and easy navigation for a 5-file prototype.

## Complexity Tracking

*No constitution violations detected - this section intentionally left empty*

All implementation choices align with constitution principles:
- No test framework (compliant with Principle III)
- No authentication (compliant with Excluded Concerns)
- No ORM (compliant with Principle IV)
- Simple error handling (compliant with Principle V)
- Single file structure (compliant with Principle I)
