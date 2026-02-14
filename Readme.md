# Enterprise Authentication System (Django DRF + JWT + Memurai)

This project implements a **production-grade enterprise authentication system** using Django REST Framework, JWT, HttpOnly cookies, session tracking, audit logging, and Memurai (Redis-compatible) for live presence.

---

# Base URL

```
http://127.0.0.1:8000/api/auth/
```

---

# Authentication Method

This system uses:

* JWT Access Token (HttpOnly Cookie)
* JWT Refresh Token (HttpOnly Cookie)
* Cookie-based authentication middleware
* No Authorization header required

Cookies automatically authenticate requests.

---

# Authentication Flow

```
Signup/Login
    ↓
Access Token (15 min)
Refresh Token (7 days)
    ↓
Stored in HttpOnly cookies
    ↓
Authenticated automatically
```

---

# Endpoints

---

# 1. Signup

Create new user account.

**Endpoint:**

```
POST /signup/
```

**Body:**

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:**

```json
{
  "message": "Signup successful",
  "email_verification_required": true
}
```

**Cookies set:**

```
access_token
refresh_token
```

---

# 2. Login

Authenticate existing user.

**Endpoint:**

```
POST /login/
```

**Body:**

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!"
}
```

**Response:**

```json
{
  "message": "Login successful"
}
```

**Cookies set:**

```
access_token
refresh_token
```

---

# 3. Get Current User

Returns authenticated user info.

**Endpoint:**

```
GET /me/
```

**Response:**

```json
{
  "id": "uuid",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "user",
  "is_verified": false,
  "is_online": true,
  "last_seen": "2026-02-14T08:11:22Z"
}
```

---

# 4. Refresh Access Token

Generates new access token using refresh token.

**Endpoint:**

```
POST /refresh/
```

**Response:**

```json
{
  "message": "Token refreshed"
}
```

---

# 5. Logout (Current Device)

Logs out user from current device.

**Endpoint:**

```
POST /logout/
```

**Response:**

```json
{
  "message": "Logged out successfully"
}
```

Cookies deleted.

---

# 6. Logout All Devices

Logs out user from all devices.

**Endpoint:**

```
POST /logout-all/
```

**Response:**

```json
{
  "message": "Logged out from all devices"
}

---

# 7. List Active Sessions

Returns all active user sessions.

**Endpoint:**

```

GET /sessions/

````

**Response:**

```json
[
  {
    "session_id": "uuid",
    "device": "Chrome Windows",
    "browser": "Chrome",
    "ip": "127.0.0.1",
    "created_at": "timestamp",
    "last_activity": "timestamp"
  }
]
````

---

# 8. Revoke Specific Session

Logout specific device.

**Endpoint:**

```
POST /revoke-session/
```

**Body:**

```json
{
  "session_id": "uuid"
}
```

**Response:**

```json
{
  "message": "Session revoked"
}
```

---

# 9. Verify Email

Verify email using verification token.

**Endpoint:**

```
POST /verify-email/
```

**Body:**

```json
{
  "token": "verification_token"
}
```

---

# 10. Request Password Reset

Generate password reset token.

**Endpoint:**

```
POST /request-password-reset/
```

**Body:**

```json
{
  "email": "user@example.com"
}
```

---

# 11. Reset Password

Reset password using token.

**Endpoint:**

```
POST /reset-password/
```

**Body:**

```json
{
  "token": "reset_token",
  "password": "NewStrongPassword123!"
}
```

---

# Presence System (Memurai)

User online status stored in Memurai:

```
user:{user_id}:online
```

Expires automatically after inactivity.

---

# Security Features

* HttpOnly Cookies
* JWT Token Rotation
* Token Blacklisting
* Session Tracking
* Device Tracking
* Audit Logging
* Live Presence Tracking
* Password Validation

---

# Error Responses

Example:

```json
{
  "error": "Invalid credentials"
}
```

```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

# Technologies Used

* Django
* Django REST Framework
* SimpleJWT
* Memurai (Redis-compatible)
* PostgreSQL / SQLite

---

# Production Ready

This system is enterprise-ready and supports:

* Multi-device login
* Session management
* Secure authentication
* Real-time presence

---

# Author

Enterprise Authentication System
