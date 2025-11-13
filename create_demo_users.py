#!/usr/bin/env python3
"""
Create demo users for testing the supervisor module
"""
import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal, create_tables
from app.models.user import User
from app.models.hostel import Hostel
from app.models.enums import UserType, HostelType
from app.core.security import get_password_hash

def create_demo_data():
    """Create demo users and hostel"""
    db = SessionLocal()
    
    try:
        # Create tables first
        print("📦 Creating database tables...")
        create_tables()
        
        # Check if users already exist
        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"⚠️  Database already has {existing_users} users")
            response = input("Do you want to continue and add more users? (y/n): ")
            if response.lower() != 'y':
                print("❌ Cancelled")
                return
        
        # Create a demo hostel
        print("\n🏢 Creating demo hostel...")
        hostel = Hostel(
            hostel_name="Sunrise Hostel",
            description="A comfortable hostel for students",
            address="123 Main Street, City",
            hostel_type=HostelType.CO_ED,
            contact_email="sunrise@hostel.com",
            contact_phone="1234567890",
            total_beds=100,
            occupancy=50,
            revenue=50000.0,
            status="active",
            visibility="public"
        )
        db.add(hostel)
        db.commit()
        db.refresh(hostel)
        print(f"✅ Created hostel: {hostel.hostel_name} (ID: {hostel.id})")
        
        # Create demo users
        demo_users = [
            {
                "name": "Super Admin",
                "email": "superadmin@hostel.com",
                "phone": "9999999999",
                "password": "admin123",
                "user_type": UserType.SUPER_ADMIN,
                "hostel_id": None
            },
            {
                "name": "Admin User",
                "email": "admin@hostel.com",
                "phone": "8888888888",
                "password": "admin123",
                "user_type": UserType.ADMIN,
                "hostel_id": hostel.id
            },
            {
                "name": "Supervisor John",
                "email": "supervisor@hostel.com",
                "phone": "7777777777",
                "password": "supervisor123",
                "user_type": UserType.SUPERVISOR,
                "hostel_id": hostel.id
            },
            {
                "name": "Student Alice",
                "email": "student@hostel.com",
                "phone": "6666666666",
                "password": "student123",
                "user_type": UserType.STUDENT,
                "hostel_id": hostel.id,
                "room_number": "101",
                "bed_number": "A"
            },
            {
                "name": "Visitor Bob",
                "email": "visitor@hostel.com",
                "phone": "5555555555",
                "password": "visitor123",
                "user_type": UserType.VISITOR,
                "hostel_id": None
            }
        ]
        
        print("\n👥 Creating demo users...")
        created_users = []
        
        for user_data in demo_users:
            # Check if user already exists
            existing = db.query(User).filter(User.email == user_data["email"]).first()
            if existing:
                print(f"⚠️  User {user_data['email']} already exists, skipping...")
                continue
            
            password = user_data.pop("password")
            user = User(
                **user_data,
                password_hash=get_password_hash(password),
                is_active=True,
                is_verified=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            created_users.append((user, password))
            print(f"✅ Created {user.user_type.value}: {user.name} ({user.email})")
        
        print("\n" + "="*60)
        print("🎉 DEMO DATA CREATED SUCCESSFULLY!")
        print("="*60)
        
        print("\n📋 LOGIN CREDENTIALS:")
        print("-" * 60)
        for user, password in created_users:
            print(f"\n{user.user_type.value.upper()}:")
            print(f"  Email: {user.email}")
            print(f"  Password: {password}")
            if user.hostel_id:
                print(f"  Hostel ID: {user.hostel_id}")
        
        print("\n" + "="*60)
        print("🚀 You can now login at: http://localhost:8000/docs")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error creating demo data: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_demo_data()
