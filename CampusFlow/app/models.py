from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class EventDB(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    venue = Column(String, nullable=False)
    date = Column(String, nullable=False)
    category = Column(String, nullable=False, default="General")
    capacity = Column(Integer, nullable=False, default=100)

    registrations = relationship(
        "RegistrationDB",
        back_populates="event",
        cascade="all, delete-orphan"
    )


class RegistrationDB(Base):
    __tablename__ = "registrations"

    __table_args__ = (
        UniqueConstraint(
            "event_id",
            "student_email",
            name="uq_event_student_email"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    student_name = Column(String, nullable=False)
    student_email = Column(String, nullable=False)
    registration_date = Column(DateTime, default=datetime.utcnow)

    event = relationship("EventDB", back_populates="registrations")


class AttendanceDB(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    registration_id = Column(
        Integer,
        ForeignKey("registrations.id"),
        nullable=False,
        unique=True
    )
    status = Column(String, nullable=False, default="Absent")
    marked_at = Column(DateTime, default=datetime.utcnow)

    registration = relationship("RegistrationDB")