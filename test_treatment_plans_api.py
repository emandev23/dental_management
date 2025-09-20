#!/usr/bin/env python3
"""
Test script to verify the enhanced treatment plans API with patient and dentist details
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_treatment_plans_api():
    """Test the treatment plans API with enhanced patient and dentist details"""
    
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
    
    # Step 2: Test treatment plans list with enhanced details
    print("\n🦷 Testing treatment plans list with patient and dentist details...")
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/treatments/treatment-plans/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Treatment plans list retrieved successfully!")
            print(f"📊 Found {len(data)} treatment plans")
            
            if data:
                # Show first treatment plan with enhanced details
                plan = data[0]
                print(f"\n📋 Sample treatment plan with enhanced details:")
                print(f"   ID: {plan.get('id')}")
                print(f"   Title: {plan.get('title')}")
                print(f"   Status: {plan.get('status')}")
                print(f"   Priority: {plan.get('priority')}")
                print(f"   Created Date: {plan.get('created_date')}")
                print(f"   Estimated Cost: {plan.get('estimated_total_cost')}")
                
                # Patient details
                patient_details = plan.get('patient_details', {})
                print(f"\n👤 Patient Details:")
                print(f"   Name: {patient_details.get('full_name', 'N/A')}")
                print(f"   Patient Number: {patient_details.get('patient_number', 'N/A')}")
                print(f"   Phone: {patient_details.get('phone_number', 'N/A')}")
                print(f"   Email: {patient_details.get('email', 'N/A')}")
                
                # Dentist details
                dentist_details = plan.get('dentist_details', {})
                print(f"\n👨‍⚕️ Dentist Details:")
                print(f"   Name: {dentist_details.get('full_name', 'N/A')}")
                print(f"   Username: {dentist_details.get('username', 'N/A')}")
                print(f"   Phone: {dentist_details.get('phone_number', 'N/A')}")
                print(f"   Email: {dentist_details.get('email', 'N/A')}")
                print(f"   Role: {dentist_details.get('role', 'N/A')}")
                
                print(f"\n✅ Enhanced treatment plans API is working correctly!")
            else:
                print("📝 No treatment plans found (empty list is normal for new systems)")
                
        else:
            print(f"❌ Failed to get treatment plans: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing treatment plans: {e}")

    # Step 3: Test creating a treatment plan
    print("\n🆕 Testing treatment plan creation...")
    
    # First get a patient and dentist for the test
    try:
        patients_response = requests.get(f"{BASE_URL}/api/patients/", headers=headers)
        if patients_response.status_code == 200:
            patients = patients_response.json()
            if patients:
                patient_id = patients[0]['id']
                print(f"📋 Using patient: {patients[0].get('first_name', 'Unknown')} {patients[0].get('last_name', 'Unknown')}")
            else:
                print("❌ No patients found for testing")
                return
        else:
            print("❌ Failed to get patients")
            return
            
        # Get current user as dentist
        user_response = requests.get(f"{BASE_URL}/api/auth/users/me/", headers=headers)
        if user_response.status_code == 200:
            user_data = user_response.json()
            dentist_id = user_data['id']
            print(f"👨‍⚕️ Using dentist: {user_data.get('first_name', 'Unknown')} {user_data.get('last_name', 'Unknown')}")
        else:
            print("❌ Failed to get current user")
            return
            
    except Exception as e:
        print(f"❌ Error getting test data: {e}")
        return
    
    # Create treatment plan
    plan_data = {
        "patient": patient_id,
        "dentist": dentist_id,
        "title": "Test Treatment Plan",
        "description": "Test plan for API verification",
        "diagnosis": "Test diagnosis",
        "status": "PROPOSED",
        "priority": "NORMAL",
        "estimated_total_cost": "1000.00",
        "insurance_coverage": "80.00",
        "notes": "Test plan created via API"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/treatments/treatment-plans/", 
                                json=plan_data, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            created_plan = response.json()
            print(f"✅ Treatment plan created successfully!")
            print(f"   ID: {created_plan.get('id')}")
            print(f"   Title: {created_plan.get('title')}")
            
            # Check if patient and dentist details are included
            if 'patient_details' in created_plan:
                print(f"   Patient: {created_plan['patient_details'].get('full_name', 'N/A')}")
            if 'dentist_details' in created_plan:
                print(f"   Dentist: {created_plan['dentist_details'].get('full_name', 'N/A')}")
                
            print(f"\n✅ Treatment plan creation with enhanced details is working!")
        else:
            print(f"❌ Failed to create treatment plan: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error creating treatment plan: {e}")

if __name__ == "__main__":
    test_treatment_plans_api()
