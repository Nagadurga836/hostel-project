"""
Quick script to create admin@hostelmanagement.com user
"""
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, create_tables
from app.core.security import get_password_hash
from app.models.user import User
from app.models.admin import Admin
from app.models.hostel import Hostel
from app.models.enums import UserType, HostelType
from datetime import datetime


def main():
    print("Creating admin@hostelmanagement.com user...")
    
    # Create tables if needed
    create_tables()
    
    db = SessionLocal()
    
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == "admin@hostelmanagement.com").first()
        
        if existing_user:
            print(f"✓ User already exists: {existing_user.email}")
            print(f"  User Type: {existing_user.user_type}")
            print(f"  Active: {existing_user.is_active}")
            print(f"  Verified: {existing_user.is_verified}")
            
            # Update password to ensure it's correct
            existing_user.password_hash = get_password_hash("admin123")
            existing_user.is_active = True
            existing_user.is_verified = True
            db.commit()
            print("✓ Password updated to: admin123")
            return
        
        # Create or get hostel
        hostel = db.query(Hostel).first()
        if not hostel:
            hostel = Hostel(
                hostel_name="Main Hostel",
                description="Main hostel facility",
                address="Main Campus",
                hostel_type=HostelType.BOYS,
                contact_email="hostel@hostelmanagement.com",
                contact_phone="1234567890",
                total_beds=200,
                occupancy=0,
                revenue=0.0,
                status="active",
                visibility="public",
                city="City",
                state="State",
                pincode="123456",
                is_active=True
            )
            db.add(hostel)
            db.commit()
            db.refresh(hostel)
            print(f"✓ Created hostel: {hostel.hostel_name}")
        
        # Create User account
        user = User(
            user_type=UserType.ADMIN,
            name="Admin User",
            email="admin@hostelmanagement.com",
            phone="9999999999",
            password_hash=get_password_hash("admin123"),
            is_active=True,
            is_verified=True
        )
        db.add(user)
        db.flush()
        
        # Create Admin profile
        admin = Admin(
            admin_id="ADM001",
            name="Admin User",
            email="admin@hostelmanagement.com",
            phone="9999999999",
            role="admin",
            department="Administration",
            status="active",
            user_id=user.id,
            hostel_id=hostel.id,
            employee_id="EMP001",
            designation="Administrator",
            joining_date=datetime.now()
        )
        db.add(admin)
        db.commit()
        
        print("\n" + "="*60)
        print("✓ ADMIN USER CREATED SUCCESSFULLY")
        print("="*60)
        print("\nLogin Credentials:")
        print(f"  Email: admin@hostelmanagement.com")
        print(f"  Password: admin123")
        print("\nUser Details:")
        print(f"  Name: {user.name}")
        print(f"  Type: {user.user_type.value}")
        print(f"  Active: {user.is_active}")
        print(f"  Verified: {user.is_verified}")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
