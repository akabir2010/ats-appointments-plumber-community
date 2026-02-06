"""
Complete test: Register -> Login -> Book -> Verify Appointment Shows
"""
import requests
import json

BASE_URL = "http://localhost:5000"

print("="*60)
print("COMPLETE AUTHENTICATION & BOOKING TEST")
print("="*60)

# Step 1: Register new test user
print("\n1. REGISTERING NEW USER...")
register_data = {
    "email": "testuser@example.com",
    "password": "test123",
    "first_name": "Test",
    "last_name": "User",
    "phone": "1234567890",
    "address": "123 Test St"
}

register_response = requests.post(f"{BASE_URL}/api/client/register", json=register_data)
print(f"Status: {register_response.status_code}")

if register_response.status_code in [200, 201]:
    data = register_response.json()
    token = data.get('token')
    client = data.get('client')
    client_id = client.get('id')
    
    print(f"✓ Registered successfully!")
    print(f"  Client ID: {client_id}")
    print(f"  Name: {client['first_name']} {client['last_name']}")
    print(f"  Email: {client['email']}")
    print(f"  Token: {token[:30]}...")
    
    # Step 2: Check appointments (should be 0)
    print("\n2. CHECKING INITIAL APPOINTMENTS...")
    headers = {"Authorization": f"Bearer {token}"}
    
    appts_response = requests.get(f"{BASE_URL}/api/my-appointments", headers=headers)
    print(f"Status: {appts_response.status_code}")
    
    if appts_response.status_code == 200:
        appts_data = appts_response.json()
        print(f"✓ Current appointments: {len(appts_data.get('appointments', []))}")
        
        # Step 3: Create booking WITH authentication token
        print("\n3. CREATING BOOKING (WITH TOKEN)...")
        booking_data = {
            "first_name": client['first_name'],
            "last_name": client['last_name'],
            "email": client['email'],
            "phone": client['phone'],
            "address": client.get('address', ''),
            "appointment_date": "2026-01-28",
            "appointment_time": "14:00"
        }
        
        booking_response = requests.post(
            f"{BASE_URL}/api/bookings",
            json=booking_data,
            headers=headers
        )
        print(f"Status: {booking_response.status_code}")
        
        if booking_response.status_code in [200, 201]:
            booking_result = booking_response.json()
            print(f"✓ Booking created!")
            print(f"  Appointment ID: {booking_result.get('appointment_id')}")
            print(f"  Date: {booking_result.get('date')}")
            print(f"  Time: {booking_result.get('time')}")
            
            # Step 4: Verify appointment appears in my-appointments
            print("\n4. VERIFYING APPOINTMENT SHOWS IN MY APPOINTMENTS...")
            verify_response = requests.get(f"{BASE_URL}/api/my-appointments", headers=headers)
            
            if verify_response.status_code == 200:
                verify_data = verify_response.json()
                appointments = verify_data.get('appointments', [])
                
                print(f"✓ Appointments found: {len(appointments)}")
                
                if len(appointments) > 0:
                    print("\n✅ SUCCESS! Appointment is visible in 'My Appointments'")
                    print("\nAppointment Details:")
                    for appt in appointments:
                        print(f"  - {appt['date']} at {appt['time']} ({appt['status']})")
                else:
                    print("\n❌ PROBLEM: Appointment was created but NOT showing in 'My Appointments'")
                    print("This indicates the appointment was linked to wrong client_id")
            else:
                print(f"❌ Failed to fetch appointments: {verify_response.text}")
        else:
            print(f"❌ Booking failed: {booking_response.text}")
    else:
        print(f"❌ Failed to fetch initial appointments: {appts_response.text}")
        
elif register_response.status_code == 400:
    # User might already exist, try logging in
    print(f"User already exists, trying to login...")
    
    login_response = requests.post(f"{BASE_URL}/api/client/login", json={
        "email": register_data['email'],
        "password": register_data['password']
    })
    
    if login_response.status_code == 200:
        data = login_response.json()
        token = data.get('token')
        client = data.get('client')
        
        print(f"\n✓ Logged in successfully!")
        print(f"  Client ID: {client['id']}")
        
        # Fetch appointments
        headers = {"Authorization": f"Bearer {token}"}
        appts_response = requests.get(f"{BASE_URL}/api/my-appointments", headers=headers)
        
        if appts_response.status_code == 200:
            appointments = appts_response.json().get('appointments', [])
            print(f"\nYour appointments: {len(appointments)}")
            for appt in appointments:
                print(f"  - {appt['date']} at {appt['time']} ({appt['status']})")
else:
    print(f"❌ Registration failed: {register_response.text}")

print("\n" + "="*60)
