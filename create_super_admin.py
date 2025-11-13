"""
Script to create Super Admin users
Run this script to add Super Admin accounts to the database
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.database import SessionLocal
from app.models.user import User
from app.models.enums import UserType
from app.core.security import get_password_hash

def create_super_admin():
    """Create Super Admin user"""
    db = SessionLocal()
    
    print("=" * 70)
    print("CREATING SUPER ADMIN USER")
    print("=" * 70)
    
    try:
        # Super Admin details
        super_admins = [
            {
                "name": "Super Admin",
                "email": "superadmin@test.com",
                "password": "super123",
                "phone": "9999999999"
            },
            {
                "name": "System Administrator",
                "email": "sysadmin@test.com",
                "password": "sysadmin123",
                "phone": "9999999998"
            },
            {
                "name": "Root Admin",
                "email": "root@test.com",
                "password": "root123",
                "phone": "9999999997"
            }
        ]
        
        created_count = 0
        updated_count = 0
        
        for admin_data in super_admins:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == admin_data["email"]).first()
            
            if existing_user:
                print(f"\n⚠️  User already exists: {admin_data['email']}")
                print(f"   Updating to Super Admin role...")
                
                # Update existing user to Super Admin
                existing_user.user_type = UserType.SUPER_ADMIN
                existing_user.name = admin_data["name"]
                existing_user.password_hash = get_password_hash(admin_data["password"])
                existing_user.is_active = True
                existing_user.is_verified = True
                
                updated_count += 1
                print(f"   ✅ Updated: {admin_data['email']}")
            else:
                # Create new Super Admin user
                super_admin = User(
                    user_type=UserType.SUPER_ADMIN,
                    name=admin_data["name"],
                    email=admin_data["email"],
                    phone=admin_data["phone"],
                    password_hash=get_password_hash(admin_data["password"]),
                    is_active=True,
                    is_verified=True,
                    status="active"
                )
                
                db.add(super_admin)
                created_count += 1
                print(f"\n✅ Created: {admin_data['email']}")
            
            print(f"   Name: {admin_data['name']}")
            print(f"   Email: {admin_data['email']}")
            print(f"   Password: {admin_data['password']}")
            print(f"   Phone: {admin_data['phone']}")
        
        db.commit()
        
        print("\n" + "=" * 70)
        print("SUCCESS!")
        print("=" * 70)
        print(f"\n✅ Created: {created_count} new Super Admin(s)")
        print(f"✅ Updated: {updated_count} existing user(s) to Super Admin")
        print(f"\nTotal Super Admins: {created_count + updated_count}")
        
        print("\n" + "=" * 70)
        print("SUPER ADMIN CREDENTIALS")
        print("=" * 70)
        
        for admin_data in super_admins:
            print(f"\n{admin_data['name']}:")
            print(f"  Email:    {admin_data['email']}")
            print(f"  Password: {admin_data['password']}")
        
        print("\n" + "=" * 70)
        print("HOW TO USE")
        print("=" * 70)
        print("\n1. Login at: http://127.0.0.1:8000/docs")
        print("2. Use POST /api/v1/auth/login")
        print("3. Enter any Super Admin credentials above")
        print("4. Copy the access_token from response")
        print("5. Click 'Authorize' button (🔒)")
        print("6. Paste token and click 'Authorize'")
        print("7. Now you can access all Super Admin endpoints!")
        
        print("\n" + "=" * 70)
        print("SUPER ADMIN ENDPOINTS")
        print("=" * 70)
        print("\n- GET  /api/v1/super-admin/users")
        print("- POST /api/v1/super-admin/users")
        print("- GET  /api/v1/super-admin/hostels")
        print("- POST /api/v1/super-admin/hostels")
        print("- GET  /api/v1/super-admin/dashboard")
        print("- And more...")
        
        print("\n" + "=" * 70 + "\n")
        
        db.close()
        
    except Exception as e:
        print(f"\n❌ Error creating Super Admin: {e}")
        db.rollback()
        db.close()
        import traceback
        traceback.print_exc()
        sys.exit(1)


def verify_super_admins():
    """Verify Super Admin users exist"""
    db = SessionLocal()
    
    try:
        super_admins = db.query(User).filter(User.user_type == UserType.SUPER_ADMIN).all()
        
        print("\n" + "=" * 70)
        print("VERIFICATION - EXISTING SUPER ADMINS")
        print("=" * 70)
        
        if super_admins:
            print(f"\nFound {len(super_admins)} Super Admin(s):\n")
            for admin in super_admins:
                print(f"✅ {admin.name}")
                print(f"   Email: {admin.email}")
                print(f"   Phone: {admin.phone}")
                print(f"   Active: {admin.is_active}")
                print(f"   Verified: {admin.is_verified}")
                print()
        else:
            print("\n⚠️  No Super Admin users found!")
            print("   Run this script to create Super Admin users.")
        
        print("=" * 70 + "\n")
        
        db.close()
        
    except Exception as e:
        print(f"\n❌ Error verifying Super Admins: {e}")
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Create or verify Super Admin users')
    parser.add_argument('--verify', action='store_true', help='Verify existing Super Admins')
    args = parser.parse_args()
    
    if args.verify:
        verify_super_admins()
    else:
        create_super_admin()
