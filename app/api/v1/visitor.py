from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime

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
from app.schemas.hostel import HostelResponse, HostelListResponse
from app.schemas.room import RoomResponse
from app.schemas.booking import BookingCreate, BookingResponse, BookingListResponse
from app.schemas.common import PaginatedResponse, MessageResponse
from app.models.hostel import Hostel
from app.models.room import Room
from app.models.booking import Booking
from app.models.user import User
from app.models.enums import BookingStatus

router = APIRouter()


# Public Hostel Search (No authentication required)
@router.get("/hostels", response_model=PaginatedResponse[HostelListResponse])
async def search_hostels_public(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    city: Optional[str] = None,
    state: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_rating: Optional[float] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Public hostel search for visitors"""
    
    query = db.query(Hostel).filter(
        Hostel.is_active == True,
        Hostel.is_verified == True,
        Hostel.available_rooms > 0
    )
    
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
    
    if search:
        query = query.filter(
            (Hostel.name.ilike(f"%{search}%")) |
            (Hostel.description.ilike(f"%{search}%")) |
            (Hostel.amenities.ilike(f"%{search}%"))
        )
    
    # Order by rating and reviews
    query = query.order_by(Hostel.rating.desc(), Hostel.total_reviews.desc())
    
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
async def get_hostel_details_public(
    hostel_id: str,
    db: Session = Depends(get_db)
):
    """Get public hostel details"""
    
    hostel = db.query(Hostel).filter(
        Hostel.id == hostel_id,
        Hostel.is_active == True,
        Hostel.is_verified == True
    ).first()
    
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    return hostel


@router.get("/hostels/{hostel_id}/rooms", response_model=PaginatedResponse[RoomResponse])
async def get_hostel_rooms_public(
    hostel_id: str,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    room_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Get public room information for a hostel"""
    
    # Verify hostel exists and is public
    hostel = db.query(Hostel).filter(
        Hostel.id == hostel_id,
        Hostel.is_active == True,
        Hostel.is_verified == True
    ).first()
    
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found"
        )
    
    query = db.query(Room).filter(
        Room.hostel_id == hostel_id,
        Room.current_occupancy < Room.capacity,
        Room.is_under_maintenance == False
    )
    
    if room_type:
        query = query.filter(Room.room_type == room_type)
    
    if min_price:
        query = query.filter(Room.price_per_month >= min_price)
    
    if max_price:
        query = query.filter(Room.price_per_month <= max_price)
    
    # Order by price
    query = query.order_by(Room.price_per_month.asc())
    
    total = query.count()
    rooms = query.offset((page - 1) * size).limit(size).all()
    
    return PaginatedResponse.create(rooms, total, page, size)


@router.get("/cities")
async def get_available_cities(db: Session = Depends(get_db)):
    """Get list of cities with available hostels"""
    
    cities = db.query(Hostel.city).filter(
        Hostel.is_active == True,
        Hostel.is_verified == True,
        Hostel.available_rooms > 0
    ).distinct().all()
    
    return {"cities": [city[0] for city in cities]}


@router.get("/states")
async def get_available_states(db: Session = Depends(get_db)):
    """Get list of states with available hostels"""
    
    states = db.query(Hostel.state).filter(
        Hostel.is_active == True,
        Hostel.is_verified == True,
        Hostel.available_rooms > 0
    ).distinct().all()
    
    return {"states": [state[0] for state in states]}


