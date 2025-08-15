# Dental Practice Management System

A comprehensive, multi-tenant Django backend API for managing dental practices with complete patient care, appointment scheduling, treatment management, and billing capabilities.

## 🏥 Features

### Multi-Tenant Architecture
- **Cabinet Isolation**: Each dental practice operates in complete isolation
- **Schema-based Separation**: Secure data isolation between practices
- **Custom Cabinet Attributes**: Name, specialties, business hours, contact info

### User Management & Security
- **Role-Based Access Control**: Dentist, Secretary, Assistant, Patient, Admin roles
- **Secure Authentication**: Token-based authentication with session management
- **Permission System**: Granular permissions for different operations
- **Account Security**: Login attempt tracking, account locking, IP logging

### Patient Management
- **Complete Patient Records**: Personal info, medical history, allergies, insurance
- **Document Management**: Upload and manage patient documents securely
- **Medical History Tracking**: Comprehensive treatment and diagnosis records
- **Consent Management**: Patient consent tracking for treatments and data sharing

### Appointment Scheduling
- **Flexible Scheduling**: Time slot management with recurring patterns
- **Priority Management**: Emergency, urgent, and routine appointment handling
- **Reminder System**: Automated SMS/email reminders
- **Waiting Lists**: Manage patient waiting lists for cancellations
- **Rescheduling**: Handle appointment changes and cancellations

### Treatment Management
- **Treatment Plans**: Comprehensive treatment planning with CCAM codes
- **Procedure Tracking**: Individual procedure management and progress
- **Session Management**: Track treatment sessions and outcomes
- **Prescription Management**: Medication prescriptions and tracking

### Billing & Payments
- **Invoice Generation**: Automated invoice creation from treatments
- **Payment Tracking**: Multiple payment methods (cash, card, transfer, insurance)
- **Insurance Claims**: Third-party payment and insurance claim management
- **Financial Reporting**: Comprehensive billing and payment analytics

### Document Management
- **Secure File Storage**: Encrypted document storage with access controls
- **Document Types**: Categorized document management (medical, administrative, imaging)
- **Audit Logging**: Complete access and modification tracking
- **Consent Management**: Patient consent for document access and sharing

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- Virtual environment

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd dental_management
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your database and configuration details
   ```

5. **Configure PostgreSQL database**
   ```sql
   CREATE DATABASE dental_management;
   CREATE USER dental_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE dental_management TO dental_user;
   ```

6. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Django Settings
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DB_NAME=dental_management
DB_USER=dental_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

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

## 📚 API Endpoints

### Authentication
- `POST /api/auth/signup/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `POST /api/auth/refresh/` - Token refresh

### Cabinet Management
- `GET /api/cabinets/` - List cabinets
- `GET /api/cabinets/{id}/` - Get cabinet details
- `PUT /api/cabinets/{id}/` - Update cabinet
- `GET /api/cabinets/{id}/settings/` - Get cabinet settings

### Patient Management
- `GET /api/patients/` - List patients
- `POST /api/patients/` - Create patient
- `GET /api/patients/{id}/` - Get patient details
- `PUT /api/patients/{id}/` - Update patient
- `DELETE /api/patients/{id}/` - Delete patient

### Appointment Management
- `GET /api/appointments/` - List appointments
- `POST /api/appointments/` - Create appointment
- `GET /api/appointments/{id}/` - Get appointment details
- `PUT /api/appointments/{id}/` - Update appointment
- `DELETE /api/appointments/{id}/` - Cancel appointment

### Treatment Management
- `GET /api/treatments/` - List treatment plans
- `POST /api/treatments/` - Create treatment plan
- `GET /api/treatments/{id}/` - Get treatment details
- `PUT /api/treatments/{id}/` - Update treatment
- `DELETE /api/treatments/{id}/` - Delete treatment

### Billing & Payments
- `GET /api/billing/invoices/` - List invoices
- `POST /api/billing/invoices/` - Create invoice
- `GET /api/billing/payments/` - List payments
- `POST /api/billing/payments/` - Record payment

### Document Management
- `GET /api/documents/` - List documents
- `POST /api/documents/` - Upload document
- `GET /api/documents/{id}/` - Get document
- `PUT /api/documents/{id}/` - Update document
- `DELETE /api/documents/{id}/` - Delete document

## 🏗️ Architecture

### Multi-Tenancy Implementation
- **TenantMiddleware**: Identifies cabinet from subdomain, header, or URL parameter
- **TenantModel**: Abstract base model ensuring data isolation
- **Schema Isolation**: Database schema separation for each cabinet

### Security Features
- **Data Encryption**: Sensitive data encryption using Fernet
- **Audit Logging**: Complete audit trail for all operations
- **Access Control**: Role-based permissions and cabinet isolation
- **Session Management**: Secure session handling with expiration

### Database Design
- **Normalized Schema**: Efficient data structure with proper relationships
- **Indexing**: Optimized database performance with strategic indexes
- **Data Integrity**: Foreign key constraints and validation rules

## 🔒 Security

### Data Protection
- **Encryption**: Sensitive data encrypted at rest
- **Access Control**: Role-based permissions and cabinet isolation
- **Audit Logging**: Complete audit trail for compliance
- **Session Security**: Secure session management with timeouts

### Compliance
- **HIPAA Ready**: Designed with healthcare privacy in mind
- **GDPR Compliant**: Data protection and consent management
- **Audit Trail**: Complete logging for regulatory compliance

## 📊 Monitoring & Health

### Health Checks
- `GET /health/` - Basic system health
- `GET /health/db/` - Database connectivity check
- `GET /api/system/info/` - System information
- `GET /api/system/stats/` - System statistics

### Logging
- **Structured Logging**: Comprehensive logging for debugging and monitoring
- **Error Tracking**: Detailed error logging with context
- **Performance Monitoring**: Database query and response time tracking

## 🚀 Deployment

### Production Considerations
- **Environment Variables**: Secure configuration management
- **Database**: Use production PostgreSQL with proper backups
- **Static Files**: Configure static file serving (nginx/Apache)
- **Media Files**: Use cloud storage for document uploads
- **SSL/TLS**: Enable HTTPS for all communications
- **Monitoring**: Implement application and database monitoring

### Docker Support
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## 🔮 Roadmap

### Future Features
- **Mobile App**: Native mobile applications for patients and staff
- **AI Integration**: Machine learning for treatment recommendations
- **Telemedicine**: Video consultation capabilities
- **Advanced Analytics**: Business intelligence and reporting
- **Integration APIs**: Third-party system integrations
- **Multi-language Support**: Internationalization support

---

**Built with ❤️ for the dental healthcare community**
