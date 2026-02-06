from sqlalchemy import Column, Integer, String, Date, Index
from database import Base


class BlockedDate(Base):
    """Blocked dates model"""
    __tablename__ = 'blocked_dates'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    blocked_date = Column(Date, nullable=False, unique=True)
    reason = Column(String(100))
    
    __table_args__ = (
        Index('idx_blocked_dates_date', 'blocked_date'),
    )
    
    def __repr__(self):
        return f"<BlockedDate(date={self.blocked_date}, reason={self.reason})>"
