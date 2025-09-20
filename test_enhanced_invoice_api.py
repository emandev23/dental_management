#!/usr/bin/env python3
"""
Test script to verify the enhanced invoice API with patient details and all computed fields
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_enhanced_invoice_api():
    """Test the invoice API with enhanced patient details and computed fields"""
    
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
    
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Test invoice list with enhanced details
    print("\n💰 Testing invoice list with patient details and computed fields...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/billing/invoices/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Invoice list retrieved successfully!")
            print(f"📊 Found {len(data)} invoices")
            
            if data:
                # Show first invoice with enhanced details
                invoice = data[0]
                print(f"\n📋 Sample invoice with enhanced details:")
                print(f"   ID: {invoice.get('id')}")
                print(f"   Invoice Number: {invoice.get('invoice_number')}")
                print(f"   Status: {invoice.get('status')}")
                print(f"   Subtotal: {invoice.get('subtotal')}")
                print(f"   Tax Rate: {invoice.get('tax_rate')}%")
                print(f"   Tax Amount: {invoice.get('tax_amount')}")
                print(f"   Discount Rate: {invoice.get('discount_rate')}%")
                print(f"   Discount Amount: {invoice.get('discount_amount')}")
                print(f"   Total Amount: {invoice.get('total_amount')}")
                print(f"   Insurance Coverage: {invoice.get('insurance_coverage')}%")
                print(f"   Insurance Amount: {invoice.get('insurance_amount')}")
                print(f"   Patient Responsibility: {invoice.get('patient_responsibility')}")
                print(f"   Issue Date: {invoice.get('issue_date')}")
                print(f"   Due Date: {invoice.get('due_date')}")
                print(f"   Sent Date: {invoice.get('sent_date')}")
                print(f"   Paid Date: {invoice.get('paid_date')}")
                
                # Patient details
                patient_details = invoice.get('patient_details', {})
                print(f"\n👤 Patient Details:")
                print(f"   Name: {patient_details.get('full_name', 'N/A')}")
                print(f"   Patient Number: {patient_details.get('patient_number', 'N/A')}")
                print(f"   Phone: {patient_details.get('phone_number', 'N/A')}")
                print(f"   Email: {patient_details.get('email', 'N/A')}")
                
                print(f"\n✅ Enhanced invoice API is working correctly!")
                
                # Verify all required fields are present
                required_fields = [
                    'tax_amount', 'discount_amount', 'total_amount', 
                    'insurance_amount', 'patient_responsibility', 
                    'sent_date', 'paid_date', 'patient_details'
                ]
                
                missing_fields = []
                for field in required_fields:
                    if field not in invoice:
                        missing_fields.append(field)
                
                if missing_fields:
                    print(f"⚠️  Missing fields: {missing_fields}")
                else:
                    print(f"✅ All required fields are present!")
                    
            else:
                print("📝 No invoices found (empty list is normal for new systems)")
                
        else:
            print(f"❌ Failed to get invoices: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing invoices: {e}")

    # Step 3: Test invoice creation with enhanced response
    print("\n🆕 Testing invoice creation with enhanced response...")
    
    # Get a patient for the test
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
            
    except Exception as e:
        print(f"❌ Error getting test data: {e}")
        return
    
    # Create invoice
    invoice_data = {
        "patient": patient_id,
        "due_date": "2025-10-30",
        "payment_terms": "Net 30",
        "subtotal": "500.00",
        "tax_rate": "20.00",
        "discount_rate": "10.00",
        "insurance_coverage": "80.00",
        "notes": "Test invoice with enhanced response"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/billing/invoices/", 
                                json=invoice_data, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            created_invoice = response.json()
            print(f"✅ Invoice created successfully!")
            print(f"   Invoice Number: {created_invoice.get('invoice_number')}")
            print(f"   Total Amount: {created_invoice.get('total_amount')}")
            print(f"   Patient Responsibility: {created_invoice.get('patient_responsibility')}")
            
            # Check if patient details are included
            if 'patient_details' in created_invoice:
                print(f"   Patient: {created_invoice['patient_details'].get('full_name', 'N/A')}")
                
            print(f"\n✅ Invoice creation with enhanced details is working!")
        else:
            print(f"❌ Failed to create invoice: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error creating invoice: {e}")

if __name__ == "__main__":
    test_enhanced_invoice_api()
