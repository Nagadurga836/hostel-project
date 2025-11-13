# 🔐 LOGIN CREDENTIALS - All User Types

## Complete list of test accounts created by seed.py

---

## 👨‍💼 SUPER ADMIN

### Account 1: Super Admin
```
Email:    superadmin@test.com
Password: super123
Name:     Super Admin
Role:     Super Admin
Phone:    9876543221
Admin ID: ADM002
Department: Management
```

**Access Level**: Full system access
**Permissions**: All administrative functions

---

## 👨‍💼 ADMIN

### Account 1: Admin User
```
Email:    admin@test.com
Password: admin123
Name:     Admin User
Role:     Admin
Phone:    9876543220
Admin ID: ADM001
Department: Administration
```

### Account 2: Manager User
```
Email:    manager@test.com
Password: manager123
Name:     Manager User
Role:     Manager
Phone:    9876543222
Admin ID: ADM003
Department: Operations
```

**Access Level**: Administrative access
**Permissions**: Hostel management, user management, reports

---

## 👨‍🏫 SUPERVISOR

### Account 1: Warden (Full Access)
```
Email:    warden@test.com
Password: warden123
Name:     Rajesh Kumar
Role:     Warden
Phone:    9876543230
Employee ID: SUP001
Department: Hostel Management
Access Level: Full
Shift: Morning
```

**Permissions**:
- ✅ View Dashboard
- ✅ Manage Attendance
- ✅ Manage Complaints
- ✅ Manage Visitors
- ✅ Manage Mess Menu
- ✅ View Reports

### Account 2: Security (Intermediate Access)
```
Email:    security@test.com
Password: security123
Name:     Amit Singh
Role:     Security
Phone:    9876543231
Employee ID: SUP002
Department: Security
Access Level: Intermediate
Shift: Night
```

**Permissions**:
- ✅ View Dashboard
- ✅ Manage Attendance
- ✅ Manage Complaints
- ✅ Manage Visitors
- ❌ Manage Mess Menu
- ❌ View Reports

### Account 3: Maintenance (Basic Access)
```
Email:    maintenance@test.com
Password: maintenance123
Name:     Suresh Patil
Role:     Maintenance
Phone:    9876543232
Employee ID: SUP003
Department: Maintenance
Access Level: Basic
Shift: Morning
```

**Permissions**:
- ✅ View Dashboard
- ❌ Manage Attendance
- ❌ Manage Complaints
- ❌ Manage Visitors
- ❌ Manage Mess Menu
- ❌ View Reports

### Account 4: Housekeeping (Basic Access)
```
Email:    housekeeping@test.com
Password: housekeeping123
Name:     Lakshmi Devi
Role:     Housekeeping
Phone:    9876543233
Employee ID: SUP004
Department: Housekeeping
Access Level: Basic
Shift: Morning
```

**Permissions**:
- ✅ View Dashboard
- ❌ Manage Attendance
- ❌ Manage Complaints
- ❌ Manage Visitors
- ❌ Manage Mess Menu
- ❌ View Reports

---

## 👨‍🎓 STUDENT

### Account 1: John Doe
```
Email:    student1@test.com
Password: student123
Name:     John Doe
Phone:    9876543210
Student ID: STU001
Hostel Code: SBH001
Room: 101
Bed: 101-1
Blood Group: O+
Guardian: Jane Doe (9876543211)
Course: Computer Science
Year: 2
College: MIT College
```

### Account 2: Alice Smith
```
Email:    student2@test.com
Password: student123
Name:     Alice Smith
Phone:    9876543212
Student ID: STU002
Hostel Code: SBH001
Room: 102
Bed: 102-1
Blood Group: A+
Guardian: Bob Smith (9876543213)
Course: Mechanical Engineering
Year: 3
College: MIT College
```

### Account 3: Mike Johnson
```
Email:    student3@test.com
Password: student123
Name:     Mike Johnson
Phone:    9876543214
Student ID: STU003
Hostel Code: SBH001
Room: 103
Bed: 103-1
Blood Group: B+
Guardian: Mary Johnson (9876543215)
Course: Electrical Engineering
Year: 1
College: MIT College
```

---

## 👥 VISITOR

**Note**: Visitor accounts are created dynamically when visitors register at the hostel. They don't have pre-seeded accounts.

To test visitor functionality:
1. Use the visitor registration endpoint
2. Provide visitor details (name, phone, purpose, etc.)
3. System will create a temporary visitor record

---

## 📊 QUICK REFERENCE TABLE

