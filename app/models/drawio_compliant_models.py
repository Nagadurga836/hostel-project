"""
DrawIO Compliant Models - Exact implementation matching DrawIO specifications
"""
from sqlalchemy import Column, String, Boolean, Date, DateTime, Float, Integer, Time, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from .base import BaseEntity
from .enums import UserType, HostelType, RoomType, BedStatus, MaintenanceStatus, PaymentStatus, PaymentMethod, ComplaintCategory, ComplaintStatus, NoticeType, LeaveStatus, ReviewCategory


class User(BaseEntity):
    """User entity - exactly as per DrawIO"""
    __tablename__ = "users"
    
    user_type = Column(SQLEnum(UserType), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True)
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=True)
    room_number = Column(String(50), nullable=True)
    bed_number = Column(String(50), nullable=True)
    check_in_date = Column(Date, nullable=True)
    
    # Password for authentication (not in DrawIO but required for backend)
    password_hash = Column(String(255), nullable=False)


class Student(BaseEntity):
    """Student entity - separate from User as per DrawIO"""
    __tablename__ = "students"
    
    student_id = Column(String(100), unique=True, nullable=False)
    hostel_code = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    room_number = Column(String(50), nullable=True)
    bed_number = Column(String(50), nullable=True)
    check_in_date = Column(Date, nullable=True)
    blood_group = Column(String(10), nullable=True)
    guardian_name = Column(String(255), nullable=True)
    guardian_phone = Column(String(20), nullable=True)
    status = Column(String(50), nullable=False, default="active")


class Admin(BaseEntity):
    """Admin entity - exactly as per DrawIO"""
    __tablename__ = "admins"
    
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    role = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False, default="active")
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    permissions = Column(Text, nullable=True)  # JSON string as per DrawIO "List permissions"


class Supervisor(BaseEntity):
    """Supervisor entity - exactly as per DrawIO"""
    __tablename__ = "supervisors"
    
    supervisor_name = Column(String(255), nullable=False)
    supervisor_email = Column(String(255), unique=True, nullable=False)
    supervisor_phone = Column(String(20), nullable=False)
    employee_id = Column(String(100), unique=True, nullable=False)
    role = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    access_level = Column(String(50), nullable=False)
    permissions = Column(String(1000), nullable=True)
    status = Column(String(50), nullable=False, default="active")
    invitation_status = Column(String(50), nullable=False, default="pending")


class Hostel(BaseEntity):
    """Hostel entity - exactly as per DrawIO"""
    __tablename__ = "hostels"
    
    hostel_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    address = Column(String(500), nullable=False)
    hostel_type = Column(SQLEnum(HostelType), nullable=False)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(20), nullable=True)
    amenities = Column(Text, nullable=True)
    rules = Column(Text, nullable=True)
    check_in_time = Column(Time, nullable=True)
    check_out_time = Column(Time, nullable=True)
    total_beds = Column(Integer, nullable=False, default=0)
    occupancy = Column(Integer, nullable=False, default=0)
    revenue = Column(Float, nullable=False, default=0.0)
    status = Column(String(50), nullable=False, default="active")
    visibility = Column(String(50), nullable=False, default="public")
    featured = Column(Boolean, default=False)
    is_favorite = Column(Boolean, default=False)
    last_accessed = Column(DateTime(timezone=True), nullable=True)
    booking_requests = Column(Integer, default=0)
    complaints = Column(Integer, default=0)
    maintenance_requests = Column(Integer, default=0)


class Room(BaseEntity):
    """Room entity - exactly as per DrawIO"""
    __tablename__ = "rooms"
    
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=False)
    room_number = Column(String(50), nullable=False)
    room_type = Column(SQLEnum(RoomType), nullable=False)
    room_capacity = Column(Integer, nullable=False)
    monthly_price = Column(Float, nullable=False)
    quarterly_price = Column(Float, nullable=False)
    annual_price = Column(Float, nullable=False)
    availability = Column(Integer, nullable=False, default=0)
    amenities = Column(String(1000), nullable=True)
    maintenance_status = Column(SQLEnum(MaintenanceStatus), nullable=False, default=MaintenanceStatus.GOOD)


