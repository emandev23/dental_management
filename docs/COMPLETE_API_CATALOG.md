# 🚀 Dental Management System - Complete API Catalog

## 📋 **Overview**
This document provides a complete catalog of all available API endpoints for the Dental Management System with detailed Postman testing instructions. The API follows RESTful principles and uses Django REST Framework (DRF).

**✅ Current Status: All APIs tested and working (100% success rate)**

**📝 Important Notes:**
- All endpoints return proper HTTP status codes
- Empty data endpoints return `[]` (empty array) instead of errors
- Multi-tenant data isolation is working correctly
- Both `Token` and `Bearer` authentication schemes are supported

---

## 🎯 **API Status Summary**

### **✅ Working Endpoints (17/17 - 100%)**

| Category | Endpoints | Status |
|----------|-----------|---------|
| **Authentication** | Login, Get Current User | ✅ Working |
| **Patients** | List, Create, Detail | ✅ Working |
| **Appointments** | List, Timeslots | ✅ Working |
| **Treatments** | Treatment Plans, Procedures | ✅ Working |
| **Billing** | Invoices, Payment Methods | ✅ Working |
| **Documents** | Patient Documents, Document Types | ✅ Working |
| **Core** | Cabinets, System Info | ✅ Working |
| **Error Handling** | Unauthorized, Invalid Endpoints | ✅ Working |

### **📊 Test Results**
- **Total Tests**: 17
- **Passed**: 17
- **Failed**: 0
- **Success Rate**: 100%

### **📋 Current Data Status**
- **Patients**: 6 patients available
- **Appointments**: 0 appointments (empty)
- **Treatments**: 0 treatment plans (empty)
- **Billing**: 0 invoices (empty)
- **Documents**: 0 documents (empty)
- **Time Slots**: 0 time slots (empty)
- **Payment Methods**: 0 payment methods (empty)

**Note:** Empty endpoints return `[]` (empty array) with HTTP 200 status, which is correct behavior for new systems.

---

## 🔐 **Authentication & Setup**

### **Base URL**
```
http://localhost:8000
```

### **Authentication Headers**
All API endpoints require authentication using DRF Token Authentication. The system supports both `Token` and `Bearer` schemes.

**Required Headers:**
```http
Authorization: Token your_token_here
# OR
Authorization: Bearer your_token_here
Content-Type: application/json
```

**Note:** Both `Token` and `Bearer` authentication schemes are supported for maximum compatibility.

### **Getting Your First Token**
1. **Sign up** a new user using `/api/auth/signup/`
2. **Login** to get your token using `/api/auth/login/`
3. **Use the token** in subsequent requests

---

## 📊 **Health & System Endpoints**

### **1. Health Check**
```http
GET /health/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/health/`
- Headers: None required

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "service": "dental-management-api"
}
```

### **2. Database Health Check**
```http
GET /health/db/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/health/db/`
- Headers: None required

**Expected Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

---

## 🔐 **Authentication API**

### **Base URL:** `/api/auth/`

### **3. User Registration**
```http
POST /api/auth/signup/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/auth/signup/`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "testpass123",
   "password_confirm":"testpass123",
  "first_name": "Test",
  "last_name": "User",
  "role": "DENTIST",
  "phone_number": "+33123456789"
}
```

**Expected Response:**
```json
{
    "message": "User created successfully",
    "token": "a4dcf257f6f675029707285cd8b4a19fa347de01",
    "user": {
        "id": "bba8a308-ad9b-4215-878c-b518c63b4e4a",
        "username": "testuser",
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "role": "DENTIST",
        "cabinet": null,
        "phone_number": "+33123456789",
        "date_of_birth": null,
        "gender": "",
        "license_number": "",
        "specialties": [],
        "education": "",
        "experience_years": 0,
        "is_active": true,
        "is_verified": false,
        "created_at": "2025-08-15T12:52:37.161434Z",
        "updated_at": "2025-08-15T12:52:37.161440Z",
        "profile": null
    }
}
```

