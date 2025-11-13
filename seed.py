"""
Comprehensive Seed Script for Hostel Management System
Creates complete test data including:
- Hostels with rooms and beds
- Users (Students, Admins, Supervisors)
- Notices and Mess Menus
- All necessary relationships
"""
import sys
import json
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, engine, create_tables
from app.core.security import get_password_hash
from app.models.user import User
from app.models.student import Student
from app.models.admin import Admin
from app.models.supervisor import Supervisor
from app.models.hostel import Hostel
from app.models.room import Room
from app.models.bed import Bed
from app.models.notice import Notice
from app.models.mess_menu import MessMenu
from app.models.enums import (
    UserType, HostelType, RoomType, MaintenanceStatus,
    BedStatus, NoticeType, TargetAudience, MealType
)


def clear_existing_data(db: Session):
    """Clear existing test data"""
    print("Clearing existing data...")
    try:
        # Delete in correct order to respect foreign key constraints
        db.query(MessMenu).delete()
        db.query(Notice).delete()
        db.query(Bed).delete()
        db.query(Room).delete()
        db.query(Student).delete()
        db.query(Admin).delete()
        db.query(Supervisor).delete()
        db.query(User).delete()
        db.query(Hostel).delete()
        db.commit()
        print("[OK] Existing data cleared")
    except Exception as e:
        print(f"Warning during cleanup: {e}")
        db.rollback()


def create_hostels(db: Session) -> list:
    """Create multiple test hostels"""
    print("\nCreating hostels...")
    
    hostels_data = [
        {
            "hostel_name": "Sunrise Boys Hostel",
            "description": "Premium boys hostel with modern amenities",
            "address": "123 University Road, College District",
            "hostel_type": HostelType.BOYS,
            "contact_email": "sunrise@hostel.com",
            "contact_phone": "9876543200",
            "amenities": json.dumps(["WiFi", "Laundry", "Gym", "Cafeteria", "Study Room", "Recreation Room"]),
            "rules": "No smoking, No alcohol, Curfew at 11 PM",
            "total_beds": 100,
            "occupancy": 3,
            "city": "Mumbai",
            "state": "Maharashtra",
            "pincode": "400001"
        },
        {
            "hostel_name": "Moonlight Girls Hostel",
            "description": "Safe and comfortable girls hostel",
            "address": "456 Campus Avenue, Education Zone",
            "hostel_type": HostelType.GIRLS,
            "contact_email": "moonlight@hostel.com",
            "contact_phone": "9876543201",
            "amenities": json.dumps(["WiFi", "Laundry", "Library", "Cafeteria", "Security", "Medical Room"]),
            "rules": "No visitors after 8 PM, Curfew at 10 PM",
            "total_beds": 80,
            "occupancy": 0,
            "city": "Pune",
            "state": "Maharashtra",
            "pincode": "411001"
        }
    ]
    
    hostels = []
    for hostel_data in hostels_data:
        hostel = Hostel(
            hostel_name=hostel_data["hostel_name"],
            description=hostel_data["description"],
            address=hostel_data["address"],
            hostel_type=hostel_data["hostel_type"],
            contact_email=hostel_data["contact_email"],
            contact_phone=hostel_data["contact_phone"],
            amenities=hostel_data["amenities"],
            rules=hostel_data["rules"],
            total_beds=hostel_data["total_beds"],
            occupancy=hostel_data["occupancy"],
            revenue=0.0,
            status="active",
            visibility="public",
            featured=True,
            city=hostel_data["city"],
            state=hostel_data["state"],
            pincode=hostel_data["pincode"],
            is_active=True
        )
        db.add(hostel)
        db.flush()
        hostels.append(hostel)
        print(f"[OK] Created hostel: {hostel.hostel_name}")
    
    db.commit()
    return hostels


