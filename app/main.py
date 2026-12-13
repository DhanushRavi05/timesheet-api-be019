from collections import defaultdict
from datetime import date, timedelta
from typing import Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import TimesheetEntry
from app.schemas import TimesheetCreate, TimesheetResponse, WeeklySummaryResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Timesheet API (BE-019)",
    description="REST API for logging timesheet entries, querying logs, and aggregating weekly hours.",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    return {"status": "ok", "task_id": "BE-019"}


@app.post("/api/v1/timesheets", response_model=TimesheetResponse, status_code=status.HTTP_201_CREATED)
def create_timesheet(payload: TimesheetCreate, db: Session = Depends(get_db)):
    duplicate = (
        db.query(TimesheetEntry)
        .filter(
            TimesheetEntry.employee_id == payload.employee_id,
            TimesheetEntry.project_code == payload.project_code,
            TimesheetEntry.work_date == payload.work_date,
            TimesheetEntry.hours == payload.hours,
            TimesheetEntry.notes == payload.notes,
        )
        .first()
    )
    if duplicate:
        return duplicate

    daily_existing = (
        db.query(TimesheetEntry)
        .filter(
            TimesheetEntry.employee_id == payload.employee_id,
            TimesheetEntry.work_date == payload.work_date,
        )
        .all()
    )
    current_day_hours = sum(row.hours for row in daily_existing)
    if current_day_hours + payload.hours > 24.0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Daily limit of 24 hours exceeded ({current_day_hours}h already logged on {payload.work_date}).",
        )

    entry = TimesheetEntry(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@app.get("/api/v1/timesheets", response_model=list[TimesheetResponse])
def list_timesheets(
    employee_id: Optional[str] = Query(default=None),
    project_code: Optional[str] = Query(default=None),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(TimesheetEntry)
    if employee_id:
        query = query.filter(TimesheetEntry.employee_id == employee_id)
    if project_code:
        query = query.filter(TimesheetEntry.project_code == project_code)
    if start_date:
        query = query.filter(TimesheetEntry.work_date >= start_date)
    if end_date:
        query = query.filter(TimesheetEntry.work_date <= end_date)

    return query.order_by(TimesheetEntry.work_date.desc(), TimesheetEntry.id.desc()).all()


@app.get("/api/v1/timesheets/weekly-summary", response_model=WeeklySummaryResponse)
def get_weekly_summary(
    employee_id: str = Query(..., min_length=2),
    week_start: date = Query(..., description="Start date of the target 7-day window (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    week_end = week_start + timedelta(days=6)
    entries = (
        db.query(TimesheetEntry)
        .filter(
            TimesheetEntry.employee_id == employee_id,
            TimesheetEntry.work_date >= week_start,
            TimesheetEntry.work_date <= week_end,
        )
        .order_by(TimesheetEntry.work_date.asc(), TimesheetEntry.id.asc())
        .all()
    )

    project_totals: dict[str, float] = defaultdict(float)
    for item in entries:
        project_totals[item.project_code] = round(project_totals[item.project_code] + item.hours, 2)

    total_hours = round(sum(item.hours for item in entries), 2)

    return WeeklySummaryResponse(
        employee_id=employee_id,
        week_start=week_start,
        week_end=week_end,
        total_hours=total_hours,
        entry_count=len(entries),
        hours_by_project=dict(project_totals),
        entries=entries,
    )


@app.delete("/api/v1/timesheets/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_timesheet(entry_id: int, db: Session = Depends(get_db)):
    entry = db.query(TimesheetEntry).filter(TimesheetEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Timesheet entry not found.")
    db.delete(entry)
    db.commit()
    return None
