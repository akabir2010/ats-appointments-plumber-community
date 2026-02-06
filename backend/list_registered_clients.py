from database import SessionLocal
from models import Client

db = SessionLocal()

print("=== All Registered Clients ===\n")
registered_clients = db.query(Client).filter_by(is_registered=True).all()

for client in registered_clients:
    print(f"Client ID: {client.id}")
    print(f"Email: {client.email}")
    print(f"Name: {client.first_name} {client.last_name}")
    print(f"Has Password: {client.password_hash is not None}")
    print("-" * 50)

db.close()