def create_rooms_and_beds(db: Session, hostel: Hostel):
    """Create rooms and beds for a hostel"""
    print(f"\nCreating rooms and beds for {hostel.hostel_name}...")
    
    # Room configurations
    room_configs = [
        {"type": RoomType.SINGLE, "count": 10, "capacity": 1, "monthly": 5000, "quarterly": 14000, "annual": 50000},
        {"type": RoomType.DOUBLE, "count": 20, "capacity": 2, "monthly": 3500, "quarterly": 10000, "annual": 38000},
        {"type": RoomType.TRIPLE, "count": 15, "capacity": 3, "monthly": 2500, "quarterly": 7000, "annual": 27000},
        {"type": RoomType.SHARED, "count": 10, "capacity": 4, "monthly": 2000, "quarterly": 5500, "annual": 22000},
    ]
    
    room_number = 101
    total_beds_created = 0
    
    for config in room_configs:
        for i in range(config["count"]):
            # Create room
            room = Room(
                hostel_id=hostel.id,
                room_number=str(room_number),
                room_type=config["type"],
                room_capacity=config["capacity"],
                monthly_price=config["monthly"],
                quarterly_price=config["quarterly"],
                annual_price=config["annual"],
                availability=config["capacity"],
                amenities=json.dumps(["Bed", "Mattress", "Pillow", "Blanket", "Study Table", "Chair", "Wardrobe"]),
                maintenance_status=MaintenanceStatus.GOOD,
                capacity=config["capacity"],
                current_occupancy=0,
                is_occupied=False,
                price_per_month=config["monthly"]
            )
            db.add(room)
            db.flush()
            
            # Create beds for this room
            for bed_num in range(1, config["capacity"] + 1):
                bed = Bed(
                    hostel_id=hostel.id,
                    room_number=str(room_number),
                    bed_number=f"{room_number}-{bed_num}",
                    bed_status=BedStatus.AVAILABLE,
                    monthly_price=config["monthly"],
                    quarterly_price=config["quarterly"],
                    annual_price=config["annual"],
                    bed_type="single" if config["capacity"] == 1 else "bunk_bottom" if bed_num % 2 == 1 else "bunk_top",
                    has_mattress='Y',
                    has_pillow='Y',
                    has_blanket='Y'
                )
                db.add(bed)
                total_beds_created += 1
            
            room_number += 1
    
    db.commit()
    print(f"[OK] Created {room_number - 101} rooms and {total_beds_created} beds")


def create_student_users(db: Session, hostel: Hostel):
    """Create student users for testing"""
    print(f"\nCreating student users for {hostel.hostel_name}...")
    
    students_data = [
        {
            "email": "student1@test.com",
            "password": "student123",
            "name": "John Doe",
            "phone": "9876543210",
            "student_id": "STU001",
            "hostel_code": "SBH001",
            "room_number": "101",
            "bed_number": "101-1",
            "blood_group": "O+",
            "guardian_name": "Jane Doe",
            "guardian_phone": "9876543211",
            "course": "Computer Science",
            "year": "2",
            "college": "MIT College"
        },
        {
            "email": "student2@test.com",
            "password": "student123",
            "name": "Alice Smith",
            "phone": "9876543212",
            "student_id": "STU002",
            "hostel_code": "SBH001",
            "room_number": "102",
            "bed_number": "102-1",
            "blood_group": "A+",
            "guardian_name": "Bob Smith",
            "guardian_phone": "9876543213",
            "course": "Mechanical Engineering",
            "year": "3",
            "college": "MIT College"
        },
        {
            "email": "student3@test.com",
            "password": "student123",
            "name": "Mike Johnson",
            "phone": "9876543214",
            "student_id": "STU003",
            "hostel_code": "SBH001",
            "room_number": "103",
            "bed_number": "103-1",
            "blood_group": "B+",
            "guardian_name": "Mary Johnson",
            "guardian_phone": "9876543215",
            "course": "Electrical Engineering",
            "year": "1",
            "college": "MIT College"
        }
    ]
    
    for student_data in students_data:
        # Create User account
        user = User(
            user_type=UserType.STUDENT,
            name=student_data["name"],
            email=student_data["email"],
            phone=student_data["phone"],
            password_hash=get_password_hash(student_data["password"]),
            is_active=True,
            is_verified=True,
            student_id=student_data["student_id"],
            hostel_code=student_data["hostel_code"],
            hostel_id=hostel.id,
            room_number=student_data["room_number"],
            bed_number=student_data["bed_number"],
            check_in_date=date.today() - timedelta(days=30),
            blood_group=student_data["blood_group"],
            guardian_name=student_data["guardian_name"],
            guardian_phone=student_data["guardian_phone"],
            status="active"
        )
        db.add(user)
        db.flush()
        
        # Create Student profile
        student = Student(
            student_id=student_data["student_id"],
            hostel_code=student_data["hostel_code"],
            name=student_data["name"],
            email=student_data["email"],
            phone=student_data["phone"],
            room_number=student_data["room_number"],
            bed_number=student_data["bed_number"],
            check_in_date=date.today() - timedelta(days=30),
            blood_group=student_data["blood_group"],
            guardian_name=student_data["guardian_name"],
            guardian_phone=student_data["guardian_phone"],
            status="active",
            user_id=user.id,
            hostel_id=hostel.id,
            course=student_data["course"],
            year_of_study=student_data["year"],
            college_name=student_data["college"],
            emergency_contact_name=student_data["guardian_name"],
            emergency_contact_phone=student_data["guardian_phone"],
            emergency_contact_relation="Parent"
        )
        db.add(student)
        
        # Update bed occupancy
        bed = db.query(Bed).filter(
            Bed.hostel_id == hostel.id,
            Bed.bed_number == student_data["bed_number"]
        ).first()
        if bed:
            bed.bed_status = BedStatus.OCCUPIED
            bed.current_occupant_id = user.id
        
        print(f"[OK] Created student: {student_data['email']} / {student_data['password']}")
    
    # Update hostel occupancy
    hostel.occupancy = len(students_data)
    
    db.commit()


