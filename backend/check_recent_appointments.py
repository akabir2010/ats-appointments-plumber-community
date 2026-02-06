from database import SessionLocal
from models import Appointment, Client
from datetime import datetime

db = SessionLocal()

print("=== Latest 5 Appointments ===\n")
appointments = db.query(Appointment).order_by(Appointment.created_at.desc()).limit(5).all()

for appt in appointments:
    client = db.query(Client).filter_by(id=appt.client_id).first()
    print(f"Appointment ID: {appt.id}")
    print(f"Client ID: {appt.client_id}")
    print(f"Client Email: {client.email if client else 'N/A'}")
    print(f"Client Name: {client.first_name} {client.last_name if client else 'N/A'}")
    print(f"Registered: {client.is_registered if client else 'N/A'}")
    print(f"Date: {appt.appointment_date} at {appt.appointment_time}")
    print(f"Status: {appt.status}")
    print(f"Created: {appt.created_at}")
    print("-" * 50)

print("\n=== Registered Clients ===\n")
registered_clients = db.query(Client).filter_by(is_registered=True).all()

for client in registered_clients:
    appt_count = db.query(Appointment).filter_by(client_id=client.id).count()
    print(f"Client ID: {client.id}")
    print(f"Email: {client.email}")
    print(f"Name: {client.first_name} {client.last_name}")
    print(f"Appointments: {appt_count}")
    print("-" * 50)

db.close()
