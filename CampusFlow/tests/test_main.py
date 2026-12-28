import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app, get_db
from app.database import Base

SQLALCHEMY_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to CampusFlow API",
        "status": "running"
    }

def test_create_event(client):
    response = client.post(
        "/events",
        json={
            "name": "Test AI Hackathon",
            "description": "Testing event creation",
            "venue": "VIT Vellore",
            "date": "2027-01-15",
            "category": "Technology",
            "capacity": 100
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Event created successfully"
    assert data["event"]["name"] == "Test AI Hackathon"
    assert data["event"]["venue"] == "VIT Vellore"
    assert data["event"]["category"] == "Technology"
    assert data["event"]["capacity"] == 100

def test_create_event_invalid_date(client):
    response = client.post(
        "/events",
        json={
            "name": "Invalid Event",
            "description": "Testing invalid date",
            "venue": "VIT Vellore",
            "date": "15-01-2027",
            "category": "Technology",
            "capacity": 100
        }
    )

    assert response.status_code == 422

def test_create_event_invalid_date(client):
    response = client.post("/events", json={
        "name": "Invalid Event",
        "description": "Testing invalid date",
        "venue": "VIT Vellore",
        "date": "15-01-2027",
        "category": "Technology",
        "capacity": 100
    })
    assert response.status_code == 422

def test_create_event_missing_name(client):
    response = client.post("/events", json={
        "description": "Testing missing name",
        "venue": "VIT Vellore",
        "date": "2027-01-15"
    })
    assert response.status_code == 422


def test_create_event_invalid_capacity(client):
    response = client.post("/events", json={
        "name": "Invalid Capacity",
        "description": "Testing capacity",
        "venue": "VIT Vellore",
        "date": "2027-01-15",
        "capacity": 0
    })
    assert response.status_code == 422

def test_get_events(client):
    client.post("/events", json={
        "name": "Campus Tech Fest",
        "description": "Technology event",
        "venue": "VIT Vellore",
        "date": "2027-01-15"
    })

    response = client.get("/events")

    assert response.status_code == 200
    assert response.json()["total_events"] == 1
    assert response.json()["events"][0]["name"] == "Campus Tech Fest"


def test_get_events_invalid_page(client):
    response = client.get("/events?page=0")

    assert response.status_code == 400

def test_search_events(client):
    client.post("/events", json={
        "name": "AI Hackathon",
        "description": "Artificial intelligence competition",
        "venue": "VIT Vellore",
        "date": "2027-01-15"
    })

    response = client.get("/events/search?name=AI")

    assert response.status_code == 200

def test_update_event(client):
    create = client.post("/events", json={
        "name": "Old Event",
        "description": "Old description",
        "venue": "VIT",
        "date": "2027-01-15"
    })
    event_id = create.json()["event"]["id"]

    response = client.put(f"/events/{event_id}", json={
        "name": "Updated Event",
        "description": "Updated description",
        "venue": "VIT Vellore",
        "date": "2027-02-15",
        "category": "Technology",
        "capacity": 100
    })

    assert response.status_code == 200
    assert response.json()["event"]["name"] == "Updated Event"


def test_patch_event(client):
    create = client.post("/events", json={
        "name": "Original Event",
        "description": "Description",
        "venue": "VIT",
        "date": "2027-01-15"
    })
    event_id = create.json()["event"]["id"]

    response = client.patch(f"/events/{event_id}", json={
        "name": "Patched Event"
    })

    assert response.status_code == 200


def test_delete_event(client):
    create = client.post("/events", json={
        "name": "Delete Event",
        "description": "Testing deletion",
        "venue": "VIT",
        "date": "2027-01-15"
    })
    event_id = create.json()["event"]["id"]

    response = client.delete(f"/events/{event_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Event deleted successfully"


def test_update_nonexistent_event(client):
    response = client.put("/events/9999", json={
        "name": "Missing",
        "description": "Missing event",
        "venue": "VIT",
        "date": "2027-01-15"
    })

    assert response.status_code == 404

def test_register_student(client):
    event = client.post("/events", json={
        "name": "Registration Test",
        "description": "Testing registration",
        "venue": "VIT",
        "date": "2027-01-15",
        "capacity": 2
    }).json()["event"]

    response = client.post(
        f"/events/{event['id']}/register",
        json={
            "student_name": "Test Student",
            "student_email": "test@vit.ac.in"
        }
    )

    assert response.status_code == 200
    assert response.json()["student_email"] == "test@vit.ac.in"


def test_duplicate_registration(client):
    event = client.post("/events", json={
        "name": "Duplicate Test",
        "description": "Testing duplicate",
        "venue": "VIT",
        "date": "2027-01-15"
    }).json()["event"]

    url = f"/events/{event['id']}/register"
    data = {
        "student_name": "Test Student",
        "student_email": "duplicate@vit.ac.in"
    }

    client.post(url, json=data)
    response = client.post(url, json=data)

    assert response.status_code == 400


def test_get_registrations(client):
    event = client.post("/events", json={
        "name": "List Test",
        "description": "Testing list",
        "venue": "VIT",
        "date": "2027-01-15"
    }).json()["event"]

    client.post(f"/events/{event['id']}/register", json={
        "student_name": "Student One",
        "student_email": "one@vit.ac.in"
    })

    response = client.get(
        f"/events/{event['id']}/registrations"
    )

    assert response.status_code == 200
    assert response.json()["total_registrations"] == 1


def test_event_statistics(client):
    event = client.post("/events", json={
        "name": "Statistics Test",
        "description": "Testing statistics",
        "venue": "VIT",
        "date": "2027-01-15",
        "capacity": 10
    }).json()["event"]

    client.post(f"/events/{event['id']}/register", json={
        "student_name": "Student Two",
        "student_email": "two@vit.ac.in"
    })

    response = client.get(
        f"/events/{event['id']}/statistics"
    )

    assert response.status_code == 200
    assert response.json()["total_registrations"] == 1
    assert response.json()["available_seats"] == 9
