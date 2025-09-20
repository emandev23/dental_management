# 🚀 Dental Management System - API Catalog

## 📋 **Overview**
This document provides a complete catalog of all available API endpoints for the Dental Management System. The API follows RESTful principles and uses Django REST Framework (DRF) with automatic endpoint generation.

---

## 🔐 **Authentication & Authorization**

### **Token Authentication**
All API endpoints require authentication using DRF Token Authentication.

**Headers Required:**
```http
Authorization: Token your_token_here
Content-Type: application/json
```

---

## 📊 **Health & System Endpoints**

### **Health Check**
```http
GET /health/
```
**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "service": "dental-management-api"
}
```

### **Database Health Check**
```http
GET /health/db/
```
**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

---

## 🏥 **Cabinet Management API**

### **Base URL:** `/api/cabinets/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/cabinets/` | List all cabinets | ✅ |
| `POST` | `/api/cabinets/` | Create new cabinet | ✅ |
| `GET` | `/api/cabinets/{id}/` | Get cabinet details | ✅ |
| `PUT` | `/api/cabinets/{id}/` | Update cabinet | ✅ |
| `DELETE` | `/api/cabinets/{id}/` | Delete cabinet | ✅ |

**Create Cabinet Example:**
```bash
curl -X POST http://localhost:8000/api/cabinets/ \
  -H "Authorization: Token your_token_here" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Cabinet Dentaire Paris",
    "address": "123 Rue de la Paix",
    "city": "Paris",
    "postal_code": "75001",
    "country": "France",
    "phone": "+33123456789",
    "email": "contact@cabinet-dentaire.fr",
    "specialties": ["Implantologie", "Orthodontie", "Chirurgie"],
    "business_hours": {
      "monday": {"start": "09:00", "end": "17:00"},
      "tuesday": {"start": "09:00", "end": "17:00"},
      "wednesday": {"start": "09:00", "end": "17:00"},
      "thursday": {"start": "09:00", "end": "17:00"},
      "friday": {"start": "09:00", "end": "17:00"}
    },
    "timezone": "Europe/Paris",
    "currency": "EUR"
  }'
```

---

## 👥 **User Authentication API**

### **Base URL:** `/api/auth/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/api/auth/signup/` | User registration | ❌ |
| `POST` | `/api/auth/login/` | User login | ❌ |
| `POST` | `/api/auth/logout/` | User logout | ✅ |
| `POST` | `/api/auth/refresh/` | Refresh token | ✅ |
| `GET` | `/api/auth/users/` | List users | ✅ |
| `GET` | `/api/auth/users/{id}/` | Get user details | ✅ |
| `PUT` | `/api/auth/users/{id}/` | Update user | ✅ |
| `DELETE` | `/api/auth/users/{id}/` | Delete user | ✅ |
| `GET` | `/api/auth/users/me/` | Get current user | ✅ |

**User Registration Example:**
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "dentist1",
    "email": "dentist@cabinet.fr",
    "password": "12345678",
    "password_confirm":"12345678",
    "first_name": "Dr. Jean",
    "last_name": "Dupont",
    "role": "DENTIST",
    "phone_number": "+33123456789",
    "cabinet": "1"
  }'
```

**User Login Example:**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "dentist1",
    "password": "securepassword123"
  }'
```

**Response:**
```json
{
  "token": "your_auth_token_here",
  "user": {
    "id": "user-uuid",
    "username": "dentist1",
    "email": "dentist@cabinet.fr",
    "role": "DENTIST"
  }
}
```

---

## 👨‍⚕️ **Patient Management API**

### **Base URL:** `/api/patients/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/patients/` | List patients | ✅ |
| `POST` | `/api/patients/` | Create patient | ✅ |
| `GET` | `/api/patients/{id}/` | Get patient details | ✅ |
| `PUT` | `/api/patients/{id}/` | Update patient | ✅ |
| `DELETE` | `/api/patients/{id}/` | Delete patient | ✅ |

**Create Patient Example:**
```bash
curl -X POST http://localhost:8000/api/patients/ \
  -H "Authorization: Token your_token_here" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Marie",
    "last_name": "Martin",
    "date_of_birth": "1985-03-15",
    "gender": "F",
    "phone_number": "+33123456789",
    "email": "marie.martin@email.com",
    "address": "456 Avenue des Champs",
    "city": "Paris",
    "postal_code": "75008",
    "country": "France",
    "emergency_contact": {
      "name": "Pierre Martin",
      "relationship": "Spouse",
      "phone": "+33987654321"
    },
    "medical_history": {
      "allergies": ["Penicillin"],
      "chronic_conditions": ["Hypertension"],
      "current_medications": ["Amlodipine"]
    },
    "insurance_provider": "Mutuelle Générale",
    "insurance_number": "MG123456789"
  }'
