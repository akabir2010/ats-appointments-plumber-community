"""
Database migration script to add day_specific_schedules and blocked_time_slots tables
Run this after updating the models
"""
from database import engine, Base
from models import BlockedTimeSlot, DaySpecificSchedule

def create_new_tables():
    """Create the new tables"""
    print("Creating blocked_time_slots table...")
    BlockedTimeSlot.__table__.create(bind=engine, checkfirst=True)
    print("✓ blocked_time_slots table created successfully!")
    
    print("Creating day_specific_schedules table...")
    DaySpecificSchedule.__table__.create(bind=engine, checkfirst=True)
    print("✓ day_specific_schedules table created successfully!")

if __name__ == '__main__':
    create_new_tables()
