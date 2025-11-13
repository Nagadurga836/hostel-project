from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from .common import BaseSchema
from app.models.enums import ComplaintCategory, ComplaintStatus, Priority


class ComplaintBase(BaseSchema):
    """Base complaint schema"""
    complaint_title: str
    complaint_description: str
    complaint_category: ComplaintCategory
    priority: Priority = Priority.MEDIUM
    room_number: Optional[str] = None
    location_details: Optional[str] = None


class ComplaintCreate(ComplaintBase):
    """Complaint creation schema"""
    hostel_id: str
    attachments: Optional[str] = None  # JSON string of file URLs
    
    @validator('complaint_title')
    def validate_title(cls, v):
        if len(v.strip()) < 5:
            raise ValueError('Complaint title must be at least 5 characters long')
        return v.strip()
    
    @validator('complaint_description')
    def validate_description(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('Complaint description must be at least 10 characters long')
        return v.strip()


class ComplaintUpdate(BaseSchema):
    """Complaint update schema"""
    complaint_title: Optional[str] = None
    complaint_description: Optional[str] = None
    complaint_category: Optional[ComplaintCategory] = None
    complaint_status: Optional[ComplaintStatus] = None
    priority: Optional[Priority] = None
    assigned_to: Optional[str] = None
    resolution_notes: Optional[str] = None
    resolution_attachments: Optional[str] = None
    user_rating: Optional[str] = None
    user_feedback: Optional[str] = None


class ComplaintResponse(ComplaintBase):
    """Complaint response schema"""
    id: str
    user_id: str
    hostel_id: str
    complaint_status: ComplaintStatus
    assigned_to: Optional[str] = None
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    attachments: Optional[str] = None
    resolution_notes: Optional[str] = None
    resolution_attachments: Optional[str] = None
    user_rating: Optional[str] = None
    user_feedback: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ComplaintListResponse(BaseSchema):
    """Complaint list response schema"""
    id: str
    complaint_title: str
    complaint_category: ComplaintCategory
    complaint_status: ComplaintStatus
    priority: Priority
    user_id: str
    user_name: str
    hostel_id: str
    hostel_name: str
    room_number: Optional[str] = None
    created_at: datetime


class ComplaintSearchParams(BaseSchema):
    """Complaint search parameters"""
    user_id: Optional[str] = None
    hostel_id: Optional[str] = None
    complaint_status: Optional[ComplaintStatus] = None
    complaint_category: Optional[ComplaintCategory] = None
    priority: Optional[Priority] = None
    assigned_to: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


class ComplaintAssignment(BaseSchema):
    """Complaint assignment schema"""
    complaint_id: str
    assigned_to: str
    notes: Optional[str] = None


class ComplaintResolution(BaseSchema):
    """Complaint resolution schema"""
    complaint_id: str
    resolution_notes: str
    resolution_attachments: Optional[str] = None
    
    @validator('resolution_notes')
    def validate_resolution(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('Resolution notes must be at least 10 characters long')
        return v.strip()