def create_admin_users(db: Session, hostel: Hostel):
    """Create admin users for testing"""
    print("\nCreating admin users...")
    
    admins_data = [
        {
            "email": "admin@test.com",
            "password": "admin123",
            "name": "Admin User",
            "phone": "9876543220",
            "admin_id": "ADM001",
            "role": "admin",
            "department": "Administration"
        },
        {
            "email": "superadmin@test.com",
            "password": "super123",
            "name": "Super Admin",
            "phone": "9876543221",
            "admin_id": "ADM002",
            "role": "super_admin",
            "department": "Management"
        },
        {
            "email": "manager@test.com",
            "password": "manager123",
            "name": "Manager User",
            "phone": "9876543222",
            "admin_id": "ADM003",
            "role": "manager",
            "department": "Operations"
        }
    ]
    
    for admin_data in admins_data:
        # Create User account
        user = User(
            user_type=UserType.ADMIN,
            name=admin_data["name"],
            email=admin_data["email"],
            phone=admin_data["phone"],
            password_hash=get_password_hash(admin_data["password"]),
            is_active=True,
            is_verified=True
        )
        db.add(user)
        db.flush()
        
        # Create Admin profile
        admin = Admin(
            admin_id=admin_data["admin_id"],
            name=admin_data["name"],
            email=admin_data["email"],
            phone=admin_data["phone"],
            role=admin_data["role"],
            department=admin_data["department"],
            status="active",
            user_id=user.id,
            hostel_id=hostel.id,
            employee_id=f"EMP{admin_data['admin_id']}",
            designation=admin_data["role"].replace("_", " ").title(),
            joining_date=datetime.now()
        )
        db.add(admin)
        print(f"[OK] Created {admin_data['role']}: {admin_data['email']} / {admin_data['password']}")
    
    db.commit()


