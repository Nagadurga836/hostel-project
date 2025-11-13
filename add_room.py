"""
Script to add a room to the database
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.database import SessionLocal
from app.models.room import Room
from app.models.hostel import Hostel
from app.models.enums import RoomType, MaintenanceStatus

def add_room():
    """Add a room to the database"""
    db = SessionLocal()
    
    try:
        # First, check if hostel exists or use existing one
        hostel = db.query(Hostel).first()
        if not hostel:
            print("❌ No hostel found. Please create a hostel first.")
            return
        
        print(f"✅ Using hostel: {hostel.hostel_name} (ID: {hostel.id})")
        
        # Check if room already exists
        existing_room = db.query(Room).filter(
            Room.room_number == "98765432",
            Room.hostel_id == hostel.id
        ).first()
        
        if existing_room:
            print(f"⚠️  Room 98765432 already exists (ID: {existing_room.id})")
            print("Updating existing room...")
            room = existing_room
        else:
            print("Creating new room...")
            room = Room()
            room.hostel_id = hostel.id
            room.room_number = "98765432"
        
        # Set room properties based on your JSON
        room.room_type = RoomType.SINGLE
        room.room_capacity = 1
        room.capacity = 1
        room.monthly_price = 8000.0
        room.quarterly_price = 8000.0 * 3 * 0.95  # 5% discount
        room.annual_price = 8000.0 * 12 * 0.90  # 10% discount
        room.price_per_month = 8000.0
        room.availability = 1  # 1 bed available
        room.current_occupancy = 0
        room.is_occupied = False
        room.maintenance_status = MaintenanceStatus.GOOD
        
        # Set amenities as JSON string
        amenities = {
            "floor_number": 2,
            "area_sqft": 180,
            "has_attached_bathroom": True,
            "has_balcony": True,
            "has_ac": True,
            "has_wifi": True
        }
        import json
        room.amenities = json.dumps(amenities)
        
        if not existing_room:
            db.add(room)
        
        db.commit()
        db.refresh(room)
        
        print("\n" + "="*60)
        print("✅ ROOM ADDED SUCCESSFULLY!")
        print("="*60)
        print(f"Room ID: {room.id}")
        print(f"Room Number: {room.room_number}")
        print(f"Room Type: {room.room_type.value}")
        print(f"Capacity: {room.room_capacity}")
        print(f"Monthly Price: ₹{room.monthly_price}")
        print(f"Quarterly Price: ₹{room.quarterly_price}")
        print(f"Annual Price: ₹{room.annual_price}")
        print(f"Availability: {room.availability} beds")
        print(f"Hostel: {hostel.hostel_name}")
        print(f"Amenities: {room.amenities}")
        print("="*60)
        
        db.close()
        
    except Exception as e:
        print(f"❌ Error adding room: {e}")
        db.rollback()
        db.close()
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_room()
