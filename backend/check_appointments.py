from database import SessionLocal
from models import Client, Appointment

db = SessionLocal()

print("=== Checking Database ===\n")

# Check all clients
clients = db.query(Client).all()
print(f'Total clients: {len(clients)}\n')

for client in clients:
    print(f'Client ID: {client.id}')
    print(f'Email: {client.email}')
    print(f'Name: {client.first_name} {client.last_name}')
    print(f'Registered: {client.is_registered}')
    
    # Get appointments for this client
    appointments = db.query(Appointment).filter_by(client_id=client.id).all()
    print(f'Appointments: {len(appointments)}')
    
    if appointments:
        for appt in appointments:
            print(f'  - {appt.appointment_date} at {appt.appointment_time} ({appt.status})')
    print()

# Check all appointments
all_appointments = db.query(Appointment).all()
print(f'\nTotal appointments in database: {len(all_appointments)}')

for appt in all_appointments:
    print(f'Appointment ID: {appt.id}')
    print(f'Client ID: {appt.client_id}')
    print(f'Date: {appt.appointment_date} at {appt.appointment_time}')
    print(f'Status: {appt.status}')
    if appt.client:
        print(f'Client: {appt.client.email}')
    print()

db.close()