def create_supervisor_users(db: Session, hostel: Hostel):
    """Create supervisor users for testing"""
    print(f"\nCreating supervisor users for {hostel.hostel_name}...")
    
    supervisors_data = [
        {
            "email": "warden@test.com",
            "password": "warden123",
            "name": "Rajesh Kumar",
            "phone": "9876543230",
            "employee_id": "SUP001",
            "role": "warden",
            "department": "Hostel Management",
            "access_level": "full",
            "shift": "morning"
        },
        {
            "email": "security@test.com",
            "password": "security123",
            "name": "Amit Singh",
            "phone": "9876543231",
            "employee_id": "SUP002",
            "role": "security",
            "department": "Security",
            "access_level": "intermediate",
            "shift": "night"
        },
        {
            "email": "maintenance@test.com",
            "password": "maintenance123",
            "name": "Suresh Patil",
            "phone": "9876543232",
            "employee_id": "SUP003",
            "role": "maintenance",
            "department": "Maintenance",
            "access_level": "basic",
            "shift": "morning"
        },
        {
            "email": "housekeeping@test.com",
            "password": "housekeeping123",
            "name": "Lakshmi Devi",
            "phone": "9876543233",
            "employee_id": "SUP004",
            "role": "housekeeping",
            "department": "Housekeeping",
            "access_level": "basic",
            "shift": "morning"
        }
    ]
    
    for supervisor_data in supervisors_data:
        # Create User account
        user = User(
            user_type=UserType.SUPERVISOR,
            name=supervisor_data["name"],
            email=supervisor_data["email"],
            phone=supervisor_data["phone"],
            password_hash=get_password_hash(supervisor_data["password"]),
            is_active=True,
            is_verified=True
        )
        db.add(user)
        db.flush()
        
        # Create Supervisor profile
        supervisor = Supervisor(
            supervisor_name=supervisor_data["name"],
            supervisor_email=supervisor_data["email"],
            supervisor_phone=supervisor_data["phone"],
            employee_id=supervisor_data["employee_id"],
            role=supervisor_data["role"],
            department=supervisor_data["department"],
            access_level=supervisor_data["access_level"],
            status="active",
            invitation_status="accepted",
            user_id=user.id,
            hostel_id=hostel.id,
            joining_date=datetime.now() - timedelta(days=180),
            shift_timing=supervisor_data["shift"],
            working_days=json.dumps(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]),
            permissions=json.dumps({
                "view_dashboard": True,
                "manage_attendance": supervisor_data["access_level"] in ["intermediate", "full"],
                "manage_complaints": supervisor_data["access_level"] in ["intermediate", "full"],
                "manage_visitors": supervisor_data["access_level"] in ["intermediate", "full"],
                "manage_mess_menu": supervisor_data["role"] == "warden",
                "view_reports": supervisor_data["access_level"] == "full"
            })
        )
        db.add(supervisor)
        print(f"[OK] Created {supervisor_data['role']}: {supervisor_data['email']} / {supervisor_data['password']}")
    
    db.commit()


def create_notices(db: Session, hostel: Hostel, admin_user_id: str):
    """Create sample notices"""
    print(f"\nCreating notices for {hostel.hostel_name}...")
    
    notices_data = [
        {
            "title": "Welcome to New Academic Year",
            "content": "Welcome all students to the new academic year. Please ensure all your documents are submitted to the office.",
            "type": NoticeType.GENERAL,
            "urgent": False,
            "audience": TargetAudience.ALL
        },
        {
            "title": "Hostel Fee Payment Reminder",
            "content": "This is a reminder to pay your hostel fees by the end of this month. Late payment will incur a penalty.",
            "type": NoticeType.PAYMENT,
            "urgent": True,
            "audience": TargetAudience.STUDENTS
        },
        {
            "title": "Maintenance Work Scheduled",
            "content": "Plumbing maintenance work is scheduled for tomorrow from 10 AM to 2 PM. Water supply will be interrupted.",
            "type": NoticeType.MAINTENANCE,
            "urgent": True,
            "audience": TargetAudience.ALL
        },
        {
            "title": "New Mess Menu Available",
            "content": "New mess menu for this week is now available. Check the mess notice board for details.",
            "type": NoticeType.GENERAL,
            "urgent": False,
            "audience": TargetAudience.STUDENTS
        },
        {
            "title": "Security Guidelines",
            "content": "Please ensure you carry your ID cards at all times. Visitors must register at the security desk.",
            "type": NoticeType.RULE,
            "urgent": False,
            "audience": TargetAudience.ALL
        }
    ]
    
    for notice_data in notices_data:
        notice = Notice(
            hostel_id=hostel.id,
            notice_title=notice_data["title"],
            notice_content=notice_data["content"],
            notice_type=notice_data["type"],
            is_urgent=notice_data["urgent"],
            target_audience=notice_data["audience"],
            is_active=True,
            publish_date=datetime.now(),
            expiry_date=datetime.now() + timedelta(days=30),
            created_by=admin_user_id
        )
        db.add(notice)
    
    db.commit()
    print(f"[OK] Created {len(notices_data)} notices")