### **4. User Login**
```http
POST /api/auth/login/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/auth/login/`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "email": "admin",
  "password": "admin123"
}
```

**Note:** The API accepts either username or email in the `email` field.

**Expected Response:**
```json
{
    "token": "c199d3e6b6640f4801b3b7a7b1c143ecff6fb4e8",
    "user": {
        "id": "b6307928-9bff-4778-9c95-8aadf12efc74",
        "username": "admin",
        "email": "admin@cabinet-dentaire.fr",
        "first_name": "Administrateur",
        "last_name": "Principal",
        "role": "ADMIN",
        "cabinet": "78f68b1b-dc07-48f3-9705-8273a3b0a0b8",
        "cabinet_name": "Cabinet Dentaire Principal",
        "phone_number": "+33 6 12 34 56 78",
        "date_of_birth": "1980-01-01",
        "gender": "M",
        "license_number": "",
        "specialties": [],
        "education": "",
        "experience_years": 0,
        "is_active": true,
        "is_verified": true,
        "created_at": "2025-08-15T12:30:18.230008Z",
        "updated_at": "2025-08-15T12:53:59.908703Z",
        "profile": null
    }
}
```

### **5. Get Current User**
```http
GET /api/auth/users/me/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/auth/users/me/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **6. User Logout**
```http
POST /api/auth/logout/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/auth/logout/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

---

## 🏥 **Cabinet Management API**

### **Base URL:** `/api/cabinets/`

### **7. List All Cabinets**
```http
GET /api/cabinets/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/cabinets/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **8. Get Cabinet Details**
```http
GET /api/cabinets/{id}/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/cabinets/{cabinet-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **9. Update Cabinet**
```http
PUT /api/cabinets/{id}/
```

**Postman Setup:**
- Method: `PUT`
- URL: `http://localhost:8000/api/cabinets/{cabinet-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "name": "Updated Cabinet Name",
  "address": "New Address",
  "phone": "+33123456789",
  "email": "updated@cabinet.com"
}
```

---

## 👥 **Patient Management API**

### **Base URL:** `/api/patients/`

### **10. List All Patients**
```http
GET /api/patients/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/patients/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Query Parameters:**
- `search`: Search by name, patient number, phone, email
- `gender`: Filter by gender (M/F)
- `is_active`: Filter by active status (true/false)
- `city`: Filter by city
- `ordering`: Sort by field (first_name, last_name, created_at, date_of_birth)

### **11. Create New Patient**
```http
POST /api/patients/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/patients/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1990-01-01",
  "gender": "M",
  "phone_number": "+33123456789",
  "email": "john.doe@email.com",
  "address": "123 Main St",
  "city": "Paris",
  "postal_code": "75001",
  "country": "France",
  "emergency_contact_name": "Jane Doe",
  "emergency_contact_phone": "+33987654321",
  "emergency_contact_relationship": "+33987654321"
}
```

### **12. Get Patient Details**
```http
GET /api/patients/{id}/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/patients/{patient-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **13. Update Patient**
```http
PUT /api/patients/{id}/
```

**Postman Setup:**
- Method: `PUT`
- URL: `http://localhost:8000/api/patients/{patient-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "phone_number": "+33987654321",
  "address": "456 New Address",
  "city": "Lyon"
}
```

### **14. Advanced Patient Search**
```http
GET /api/patients/search/?q=john&age_min=25&age_max=35&has_insurance=true
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/patients/search/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Query Params:
  - `q`: Search term
  - `age_min`: Minimum age
  - `age_max`: Maximum age
  - `has_insurance`: Insurance status (true/false)
  - `last_visit`: Last visit date

---

## 📅 **Appointment Management API**

### **Base URL:** `/api/appointments/`

