from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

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
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.hostel import HostelResponse, HostelListResponse, HostelSearchParams
from app.schemas.room import RoomResponse, RoomSearchParams
from app.schemas.booking import BookingResponse, BookingCreate, BookingUpdate
from app.schemas.payment import PaymentResponse, PaymentSearchParams
from app.schemas.complaint import ComplaintResponse, ComplaintCreate, ComplaintUpdate
from app.schemas.notice import NoticeResponse, NoticeSearchParams
from app.schemas.leave_application import (
    LeaveApplicationResponse, LeaveApplicationCreate, LeaveApplicationListResponse
)
from app.schemas.common import MessageResponse, PaginatedResponse
from app.models.user import User
from app.models.hostel import Hostel
from app.models.room import Room
from app.models.booking import Booking
from app.models.payment import Payment
from app.models.complaint import Complaint
from app.models.notice import Notice
from app.models.leave_application import LeaveApplication
from app.models.enums import UserType, BookingStatus, PaymentStatus, LeaveStatus

router = APIRouter()


def get_student_user(current_user: dict = Depends(get_current_user_from_token), db: Session = Depends(get_db)):
    """Get current student user"""
    user = db.query(User).filter(User.id == current_user["sub"]).first()
    if not user or user.user_type != UserType.STUDENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student access required"
        )
    return user