```

---

## 📅 **Appointment Management API**

### **Base URL:** `/api/appointments/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/appointments/appointments/` | List appointments | ✅ |
| `POST` | `/api/appointments/appointments/` | Create appointment | ✅ |
| `GET` | `/api/appointments/appointments/{id}/` | Get appointment details | ✅ |
| `PUT` | `/api/appointments/appointments/{id}/` | Update appointment | ✅ |
| `DELETE` | `/api/appointments/appointments/{id}/` | Delete appointment | ✅ |

**Time Slots:**
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/appointments/time-slots/` | List time slots | ✅ |
| `POST` | `/api/appointments/time-slots/` | Create time slot | ✅ |
| `GET` | `/api/appointments/time-slots/{id}/` | Get time slot details | ✅ |
| `PUT` | `/api/appointments/time-slots/{id}/` | Update time slot | ✅ |
| `DELETE` | `/api/appointments/time-slots/{id}/` | Delete time slot | ✅ |

**Create Appointment Example:**
```bash
curl -X POST http://localhost:8000/api/appointments/appointments/ \
  -H "Authorization: Token your_token_here" \
  -H "Content-Type: application/json" \
  -d '{
    "patient": "patient-uuid-here",
    "dentist": "dentist-uuid-here",
    "appointment_date": "2024-01-15",
    "start_time": "14:00:00",
    "end_time": "15:00:00",
    "appointment_type": "ROUTINE_CHECKUP",
    "notes": "Regular dental checkup",
    "priority": "NORMAL",
    "urgency_level": "LOW"
  }'
```

---

## 🦷 **Treatment Management API**

### **Base URL:** `/api/treatments/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/treatments/treatment-plans/` | List treatment plans | ✅ |
| `POST` | `/api/treatments/treatment-plans/` | Create treatment plan | ✅ |
| `GET` | `/api/treatments/treatment-plans/{id}/` | Get treatment plan details | ✅ |
| `PUT` | `/api/treatments/treatment-plans/{id}/` | Update treatment plan | ✅ |
| `DELETE` | `/api/treatments/treatment-plans/{id}/` | Delete treatment plan | ✅ |

**Enhanced Treatment Plans Response:**
The treatment plans API now includes essential patient and dentist information:

```json
[
  {
    "id": "plan-uuid-here",
    "patient": "patient-uuid-here",
    "dentist": "dentist-uuid-here",
    "title": "Comprehensive Dental Treatment",
    "description": "Complete dental restoration including crowns and fillings",
    "diagnosis": "Multiple cavities and worn crowns",
    "status": "PROPOSED",
    "priority": "HIGH",
    "created_date": "2024-01-15",
    "proposed_start_date": "2024-02-01",
    "estimated_completion_date": "2024-06-01",
    "estimated_total_cost": "2500.00",
    "insurance_coverage": "80.00",
    "patient_responsibility": "500.00",
    "notes": "Patient prefers to complete treatment in phases",
    "patient_details": {
      "id": "patient-uuid-here",
      "patient_number": "P000001",
      "first_name": "John",
      "last_name": "Doe",
      "full_name": "John Doe",
      "phone_number": "+33123456789",
      "email": "john.doe@email.com"
    },
    "dentist_details": {
      "id": "dentist-uuid-here",
      "username": "dr.smith",
      "first_name": "Dr. Jane",
      "last_name": "Smith",
      "full_name": "Dr. Jane Smith",
      "phone_number": "+33987654321",
      "email": "dr.smith@cabinet.fr",
      "role": "DENTIST"
    }
  }
]
```

**Treatment Procedures:**
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/treatments/procedures/` | List procedures | ✅ |
| `POST` | `/api/treatments/procedures/` | Create procedure | ✅ |
| `GET` | `/api/treatments/procedures/{id}/` | Get procedure details | ✅ |
| `PUT` | `/api/treatments/procedures/{id}/` | Update procedure | ✅ |
| `DELETE` | `/api/treatments/procedures/{id}/` | Delete procedure | ✅ |

**Create Treatment Plan Example:**
```bash
curl -X POST http://localhost:8000/api/treatments/treatment-plans/ \
  -H "Authorization: Token your_token_here" \
  -H "Content-Type: application/json" \
  -d '{
    "patient": "patient-uuid-here",
    "dentist": "dentist-uuid-here",
    "diagnosis": "Cavity in tooth #14",
    "treatment_goals": "Remove decay and restore tooth",
    "estimated_cost": 150.00,
    "priority": "MEDIUM",
    "status": "PLANNED",
    "notes": "Patient prefers composite filling"
  }'
