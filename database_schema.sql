-- =====================================================
-- Multi-Tenant Dental Practice Management System
-- PostgreSQL Database Schema - CORRECTED VERSION
-- =====================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- ENUM TYPES
-- =====================================================

-- User roles
CREATE TYPE user_role AS ENUM (
    'DENTIST',
    'SECRETARY', 
    'ASSISTANT',
    'PATIENT',
    'ADMIN'
);

-- Appointment types
CREATE TYPE appointment_type AS ENUM (
    'URGENT',
    'CHECK_UP',
    'TREATMENT',
    'FOLLOW_UP',
    'CONSULTATION',
    'EMERGENCY'
);

-- Appointment status
CREATE TYPE appointment_status AS ENUM (
    'SCHEDULED',
    'CONFIRMED',
    'IN_PROGRESS',
    'COMPLETED',
    'CANCELLED',
    'NO_SHOW'
);

-- Invoice status
CREATE TYPE invoice_status AS ENUM (
    'DRAFT',
    'SENT',
    'PAID',
    'OVERDUE',
    'CANCELLED',
    'PARTIALLY_PAID'
);

-- Payment methods
CREATE TYPE payment_method AS ENUM (
    'CASH',
    'CARD',
    'TRANSFER',
    'CHECK',
    'INSURANCE',
    'THIRD_PARTY'
);

-- Payment status
CREATE TYPE payment_status AS ENUM (
    'PENDING',
    'PROCESSED',
    'FAILED',
    'REFUNDED',
    'CANCELLED'
);

-- Treatment plan status
CREATE TYPE treatment_plan_status AS ENUM (
    'DRAFT',
    'PROPOSED',
    'APPROVED',
    'IN_PROGRESS',
    'COMPLETED',
    'CANCELLED'
);

-- Treatment status
CREATE TYPE treatment_status AS ENUM (
    'PLANNED',
    'IN_PROGRESS',
    'COMPLETED',
    'CANCELLED',
    'ON_HOLD'
);

-- Document types
CREATE TYPE document_type AS ENUM (
    'RADIOGRAPH',
    'PRESCRIPTION',
    'CONSENT_FORM',
    'MEDICAL_RECORD',
    'INSURANCE_CARD',
    'TREATMENT_PLAN',
    'INVOICE',
    'OTHER'
);

-- =====================================================
-- CORE TABLES
-- =====================================================

