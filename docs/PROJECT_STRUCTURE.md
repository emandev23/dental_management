# Project Structure Overview

## 🏗️ Django Dental Management System Architecture

```
dental_management/
├── 📁 dental_management/          # Main project configuration
│   ├── __init__.py
│   ├── settings.py                # Django settings and configuration
│   ├── urls.py                    # Main URL routing
│   ├── wsgi.py                    # WSGI application entry point
│   └── asgi.py                    # ASGI application entry point
│
├── 📁 core/                       # Core functionality and multi-tenancy
│   ├── __init__.py
│   ├── models.py                  # Cabinet, TenantModel, AuditLog, SystemSettings
│   ├── views.py                   # Health checks, cabinet management
│   ├── serializers.py             # Cabinet and system settings serializers
│   ├── admin.py                   # Admin interface configuration
│   ├── middleware.py              # Tenant isolation middleware
│   └── urls.py                    # Core API endpoints
│
├── 📁 authentication/             # User management and authentication
│   ├── __init__.py
│   ├── models.py                  # User, UserProfile, UserSession
│   ├── views.py                   # Auth views (login, signup, etc.)
│   ├── serializers.py             # User and profile serializers
│   ├── admin.py                   # User admin configuration
│   ├── permissions.py             # Custom permission classes
│   └── urls.py                    # Authentication endpoints
│
├── 📁 patients/                   # Patient management system
│   ├── __init__.py
│   ├── models.py                  # Patient, MedicalHistory, Insurance, Consent
│   ├── views.py                   # Patient CRUD operations
│   ├── serializers.py             # Patient data serializers
│   ├── admin.py                   # Patient admin configuration
│   └── urls.py                    # Patient API endpoints
│
├── 📁 appointments/               # Appointment scheduling system
│   ├── __init__.py
│   ├── models.py                  # TimeSlot, Appointment, Reminders, WaitingList
│   ├── views.py                   # Appointment management views
│   ├── serializers.py             # Appointment serializers
│   ├── admin.py                   # Appointment admin configuration
│   └── urls.py                    # Appointment API endpoints
│
├── 📁 treatments/                 # Treatment and procedure management
│   ├── __init__.py
│   ├── models.py                  # CCAM codes, TreatmentPlan, Procedures, Sessions
│   ├── views.py                   # Treatment management views
│   ├── serializers.py             # Treatment serializers
│   ├── admin.py                   # Treatment admin configuration
│   └── urls.py                    # Treatment API endpoints
│
├── 📁 billing/                    # Financial and payment management
│   ├── __init__.py
│   ├── models.py                  # Invoice, Payment, InsuranceClaim
│   ├── views.py                   # Billing management views
│   ├── serializers.py             # Billing serializers
│   ├── admin.py                   # Billing admin configuration
│   └── urls.py                    # Billing API endpoints
│
├── 📁 documents/                  # Document management system
│   ├── __init__.py
│   ├── models.py                  # Document types, Patient docs, Treatment docs
│   ├── views.py                   # Document management views
│   ├── serializers.py             # Document serializers
│   ├── admin.py                   # Document admin configuration
│   └── urls.py                    # Document API endpoints
│
├── 📁 static/                     # Static files (CSS, JS, images)
├── 📁 media/                      # User-uploaded files
├── 📁 logs/                       # Application logs
├── 📁 venv/                       # Virtual environment (not in repo)
│
├── 📄 requirements.txt            # Python dependencies
├── 📄 env.example                 # Environment configuration template
├── 📄 README.md                   # Comprehensive documentation
├── 📄 PROJECT_STRUCTURE.md        # This file
├── 📄 setup.py                    # Automated setup script
├── 📄 test_system.py              # System verification tests
└── 📄 manage.py                   # Django management script
```

## 🔧 Key Components

### 1. **Core Module** (`core/`)
- **Multi-tenancy**: Cabinet isolation and tenant management
- **Middleware**: Request routing and tenant identification
- **Health checks**: System monitoring and status endpoints
- **Audit logging**: Complete audit trail for compliance

### 2. **Authentication Module** (`authentication/`)
- **User management**: Role-based user system (Dentist, Secretary, Assistant, Patient, Admin)
- **Security**: Token-based authentication, session management, permissions
- **Profiles**: Extended user information and preferences

### 3. **Patient Management** (`patients/`)
- **Patient records**: Complete patient information and medical history
- **Insurance**: Insurance policy management and validation
- **Consent**: Patient consent tracking and management
- **Search**: Advanced patient search and filtering

### 4. **Appointment System** (`appointments/`)
- **Scheduling**: Flexible appointment booking and time slot management
- **Reminders**: Automated SMS/email reminder system
- **Waiting lists**: Patient waiting list management
- **Rescheduling**: Appointment modification and cancellation handling

### 5. **Treatment Management** (`treatments/`)
- **Treatment plans**: Comprehensive treatment planning and tracking
- **CCAM codes**: French dental procedure code integration
- **Procedures**: Individual procedure management and progress tracking
- **Prescriptions**: Medication prescription and tracking

