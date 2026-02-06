from sqlalchemy import Column, Integer, Time, Boolean, Date, CheckConstraint, Index
from sqlalchemy.sql import func
from sqlalchemy.types import TIMESTAMP
from database import Base


class DaySpecificSchedule(Base):
    """Day-specific schedule - overrides default schedule for a particular date"""
    __tablename__ = 'day_specific_schedules'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    schedule_date = Column(Date, nullable=False, unique=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    slot_duration = Column(Integer, nullable=False)
    is_working_day = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint('slot_duration > 0', name='check_day_slot_duration_positive'),
        Index('idx_day_schedule_date', 'schedule_date'),
    )
    
    def __repr__(self):
        return f"<DaySpecificSchedule(date={self.schedule_date}, {self.start_time}-{self.end_time})>"
