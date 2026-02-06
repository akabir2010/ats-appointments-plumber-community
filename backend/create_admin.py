"""
Create admin user for the plumber booking system
Run this script to create an initial admin user
"""
from database import SessionLocal, init_db
from models import User
import sys

def create_admin_user():
    """Create an admin user in the database"""
    init_db()
    
    print("\n=== Create Admin User ===\n")
    
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing_admin = db.query(User).filter_by(username='admin').first()
        if existing_admin:
            print("⚠️  Admin user already exists!")
            overwrite = input("Do you want to overwrite? (yes/no): ").strip().lower()
            if overwrite != 'yes':
                print("Cancelled.")
                return
            db.delete(existing_admin)
            db.commit()
            print("✓ Existing admin user deleted")
        
        # Get credentials
        username = input("Enter admin username (default: admin): ").strip() or 'admin'
        password = input("Enter admin password (default: admin123): ").strip() or 'admin123'
        
        # Create user
        admin_user = User(
            username=username,
            role='admin',
            is_active=True
        )
        admin_user.set_password(password)
        
        db.add(admin_user)
        db.commit()
        print(f"\n✓ Admin user '{username}' created successfully!")
        print(f"  Username: {username}")
        print(f"  Password: {password}")
        print(f"  Role: {admin_user.role}")
        print("\nYou can now login with these credentials.\n")
        
    except Exception as e:
        db.rollback()
        print(f"\n✗ Error creating admin user: {str(e)}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()

if __name__ == '__main__':
    create_admin_user()
