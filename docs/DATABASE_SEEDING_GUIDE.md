# 🌱 Database Seeding Guide - Dental Management System

## 📋 **Overview**
This guide explains how to populate your database with realistic sample data for testing and development purposes. The seeding script creates a complete dental practice ecosystem with multiple cabinets, users, patients, and all related data.

---

## 🚀 **Quick Start**

### **Option 1: Simple Script (Recommended)**
```bash
python run_seeding.py
```

### **Option 2: Direct Execution**
```bash
python seed_database.py
```

---

## 📊 **What Gets Created**

### **🏥 Dental Practice Cabinets (3)**
1. **Cabinet Dentaire Paris** - `cabinet-paris`
   - Specialties: Implantologie, Orthodontie, Chirurgie, Endodontie
   - Business hours: Mon-Fri 9:00-17:00, Sat 9:00-12:00
   
2. **Cabinet Dentaire Lyon** - `cabinet-lyon`
   - Specialties: Prothèse, Parodontologie, Pédodontie
   - Business hours: Mon-Fri 8:00-18:00
   
3. **Cabinet Dentaire Marseille** - `cabinet-marseille`
   - Specialties: Chirurgie Orale, Implantologie, Esthétique
   - Business hours: Mon-Fri 9:00-19:00

### **👥 Users (7 Total)**

#### **Cabinet 1 - Paris**
- **Admin User**: `admin` / `admin123`
- **Dr. Jean Dupont**: `dr.dupont` / `password123` (Dentist - Implantologie, Chirurgie)
- **Dr. Marie Martin**: `dr.martin` / `password123` (Dentist - Orthodontie, Pédodontie)
- **Sophie Bernard**: `secretary.paris` / `password123` (Secretary)
- **Pierre Dubois**: `assistant.paris` / `password123` (Assistant)

#### **Cabinet 2 - Lyon**
- **Dr. Paul Leroy**: `dr.leroy` / `password123` (Dentist - Prothèse, Parodontologie)
- **Claire Moreau**: `secretary.lyon` / `password123` (Secretary)

#### **Cabinet 3 - Marseille**
- **Dr. Anne Rousseau**: `dr.rousseau` / `password123` (Dentist - Chirurgie Orale, Implantologie)

### **👨‍⚕️ Patients (5 Total)**

#### **Cabinet 1 - Paris**
1. **Marie Martin** (F, 1985-03-15)
   - Allergies: Penicillin
   - Conditions: Hypertension
   - Insurance: Mutuelle Générale
   
2. **Jean Dubois** (M, 1978-07-22)
   - Allergies: None
   - Conditions: Diabète
   - Insurance: AXA Santé
   
3. **Sophie Bernard** (F, 1992-11-08)
   - Allergies: Latex
   - Conditions: None
   - Insurance: MGEN

#### **Cabinet 2 - Lyon**
4. **Pierre Leroy** (M, 1980-05-12)
   - Allergies: Sulfamides
   - Conditions: Asthme
   - Insurance: Harmonie Mutuelle

#### **Cabinet 3 - Marseille**
5. **Anne Rousseau** (F, 1987-09-30)
   - Allergies: None
   - Conditions: None
   - Insurance: Mutuelle du Soleil

### **🦷 CCAM Codes (15)**
- **Consultation**: Contrôle, Urgence, Spécialisée
- **Soins**: Détartrage, Parodontologie, Obturation, Endodontie
- **Prothèse**: Couronne, Bridge
- **Chirurgie**: Implant, Extraction

### **📄 Document Types (8)**
- Radiographie, Prescription, Consentement
- Devis, Ordonnance, Plan de traitement
- Fiche médicale, Photo clinique

### **📅 Appointments & Time Slots**
- 2-5 appointments per patient
- Various statuses: SCHEDULED, CONFIRMED, COMPLETED, CANCELLED
- Appointment reminders and waiting list entries

### **🦷 Treatment Plans & Procedures**
- 1 treatment plan per patient
- Procedures: Détartrage, Obturation
- Treatment sessions and prescriptions
- Various statuses: PLANNED, IN_PROGRESS, COMPLETED

### **💰 Invoices & Payments**
- Invoices for completed treatments
- Payment records with various methods
- Insurance claims for some invoices

### **📋 Audit Logs**
- 50 sample audit log entries
- Various actions: CREATE, UPDATE, DELETE, VIEW
- Different models and users

