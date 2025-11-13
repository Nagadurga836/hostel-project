# 🔐 QUICK LOGIN REFERENCE

## All Test Accounts at a Glance

---

## 👑 SUPER ADMIN
```
superadmin@test.com / super123
```

---

## 👨‍💼 ADMINS
```
admin@test.com / admin123
manager@test.com / manager123
```

---

## 👨‍🏫 SUPERVISORS
```
warden@test.com / warden123          (Full Access)
security@test.com / security123      (Intermediate)
maintenance@test.com / maintenance123 (Basic)
housekeeping@test.com / housekeeping123 (Basic)
```

---

## 👨‍🎓 STUDENTS
```
student1@test.com / student123  (John Doe - Room 101)
student2@test.com / student123  (Alice Smith - Room 102)
student3@test.com / student123  (Mike Johnson - Room 103)
```

---

## 🧪 QUICK TEST

### Login Endpoint:
```
POST http://127.0.0.1:8000/api/v1/auth/login
```

### Request Body:
```json
{
  "email": "warden@test.com",
  "password": "warden123"
}
```

### Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": "...",
    "name": "Rajesh Kumar",
    "email": "warden@test.com",
    "user_type": "supervisor"
  }
}
```

---

## 📝 PASSWORD PATTERN

- Super Admin: `super123`
- Admin: `admin123`
- Manager: `manager123`
- Warden: `warden123`
- Security: `security123`
- Maintenance: `maintenance123`
- Housekeeping: `housekeeping123`
- Students: `student123`

---

## 🚀 USAGE

1. Run seed: `python seed.py`
2. Start server: `python -m uvicorn app.main:app --reload`
3. Visit: http://127.0.0.1:8000/docs
4. Login with any account above
5. Test all features!

---

**See `LOGIN_CREDENTIALS.md` for detailed information**
