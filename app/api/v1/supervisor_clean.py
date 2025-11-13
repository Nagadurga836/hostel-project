from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import date

from app.core.database import get_db
from app.core.security import verify_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

def get_current_user_from_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Extract and verify user from JWT token"""
    try:
        token = credentials.credentials
        return verify_token(token)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

from app.schemas.common import MessageResponse, PaginatedResponse
from app.models.user_clean import User
from app.models.complaint_clean import Complaint
from app.models.attendance_clean import Attendance
from app.models.leave_application_clean import LeaveApplication
from app.models.enums import UserType, ComplaintStatus, AttendanceStatus, LeaveStatus

router = APIRouter()


def get_supervisor_user(current_user: dict = Depends(get_current_user_from_token), db: Session = Depends(get_db)):
    """Get current supervisor user - single hostel context"""
    user = db.query(User).filter(User.id == current_user["sub"]).first()
    if not user or user.user_type not in [UserType.SUPERVISOR, UserType.ADMIN, UserType.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Supervisor access required"
        )
    return user


# Dashboard APIs - Property-specific metrics, active complaints, pending tasks
@router.get("/dashboard/metrics")
async def get_supervisor_dashboard_metrics(
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Property-specific metrics, active complaints, pending tasks"""
    
    # Filter by supervisor's hostel context
    hostel_filter = {}
    if supervisor.hostel_id:
        hostel_filter["hostel_id"] = supervisor.hostel_id
    
    # Active complaints
    active_complaints = db.query(Complaint).filter(
        Complaint.complaint_status.in_([ComplaintStatus.OPEN, ComplaintStatus.IN_PROGRESS]),
        **hostel_filter
    ).count()
    
    # Pending tasks
    pending_tasks = db.query(Complaint).filter(
        Complaint.assigned_to == supervisor.id,
        Complaint.complaint_status == ComplaintStatus.IN_PROGRESS
    ).count()
    
    return {
        "active_complaints": active_complaints,
        "pending_tasks": pending_tasks,
        "hostel_id": supervisor.hostel_id
    }


