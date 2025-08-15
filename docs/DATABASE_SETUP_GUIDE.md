# Database Setup and Seeding Guide

## Overview
This guide will walk you through setting up the PostgreSQL database and seeding it with initial data for the dental management system.

## Prerequisites

### 1. PostgreSQL Installation
- Ensure PostgreSQL is installed and running
- You need superuser privileges (postgres user or equivalent)
- PostgreSQL should be accessible on localhost:5432

### 2. Python Environment
- Ensure your Django virtual environment is activated
- All required packages should be installed

## Step 1: Deploy Database Schema

### Option A: Using the Deployment Script (Recommended)

1. **Make the script executable:**
   ```bash
   chmod +x deploy_database.sh
   ```

2. **Run the deployment script:**
   ```bash
   sudo -u postgres ./deploy_database.sh
   ```
   
   Or if you're already the postgres user:
   ```bash
   ./deploy_database.sh
   ```

### Option B: Manual Database Creation

1. **Connect to PostgreSQL as superuser:**
   ```bash
   sudo -u postgres psql
   ```

2. **Create the database:**
   ```sql
   CREATE DATABASE dental_management OWNER postgres;
   \q
   ```

3. **Deploy the schema:**
   ```bash
   sudo -u postgres psql -d dental_management -f database_schema.sql
   ```

## Step 2: Update Django Settings

1. **Update your Django settings** (`dental_management/settings.py`):
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'dental_management',
           'USER': 'postgres',
           'PASSWORD': '',  # No password for local postgres user
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

2. **Ensure UUID field support:**
   ```python
   INSTALLED_APPS = [
       # ... other apps
       'django_extensions',  # If you want to use shell_plus
   ]
   ```

## Step 3: Run Django Migrations

1. **Apply Django migrations:**
   ```bash
   python manage.py migrate
   ```

2. **Verify migrations:**
   ```bash
   python manage.py showmigrations
   ```

## Step 4: Seed the Database

### Using the Management Command

1. **Run the seeding command:**
   ```bash
   python manage.py seed_database
   ```

2. **Optional: Clear existing data first:**
   ```bash
   python manage.py seed_database --clear
   ```

3. **Customize cabinet name:**
   ```bash
   python manage.py seed_database --cabinet-name "Mon Cabinet Dentaire"
   ```

### What Gets Created

The seeding command creates:

- **1 Main Cabinet** with French dental practice details
- **1 Admin User** (username: `admin`, password: `admin123`)
- **4 Staff Users:**
  - 2 Dentists (username: `dr.martin`, `dr.dupont`, password: `dentist123`)
  - 1 Secretary (username: `secretary.anne`, password: `secretary123`)
  - 1 Assistant (username: `assistant.thomas`, password: `assistant123`)
- **3 Sample Patients** with complete medical information
- **5 CCAM Codes** for French dental procedures
- **3 Document Types** for file management
- **Sample Time Slots** for the next 30 days
- **Audit Log Entries** for compliance tracking

## Step 5: Verify Installation

### 1. Test Database Connection
```bash
python manage.py dbshell
```

### 2. Check Created Data
```bash
python manage.py shell
```

```python
from core.models import Cabinet
from authentication.models import User
from patients.models import Patient

# Check cabinet
cabinet = Cabinet.objects.first()
print(f"Cabinet: {cabinet.name}")

# Check users
users = User.objects.all()
print(f"Total users: {users.count()}")

# Check patients
patients = Patient.objects.all()
print(f"Total patients: {patients.count()}")
```

### 3. Test Admin Login
1. Start the development server:
   ```bash
   python manage.py runserver
   ```

2. Navigate to `http://localhost:8000/admin/`

3. Login with:
   - Username: `admin`
   - Password: `admin123`

## Troubleshooting

### Common Issues

1. **Permission Denied:**
   ```bash
   # Ensure you're running as postgres user
   sudo -u postgres ./deploy_database.sh
   ```

2. **Database Already Exists:**
   - The script will automatically drop and recreate the database
   - Use `--clear` flag when seeding to clear existing data

3. **Connection Errors:**
   - Verify PostgreSQL is running: `sudo systemctl status postgresql`
   - Check if postgres user can connect: `sudo -u postgres psql`

4. **Django Model Errors:**
   - Ensure all migrations are applied: `python manage.py migrate`
   - Check model field compatibility with the schema

### Verification Commands

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check database exists
sudo -u postgres psql -l | grep dental_management

# Check table count
sudo -u postgres psql -d dental_management -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';"

# Check specific tables
sudo -u postgres psql -d dental_management -c "\dt"
```

## Security Notes

1. **Change Default Passwords:**
   - All users are created with default passwords
   - Change these immediately after first login

2. **Environment Variables:**
   - The deployment script creates `.env.database`
   - Keep this file secure and don't commit to version control

3. **Database Access:**
   - Consider creating a dedicated database user for the application
   - Restrict permissions to only necessary operations

## Next Steps

After successful setup:

1. **Customize the System:**
   - Modify cabinet information
   - Add more staff users
   - Configure business hours and specialties

2. **Add Real Data:**
   - Import existing patient data
   - Configure insurance providers
   - Set up treatment procedures

3. **Configure Notifications:**
   - Set up email/SMS services
   - Configure appointment reminders

4. **Test Functionality:**
   - Create appointments
   - Process payments
   - Generate reports

## Support

If you encounter issues:

1. Check the logs in the `logs/` directory
2. Verify all prerequisites are met
3. Ensure database schema matches Django models
4. Check Django error logs for specific model issues

## Summary

The complete setup process:
1. ✅ Deploy database schema
2. ✅ Update Django settings
3. ✅ Run migrations
4. ✅ Seed with initial data
5. ✅ Verify installation
6. ✅ Test functionality

Your dental management system should now be ready for use with a fully populated database!
