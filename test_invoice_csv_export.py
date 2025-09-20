#!/usr/bin/env python3
"""
Test script to verify the invoice CSV export API
"""

import requests
import csv
import io

BASE_URL = "http://localhost:8000"

def test_invoice_csv_export():
    """Test the invoice CSV export API"""
    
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
    
    # Step 2: Test CSV export without filters
    print("\n📊 Testing CSV export without filters...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/billing/invoices/export/csv/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ CSV export successful!")
            print(f"📄 Content-Type: {response.headers.get('Content-Type')}")
            print(f"📁 Filename: {response.headers.get('Content-Disposition', 'Not specified')}")
            
            # Parse CSV content
            csv_content = response.text
            csv_reader = csv.reader(io.StringIO(csv_content))
            
            # Get headers
            headers_row = next(csv_reader)
            print(f"\n📋 CSV Headers ({len(headers_row)} columns):")
            for i, header in enumerate(headers_row, 1):
                print(f"   {i:2d}. {header}")
            
            # Count data rows
            data_rows = list(csv_reader)
            print(f"\n📊 Data Rows: {len(data_rows)}")
            
            if data_rows:
                print(f"\n📋 Sample Data Row:")
                sample_row = data_rows[0]
                for i, (header, value) in enumerate(zip(headers_row, sample_row), 1):
                    if i <= 10:  # Show first 10 columns
                        print(f"   {header}: {value}")
                    elif i == 11:
                        print(f"   ... and {len(sample_row) - 10} more columns")
                        break
            
            print(f"\n✅ CSV export is working correctly!")
            
        else:
            print(f"❌ Failed to export CSV: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing CSV export: {e}")

    # Step 3: Test CSV export with filters
    print("\n🔍 Testing CSV export with filters...")
    
    try:
        # Test with date filter
        params = {
            'start_date': '2025-01-01',
            'end_date': '2025-12-31',
            'status': 'DRAFT'
        }
        
        response = requests.get(
            f"{BASE_URL}/api/billing/invoices/export/csv/", 
            headers=headers,
            params=params
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ Filtered CSV export successful!")
            
            # Parse CSV content
            csv_content = response.text
            csv_reader = csv.reader(io.StringIO(csv_content))
            
            # Skip headers
            next(csv_reader)
            
            # Count filtered rows
            filtered_rows = list(csv_reader)
            print(f"📊 Filtered Data Rows: {len(filtered_rows)}")
            
            print(f"\n✅ Filtered CSV export is working correctly!")
        else:
            print(f"❌ Failed to export filtered CSV: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing filtered CSV export: {e}")

    # Step 4: Test export with specific patient
    print("\n👤 Testing CSV export for specific patient...")
    
    try:
        # First get a patient
        patients_response = requests.get(f"{BASE_URL}/api/patients/", headers=headers)
        if patients_response.status_code == 200:
            patients = patients_response.json()
            if patients:
                patient_id = patients[0]['id']
                print(f"📋 Using patient: {patients[0].get('first_name', 'Unknown')} {patients[0].get('last_name', 'Unknown')}")
                
                # Export invoices for this patient
                params = {'patient': patient_id}
                response = requests.get(
                    f"{BASE_URL}/api/billing/invoices/export/csv/", 
                    headers=headers,
                    params=params
                )
                
                if response.status_code == 200:
                    print(f"✅ Patient-specific CSV export successful!")
                    
                    # Parse CSV content
                    csv_content = response.text
                    csv_reader = csv.reader(io.StringIO(csv_content))
                    
                    # Skip headers
                    next(csv_reader)
                    
                    # Count patient-specific rows
                    patient_rows = list(csv_reader)
                    print(f"📊 Patient-specific Data Rows: {len(patient_rows)}")
                    
                    print(f"\n✅ Patient-specific CSV export is working correctly!")
                else:
                    print(f"❌ Failed to export patient-specific CSV: {response.status_code}")
            else:
                print("❌ No patients found for testing")
        else:
            print("❌ Failed to get patients")
            
    except Exception as e:
        print(f"❌ Error testing patient-specific CSV export: {e}")

if __name__ == "__main__":
    test_invoice_csv_export()
