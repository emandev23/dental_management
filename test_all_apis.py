#!/usr/bin/env python3
"""
Comprehensive API Testing Script for Dental Management System
Tests all endpoints to ensure they work properly for React frontend integration
"""
import requests
import json
import time
from datetime import datetime, timedelta
import sys

# Configuration
BASE_URL = "http://localhost:8000"
API_TOKEN = None  # Will be set after login

# Test results storage
test_results = {
    "passed": 0,
    "failed": 0,
    "errors": []
}

def log_test(name, status, details=""):
    """Log test results"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    if status == "PASS":
        print(f"✅ [{timestamp}] {name}: PASS")
        test_results["passed"] += 1
    else:
        print(f"❌ [{timestamp}] {name}: FAIL - {details}")
        test_results["failed"] += 1
        test_results["errors"].append(f"{name}: {details}")

def get_headers():
    """Get headers with authentication"""
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    if API_TOKEN:
        headers["Authorization"] = f"Token {API_TOKEN}"
    return headers

def test_authentication():
    """Test authentication endpoints"""
    print("\n🔐 TESTING AUTHENTICATION ENDPOINTS")
    print("=" * 50)
    
    # Test login
    try:
        login_data = {
            "email": "admin",  # Using username instead of email
            "password": "admin123"
        }
        response = requests.post(f"{BASE_URL}/api/auth/login/", json=login_data, headers=get_headers())
        
        if response.status_code == 200:
            data = response.json()
            global API_TOKEN
            API_TOKEN = data.get('token')
            if API_TOKEN:
                log_test("Login", "PASS", f"Token received: {API_TOKEN[:20]}...")
            else:
                log_test("Login", "FAIL", "No token in response")
        else:
            log_test("Login", "FAIL", f"Status: {response.status_code}, Response: {response.text}")
    except Exception as e:
        log_test("Login", "FAIL", f"Exception: {str(e)}")
    
    # Test get current user
    try:
        response = requests.get(f"{BASE_URL}/api/auth/users/me/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            log_test("Get Current User", "PASS", f"User: {data.get('email', 'N/A')}")
        else:
            log_test("Get Current User", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Current User", "FAIL", f"Exception: {str(e)}")

def test_patients_api():
    """Test patients endpoints"""
    print("\n👥 TESTING PATIENTS ENDPOINTS")
    print("=" * 50)
    
    # Test get patients list
    try:
        response = requests.get(f"{BASE_URL}/api/patients/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Patients List", "PASS", f"Found {count} patients")
        else:
            log_test("Get Patients List", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Patients List", "FAIL", f"Exception: {str(e)}")
    
    # Test create patient
    try:
        patient_data = {
            "first_name": "Test",
            "last_name": "Patient",
            "date_of_birth": "1990-01-01",
            "gender": "M",
            "phone_number": "+33123456789",
            "email": "test.patient@email.com",
            "address": "123 Test St",
            "city": "Paris",
            "postal_code": "75001",
            "country": "France",
            "emergency_contact_name": "Emergency Contact",
            "emergency_contact_phone": "+33987654321",
            "emergency_contact_relationship": "Spouse"
        }
        response = requests.post(f"{BASE_URL}/api/patients/", json=patient_data, headers=get_headers())
        if response.status_code == 201:
            data = response.json()
            patient_id = data.get('id')
            log_test("Create Patient", "PASS", f"Patient created with ID: {patient_id}")
            
            # Test get patient detail
            response = requests.get(f"{BASE_URL}/api/patients/{patient_id}/", headers=get_headers())
            if response.status_code == 200:
                log_test("Get Patient Detail", "PASS", f"Patient retrieved: {data.get('first_name')} {data.get('last_name')}")
            else:
                log_test("Get Patient Detail", "FAIL", f"Status: {response.status_code}")
        else:
            log_test("Create Patient", "FAIL", f"Status: {response.status_code}, Response: {response.text}")
    except Exception as e:
        log_test("Create Patient", "FAIL", f"Exception: {str(e)}")

def test_appointments_api():
    """Test appointments endpoints"""
    print("\n📅 TESTING APPOINTMENTS ENDPOINTS")
    print("=" * 50)
    
    # Test get appointments list
    try:
        response = requests.get(f"{BASE_URL}/api/appointments/appointments/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Appointments List", "PASS", f"Found {count} appointments")
        else:
            log_test("Get Appointments List", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Appointments List", "FAIL", f"Exception: {str(e)}")
    
    # Test get timeslots
    try:
        response = requests.get(f"{BASE_URL}/api/appointments/time-slots/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Timeslots", "PASS", f"Found {count} timeslots")
        else:
            log_test("Get Timeslots", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Timeslots", "FAIL", f"Exception: {str(e)}")

def test_treatments_api():
    """Test treatments endpoints"""
    print("\n🦷 TESTING TREATMENTS ENDPOINTS")
    print("=" * 50)
    
    # Test get treatment plans
    try:
        response = requests.get(f"{BASE_URL}/api/treatments/treatment-plans/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Treatment Plans", "PASS", f"Found {count} treatment plans")
        else:
            log_test("Get Treatment Plans", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Treatment Plans", "FAIL", f"Exception: {str(e)}")
    
    # Test get procedures
    try:
        response = requests.get(f"{BASE_URL}/api/treatments/procedures/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Procedures", "PASS", f"Found {count} procedures")
        else:
            log_test("Get Procedures", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Procedures", "FAIL", f"Exception: {str(e)}")

def test_billing_api():
    """Test billing endpoints"""
    print("\n💰 TESTING BILLING ENDPOINTS")
    print("=" * 50)
    
    # Test get invoices
    try:
        response = requests.get(f"{BASE_URL}/api/billing/invoices/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Invoices", "PASS", f"Found {count} invoices")
        else:
            log_test("Get Invoices", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Invoices", "FAIL", f"Exception: {str(e)}")
    
    # Test get payment methods
    try:
        response = requests.get(f"{BASE_URL}/api/billing/payment-methods/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Payment Methods", "PASS", f"Found {count} payment methods")
        else:
            log_test("Get Payment Methods", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Payment Methods", "FAIL", f"Exception: {str(e)}")

def test_documents_api():
    """Test documents endpoints"""
    print("\n📄 TESTING DOCUMENTS ENDPOINTS")
    print("=" * 50)
    
    # Test get patient documents
    try:
        response = requests.get(f"{BASE_URL}/api/documents/patient-documents/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Patient Documents", "PASS", f"Found {count} documents")
        else:
            log_test("Get Patient Documents", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Patient Documents", "FAIL", f"Exception: {str(e)}")
    
    # Test get document types
    try:
        response = requests.get(f"{BASE_URL}/api/documents/document-types/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Document Types", "PASS", f"Found {count} document types")
        else:
            log_test("Get Document Types", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Document Types", "FAIL", f"Exception: {str(e)}")

def test_core_api():
    """Test core endpoints"""
    print("\n🏥 TESTING CORE ENDPOINTS")
    print("=" * 50)
    
    # Test get cabinets
    try:
        response = requests.get(f"{BASE_URL}/api/cabinets/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 0
            log_test("Get Cabinets", "PASS", f"Found {count} cabinets")
        else:
            log_test("Get Cabinets", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get Cabinets", "FAIL", f"Exception: {str(e)}")
    
    # Test get system info
    try:
        response = requests.get(f"{BASE_URL}/api/system/info/", headers=get_headers())
        if response.status_code == 200:
            data = response.json()
            log_test("Get System Info", "PASS", f"System info retrieved")
        else:
            log_test("Get System Info", "FAIL", f"Status: {response.status_code}")
    except Exception as e:
        log_test("Get System Info", "FAIL", f"Exception: {str(e)}")

def test_error_handling():
    """Test error handling and edge cases"""
    print("\n⚠️ TESTING ERROR HANDLING")
    print("=" * 50)
    
    # Test unauthorized access
    try:
        response = requests.get(f"{BASE_URL}/api/patients/")
        if response.status_code == 401:
            log_test("Unauthorized Access", "PASS", "Properly rejected unauthorized request")
        else:
            log_test("Unauthorized Access", "FAIL", f"Expected 401, got {response.status_code}")
    except Exception as e:
        log_test("Unauthorized Access", "FAIL", f"Exception: {str(e)}")
    
    # Test invalid endpoint
    try:
        response = requests.get(f"{BASE_URL}/api/invalid-endpoint/", headers=get_headers())
        if response.status_code == 404:
            log_test("Invalid Endpoint", "PASS", "Properly returned 404 for invalid endpoint")
        else:
            log_test("Invalid Endpoint", "FAIL", f"Expected 404, got {response.status_code}")
    except Exception as e:
        log_test("Invalid Endpoint", "FAIL", f"Exception: {str(e)}")

def generate_report():
    """Generate comprehensive test report"""
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE API TEST REPORT")
    print("=" * 60)
    print(f"✅ Tests Passed: {test_results['passed']}")
    print(f"❌ Tests Failed: {test_results['failed']}")
    print(f"📈 Success Rate: {(test_results['passed'] / (test_results['passed'] + test_results['failed']) * 100):.1f}%")
    
    if test_results['errors']:
        print("\n❌ DETAILED ERRORS:")
        for error in test_results['errors']:
            print(f"  • {error}")
    
    print(f"\n🕐 Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Save report to file
    report_data = {
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "passed": test_results["passed"],
            "failed": test_results["failed"],
            "success_rate": (test_results["passed"] / (test_results["passed"] + test_results["failed"]) * 100)
        },
        "errors": test_results["errors"],
        "base_url": BASE_URL,
        "api_token": API_TOKEN[:20] + "..." if API_TOKEN else None
    }
    
    with open("api_test_report.json", "w") as f:
        json.dump(report_data, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: api_test_report.json")

def main():
    """Main test execution"""
    print("🚀 STARTING COMPREHENSIVE API TESTING")
    print("=" * 60)
    print(f"🎯 Target: {BASE_URL}")
    print(f"🕐 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Run all tests
        test_authentication()
        test_patients_api()
        test_appointments_api()
        test_treatments_api()
        test_billing_api()
        test_documents_api()
        test_core_api()
        test_error_handling()
        
        # Generate report
        generate_report()
        
    except KeyboardInterrupt:
        print("\n⏹️ Testing interrupted by user")
        generate_report()
    except Exception as e:
        print(f"\n💥 Unexpected error: {str(e)}")
        generate_report()

if __name__ == "__main__":
    main()
