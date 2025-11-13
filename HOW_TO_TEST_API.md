# 🧪 HOW TO TEST API - Step by Step Guide

## Getting 403 Error? Follow These Steps!

---

## ⚠️ Common Issue: "Super admin access required"

**Error Message:**
```json
{
  "error": true,
  "message": "Super admin access required",
  "status_code": 403
}
```

**Reason**: You're not authenticated or not using the correct role.

---

## ✅ SOLUTION: Login First!

### Step 1: Login as Super Admin

#### Using Swagger UI (http://127.0.0.1:8000/docs):

1. **Find the Login Endpoint**
   - Scroll to `POST /api/v1/auth/login`
   - Click on it to expand

2. **Click "Try it out"**

3. **Enter Credentials**
   ```json
   {
     "email": "superadmin@test.com",
     "password": "super123"
   }
   ```

4. **Click "Execute"**

5. **Copy the Token**
   - Look for `access_token` in the response
   - Copy the entire token (it's a long string starting with `eyJ...`)

### Step 2: Authorize in Swagger

1. **Click the "Authorize" Button**
   - Look for the 🔒 button at the top right of the page
   - Click it

2. **Paste Your Token**
   - In the "Value" field, paste your token
   - **Important**: Just paste the token, don't add "Bearer" prefix
   - Swagger will add it automatically

3. **Click "Authorize"**

4. **Click "Close"**

### Step 3: Test the Endpoint

Now you can test any endpoint:
- `GET /api/v1/super-admin/users` ✅
- `GET /api/v1/supervisor/dashboard/metrics` ✅
- Any other protected endpoint ✅

---

## 📋 COMPLETE EXAMPLE

### Example 1: Super Admin - Get All Users

**Step 1: Login**
```http
POST /api/v1/auth/login

Request Body:
{
  "email": "superadmin@test.com",
  "password": "super123"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5NjJjMzczMC01NzVjLTQyMWQtOTRlYy1mZTkxZmJhNzA4NWQiLCJ0eXBlIjoiYWRtaW4iLCJleHAiOjE3MzE1MDg4MDB9.abc123...",
  "token_type": "bearer"
}
```

**Step 2: Use Token**
```http
GET /api/v1/super-admin/users
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

Response:
{
  "items": [...],
  "total": 10,
  "page": 1,
  "size": 20
}
```

### Example 2: Supervisor - Get Dashboard

**Step 1: Login**
```http
POST /api/v1/auth/login

Request Body:
{
  "email": "warden@test.com",
  "password": "warden123"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Step 2: Use Token**
```http
GET /api/v1/supervisor/dashboard/metrics
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

Response:
{
  "active_complaints": 0,
  "pending_tasks": 0,
  "today_attendance": 0,
  "total_students": 3,
  "hostel_id": "..."
}
```

---

## 🔐 AVAILABLE TEST ACCOUNTS

### Super Admin (Full Access)
```
Email: superadmin@test.com
Password: super123
```

### Admin (Administrative Access)
```
Email: admin@test.com
Password: admin123
```

### Supervisor (Hostel Management)
```
Email: warden@test.com
Password: warden123
```

### Student (Student Portal)
```
Email: student1@test.com
Password: student123
```

---

## 🧪 TESTING DIFFERENT ROLES

### Test Super Admin Endpoints
```
1. Login: superadmin@test.com / super123
2. Test: GET /api/v1/super-admin/users
3. Test: GET /api/v1/super-admin/hostels
4. Test: POST /api/v1/super-admin/users
```

### Test Admin Endpoints
```
1. Login: admin@test.com / admin123
2. Test: GET /api/v1/admin/dashboard
3. Test: GET /api/v1/admin/students
4. Test: GET /api/v1/admin/complaints
```

### Test Supervisor Endpoints
```
1. Login: warden@test.com / warden123
2. Test: GET /api/v1/supervisor/dashboard/metrics
3. Test: GET /api/v1/supervisor/complaints
4. Test: GET /api/v1/supervisor/attendance
5. Test: GET /api/v1/supervisor/leave-applications
```

### Test Student Endpoints
```
1. Login: student1@test.com / student123
2. Test: GET /api/v1/student/profile
3. Test: GET /api/v1/student/complaints
4. Test: POST /api/v1/student/leave-application
```

---

## 🔧 TROUBLESHOOTING

### Issue 1: "Super admin access required"
**Solution**: Login with `superadmin@test.com` / `super123`

### Issue 2: "Invalid authentication credentials"
**Solution**: 
- Check if token is expired (tokens expire after 30 minutes)
- Login again to get a new token

### Issue 3: "Supervisor access required"
**Solution**: Login with a supervisor account (warden, security, etc.)

### Issue 4: Token not working
**Solution**:
- Make sure you copied the entire token
- Don't add "Bearer" prefix in Swagger (it adds automatically)
- Check if token is expired

### Issue 5: "Access denied"
**Solution**: 
- You're trying to access data from a different hostel
- Supervisors can only access their assigned hostel data

---

## 📱 USING POSTMAN

### Step 1: Create a New Request
1. Open Postman
2. Create a new request
3. Set method to POST
4. URL: `http://127.0.0.1:8000/api/v1/auth/login`

### Step 2: Set Request Body
1. Go to "Body" tab
2. Select "raw"
3. Select "JSON" from dropdown
4. Enter:
   ```json
   {
     "email": "superadmin@test.com",
     "password": "super123"
   }
   ```

### Step 3: Send and Copy Token
1. Click "Send"
2. Copy the `access_token` from response

### Step 4: Use Token in Other Requests
1. Create a new request
2. Set method to GET
3. URL: `http://127.0.0.1:8000/api/v1/super-admin/users`
4. Go to "Authorization" tab
5. Select "Bearer Token" from Type dropdown
6. Paste your token
7. Click "Send"

---

## 💻 USING cURL

### Login
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@test.com",
    "password": "super123"
  }'
```

### Use Token
```bash
# Replace YOUR_TOKEN with the actual token from login response
curl -X GET "http://127.0.0.1:8000/api/v1/super-admin/users" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🎯 QUICK TEST CHECKLIST

- [ ] Server is running (http://127.0.0.1:8000)
- [ ] Seed data is loaded (`python seed.py`)
- [ ] Login with correct credentials
- [ ] Copy the entire access_token
- [ ] Authorize in Swagger UI (click 🔒 button)
- [ ] Paste token (without "Bearer" prefix)
- [ ] Click "Authorize" then "Close"
- [ ] Try the endpoint again
- [ ] Should work now! ✅

---

## ⏰ TOKEN EXPIRATION

**Important**: JWT tokens expire after **30 minutes**

If you get authentication errors after 30 minutes:
1. Login again
2. Get a new token
3. Update authorization

---

## 🎉 SUCCESS!

Once you follow these steps, you should see:

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "...",
      "name": "Super Admin",
      "email": "superadmin@test.com",
      "user_type": "admin",
      "is_active": true
    },
    ...
  ],
  "total": 10,
  "page": 1,
  "size": 20,
  "pages": 1,
  "has_next": false,
  "has_prev": false
}
```

---

## 📚 RELATED DOCUMENTS

- `LOGIN_CREDENTIALS.md` - All test account credentials
- `QUICK_LOGIN_REFERENCE.md` - Quick credential reference
- `✅_FINAL_OUTPUT.md` - Server status and endpoints

---

**Need Help?** Make sure:
1. ✅ Server is running
2. ✅ You're logged in
3. ✅ Token is copied correctly
4. ✅ Authorization is set in Swagger
5. ✅ Using the correct role for the endpoint

**Happy Testing!** 🚀
