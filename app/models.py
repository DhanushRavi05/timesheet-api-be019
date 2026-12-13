from datetime import datetime, timezone
from sqlalchemy import Column, Date, DateTime, Float, Integer, String
from app.database import Base


class TimesheetEntry(Base):
    __tablename__ = "timesheet_entries"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(32), index=True, nullable=False)
    employee_name = Column(String(120), nullable=False)
    project_code = Column(String(32), index=True, nullable=False)
    work_date = Column(Date, index=True, nullable=False)
    hours = Column(Float, nullable=False)
    notes = Column(String(300), nullable=True)
    status = Column(String(24), default="SUBMITTED", nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
