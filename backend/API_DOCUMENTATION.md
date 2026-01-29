# AI Project Estimator - Backend API Documentation

## Overview

Production-ready backend API with JWT authentication and per-user estimation history.

## Base URL

```
http://localhost:8000/api/
```

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <access_token>
```

---

## Endpoints

### 🔐 Authentication

#### Register User
**POST** `/api/auth/register`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "name": "John Doe"
}
```

**Response (201 Created):**
```json
{
  "message": "User registered successfully",
  "user_id": "uuid",
  "email": "user@example.com",
  "name": "John Doe"
}
```

**Error Responses:**
- `400` - Missing required fields or invalid data
- `409` - User with email already exists

---

#### Login
**POST** `/api/auth/login`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200 OK):**
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

**Error Responses:**
- `400` - Missing email or password
- `401` - Invalid credentials

---

### 📊 Estimations

#### Create Estimation
**POST** `/api/estimations/create`  
**🔒 Protected - Requires Authentication**

**Request Body:**
```json
{
  "project_type": "AI SaaS Platform",
  "industry": "IT Services",
  "team_size": "5-10",
  "features": ["Feature 1", "Feature 2"],
  "team_configuration": {
    "predefined_roles": {
      "team_frontend": 2,
      "team_backend": 3,
      "team_ai_ml": 2
    },
    "custom_roles": []
  }
}
```

**Response (201 Created):**
```json
{
  "message": "Estimation created successfully",
  "estimation_id": "uuid",
  "estimation": {
    "id": "uuid",
    "project_type": "AI SaaS Platform",
    "industry": "IT Services",
    "team_size": "8",
    "confidence_score": 85.5,
    "status": "completed",
    "created_at": "2026-01-29T12:00:00Z"
  },
  "outputs": {
    "tech_stack": "...",
    "timeline": [...],
    "cost_estimation": {...},
    "risks": [...],
    "confidence_score": 85.5,
    "explanation": [...]
  }
}
```

---

#### List Estimations
**GET** `/api/estimations/list`  
**🔒 Protected - Requires Authentication**

**Query Parameters:**
- `limit` (optional, default: 50, max: 100) - Number of results per page
- `offset` (optional, default: 0) - Number of results to skip

**Example:** `/api/estimations/list?limit=20&offset=0`

**Response (200 OK):**
```json
{
  "estimations": [
    {
      "estimation_id": "uuid",
      "project_type": "AI SaaS Platform",
      "industry": "IT Services",
      "team_size": "8",
      "confidence_score": 85.5,
      "status": "completed",
      "created_at": "2026-01-29T12:00:00Z"
    }
  ],
  "total": 10,
  "limit": 50,
  "offset": 0
}
```

---

#### Get Estimation by ID
**GET** `/api/estimations/getById/{estimation_id}`  
**🌐 Public - No Authentication Required**

**Response (200 OK):**
```json
{
  "estimation": {
    "id": "uuid",
    "project_type": "AI SaaS Platform",
    "industry": "IT Services",
    "team_size": "8",
    "confidence_score": 85.5,
    "status": "completed",
    "inputs": {...},
    "outputs": {...},
    "created_at": "2026-01-29T12:00:00Z"
  }
}
```

**Error Responses:**
- `400` - Invalid estimation ID format
- `404` - Estimation not found

**Use Case:** Shareable estimation links  
Example: `http://localhost:8000/api/estimations/getById/123e4567-e89b-12d3-a456-426614174000`

---

#### Duplicate Estimation
**POST** `/api/estimations/duplicate`  
**🔒 Protected - Requires Authentication**

**Request Body:**
```json
{
  "estimation_id": "uuid"
}
```

**Response (201 Created):**
```json
{
  "message": "Estimation duplicated successfully",
  "original_estimation_id": "uuid",
  "new_estimation_id": "uuid",
  "estimation": {
    "id": "uuid",
    "project_type": "AI SaaS Platform",
    "industry": "IT Services",
    "team_size": "8",
    "confidence_score": 85.5,
    "status": "completed",
    "created_at": "2026-01-29T12:00:00Z"
  }
}
```

**Error Responses:**
- `400` - Missing or invalid estimation_id
- `404` - Estimation not found or access denied

---

## Error Response Format

All errors follow this structure:

```json
{
  "error": "Error message",
  "detail": "Detailed error information (optional)"
}
```

---

## Database Schema

### Users Table
- `id` (UUID, Primary Key)
- `email` (Unique)
- `name`
- `password` (Hashed)
- `created_at`

### Estimations Table
- `id` (UUID, Primary Key)
- `user_id` (Foreign Key → users.id)
- `project_type`
- `industry`
- `team_size`
- `confidence_score`
- `status` (draft, completed, archived)
- `inputs` (JSON)
- `outputs` (JSON)
- `created_at`

---

## Security Features

1. **Password Hashing**: Passwords are hashed using Django's built-in PBKDF2 algorithm
2. **JWT Tokens**: Secure token-based authentication
3. **User Isolation**: Users can only access their own estimations
4. **Input Validation**: All inputs are validated before processing
5. **UUID Primary Keys**: Secure, non-sequential identifiers

---

## Example Usage

### 1. Register a new user
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "securepass123",
    "name": "Test User"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "securepass123"
  }'
```

### 3. Create estimation (with token)
```bash
curl -X POST http://localhost:8000/api/estimations/create \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "project_type": "AI SaaS Platform",
    "industry": "IT Services",
    "team_size": "5-10"
  }'
```

### 4. List estimations
```bash
curl -X GET http://localhost:8000/api/estimations/list \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Get estimation by ID (public)
```bash
curl -X GET http://localhost:8000/api/estimations/getById/ESTIMATION_UUID
```

---

## Folder Structure

```
backend/
├── auth/
│   ├── login.py          # Login endpoint
│   ├── register.py       # Registration endpoint
│   └── middleware.py     # JWT helper utilities
├── estimations/
│   ├── create.py         # Create estimation
│   ├── list.py           # List user estimations
│   ├── getById.py        # Get estimation by ID (public)
│   └── duplicate.py      # Duplicate estimation
├── users/                # User utilities (future)
├── database/             # Database utilities (future)
└── urls.py               # URL routing
```

---

## Notes

- JWT access tokens expire after 1 hour
- JWT refresh tokens expire after 7 days
- All timestamps are in ISO 8601 format (UTC)
- Estimation inputs/outputs are stored as JSON for flexibility
- Public endpoints (getById) don't require authentication for shareable links
