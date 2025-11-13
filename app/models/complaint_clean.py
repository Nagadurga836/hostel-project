from sqlalchemy import Column, String, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from .base import BaseEntity
from .enums import ComplaintCategory, ComplaintStatus


class Complaint(BaseEntity):
    """Complaint model - Only fields for supervisor complaint handling"""
    __tablename__ = "complaints"
    
    # Basic complaint fields for supervisor handling
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    hostel_id = Column(String, ForeignKey("hostels.id"), nullable=False)
    complaint_title = Column(String(255), nullable=False)
    complaint_description = Column(Text, nullable=False)
    complaint_category = Column(SQLEnum(ComplaintCategory), nullable=False)
    complaint_status = Column(SQLEnum(ComplaintStatus), nullable=False, default=ComplaintStatus.OPEN)
    priority = Column(String(50), nullable=False, default="medium")
    room_number = Column(String(50), nullable=True)
    
    # Assignment and resolution for supervisor processing
    assigned_to = Column(String, nullable=True)  # Supervisor ID
    resolution_notes = Column(Text, nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="complaints")
    hostel = relationship("Hostel", back_populates="complaints")
    
    def __repr__(self):
        return f"<Complaint(id={self.id}, title={self.complaint_title}, status={self.complaint_status})>"