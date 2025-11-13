#!/usr/bin/env python3
"""
Create Test Users for All User Types
This script creates test users with known passwords for testing all endpoints
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import get_db
from app.models.user import User
from app.models.enums import UserType
from app.core.security import get_password_hash

def create_test_users():
    """Create test users for all user types with known passwords"""
    db = next(get_db())
    
    try:
        # Test users data with known passwords
        test_users = [
            {
                "name": "Test Student",
                "email": "student@test.com",
                "phone": "+1111111001",
                "user_type": UserType.STUDENT,
                "password": "student123"
            },
            {
                "name": "Test Admin",
                "email": "admin@test.com", 
                "phone": "+1111111002",
                "user_type": UserType.ADMIN,
                "password": "admin123"
            },
            {
                "name": "Test Supervisor",
                "email": "supervisor@test.com",
                "phone": "+1111111003", 
                "user_type": UserType.SUPERVISOR,
                "password": "supervisor123"
            },
            {
                "name": "Test Super Admin",
                "email": "superadmin@test.com",
                "phone": "+1111111004",
                "user_type": UserType.SUPER_ADMIN,
                "password": "superadmin123"
            }
        ]
        
        created_users = []
        
        for user_data in test_users:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            
            if existing_user:
                print(f"✅ User {user_data['email']} already exists")
                created_users.append({
                    "email": user_data["email"],
                    "password": user_data["password"],
                    "user_type": user_data["user_type"].value,
                    "name": existing_user.name
                })
            else:
                # Create new user
                new_user = User(
                    name=user_data["name"],
                    email=user_data["email"],
                    phone=user_data["phone"],
                    user_type=user_data["user_type"],
                    password_hash=get_password_hash(user_data["password"]),
                    is_active=True,
                    is_verified=True
                )
                
                db.add(new_user)
                db.commit()
                db.refresh(new_user)
                
                print(f"✅ Created {user_data['user_type'].value}: {user_data['email']}")
                created_users.append({
                    "email": user_data["email"],
                    "password": user_data["password"],
                    "user_type": user_data["user_type"].value,
                    "name": new_user.name
                })
        
        print(f"\n📋 Test Users Summary:")
        print("=" * 60)
        for user in created_users:
            print(f"👤 {user['user_type'].upper()}: {user['email']} / {user['password']}")
        
        return created_users
        
    except Exception as e:
        print(f"❌ Error creating test users: {e}")
        db.rollback()
        return []
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Creating Test Users for All User Types")
    print("=" * 50)
    
    users = create_test_users()
    
    if users:
        print(f"\n🎉 Successfully created/verified {len(users)} test users!")
        print("\n💡 You can now test login with these credentials:")
        for user in users:
            print(f"   {user['user_type']}: {user['email']} / {user['password']}")
    else:
        print("\n❌ Failed to create test users")