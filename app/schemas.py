from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TimesheetCreate(BaseModel):
    employee_id: str = Field(..., min_length=2, max_length=32, examples=["EMP-001"])
    employee_name: str = Field(..., min_length=2, max_length=120, examples=["Aarav Menon"])
    project_code: str = Field(..., min_length=2, max_length=32, examples=["PRJ-101"])
    work_date: date = Field(..., examples=["2026-12-07"])
    hours: float = Field(..., gt=0, le=24, examples=[7.5])
    notes: Optional[str] = Field(default=None, max_length=300, examples=["API endpoint development"])

    @field_validator("hours")
    @classmethod
    def validate_quarter_hour_increments(cls, v: float) -> float:
        if round(v * 100) % 25 != 0:
            raise ValueError("Hours must be in increments of 0.25 (e.g., 0.5, 1.0, 7.5)")
        return round(v, 2)


class TimesheetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: str
    employee_name: str
    project_code: str
    work_date: date
    hours: float
    notes: Optional[str]
    status: str
    created_at: datetime


class WeeklySummaryResponse(BaseModel):
    employee_id: str
    week_start: date
    week_end: date
    total_hours: float
    entry_count: int
    hours_by_project: dict[str, float]
    entries: list[TimesheetResponse]