class Bed(BaseEntity):
    """Bed entity - exactly as per DrawIO"""
    __tablename__ = "beds"
    
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=False)
    room_number = Column(String(50), nullable=False)
    bed_number = Column(String(50), nullable=False)
    bed_status = Column(SQLEnum(BedStatus), nullable=False, default=BedStatus.AVAILABLE)
    monthly_price = Column(Float, nullable=False)
    quarterly_price = Column(Float, nullable=False)
    annual_price = Column(Float, nullable=False)


class Booking(BaseEntity):
    """Booking entity - exactly as per DrawIO"""
    __tablename__ = "bookings"
    
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=False)
    visitor_name = Column(String(255), nullable=False)
    visitor_email = Column(String(255), nullable=False)
    visitor_phone = Column(String(20), nullable=False)
    room_type = Column(SQLEnum(RoomType), nullable=False)
    check_in_date = Column(Date, nullable=False)
    duration = Column(Integer, nullable=False)
    special_requirements = Column(Text, nullable=True)
    advance_payment = Column(Float, nullable=False, default=0.0)
    status = Column(String(50), nullable=False, default="pending")


class Payment(BaseEntity):
    """Payment entity - exactly as per DrawIO"""
    __tablename__ = "payments"
    
    student_id = Column(String, nullable=False)  # As per DrawIO - uses student_id not user_id
    fee_amount = Column(Float, nullable=False)
    payment_status = Column(SQLEnum(PaymentStatus), nullable=False, default=PaymentStatus.PENDING)
    payment_due_date = Column(Date, nullable=True)  # Changed to Date as per DrawIO
    transaction_id = Column(String(255), unique=True, nullable=True)
    payment_method = Column(SQLEnum(PaymentMethod), nullable=True)


class Complaint(BaseEntity):
    """Complaint entity - exactly as per DrawIO"""
    __tablename__ = "complaints"
    
    student_id = Column(String, nullable=False)  # As per DrawIO - uses student_id not user_id
    complaint_title = Column(String(255), nullable=False)
    complaint_description = Column(Text, nullable=False)
    complaint_category = Column(SQLEnum(ComplaintCategory), nullable=False)
    complaint_status = Column(SQLEnum(ComplaintStatus), nullable=False, default=ComplaintStatus.OPEN)
    complaint_photos = Column(String(1000), nullable=True)
    priority = Column(String(50), nullable=False, default="medium")


class Notice(BaseEntity):
    """Notice entity - exactly as per DrawIO"""
    __tablename__ = "notices"
    
    notice_title = Column(String(255), nullable=False)
    notice_content = Column(Text, nullable=False)
    notice_type = Column(SQLEnum(NoticeType), nullable=False)
    is_urgent = Column(Boolean, default=False)
    target_audience = Column(String(200), nullable=False)  # As per DrawIO


class LeaveApplication(BaseEntity):
    """LeaveApplication entity - exactly as per DrawIO"""
    __tablename__ = "leave_applications"
    
    student_id = Column(String, nullable=False)  # As per DrawIO
    leave_start_date = Column(Date, nullable=False)
    leave_end_date = Column(Date, nullable=False)
    leave_reason = Column(Text, nullable=False)
    leave_status = Column(SQLEnum(LeaveStatus), nullable=False, default=LeaveStatus.PENDING)
    emergency_contact = Column(String(20), nullable=False)


class Review(BaseEntity):
    """Review entity - exactly as per DrawIO"""
    __tablename__ = "reviews"
    
    student_id = Column(String, nullable=False)  # As per DrawIO
    review_rating = Column(Integer, nullable=False)
    review_text = Column(Text, nullable=True)
    review_category = Column(SQLEnum(ReviewCategory), nullable=False)


class Referral(BaseEntity):
    """Referral entity - exactly as per DrawIO"""
    __tablename__ = "referrals"
    
    referrer_id = Column(String, nullable=False)
    referred_email = Column(String(255), nullable=True)
    referred_phone = Column(String(20), nullable=True)
    referral_code = Column(String(50), unique=True, nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    reward_amount = Column(Float, nullable=False, default=0.0)
    completed_at = Column(DateTime(timezone=True), nullable=True)  # As per DrawIO