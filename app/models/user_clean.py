from sqlalchemy import Column, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from .base import BaseEntity
from .enums import UserType


class User(BaseEntity):
    """User model - Only fields from image requirements"""
    __tablename__ = "users"
    
    # Core user fields
    user_type = Column(SQLEnum(UserType), nullable=False, default=UserType.STUDENT)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Hostel context for supervisors - single hostel context
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=True)
    
    # Minimal relationships for supervisor functionality
    hostel = relationship("Hostel", back_populates="users")
    complaints = relationship("Complaint", back_populates="user")
    attendance_records = relationship("Attendance", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, type={self.user_type})>"