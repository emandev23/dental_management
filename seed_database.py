#!/usr/bin/env python3
"""
Dental Management System - Database Seeding Script
This script populates all database tables with realistic sample data for testing
"""

import os
import sys
import django
from datetime import datetime, timedelta
import random
import json

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dental_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import Cabinet, SystemSettings, AuditLog
from authentication.models import User, UserProfile, UserSession
from patients.models import Patient, MedicalHistory, Insurance, PatientConsent
from appointments.models import TimeSlot, Appointment, AppointmentReminder, WaitingList
from treatments.models import CCAMCode, TreatmentPlan, TreatmentProcedure, TreatmentSession, Prescription
from billing.models import Invoice, InvoiceItem, Payment, InsuranceClaim
from documents.models import DocumentType, PatientDocument, TreatmentDocument, DocumentConsent, DocumentAuditLog

User = get_user_model()

class DatabaseSeeder:
    def __init__(self):
        self.cabinets = []
        self.users = []
        self.patients = []
        self.treatment_plans = []
        self.invoices = []
        
    def log(self, message):
        print(f"🌱 {message}")
    
    def create_cabinets(self):
        """Create sample dental practice cabinets"""
        self.log("Creating dental practice cabinets...")
        
        cabinet_data = [
            {
                'name': 'Cabinet Dentaire Paris',
                'slug': 'cabinet-paris',
                'address': '123 Rue de la Paix',
                'city': 'Paris',
                'postal_code': '75001',
                'country': 'France',
                'phone': '+33123456789',
                'email': 'contact@cabinet-paris.fr',
                'website': 'https://cabinet-paris.fr',
                'specialties': ['Implantologie', 'Orthodontie', 'Chirurgie', 'Endodontie'],
                'business_hours': {
                    'monday': {'start': '09:00', 'end': '17:00'},
                    'tuesday': {'start': '09:00', 'end': '17:00'},
                    'wednesday': {'start': '09:00', 'end': '17:00'},
                    'thursday': {'start': '09:00', 'end': '17:00'},
                    'friday': {'start': '09:00', 'end': '17:00'},
                    'saturday': {'start': '09:00', 'end': '12:00'}
                },
                'timezone': 'Europe/Paris',
                'currency': 'EUR'
            },
            {
                'name': 'Cabinet Dentaire Lyon',
                'slug': 'cabinet-lyon',
                'address': '456 Avenue des Champs',
                'city': 'Lyon',
                'postal_code': '69001',
                'country': 'France',
                'phone': '+33456789012',
                'email': 'contact@cabinet-lyon.fr',
                'website': 'https://cabinet-lyon.fr',
                'specialties': ['Prothèse', 'Parodontologie', 'Pédodontie'],
                'business_hours': {
                    'monday': {'start': '08:00', 'end': '18:00'},
                    'tuesday': {'start': '08:00', 'end': '18:00'},
                    'wednesday': {'start': '08:00', 'end': '18:00'},
                    'thursday': {'start': '08:00', 'end': '18:00'},
                    'friday': {'start': '08:00', 'end': '18:00'}
                },
                'timezone': 'Europe/Paris',
                'currency': 'EUR'
            },
            {
                'name': 'Cabinet Dentaire Marseille',
                'slug': 'cabinet-marseille',
                'address': '789 Boulevard de la Mer',
                'city': 'Marseille',
                'postal_code': '13001',
                'country': 'France',
                'phone': '+33412345678',
                'email': 'contact@cabinet-marseille.fr',
                'website': 'https://cabinet-marseille.fr',
                'specialties': ['Chirurgie Orale', 'Implantologie', 'Esthétique'],
                'business_hours': {
                    'monday': {'start': '09:00', 'end': '19:00'},
                    'tuesday': {'start': '09:00', 'end': '19:00'},
                    'wednesday': {'start': '09:00', 'end': '19:00'},
                    'thursday': {'start': '09:00', 'end': '19:00'},
                    'friday': {'start': '09:00', 'end': '19:00'}
                },
                'timezone': 'Europe/Paris',
                'currency': 'EUR'
            }
        ]
        
        for data in cabinet_data:
            cabinet, created = Cabinet.objects.get_or_create(
                slug=data['slug'],
                defaults=data
            )
            if created:
                self.log(f"Created cabinet: {cabinet.name}")
            self.cabinets.append(cabinet)
        
        # Create system settings for each cabinet
        for cabinet in self.cabinets:
            settings, created = SystemSettings.objects.get_or_create(
                cabinet=cabinet,
                defaults={
                    'appointment_duration_default': 30,
                    'appointment_reminder_hours': 24,
                    'email_notifications': True,
                    'sms_notifications': True,
                    'session_timeout': 30,
                    'max_login_attempts': 5,
                    'data_retention_years': 10
                }
            )
            if created:
                self.log(f"Created system settings for: {cabinet.name}")
    
    def create_users(self):
        """Create sample users for each cabinet"""
        self.log("Creating users...")
        
        # Create admin user for first cabinet
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@dentalapp.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'role': 'ADMIN',
                'cabinet': self.cabinets[0],
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.log("Created admin user")
        
        # Create users for each cabinet
        user_data = [
            # Cabinet 1 - Paris
            {
                'username': 'dr.dupont',
                'email': 'dr.dupont@cabinet-paris.fr',
                'first_name': 'Dr. Jean',
                'last_name': 'Dupont',
                'role': 'DENTIST',
                'cabinet': self.cabinets[0],
                'phone_number': '+33123456789',
                'date_of_birth': '1980-05-15',
                'gender': 'M',
                'license_number': 'FR123456',
                'specialties': ['Implantologie', 'Chirurgie'],
                'education': 'Faculté de Chirurgie Dentaire de Paris',
                'experience_years': 15
            },
            {
                'username': 'dr.martin',
                'email': 'dr.martin@cabinet-paris.fr',
                'first_name': 'Dr. Marie',
                'last_name': 'Martin',
                'role': 'DENTIST',
                'cabinet': self.cabinets[0],
                'phone_number': '+33123456790',
                'date_of_birth': '1985-08-22',
                'gender': 'F',
                'license_number': 'FR123457',
                'specialties': ['Orthodontie', 'Pédodontie'],
                'education': 'Faculté de Chirurgie Dentaire de Lyon',
                'experience_years': 10
            },
            {
                'username': 'secretary.paris',
                'email': 'secretary@cabinet-paris.fr',
                'first_name': 'Sophie',
                'last_name': 'Bernard',
                'role': 'SECRETARY',
                'cabinet': self.cabinets[0],
                'phone_number': '+33123456791',
                'date_of_birth': '1990-03-10',
                'gender': 'F'
            },
            {
                'username': 'assistant.paris',
                'email': 'assistant@cabinet-paris.fr',
                'first_name': 'Pierre',
                'last_name': 'Dubois',
                'role': 'ASSISTANT',
                'cabinet': self.cabinets[0],
                'phone_number': '+33123456792',
                'date_of_birth': '1992-11-05',
                'gender': 'M'
            },
            
            # Cabinet 2 - Lyon
            {
                'username': 'dr.leroy',
                'email': 'dr.leroy@cabinet-lyon.fr',
                'first_name': 'Dr. Paul',
                'last_name': 'Leroy',
                'role': 'DENTIST',
                'cabinet': self.cabinets[1],
                'phone_number': '+33456789012',
                'date_of_birth': '1978-12-03',
                'gender': 'M',
                'license_number': 'FR123458',
                'specialties': ['Prothèse', 'Parodontologie'],
                'education': 'Faculté de Chirurgie Dentaire de Lyon',
                'experience_years': 20
            },
            {
                'username': 'secretary.lyon',
                'email': 'secretary@cabinet-lyon.fr',
                'first_name': 'Claire',
                'last_name': 'Moreau',
                'role': 'SECRETARY',
                'cabinet': self.cabinets[1],
                'phone_number': '+33456789013',
                'date_of_birth': '1988-07-18',
                'gender': 'F'
            },
            
            # Cabinet 3 - Marseille
            {
                'username': 'dr.rousseau',
                'email': 'dr.rousseau@cabinet-marseille.fr',
                'first_name': 'Dr. Anne',
                'last_name': 'Rousseau',
                'role': 'DENTIST',
                'cabinet': self.cabinets[2],
                'phone_number': '+33412345678',
                'date_of_birth': '1983-04-25',
                'gender': 'F',
                'license_number': 'FR123459',
                'specialties': ['Chirurgie Orale', 'Implantologie'],
                'education': 'Faculté de Chirurgie Dentaire de Marseille',
                'experience_years': 12
            }
        ]
        
        for data in user_data:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults=data
            )
            if created:
                user.set_password('password123')
                user.save()
                self.log(f"Created user: {user.username} ({user.role})")
            self.users.append(user)
        
        # Create user profiles
        for user in self.users:
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'cabinet': user.cabinet,
                    'emergency_contact_name': f'Emergency Contact for {user.get_full_name()}',
                    'emergency_contact_phone': '+33987654321',
                    'emergency_contact_relationship': 'Family',
                    'address': 'Default Address',
                    'city': 'Default City',
                    'postal_code': '75000',
                    'country': 'France',
                    'preferred_language': 'fr',
                    'communication_preferences': {
                        'email_notifications': True,
                        'sms_notifications': True,
                        'appointment_reminders': True
                    }
                }
            )
            if created:
                self.log(f"Created profile for: {user.username}")
    
    def create_ccam_codes(self):
        """Create sample CCAM codes"""
        self.log("Creating CCAM codes...")
        
        ccam_data = [
            {'code': 'ACQP001', 'description': 'Consultation de contrôle', 'category': 'Consultation', 'subcategory': 'Contrôle', 'base_price': 23.00, 'duration_minutes': 15, 'complexity_level': 'LOW'},
            {'code': 'ACQP002', 'description': 'Consultation d\'urgence', 'category': 'Consultation', 'subcategory': 'Urgence', 'base_price': 28.92, 'duration_minutes': 30, 'complexity_level': 'MEDIUM'},
            {'code': 'ACQP003', 'description': 'Consultation spécialisée', 'category': 'Consultation', 'subcategory': 'Spécialisée', 'base_price': 28.92, 'duration_minutes': 45, 'complexity_level': 'MEDIUM'},
            {'code': 'ACQP004', 'description': 'Détartrage complet', 'category': 'Soins', 'subcategory': 'Détartrage', 'base_price': 28.92, 'duration_minutes': 30, 'complexity_level': 'LOW'},
            {'code': 'ACQP005', 'description': 'Détartrage partiel', 'category': 'Soins', 'subcategory': 'Détartrage', 'base_price': 23.00, 'duration_minutes': 20, 'complexity_level': 'LOW'},
            {'code': 'ACQP006', 'description': 'Surfaçage radiculaire', 'category': 'Soins', 'subcategory': 'Parodontologie', 'base_price': 28.92, 'duration_minutes': 45, 'complexity_level': 'MEDIUM'},
            {'code': 'ACQP007', 'description': 'Obturation 1 face', 'category': 'Soins', 'subcategory': 'Obturation', 'base_price': 16.87, 'duration_minutes': 30, 'complexity_level': 'MEDIUM'},
            {'code': 'ACQP008', 'description': 'Obturation 2 faces', 'category': 'Soins', 'subcategory': 'Obturation', 'base_price': 23.00, 'duration_minutes': 45, 'complexity_level': 'MEDIUM'},
            {'code': 'ACQP009', 'description': 'Obturation 3 faces', 'category': 'Soins', 'subcategory': 'Obturation', 'base_price': 28.92, 'duration_minutes': 60, 'complexity_level': 'HIGH'},
            {'code': 'ACQP010', 'description': 'Dévitalisation', 'category': 'Soins', 'subcategory': 'Endodontie', 'base_price': 48.92, 'duration_minutes': 90, 'complexity_level': 'HIGH'},
            {'code': 'ACQP011', 'description': 'Couronne céramo-métallique', 'category': 'Prothèse', 'subcategory': 'Couronne', 'base_price': 107.50, 'duration_minutes': 120, 'complexity_level': 'VERY_HIGH'},
            {'code': 'ACQP012', 'description': 'Bridge 3 dents', 'category': 'Prothèse', 'subcategory': 'Bridge', 'base_price': 280.00, 'duration_minutes': 180, 'complexity_level': 'VERY_HIGH'},
            {'code': 'ACQP013', 'description': 'Implant simple', 'category': 'Chirurgie', 'subcategory': 'Implant', 'base_price': 450.00, 'duration_minutes': 120, 'complexity_level': 'VERY_HIGH'},
            {'code': 'ACQP014', 'description': 'Extraction simple', 'category': 'Chirurgie', 'subcategory': 'Extraction', 'base_price': 33.44, 'duration_minutes': 30, 'complexity_level': 'MEDIUM'},
            {'code': 'ACQP015', 'description': 'Extraction chirurgicale', 'category': 'Chirurgie', 'subcategory': 'Extraction', 'base_price': 48.92, 'duration_minutes': 60, 'complexity_level': 'HIGH'}
        ]
        
        for data in ccam_data:
            code, created = CCAMCode.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.log(f"Created CCAM code: {code.code}")
    
    def create_document_types(self):
        """Create sample document types"""
        self.log("Creating document types...")
        
        doc_types = [
            {'name': 'Radiographie', 'code': 'RADIO', 'category': 'Imagerie', 'description': 'Radiographies dentaires'},
            {'name': 'Prescription', 'code': 'PRESC', 'category': 'Médical', 'description': 'Prescriptions médicales'},
            {'name': 'Consentement', 'code': 'CONSENT', 'category': 'Administratif', 'description': 'Formulaires de consentement'},
            {'name': 'Devis', 'code': 'DEVIS', 'category': 'Administratif', 'description': 'Devis de traitement'},
            {'name': 'Ordonnance', 'code': 'ORDONNANCE', 'category': 'Médical', 'description': 'Ordonnances médicales'},
            {'name': 'Plan de traitement', 'code': 'PLAN', 'category': 'Médical', 'description': 'Plans de traitement'},
            {'name': 'Fiche médicale', 'code': 'FICHE', 'category': 'Médical', 'description': 'Fiches médicales'},
            {'name': 'Photo clinique', 'code': 'PHOTO', 'category': 'Imagerie', 'description': 'Photos cliniques'}
        ]
        
        for data in doc_types:
            doc_type, created = DocumentType.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.log(f"Created document type: {doc_type.name}")
    
    def create_patients(self):
        """Create sample patients"""
        self.log("Creating patients...")
        
        patient_data = [
            # Cabinet 1 - Paris
            {
                'first_name': 'Marie',
                'last_name': 'Martin',
                'date_of_birth': '1985-03-15',
                'gender': 'F',
                'phone_number': '+33123456789',
                'email': 'marie.martin@email.com',
                'address': '123 Rue de la Paix',
                'city': 'Paris',
                'postal_code': '75001',
                'country': 'France',
                'cabinet': self.cabinets[0],
                'emergency_contact': {
                    'name': 'Pierre Martin',
                    'relationship': 'Spouse',
                    'phone': '+33987654321'
                },
                'medical_history': {
                    'allergies': ['Penicillin'],
                    'chronic_conditions': ['Hypertension'],
                    'current_medications': ['Amlodipine']
                },
                'insurance_provider': 'Mutuelle Générale',
                'insurance_number': 'MG123456789'
            },
            {
                'first_name': 'Jean',
                'last_name': 'Dubois',
                'date_of_birth': '1978-07-22',
                'gender': 'M',
                'phone_number': '+33123456790',
                'email': 'jean.dubois@email.com',
                'address': '456 Avenue des Champs',
                'city': 'Paris',
                'postal_code': '75008',
                'country': 'France',
                'cabinet': self.cabinets[0],
                'emergency_contact': {
                    'name': 'Sophie Dubois',
                    'relationship': 'Spouse',
                    'phone': '+33987654322'
                },
                'medical_history': {
                    'allergies': [],
                    'chronic_conditions': ['Diabète'],
                    'current_medications': ['Metformine']
                },
                'insurance_provider': 'AXA Santé',
                'insurance_number': 'AXA789456123'
            },
            {
                'first_name': 'Sophie',
                'last_name': 'Bernard',
                'date_of_birth': '1992-11-08',
                'gender': 'F',
                'phone_number': '+33123456791',
                'email': 'sophie.bernard@email.com',
                'address': '789 Boulevard Saint-Germain',
                'city': 'Paris',
                'postal_code': '75006',
                'country': 'France',
                'cabinet': self.cabinets[0],
                'emergency_contact': {
                    'name': 'Marc Bernard',
                    'relationship': 'Father',
                    'phone': '+33987654323'
                },
                'medical_history': {
                    'allergies': ['Latex'],
                    'chronic_conditions': [],
                    'current_medications': []
                },
                'insurance_provider': 'MGEN',
                'insurance_number': 'MGEN456789123'
            },
            
            # Cabinet 2 - Lyon
            {
                'first_name': 'Pierre',
                'last_name': 'Leroy',
                'date_of_birth': '1980-05-12',
                'gender': 'M',
                'phone_number': '+33456789012',
                'email': 'pierre.leroy@email.com',
                'address': '321 Rue de la République',
                'city': 'Lyon',
                'postal_code': '69001',
                'country': 'France',
                'cabinet': self.cabinets[1],
                'emergency_contact': {
                    'name': 'Claire Leroy',
                    'relationship': 'Spouse',
                    'phone': '+33987654324'
                },
                'medical_history': {
                    'allergies': ['Sulfamides'],
                    'chronic_conditions': ['Asthme'],
                    'current_medications': ['Ventoline']
                },
                'insurance_provider': 'Harmonie Mutuelle',
                'insurance_number': 'HM123789456'
            },
            
            # Cabinet 3 - Marseille
            {
                'first_name': 'Anne',
                'last_name': 'Rousseau',
                'date_of_birth': '1987-09-30',
                'gender': 'F',
                'phone_number': '+33412345678',
                'email': 'anne.rousseau@email.com',
                'address': '654 Avenue du Prado',
                'city': 'Marseille',
                'postal_code': '13008',
                'country': 'France',
                'cabinet': self.cabinets[2],
                'emergency_contact': {
                    'name': 'Thomas Rousseau',
                    'relationship': 'Spouse',
                    'phone': '+33987654325'
                },
                'medical_history': {
                    'allergies': [],
                    'chronic_conditions': [],
                    'current_medications': []
                },
                'insurance_provider': 'Mutuelle du Soleil',
                'insurance_number': 'MS456123789'
            }
        ]
        
        for data in patient_data:
            patient, created = Patient.objects.get_or_create(
                email=data['email'],
                defaults=data
            )
            if created:
                self.log(f"Created patient: {patient.full_name}")
            self.patients.append(patient)
            
            # Create medical history
            if created:
                MedicalHistory.objects.create(
                    patient=patient,
                    cabinet=patient.cabinet,
                    consultation_date=datetime.now().date(),
                    treating_dentist=random.choice([u for u in self.users if u.role == 'DENTIST' and u.cabinet == patient.cabinet]),
                    symptoms=['Consultation de routine'],
                    diagnosis='Bonne santé bucco-dentaire',
                    treatment_plan='Contrôle annuel',
                    notes='Patient en bonne santé',
                    is_resolved=True
                )
                
                # Create insurance record
                Insurance.objects.create(
                    patient=patient,
                    cabinet=patient.cabinet,
                    provider_name=data['insurance_provider'],
                    policy_number=data['insurance_number'],
                    group_number='GRP001',
                    policy_holder_name=patient.full_name,
                    relationship_to_patient='Self',
                    coverage_percentage=70.00,
                    annual_deductible=50.00,
                    annual_maximum=1000.00,
                    effective_date=datetime.now().date(),
                    expiry_date=datetime.now().date() + timedelta(days=365),
                    is_active=True
                )
                
                # Create patient consent
                PatientConsent.objects.create(
                    patient=patient,
                    cabinet=patient.cabinet,
                    consent_type='TREATMENT',
                    consent_date=datetime.now().date(),
                    is_active=True,
                    consent_text='J\'accepte les soins dentaires proposés',
                    patient_signed=True,
                    signature_date=datetime.now().date(),
                    signature_method='Digital',
                    witness_name='Dr. ' + random.choice([u for u in self.users if u.role == 'DENTIST' and u.cabinet == patient.cabinet]).last_name,
                    witness_signature=True,
                    expires_on=datetime.now().date() + timedelta(days=365)
                )
    
    def create_treatment_plans(self):
        """Create sample treatment plans"""
        self.log("Creating treatment plans...")
        
        for patient in self.patients:
            dentist = random.choice([u for u in self.users if u.role == 'DENTIST' and u.cabinet == patient.cabinet])
            
            # Create treatment plan
            treatment_plan = TreatmentPlan.objects.create(
                patient=patient,
                dentist=dentist,
                cabinet=patient.cabinet,
                title=f'Plan de traitement pour {patient.full_name}',
                description='Plan de traitement standard',
                diagnosis='Cavité dentaire',
                priority=random.choice(['LOW', 'NORMAL', 'HIGH', 'URGENT']),
                status=random.choice(['DRAFT', 'PROPOSED', 'APPROVED', 'IN_PROGRESS', 'COMPLETED'])
            )
            self.treatment_plans.append(treatment_plan)
            
            # Create treatment procedures
            procedures = [
                {
                    'name': 'Détartrage',
                    'description': 'Nettoyage complet des dents',
                    'ccam_code': CCAMCode.objects.filter(category='Soins', subcategory='Détartrage').first(),
                    'estimated_cost': 50.00,
                    'sequence_order': 1
                },
                {
                    'name': 'Obturation',
                    'description': 'Réparation de la cavité',
                    'ccam_code': CCAMCode.objects.filter(category='Soins', subcategory='Obturation').first(),
                    'estimated_cost': 80.00,
                    'sequence_order': 2
                }
            ]
            
            for proc_data in procedures:
                if proc_data['ccam_code']:
                    procedure = TreatmentProcedure.objects.create(
                        treatment_plan=treatment_plan,
                        cabinet=patient.cabinet,
                        name=proc_data['name'],
                        description=proc_data['description'],
                        ccam_code=proc_data['ccam_code'],
                        estimated_cost=proc_data['estimated_cost'],
                        sequence_order=proc_data['sequence_order'],
                        status=random.choice(['PLANNED', 'IN_PROGRESS', 'COMPLETED']),
                        planned_date=datetime.now().date() + timedelta(days=random.randint(1, 30))
                    )
                    
                    # Create treatment sessions
                    if procedure.status == 'COMPLETED':
                        TreatmentSession.objects.create(
                            procedure=procedure,
                            cabinet=patient.cabinet,
                            dentist=dentist,
                            session_date=datetime.now().date() - timedelta(days=random.randint(1, 10)),
                            start_time=datetime.now().time(),
                            end_time=(datetime.now() + timedelta(minutes=45)).time(),
                            duration_minutes=45,
                            progress_notes='Session de traitement réussie',
                            is_completed=True
                        )
                    
                    # Create prescriptions
                    if random.choice([True, False]):
                        Prescription.objects.create(
                            patient=patient,
                            dentist=dentist,
                            cabinet=patient.cabinet,
                            prescription_date=datetime.now().date(),
                            medication_name='Amoxicilline',
                            dosage='500mg 3x/jour',
                            duration_days=7,
                            instructions='Prendre avec les repas',
                            is_active=True
                        )
    
    def create_appointments(self):
        """Create sample appointments"""
        self.log("Creating appointments...")
        
        for patient in self.patients:
            dentist = random.choice([u for u in self.users if u.role == 'DENTIST' and u.cabinet == patient.cabinet])
            
            # Create time slots
            for i in range(random.randint(2, 5)):
                start_time = datetime.now() + timedelta(days=random.randint(1, 30), hours=random.randint(9, 16))
                end_time = start_time + timedelta(minutes=30)
                
                time_slot = TimeSlot.objects.create(
                    cabinet=patient.cabinet,
                    assigned_dentist=dentist,
                    start_time=start_time.time(),
                    end_time=end_time.time(),
                    date=start_time.date(),
                    is_available=False
                )
                
                # Create appointment
                appointment = Appointment.objects.create(
                    patient=patient,
                    dentist=dentist,
                    cabinet=patient.cabinet,
                    appointment_date=start_time.date(),
                    start_time=start_time.time(),
                    end_time=end_time.time(),
                    appointment_type=random.choice(['ROUTINE_CHECKUP', 'TREATMENT', 'EMERGENCY', 'FOLLOW_UP']),
                    status=random.choice(['SCHEDULED', 'CONFIRMED', 'COMPLETED', 'CANCELLED']),
                    priority=random.choice(['LOW', 'NORMAL', 'HIGH', 'URGENT']),
                    urgency_level=random.choice(['LOW', 'MEDIUM', 'HIGH']),
                    notes=f'Rendez-vous {i+1} pour {patient.full_name}'
                )
                
                # Create appointment reminder
                if appointment.status in ['SCHEDULED', 'CONFIRMED']:
                    AppointmentReminder.objects.create(
                        appointment=appointment,
                        cabinet=patient.cabinet,
                        reminder_type='EMAIL',
                        scheduled_for=start_time - timedelta(hours=24),
                        is_sent=False
                    )
                
                # Create waiting list entry if needed
                if random.choice([True, False]) and appointment.status == 'SCHEDULED':
                    WaitingList.objects.create(
                        patient=patient,
                        cabinet=patient.cabinet,
                        preferred_dentist=dentist,
                        urgency_level=random.choice(['LOW', 'MEDIUM', 'HIGH']),
                        notes='Patient en liste d\'attente',
                        is_active=True
                    )
    
    def create_invoices_and_payments(self):
        """Create sample invoices and payments"""
        self.log("Creating invoices and payments...")
        
        for treatment_plan in self.treatment_plans:
            if treatment_plan.status == 'COMPLETED':
                # Create invoice
                invoice = Invoice.objects.create(
                    patient=treatment_plan.patient,
                    treatment_plan=treatment_plan,
                    cabinet=treatment_plan.cabinet,
                    due_date=datetime.now().date() + timedelta(days=30),
                    subtotal=treatment_plan.estimated_total_cost or 150.00,
                    tax_rate=20.00,  # 20% tax
                    status=random.choice(['DRAFT', 'SENT', 'PAID', 'OVERDUE']),
                    notes=f'Facture pour le plan de traitement {treatment_plan.id}'
                )
                self.invoices.append(invoice)
                
                # Create invoice items
                for procedure in treatment_plan.procedures.all():
                    if procedure.ccam_code:
                        InvoiceItem.objects.create(
                            invoice=invoice,
                            cabinet=treatment_plan.cabinet,
                            description=procedure.name,
                            quantity=1,
                            unit_price=procedure.estimated_cost,
                            total_price=procedure.estimated_cost,
                            ccam_code=procedure.ccam_code.code
                        )
                
                # Create payment if invoice is paid
                if invoice.status == 'PAID':
                    Payment.objects.create(
                        invoice=invoice,
                        cabinet=treatment_plan.cabinet,
                        amount=invoice.total_amount,
                        payment_method=random.choice(['CASH', 'CHECK', 'CREDIT_CARD', 'DEBIT_CARD']),
                        payment_date=datetime.now().date(),
                        status='COMPLETED',
                        reference_number=f'PAY{random.randint(10000, 99999)}',
                        notes='Paiement reçu'
                    )
                
                # Create insurance claim
                if random.choice([True, False]):
                    insurance_record = treatment_plan.patient.insurance_records.first()
                    if insurance_record:
                        InsuranceClaim.objects.create(
                            patient=treatment_plan.patient,
                            treatment_plan=treatment_plan,
                            invoice=invoice,
                            cabinet=treatment_plan.cabinet,
                            insurance_provider=insurance_record.provider_name,
                            policy_number=insurance_record.policy_number,
                            group_number=insurance_record.group_number,
                            service_date=datetime.now().date(),
                            total_claimed=invoice.total_amount * 0.70,  # 70% coverage
                            status=random.choice(['DRAFT', 'SUBMITTED', 'PROCESSING', 'APPROVED', 'DENIED']),
                            notes='Demande de remboursement'
                        )
    
    def create_documents(self):
        """Create sample documents"""
        self.log("Creating documents...")
        
        for patient in self.patients:
            # Create patient documents
            doc_types = DocumentType.objects.all()
            
            for doc_type in random.sample(list(doc_types), random.randint(2, 4)):
                PatientDocument.objects.create(
                    patient=patient,
                    cabinet=patient.cabinet,
                    document_type=doc_type,
                    title=f'{doc_type.name} - {patient.full_name}',
                    description=f'Document {doc_type.name} pour le patient {patient.full_name}',
                    access_level=random.choice(['PUBLIC', 'PRIVATE', 'RESTRICTED']),
                    is_verified=random.choice([True, False]),
                    uploaded_date=datetime.now().date() - timedelta(days=random.randint(1, 30))
                )
            
            # Create treatment documents if patient has treatments
            if patient.treatment_plans.exists():
                for treatment_plan in patient.treatment_plans.all():
                    for procedure in treatment_plan.procedures.all():
                        if procedure.status == 'COMPLETED':
                            TreatmentDocument.objects.create(
                                treatment_procedure=procedure,
                                cabinet=patient.cabinet,
                                document_type=random.choice(doc_types),
                                title=f'Document de traitement - {procedure.name}',
                                description=f'Document relatif au traitement {procedure.name}',
                                access_level='PRIVATE',
                                is_verified=True,
                                document_date=procedure.sessions.first().session_date if procedure.sessions.exists() else datetime.now().date()
                            )
    
    def create_audit_logs(self):
        """Create sample audit logs"""
        self.log("Creating audit logs...")
        
        # Create audit logs for various actions
        actions = ['CREATE', 'UPDATE', 'DELETE', 'VIEW']
        models = ['Patient', 'Appointment', 'TreatmentPlan', 'Invoice']
        
        for _ in range(50):  # Create 50 sample audit logs
            user = random.choice(self.users) if self.users else None
            cabinet = random.choice(self.cabinets) if self.cabinets else None
            
            AuditLog.objects.create(
                cabinet=cabinet,
                user=user,
                action=random.choice(actions),
                model_name=random.choice(models),
                object_id=str(random.randint(1, 1000)),
                changes=json.dumps({'field': 'value'}),
                ip_address='127.0.0.1',
                user_agent='PostmanRuntime/7.32.3',
                timestamp=datetime.now() - timedelta(days=random.randint(1, 30))
            )
    
    def run_all(self):
        """Run all seeding operations"""
        self.log("🚀 Starting database seeding...")
        
        try:
            self.create_cabinets()
            self.create_users()
            self.create_ccam_codes()
            self.create_document_types()
            self.create_patients()
            self.create_treatment_plans()
            self.create_appointments()
            self.create_invoices_and_payments()
            self.create_documents()
            self.create_audit_logs()
            
            self.log("✅ Database seeding completed successfully!")
            self.log(f"📊 Created {len(self.cabinets)} cabinets")
            self.log(f"👥 Created {len(self.users)} users")
            self.log(f"👨‍⚕️ Created {len(self.patients)} patients")
            self.log(f"🦷 Created {len(self.treatment_plans)} treatment plans")
            self.log(f"💰 Created {len(self.invoices)} invoices")
            
        except Exception as e:
            self.log(f"❌ Error during seeding: {str(e)}")
            raise

def main():
    """Main function"""
    print("🌱 Dental Management System - Database Seeding")
    print("=" * 50)
    
    seeder = DatabaseSeeder()
    seeder.run_all()
    
    print("\n🎉 Your database is now populated with sample data!")
    print("You can now test your API with realistic data.")
    print("\n🔑 Default credentials:")
    print("   Admin: admin / admin123")
    print("   Dentist: dr.dupont / password123")
    print("   Secretary: secretary.paris / password123")

if __name__ == "__main__":
    main()
