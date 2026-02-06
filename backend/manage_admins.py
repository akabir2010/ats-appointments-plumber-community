"""
Admin User Management Tool
Run this script to add, update, delete, or list admin users
"""
from database import SessionLocal, init_db
from models import User
import sys

def list_admins(db):
    """List all admin users"""
    admins = db.query(User).filter_by(role='admin').all()
    
    if not admins:
        print("\n❌ No admin users found.\n")
        return
    
    print(f"\n{'='*60}")
    print(f"{'ADMIN USERS':^60}")
    print(f"{'='*60}")
    print(f"{'ID':<5} {'Username':<20} {'Active':<10} {'Created':<25}")
    print(f"{'-'*60}")
    
    for admin in admins:
        active_status = "✓ Yes" if admin.is_active else "✗ No"
        created = admin.created_at.strftime('%Y-%m-%d %H:%M:%S') if admin.created_at else 'N/A'
        print(f"{admin.id:<5} {admin.username:<20} {active_status:<10} {created:<25}")
    
    print(f"{'='*60}\n")

def add_admin(db):
    """Add a new admin user"""
    print("\n=== Add New Admin User ===\n")
    
    username = input("Enter username: ").strip()
    
    if not username:
        print("❌ Username cannot be empty.")
        return
    
    # Check if username already exists
    existing = db.query(User).filter_by(username=username).first()
    if existing:
        print(f"❌ User '{username}' already exists!")
        return
    
    password = input("Enter password: ").strip()
    
    if not password:
        print("❌ Password cannot be empty.")
        return
    
    if len(password) < 6:
        print("❌ Password must be at least 6 characters long.")
        return
    
    try:
        # Create new admin user
        admin_user = User(
            username=username,
            role='admin',
            is_active=True
        )
        admin_user.set_password(password)
        
        db.add(admin_user)
        db.commit()
        
        print(f"\n✅ Admin user '{username}' created successfully!")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Role: {admin_user.role}\n")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error creating admin user: {str(e)}\n")

def change_password(db):
    """Change password for an admin user"""
    print("\n=== Change Admin Password ===\n")
    
    # List current admins
    admins = db.query(User).filter_by(role='admin').all()
    if not admins:
        print("❌ No admin users found.\n")
        return
    
    print("Current admin users:")
    for admin in admins:
        print(f"  - {admin.username}")
    
    username = input("\nEnter username to update: ").strip()
    
    admin = db.query(User).filter_by(username=username, role='admin').first()
    
    if not admin:
        print(f"❌ Admin user '{username}' not found.")
        return
    
    new_password = input("Enter new password: ").strip()
    
    if not new_password:
        print("❌ Password cannot be empty.")
        return
    
    if len(new_password) < 6:
        print("❌ Password must be at least 6 characters long.")
        return
    
    confirm_password = input("Confirm new password: ").strip()
    
    if new_password != confirm_password:
        print("❌ Passwords do not match.")
        return
    
    try:
        admin.set_password(new_password)
        db.commit()
        print(f"\n✅ Password updated successfully for '{username}'!\n")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error updating password: {str(e)}\n")

def delete_admin(db):
    """Delete an admin user"""
    print("\n=== Delete Admin User ===\n")
    
    # List current admins
    admins = db.query(User).filter_by(role='admin').all()
    if not admins:
        print("❌ No admin users found.\n")
        return
    
    if len(admins) == 1:
        print("⚠️  Warning: Only one admin user exists!")
        print("   Deleting the last admin will prevent admin access.\n")
    
    print("Current admin users:")
    for admin in admins:
        print(f"  - {admin.username}")
    
    username = input("\nEnter username to delete: ").strip()
    
    admin = db.query(User).filter_by(username=username, role='admin').first()
    
    if not admin:
        print(f"❌ Admin user '{username}' not found.")
        return
    
    confirm = input(f"Are you sure you want to delete '{username}'? (yes/no): ").strip().lower()
    
    if confirm != 'yes':
        print("Cancelled.")
        return
    
    try:
        db.delete(admin)
        db.commit()
        print(f"\n✅ Admin user '{username}' deleted successfully!\n")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error deleting admin user: {str(e)}\n")

def main_menu():
    """Display main menu and handle user selection"""
    init_db()
    db = SessionLocal()
    
    try:
        while True:
            print("\n" + "="*60)
            print(" "*20 + "ADMIN MANAGEMENT" + " "*24)
            print("="*60)
            print("\n1. List all admin users")
            print("2. Add new admin user")
            print("3. Change admin password")
            print("4. Delete admin user")
            print("5. Exit")
            print("\n" + "="*60)
            
            choice = input("\nSelect an option (1-5): ").strip()
            
            if choice == '1':
                list_admins(db)
            elif choice == '2':
                add_admin(db)
            elif choice == '3':
                change_password(db)
            elif choice == '4':
                delete_admin(db)
            elif choice == '5':
                print("\nExiting...\n")
                break
            else:
                print("\n❌ Invalid option. Please select 1-5.\n")
    
    except KeyboardInterrupt:
        print("\n\nExiting...\n")
    finally:
        db.close()

if __name__ == '__main__':
    main_menu()
