from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from core.models import Cabinet, AuditLog
from patients.models import Patient
from treatments.models import CCAMCode
from documents.models import DocumentType
from appointments.models import TimeSlot
import uuid
from datetime import datetime, time, timedelta
import json

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed the database with initial data for the dental management system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )
        parser.add_argument(
            '--cabinet-name',
            type=str,
            default='Cabinet Dentaire Principal',
            help='Name for the main cabinet',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Starting database seeding...')
        )

        if options['clear']:
            self.stdout.write('Clearing existing data...')
            self.clear_data()

        try:
            with transaction.atomic():
                # Create main cabinet
                cabinet = self.create_main_cabinet(options['cabinet_name'])
                
                # Create admin user
                admin_user = self.create_admin_user(cabinet)
                
                # Create sample staff users
                staff_users = self.create_staff_users(cabinet)
                
                # Create sample patients
                patients = self.create_sample_patients(cabinet, admin_user)
                
                # Create CCAM codes
                self.create_ccam_codes()
                
                # Create document types
                self.create_document_types()
                
                # Create sample time slots
                self.create_sample_timeslots(cabinet, admin_user)
                
                # Create audit log entries
                self.create_audit_logs(cabinet, admin_user)

            self.stdout.write(
                self.style.SUCCESS('Database seeded successfully!')
            )
            
            self.display_summary(cabinet, admin_user, staff_users, patients)

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error seeding database: {str(e)}')
            )
            raise

    def clear_data(self):
        """Clear existing data from the database"""
        models_to_clear = [
            AuditLog, Patient, User, Cabinet
        ]
        
        for model in models_to_clear:
            if model != Cabinet:  # Don't clear Cabinet first
                model.objects.all().delete()
        
        # Clear Cabinet last
        Cabinet.objects.all().delete()

    def create_main_cabinet(self, name):
        """Create the main dental cabinet"""
        cabinet = Cabinet.objects.create(
            name=name,
            slug=name.lower().replace(' ', '-').replace('é', 'e'),
            address='123 Rue de la Santé',
            city='Paris',
            postal_code='75001',
            country='France',
            phone='+33 1 42 97 48 16',
            email='contact@cabinet-dentaire.fr',
            website='https://cabinet-dentaire.fr',
            specialties=['Endodontie', 'Parodontologie', 'Implantologie', 'Orthodontie'],
            business_hours={
                'monday': {'start': '08:00', 'end': '18:00'},
                'tuesday': {'start': '08:00', 'end': '18:00'},
                'wednesday': {'start': '08:00', 'end': '18:00'},
                'thursday': {'start': '08:00', 'end': '18:00'},
                'friday': {'start': '08:00', 'end': '17:00'},
                'saturday': {'start': '09:00', 'end': '12:00'},
                'sunday': {'start': '00:00', 'end': '00:00'}
            },
            timezone='Europe/Paris',
            currency='EUR',
            is_active=True
        )
        
        self.stdout.write(f'Created cabinet: {cabinet.name}')
        return cabinet

    def create_admin_user(self, cabinet):
        """Create the main administrator user"""
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@cabinet-dentaire.fr',
            password='admin123',
            first_name='Administrateur',
            last_name='Principal',
            role='ADMIN',
            cabinet=cabinet,
            phone_number='+33 6 12 34 56 78',
            date_of_birth=datetime(1980, 1, 1).date(),
            gender='M',
            is_staff=True,
            is_superuser=True,
            is_active=True,
            is_verified=True
        )
        
        self.stdout.write(f'Created admin user: {admin_user.username}')
        return admin_user

    def create_staff_users(self, cabinet):
        """Create sample staff users"""
        staff_data = [
            {
                'username': 'dr.martin',
                'email': 'dr.martin@cabinet-dentaire.fr',
                'password': 'dentist123',
                'first_name': 'Dr. Pierre',
                'last_name': 'Martin',
                'role': 'DENTIST',
                'phone_number': '+33 6 12 34 56 79',
                'date_of_birth': datetime(1975, 5, 15).date(),
                'gender': 'M',
                'license_number': 'DENT-75001-001',
                'specialties': ['Endodontie', 'Implantologie'],
                'education': 'Faculté de Chirurgie Dentaire de Paris',
                'experience_years': 15
            },
            {
                'username': 'dr.dupont',
                'email': 'dr.dupont@cabinet-dentaire.fr',
                'password': 'dentist123',
                'first_name': 'Dr. Marie',
                'last_name': 'Dupont',
                'role': 'DENTIST',
                'phone_number': '+33 6 12 34 56 80',
                'date_of_birth': datetime(1982, 8, 22).date(),
                'gender': 'F',
                'license_number': 'DENT-75001-002',
                'specialties': ['Parodontologie', 'Orthodontie'],
                'education': 'Faculté de Chirurgie Dentaire de Lyon',
                'experience_years': 8
            },
            {
                'username': 'secretary.anne',
                'email': 'anne@cabinet-dentaire.fr',
                'password': 'secretary123',
                'first_name': 'Anne',
                'last_name': 'Leroy',
                'role': 'SECRETARY',
                'phone_number': '+33 6 12 34 56 81',
                'date_of_birth': datetime(1990, 3, 10).date(),
                'gender': 'F'
            },
            {
                'username': 'assistant.thomas',
                'email': 'thomas@cabinet-dentaire.fr',
                'password': 'assistant123',
                'first_name': 'Thomas',
                'last_name': 'Moreau',
                'role': 'ASSISTANT',
                'phone_number': '+33 6 12 34 56 82',
                'date_of_birth': datetime(1995, 12, 5).date(),
                'gender': 'M'
            }
        ]
        
        staff_users = []
        for data in staff_data:
            user = User.objects.create_user(
                username=data['username'],
                email=data['email'],
                password=data['password'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                role=data['role'],
                cabinet=cabinet,
                phone_number=data['phone_number'],
                date_of_birth=data['date_of_birth'],
                gender=data['gender'],
                is_active=True,
                is_verified=True
            )
            
            # Add additional fields for dentists
            if data['role'] == 'DENTIST':
                user.license_number = data['license_number']
                user.specialties = data['specialties']
                user.education = data['education']
                user.experience_years = data['experience_years']
                user.save()
            
            staff_users.append(user)
            self.stdout.write(f'Created staff user: {user.username}')
        
        return staff_users

    def create_sample_patients(self, cabinet, admin_user):
        """Create sample patients"""
        patients_data = [
            {
                'first_name': 'Jean',
                'last_name': 'Bernard',
                'date_of_birth': datetime(1985, 4, 12).date(),
                'gender': 'M',
                'phone_number': '+33 6 12 34 56 83',
                'email': 'jean.bernard@email.com',
                'address': '45 Avenue des Champs-Élysées',
                'city': 'Paris',
                'postal_code': '75008',
                'country': 'France',
                'emergency_contact_name': 'Marie Bernard',
                'emergency_contact_phone': '+33 6 12 34 56 84',
                'emergency_contact_relationship': 'Épouse',
                'blood_type': 'A+',
                'allergies': ['Pénicilline'],
                'medical_conditions': ['Hypertension'],
                'current_medications': ['Amlodipine'],
                'dental_insurance_provider': 'MGEN',
                'insurance_policy_number': 'MGEN-001234',
                'preferred_language': 'fr'
            },
            {
                'first_name': 'Sophie',
                'last_name': 'Leroux',
                'date_of_birth': datetime(1992, 7, 25).date(),
                'gender': 'F',
                'phone_number': '+33 6 12 34 56 85',
                'email': 'sophie.leroux@email.com',
                'address': '78 Rue de Rivoli',
                'city': 'Paris',
                'postal_code': '75004',
                'country': 'France',
                'emergency_contact_name': 'Paul Leroux',
                'emergency_contact_phone': '+33 6 12 34 56 86',
                'emergency_contact_relationship': 'Père',
                'blood_type': 'O+',
                'allergies': [],
                'medical_conditions': [],
                'current_medications': [],
                'dental_insurance_provider': 'CPAM',
                'insurance_policy_number': 'CPAM-567890',
                'preferred_language': 'fr'
            },
            {
                'first_name': 'Marc',
                'last_name': 'Dubois',
                'date_of_birth': datetime(1978, 11, 3).date(),
                'gender': 'M',
                'phone_number': '+33 6 12 34 56 87',
                'email': 'marc.dubois@email.com',
                'address': '12 Place de la Concorde',
                'city': 'Paris',
                'postal_code': '75001',
                'country': 'France',
                'emergency_contact_name': 'Claire Dubois',
                'emergency_contact_phone': '+33 6 12 34 56 88',
                'emergency_contact_relationship': 'Épouse',
                'blood_type': 'B+',
                'allergies': ['Latex'],
                'medical_conditions': ['Diabète Type 2'],
                'current_medications': ['Metformine'],
                'dental_insurance_provider': 'AXA',
                'insurance_policy_number': 'AXA-112233',
                'preferred_language': 'fr'
            }
        ]
        
        patients = []
        for i, data in enumerate(patients_data):
            patient = Patient.objects.create(
                cabinet=cabinet,
                patient_number=f'P{(i+1):06d}',
                first_name=data['first_name'],
                last_name=data['last_name'],
                date_of_birth=data['date_of_birth'],
                gender=data['gender'],
                phone_number=data['phone_number'],
                email=data['email'],
                address=data['address'],
                city=data['city'],
                postal_code=data['postal_code'],
                country=data['country'],
                emergency_contact_name=data['emergency_contact_name'],
                emergency_contact_phone=data['emergency_contact_phone'],
                emergency_contact_relationship=data['emergency_contact_relationship'],
                blood_type=data['blood_type'],
                allergies=data['allergies'],
                medical_conditions=data['medical_conditions'],
                current_medications=data['current_medications'],
                dental_insurance_provider=data['dental_insurance_provider'],
                insurance_policy_number=data['insurance_policy_number'],
                preferred_language=data['preferred_language'],
                is_active=True,
                is_verified=True,
                notes=f'Patient créé automatiquement lors du seeding de la base de données.'
            )
            
            patients.append(patient)
            self.stdout.write(f'Created patient: {patient.first_name} {patient.last_name} ({patient.patient_number})')
        
        return patients

    def create_ccam_codes(self):
        """Create CCAM codes for French dental procedures"""
        ccam_codes_data = [
            {
                'code': 'DZQP001',
                'description': 'Consultation de prévention',
                'category': 'Consultation',
                'subcategory': 'Prévention',
                'base_price': 23.00,
                'insurance_coverage': 70.00,
                'duration_minutes': 15,
                'complexity_level': 'LOW'
            },
            {
                'code': 'DZQP002',
                'description': 'Consultation de contrôle',
                'category': 'Consultation',
                'subcategory': 'Contrôle',
                'base_price': 23.00,
                'insurance_coverage': 70.00,
                'duration_minutes': 15,
                'complexity_level': 'LOW'
            },
            {
                'code': 'DZQP003',
                'description': 'Consultation d\'urgence',
                'category': 'Consultation',
                'subcategory': 'Urgence',
                'base_price': 28.92,
                'insurance_coverage': 70.00,
                'duration_minutes': 20,
                'complexity_level': 'MEDIUM'
            },
            {
                'code': 'DZQP004',
                'description': 'Détartrage complet',
                'category': 'Soins',
                'subcategory': 'Détartrage',
                'base_price': 28.92,
                'insurance_coverage': 70.00,
                'duration_minutes': 20,
                'complexity_level': 'LOW'
            },
            {
                'code': 'DZQP005',
                'description': 'Surfaçage radiculaire',
                'category': 'Soins',
                'subcategory': 'Parodontologie',
                'base_price': 115.46,
                'insurance_coverage': 70.00,
                'duration_minutes': 60,
                'complexity_level': 'MEDIUM'
            }
        ]
        
        for data in ccam_codes_data:
            ccam_code, created = CCAMCode.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'Created CCAM code: {ccam_code.code} - {ccam_code.description}')

    def create_document_types(self):
        """Create document types"""
        document_types_data = [
            {
                'name': 'Radiographie',
                'code': 'RADIO',
                'description': 'Radiographie dentaire',
                'category': 'Imagerie',
                'is_required': True,
                'retention_years': 10,
                'allowed_extensions': ['jpg', 'jpeg', 'png', 'dcm'],
                'max_file_size_mb': 20
            },
            {
                'name': 'Prescription',
                'code': 'PRESC',
                'description': 'Prescription médicale',
                'category': 'Médical',
                'is_required': True,
                'retention_years': 10,
                'allowed_extensions': ['pdf', 'jpg', 'jpeg'],
                'max_file_size_mb': 10
            },
            {
                'name': 'Formulaire de consentement',
                'code': 'CONSENT',
                'description': 'Consentement éclairé',
                'category': 'Administratif',
                'is_required': True,
                'retention_years': 10,
                'allowed_extensions': ['pdf', 'jpg', 'jpeg'],
                'max_file_size_mb': 5
            }
        ]
        
        for data in document_types_data:
            doc_type, created = DocumentType.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'Created document type: {doc_type.name} ({doc_type.code})')

    def create_sample_timeslots(self, cabinet, admin_user):
        """Create sample time slots for appointments"""
        # Create recurring time slots for weekdays
        
        # Morning slots (8:00 - 12:00)
        for hour in range(8, 12):
            start_time = time(hour, 0)
            end_time = time(hour, 30)
            
            TimeSlot.objects.create(
                cabinet=cabinet,
                start_time=start_time,
                end_time=end_time,
                duration_minutes=30,
                is_available=True,
                is_recurring=True,
                recurring_days=['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY'],
                recurring_start_date=datetime.now().date(),
                recurring_end_date=datetime.now().date() + timedelta(days=365),
                assigned_dentist=admin_user,
                notes='Créneau créé automatiquement'
            )
        
        # Afternoon slots (14:00 - 18:00)
        for hour in range(14, 18):
            start_time = time(hour, 0)
            end_time = time(hour, 30)
            
            TimeSlot.objects.create(
                cabinet=cabinet,
                start_time=start_time,
                end_time=end_time,
                duration_minutes=30,
                is_available=True,
                is_recurring=True,
                recurring_days=['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY'],
                recurring_start_date=datetime.now().date(),
                recurring_end_date=datetime.now().date() + timedelta(days=365),
                assigned_dentist=admin_user,
                notes='Créneau créé automatiquement'
            )
        
        self.stdout.write('Created recurring time slots for weekdays')

    def create_audit_logs(self, cabinet, admin_user):
        """Create sample audit log entries"""
        audit_entries = [
            {
                'action': 'CREATE',
                'model_name': 'Cabinet',
                'object_id': str(cabinet.id),
                'object_repr': cabinet.name,
                'changes': {'name': cabinet.name, 'slug': cabinet.slug}
            },
            {
                'action': 'CREATE',
                'model_name': 'User',
                'object_id': str(admin_user.id),
                'object_repr': admin_user.get_full_name(),
                'changes': {'username': admin_user.username, 'role': admin_user.role}
            }
        ]
        
        for entry_data in audit_entries:
            AuditLog.objects.create(
                cabinet=cabinet,
                user=admin_user,
                **entry_data
            )
        
        self.stdout.write('Created sample audit log entries')

    def display_summary(self, cabinet, admin_user, staff_users, patients):
        """Display a summary of what was created"""
        self.stdout.write('\n' + '='*60)
        self.stdout.write('DATABASE SEEDING SUMMARY')
        self.stdout.write('='*60)
        self.stdout.write(f'Cabinet: {cabinet.name}')
        self.stdout.write(f'Admin User: {admin_user.username} (Password: admin123)')
        self.stdout.write(f'Staff Users: {len(staff_users)} created')
        self.stdout.write(f'Patients: {len(patients)} created')
        self.stdout.write('\nDefault Passwords:')
        self.stdout.write('- Admin: admin123')
        self.stdout.write('- Dentists: dentist123')
        self.stdout.write('- Secretary: secretary123')
        self.stdout.write('- Assistant: assistant123')
        self.stdout.write('\nNext Steps:')
        self.stdout.write('1. Test the login with admin/admin123')
        self.stdout.write('2. Create additional data as needed')
        self.stdout.write('3. Customize the system for your needs')
        self.stdout.write('='*60)