# Quick-action endpoints
@router.get("/dashboard/quick-stats")
async def get_quick_stats(
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Quick-action endpoints for supervisor dashboard"""
    
    hostel_filter = {}
    if supervisor.hostel_id:
        hostel_filter["hostel_id"] = supervisor.hostel_id
    
    today = date.today()
    
    # Today's attendance stats
    today_present = db.query(Attendance).filter(
        Attendance.attendance_date == today,
        Attendance.attendance_status == AttendanceStatus.PRESENT,
        **hostel_filter
    ).count()
    
    # Pending leave approvals
    pending_leaves = db.query(LeaveApplication).join(User, LeaveApplication.student_id == User.id).filter(
        LeaveApplication.leave_status == LeaveStatus.PENDING,
        **hostel_filter
    ).count()
    
    return {
        "today_present": today_present,
        "pending_leaves": pending_leaves,
        "hostel_id": supervisor.hostel_id
    }


# Complaint Handling - APIs for receiving, processing, resolving complaints
@router.get("/complaints")
async def get_complaints(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[ComplaintStatus] = None,
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """APIs for receiving, processing, resolving complaints with permission-based filtering"""
    
    query = db.query(Complaint)
    
    # Permission-based filtering - single hostel context
    if supervisor.hostel_id:
        query = query.filter(Complaint.hostel_id == supervisor.hostel_id)
    
    if status:
        query = query.filter(Complaint.complaint_status == status)
    
    total = query.count()
    complaints = query.offset((page - 1) * size).limit(size).all()
    
    complaint_responses = []
    for complaint in complaints:
        user = db.query(User).filter(User.id == complaint.user_id).first()
        complaint_responses.append({
            "id": complaint.id,
            "complaint_title": complaint.complaint_title,
            "complaint_category": complaint.complaint_category,
            "complaint_status": complaint.complaint_status,
            "priority": complaint.priority,
            "user_id": complaint.user_id,
            "user_name": user.name if user else "Unknown",
            "hostel_id": complaint.hostel_id,
            "room_number": complaint.room_number,
            "created_at": complaint.created_at
        })
    
    return {
        "items": complaint_responses,
        "total": total,
        "page": page,
        "size": size
    }


@router.put("/complaints/{complaint_id}/resolve")
async def resolve_complaint(
    complaint_id: str,
    resolution_notes: str,
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Resolve complaint within supervisor authority"""
    
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    
    # Check supervisor authority - single hostel context
    if supervisor.hostel_id and complaint.hostel_id != supervisor.hostel_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    complaint.complaint_status = ComplaintStatus.RESOLVED
    complaint.resolution_notes = resolution_notes
    complaint.resolved_at = func.now()
    
    db.commit()
    
    return {"message": "Complaint resolved successfully"}


# Attendance Operations - Record attendance, approve short leaves, track absences
@router.get("/attendance")
async def get_attendance_records(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    user_id: Optional[str] = None,
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Record attendance, track absences within supervisor authority"""
    
    query = db.query(Attendance)
    
    # Filter by supervisor's hostel authority
    if supervisor.hostel_id:
        query = query.filter(Attendance.hostel_id == supervisor.hostel_id)
    
    if date_from:
        query = query.filter(Attendance.attendance_date >= date_from)
    if date_to:
        query = query.filter(Attendance.attendance_date <= date_to)
    if user_id:
        query = query.filter(Attendance.user_id == user_id)
    
    total = query.count()
    attendance_records = query.offset((page - 1) * size).limit(size).all()
    
    attendance_responses = []
    for record in attendance_records:
        user = db.query(User).filter(User.id == record.user_id).first()
        attendance_responses.append({
            "id": record.id,
            "user_id": record.user_id,
            "user_name": user.name if user else "Unknown",
            "attendance_date": record.attendance_date,
            "attendance_status": record.attendance_status,
            "check_in_time": record.check_in_time,
            "check_out_time": record.check_out_time,
            "created_at": record.created_at
        })
    
    return {
        "items": attendance_responses,
        "total": total,
        "page": page,
        "size": size
    }


@router.post("/attendance/{user_id}/approve-leave")
async def approve_short_leave(
    user_id: str,
    attendance_id: str,
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Approve short leaves within supervisor authority"""
    
    attendance = db.query(Attendance).filter(
        Attendance.id == attendance_id,
        Attendance.user_id == user_id
    ).first()
    
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    # Check supervisor authority
    if supervisor.hostel_id and attendance.hostel_id != supervisor.hostel_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    attendance.leave_approved_by = supervisor.id
    attendance.leave_approved_at = func.now()
    attendance.attendance_status = AttendanceStatus.EXCUSED
    
    db.commit()
    
    return {"message": "Leave approved successfully"}


# Leave Applications - Approve short leaves within supervisor authority
@router.get("/leave-applications")
async def get_leave_applications(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[LeaveStatus] = None,
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Get leave applications within supervisor authority"""
    
    query = db.query(LeaveApplication).join(User, LeaveApplication.student_id == User.id)
    
    # Filter by supervisor's hostel authority
    if supervisor.hostel_id:
        query = query.filter(User.hostel_id == supervisor.hostel_id)
    
    if status:
        query = query.filter(LeaveApplication.leave_status == status)
    
    total = query.count()
    leave_applications = query.offset((page - 1) * size).limit(size).all()
    
    leave_responses = []
    for leave_app in leave_applications:
        student = db.query(User).filter(User.id == leave_app.student_id).first()
        leave_responses.append({
            "id": leave_app.id,
            "student_id": leave_app.student_id,
            "student_name": student.name if student else "Unknown",
            "leave_start_date": leave_app.leave_start_date,
            "leave_end_date": leave_app.leave_end_date,
            "leave_reason": leave_app.leave_reason,
            "leave_status": leave_app.leave_status,
            "leave_type": leave_app.leave_type,
            "emergency_contact": leave_app.emergency_contact,
            "created_at": leave_app.created_at
        })
    
    return {
        "items": leave_responses,
        "total": total,
        "page": page,
        "size": size
    }


@router.put("/leave-applications/{leave_id}/approve")
async def approve_leave_application(
    leave_id: str,
    supervisor: User = Depends(get_supervisor_user),
    db: Session = Depends(get_db)
):
    """Approve short leaves within supervisor authority"""
    
    leave_app = db.query(LeaveApplication).filter(LeaveApplication.id == leave_id).first()
    if not leave_app:
        raise HTTPException(status_code=404, detail="Leave application not found")
    
    # Check supervisor authority
    student = db.query(User).filter(User.id == leave_app.student_id).first()
    if supervisor.hostel_id and student.hostel_id != supervisor.hostel_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if leave_app.leave_status != LeaveStatus.PENDING:
        raise HTTPException(status_code=400, detail="Leave application is not pending")
    
    leave_app.leave_status = LeaveStatus.APPROVED
    leave_app.approved_by = supervisor.id
    leave_app.approved_at = func.now()
    
    db.commit()
    
    return {"message": "Leave application approved successfully"}