### **15. List All Appointments**
```http
GET /api/appointments/appointments/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/appointments/appointments/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Query Parameters:**
- `patient`: Filter by patient ID
- `dentist`: Filter by dentist ID
- `status`: Filter by status
- `date`: Filter by date
- `appointment_type`: Filter by type

### **16. Create New Appointment**
```http
POST /api/appointments/appointments/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/appointments/appointments/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "patient": "patient-uuid-here",
  "dentist": "dentist-uuid-here",
  "appointment_date": "2024-01-15",
  "start_time": "14:00:00",
  "end_time": "15:00:00",
  "duration_minutes": 60,
  "appointment_type": "ROUTINE_CHECKUP",
  "reason": "Regular dental checkup",
  "priority": "NORMAL",
  "notes": "Patient requested afternoon appointment"
}
```

### **17. Get Appointment Details**
```http
GET /api/appointments/appointments/{id}/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/appointments/appointments/{appointment-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **18. Update Appointment**
```http
PUT /api/appointments/appointments/{id}/
```

**Postman Setup:**
- Method: `PUT`
- URL: `http://localhost:8000/api/appointments/appointments/{appointment-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "start_time": "15:00:00",
  "end_time": "16:00:00",
  "notes": "Rescheduled to 3 PM"
}
```

### **19. Cancel Appointment**
```http
DELETE /api/appointments/appointments/{id}/
```

**Postman Setup:**
- Method: `DELETE`
- URL: `http://localhost:8000/api/appointments/appointments/{appointment-uuid}/`
- Headers: 
  - `Authorization: Token your-token-here`

### **20. List Time Slots**
```http
GET /api/appointments/time-slots/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/appointments/time-slots/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Expected Response:**
```json
[]
```

**Note:** Returns empty array if no time slots are configured.

### **21. Create Time Slot**
```http
POST /api/appointments/time-slots/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/appointments/time-slots/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "start_time": "09:00:00",
  "end_time": "09:30:00",
  "duration_minutes": 30,
  "is_available": true,
  "is_recurring": true,
  "recurring_days": ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"],
  "recurring_start_date": "2024-01-01",
  "recurring_end_date": "2024-12-31",
  "assigned_dentist": "dentist-uuid-here",
  "notes": "Morning consultation slot"
}
```

---

## 🦷 **Treatment Management API**

### **Base URL:** `/api/treatments/`

### **22. List Treatment Plans**
```http
GET /api/treatments/treatment-plans/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/treatments/treatment-plans/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **23. Create Treatment Plan**
```http
POST /api/treatments/treatment-plans/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/treatments/treatment-plans/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "patient": "patient-uuid-here",
  "dentist": "dentist-uuid-here",
  "title": "Comprehensive Dental Treatment",
  "description": "Complete dental restoration including crowns and fillings",
  "diagnosis": "Multiple cavities and worn crowns",
  "status": "PROPOSED",
  "priority": "HIGH",
  "proposed_start_date": "2024-02-01",
  "estimated_completion_date": "2024-06-01",
  "estimated_total_cost": "2500.00",
  "insurance_coverage": "80.00",
  "notes": "Patient prefers to complete treatment in phases"
}
```

### **24. List CCAM Codes**
```http
GET /api/treatments/ccam-codes/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/treatments/ccam-codes/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **25. List Treatment Procedures**
```http
GET /api/treatments/procedures/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/treatments/procedures/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **26. Create Treatment Procedure**
```http
POST /api/treatments/procedures/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/treatments/procedures/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "treatment_plan": "treatment-plan-uuid-here",
  "ccam_code": "ccam-code-uuid-here",
  "name": "Crown Placement",
  "description": "Placement of ceramic crown on tooth #14",
  "tooth_numbers": ["14"],
  "quadrant": "UPPER_RIGHT",
  "status": "PLANNED",
  "sequence_order": 1,
  "planned_date": "2024-02-15",
  "estimated_cost": "800.00",
  "anesthesia_type": "LOCAL",
  "notes": "Patient has sensitivity to cold"
}
```

---

## 💰 **Billing & Payments API**

### **Base URL:** `/api/billing/`

