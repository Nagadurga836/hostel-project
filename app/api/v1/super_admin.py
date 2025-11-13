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
from app.schemas.user import UserResponse, UserCreate, UserUpdate
from app.schemas.hostel import HostelResponse, HostelCreate, HostelUpdate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.models.user import User
from app.models.hostel import Hostel
from app.models.enums import UserType

router = APIRouter()


def get_super_admin_user(current_user: dict = Depends(get_current_user_from_token), db: Session = Depends(get_db)):
    """Get current super admin user"""
    user = db.query(User).filter(User.id == current_user["sub"]).first()
    if not user or user.user_type != UserType.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Super admin access required"
        )
    return user


# User Management
@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def get_all_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    user_type: Optional[UserType] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users with filtering"""
    
    query = db.query(User)
    
    if user_type:
        query = query.filter(User.user_type == user_type)
    
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%")) |
            (User.phone.ilike(f"%{search}%"))
        )
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    total = query.count()
    users = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(users, total, page, size)


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new user"""
    
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.email == user_data.email) | (User.phone == user_data.phone)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email or phone already exists"
        )
    
    from app.core.security import get_password_hash
    user = User(
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        user_type=user_data.user_type,
        password_hash=get_password_hash(user_data.password)
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Update user"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    for field, value in user_data.dict(exclude_unset=True).items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return user


@router.delete("/users/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: str,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Delete user"""
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    db.delete(user)
    db.commit()
    
    return MessageResponse(message="User deleted successfully")


# Hostel Management
@router.get("/hostels", response_model=PaginatedResponse[HostelResponse])
async def get_all_hostels(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    city: Optional[str] = None,
    is_active: Optional[bool] = None,
    is_verified: Optional[bool] = None,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Get all hostels with filtering"""
    
    query = db.query(Hostel)
    
    if search:
        query = query.filter(
            (Hostel.name.ilike(f"%{search}%")) |
            (Hostel.address.ilike(f"%{search}%"))
        )
    
    if city:
        query = query.filter(Hostel.city.ilike(f"%{city}%"))
    
    if is_active is not None:
        query = query.filter(Hostel.is_active == is_active)
    
    if is_verified is not None:
        query = query.filter(Hostel.is_verified == is_verified)
    
    total = query.count()
    hostels = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(hostels, total, page, size)


@router.post("/hostels", response_model=HostelResponse, status_code=status.HTTP_201_CREATED)
async def create_hostel(
    hostel_data: HostelCreate,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new hostel"""
    
    hostel = Hostel(**hostel_data.dict())
    hostel.available_rooms = hostel.total_rooms
    
    db.add(hostel)
    db.commit()
    db.refresh(hostel)
    
    return hostel


@router.put("/hostels/{hostel_id}", response_model=HostelResponse)
async def update_hostel(
    hostel_id: str,
    hostel_data: HostelUpdate,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Update hostel"""
    
    hostel = db.query(Hostel).filter(Hostel.id == hostel_id).first()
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


@router.put("/hostels/{hostel_id}/verify", response_model=MessageResponse)
async def verify_hostel(
    hostel_id: str,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Verify hostel"""
    
    hostel = db.query(Hostel).filter(Hostel.id == hostel_id).first()
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    hostel.is_verified = True
    db.commit()
    
    return MessageResponse(message="Hostel verified successfully")


@router.delete("/hostels/{hostel_id}", response_model=MessageResponse)
async def delete_hostel(
    hostel_id: str,
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Delete hostel"""
    
    hostel = db.query(Hostel).filter(Hostel.id == hostel_id).first()
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    db.delete(hostel)
    db.commit()
    
    return MessageResponse(message="Hostel deleted successfully")


# System Analytics
@router.get("/analytics/overview")
async def get_system_overview(
    super_admin: User = Depends(get_super_admin_user),
    db: Session = Depends(get_db)
):
    """Get system overview analytics"""
    
    total_users = db.query(User).count()
    total_hostels = db.query(Hostel).count()
    active_hostels = db.query(Hostel).filter(Hostel.is_active == True).count()
    verified_hostels = db.query(Hostel).filter(Hostel.is_verified == True).count()
    
    users_by_type = {}
    for user_type in UserType:
        count = db.query(User).filter(User.user_type == user_type).count()
        users_by_type[user_type.value] = count
    
    return {
        "total_users": total_users,
        "total_hostels": total_hostels,
        "active_hostels": active_hostels,
        "verified_hostels": verified_hostels,
        "users_by_type": users_by_type
    }