```

---

## 💰 **Billing & Payment API**

### **Base URL:** `/api/billing/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/billing/invoices/` | List invoices | ✅ |
| `POST` | `/api/billing/invoices/` | Create invoice | ✅ |
| `GET` | `/api/billing/invoices/{id}/` | Get invoice details | ✅ |
| `PUT` | `/api/billing/invoices/{id}/` | Update invoice | ✅ |
| `DELETE` | `/api/billing/invoices/{id}/` | Delete invoice | ✅ |
| `GET` | `/api/billing/invoices/export/csv/` | Export invoices to Excel (.xlsx) | ✅ |
| `GET` | `/api/billing/invoices/{id}/export/csv/` | Export single invoice to Excel (.xlsx) | ✅ |

**Invoice Excel Export (All Invoices):**
```http
GET /api/billing/invoices/export/csv/
```

**Query Parameters:**
- `patient`: Filter by patient ID
- `status`: Filter by invoice status (DRAFT, SENT, PAID, etc.)
- `start_date`: Filter invoices from date (YYYY-MM-DD)
- `end_date`: Filter invoices to date (YYYY-MM-DD)
- `treatment_plan`: Filter by treatment plan ID

**Example Usage:**
```bash
# Export all invoices
curl -H "Authorization: Token your_token" \
  http://localhost:8000/api/billing/invoices/export/csv/ \
  --output invoices.xlsx

# Export invoices for specific patient
curl -H "Authorization: Token your_token" \
  "http://localhost:8000/api/billing/invoices/export/csv/?patient=patient-uuid" \
  --output patient_invoices.xlsx

# Export invoices by date range and status
curl -H "Authorization: Token your_token" \
  "http://localhost:8000/api/billing/invoices/export/csv/?start_date=2025-01-01&end_date=2025-12-31&status=PAID" \
  --output paid_invoices_2025.xlsx
```

**Excel Features:**
- **File Format**: Excel (.xlsx) with proper MIME type
- **Styling**: Professional headers with blue background and white text
- **Auto-sizing**: Columns automatically adjust to content width
- **Data Types**: Proper formatting for numbers, dates, and text
- **Sheet Name**: "Invoices Export" for bulk, "Invoice {number}" for single

**Excel Columns (36 fields):**
1. Invoice ID, Invoice Number, Issue Date, Due Date, Payment Terms, Status
2. Patient ID, Patient Name, Patient Number, Patient Phone, Patient Email
3. Treatment Plan ID, Treatment Plan Title, Treatment Plan Status
4. Dentist ID, Dentist Name, Dentist Email
5. Subtotal, Tax Rate (%), Tax Amount, Discount Rate (%), Discount Amount, Total Amount
6. Insurance Provider, Insurance Policy Number, Insurance Coverage (%), Insurance Amount
7. Patient Responsibility, Total Paid, Balance Due
8. Sent Date, Paid Date, Notes, Internal Notes
9. Invoice Items Count, Payments Count

**Single Invoice Excel Export:**
```http
GET /api/billing/invoices/{id}/export/csv/
```

**Example Usage:**
```bash
# Export specific invoice by ID
curl -H "Authorization: Token your_token" \
  http://localhost:8000/api/billing/invoices/invoice-uuid-here/export/csv/ \
  --output invoice_000001.xlsx
```

**Features:**
- Exports only the specified invoice
- Includes all 36 fields (same as bulk export)
- Filename format: `invoice_{invoice_number}_{timestamp}.xlsx`
- Professional Excel formatting with styled headers
- Returns 404 if invoice not found
- Respects tenant isolation

**Payments:**
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/billing/payments/` | List payments | ✅ |
| `POST` | `/api/billing/payments/` | Create payment | ✅ |
| `GET` | `/api/billing/payments/{id}/` | Get payment details | ✅ |
| `PUT` | `/api/billing/payments/{id}/` | Update payment | ✅ |
| `DELETE` | `/api/billing/payments/{id}/` | Delete payment | ✅ |

**Create Invoice Example:**
```bash
curl -X POST http://localhost:8000/api/billing/invoices/ \
  -H "Authorization: Token your_token_here" \
  -H "Content-Type: application/json" \
  -d '{
    "patient": "patient-uuid-here",
    "treatment_plan": "treatment-plan-uuid-here",
    "invoice_date": "2024-01-15",
    "due_date": "2024-02-15",
    "total_amount": 150.00,
    "tax_amount": 30.00,
    "status": "PENDING",
    "notes": "Invoice for cavity treatment"
  }'
```

---

## 📄 **Document Management API**

### **Base URL:** `/api/documents/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/documents/patient-documents/` | List patient documents | ✅ |
| `POST` | `/api/documents/patient-documents/` | Upload patient document | ✅ |
| `GET` | `/api/documents/patient-documents/{id}/` | Get document details | ✅ |
| `PUT` | `/api/documents/patient-documents/{id}/` | Update document | ✅ |
| `DELETE` | `/api/documents/patient-documents/{id}/` | Delete document | ✅ |

