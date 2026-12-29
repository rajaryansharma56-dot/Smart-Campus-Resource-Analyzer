from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import StreamingResponse
import csv
import io
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import EventDB, RegistrationDB, AttendanceDB, SavedEventDB

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CampusFlow API",
    description="Backend API for campus event management",
    version="1.0.0"
)


class AttendanceRequest(BaseModel):
    status: str = Field(pattern="^(Present|Absent)$")


class Event(BaseModel):
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    venue: str = Field(min_length=1)
    date: str
    category: str = Field(default="General", min_length=1)
    capacity: int = Field(default=100, gt=0)

    @field_validator("name", "description", "venue", "category")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be empty")
        return value.strip()

    @field_validator("date")
    @classmethod
    def validate_date(cls, value):
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        return value


class EventUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    description: str | None = Field(default=None, min_length=1)
    venue: str | None = Field(default=None, min_length=1)
    date: str | None = None
    category: str | None = None
    capacity: int | None = Field(default=None, gt=0)

    @field_validator("name", "description", "venue", "category")
    @classmethod
    def validate_text(cls, value):
        if value is not None:
            if not value.strip():
                raise ValueError("This field cannot be empty")
            return value.strip()
        return value

    @field_validator("date")
    @classmethod
    def validate_date(cls, value):
        if value is not None:
            try:
                datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Date must be in YYYY-MM-DD format")
        return value


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {
        "message": "Welcome to CampusFlow API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/events")
def create_event(event: Event, db: Session = Depends(get_db)):
    new_event = EventDB(**event.model_dump())
    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return {
        "message": "Event created successfully",
        "event": {
            "id": new_event.id,
            **event.model_dump()
        }
    }


@app.get("/events")
def get_events(page: int = 1, limit: int = 5, db: Session = Depends(get_db)):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="Page and limit must be greater than 0")

    total_events = db.query(EventDB).count()
    total_pages = (total_events + limit - 1) // limit

    events = db.query(EventDB).offset((page - 1) * limit).limit(limit).all()

    return {
        "total_events": total_events,
        "total_pages": total_pages,
        "current_page": page,
        "limit": limit,
        "events": [
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "venue": event.venue,
                "date": event.date,
            "category": event.category
            }
            for event in events
        ]
    }

@app.get("/events/search")
def search_events(name: str, db: Session = Depends(get_db)):
    events = db.query(EventDB).filter(
        EventDB.name.ilike(f"%{name}%")
    ).all()

    return {
        "total_results": len(events),
        "events": [
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "venue": event.venue,
                "date": event.date,
            "category": event.category
            }
            for event in events
        ]
    }

@app.get("/events/sort")
def sort_events(order: str = "asc", db: Session = Depends(get_db)):
    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Order must be either asc or desc"
        )

    if order == "asc":
        events = db.query(EventDB).order_by(EventDB.date.asc()).all()
    else:
        events = db.query(EventDB).order_by(EventDB.date.desc()).all()

    return {
        "total_events": len(events),
        "sort_order": order,
        "events": [
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "venue": event.venue,
                "date": event.date,
            "category": event.category
            }
            for event in events
        ]
    }

@app.get("/events/filter/category")
def filter_events_by_category(category: str, db: Session = Depends(get_db)):
    events = db.query(EventDB).filter(
        EventDB.category.ilike(category.strip())
    ).all()

    return {
        "total_results": len(events),
        "events": [
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "venue": event.venue,
                "date": event.date,
                "category": event.category
            }
            for event in events
        ]
    }


@app.get("/events/{event_id}")
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return {
        "id": event.id,
        "name": event.name,
        "description": event.description,
        "venue": event.venue,
        "date": event.date,
            "category": event.category
    }


@app.delete("/events/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    db.delete(event)
    db.commit()

    return {
        "message": "Event deleted successfully",
        "event_id": event_id
    }


@app.put("/events/{event_id}")
def update_event(event_id: int, updated_event: Event, db: Session = Depends(get_db)):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    for key, value in updated_event.model_dump().items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return {
        "message": "Event updated successfully",
        "event": {
            "id": event.id,
            "name": event.name,
            "description": event.description,
            "venue": event.venue,
            "date": event.date,
            "category": event.category
        }
    }



@app.patch("/events/{event_id}")
def patch_event(event_id: int, updated_event: EventUpdate, db: Session = Depends(get_db)):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    update_data = updated_event.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return {
        "message": "Event partially updated successfully",
        "event": {
            "id": event.id,
            "name": event.name,
            "description": event.description,
            "venue": event.venue,
            "date": event.date,
            "category": event.category
        }
    }




@app.get("/events/filter/venue")
def filter_events_by_venue(venue: str, db: Session = Depends(get_db)):
    events = db.query(EventDB).filter(
        EventDB.venue.ilike(f"%{venue}%")
    ).all()

    return {
        "total_results": len(events),
        "events": [
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "venue": event.venue,
                "date": event.date,
            "category": event.category
            }
            for event in events
        ]
    }


