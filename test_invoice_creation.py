#!/usr/bin/env python3
"""
Test script to verify invoice creation with the fixed serializer
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_invoice_creation():
    """Test invoice creation with the provided data"""
    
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
    
    # Step 2: Test invoice creation with your data
    print("\n💰 Testing invoice creation...")
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    # Your data (removing computed fields that should be auto-calculated)
    invoice_data = {
        "cabinet": "891e889d-e944-49e3-8d69-21334ad71292",
        "due_date": "2025-09-24",
        "insurance_coverage": 87,
        "patient": "b4415167-81e0-4cd2-97cb-d9a1acb4f0da",
        "payment_terms": "confi",
        "subtotal": 200,
        "tax_rate": 20,
        "treatment_plan": "1941b751-7ae4-4ab0-8a64-a0ac9788b1ec"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/billing/invoices/", 
                                json=invoice_data, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            created_invoice = response.json()
            print(f"✅ Invoice created successfully!")
            print(f"   Invoice Number: {created_invoice.get('invoice_number')}")
            print(f"   Patient: {created_invoice.get('patient')}")
            print(f"   Treatment Plan: {created_invoice.get('treatment_plan')}")
            print(f"   Subtotal: {created_invoice.get('subtotal')}")
            print(f"   Tax Rate: {created_invoice.get('tax_rate')}%")
            print(f"   Tax Amount: {created_invoice.get('tax_amount')}")
            print(f"   Total Amount: {created_invoice.get('total_amount')}")
            print(f"   Insurance Coverage: {created_invoice.get('insurance_coverage')}%")
            print(f"   Insurance Amount: {created_invoice.get('insurance_amount')}")
            print(f"   Patient Responsibility: {created_invoice.get('patient_responsibility')}")
            print(f"   Status: {created_invoice.get('status')}")
            
            print(f"\n✅ Invoice creation is working correctly!")
        else:
            print(f"❌ Failed to create invoice: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error creating invoice: {e}")

    # Step 3: Test invoice list to see the created invoice
    print("\n📋 Testing invoice list...")
    try:
        response = requests.get(f"{BASE_URL}/api/billing/invoices/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            invoices = response.json()
            print(f"✅ Found {len(invoices)} invoices")
            if invoices:
                latest = invoices[0]
                print(f"   Latest Invoice: {latest.get('invoice_number')} - {latest.get('total_amount')}")
        else:
            print(f"❌ Failed to get invoices: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error getting invoices: {e}")

if __name__ == "__main__":
    test_invoice_creation()
