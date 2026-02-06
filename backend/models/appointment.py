from sqlalchemy import Column, Integer, String, Date, Time, ForeignKey, CheckConstraint, UniqueConstraint, Index, Text
from sqlalchemy.sql import func
from sqlalchemy.types import TIMESTAMP
from sqlalchemy.orm import relationship
from database import Base


class Appointment(Base):
    """Appointment model"""
    __tablename__ = 'appointments'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey('clients.id', ondelete='CASCADE'), nullable=False)
    appointment_date = Column(Date, nullable=False)
    appointment_time = Column(Time, nullable=False)
    duration = Column(Integer, nullable=False)
    status = Column(String(20), default='BOOKED')
    comments = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    # Relationship to client
    client = relationship('Client', back_populates='appointments')
    
    __table_args__ = (
        UniqueConstraint('appointment_date', 'appointment_time', name='unique_appointment_slot'),
        CheckConstraint('duration > 0', name='check_duration_positive'),
        Index('idx_appointments_date', 'appointment_date'),
    )
    
    def __repr__(self):
        return f"<Appointment(id={self.id}, date={self.appointment_date}, time={self.appointment_time})>"