---

## 🔑 **Default Credentials**

### **Admin Access**
```
Username: admin
Password: admin123
Role: ADMIN
Cabinet: Cabinet Dentaire Paris
```

### **Dentist Access**
```
Username: dr.dupont
Password: password123
Role: DENTIST
Cabinet: Cabinet Dentaire Paris
Specialties: Implantologie, Chirurgie
```

### **Secretary Access**
```
Username: secretary.paris
Password: password123
Role: SECRETARY
Cabinet: Cabinet Dentaire Paris
```

---

## 🧪 **Testing Scenarios**

### **1. Multi-Tenancy Testing**
- Login as users from different cabinets
- Verify data isolation between practices
- Test cross-cabinet access restrictions

### **2. Role-Based Access Control**
- Test different user roles (Dentist, Secretary, Assistant)
- Verify permission differences
- Test admin privileges

### **3. Patient Management**
- View patient lists
- Access patient details
- Check medical history and insurance

### **4. Appointment Scheduling**
- View time slots
- Check appointment statuses
- Test reminder system

### **5. Treatment Management**
- Browse CCAM codes
- View treatment plans
- Check procedure statuses

### **6. Billing & Payments**
- View invoices
- Check payment records
- Test insurance claims

---

## 🚨 **Troubleshooting**

### **Common Issues**

#### **1. Import Errors**
```bash
# Make sure you're in the project directory
cd /path/to/your/project

# Install requirements
pip install -r requirements.txt

# Run migrations first
python manage.py migrate
```

#### **2. Database Connection Issues**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Verify database exists
psql -U postgres -d dental_management
```

#### **3. Model Import Errors**
```bash
# Check if all apps are in INSTALLED_APPS
python manage.py check

# Verify models are properly defined
python manage.py makemigrations
```

### **Reset Database (if needed)**
```bash
# Drop and recreate database
sudo -u postgres ./deploy_database.sh

# Run migrations
python manage.py migrate

# Run seeding again
python run_seeding.py
```

---

## 📱 **API Testing with Seeded Data**

### **1. Health Check**
```bash
curl http://localhost:8000/health/
```

### **2. Login as Admin**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### **3. List Cabinets**
```bash
# Use token from login response
TOKEN="your_token_here"
curl -H "Authorization: Token $TOKEN" \
  http://localhost:8000/api/cabinets/
```

### **4. List Patients**
```bash
curl -H "Authorization: Token $TOKEN" \
  http://localhost:8000/api/patients/
```

### **5. View Appointments**
```bash
curl -H "Authorization: Token $TOKEN" \
  http://localhost:8000/api/appointments/appointments/
```

---

## 🔄 **Customizing the Data**

### **Modify Seeding Script**
Edit `seed_database.py` to:
- Change cabinet details
- Add more users
- Modify patient data
- Adjust CCAM codes
- Customize business hours

### **Add More Data**
```python
# In create_patients method, add more patient_data entries
patient_data.append({
    'first_name': 'New',
    'last_name': 'Patient',
    # ... other fields
})
```

### **Change Credentials**
```python
# In create_users method, modify passwords
user.set_password('your_custom_password')
```

---

## 📊 **Data Statistics**

After seeding, you'll have:
- **3** Dental practice cabinets
- **7** Users (1 admin, 3 dentists, 2 secretaries, 1 assistant)
- **5** Patients with complete medical records
- **15** CCAM codes for dental procedures
- **8** Document types
- **5** Treatment plans with procedures
- **15-25** Appointments and time slots
- **5** Invoices with payment records
- **50** Audit log entries

---

## 🎯 **Next Steps**

1. **Run the seeding script**: `python run_seeding.py`
2. **Test the API endpoints** using Postman
3. **Verify multi-tenancy** by switching between cabinets
4. **Test role-based access** with different user accounts
5. **Explore the data** through Django admin interface
6. **Customize the data** as needed for your use case

---

## 📚 **Additional Resources**

- **Postman Testing Guide**: `POSTMAN_TESTING_GUIDE.md`
- **API Catalog**: `API_CATALOG.md`
- **Database Schema**: `database_schema.sql`
- **Project Structure**: `PROJECT_STRUCTURE.md`

---

**Happy Testing! 🚀**

Your database will now be populated with realistic data that you can use to thoroughly test all API endpoints and system functionality.
