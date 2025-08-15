#!/usr/bin/env python3
"""
Setup script for Django Dental Management System
"""

import os
import sys
import subprocess
import getpass
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("=" * 60)
    print("🏥 Django Dental Management System Setup")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ is required. Current version:", sys.version)
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_virtual_environment():
    """Check if virtual environment is activated"""
    print("Checking virtual environment...")
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual environment is active")
        return True
    else:
        print("⚠️  Virtual environment is not active")
        print("   Please activate your virtual environment first:")
        print("   source venv/bin/activate  # On Unix/Mac")
        print("   venv\\Scripts\\activate     # On Windows")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def create_env_file():
    """Create environment configuration file"""
    print("Creating environment configuration...")
    
    env_file = Path(".env")
    if env_file.exists():
        print("⚠️  .env file already exists")
        overwrite = input("Do you want to overwrite it? (y/N): ").lower()
        if overwrite != 'y':
            print("Skipping .env creation")
            return True
    
    # Get configuration from user
    print("\nPlease provide the following configuration:")
    
    secret_key = input("Django Secret Key (leave empty for auto-generation): ").strip()
    if not secret_key:
        secret_key = "django-insecure-change-this-in-production"
    
    db_name = input("Database Name [dental_management]: ").strip() or "dental_management"
    db_user = input("Database User [postgres]: ").strip() or "postgres"
    db_password = getpass.getpass("Database Password: ")
    db_host = input("Database Host [localhost]: ").strip() or "localhost"
    db_port = input("Database Port [5432]: ").strip() or "5432"
    
    email_host = input("Email Host [smtp.gmail.com]: ").strip() or "smtp.gmail.com"
    email_port = input("Email Port [587]: ").strip() or "587"
    email_user = input("Email User: ").strip()
    email_password = getpass.getpass("Email Password: ")
    
    # Create .env content
    env_content = f"""# Django Settings
SECRET_KEY={secret_key}
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DB_NAME={db_name}
DB_USER={db_user}
DB_PASSWORD={db_password}
DB_HOST={db_host}
DB_PORT={db_port}

# Encryption Key (will be auto-generated if not provided)
ENCRYPTION_KEY=

# Email Settings (for notifications)
EMAIL_HOST={email_host}
EMAIL_PORT={email_port}
EMAIL_USE_TLS=True
EMAIL_HOST_USER={email_user}
EMAIL_HOST_PASSWORD={email_password}

# SMS Settings (for reminders)
SMS_API_KEY=your-sms-api-key
SMS_API_SECRET=your-sms-api-secret

# Payment Gateway Settings
PAYMENT_API_KEY=your-payment-api-key
PAYMENT_SECRET_KEY=your-payment-secret-key
"""
    
    try:
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env file created successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def setup_database():
    """Setup database and run migrations"""
    print("Setting up database...")
    
    try:
        # Make migrations
        print("Creating migrations...")
        subprocess.check_call([sys.executable, "manage.py", "makemigrations"])
        
        # Run migrations
        print("Running migrations...")
        subprocess.check_call([sys.executable, "manage.py", "migrate"])
        
        print("✅ Database setup completed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Database setup failed: {e}")
        return False

def create_superuser():
    """Create a superuser account"""
    print("Creating superuser account...")
    
    try:
        subprocess.check_call([sys.executable, "manage.py", "createsuperuser"])
        print("✅ Superuser created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create superuser: {e}")
        return False

def create_sample_data():
    """Create sample data for testing"""
    print("Creating sample data...")
    
    try:
        # Create a sample cabinet
        subprocess.check_call([sys.executable, "manage.py", "shell", "-c", """
from core.models import Cabinet
from authentication.models import User

# Create sample cabinet
cabinet = Cabinet.objects.create(
    name="Sample Dental Practice",
    slug="sample-practice",
    address="123 Main Street",
    city="Sample City",
    postal_code="12345",
    country="France",
    phone="+33123456789",
    email="info@sampledental.com",
    specialties=["General Dentistry", "Orthodontics"],
    business_hours={"Monday": "9:00-17:00", "Tuesday": "9:00-17:00"}
)

print(f"Created cabinet: {cabinet.name}")
        """])
        
        print("✅ Sample data created successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create sample data: {e}")
        return False

def run_tests():
    """Run system tests"""
    print("Running system tests...")
    
    try:
        subprocess.check_call([sys.executable, "test_system.py"])
        print("✅ System tests completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ System tests failed: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    if not check_python_version():
        return 1
    
    if not check_virtual_environment():
        print("\n⚠️  Please activate your virtual environment and run this script again.")
        return 1
    
    steps = [
        ("Install Dependencies", install_dependencies),
        ("Create Environment Config", create_env_file),
        ("Setup Database", setup_database),
        ("Create Superuser", create_superuser),
        ("Create Sample Data", create_sample_data),
        ("Run System Tests", run_tests),
    ]
    
    print("\n🚀 Starting setup process...\n")
    
    for step_name, step_func in steps:
        print(f"Step: {step_name}")
        print("-" * 40)
        
        if not step_func():
            print(f"\n❌ Setup failed at step: {step_name}")
            return 1
        
        print()
    
    print("🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Start the development server: python manage.py runserver")
    print("2. Access the admin interface at: http://localhost:8000/admin/")
    print("3. Access the API documentation at: http://localhost:8000/api/docs/")
    print("\nFor more information, see the README.md file.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
