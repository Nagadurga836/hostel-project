from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional
from .common import BaseSchema
from app.models.enums import AttendanceStatus


class AttendanceBase(BaseSchema):
    user_id: str
    hostel_id: str
    attendance_date: date
    attendance_status: AttendanceStatus = AttendanceStatus.PRESENT
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    leave_type: Optional[str] = None
    leave_reason: Optional[str] = None
    notes: Optional[str] = None


class AttendanceCreate(AttendanceBase):
    pass


class AttendanceUpdate(BaseModel):
    attendance_status: Optional[AttendanceStatus] = None
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    leave_type: Optional[str] = None
    leave_reason: Optional[str] = None
    notes: Optional[str] = None
    supervisor_remarks: Optional[str] = None


class AttendanceResponse(AttendanceBase):
    id: str
    marked_by: Optional[str] = None
    leave_approved_by: Optional[str] = None
    leave_approved_at: Optional[datetime] = None
    supervisor_remarks: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class AttendanceListResponse(BaseSchema):
    id: str
    user_id: str
    user_name: str
    attendance_date: date
    attendance_status: AttendanceStatus
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AttendanceSearchParams(BaseSchema):
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    user_id: Optional[str] = None
    status: Optional[AttendanceStatus] = None
    hostel_id: Optional[str] = None