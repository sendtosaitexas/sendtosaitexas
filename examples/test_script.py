#!/usr/bin/env python3
"""
Test script for X12 837 to FHIR Azure Function

This script tests the Azure Function locally by sending a sample X12 837 
healthcare claim and displaying the resulting FHIR Bundle.
"""

import json
import requests
import time

# Configuration
FUNCTION_URL = "http://localhost:7071/api/x12-to-fhir"
HEALTH_URL = "http://localhost:7071/api/health"

def test_health_endpoint():
    """Test the health check endpoint"""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(HEALTH_URL, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Health check passed: {result['status']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
        return False

def test_x12_conversion():
    """Test X12 837 to FHIR conversion"""
    print("\n🔄 Testing X12 837 to FHIR conversion...")
    
    # Load sample request
    try:
        with open('sample_request.json', 'r') as f:
            request_data = json.load(f)
    except FileNotFoundError:
        print("❌ sample_request.json not found. Make sure you're running from the examples directory.")
        return False
    
    # Send request
    try:
        print("📤 Sending X12 837 data...")
        response = requests.post(
            FUNCTION_URL,
            json=request_data,
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Conversion successful!")
            print(f"📋 Transaction ID: {result['transaction_id']}")
            print(f"🕒 Processed at: {result['processed_at']}")
            
            # Display FHIR Bundle summary
            fhir_bundle = result['fhir_bundle']
            print(f"📦 FHIR Bundle created with {fhir_bundle['total']} resources:")
            
            for i, entry in enumerate(fhir_bundle['entry'], 1):
                resource = entry['resource']
                resource_type = resource['resourceType']
                resource_id = resource['id']
                
                # Get resource name/identifier for display
                name = ""
                if resource_type == "Patient":
                    if 'name' in resource and resource['name']:
                        given = " ".join(resource['name'][0].get('given', []))
                        family = resource['name'][0].get('family', '')
                        name = f"{given} {family}".strip()
                elif resource_type == "Organization":
                    name = resource.get('name', '')
                elif resource_type == "Claim":
                    if 'identifier' in resource and resource['identifier']:
                        name = resource['identifier'][0].get('value', '')
                
                print(f"  {i}. {resource_type} ({resource_id})" + (f" - {name}" if name else ""))
            
            # Save response for inspection
            with open('test_response.json', 'w') as f:
                json.dump(result, f, indent=2)
            print(f"💾 Full response saved to test_response.json")
            
            return True
        else:
            print(f"❌ Conversion failed: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {error_data.get('error', 'Unknown error')}")
            except:
                print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Request error: {str(e)}")
        return False

def main():
    """Main test function"""
    print("🚀 X12 837 to FHIR Azure Function Test")
    print("=" * 50)
    
    # Test health endpoint first
    if not test_health_endpoint():
        print("\n❌ Function appears to be down. Make sure it's running locally with 'func start'")
        return
    
    # Test conversion
    if test_x12_conversion():
        print("\n🎉 All tests passed!")
    else:
        print("\n❌ Tests failed. Check the function logs for details.")

if __name__ == "__main__":
    main()