# Profile Management
@router.get("/profile", response_model=UserResponse)
async def get_student_profile(
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get student profile"""
    return student


@router.put("/profile", response_model=UserResponse)
async def update_student_profile(
    profile_data: UserUpdate,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Update student profile"""
    
    # Students can only update certain fields
    allowed_fields = {
        'name', 'phone', 'profile_image', 'emergency_contact_name', 
        'emergency_contact_phone', 'address'
    }
    
    update_data = {k: v for k, v in profile_data.dict(exclude_unset=True).items() 
                   if k in allowed_fields}
    
    for field, value in update_data.items():
        setattr(student, field, value)
    
    db.commit()
    db.refresh(student)
    
    return student


# Hostel Search and Booking
@router.get("/hostels", response_model=PaginatedResponse[HostelListResponse])
async def search_hostels(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    city: Optional[str] = None,
    state: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    verified_only: bool = True,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Search available hostels"""
    
    query = db.query(Hostel).filter(Hostel.is_active == True)
    
    if verified_only:
        query = query.filter(Hostel.is_verified == True)
    
    if city:
        query = query.filter(Hostel.city.ilike(f"%{city}%"))
    
    if state:
        query = query.filter(Hostel.state.ilike(f"%{state}%"))
    
    if min_price:
        query = query.filter(Hostel.price_per_month >= min_price)
    
    if max_price:
        query = query.filter(Hostel.price_per_month <= max_price)
    
    if min_rating:
        query = query.filter(Hostel.rating >= min_rating)
    
    # Only show hostels with available rooms
    query = query.filter(Hostel.available_rooms > 0)
    
    total = query.count()
    hostels = query.offset((page - 1) * size).limit(size).all()
    
    # Convert to list response format
    hostel_responses = [
        HostelListResponse(
            id=h.id,
            name=h.name,
            city=h.city,
            state=h.state,
            price_per_month=h.price_per_month,
            rating=h.rating,
            total_reviews=h.total_reviews,
            available_rooms=h.available_rooms,
            is_verified=h.is_verified,
            images=h.images
        ) for h in hostels
    ]
    
    return PaginatedResponse.create(hostel_responses, total, page, size)


@router.get("/hostels/{hostel_id}", response_model=HostelResponse)
async def get_hostel_details(
    hostel_id: str,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get hostel details"""
    
    hostel = db.query(Hostel).filter(
        Hostel.id == hostel_id,
        Hostel.is_active == True
    ).first()
    
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    return hostel


@router.get("/hostels/{hostel_id}/rooms", response_model=PaginatedResponse[RoomResponse])
async def get_hostel_rooms(
    hostel_id: str,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    room_type: Optional[str] = None,
    available_only: bool = True,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get rooms in a hostel"""
    
    # Verify hostel exists
    hostel = db.query(Hostel).filter(Hostel.id == hostel_id).first()
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    query = db.query(Room).filter(Room.hostel_id == hostel_id)
    
    if room_type:
        query = query.filter(Room.room_type == room_type)
    
    if available_only:
        query = query.filter(
            Room.current_occupancy < Room.capacity,
            Room.is_under_maintenance == False
        )
    
    total = query.count()
    rooms = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(rooms, total, page, size)


# Booking Management
@router.get("/bookings", response_model=PaginatedResponse[BookingResponse])
async def get_student_bookings(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[BookingStatus] = None,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get student's bookings"""
    
    query = db.query(Booking).filter(Booking.user_id == student.id)
    
    if status:
        query = query.filter(Booking.booking_status == status)
    
    total = query.count()
    bookings = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(bookings, total, page, size)


@router.post("/bookings", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_data: BookingCreate,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Create a new booking"""
    
    # Verify room exists and is available
    room = db.query(Room).filter(Room.id == booking_data.room_id).first()
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    if not room.is_available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room is not available"
        )
    
    # Check if student already has an active booking
    existing_booking = db.query(Booking).filter(
        Booking.user_id == student.id,
        Booking.booking_status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN])
    ).first()
    
    if existing_booking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active booking"
        )
    
    # Calculate pricing
    monthly_rent = room.price_per_month
    security_deposit = monthly_rent  # Assume security deposit = 1 month rent
    total_amount = (monthly_rent * booking_data.duration_months) + security_deposit
    
    booking = Booking(
        user_id=student.id,
        hostel_id=booking_data.hostel_id,
        room_id=booking_data.room_id,
        check_in_date=booking_data.check_in_date,
        check_out_date=booking_data.check_out_date,
        duration_months=booking_data.duration_months,
        monthly_rent=monthly_rent,
        security_deposit=security_deposit,
        total_amount=total_amount,
        special_requests=booking_data.special_requests
    )
    
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    return booking


@router.put("/bookings/{booking_id}/cancel", response_model=MessageResponse)
async def cancel_booking(
    booking_id: str,
    cancellation_reason: str,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Cancel a booking"""
    
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == student.id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.booking_status not in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel this booking"
        )
    
    booking.booking_status = BookingStatus.CANCELLED
    booking.cancellation_reason = cancellation_reason
    booking.cancelled_at = func.now()
    
    db.commit()
    
    return MessageResponse(message="Booking cancelled successfully")


# Payment Management
@router.get("/payments", response_model=PaginatedResponse[PaymentResponse])
async def get_student_payments(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[PaymentStatus] = None,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get student's payments"""
    
    query = db.query(Payment).filter(Payment.user_id == student.id)
    
    if status:
        query = query.filter(Payment.payment_status == status)
    
    total = query.count()
    payments = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(payments, total, page, size)


# Complaint Management
@router.get("/complaints", response_model=PaginatedResponse[ComplaintResponse])
async def get_student_complaints(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get student's complaints"""
    
    query = db.query(Complaint).filter(Complaint.user_id == student.id)
    
    total = query.count()
    complaints = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(complaints, total, page, size)


@router.post("/complaints", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
async def create_complaint(
    complaint_data: ComplaintCreate,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Create a new complaint"""
    
    # Verify student is in the hostel
    if not student.hostel_id or student.hostel_id != complaint_data.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You can only create complaints for your hostel"
        )
    
    complaint = Complaint(
        user_id=student.id,
        **complaint_data.dict()
    )
    
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    
    return complaint


# Notice Management
@router.get("/notices", response_model=PaginatedResponse[NoticeResponse])
async def get_student_notices(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    notice_type: Optional[str] = None,
    urgent_only: bool = False,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get notices for student's hostel"""
    
    if not student.hostel_id:
        return PaginatedResponse.create([], 0, page, size)
    
    query = db.query(Notice).filter(
        Notice.hostel_id == student.hostel_id,
        Notice.is_active == True
    )
    
    if notice_type:
        query = query.filter(Notice.notice_type == notice_type)
    
    if urgent_only:
        query = query.filter(Notice.is_urgent == True)
    
    # Filter by target audience
    from app.models.enums import TargetAudience
    query = query.filter(
        (Notice.target_audience == TargetAudience.ALL) |
        (Notice.target_audience == TargetAudience.STUDENTS)
    )
    
    total = query.count()
    notices = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(notices, total, page, size)


# Leave Application Management
@router.get("/leave-applications", response_model=PaginatedResponse[LeaveApplicationListResponse])
async def get_student_leave_applications(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[LeaveStatus] = None,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get student's leave applications"""
    
    query = db.query(LeaveApplication).filter(LeaveApplication.student_id == student.id)
    
    if status:
        query = query.filter(LeaveApplication.leave_status == status)
    
    # Order by creation date (newest first)
    query = query.order_by(LeaveApplication.created_at.desc())
    
    total = query.count()
    leave_applications = query.offset((page - 1) * size).limit(size).all()
    
    # Convert to response format
    leave_responses = []
    for leave_app in leave_applications:
        leave_responses.append(LeaveApplicationListResponse(
            id=leave_app.id,
            student_id=leave_app.student_id,
            student_name=student.name,
            leave_start_date=leave_app.leave_start_date,
            leave_end_date=leave_app.leave_end_date,
            leave_reason=leave_app.leave_reason,
            leave_status=leave_app.leave_status,
            leave_type=leave_app.leave_type,
            emergency_contact=leave_app.emergency_contact,
            created_at=leave_app.created_at,
            duration_days=leave_app.leave_duration_days
        ))
    
    return PaginatedResponse.create(leave_responses, total, page, size)


@router.post("/leave-applications", response_model=LeaveApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_leave_application(
    leave_data: LeaveApplicationCreate,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Create a new leave application"""
    
    # Verify student is in a hostel
    if not student.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must be assigned to a hostel to apply for leave"
        )
    
    # Check if there's already a pending leave application
    existing_leave = db.query(LeaveApplication).filter(
        LeaveApplication.student_id == student.id,
        LeaveApplication.leave_status == LeaveStatus.PENDING
    ).first()
    
    if existing_leave:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a pending leave application"
        )
    
    # Calculate duration in days
    duration_days = (leave_data.leave_end_date - leave_data.leave_start_date).days + 1
    
    leave_application = LeaveApplication(
        student_id=student.id,
        leave_start_date=leave_data.leave_start_date,
        leave_end_date=leave_data.leave_end_date,
        leave_reason=leave_data.leave_reason,
        leave_type=leave_data.leave_type,
        emergency_contact=leave_data.emergency_contact,
        leave_duration_days=duration_days,
        leave_status=LeaveStatus.PENDING
    )
    
    db.add(leave_application)
    db.commit()
    db.refresh(leave_application)
    
    return leave_application


@router.get("/leave-applications/{leave_id}", response_model=LeaveApplicationResponse)
async def get_leave_application_details(
    leave_id: str,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Get leave application details"""
    
    leave_app = db.query(LeaveApplication).filter(
        LeaveApplication.id == leave_id,
        LeaveApplication.student_id == student.id
    ).first()
    
    if not leave_app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave application not found"
        )
    
    return leave_app


@router.put("/leave-applications/{leave_id}/cancel", response_model=MessageResponse)
async def cancel_leave_application(
    leave_id: str,
    student: User = Depends(get_student_user),
    db: Session = Depends(get_db)
):
    """Cancel a leave application (only if pending)"""
    
    leave_app = db.query(LeaveApplication).filter(
        LeaveApplication.id == leave_id,
        LeaveApplication.student_id == student.id
    ).first()
    
    if not leave_app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave application not found"
        )
    
    if leave_app.leave_status != LeaveStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending leave applications can be cancelled"
        )
    
    leave_app.leave_status = LeaveStatus.CANCELLED
    db.commit()
    
    return MessageResponse(message="Leave application cancelled successfully")