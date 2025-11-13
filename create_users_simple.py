#!/usr/bin/env python3
"""Create demo users - simple version without emojis"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal, create_tables
from app.models.user import User
from app.models.hostel import Hostel
from app.models.enums import UserType, HostelType
from app.core.security import get_password_hash

def create_demo_data():
    db = SessionLocal()
    
    try:
        print("Creating database tables...")
        create_tables()
        
        # Create a demo hostel
        print("\nCreating demo hostel...")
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
        print(f"Created hostel: {hostel.hostel_name} (ID: {hostel.id})")
        
        # Create demo users
        demo_users = [
            {
                "name": "Supervisor John",
                "email": "supervisor@hostel.com",
                "phone": "7777777777",
                "password": "supervisor123",
                "user_type": UserType.SUPERVISOR,
                "hostel_id": hostel.id
            }
        ]
        
        print("\nCreating demo users...")
        
        for user_data in demo_users:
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
            print(f"Created {user.user_type.value}: {user.name} ({user.email})")
            print(f"  Password: {password}")
            print(f"  Hostel ID: {user.hostel_id}")
        
        print("\n" + "="*60)
        print("DEMO DATA CREATED SUCCESSFULLY!")
        print("="*60)
        print("\nLogin at: http://localhost:8000/docs")
        print("Email: supervisor@hostel.com")
        print("Password: supervisor123")
        
    except Exception as e:
        print(f"\nError: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_demo_data()