**Treatment Documents:**
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/api/documents/treatment-documents/` | List treatment documents | ✅ |
| `POST` | `/api/documents/treatment-documents/` | Upload treatment document | ✅ |
| `GET` | `/api/documents/treatment-documents/{id}/` | Get document details | ✅ |
| `PUT` | `/api/documents/treatment-documents/{id}/` | Update document | ✅ |
| `DELETE` | `/api/documents/treatment-documents/{id}/` | Delete document | ✅ |

**Upload Document Example:**
```bash
curl -X POST http://localhost:8000/api/documents/patient-documents/ \
  -H "Authorization: Token your_token_here" \
  -F "patient=patient-uuid-here" \
  -F "document_type=document-type-uuid-here" \
  -F "file=@/path/to/radiograph.jpg" \
  -F "title=Radiograph of tooth #14" \
  -F "description=Pre-treatment radiograph showing cavity" \
  -F "access_level=PRIVATE"
```

---

## 🔍 **API Documentation**

### **Interactive API Documentation**
Visit: `http://localhost:8000/api/docs/`

This provides a Swagger-like interface where you can:
- Browse all available endpoints
- Test API calls directly in the browser
- See request/response schemas
- Generate client code

---

## 🧪 **Testing the API**

### **1. Using curl (Command Line)**

**Health Check:**
```bash
curl http://localhost:8000/health/
```

**Create Cabinet (with authentication):**
```bash
# First, get a token by logging in
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' | \
  jq -r '.token')

# Use the token to create a cabinet
curl -X POST http://localhost:8000/api/cabinets/ \
  -H "Authorization: Token $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Cabinet", "address": "Test Address"}'
```

### **2. Using Postman/Insomnia**

1. **Import the collection** (see below)
2. **Set base URL**: `http://localhost:8000`
3. **Set Authorization**: Type: `Bearer Token`, Token: `your_token_here`
4. **Test endpoints** by sending requests

### **3. Using Python Requests**

```python
import requests

# Base URL
BASE_URL = "http://localhost:8000"

# Login to get token
login_data = {
    "username": "admin",
    "password": "admin123"
}

response = requests.post(f"{BASE_URL}/api/auth/login/", json=login_data)
token = response.json()["token"]

# Set headers for authenticated requests
headers = {
    "Authorization": f"Token {token}",
    "Content-Type": "application/json"
}

# Test health endpoint
health_response = requests.get(f"{BASE_URL}/health/")
print("Health:", health_response.json())

# Create a cabinet
cabinet_data = {
    "name": "Test Cabinet",
    "address": "Test Address",
    "city": "Test City"
}

cabinet_response = requests.post(
    f"{BASE_URL}/api/cabinets/", 
    json=cabinet_data, 
    headers=headers
)
print("Cabinet created:", cabinet_response.json())
```

---

## 📱 **Complete Testing Workflow**

### **Step 1: Health Check**
```bash
curl http://localhost:8000/health/
```

### **Step 2: Create Cabinet**
```bash
curl -X POST http://localhost:8000/api/cabinets/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Cabinet", "address": "Test Address"}'
```

### **Step 3: Create User**
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "first_name": "Test",
    "last_name": "User",
    "role": "DENTIST"
  }'
```

### **Step 4: Login & Get Token**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

### **Step 5: Test Authenticated Endpoints**
```bash
# Use the token from step 4
TOKEN="your_token_here"

# Create patient
curl -X POST http://localhost:8000/api/patients/ \
  -H "Authorization: Token $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+1234567890"
  }'
```

---

## 🚨 **Common Issues & Solutions**

### **1. Authentication Errors**
- **Error**: `401 Unauthorized`
- **Solution**: Include valid `Authorization: Token your_token` header

### **2. CORS Issues**
- **Error**: CORS policy blocking requests
- **Solution**: CORS is configured for development. For production, update `CORS_ALLOWED_ORIGINS` in settings

### **3. Validation Errors**
- **Error**: `400 Bad Request`
- **Solution**: Check required fields and data format in request body

### **4. Permission Errors**
- **Error**: `403 Forbidden`
- **Solution**: Ensure user has required role/permissions for the endpoint

---

## 📚 **Additional Resources**

- **Django REST Framework Docs**: https://www.django-rest-framework.org/
- **DRF ViewSets**: https://www.django-rest-framework.org/api-guide/viewsets/
- **DRF Routers**: https://www.django-rest-framework.org/api-guide/routers/
- **DRF Authentication**: https://www.django-rest-framework.org/api-guide/authentication/

---

## 🎯 **Next Steps**

1. **Test all endpoints** using the examples above
2. **Create sample data** through the API
3. **Integrate with your frontend** application
4. **Customize permissions** based on your business rules
5. **Add additional endpoints** as needed

---

**Happy API Testing! 🚀**