@router.get("/price-range")
async def get_price_range(
    city: Optional[str] = None,
    state: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get price range for hostels"""
    
    query = db.query(Hostel).filter(
        Hostel.is_active == True,
        Hostel.is_verified == True,
        Hostel.available_rooms > 0
    )
    
    if city:
        query = query.filter(Hostel.city.ilike(f"%{city}%"))
    
    if state:
        query = query.filter(Hostel.state.ilike(f"%{state}%"))
    
    from sqlalchemy import func
    result = query.with_entities(
        func.min(Hostel.price_per_month).label('min_price'),
        func.max(Hostel.price_per_month).label('max_price'),
        func.avg(Hostel.price_per_month).label('avg_price')
    ).first()
    
    return {
        "min_price": float(result.min_price) if result.min_price else 0,
        "max_price": float(result.max_price) if result.max_price else 0,
        "avg_price": float(result.avg_price) if result.avg_price else 0
    }


@router.get("/featured-hostels", response_model=List[HostelListResponse])
async def get_featured_hostels(
    limit: int = Query(6, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Get featured hostels (highest rated with good reviews)"""
    
    hostels = db.query(Hostel).filter(
        Hostel.is_active == True,
        Hostel.is_verified == True,
        Hostel.available_rooms > 0,
        Hostel.rating >= 4.0,
        Hostel.total_reviews >= 5
    ).order_by(
        Hostel.rating.desc(),
        Hostel.total_reviews.desc()
    ).limit(limit).all()
    
    return [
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


# Booking Management APIs
def get_current_user(current_user: dict = Depends(get_current_user_from_token), db: Session = Depends(get_db)):
    """Get current authenticated user"""
    user = db.query(User).filter(User.id == current_user["sub"]).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.post("/bookings", response_model=BookingResponse)
async def create_booking(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new booking request"""
    
    # Verify hostel exists and is available
    hostel = db.query(Hostel).filter(
        Hostel.id == booking_data.hostel_id,
        Hostel.is_active == True,
        Hostel.is_verified == True
    ).first()
    
    if not hostel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hostel not found or not available"
        )
    
    # Verify room exists and is available
    room = db.query(Room).filter(
        Room.id == booking_data.room_id,
        Room.hostel_id == booking_data.hostel_id,
        Room.current_occupancy < Room.capacity,
        Room.is_under_maintenance == False
    ).first()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found or not available"
        )
    
    # Check if user already has an active booking for this hostel
    existing_booking = db.query(Booking).filter(
        Booking.user_id == current_user.id,
        Booking.hostel_id == booking_data.hostel_id,
        Booking.booking_status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN])
    ).first()
    
    if existing_booking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active booking for this hostel"
        )
    
    # Calculate pricing
    monthly_rent = room.price_per_month
    security_deposit = monthly_rent * 1.0  # 1 month security deposit
    total_amount = (monthly_rent * booking_data.duration_months) + security_deposit
    
    # Create booking
    new_booking = Booking(
        user_id=current_user.id,
        hostel_id=booking_data.hostel_id,
        room_id=booking_data.room_id,
        booking_status=BookingStatus.PENDING,
        booking_date=datetime.utcnow(),
        check_in_date=booking_data.check_in_date,
        check_out_date=booking_data.check_out_date,
        duration_months=booking_data.duration_months,
        monthly_rent=monthly_rent,
        security_deposit=security_deposit,
        total_amount=total_amount,
        special_requests=booking_data.special_requests
    )
    
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    
    return new_booking


@router.get("/bookings", response_model=PaginatedResponse[BookingListResponse])
async def get_user_bookings(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[BookingStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's bookings"""
    
    query = db.query(Booking).filter(Booking.user_id == current_user.id)
    
    if status:
        query = query.filter(Booking.booking_status == status)
    
    # Order by booking date (newest first)
    query = query.order_by(Booking.booking_date.desc())
    
    total = query.count()
    bookings = query.offset((page - 1) * size).limit(size).all()
    
    # Convert to response format
    booking_responses = []
    for booking in bookings:
        hostel = db.query(Hostel).filter(Hostel.id == booking.hostel_id).first()
        room = db.query(Room).filter(Room.id == booking.room_id).first()
        
        booking_responses.append(BookingListResponse(
            id=booking.id,
            user_id=booking.user_id,
            user_name=current_user.name,
            user_email=current_user.email,
            hostel_id=booking.hostel_id,
            hostel_name=hostel.name if hostel else "Unknown",
            room_id=booking.room_id,
            room_number=room.room_number if room else "Unknown",
            booking_status=booking.booking_status,
            check_in_date=booking.check_in_date,
            check_out_date=booking.check_out_date,
            total_amount=booking.total_amount,
            booking_date=booking.booking_date
        ))
    
    return PaginatedResponse.create(booking_responses, total, page, size)


@router.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking_details(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get booking details"""
    
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    return booking


@router.put("/bookings/{booking_id}/cancel", response_model=MessageResponse)
async def cancel_booking(
    booking_id: str,
    cancellation_reason: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel a booking"""
    
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.booking_status not in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending or confirmed bookings can be cancelled"
        )
    
    # Calculate refund amount based on cancellation policy
    refund_amount = 0.0
    if booking.booking_status == BookingStatus.PENDING:
        refund_amount = booking.advance_paid  # Full refund for pending bookings
    elif booking.booking_status == BookingStatus.CONFIRMED:
        # Partial refund for confirmed bookings (minus processing fee)
        refund_amount = max(0, booking.advance_paid - (booking.monthly_rent * 0.1))
    
    booking.booking_status = BookingStatus.CANCELLED
    booking.cancelled_at = datetime.utcnow()
    booking.cancellation_reason = cancellation_reason
    booking.refund_amount = refund_amount
    
    db.commit()
    
    return MessageResponse(message=f"Booking cancelled successfully. Refund amount: ₹{refund_amount}")


@router.post("/bookings/{booking_id}/payment", response_model=MessageResponse)
async def make_booking_payment(
    booking_id: str,
    payment_amount: float,
    payment_method: str = "online",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Make payment for booking (advance payment)"""
    
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.booking_status != BookingStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment can only be made for pending bookings"
        )
    
    # Validate payment amount (minimum 25% of total amount)
    min_payment = booking.total_amount * 0.25
    if payment_amount < min_payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum payment amount is ₹{min_payment}"
        )
    
    if payment_amount > booking.total_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment amount cannot exceed total booking amount"
        )
    
    # Update booking with payment
    booking.advance_paid = payment_amount
    
    # If full payment is made, confirm the booking
    if payment_amount >= booking.total_amount:
        booking.booking_status = BookingStatus.CONFIRMED
    
    db.commit()
    
    # Here you would integrate with actual payment gateway
    # For now, we'll simulate successful payment
    
    status_message = "confirmed" if booking.booking_status == BookingStatus.CONFIRMED else "updated"
    return MessageResponse(message=f"Payment successful. Booking {status_message}.")


@router.get("/booking-history", response_model=PaginatedResponse[BookingListResponse])
async def get_booking_history(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's complete booking history"""
    
    query = db.query(Booking).filter(Booking.user_id == current_user.id)
    query = query.order_by(Booking.booking_date.desc())
    
    total = query.count()
    bookings = query.offset((page - 1) * size).limit(size).all()
    
    # Convert to response format
    booking_responses = []
    for booking in bookings:
        hostel = db.query(Hostel).filter(Hostel.id == booking.hostel_id).first()
        room = db.query(Room).filter(Room.id == booking.room_id).first()
        
        booking_responses.append(BookingListResponse(
            id=booking.id,
            user_id=booking.user_id,
            user_name=current_user.name,
            user_email=current_user.email,
            hostel_id=booking.hostel_id,
            hostel_name=hostel.name if hostel else "Unknown",
            room_id=booking.room_id,
            room_number=room.room_number if room else "Unknown",
            booking_status=booking.booking_status,
            check_in_date=booking.check_in_date,
            check_out_date=booking.check_out_date,
            total_amount=booking.total_amount,
            booking_date=booking.booking_date
        ))
    
    return PaginatedResponse.create(booking_responses, total, page, size)