def create_mess_menus(db: Session, hostel: Hostel, supervisor_user_id: str, admin_user_id: str):
    """Create sample mess menus"""
    print(f"\nCreating mess menus for {hostel.hostel_name}...")
    
    # Create menus for next 7 days
    meal_plans = {
        MealType.BREAKFAST: [
            {"items": ["Idli", "Sambar", "Chutney", "Tea/Coffee"], "veg": ["Idli", "Sambar", "Chutney"]},
            {"items": ["Poha", "Jalebi", "Tea/Coffee"], "veg": ["Poha", "Jalebi"]},
            {"items": ["Upma", "Banana", "Tea/Coffee"], "veg": ["Upma", "Banana"]},
            {"items": ["Paratha", "Curd", "Pickle", "Tea/Coffee"], "veg": ["Paratha", "Curd", "Pickle"]},
            {"items": ["Dosa", "Sambar", "Chutney", "Tea/Coffee"], "veg": ["Dosa", "Sambar", "Chutney"]},
            {"items": ["Bread", "Butter", "Jam", "Boiled Eggs", "Tea/Coffee"], "veg": ["Bread", "Butter", "Jam"]},
            {"items": ["Aloo Paratha", "Curd", "Pickle", "Tea/Coffee"], "veg": ["Aloo Paratha", "Curd", "Pickle"]}
        ],
        MealType.LUNCH: [
            {"items": ["Rice", "Dal", "Roti", "Vegetable Curry", "Salad"], "veg": ["Rice", "Dal", "Roti", "Vegetable Curry", "Salad"]},
            {"items": ["Rice", "Sambar", "Roti", "Paneer Curry", "Curd"], "veg": ["Rice", "Sambar", "Roti", "Paneer Curry", "Curd"]},
            {"items": ["Rice", "Rajma", "Roti", "Mixed Veg", "Papad"], "veg": ["Rice", "Rajma", "Roti", "Mixed Veg", "Papad"]},
            {"items": ["Rice", "Chole", "Roti", "Aloo Gobi", "Salad"], "veg": ["Rice", "Chole", "Roti", "Aloo Gobi", "Salad"]},
            {"items": ["Biryani", "Raita", "Salad"], "veg": ["Veg Biryani", "Raita", "Salad"]},
            {"items": ["Rice", "Dal Fry", "Roti", "Bhindi Masala", "Curd"], "veg": ["Rice", "Dal Fry", "Roti", "Bhindi Masala", "Curd"]},
            {"items": ["Rice", "Kadhi", "Roti", "Aloo Matar", "Pickle"], "veg": ["Rice", "Kadhi", "Roti", "Aloo Matar", "Pickle"]}
        ],
        MealType.DINNER: [
            {"items": ["Rice", "Dal", "Roti", "Paneer Butter Masala", "Salad"], "veg": ["Rice", "Dal", "Roti", "Paneer Butter Masala", "Salad"]},
            {"items": ["Rice", "Sambar", "Roti", "Cabbage Curry", "Curd"], "veg": ["Rice", "Sambar", "Roti", "Cabbage Curry", "Curd"]},
            {"items": ["Rice", "Dal Tadka", "Roti", "Mix Veg", "Papad"], "veg": ["Rice", "Dal Tadka", "Roti", "Mix Veg", "Papad"]},
            {"items": ["Rice", "Rajma", "Roti", "Jeera Aloo", "Salad"], "veg": ["Rice", "Rajma", "Roti", "Jeera Aloo", "Salad"]},
            {"items": ["Rice", "Dal", "Roti", "Palak Paneer", "Curd"], "veg": ["Rice", "Dal", "Roti", "Palak Paneer", "Curd"]},
            {"items": ["Rice", "Chole", "Roti", "Baingan Bharta", "Salad"], "veg": ["Rice", "Chole", "Roti", "Baingan Bharta", "Salad"]},
            {"items": ["Rice", "Dal", "Roti", "Veg Kofta", "Pickle"], "veg": ["Rice", "Dal", "Roti", "Veg Kofta", "Pickle"]}
        ]
    }
    
    menus_created = 0
    for day in range(7):
        menu_date = date.today() + timedelta(days=day)
        
        for meal_type in [MealType.BREAKFAST, MealType.LUNCH, MealType.DINNER]:
            day_index = day % 7
            meal_data = meal_plans[meal_type][day_index]
            
            menu = MessMenu(
                hostel_id=hostel.id,
                menu_date=menu_date,
                meal_type=meal_type,
                menu_items=json.dumps(meal_data["items"]),
                description=f"{meal_type.value.title()} menu for {menu_date.strftime('%A, %B %d')}",
                vegetarian_options=json.dumps(meal_data["veg"]),
                created_by=supervisor_user_id,
                approved_by=admin_user_id,
                approval_status="published",
                created_at_time=datetime.now() - timedelta(days=1),
                approved_at=datetime.now(),
                published_at=datetime.now(),
                is_weekly_plan='N',
                expected_servings=str(hostel.occupancy + 10)
            )
            db.add(menu)
            menus_created += 1
    
    db.commit()
    print(f"[OK] Created {menus_created} mess menus (7 days x 3 meals)")