### 6. **Billing System** (`billing/`)
- **Invoicing**: Automated invoice generation from treatments
- **Payments**: Multiple payment method support
- **Insurance claims**: Third-party payment and insurance integration
- **Financial reporting**: Billing analytics and reporting

### 7. **Document Management** (`documents/`)
- **File storage**: Secure document upload and storage
- **Document types**: Categorized document management
- **Access control**: Role-based document access permissions
- **Audit trail**: Complete document access logging

## 🌐 API Structure

### Base URL: `/api/`

#### Authentication Endpoints
- `POST /auth/signup/` - User registration
- `POST /auth/login/` - User authentication
- `POST /auth/logout/` - User logout
- `POST /auth/refresh/` - Token refresh

#### Core Endpoints
- `GET /cabinets/` - Cabinet management
- `GET /health/` - System health checks
- `GET /system/info/` - System information

#### Patient Endpoints
- `GET /patients/` - Patient management
- `GET /patients/search/` - Advanced patient search
- `GET /patients/{id}/medical-history/` - Medical records
- `GET /patients/{id}/insurance/` - Insurance information

#### Appointment Endpoints
- `GET /appointments/` - Appointment management
- `POST /appointments/` - Create appointments
- `PUT /appointments/{id}/` - Update appointments

#### Treatment Endpoints
- `GET /treatments/` - Treatment plan management
- `POST /treatments/` - Create treatment plans
- `GET /treatments/{id}/procedures/` - Procedure management

#### Billing Endpoints
- `GET /billing/invoices/` - Invoice management
- `GET /billing/payments/` - Payment tracking
- `GET /billing/claims/` - Insurance claims

#### Document Endpoints
- `GET /documents/` - Document management
- `POST /documents/` - Upload documents
- `GET /documents/{id}/` - Document access

## 🔒 Security Features

### Multi-Tenancy
- **Cabinet Isolation**: Complete data separation between practices
- **Schema Isolation**: Database-level tenant separation
- **Middleware Protection**: Request-level tenant validation

### Authentication & Authorization
- **Token-based Auth**: Secure API authentication
- **Role-based Access**: Granular permission system
- **Session Management**: Secure session handling with timeouts

### Data Protection
- **Encryption**: Sensitive data encryption at rest
- **Audit Logging**: Complete access and modification tracking
- **Access Control**: Document and data access permissions

## 📊 Database Design

### Core Tables
- `core_cabinet` - Multi-tenant cabinet information
- `core_audit_log` - System audit trail
- `core_system_settings` - Cabinet-specific settings

### User Management
- `authentication_user` - User accounts and roles
- `authentication_user_profile` - Extended user information
- `authentication_user_session` - User session tracking

### Patient Management
- `patients_patient` - Patient records
- `patients_medical_history` - Medical history
- `patients_insurance` - Insurance information
- `patients_patient_consent` - Consent management

### Appointment System
- `appointments_time_slot` - Available time slots
- `appointments_appointment` - Scheduled appointments
- `appointments_appointment_reminder` - Reminder tracking
- `appointments_waiting_list` - Patient waiting lists

### Treatment Management
- `treatments_ccam_code` - Procedure codes
- `treatments_treatment_plan` - Treatment plans
- `treatments_treatment_procedure` - Individual procedures
- `treatments_treatment_session` - Treatment sessions
- `treatments_prescription` - Medication prescriptions

### Billing System
- `billing_invoice` - Patient invoices
- `billing_invoice_item` - Invoice line items
- `billing_payment` - Payment records
- `billing_insurance_claim` - Insurance claims

### Document Management
- `documents_document_type` - Document categories
- `documents_patient_document` - Patient documents
- `documents_treatment_document` - Treatment documents
- `documents_document_consent` - Document consent
- `documents_document_audit_log` - Document access logging

## 🚀 Deployment Considerations

### Development
- **Virtual Environment**: Python virtual environment setup
- **Database**: PostgreSQL with proper configuration
- **Environment Variables**: Secure configuration management
- **Static Files**: Development server static file serving

### Production
- **Web Server**: Nginx or Apache for static files
- **Application Server**: Gunicorn or uWSGI
- **Database**: Production PostgreSQL with backups
- **File Storage**: Cloud storage for document uploads
- **SSL/TLS**: HTTPS encryption for all communications
- **Monitoring**: Application and database monitoring
- **Backup**: Automated backup and recovery procedures

## 🔧 Development Tools

### Testing
- **System Tests**: `test_system.py` for system verification
- **Django Tests**: Built-in Django testing framework
- **API Testing**: REST framework testing utilities

### Setup & Configuration
- **Setup Script**: `setup.py` for automated configuration
- **Environment Template**: `env.example` for configuration reference
- **Requirements**: `requirements.txt` for dependency management

### Documentation
- **README**: Comprehensive system documentation
- **API Docs**: Auto-generated API documentation at `/api/docs/`
- **Admin Interface**: Django admin for data management

---

This structure provides a robust, scalable foundation for a multi-tenant dental practice management system with comprehensive functionality and security features.
