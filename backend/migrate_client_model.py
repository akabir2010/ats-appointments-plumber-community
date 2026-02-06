"""
Migration script to update Client model schema.
This adds first_name, last_name, password_hash, is_registered columns,
makes address nullable, and drops full_name column.
"""

import psycopg2
from config import Config

def migrate():
    # Parse DATABASE_URL
    db_url = Config.DATABASE_URL
    
    # Connect to PostgreSQL
    conn = psycopg2.connect(db_url)
    cursor = conn.cursor()
    
    try:
        print("Starting Client model migration...")
        
        # Add new columns
        print("Adding first_name column...")
        cursor.execute("""
            ALTER TABLE clients 
            ADD COLUMN IF NOT EXISTS first_name VARCHAR(100);
        """)
        
        print("Adding last_name column...")
        cursor.execute("""
            ALTER TABLE clients 
            ADD COLUMN IF NOT EXISTS last_name VARCHAR(100);
        """)
        
        print("Adding password_hash column...")
        cursor.execute("""
            ALTER TABLE clients 
            ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255);
        """)
        
        print("Adding is_registered column...")
        cursor.execute("""
            ALTER TABLE clients 
            ADD COLUMN IF NOT EXISTS is_registered BOOLEAN DEFAULT FALSE;
        """)
        
        # Check if full_name column exists
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='clients' AND column_name='full_name';
        """)
        has_full_name = cursor.fetchone() is not None
        
        if has_full_name:
            # Migrate data from full_name to first_name/last_name
            print("Migrating data from full_name to first_name/last_name...")
            cursor.execute("""
                UPDATE clients 
                SET first_name = SPLIT_PART(full_name, ' ', 1),
                    last_name = CASE 
                        WHEN full_name LIKE '% %' THEN 
                            SUBSTRING(full_name FROM POSITION(' ' IN full_name) + 1)
                        ELSE ''
                    END
                WHERE full_name IS NOT NULL 
                AND (first_name IS NULL OR last_name IS NULL);
            """)
            
            print("Dropping full_name column...")
            cursor.execute("""
                ALTER TABLE clients 
                DROP COLUMN IF EXISTS full_name;
            """)
        
        # Make address nullable (it should already be, but let's ensure)
        print("Ensuring address is nullable...")
        cursor.execute("""
            ALTER TABLE clients 
            ALTER COLUMN address DROP NOT NULL;
        """)
        
        # Add NOT NULL constraints to new required fields (after data migration)
        print("Adding NOT NULL constraints...")
        cursor.execute("""
            ALTER TABLE clients 
            ALTER COLUMN first_name SET NOT NULL;
        """)
        
        cursor.execute("""
            ALTER TABLE clients 
            ALTER COLUMN last_name SET NOT NULL;
        """)
        
        # Commit the transaction
        conn.commit()
        print("Migration completed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"Error during migration: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
