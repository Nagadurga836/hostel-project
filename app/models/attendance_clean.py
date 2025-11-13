from sqlalchemy import Column, String, ForeignKey, DateTime, Text, Date
from sqlalchemy.orm import relationship
from .base import BaseEntity


class Attendance(BaseEntity):
    """Attendance model - Only fields for supervisor attendance operations"""
    __tablename__ = "attendance"
    
    # Core attendance fields for supervisor operations
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=False)
    attendance_date = Column(Date, nullable=False)
    attendance_status = Column(String(50), nullable=False, default="present")
    
    # Time tracking for supervisor monitoring
    check_in_time = Column(DateTime(timezone=True), nullable=True)
    check_out_time = Column(DateTime(timezone=True), nullable=True)
    
    # Leave approval within supervisor authority
    leave_approved_by = Column(String, nullable=True)  # Supervisor ID
    leave_approved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="attendance_records")
    hostel = relationship("Hostel", back_populates="attendance_records")
    
    def __repr__(self):
        return f"<Attendance(id={self.id}, user_id={self.user_id}, date={self.attendance_date}, status={self.attendance_status})>"