#!/usr/bin/env python3
"""
Test script to verify the single invoice CSV export API
"""

import requests
import csv
import io

BASE_URL = "http://localhost:8000"

def test_single_invoice_csv_export():
    """Test the single invoice CSV export API"""
    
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
    
    # Step 2: Get an invoice ID to test with
    print("\n📋 Getting invoices list...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/billing/invoices/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            invoices = response.json()
            print(f"✅ Found {len(invoices)} invoices")
            
            if invoices:
                # Use the first invoice for testing
                invoice_id = invoices[0]['id']
                invoice_number = invoices[0].get('invoice_number', 'Unknown')
                print(f"📄 Testing with invoice: {invoice_number} (ID: {invoice_id})")
                
                # Step 3: Test single invoice CSV export
                print(f"\n📊 Testing single invoice CSV export...")
                
                try:
                    response = requests.get(
                        f"{BASE_URL}/api/billing/invoices/{invoice_id}/export/csv/", 
                        headers=headers
                    )
                    print(f"Status Code: {response.status_code}")
                    
                    if response.status_code == 200:
                        print(f"✅ Single invoice CSV export successful!")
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
                        
                        # Count data rows (should be 1)
                        data_rows = list(csv_reader)
                        print(f"\n📊 Data Rows: {len(data_rows)}")
                        
                        if data_rows:
                            print(f"\n📋 Invoice Data:")
                            sample_row = data_rows[0]
                            for i, (header, value) in enumerate(zip(headers_row, sample_row), 1):
                                if i <= 15:  # Show first 15 columns
                                    print(f"   {header}: {value}")
                                elif i == 16:
                                    print(f"   ... and {len(sample_row) - 15} more columns")
                                    break
                        
                        print(f"\n✅ Single invoice CSV export is working correctly!")
                        
                    else:
                        print(f"❌ Failed to export single invoice CSV: {response.status_code}")
                        print(f"Response: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Error testing single invoice CSV export: {e}")
                    
            else:
                print("❌ No invoices found for testing")
                
        else:
            print(f"❌ Failed to get invoices: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error getting invoices: {e}")

    # Step 4: Test with non-existent invoice ID
    print("\n🔍 Testing with non-existent invoice ID...")
    
    try:
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = requests.get(
            f"{BASE_URL}/api/billing/invoices/{fake_id}/export/csv/", 
            headers=headers
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 404:
            print(f"✅ Correctly returned 404 for non-existent invoice")
        else:
            print(f"❌ Expected 404, got {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing non-existent invoice: {e}")

if __name__ == "__main__":
    test_single_invoice_csv_export()
