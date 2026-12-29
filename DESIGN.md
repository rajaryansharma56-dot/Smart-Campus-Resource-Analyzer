# CampusFlow - System Design

## 1. Overview
CampusFlow is a REST API application for managing campus events, student registrations, and attendance.

## 2. Architecture
The application uses FastAPI, Pydantic, SQLAlchemy, and SQLite.

Client -> FastAPI -> Pydantic Validation -> SQLAlchemy -> SQLite

## 3. Project Modules
- app/main.py: API endpoints and application logic.
- app/models.py: Database models and validation schemas.
- app/database.py: Database connection and session management.
- create_tables.py: Database table initialization.

## 4. Main Entities
- Event: Stores event details, venue, date, and capacity.
- Registration: Connects students with events.
- Attendance: Stores attendance records for registrations.

## 5. Main Workflows
### Event Creation
1. Organizer submits event details.
2. FastAPI validates the request.
3. SQLAlchemy stores the event.

### Student Registration
1. Student submits registration details.
2. The API checks event availability.
3. Duplicate registrations are prevented.
4. Capacity is checked before saving.

### Attendance
1. Organizer submits attendance.
2. The API validates the registration.
3. Attendance is stored or updated.
4. Statistics can be retrieved.

## 6. API Documentation
Swagger UI is available at /docs.

## 7. Database
SQLite provides persistent storage through SQLAlchemy.

## 8. Testing
Pytest and FastAPI TestClient are used. The current test suite has 17 passing tests.
