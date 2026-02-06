"""
Database initialization script
Drops existing tables and creates new ones with proper schema
"""
from database import engine, Base, init_db
from models import PlumberSchedule, Client, Appointment, BlockedDate

def drop_all_tables():
    """Drop all tables"""
    print("Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("All tables dropped successfully.")

def create_all_tables():
    """Create all tables"""
    print("Creating all tables...")
    init_db()
    print("All tables created successfully.")

if __name__ == '__main__':
    print("=" * 50)
    print("Database Initialization")
    print("=" * 50)
    
    # Ask for confirmation
    response = input("This will drop all existing tables. Continue? (yes/no): ")
    
    if response.lower() == 'yes':
        drop_all_tables()
        create_all_tables()
        print("\n✓ Database initialized successfully!")
    else:
        print("Operation cancelled.")
