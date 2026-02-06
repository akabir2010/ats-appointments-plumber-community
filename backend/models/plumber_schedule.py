from sqlalchemy import Column, Integer, Time, Boolean, Date, CheckConstraint, Index
from sqlalchemy.sql import func
from sqlalchemy.types import TIMESTAMP
from database import Base


class PlumberSchedule(Base):
    """Plumber schedule model - versioned by effective_from date"""
    __tablename__ = 'plumber_schedule'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    slot_duration = Column(Integer, nullable=False)
    effective_from = Column(Date, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint('slot_duration > 0', name='check_slot_duration_positive'),
        Index('idx_schedule_effective_from', 'effective_from'),
    )
    
    def __repr__(self):
        return f"<PlumberSchedule(id={self.id}, {self.start_time}-{self.end_time}, duration={self.slot_duration})>"
