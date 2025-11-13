from sqlalchemy import Column, String, Boolean
from sqlalchemy.orm import relationship
from .base import BaseEntity


class Hostel(BaseEntity):
    """Hostel model - Minimal fields for supervisor context"""
    __tablename__ = "hostels"
    
    # Basic hostel information for supervisor context
    hostel_name = Column(String(255), nullable=False)
    address = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Relationships for supervisor functionality
    users = relationship("User", back_populates="hostel")
    complaints = relationship("Complaint", back_populates="hostel")
    attendance_records = relationship("Attendance", back_populates="hostel")
    
    def __repr__(self):
        return f"<Hostel(id={self.id}, name={self.hostel_name})>"