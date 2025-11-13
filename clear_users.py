#!/usr/bin/env python3
"""
Script to clear all users from the database (USE WITH CAUTION!)
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import get_db
from app.models.user import User

def clear_all_users():
    """Clear all users from the database"""
    db = next(get_db())
    
    try:
        # Count existing users
        user_count = db.query(User).count()
        
        if user_count == 0:
            print("✅ No users to delete - database is already clean")
            return
        
        print(f"⚠️  Found {user_count} users in database")
        
        # Uncomment the lines below to actually delete users
        # WARNING: This will permanently delete all users!
        
        # db.query(User).delete()
        # db.commit()
        # print(f"✅ Successfully deleted {user_count} users")
        
        print("🔒 Delete operation is commented out for safety")
        print("🔒 Uncomment lines in clear_users.py to actually delete users")
        
    except Exception as e:
        print(f"❌ Error clearing users: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    clear_all_users()