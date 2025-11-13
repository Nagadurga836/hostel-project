# Database Seed Script

This script creates test users for all roles in the hostel management system.

## Usage

```bash
cd server
python seed.py
```

## Created Users

### Students (3 users)
- **Email:** student1@test.com | **Password:** student123
- **Email:** student2@test.com | **Password:** student123
- **Email:** student3@test.com | **Password:** student123

### Admins (3 users)
- **Email:** admin@test.com | **Password:** admin123 (Admin)
- **Email:**      | **Password:** super123 (Super Admin)
- **Email:** manager@test.com | **Password:** manager123 (Manager)

### Supervisors (4 users)
- **Email:** warden@test.com | **Password:** warden123 (Warden)
- **Email:** security@test.com | **Password:** security123 (Security)
- **Email:** maintenance@test.com | **Password:** maintenance123 (Maintenance)
- **Email:** housekeeping@test.com | **Password:** housekeeping123 (Housekeeping)

## Features

- Creates a test hostel (Test Hostel - HST001)
- Creates User accounts for authentication
- Creates role-specific profiles (Student, Admin, Supervisor)
- All users are active and verified
- Clears existing test data before seeding

## Notes

- Run this script after setting up your database
- The script will clear existing users before creating new ones
- All passwords are hashed using bcrypt
- Test hostel is created with 200 beds and 50 occupancy
