#!/usr/bin/env python3
"""
Script to check existing users in the database
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import get_db
from app.models.user import User

def check_existing_users():
    """Check what users exist in the database"""
    db = next(get_db())
    
    try:
        users = db.query(User).all()
        
        if not users:
            print("✅ No users found in database - you can register with any email/phone")
            return
        
        print(f"📋 Found {len(users)} existing users:")
        print("-" * 60)
        
        for user in users:
            print(f"ID: {user.id}")
            print(f"Name: {user.name}")
            print(f"Email: {user.email}")
            print(f"Phone: {user.phone}")
            print(f"Type: {user.user_type}")
            print(f"Active: {user.is_active}")
            print("-" * 60)
            
    except Exception as e:
        print(f"❌ Error checking users: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_existing_users()