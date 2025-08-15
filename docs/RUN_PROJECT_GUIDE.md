# 🚀 **Complete Project Setup & API Testing Guide**
## Multi-Tenant Dental Practice Management System

### 📋 **Table of Contents**
1. [Prerequisites](#prerequisites)
2. [Database Setup](#database-setup)
3. [Django Configuration](#django-configuration)
4. [Running the Project](#running-the-project)
5. [API Testing](#api-testing)
6. [Complete Workflow Testing](#complete-workflow-testing)
7. [Troubleshooting](#troubleshooting)
8. [Monitoring & Debugging](#monitoring--debugging)

---

## 🔧 **Prerequisites**

### **Required Software**
- ✅ PostgreSQL 12+ installed and running
- ✅ Python 3.8+ installed
- ✅ Virtual environment activated
- ✅ Git repository cloned

### **Check Prerequisites**
```bash
# Check PostgreSQL
sudo systemctl status postgresql

# Check Python version
python --version

# Check if virtual environment is active
which python
# Should show: /Users/imane/Documents/ISGA_PR_TUTO/venv/bin/python
```

---

## 🗄️ **Database Setup**

### **Step 1: Deploy Database Schema**
```bash
# Run the automated database deployment script
sudo -u postgres ./deploy_database.sh
```

**What this does:**
- ✅ Creates `dental_management` database
- ✅ Deploys complete schema with 25+ tables
- ✅ Sets up all necessary indexes and constraints
- ✅ Verifies deployment success

### **Step 2: Verify Database Creation**
```bash
# Check if database exists
sudo -u postgres psql -l | grep dental_management

# Connect to database and check tables
sudo -u postgres psql -d dental_management -c "\dt"
```

---

## ⚙️ **Django Configuration**

### **Step 1: Environment Configuration**
```bash
# Copy environment template
cp env.example .env

# Edit environment file
nano .env
```

**Update `.env` file with:**
```ini
# Django Settings
SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DB_NAME=dental_management
DB_USER=postgres
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=5432

# Encryption Key (will be auto-generated if not provided)
ENCRYPTION_KEY=

# Email Settings (for notifications)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# SMS Settings (for reminders)
SMS_API_KEY=your-sms-api-key
SMS_API_SECRET=your-sms-api-secret

# Payment Gateway Settings
PAYMENT_API_KEY=your-payment-api-key
PAYMENT_SECRET_KEY=your-payment-secret-key
```

### **Step 2: Install Dependencies**
```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Install all required packages
pip install -r requirements.txt

# Verify installation
pip list | grep -E "(Django|djangorestframework|psycopg2)"
```

### **Step 3: Run Django Migrations**
```bash
# Create Django tables
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Verify migrations
python manage.py showmigrations
```

### **Step 4: Create Superuser**
```bash
# Create admin user
python manage.py createsuperuser

# Example:
# Username: admin
# Email: admin@dentalapp.com
# Password: securepass123
```

---

## 🏃‍♂️ **Running the Project**

### **Step 1: Start Development Server**
```bash
# Start Django server
python manage.py runserver

# Or use specific port
python manage.py runserver 8000
```

### **Step 2: Verify Server is Running**
```bash
# Check if server is accessible
curl http://localhost:8000/health/

# Expected response:
# {"status": "healthy", "timestamp": "2024-01-15T10:30:00Z"}
```

### **Step 3: Access Web Interfaces**
- **Main API**: http://localhost:8000/api/
- **Admin Interface**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/docs/
- **Health Check**: http://localhost:8000/health/

---

## 🧪 **API Testing**

### **Method 1: Using API Documentation (Recommended)**
1. Open browser: http://localhost:8000/api/docs/
2. Click on any endpoint
3. Click "Try it out"
4. Fill in parameters
5. Click "Execute"

### **Method 2: Using curl Commands**

#### **Health Check**
```bash
curl http://localhost:8000/health/
```

#### **Create Cabinet (Dental Practice)**
```bash
curl -X POST http://localhost:8000/api/cabinets/ \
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

#### **User Registration**
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "dentist1",
    "email": "dentist@cabinet.fr",
    "password": "securepass123",
    "password_confirm": "securepass123",
    "first_name": "Dr. Jean",
    "last_name": "Dupont",
    "role": "DENTIST",
    "phone_number": "+33123456789",
    "date_of_birth": "1980-05-15",
    "gender": "M",
    "license_number": "DENT123456",
    "specialties": ["Implantologie", "Orthodontie"],
    "education": "Faculté de Chirurgie Dentaire de Paris",
    "experience_years": 15
  }'
```

#### **User Login**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "dentist1",
    "password": "securepass123"
  }'
```

**Save the token from the response for authenticated requests!**

#### **Create Patient (with authentication)**
```bash
# Replace YOUR_TOKEN with the actual token from login
curl -X POST http://localhost:8000/api/patients/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "first_name": "Marie",
    "last_name": "Martin",
    "date_of_birth": "1990-08-20",
    "gender": "F",
    "phone_number": "+33123456789",
    "email": "marie.martin@email.com",
    "address": "456 Avenue des Champs",
    "city": "Paris",
    "postal_code": "75008",
    "country": "France",
    "blood_type": "A+",
    "allergies": ["Latex", "Penicillin"],
    "medical_conditions": ["Hypertension"],
    "current_medications": ["Amlodipine"],
    "dental_insurance_provider": "CPAM",
    "insurance_policy_number": "INS123456",
    "preferred_language": "fr"
  }'
```

#### **Create Appointment**
```bash
curl -X POST http://localhost:8000/api/appointments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "patient_id": "PATIENT_UUID_HERE",
    "dentist_id": "DENTIST_UUID_HERE",
    "appointment_date": "2024-01-20",
    "start_time": "14:00:00",
    "end_time": "15:00:00",
    "duration_minutes": 60,
    "appointment_type": "CONSULTATION",
    "priority": 2,
    "reason": "Contrôle annuel",
    "notes": "Patient demande un contrôle complet"
  }'
```

### **Method 3: Using Postman/Insomnia**
1. Import API endpoints
2. Set base URL: `http://localhost:8000/api/`
3. Set Authorization header: `Token YOUR_TOKEN`
4. Test each endpoint

---

## 🔄 **Complete Workflow Testing**

### **Test Scenario: Complete Patient Journey**

#### **1. Create Cabinet**
```bash
curl -X POST http://localhost:8000/api/cabinets/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Cabinet",
    "address": "Test Address",
    "city": "Test City"
  }'
```

#### **2. Register Dentist**
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testdentist",
    "email": "dentist@test.com",
    "password": "test123",
    "password_confirm": "test123",
    "first_name": "Test",
    "last_name": "Dentist",
    "role": "DENTIST"
  }'
```

#### **3. Login and Get Token**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testdentist",
    "password": "test123"
  }'
```

#### **4. Create Patient**
```bash
curl -X POST http://localhost:8000/api/patients/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "first_name": "Test",
    "last_name": "Patient",
    "date_of_birth": "1985-01-01",
    "gender": "M",
    "phone_number": "+33123456789"
  }'
```

#### **5. Create Treatment Plan**
```bash
curl -X POST http://localhost:8000/api/treatments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "patient_id": "PATIENT_UUID",
    "title": "Traitement carie",
    "description": "Traitement d\'une carie sur la molaire 36",
    "diagnosis": "Carie profonde molaire 36",
    "priority": 1
  }'
```

#### **6. Create Appointment**
```bash
curl -X POST http://localhost:8000/api/appointments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token YOUR_TOKEN" \
  -d '{
    "patient_id": "PATIENT_UUID",
    "dentist_id": "DENTIST_UUID",
    "appointment_date": "2024-01-25",
    "start_time": "10:00:00",
    "end_time": "11:00:00",
    "duration_minutes": 60,
    "appointment_type": "TREATMENT",
    "reason": "Traitement carie molaire 36"
  }'
```

---

## 🔍 **API Endpoints Reference**

### **Core Endpoints**
- `GET /health/` - System health check
- `GET /api/docs/` - Interactive API documentation

### **Cabinet Management**
- `GET /api/cabinets/` - List all cabinets
- `POST /api/cabinets/` - Create new cabinet
- `GET /api/cabinets/{id}/` - Get cabinet details
- `PUT /api/cabinets/{id}/` - Update cabinet
- `DELETE /api/cabinets/{id}/` - Delete cabinet

### **Authentication**
- `POST /api/auth/signup/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/users/me/` - Current user info

### **Patient Management**
- `GET /api/patients/` - List patients
- `POST /api/patients/` - Create patient
- `GET /api/patients/{id}/` - Get patient details
- `PUT /api/patients/{id}/` - Update patient
- `DELETE /api/patients/{id}/` - Delete patient
- `GET /api/patients/search/` - Search patients

### **Appointments**
- `GET /api/appointments/` - List appointments
- `POST /api/appointments/` - Create appointment
- `GET /api/appointments/{id}/` - Get appointment details
- `PUT /api/appointments/{id}/` - Update appointment
- `DELETE /api/appointments/{id}/` - Cancel appointment

### **Treatments**
- `GET /api/treatments/` - List treatment plans
- `POST /api/treatments/` - Create treatment plan
- `GET /api/treatments/{id}/` - Get treatment details
- `PUT /api/treatments/{id}/` - Update treatment
- `DELETE /api/treatments/{id}/` - Delete treatment

### **Billing**
- `GET /api/billing/invoices/` - List invoices
- `POST /api/billing/invoices/` - Create invoice
- `GET /api/billing/payments/` - List payments
- `POST /api/billing/payments/` - Record payment

### **Documents**
- `GET /api/documents/` - List documents
- `POST /api/documents/` - Upload document
- `GET /api/documents/{id}/` - Get document
- `DELETE /api/documents/{id}/` - Delete document

---

## 🚨 **Troubleshooting**

### **Common Issues & Solutions**

#### **1. Database Connection Error**
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check if database exists
sudo -u postgres psql -l | grep dental_management

# Check database connection
python manage.py dbshell
```

#### **2. Migration Errors**
```bash
# Reset migrations if needed
python manage.py migrate --fake-initial
python manage.py migrate

# Or start fresh
python manage.py migrate --run-syncdb
```

#### **3. Port Already in Use**
```bash
# Check what's using port 8000
lsof -i :8000

# Kill process or use different port
python manage.py runserver 8001
```

#### **4. Permission Errors**
```bash
# Check file permissions
ls -la deploy_database.sh

# Make script executable
chmod +x deploy_database.sh

# Check PostgreSQL user permissions
sudo -u postgres whoami
```

#### **5. Import Errors**
```bash
# Check virtual environment
which python
pip list

# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

---

## 📊 **Monitoring & Debugging**

### **Check Django Logs**
```bash
# View logs in real-time
tail -f logs/django.log

# Check for errors
grep -i error logs/django.log
```

### **Check Database**
```bash
# Connect to database
python manage.py dbshell

# List all tables
\dt

# Check specific table
SELECT * FROM cabinet LIMIT 5;

# Check table structure
\d cabinet

# Exit database shell
\q
```

### **Check Admin Interface**
1. Go to http://localhost:8000/admin/
2. Login with superuser credentials
3. Browse all models and data
4. Check for any error messages

### **API Response Debugging**
```bash
# Test with verbose output
curl -v http://localhost:8000/health/

# Check response headers
curl -I http://localhost:8000/api/cabinets/

# Test with different content types
curl -X POST http://localhost:8000/api/cabinets/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Test"}' \
  -v
```

---

## 🎯 **Quick Test Commands**

### **Basic Health Check**
```bash
curl http://localhost:8000/health/
```

### **Create Test Cabinet**
```bash
curl -X POST http://localhost:8000/api/cabinets/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Cabinet", "city": "Test City"}'
```

### **Register Test User**
```bash
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "email": "test@test.com", "password": "test123", "password_confirm": "test123", "first_name": "Test", "last_name": "User", "role": "DENTIST"}'
```

### **Login Test User**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "test123"}'
```

---

## 📋 **Testing Checklist**

### **Pre-flight Checks**
- [ ] PostgreSQL running
- [ ] Database created successfully
- [ ] Django dependencies installed
- [ ] Migrations completed
- [ ] Superuser created
- [ ] Server running on port 8000

### **API Testing**
- [ ] Health endpoint accessible
- [ ] Cabinet creation works
- [ ] User registration works
- [ ] User login works
- [ ] Patient creation works
- [ ] Appointment creation works
- [ ] Treatment plan creation works

### **Admin Interface**
- [ ] Admin login works
- [ ] All models visible
- [ ] Data creation through admin works
- [ ] No error messages

---

## 🚀 **Next Steps After Testing**

1. **Create Real Data**: Add actual dental practices, users, and patients
2. **Configure Notifications**: Set up email/SMS for reminders
3. **Set Up File Storage**: Configure document upload storage
4. **Production Deployment**: Move to production server
5. **Monitoring Setup**: Add logging and monitoring tools
6. **Backup Strategy**: Implement database backup procedures

---

## 📞 **Support Resources**

### **Documentation Files**
- `README.md` - Project overview
- `DATABASE_SCHEMA_DOCUMENTATION.md` - Database details
- `PROJECT_STRUCTURE.md` - Code structure
- `RUN_PROJECT_GUIDE.md` - This guide

### **Useful Commands**
```bash
# Check project status
python manage.py check

# Collect static files
python manage.py collectstatic

# Create database backup
pg_dump -U postgres -d dental_management > backup.sql

# Restore database
psql -U postgres -d dental_management < backup.sql
```

---

## 🎉 **Success Indicators**

You'll know everything is working when:
- ✅ Health endpoint returns `{"status": "healthy"}`
- ✅ Admin interface loads without errors
- ✅ API documentation is accessible
- ✅ You can create cabinets, users, and patients
- ✅ All CRUD operations work properly
- ✅ No error messages in logs

---

**Happy Testing! 🚀**

*This guide covers all aspects of setting up and testing your dental practice management system. Follow the steps sequentially for best results.*