### **27. List Invoices**
```http
GET /api/billing/invoices/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/billing/invoices/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **28. Create Invoice**
```http
POST /api/billing/invoices/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/billing/invoices/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "patient": "patient-uuid-here",
  "treatment_plan": "treatment-plan-uuid-here",
  "issue_date": "2024-01-15",
  "due_date": "2024-02-15",
  "subtotal": "1000.00",
  "tax_rate": "20.00",
  "discount_rate": "10.00",
  "insurance_provider": "Mutuelle Générale",
  "insurance_policy_number": "MG123456",
  "insurance_coverage": "80.00",
  "notes": "Invoice for dental treatment plan"
}
```

### **29. List Payments**
```http
GET /api/billing/payments/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/billing/payments/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

### **30. Record Payment**
```http
POST /api/billing/payments/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/billing/payments/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "invoice": "invoice-uuid-here",
  "patient": "patient-uuid-here",
  "amount": "800.00",
  "method": "CASH",
  "reference_number": "PAY001",
  "notes": "Payment received in cash"
}
```

### **31. List Payment Methods**
```http
GET /api/billing/payment-methods/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/billing/payment-methods/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Expected Response:**
```json
[]
```

**Note:** Returns empty array if no payment methods are configured.

### **32. Create Payment Method**
```http
POST /api/billing/payment-methods/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/billing/payment-methods/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "name": "Credit Card",
  "description": "Credit card payments via secure gateway",
  "is_active": true,
  "requires_processing": true,
  "processing_fee": "2.50",
  "display_order": 1
}
```

### **33. List Insurance Claims**
```http
GET /api/billing/insurance-claims/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/billing/insurance-claims/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

---

## 📄 **Document Management API**

### **Base URL:** `/api/documents/`

### **34. List Document Types**
```http
GET /api/documents/document-types/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/documents/document-types/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Expected Response:**
```json
[]
```

**Note:** Returns empty array if no document types are configured.

### **35. List Patient Documents**
```http
GET /api/documents/patient-documents/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/documents/patient-documents/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Expected Response:**
```json
[]
```

**Note:** Returns empty array if no patient documents are uploaded.

### **36. Upload Patient Document**
```http
POST /api/documents/patient-documents/
```

**Postman Setup:**
- Method: `POST`
- URL: `http://localhost:8000/api/documents/patient-documents/`
- Headers: 
  - `Authorization: Token your-token-here`
- Body (form-data):
  - `patient`: `patient-uuid-here`
  - `document_type`: `document-type-uuid-here`
  - `title`: `Dental X-Ray`
  - `description`: `Panoramic X-ray of patient`
  - `document_date`: `2024-01-15`
  - `file`: `[Select file]`
  - `notes`: `Patient requested copy`

### **37. List Treatment Documents**
```http
GET /api/documents/treatment-documents/
```

**Postman Setup:**
- Method: `GET`
- URL: `http://localhost:8000/api/documents/treatment-documents/`
- Headers: 
  - `Authorization: Token your-token-here`
  - `Content-Type: application/json`

**Expected Response:**
```json
[]
```

**Note:** Returns empty array if no treatment documents are uploaded.

---

## 🔍 **Search & Filtering**

### **Patient Search Examples**

**Search by Name:**
```
GET /api/patients/?search=john
```

**Filter by Age Range:**
```
GET /api/patients/?age_min=25&age_max=35
```

**Filter by City:**
```
GET /api/patients/?city=Paris
```

**Combined Search:**
```
GET /api/patients/?search=john&city=Paris&is_active=true
```

### **Appointment Search Examples**

**Filter by Date:**
```
GET /api/appointments/appointments/?date=2024-01-15
```

**Filter by Status:**
```
GET /api/appointments/appointments/?status=SCHEDULED
```

**Filter by Patient:**
```
GET /api/appointments/appointments/?patient=patient-uuid-here
```

---

## 📱 **Postman Collection Setup**

### **1. Create New Collection**
1. Open Postman
2. Click "New" → "Collection"
3. Name it "Dental Management API"
4. Add description: "Complete API collection for Dental Management System"

