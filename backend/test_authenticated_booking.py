"""
Test booking with authentication
"""
import requests
import json

BASE_URL = "http://localhost:5000"

# Test 1: Login as registered client
print("=== Test 1: Login ===")
login_data = {
    "email": "john1@example.com",
    "password": "123456"  # Adjust if different
}

login_response = requests.post(f"{BASE_URL}/api/client/login", json=login_data)
print(f"Status: {login_response.status_code}")
print(f"Response: {json.dumps(login_response.json(), indent=2)}\n")

if login_response.status_code == 200:
    token = login_response.json()['token']
    client_data = login_response.json()['client']
    
    print(f"Logged in as: {client_data['first_name']} {client_data['last_name']}")
    print(f"Client ID: {client_data['id']}")
    print(f"Token: {token[:50]}...\n")
    
    # Test 2: Create booking WITH token
    print("=== Test 2: Create Booking (Authenticated) ===")
    booking_data = {
        "first_name": client_data['first_name'],
        "last_name": client_data['last_name'],
        "email": client_data['email'],
        "phone": client_data['phone'],
        "address": client_data.get('address', ''),
        "appointment_date": "2026-01-27",
        "appointment_time": "10:00"
    }
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    booking_response = requests.post(f"{BASE_URL}/api/bookings", json=booking_data, headers=headers)
    print(f"Status: {booking_response.status_code}")
    print(f"Response: {json.dumps(booking_response.json(), indent=2)}\n")
    
    # Test 3: Fetch my appointments
    print("=== Test 3: Fetch My Appointments ===")
    my_appts_response = requests.get(f"{BASE_URL}/api/my-appointments", headers=headers)
    print(f"Status: {my_appts_response.status_code}")
    print(f"Response: {json.dumps(my_appts_response.json(), indent=2)}")
else:
    print("Login failed!")
