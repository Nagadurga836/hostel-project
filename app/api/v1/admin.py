from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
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
from app.schemas.hostel import HostelResponse, HostelUpdate
from app.schemas.room import RoomResponse, RoomCreate, RoomUpdate
from app.schemas.payment import PaymentResponse, PaymentCreate, PaymentUpdate
from app.schemas.notice import NoticeResponse, NoticeCreate, NoticeUpdate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.models.user import User
from app.models.hostel import Hostel
from app.models.room import Room
from app.models.payment import Payment
from app.models.notice import Notice
from app.models.enums import UserType

router = APIRouter()


def get_admin_user(current_user: dict = Depends(get_current_user_from_token), db: Session = Depends(get_db)):
    """Get current admin user"""
    user = db.query(User).filter(User.id == current_user["sub"]).first()
    if not user or user.user_type not in [UserType.ADMIN, UserType.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user


# Hostel Management
@router.get("/hostel", response_model=HostelResponse)
async def get_admin_hostel(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get admin's hostel"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    hostel = db.query(Hostel).filter(Hostel.id == admin.hostel_id).first()
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    return hostel


@router.put("/hostel", response_model=HostelResponse)
async def update_admin_hostel(
    hostel_data: HostelUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update admin's hostel"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    hostel = db.query(Hostel).filter(Hostel.id == admin.hostel_id).first()
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    # Update fields
    for field, value in hostel_data.dict(exclude_unset=True).items():
        setattr(hostel, field, value)
    
    db.commit()
    db.refresh(hostel)
    
    return hostel


# Room Management
@router.get("/rooms", response_model=PaginatedResponse[RoomResponse])
async def get_rooms(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    room_type: Optional[str] = None,
    available_only: bool = False,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get rooms in admin's hostel"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    query = db.query(Room).filter(Room.hostel_id == admin.hostel_id)
    
    if room_type:
        query = query.filter(Room.room_type == room_type)
    
    if available_only:
        query = query.filter(Room.current_occupancy < Room.capacity)
    
    total = query.count()
    rooms = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(rooms, total, page, size)


@router.post("/rooms", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(
    room_data: RoomCreate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new room"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    # Ensure room is created in admin's hostel
    room_data.hostel_id = admin.hostel_id
    
    # Check if room number already exists
    existing_room = db.query(Room).filter(
        Room.hostel_id == admin.hostel_id,
        Room.room_number == room_data.room_number
    ).first()
    
    if existing_room:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room number already exists"
        )
    
    room = Room(**room_data.dict())
    db.add(room)
    db.commit()
    db.refresh(room)
    
    return room


@router.put("/rooms/{room_id}", response_model=RoomResponse)
async def update_room(
    room_id: str,
    room_data: RoomUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update room"""
    
    room = db.query(Room).filter(
        Room.id == room_id,
        Room.hostel_id == admin.hostel_id
    ).first()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    # Update fields
    for field, value in room_data.dict(exclude_unset=True).items():
        setattr(room, field, value)
    
    db.commit()
    db.refresh(room)
    
    return room


# User Management (Students in hostel)
@router.get("/students", response_model=PaginatedResponse[UserResponse])
async def get_students(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get students in admin's hostel"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    query = db.query(User).filter(
        User.user_type == UserType.STUDENT,
        User.hostel_id == admin.hostel_id
    )
    
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%")) |
            (User.phone.ilike(f"%{search}%"))
        )
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    total = query.count()
    students = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(students, total, page, size)


@router.put("/students/{student_id}", response_model=UserResponse)
async def update_student(
    student_id: str,
    student_data: UserUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update student information"""
    
    student = db.query(User).filter(
        User.id == student_id,
        User.user_type == UserType.STUDENT,
        User.hostel_id == admin.hostel_id
    ).first()
    
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )
    
    # Update fields
    for field, value in student_data.dict(exclude_unset=True).items():
        setattr(student, field, value)
    
    db.commit()
    db.refresh(student)
    
    return student


# Payment Management
@router.get("/payments", response_model=PaginatedResponse[PaymentResponse])
async def get_payments(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    fee_type: Optional[str] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get payments for admin's hostel"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    query = db.query(Payment).filter(Payment.hostel_id == admin.hostel_id)
    
    if status:
        query = query.filter(Payment.payment_status == status)
    
    if fee_type:
        query = query.filter(Payment.fee_type == fee_type)
    
    total = query.count()
    payments = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(payments, total, page, size)


@router.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payment_data: PaymentCreate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new payment record"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    # Ensure payment is for admin's hostel
    payment_data.hostel_id = admin.hostel_id
    
    # Verify user exists and is in the hostel
    user = db.query(User).filter(
        User.id == payment_data.user_id,
        User.hostel_id == admin.hostel_id
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found in this hostel"
        )
    
    payment = Payment(**payment_data.dict())
    db.add(payment)
    db.commit()
    db.refresh(payment)
    
    return payment


# Notice Management
@router.get("/notices", response_model=PaginatedResponse[NoticeResponse])
async def get_notices(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    notice_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get notices for admin's hostel"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    query = db.query(Notice).filter(Notice.hostel_id == admin.hostel_id)
    
    if notice_type:
        query = query.filter(Notice.notice_type == notice_type)
    
    if is_active is not None:
        query = query.filter(Notice.is_active == is_active)
    
    total = query.count()
    notices = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(notices, total, page, size)


@router.post("/notices", response_model=NoticeResponse, status_code=status.HTTP_201_CREATED)
async def create_notice(
    notice_data: NoticeCreate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new notice"""
    
    if not admin.hostel_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hostel assigned to admin"
        )
    
    # Ensure notice is for admin's hostel
    notice_data.hostel_id = admin.hostel_id
    
    notice = Notice(**notice_data.dict())
    notice.created_by = admin.id
    
    db.add(notice)
    db.commit()
    db.refresh(notice)
    
    return notice


@router.put("/notices/{notice_id}", response_model=NoticeResponse)
async def update_notice(
    notice_id: str,
    notice_data: NoticeUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update notice"""
    
    notice = db.query(Notice).filter(
        Notice.id == notice_id,
        Notice.hostel_id == admin.hostel_id
    ).first()
    
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notice not found"
        )
    
    # Update fields
    for field, value in notice_data.dict(exclude_unset=True).items():
        setattr(notice, field, value)
    
    db.commit()
    db.refresh(notice)
    
    return notice