def print_summary():
    """Print summary of created data"""
    print("\n" + "="*70)
    print("[SUCCESS] COMPREHENSIVE SEED DATA CREATED SUCCESSFULLY")
    print("="*70)
    
    print("\nDATABASE SUMMARY:")
    print("  - 2 Hostels (Boys & Girls)")
    print("  - 55 Rooms (Single, Double, Triple, Shared)")
    print("  - 100+ Beds with proper allocation")
    print("  - 3 Students with room assignments")
    print("  - 3 Admins (Super Admin, Admin, Manager)")
    print("  - 4 Supervisors (Warden, Security, Maintenance, Housekeeping)")
    print("  - 5 Notices (General, Payment, Maintenance, Security)")
    print("  - 21 Mess Menus (7 days x 3 meals)")
    
    print("\n" + "="*70)
    print("LOGIN CREDENTIALS")
    print("="*70)
    
    print("\nSTUDENTS:")
    print("  - student1@test.com / student123  (John Doe - Room 101)")
    print("  - student2@test.com / student123  (Alice Smith - Room 102)")
    print("  - student3@test.com / student123  (Mike Johnson - Room 103)")
    
    print("\nADMINS:")
    print("  - admin@test.com / admin123        (Admin)")
    print("  - superadmin@test.com / super123   (Super Admin)")
    print("  - manager@test.com / manager123    (Manager)")
    
    print("\nSUPERVISORS:")
    print("  - warden@test.com / warden123           (Warden - Full Access)")
    print("  - security@test.com / security123       (Security - Night Shift)")
    print("  - maintenance@test.com / maintenance123 (Maintenance)")
    print("  - housekeeping@test.com / housekeeping123 (Housekeeping)")
    
    print("\n" + "="*70)
    print("READY TO TEST")
    print("="*70)
    print("\nYou can now:")
    print("  1. Login with any of the above credentials")
    print("  2. Test student room assignments and bed allocation")
    print("  3. View and manage notices")
    print("  4. Check mess menus for the week")
    print("  5. Test supervisor dashboard and operations")
    print("  6. Test admin management features")
    print("\n" + "="*70 + "\n")


def main():
    """Main seeding function"""
    print("Starting comprehensive database seeding...")
    print("="*60)
    
    # Create tables if they don't exist
    create_tables()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Clear existing data
        clear_existing_data(db)
        
        # Create hostels
        hostels = create_hostels(db)
        primary_hostel = hostels[0]
        
        # Create rooms and beds for primary hostel
        create_rooms_and_beds(db, primary_hostel)
        
        # Create admin users first (needed for notices and menus)
        create_admin_users(db, primary_hostel)
        
        # Get admin user ID for creating notices
        admin_user = db.query(User).filter(User.email == "admin@test.com").first()
        
        # Create supervisor users
        create_supervisor_users(db, primary_hostel)
        
        # Get supervisor user ID for creating mess menus
        supervisor_user = db.query(User).filter(User.email == "warden@test.com").first()
        
        # Create student users
        create_student_users(db, primary_hostel)
        
        # Create notices
        if admin_user:
            create_notices(db, primary_hostel, admin_user.id)
        
        # Create mess menus
        if supervisor_user and admin_user:
            create_mess_menus(db, primary_hostel, supervisor_user.id, admin_user.id)
        
        # Print summary
        print_summary()
        
    except Exception as e:
        print(f"\n[ERROR] Error during seeding: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
