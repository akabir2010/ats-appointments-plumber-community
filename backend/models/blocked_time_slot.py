from sqlalchemy import Column, Integer, String, Date, Time, UniqueConstraint, Index
from sqlalchemy.sql import func
from sqlalchemy.types import TIMESTAMP
from database import Base


class BlockedTimeSlot(Base):
    """Blocked time slots model - for blocking specific times on specific dates"""
    __tablename__ = 'blocked_time_slots'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    blocked_date = Column(Date, nullable=False)
    blocked_time = Column(Time, nullable=False)
    reason = Column(String(100))
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    __table_args__ = (
        UniqueConstraint('blocked_date', 'blocked_time', name='unique_blocked_slot'),
        Index('idx_blocked_slots_date', 'blocked_date'),
    )
    
    def __repr__(self):
        return f"<BlockedTimeSlot(date={self.blocked_date}, time={self.blocked_time})>"
