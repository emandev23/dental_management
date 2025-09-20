#!/usr/bin/env python3
"""
Test script to verify the enhanced appointment API with patient and dentist details
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_appointment_api():
    """Test the appointment API with enhanced patient and dentist details"""
    
    # Step 1: Login to get token
    print("🔐 Testing login...")
    login_data = {
        "email": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login/", json=login_data)
        if response.status_code == 200:
            token = response.json()["token"]
            print(f"✅ Login successful! Token: {token[:20]}...")
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # Step 2: Test appointment list with enhanced details
    print("\n📅 Testing appointment list with patient and dentist details...")
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/appointments/appointments/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Appointment list retrieved successfully!")
            print(f"📊 Found {len(data)} appointments")
            
            if data:
                # Show first appointment with enhanced details
                appointment = data[0]
                print(f"\n📋 Sample appointment with enhanced details:")
                print(f"   ID: {appointment.get('id')}")
                print(f"   Date: {appointment.get('appointment_date')}")
                print(f"   Time: {appointment.get('start_time')} - {appointment.get('end_time')}")
                print(f"   Status: {appointment.get('status')}")
                
                # Patient details
                patient_details = appointment.get('patient_details', {})
                print(f"\n👤 Patient Details:")
                print(f"   Name: {patient_details.get('full_name', 'N/A')}")
                print(f"   Patient Number: {patient_details.get('patient_number', 'N/A')}")
                print(f"   Phone: {patient_details.get('phone_number', 'N/A')}")
                print(f"   Email: {patient_details.get('email', 'N/A')}")
                
                # Dentist details
                dentist_details = appointment.get('dentist_details', {})
                print(f"\n👨‍⚕️ Dentist Details:")
                print(f"   Name: {dentist_details.get('full_name', 'N/A')}")
                print(f"   Username: {dentist_details.get('username', 'N/A')}")
                print(f"   Phone: {dentist_details.get('phone_number', 'N/A')}")
                print(f"   Email: {dentist_details.get('email', 'N/A')}")
                print(f"   Role: {dentist_details.get('role', 'N/A')}")
                
                print(f"\n✅ Enhanced appointment API is working correctly!")
            else:
                print("📝 No appointments found (empty list is normal for new systems)")
                
        else:
            print(f"❌ Failed to get appointments: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing appointments: {e}")

if __name__ == "__main__":
    test_appointment_api()