| User Type | Email | Password | Name | Role/Access |
|-----------|-------|----------|------|-------------|
| **Super Admin** | superadmin@test.com | super123 | Super Admin | Full System Access |
| **Admin** | admin@test.com | admin123 | Admin User | Administrative |
| **Admin** | manager@test.com | manager123 | Manager User | Operations |
| **Supervisor** | warden@test.com | warden123 | Rajesh Kumar | Warden (Full) |
| **Supervisor** | security@test.com | security123 | Amit Singh | Security (Intermediate) |
| **Supervisor** | maintenance@test.com | maintenance123 | Suresh Patil | Maintenance (Basic) |
| **Supervisor** | housekeeping@test.com | housekeeping123 | Lakshmi Devi | Housekeeping (Basic) |
| **Student** | student1@test.com | student123 | John Doe | Room 101 |
| **Student** | student2@test.com | student123 | Alice Smith | Room 102 |
| **Student** | student3@test.com | student123 | Mike Johnson | Room 103 |

---

## 🧪 TESTING GUIDE

### 1. Test Super Admin Access
```bash
POST http://127.0.0.1:8000/api/v1/auth/login
{
  "email": "superadmin@test.com",
  "password": "super123"
}
```

### 2. Test Admin Access
```bash
POST http://127.0.0.1:8000/api/v1/auth/login
{
  "email": "admin@test.com",
  "password": "admin123"
}
```

### 3. Test Supervisor Access (Warden)
```bash
POST http://127.0.0.1:8000/api/v1/auth/login
{
  "email": "warden@test.com",
  "password": "warden123"
}
```

### 4. Test Supervisor Access (Security)
```bash
POST http://127.0.0.1:8000/api/v1/auth/login
{
  "email": "security@test.com",
  "password": "security123"
}
```

### 5. Test Student Access
```bash
POST http://127.0.0.1:8000/api/v1/auth/login
{
  "email": "student1@test.com",
  "password": "student123"
}
```

---

## 🔑 PASSWORD POLICY

All test passwords follow this pattern:
- **Super Admin**: `super123`
- **Admin**: `admin123`
- **Manager**: `manager123`
- **Warden**: `warden123`
- **Security**: `security123`
- **Maintenance**: `maintenance123`
- **Housekeeping**: `housekeeping123`
- **Students**: `student123`

**Note**: These are test credentials. In production, use strong passwords!

---

## 🏢 HOSTEL INFORMATION

### Sunrise Boys Hostel
```
Name: Sunrise Boys Hostel
Type: Boys Hostel
Address: 123 University Road, College District
City: Mumbai, Maharashtra - 400001
Email: sunrise@hostel.com
Phone: 9876543200
Total Beds: 100
Current Occupancy: 3 students
```

**Amenities**: WiFi, Laundry, Gym, Cafeteria, Study Room, Recreation Room

**Rooms Created**:
- 10 Single Rooms (₹5,000/month)
- 20 Double Rooms (₹3,500/month)
- 15 Triple Rooms (₹2,500/month)
- 10 Shared Rooms (₹2,000/month)

---

## 📝 ADDITIONAL DATA CREATED

### Notices (5)
1. Welcome to New Academic Year
2. Hostel Fee Payment Reminder (Urgent)
3. Maintenance Work Scheduled (Urgent)
4. New Mess Menu Available
5. Security Guidelines

### Mess Menus (21)
- 7 days of menus
- 3 meals per day (Breakfast, Lunch, Dinner)
- Vegetarian options included

---

## 🚀 HOW TO USE

### Step 1: Run Seed Script
```bash
cd server
python seed.py
```

### Step 2: Start Server
```bash
python -m uvicorn app.main:app --reload
```

### Step 3: Test Login
Visit: http://127.0.0.1:8000/docs

### Step 4: Use Credentials
Pick any account from above and test!

---

## ⚠️ IMPORTANT NOTES

1. **All passwords are hashed** using bcrypt before storing in database
2. **JWT tokens expire** after 30 minutes (configurable)
3. **Role-based access control** is enforced on all endpoints
4. **Single hostel context** for supervisors (they can only access their assigned hostel)
5. **Permission-based filtering** ensures users only see authorized data

---

## 🔒 SECURITY FEATURES

- ✅ Bcrypt password hashing with salt
- ✅ JWT token-based authentication
- ✅ Role-based access control (RBAC)
- ✅ Permission-based filtering
- ✅ Single hostel context for supervisors
- ✅ Token expiration (30 minutes)
- ✅ Secure password storage (never plain text)

---

## 📞 SUPPORT

If you need to:
- **Reset password**: Use forgot password endpoint
- **Create new user**: Use registration endpoint
- **Update profile**: Use profile update endpoint
- **Change role**: Contact super admin

---

## ✅ VERIFICATION

To verify all accounts are created:
```bash
# Run seed script
python seed.py

# Check output for:
# - [OK] Created super_admin: superadmin@test.com / super123
# - [OK] Created admin: admin@test.com / admin123
# - [OK] Created warden: warden@test.com / warden123
# - [OK] Created student: student1@test.com / student123
# etc.
```

---

**Last Updated**: 2025-11-13  
**Seed Script**: `server/seed.py`  
**Total Accounts**: 10 users (1 Super Admin, 2 Admins, 4 Supervisors, 3 Students)

---

## 🎉 READY TO TEST!

All credentials are ready. Start testing your Hostel Management System! 🚀