-- Dental practice (tenant) table
CREATE TABLE core_cabinet (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(200) NOT NULL UNIQUE,
    slug VARCHAR(200) NOT NULL UNIQUE,
    address TEXT,
    city VARCHAR(100),
    postal_code VARCHAR(20),
    country VARCHAR(100) DEFAULT 'France',
    phone VARCHAR(20),
    email VARCHAR(255),
    website VARCHAR(255),
    specialties JSONB, -- Store specialties as JSON array
    business_hours JSONB, -- Store business hours as JSON
    timezone VARCHAR(50) DEFAULT 'Europe/Paris',
    currency VARCHAR(3) DEFAULT 'EUR',
    hds BOOLEAN DEFAULT FALSE, -- Health Data Storage compliance
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Users table (extends Django's auth_user)
CREATE TABLE authentication_user (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    username VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(128) NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    email VARCHAR(254) UNIQUE,
    role user_role NOT NULL DEFAULT 'PATIENT',
    phone_number VARCHAR(20),
    date_of_birth DATE,
    gender VARCHAR(10),
    license_number VARCHAR(100), -- For dentists
    specialties JSONB, -- For dentists
    education TEXT,
    experience_years INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_staff BOOLEAN DEFAULT FALSE,
    is_superuser BOOLEAN DEFAULT FALSE,
    last_login TIMESTAMP WITH TIME ZONE,
    last_login_ip INET,
    failed_login_attempts INTEGER DEFAULT 0,
    locked_until TIMESTAMP WITH TIME ZONE,
    date_joined TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- User profiles (additional user information)
CREATE TABLE authentication_user_profile (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES authentication_user(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    emergency_contact_name VARCHAR(200),
    emergency_contact_phone VARCHAR(20),
    emergency_contact_relationship VARCHAR(100),
    address TEXT,
    city VARCHAR(100),
    postal_code VARCHAR(20),
    country VARCHAR(100),
    preferred_language VARCHAR(10) DEFAULT 'fr',
    communication_preferences JSONB,
    blood_type VARCHAR(5),
    allergies JSONB,
    medical_conditions JSONB,
    medications JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- User sessions for tracking active sessions
CREATE TABLE authentication_user_session (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES authentication_user(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    session_key VARCHAR(40) NOT NULL,
    ip_address INET,
    user_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Patients table
CREATE TABLE patients_patient (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    user_id UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    patient_number VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10),
    phone_number VARCHAR(20),
    email VARCHAR(255),
    address TEXT,
    city VARCHAR(100),
    postal_code VARCHAR(20),
    country VARCHAR(100) DEFAULT 'France',
    emergency_contact_name VARCHAR(200),
    emergency_contact_phone VARCHAR(20),
    emergency_contact_relationship VARCHAR(100),
    blood_type VARCHAR(5),
    allergies JSONB,
    medical_conditions JSONB,
    current_medications JSONB,
    dental_insurance_provider VARCHAR(200),
    insurance_policy_number VARCHAR(100),
    insurance_group_number VARCHAR(100),
    insurance_expiry_date DATE,
    preferred_language VARCHAR(10) DEFAULT 'fr',
    communication_preferences JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Medical history records
CREATE TABLE patients_medical_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    diagnosis TEXT,
    symptoms JSONB,
    treatment_plan TEXT,
    medications_prescribed JSONB,
    tooth_numbers JSONB,
    procedure_type VARCHAR(100),
    ccam_code VARCHAR(20),
    treating_dentist_id UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    consultation_date DATE NOT NULL,
    follow_up_date DATE,
    notes TEXT,
    is_resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Insurance information
CREATE TABLE patients_insurance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    provider_name VARCHAR(200) NOT NULL,
    policy_number VARCHAR(100) NOT NULL,
    group_number VARCHAR(100),
    policy_holder_name VARCHAR(200),
    relationship_to_patient VARCHAR(100),
    coverage_percentage DECIMAL(5,2),
    annual_deductible DECIMAL(10,2),
    annual_maximum DECIMAL(10,2),
    effective_date DATE NOT NULL,
    expiry_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Patient consents
CREATE TABLE patients_patient_consent (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    consent_type VARCHAR(100) NOT NULL,
    consent_text TEXT NOT NULL,
    consent_date DATE NOT NULL,
    patient_signed BOOLEAN DEFAULT FALSE,
    signature_date DATE,
    signature_method VARCHAR(50),
    witness_name VARCHAR(200),
    witness_signature BOOLEAN DEFAULT FALSE,
    expires_on DATE,
    is_active BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Time slots for appointments
CREATE TABLE appointments_time_slot (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    duration_minutes INTEGER NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    is_recurring BOOLEAN DEFAULT FALSE,
    recurring_days JSONB,
    recurring_start_date DATE,
    recurring_end_date DATE,
    assigned_dentist_id UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Appointments table
CREATE TABLE appointments_appointment (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    dentist_id UUID REFERENCES authentication_user(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    appointment_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    appointment_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'SCHEDULED',
    priority VARCHAR(20) DEFAULT 'NORMAL',
    urgency_level VARCHAR(20) DEFAULT 'LOW',
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Appointment reminders
CREATE TABLE appointments_appointment_reminder (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    appointment_id UUID REFERENCES appointments_appointment(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    reminder_type VARCHAR(20) NOT NULL, -- 'SMS', 'EMAIL', 'BOTH'
    scheduled_for TIMESTAMP WITH TIME ZONE NOT NULL,
    sent_at TIMESTAMP WITH TIME ZONE,
    is_sent BOOLEAN DEFAULT FALSE,
    is_delivered BOOLEAN DEFAULT FALSE,
    delivery_status VARCHAR(50),
    message_content TEXT,
    recipient VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Waiting list for appointments
CREATE TABLE appointments_waiting_list (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    preferred_dentist_id UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    urgency_level VARCHAR(20) DEFAULT 'LOW',
    notes TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- CCAM codes for French dental procedures
CREATE TABLE treatments_ccam_code (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100),
    subcategory VARCHAR(100),
    base_price DECIMAL(10,2),
    insurance_coverage DECIMAL(5,2) DEFAULT 100.00,
    duration_minutes INTEGER NOT NULL,
    complexity_level VARCHAR(20) DEFAULT 'MEDIUM',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Treatment plans
CREATE TABLE treatments_treatment_plan (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    dentist_id UUID REFERENCES authentication_user(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    diagnosis TEXT,
    status VARCHAR(50) DEFAULT 'DRAFT',
    priority VARCHAR(20) DEFAULT 'NORMAL',
    created_date DATE NOT NULL,
    proposed_start_date DATE,
    estimated_completion_date DATE,
    actual_completion_date DATE,
    estimated_total_cost DECIMAL(10,2),
    insurance_coverage DECIMAL(10,2) DEFAULT 100.00,
    patient_responsibility DECIMAL(10,2),
    notes TEXT,
    is_approved_by_patient BOOLEAN DEFAULT FALSE,
    approval_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Treatment procedures within plans
CREATE TABLE treatments_treatment_procedure (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    treatment_plan_id UUID REFERENCES treatments_treatment_plan(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    ccam_code_id UUID REFERENCES treatments_ccam_code(id) ON DELETE SET NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    tooth_numbers JSONB,
    quadrant VARCHAR(20),
    status VARCHAR(50) DEFAULT 'PLANNED',
    sequence_order INTEGER DEFAULT 1,
    planned_date DATE,
    scheduled_date DATE,
    completed_date DATE,
    estimated_cost DECIMAL(10,2),
    actual_cost DECIMAL(10,2),
    anesthesia_type VARCHAR(100),
    medications_required JSONB,
    contraindications JSONB,
    notes TEXT,
    post_procedure_instructions TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Treatment sessions
CREATE TABLE treatments_treatment_session (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    procedure_id UUID REFERENCES treatments_treatment_procedure(id) ON DELETE CASCADE,
    appointment_id UUID REFERENCES appointments_appointment(id) ON DELETE SET NULL,
    dentist_id UUID REFERENCES authentication_user(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    session_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    duration_minutes INTEGER,
    progress_notes TEXT,
    complications TEXT,
    next_steps TEXT,
    materials_used JSONB,
    equipment_used JSONB,
    patient_response VARCHAR(50),
    patient_feedback TEXT,
    is_completed BOOLEAN DEFAULT FALSE,
    completion_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Prescriptions
CREATE TABLE treatments_prescription (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    dentist_id UUID REFERENCES authentication_user(id) ON DELETE CASCADE,
    treatment_procedure_id UUID REFERENCES treatments_treatment_procedure(id) ON DELETE SET NULL,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    prescription_date DATE NOT NULL,
    expiry_date DATE,
    medication_name VARCHAR(200) NOT NULL,
    dosage VARCHAR(100),
    duration_days INTEGER,
    instructions TEXT,
    warnings TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    is_dispensed BOOLEAN DEFAULT FALSE,
    dispensed_date DATE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Invoices
CREATE TABLE billing_invoice (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_number VARCHAR(20) UNIQUE NOT NULL,
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    treatment_plan_id UUID REFERENCES treatments_treatment_plan(id) ON DELETE SET NULL,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    payment_terms VARCHAR(100),
    subtotal DECIMAL(10,2) NOT NULL,
    tax_rate DECIMAL(5,2) DEFAULT 0.00,
    tax_amount DECIMAL(10,2) DEFAULT 0.00,
    discount_rate DECIMAL(5,2) DEFAULT 0.00,
    discount_amount DECIMAL(10,2) DEFAULT 0.00,
    total_amount DECIMAL(10,2) NOT NULL,
    insurance_provider VARCHAR(200),
    insurance_policy_number VARCHAR(100),
    insurance_coverage DECIMAL(10,2) DEFAULT 0.00,
    insurance_amount DECIMAL(10,2) DEFAULT 0.00,
    patient_responsibility DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) DEFAULT 'DRAFT',
    sent_date DATE,
    paid_date DATE,
    notes TEXT,
    internal_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Invoice items
CREATE TABLE billing_invoiceitem (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_id UUID REFERENCES billing_invoice(id) ON DELETE CASCADE,
    treatment_procedure_id UUID REFERENCES treatments_treatment_procedure(id) ON DELETE SET NULL,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    quantity INTEGER DEFAULT 1,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    ccam_code VARCHAR(20),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Payments
CREATE TABLE billing_payment (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_id UUID REFERENCES billing_invoice(id) ON DELETE CASCADE,
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    payment_date DATE NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    method VARCHAR(50) NOT NULL,
    reference_number VARCHAR(100) UNIQUE,
    status VARCHAR(50) DEFAULT 'PENDING',
    processed_date DATE,
    check_number VARCHAR(50),
    card_last_four VARCHAR(4),
    transaction_id VARCHAR(100),
    insurance_provider VARCHAR(200),
    insurance_claim_number VARCHAR(100),
    third_party_name VARCHAR(200),
    third_party_reference VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Insurance claims
CREATE TABLE billing_insuranceclaim (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    treatment_plan_id UUID REFERENCES treatments_treatment_plan(id) ON DELETE SET NULL,
    invoice_id UUID REFERENCES billing_invoice(id) ON DELETE SET NULL,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    insurance_provider VARCHAR(200) NOT NULL,
    policy_number VARCHAR(100) NOT NULL,
    group_number VARCHAR(100),
    claim_number VARCHAR(100) UNIQUE NOT NULL,
    claim_date DATE NOT NULL,
    service_date DATE NOT NULL,
    total_claimed DECIMAL(10,2) NOT NULL,
    approved_amount DECIMAL(10,2) DEFAULT 0.00,
    denied_amount DECIMAL(10,2) DEFAULT 0.00,
    patient_responsibility DECIMAL(10,2) DEFAULT 0.00,
    status VARCHAR(50) DEFAULT 'SUBMITTED',
    submitted_date DATE,
    response_date DATE,
    response_notes TEXT,
    denial_reason TEXT,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Stock/inventory items
CREATE TABLE stock_item (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    sku VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    supplier VARCHAR(200),
    quantity INTEGER DEFAULT 0,
    reorder_level INTEGER DEFAULT 10,
    unit_price DECIMAL(10,2),
    total_value DECIMAL(10,2),
    expiry_date DATE,
    location VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Document types
CREATE TABLE documents_document_type (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    category VARCHAR(100),
    is_required BOOLEAN DEFAULT FALSE,
    retention_years INTEGER DEFAULT 10,
    allowed_extensions JSONB,
    max_file_size_mb INTEGER DEFAULT 10,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Patient documents
CREATE TABLE documents_patient_document (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    document_type_id UUID REFERENCES documents_document_type(id) ON DELETE RESTRICT,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    file_path VARCHAR(500) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    file_extension VARCHAR(20),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    tags JSONB,
    document_date DATE,
    uploaded_date DATE NOT NULL,
    expiry_date DATE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_public BOOLEAN DEFAULT FALSE,
    access_level VARCHAR(20) DEFAULT 'STAFF',
    uploaded_by UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Treatment documents
CREATE TABLE documents_treatment_document (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    treatment_procedure_id UUID REFERENCES treatments_treatment_procedure(id) ON DELETE CASCADE,
    document_type_id UUID REFERENCES documents_document_type(id) ON DELETE RESTRICT,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    file_path VARCHAR(500) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_size BIGINT NOT NULL,
    file_extension VARCHAR(20),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    tags JSONB,
    document_date DATE,
    uploaded_date DATE NOT NULL,
    expiry_date DATE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_public BOOLEAN DEFAULT FALSE,
    access_level VARCHAR(20) DEFAULT 'STAFF',
    uploaded_by UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Document consents
CREATE TABLE documents_document_consent (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    patient_id UUID REFERENCES patients_patient(id) ON DELETE CASCADE,
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    consent_type VARCHAR(100) NOT NULL,
    consent_text TEXT NOT NULL,
    consent_date DATE NOT NULL,
    patient_signed BOOLEAN DEFAULT FALSE,
    signature_date DATE,
    signature_method VARCHAR(50),
    scope_description TEXT,
    third_parties JSONB,
    expires_on DATE,
    is_active BOOLEAN DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Audit logs for compliance
CREATE TABLE core_audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE,
    user_id UUID REFERENCES authentication_user(id) ON DELETE SET NULL,
    action VARCHAR(20) NOT NULL, -- 'CREATE', 'UPDATE', 'DELETE', 'VIEW'
    model_name VARCHAR(100) NOT NULL,
    object_id VARCHAR(255),
    object_repr VARCHAR(200),
    changes JSONB,
    ip_address INET,
    user_agent TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- System settings per cabinet
CREATE TABLE core_system_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cabinet_id UUID REFERENCES core_cabinet(id) ON DELETE CASCADE UNIQUE,
    appointment_duration_default INTEGER DEFAULT 30,
    appointment_reminder_hours INTEGER DEFAULT 24,
    email_notifications BOOLEAN DEFAULT TRUE,
    sms_notifications BOOLEAN DEFAULT TRUE,
    session_timeout INTEGER DEFAULT 30,
    max_login_attempts INTEGER DEFAULT 5,
    data_retention_years INTEGER DEFAULT 10,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

-- Cabinet indexes
CREATE INDEX idx_cabinet_slug ON core_cabinet(slug);
CREATE INDEX idx_cabinet_active ON core_cabinet(is_active);

-- User indexes
CREATE INDEX idx_user_cabinet ON authentication_user(cabinet_id);
CREATE INDEX idx_user_role ON authentication_user(role);
CREATE INDEX idx_user_username ON authentication_user(username);
CREATE INDEX idx_user_email ON authentication_user(email);
CREATE INDEX idx_user_active ON authentication_user(is_active);

-- Patient indexes
CREATE INDEX idx_patient_cabinet ON patients_patient(cabinet_id);
CREATE INDEX idx_patient_number ON patients_patient(patient_number);
CREATE INDEX idx_patient_name ON patients_patient(last_name, first_name);
CREATE INDEX idx_patient_email ON patients_patient(email);
CREATE INDEX idx_patient_phone ON patients_patient(phone_number);
CREATE INDEX idx_patient_active ON patients_patient(is_active);

-- Appointment indexes
CREATE INDEX idx_appointment_cabinet ON appointments_appointment(cabinet_id);
CREATE INDEX idx_appointment_patient ON appointments_appointment(patient_id);
CREATE INDEX idx_appointment_dentist ON appointments_appointment(dentist_id);
CREATE INDEX idx_appointment_date ON appointments_appointment(appointment_date);
CREATE INDEX idx_appointment_status ON appointments_appointment(status);
CREATE INDEX idx_appointment_type ON appointments_appointment(appointment_type);

-- Time slot indexes
CREATE INDEX idx_time_slot_cabinet ON appointments_time_slot(cabinet_id);
CREATE INDEX idx_time_slot_dentist ON appointments_time_slot(assigned_dentist_id);
CREATE INDEX idx_time_slot_available ON appointments_time_slot(is_available);

-- Appointment reminder indexes
CREATE INDEX idx_appointment_reminder_cabinet ON appointments_appointment_reminder(cabinet_id);
CREATE INDEX idx_appointment_reminder_appointment ON appointments_appointment_reminder(appointment_id);
CREATE INDEX idx_appointment_reminder_scheduled ON appointments_appointment_reminder(scheduled_for);

-- Waiting list indexes
CREATE INDEX idx_waiting_list_cabinet ON appointments_waiting_list(cabinet_id);
CREATE INDEX idx_waiting_list_patient ON appointments_waiting_list(patient_id);
CREATE INDEX idx_waiting_list_dentist ON appointments_waiting_list(preferred_dentist_id);

-- Treatment indexes
CREATE INDEX idx_treatment_plan_cabinet ON treatments_treatment_plan(cabinet_id);
CREATE INDEX idx_treatment_plan_patient ON treatments_treatment_plan(patient_id);
CREATE INDEX idx_treatment_plan_status ON treatments_treatment_plan(status);

CREATE INDEX idx_treatment_procedure_cabinet ON treatments_treatment_procedure(cabinet_id);
CREATE INDEX idx_treatment_procedure_plan ON treatments_treatment_procedure(treatment_plan_id);
CREATE INDEX idx_treatment_procedure_status ON treatments_treatment_procedure(status);

-- Invoice indexes
CREATE INDEX idx_invoice_cabinet ON billing_invoice(cabinet_id);
CREATE INDEX idx_invoice_patient ON billing_invoice(patient_id);
CREATE INDEX idx_invoice_number ON billing_invoice(invoice_number);
CREATE INDEX idx_invoice_status ON billing_invoice(status);
CREATE INDEX idx_invoice_date ON billing_invoice(issue_date);

-- Payment indexes
CREATE INDEX idx_payment_cabinet ON billing_payment(cabinet_id);
CREATE INDEX idx_payment_invoice ON billing_payment(invoice_id);
CREATE INDEX idx_payment_date ON billing_payment(payment_date);
CREATE INDEX idx_payment_status ON billing_payment(status);

-- Document indexes
CREATE INDEX idx_patient_document_cabinet ON documents_patient_document(cabinet_id);
CREATE INDEX idx_patient_document_patient ON documents_patient_document(patient_id);
CREATE INDEX idx_patient_document_type ON documents_patient_document(document_type_id);

CREATE INDEX idx_treatment_document_cabinet ON documents_treatment_document(cabinet_id);
CREATE INDEX idx_treatment_document_procedure ON documents_treatment_document(treatment_procedure_id);

-- Document consent indexes
CREATE INDEX idx_document_consent_cabinet ON documents_document_consent(cabinet_id);
CREATE INDEX idx_document_consent_patient ON documents_document_consent(patient_id);
CREATE INDEX idx_document_consent_type ON documents_document_consent(consent_type);

-- Audit log indexes
CREATE INDEX idx_audit_log_cabinet ON core_audit_log(cabinet_id);
CREATE INDEX idx_audit_log_user ON core_audit_log(user_id);
CREATE INDEX idx_audit_log_timestamp ON core_audit_log(timestamp);
CREATE INDEX idx_audit_log_action ON core_audit_log(action);
CREATE INDEX idx_audit_log_model ON core_audit_log(model_name);

-- =====================================================
-- CONSTRAINTS AND VALIDATIONS
-- =====================================================

-- Ensure appointment times are valid
ALTER TABLE appointments_appointment ADD CONSTRAINT chk_appointment_times 
    CHECK (start_time < end_time);

-- Ensure patient is not under 0 years old
ALTER TABLE patients_patient ADD CONSTRAINT chk_patient_age 
    CHECK (date_of_birth <= CURRENT_DATE);

-- Ensure invoice amounts are positive
ALTER TABLE billing_invoice ADD CONSTRAINT chk_invoice_amounts 
    CHECK (subtotal >= 0 AND tax_amount >= 0 AND discount_amount >= 0 AND total_amount >= 0);

-- Ensure payment amounts are positive
ALTER TABLE billing_payment ADD CONSTRAINT chk_payment_amount 
    CHECK (amount > 0);

-- Ensure stock quantities are non-negative
ALTER TABLE stock_item ADD CONSTRAINT chk_stock_quantity 
    CHECK (quantity >= 0);

-- Ensure file sizes are positive
ALTER TABLE documents_patient_document ADD CONSTRAINT chk_file_size 
    CHECK (file_size > 0);

ALTER TABLE documents_treatment_document ADD CONSTRAINT chk_treatment_file_size 
    CHECK (file_size > 0);

-- =====================================================
-- TRIGGERS FOR AUTOMATIC UPDATES
-- =====================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at trigger to all tables
CREATE TRIGGER update_cabinet_updated_at BEFORE UPDATE ON core_cabinet FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_auth_user_updated_at BEFORE UPDATE ON authentication_user FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_user_profile_updated_at BEFORE UPDATE ON authentication_user_profile FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_patient_updated_at BEFORE UPDATE ON patients_patient FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_appointment_updated_at BEFORE UPDATE ON appointments_appointment FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_treatment_plan_updated_at BEFORE UPDATE ON treatments_treatment_plan FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_invoice_updated_at BEFORE UPDATE ON billing_invoice FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_payment_updated_at BEFORE UPDATE ON billing_payment FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- SAMPLE DATA INSERTION
-- =====================================================

-- Insert sample CCAM codes
INSERT INTO treatments_ccam_code (code, description, category, subcategory, base_price, insurance_coverage, duration_minutes, complexity_level) VALUES
('DZQP001', 'Consultation de prévention', 'Consultation', 'Prévention', 23.00, 70.00, 15, 'LOW'),
('DZQP002', 'Consultation de contrôle', 'Consultation', 'Contrôle', 23.00, 70.00, 15, 'LOW'),
('DZQP003', 'Consultation d''urgence', 'Consultation', 'Urgence', 28.92, 70.00, 20, 'MEDIUM'),
('DZQP004', 'Détartrage complet', 'Soins', 'Détartrage', 28.92, 70.00, 20, 'LOW'),
('DZQP005', 'Surfaçage radiculaire', 'Soins', 'Parodontologie', 115.46, 70.00, 60, 'MEDIUM'),
('DZQP006', 'Extraction dentaire simple', 'Chirurgie', 'Extraction', 28.92, 70.00, 30, 'MEDIUM'),
('DZQP007', 'Extraction dentaire complexe', 'Chirurgie', 'Extraction', 115.46, 70.00, 60, 'HIGH'),
('DZQP008', 'Dévitalisation', 'Endodontie', 'Dévitalisation', 115.46, 70.00, 60, 'HIGH'),
('DZQP009', 'Obturation composite', 'Soins', 'Obturation', 28.92, 70.00, 30, 'MEDIUM'),
('DZQP010', 'Couronne céramo-métallique', 'Prothèse', 'Couronne', 280.00, 70.00, 120, 'VERY_HIGH');

-- Insert sample document types
INSERT INTO documents_document_type (name, code, description, category, is_required, retention_years, allowed_extensions, max_file_size_mb) VALUES
('Radiographie', 'RADIO', 'Radiographie dentaire', 'Imagerie', TRUE, 10, '["jpg", "jpeg", "png", "dcm"]', 20),
('Prescription', 'PRESC', 'Prescription médicale', 'Médical', TRUE, 10, '["pdf", "jpg", "jpeg"]', 10),
('Formulaire de consentement', 'CONSENT', 'Consentement éclairé', 'Administratif', TRUE, 10, '["pdf", "jpg", "jpeg"]', 5),
('Dossier médical', 'MEDICAL', 'Dossier médical complet', 'Médical', TRUE, 10, '["pdf", "doc", "docx"]', 50),
('Carte d''assurance', 'INSURANCE', 'Carte d''assurance maladie', 'Administratif', FALSE, 5, '["jpg", "jpeg", "png", "pdf"]', 5),
('Plan de traitement', 'TREATMENT', 'Plan de traitement détaillé', 'Médical', TRUE, 10, '["pdf", "doc", "docx"]', 10),
('Facture', 'INVOICE', 'Facture de soins', 'Administratif', TRUE, 10, '["pdf"]', 5);

-- =====================================================
-- SECURITY AND PRIVACY FEATURES
-- =====================================================

-- Row Level Security (RLS) for multi-tenancy
ALTER TABLE authentication_user ENABLE ROW LEVEL SECURITY;
ALTER TABLE patients_patient ENABLE ROW LEVEL SECURITY;
ALTER TABLE appointments_appointment ENABLE ROW LEVEL SECURITY;
ALTER TABLE treatments_treatment_plan ENABLE ROW LEVEL SECURITY;
ALTER TABLE billing_invoice ENABLE ROW LEVEL SECURITY;
ALTER TABLE billing_payment ENABLE ROW LEVEL SECURITY;
ALTER TABLE patients_medical_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents_patient_document ENABLE ROW LEVEL SECURITY;

-- Create policies for each table (example for patient table)
CREATE POLICY patient_cabinet_isolation ON patients_patient
    FOR ALL USING (cabinet_id = current_setting('app.current_cabinet_id')::UUID);

-- Grant appropriate permissions
GRANT USAGE ON SCHEMA public TO dental_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO dental_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO dental_app;

-- =====================================================
-- COMMENTS FOR DOCUMENTATION
-- =====================================================

COMMENT ON TABLE core_cabinet IS 'Dental practice (tenant) information for multi-tenancy';
COMMENT ON TABLE authentication_user IS 'System users with role-based access control';
COMMENT ON TABLE patients_patient IS 'Patient records with medical information';
COMMENT ON TABLE appointments_appointment IS 'Patient appointments and scheduling';
COMMENT ON TABLE treatments_treatment_plan IS 'Comprehensive treatment plans for patients';
COMMENT ON TABLE billing_invoice IS 'Billing and invoicing for services';
COMMENT ON TABLE billing_payment IS 'Payment tracking and processing';
COMMENT ON TABLE patients_medical_history IS 'Patient medical history and records';
COMMENT ON TABLE documents_patient_document IS 'Patient-related document storage';
COMMENT ON TABLE core_audit_log IS 'Audit trail for compliance and security';

COMMENT ON COLUMN core_cabinet.hds IS 'Health Data Storage compliance flag';
COMMENT ON COLUMN patients_patient.patient_number IS 'Internal patient identifier';
COMMENT ON COLUMN appointments_appointment.priority IS '1=Low, 2=Medium, 3=High, 4=Emergency';
COMMENT ON COLUMN billing_invoice.invoice_number IS 'Unique invoice identifier';
COMMENT ON COLUMN billing_payment.reference_number IS 'Payment reference for tracking';

-- =====================================================
-- SCHEMA COMPLETION
-- =====================================================

-- Verify schema creation
SELECT 'Schema created successfully' as status;

-- Display table count
SELECT COUNT(*) as total_tables FROM information_schema.tables 
WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
