#!/usr/bin/env python3
"""
Test script to verify the Excel export API
"""

import requests
import io
from openpyxl import load_workbook

BASE_URL = "http://localhost:8000"

def test_excel_export():
    """Test the Excel export API"""
    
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
    
    # Step 2: Test bulk Excel export
    print("\n📊 Testing bulk Excel export...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/billing/invoices/export/csv/", headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ Excel export successful!")
            print(f"📄 Content-Type: {response.headers.get('Content-Type')}")
            print(f"📁 Filename: {response.headers.get('Content-Disposition', 'Not specified')}")
            
            # Load Excel file
            excel_content = io.BytesIO(response.content)
            wb = load_workbook(excel_content)
            ws = wb.active
            
            print(f"\n📋 Excel Sheet Name: {ws.title}")
            print(f"📊 Total Rows: {ws.max_row}")
            print(f"📊 Total Columns: {ws.max_column}")
            
            # Check headers
            headers_row = []
            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=1, column=col).value
                headers_row.append(cell_value)
            
            print(f"\n📋 Excel Headers ({len(headers_row)} columns):")
            for i, header in enumerate(headers_row, 1):
                print(f"   {i:2d}. {header}")
            
            # Check if there's data
            if ws.max_row > 1:
                print(f"\n📋 Sample Data Row:")
                sample_row = []
                for col in range(1, min(ws.max_column + 1, 11)):  # Show first 10 columns
                    cell_value = ws.cell(row=2, column=col).value
                    sample_row.append(cell_value)
                
                for i, (header, value) in enumerate(zip(headers_row[:10], sample_row), 1):
                    print(f"   {header}: {value}")
                
                if ws.max_column > 10:
                    print(f"   ... and {ws.max_column - 10} more columns")
            
            print(f"\n✅ Excel export is working correctly!")
            
        else:
            print(f"❌ Failed to export Excel: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing Excel export: {e}")

    # Step 3: Test single invoice Excel export
    print("\n📄 Testing single invoice Excel export...")
    
    try:
        # First get an invoice
        invoices_response = requests.get(f"{BASE_URL}/api/billing/invoices/", headers=headers)
        if invoices_response.status_code == 200:
            invoices = invoices_response.json()
            if invoices:
                invoice_id = invoices[0]['id']
                invoice_number = invoices[0].get('invoice_number', 'Unknown')
                print(f"📋 Using invoice: {invoice_number} (ID: {invoice_id})")
                
                # Export single invoice
                response = requests.get(
                    f"{BASE_URL}/api/billing/invoices/{invoice_id}/export/csv/", 
                    headers=headers
                )
                
                if response.status_code == 200:
                    print(f"✅ Single invoice Excel export successful!")
                    print(f"📄 Content-Type: {response.headers.get('Content-Type')}")
                    print(f"📁 Filename: {response.headers.get('Content-Disposition', 'Not specified')}")
                    
                    # Load Excel file
                    excel_content = io.BytesIO(response.content)
                    wb = load_workbook(excel_content)
                    ws = wb.active
                    
                    print(f"\n📋 Excel Sheet Name: {ws.title}")
                    print(f"📊 Total Rows: {ws.max_row}")
                    print(f"📊 Total Columns: {ws.max_column}")
                    
                    # Check if there's data
                    if ws.max_row > 1:
                        print(f"\n📋 Invoice Data:")
                        for col in range(1, min(ws.max_column + 1, 11)):  # Show first 10 columns
                            header = ws.cell(row=1, column=col).value
                            value = ws.cell(row=2, column=col).value
                            print(f"   {header}: {value}")
                        
                        if ws.max_column > 10:
                            print(f"   ... and {ws.max_column - 10} more columns")
                    
                    print(f"\n✅ Single invoice Excel export is working correctly!")
                else:
                    print(f"❌ Failed to export single invoice Excel: {response.status_code}")
            else:
                print("❌ No invoices found for testing")
        else:
            print("❌ Failed to get invoices")
            
    except Exception as e:
        print(f"❌ Error testing single invoice Excel export: {e}")

if __name__ == "__main__":
    test_excel_export()
