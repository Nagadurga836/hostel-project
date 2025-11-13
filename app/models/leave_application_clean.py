from sqlalchemy import Column, String, ForeignKey, Date, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from .base import BaseEntity
from .enums import LeaveStatus


class LeaveApplication(BaseEntity):
    """Leave Application model - Only fields for supervisor approval authority"""
    __tablename__ = "leave_applications"
    
    # Core leave application fields
    student_id = Column(String, ForeignKey("users.id"), nullable=False)
    leave_start_date = Column(Date, nullable=False)
    leave_end_date = Column(Date, nullable=False)
    leave_reason = Column(Text, nullable=False)
    leave_status = Column(SQLEnum(LeaveStatus), nullable=False, default=LeaveStatus.PENDING)
    leave_type = Column(String(50), nullable=False)
    emergency_contact = Column(String(20), nullable=False)
    
    # Supervisor approval workflow
    approved_by = Column(String, ForeignKey("users.id"), nullable=True)  # Supervisor ID
    approved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    student = relationship("User", foreign_keys=[student_id])
    approver = relationship("User", foreign_keys=[approved_by])
    
    def __repr__(self):
        return f"<LeaveApplication(id={self.id}, student_id={self.student_id}, status={self.leave_status})>"