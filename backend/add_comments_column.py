"""
Migration script to add comments column to appointments table
Run this script to add the comments field to existing appointments
"""

from sqlalchemy import create_engine, text
from config import Config

def add_comments_column():
    """Add comments column to appointments table"""
    engine = create_engine(Config.DATABASE_URL)
    
    with engine.connect() as conn:
        try:
            # Check if column already exists
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='appointments' AND column_name='comments'
            """))
            
            if result.fetchone():
                print("✓ Comments column already exists in appointments table")
                return
            
            # Add the comments column
            conn.execute(text("""
                ALTER TABLE appointments 
                ADD COLUMN comments TEXT
            """))
            conn.commit()
            
            print("✓ Successfully added comments column to appointments table")
            
        except Exception as e:
            print(f"✗ Error adding comments column: {e}")
            conn.rollback()

if __name__ == '__main__':
    print("Adding comments column to appointments table...")
    add_comments_column()
