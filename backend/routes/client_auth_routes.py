from flask import Blueprint, request, jsonify
from models import Client
from database import SessionLocal
from config import Config
import jwt
from datetime import datetime, timedelta
from functools import wraps

client_auth_bp = Blueprint('client_auth', __name__)

def client_token_required(f):
    """Decorator to verify client JWT tokens"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'error': 'Authentication token is missing'}), 401
        
        db = SessionLocal()
        try:
            # Decode token
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            current_client = db.query(Client).filter_by(id=data['client_id']).first()
            
            if not current_client or not current_client.is_registered:
                return jsonify({'error': 'Invalid or unregistered client'}), 401
                
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        except Exception as e:
            return jsonify({'error': f'Token verification failed: {str(e)}'}), 401
        finally:
            db.close()
        
        # Pass the current client data to the route
        return f(data, *args, **kwargs)
    
    return decorated


@client_auth_bp.route('/api/client/register', methods=['POST'])
def register_client():
    """Register a new client account"""
    db = SessionLocal()
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'first_name', 'last_name', 'phone', 'address']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        email = data['email'].lower().strip()
        
        # Check if client already exists
        existing_client = db.query(Client).filter_by(email=email).first()
        if existing_client:
            if existing_client.is_registered:
                return jsonify({'error': 'Email already registered'}), 400
            else:
                # Update existing guest booking to registered account
                existing_client.password_hash = None
                existing_client.set_password(data['password'])
                existing_client.first_name = data['first_name']
                existing_client.last_name = data['last_name']
                existing_client.phone = data['phone']
                existing_client.address = data['address']
                existing_client.is_registered = True
                db.commit()
                
                # Generate token
                token = jwt.encode({
                    'client_id': existing_client.id,
                    'email': existing_client.email,
                    'exp': datetime.utcnow() + timedelta(days=30)
                }, Config.SECRET_KEY, algorithm='HS256')
                
                return jsonify({
                    'message': 'Account upgraded successfully',
                    'token': token,
                    'client': existing_client.to_dict()
                }), 200
        
        # Create new client
        new_client = Client(
            email=email,
            first_name=data['first_name'],
            last_name=data['last_name'],
            phone=data['phone'],
            address=data['address'],
            is_registered=True
        )
        new_client.set_password(data['password'])
        
        db.add(new_client)
        db.commit()
        
        # Generate token
        token = jwt.encode({
            'client_id': new_client.id,
            'email': new_client.email,
            'exp': datetime.utcnow() + timedelta(days=30)
        }, Config.SECRET_KEY, algorithm='HS256')
        
        return jsonify({
            'message': 'Registration successful',
            'token': token,
            'client': new_client.to_dict()
        }), 201
        
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500
    finally:
        db.close()


@client_auth_bp.route('/api/client/login', methods=['POST'])
def login_client():
    """Login for registered clients"""
    db = SessionLocal()
    try:
        data = request.get_json()
        
        email = data.get('email', '').lower().strip()
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find client
        client = db.query(Client).filter_by(email=email).first()
        
        if not client or not client.is_registered:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not client.check_password(password):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Generate token
        token = jwt.encode({
            'client_id': client.id,
            'email': client.email,
            'exp': datetime.utcnow() + timedelta(days=30)
        }, Config.SECRET_KEY, algorithm='HS256')
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'client': client.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Login failed: {str(e)}'}), 500
    finally:
        db.close()


@client_auth_bp.route('/api/client/profile', methods=['GET'])
def get_client_profile():
    """Get client profile (requires token)"""
    token = None
    
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return jsonify({'error': 'Invalid token format'}), 401
    
    if not token:
        return jsonify({'error': 'Authentication token is missing'}), 401
    
    db = SessionLocal()
    try:
        data = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
        client = db.query(Client).filter_by(id=data['client_id']).first()
        
        if not client:
            return jsonify({'error': 'Client not found'}), 404
        
        return jsonify({'client': client.to_dict()}), 200
        
    except jwt.ExpiredSignatureError:
        return jsonify({'error': 'Token has expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'error': 'Invalid token'}), 401
    finally:
        db.close()