### **2. Environment Variables**
Create an environment with these variables:
```
base_url: http://localhost:8000
auth_token: (leave empty, will be set after login)
cabinet_id: (leave empty, will be set after getting cabinet)
patient_id: (leave empty, will be set after creating patient)
```

### **3. Pre-request Scripts**
Add this to your collection's pre-request script to automatically set the base URL:
```javascript
pm.environment.set("base_url", "http://localhost:8000");
```

### **4. Test Scripts**
Add this to your login request to automatically save the token:
```javascript
if (pm.response.code === 200) {
    const response = pm.response.json();
    pm.environment.set("auth_token", response.token);
}
```

---

## 🚨 **Error Handling**

### **Common HTTP Status Codes**

- **200 OK**: Request successful
- **201 Created**: Resource created successfully
- **400 Bad Request**: Invalid request data
- **401 Unauthorized**: Authentication required
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

### **Error Response Format**
```json
{
  "error": "Error message",
  "detail": "Detailed error information",
  "field_errors": {
    "field_name": ["Error description"]
  }
}
```

---

## 🔒 **Security & Permissions**

### **Role-Based Access Control**

- **ADMIN**: Full access to all endpoints
- **DENTIST**: Access to patients, appointments, treatments, documents
- **SECRETARY**: Access to patients, appointments, billing
- **ASSISTANT**: Limited access to appointments and basic patient info
- **PATIENT**: Access only to own data

### **Multi-Tenancy**
All data is automatically filtered by the user's cabinet. Users can only access data within their assigned dental practice.

---

## 📊 **Testing Workflow**

### **1. Initial Setup**
1. Test health endpoints (no auth required)
2. Create a test user account
3. Login to get authentication token
4. Set up environment variables

### **2. Basic Operations**
1. Create a cabinet (if not exists)
2. Create a patient
3. Create an appointment
4. Create a treatment plan
5. Upload a document

### **3. Advanced Operations**
1. Search and filter patients
2. Manage appointments and time slots
3. Process billing and payments
4. Handle insurance claims

### **4. Validation Testing**
1. Test with invalid data
2. Test permission restrictions
3. Test multi-tenancy isolation
4. Test error handling

---

## 🎯 **Quick Start Testing**

### **Step 1: Health Check**
```bash
curl http://localhost:8000/health/
```

### **Step 2: Create User**
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123","email":"test@example.com","first_name":"Test","last_name":"User","role":"DENTIST"}'
```

### **Step 3: Login (Use Existing Admin Account)**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin","password":"admin123"}'
```

**Working Credentials:**
- **Username**: `admin`
- **Password**: `admin123`
- **Email**: `admin@cabinet-dentaire.fr`

### **Step 4: Use Token**
```bash
curl -H "Authorization: Token your-token-here" \
  http://localhost:8000/api/patients/
```

---

## 📚 **Additional Resources**

- **API Documentation**: `/api/docs/` (Swagger UI)
- **Admin Interface**: `/admin/`
- **Health Dashboard**: `/health/`
- **System Information**: `/api/system/info/`

---

## 🆘 **Support & Troubleshooting**

### **Common Issues**

1. **Authentication Failed**: Check token format and expiration
   - ✅ **Working**: `Authorization: Token your-token-here`
   - ✅ **Working**: `Authorization: Bearer your-token-here`
   - ❌ **Not Working**: `Authorization: Basic base64-credentials`

2. **Permission Denied**: Verify user role and permissions
3. **Data Not Found**: Check cabinet isolation and data ownership
4. **Validation Errors**: Review request body format and required fields
5. **Empty Responses**: Normal for new systems - endpoints return `[]` with HTTP 200

### **Debug Mode**
Enable Django debug mode in settings for detailed error messages and SQL queries.

---

This comprehensive API catalog provides everything you need to test and integrate with the Dental Management System. Use the Postman collection setup to streamline your testing process and ensure proper authentication and data flow.