@app.get("/events/filter/date")
def filter_events_by_date(date: str, db: Session = Depends(get_db)):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Date must be in YYYY-MM-DD format"
        )

    events = db.query(EventDB).filter(EventDB.date == date).all()

    return {
        "total_results": len(events),
        "events": [
            {
                "id": event.id,
                "name": event.name,
                "description": event.description,
                "venue": event.venue,
                "date": event.date,
            "category": event.category
            }
            for event in events
        ]
    }






@app.get("/stats/total")
def get_total_events(db: Session = Depends(get_db)):
    total = db.query(EventDB).count()

    return {
        "total_events": total
    }


@app.get("/stats/venues")
def get_events_per_venue(db: Session = Depends(get_db)):
    events = db.query(EventDB).all()

    venue_counts = {}

    for event in events:
        venue_counts[event.venue] = venue_counts.get(event.venue, 0) + 1

    return {
        "total_venues": len(venue_counts),
        "events_per_venue": venue_counts
    }


@app.get("/stats/status")
def get_event_status(db: Session = Depends(get_db)):
    today = datetime.now().strftime("%Y-%m-%d")

    upcoming = db.query(EventDB).filter(
        EventDB.date >= today
    ).count()

    past = db.query(EventDB).filter(
        EventDB.date < today
    ).count()

    return {
        "upcoming_events": upcoming,
        "past_events": past,
        "total_events": upcoming + past
    }



@app.get("/stats/categories")
def get_events_per_category(db: Session = Depends(get_db)):
    events = db.query(EventDB).all()

    category_counts = {}

    for event in events:
        category_counts[event.category] = category_counts.get(event.category, 0) + 1

    return {
        "total_categories": len(category_counts),
        "events_per_category": category_counts
    }


class Registration(BaseModel):
    student_name: str = Field(min_length=1)
    student_email: str = Field(min_length=1)

    @field_validator("student_name", "student_email")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be empty")
        return value.strip()


