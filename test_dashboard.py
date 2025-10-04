#!/usr/bin/env python3
"""
Simple test script to verify the dashboard API endpoints
"""

import requests
import json
from datetime import datetime, timedelta

def test_api_endpoints():
    """Test all API endpoints to ensure they're working correctly"""
    base_url = "http://localhost:5000"
    
    # Test endpoints
    endpoints = [
        "/api/tickets",
        "/api/analytics/priority", 
        "/api/analytics/categories",
        "/api/analytics/automation",
        "/api/analytics/roi",
        "/api/analytics/trends"
    ]
    
    print("🧪 Testing Support Ticket Dashboard API Endpoints")
    print("=" * 50)
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {endpoint}: OK ({len(str(data))} bytes)")
                
                # Show sample data for some endpoints
                if endpoint == "/api/tickets" and isinstance(data, list):
                    print(f"   📊 Found {len(data)} tickets")
                elif endpoint == "/api/analytics/priority" and isinstance(data, dict):
                    print(f"   📈 Priority distribution: {data}")
                    
            else:
                print(f"❌ {endpoint}: HTTP {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print(f"🔌 {endpoint}: Connection failed - is the server running?")
        except requests.exceptions.Timeout:
            print(f"⏰ {endpoint}: Request timeout")
        except Exception as e:
            print(f"💥 {endpoint}: Error - {str(e)}")
    
    print("\n" + "=" * 50)
    
    # Test date filtering
    print("🗓️  Testing Date Filtering")
    try:
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        
        params = f"?start_date={start_date}&end_date={end_date}"
        response = requests.get(f"{base_url}/api/tickets{params}", timeout=5)
        
        if response.status_code == 200:
            filtered_data = response.json()
            print(f"✅ Date filtering: OK ({len(filtered_data)} tickets in last 30 days)")
        else:
            print(f"❌ Date filtering: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"💥 Date filtering: Error - {str(e)}")

def test_dashboard_access():
    """Test if the main dashboard page loads"""
    try:
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code == 200:
            print("✅ Dashboard page: Accessible")
            if "Support Ticket Analytics Dashboard" in response.text:
                print("✅ Dashboard content: Title found")
            else:
                print("⚠️  Dashboard content: Title not found")
        else:
            print(f"❌ Dashboard page: HTTP {response.status_code}")
    except Exception as e:
        print(f"💥 Dashboard page: Error - {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting Dashboard Tests")
    print("Make sure the Flask app is running on http://localhost:5000")
    print()
    
    test_dashboard_access()
    print()
    test_api_endpoints()
    
    print("\n🎉 Testing completed!")
    print("If all tests pass, your dashboard is ready to use!")
