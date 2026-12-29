# CampusFlow

### Backend API for Campus Event Discovery and Management

CampusFlow is a REST API designed to simplify how students discover, save, and register for campus events while helping organizers publish events and manage participants.

## Features

### Student Features
- Browse and discover campus events.
- View event details.
- Register for events.
- Prevent duplicate registrations.
- Save and view interesting events.
- Track registrations and attendance.

### Organizer Features
- Create and manage events.
- Publish events.
- Manage registrations.
- Track participants.
- Mark attendance.
- Monitor event capacity.

## Technology Stack
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Pytest
- HTTPX

## Project Structure
```text
CampusFlow/
├── app/
│   ├── main.py
│   ├── models.py
│   └── database.py
├── tests/
│   └── test_main.py
├── create_tables.py
└── requirements.txt
```

## Installation

Clone the repository:
```bash
git clone https://github.com/rajaryansharma56-dot/Smart-Campus-Resource-Analyzer.git
cd Smart-Campus-Resource-Analyzer/CampusFlow
```

Create and activate a virtual environment:
```powershell
python -m venv venv
venv\Scripts\activate
```

Install dependencies:
```bash
python -m pip install -r requirements.txt
```

Initialize the database:
```bash
python create_tables.py
```

Start the API:
```bash
python -m uvicorn app.main:app --reload
```

## API Documentation
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Automated Tests
```bash
python -m pytest -v
```

Current test result: 17 tests passed.

## Database
SQLAlchemy models and SQLite provide persistent storage for events, registrations, attendance, and saved events.

## Environment Variables
No mandatory environment variables are currently required for local execution.

## Documentation
- DESIGN.md: Architecture, database design, APIs and implementation decisions.
- AI_USE.md: AI assistance disclosure.

---
**CampusFlow — Bringing Campus Communities and Events Together.**