@app.post("/events/{event_id}/register")
def register_student(
    event_id: int,
    registration: Registration,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    existing_registration = db.query(RegistrationDB).filter(
        RegistrationDB.event_id == event_id,
        RegistrationDB.student_email == registration.student_email
    ).first()

    if existing_registration:
        raise HTTPException(
            status_code=400,
            detail="Student already registered for this event"
        )

    registration_count = db.query(RegistrationDB).filter(
        RegistrationDB.event_id == event_id
    ).count()

    if registration_count >= event.capacity:
        raise HTTPException(
            status_code=400,
            detail="Event is full. Registration is closed."
        )

    new_registration = RegistrationDB(
        event_id=event_id,
        **registration.model_dump()
    )

    db.add(new_registration)
    db.commit()
    db.refresh(new_registration)

    return {
        "message": "Student registered successfully",
        "registration_id": new_registration.id,
        "event_id": new_registration.event_id,
        "student_name": new_registration.student_name,
        "student_email": new_registration.student_email
    }


@app.get("/events/{event_id}/registrations")
def get_event_registrations(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    registrations = db.query(RegistrationDB).filter(
        RegistrationDB.event_id == event_id
    ).all()

    return {
        "event_id": event_id,
        "event_name": event.name,
        "total_registrations": len(registrations),
        "registrations": [
            {
                "id": registration.id,
                "student_name": registration.student_name,
                "student_email": registration.student_email,
                "registration_date": registration.registration_date
            }
            for registration in registrations
        ]
    }


@app.get("/events/{event_id}/statistics")
def get_event_statistics(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    total_registrations = db.query(RegistrationDB).filter(
        RegistrationDB.event_id == event_id
    ).count()

    available_seats = max(0, event.capacity - total_registrations)

    registration_percentage = round(
        (total_registrations / event.capacity) * 100, 2
    )

    return {
        "event_id": event.id,
        "event_name": event.name,
        "capacity": event.capacity,
        "total_registrations": total_registrations,
        "available_seats": available_seats,
        "registration_percentage": registration_percentage
    }


@app.get("/stats/dashboard")
def dashboard_stats(db: Session = Depends(get_db)):
    events = db.query(EventDB).all()
    total_events = len(events)

    total_registrations = db.query(RegistrationDB).count()

    today = datetime.now().date()

    upcoming_events = sum(
        1 for event in events
        if datetime.strptime(event.date, "%Y-%m-%d").date() >= today
    )

    past_events = total_events - upcoming_events

    categories = {}
    for event in events:
        categories[event.category] = categories.get(event.category, 0) + 1

    return {
        "total_events": total_events,
        "total_registrations": total_registrations,
        "upcoming_events": upcoming_events,
        "past_events": past_events,
        "events_by_category": categories
    }


@app.delete("/registrations/{registration_id}")
def delete_registration(
    registration_id: int,
    db: Session = Depends(get_db)
):
    registration = db.query(RegistrationDB).filter(
        RegistrationDB.id == registration_id
    ).first()

    if not registration:
        raise HTTPException(
            status_code=404,
            detail="Registration not found"
        )

    db.delete(registration)
    db.commit()

    return {
        "message": "Registration deleted successfully",
        "registration_id": registration_id
    }



@app.post("/registrations/{registration_id}/attendance")
def mark_attendance(
    registration_id: int,
    attendance: AttendanceRequest,
    db: Session = Depends(get_db)
):
    registration = db.query(RegistrationDB).filter(
        RegistrationDB.id == registration_id
    ).first()

    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")

    attendance_record = db.query(AttendanceDB).filter(
        AttendanceDB.registration_id == registration_id
    ).first()

    if attendance_record:
        attendance_record.status = attendance.status
        attendance_record.marked_at = datetime.utcnow()
    else:
        attendance_record = AttendanceDB(
            registration_id=registration_id,
            status=attendance.status
        )
        db.add(attendance_record)

    db.commit()
    db.refresh(attendance_record)

    return {
        "message": "Attendance marked successfully",
        "registration_id": registration_id,
        "student_name": registration.student_name,
        "status": attendance_record.status,
        "marked_at": attendance_record.marked_at
    }


@app.get("/events/{event_id}/registrations/export")
def export_registrations(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(EventDB.id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    registrations = db.query(RegistrationDB).filter(
        RegistrationDB.event_id == event_id
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Registration ID",
        "Student Name",
        "Student Email",
        "Registration Date"
    ])

    for registration in registrations:
        writer.writerow([
            registration.id,
            registration.student_name,
            registration.student_email,
            registration.registration_date
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            f"attachment; filename=event_{event_id}_registrations.csv"
        }
    )


@app.get("/events/{event_id}/attendance")
def get_event_attendance(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(
        EventDB.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    records = db.query(
        AttendanceDB,
        RegistrationDB
    ).join(
        RegistrationDB,
        AttendanceDB.registration_id == RegistrationDB.id
    ).filter(
        RegistrationDB.event_id == event_id
    ).all()

    return {
        "event_id": event_id,
        "event_name": event.name,
        "total_records": len(records),
        "attendance": [
            {
                "registration_id": registration.id,
                "student_name": registration.student_name,
                "student_email": registration.student_email,
                "status": attendance.status,
                "marked_at": attendance.marked_at
            }
            for attendance, registration in records
        ]
    }


@app.get("/events/{event_id}/attendance/stats")
def get_attendance_stats(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(
        EventDB.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    total_registered = db.query(RegistrationDB).filter(
        RegistrationDB.event_id == event_id
    ).count()

    total_records = db.query(AttendanceDB).join(
        RegistrationDB,
        AttendanceDB.registration_id == RegistrationDB.id
    ).filter(
        RegistrationDB.event_id == event_id
    ).count()

    present = db.query(AttendanceDB).join(
        RegistrationDB,
        AttendanceDB.registration_id == RegistrationDB.id
    ).filter(
        RegistrationDB.event_id == event_id,
        AttendanceDB.status == "Present"
    ).count()

    absent = db.query(AttendanceDB).join(
        RegistrationDB,
        AttendanceDB.registration_id == RegistrationDB.id
    ).filter(
        RegistrationDB.event_id == event_id,
        AttendanceDB.status == "Absent"
    ).count()

    attendance_percentage = (
        round((present / total_records) * 100, 2)
        if total_records > 0 else 0
    )

    return {
        "event_id": event_id,
        "event_name": event.name,
        "total_registered": total_registered,
        "total_records": total_records,
        "present": present,
        "absent": absent,
        "attendance_percentage": attendance_percentage
    }


@app.get("/events/{event_id}/attendance/report")
def get_attendance_report(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(
        EventDB.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    records = db.query(
        RegistrationDB,
        AttendanceDB
    ).outerjoin(
        AttendanceDB,
        RegistrationDB.id == AttendanceDB.registration_id
    ).filter(
        RegistrationDB.event_id == event_id
    ).all()

    total_registered = len(records)
    present = sum(
        1 for registration, attendance in records
        if attendance and attendance.status == "Present"
    )
    absent = sum(
        1 for registration, attendance in records
        if attendance and attendance.status == "Absent"
    )
    unmarked = total_registered - present - absent

    return {
        "event_id": event_id,
        "event_name": event.name,
        "total_registered": total_registered,
        "present": present,
        "absent": absent,
        "unmarked": unmarked,
        "attendance_percentage": round(
            (present / (present + absent)) * 100 if (present + absent) > 0 else 0, 2
        ) if total_registered > 0 else 0,
        "students": [
            {
                "registration_id": registration.id,
                "student_name": registration.student_name,
                "student_email": registration.student_email,
                "status": attendance.status if attendance else "Not Marked",
                "marked_at": attendance.marked_at if attendance else None
            }
            for registration, attendance in records
        ]
    }


@app.get("/events/{event_id}/attendance/export")
def export_attendance(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = db.query(EventDB).filter(
        EventDB.id == event_id
    ).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    records = db.query(
        RegistrationDB,
        AttendanceDB
    ).outerjoin(
        AttendanceDB,
        RegistrationDB.id == AttendanceDB.registration_id
    ).filter(
        RegistrationDB.event_id == event_id
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Registration ID",
        "Student Name",
        "Student Email",
        "Attendance Status",
        "Marked At"
    ])

    for registration, attendance in records:
        writer.writerow([
            registration.id,
            registration.student_name,
            registration.student_email,
            attendance.status if attendance else "Not Marked",
            attendance.marked_at if attendance else ""
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            f"attachment; filename=event_{event_id}_attendance.csv"
        }
    )


@app.get("/students/{student_email}/attendance")
def get_student_attendance_history(
    student_email: str,
    db: Session = Depends(get_db)
):
    registrations = db.query(
        RegistrationDB,
        EventDB,
        AttendanceDB
    ).join(
        EventDB,
        RegistrationDB.event_id == EventDB.id
    ).outerjoin(
        AttendanceDB,
        RegistrationDB.id == AttendanceDB.registration_id
    ).filter(
        RegistrationDB.student_email == student_email
    ).all()

    if not registrations:
        raise HTTPException(
            status_code=404,
            detail="No registrations found for this student"
        )

    student_name = registrations[0][0].student_name

    present = sum(
        1 for registration, event, attendance in registrations
        if attendance and attendance.status == "Present"
    )

    return {
        "student_name": student_name,
        "student_email": student_email,
        "total_events_registered": len(registrations),
        "total_events_attended": present,
        "attendance_history": [
            {
                "event_id": event.id,
                "event_name": event.name,
                "event_date": event.date,
                "venue": event.venue,
                "registration_id": registration.id,
                "status": attendance.status if attendance else "Not Marked",
                "marked_at": attendance.marked_at if attendance else None
            }
            for registration, event, attendance in registrations
        ]
    }


@app.get("/students/{student_email}/attendance/stats")
def get_student_attendance_stats(
    student_email: str,
    db: Session = Depends(get_db)
):
    records = db.query(
        RegistrationDB,
        AttendanceDB
    ).outerjoin(
        AttendanceDB,
        RegistrationDB.id == AttendanceDB.registration_id
    ).filter(
        RegistrationDB.student_email == student_email
    ).all()

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No registrations found for this student"
        )

    total_registered = len(records)

    present = sum(
        1 for registration, attendance in records
        if attendance and attendance.status == "Present"
    )

    absent = sum(
        1 for registration, attendance in records
        if attendance and attendance.status == "Absent"
    )

    unmarked = total_registered - present - absent

    attendance_percentage = round(
        (present / (present + absent)) * 100 if (present + absent) > 0 else 0, 2
    )

    return {
        "student_name": records[0][0].student_name,
        "student_email": student_email,
        "total_events_registered": total_registered,
        "events_attended": present,
        "events_absent": absent,
        "attendance_not_marked": unmarked,
        "attendance_percentage": attendance_percentage
    }

