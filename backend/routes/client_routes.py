from flask import Blueprint, request, jsonify
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from database import SessionLocal
from services import get_available_slots, create_appointment
from models import Client, Appointment
from routes.client_auth_routes import client_token_required

client_bp = Blueprint('client', __name__, url_prefix='/api')


@client_bp.route('/availability', methods=['GET'])
def get_availability():
    """Get available time slots for a specific date"""
    date_str = request.args.get('date')
    
    if not date_str:
        return jsonify({'error': 'Date parameter is required'}), 400
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    
    db = SessionLocal()
    try:
        result = get_available_slots(db, target_date)
        return jsonify(result), 200
    finally:
        db.close()


@client_bp.route('/bookings', methods=['POST'])
def create_booking():
    """Create a new appointment booking"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['first_name', 'last_name', 'phone', 'email', 'appointment_date', 'appointment_time']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    db = SessionLocal()
    try:
        # Check if user is authenticated via token
        client_id = None
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
                # Decode token to get client_id
                import jwt
                from config import Config
                decoded = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
                client_id = decoded.get('client_id')
            except:
                # Token is invalid, proceed as guest
                pass
        
        appointment_data = {
            'appointment_date': data['appointment_date'],
            'appointment_time': data['appointment_time'],
            'comments': data.get('comments')
        }
        
        # If authenticated, use existing client
        if client_id:
            client = db.query(Client).filter_by(id=client_id).first()
            if not client:
                return jsonify({'error': 'Client not found'}), 404
            
            # Get schedule to determine duration
            from services import get_active_schedule_for_date
            appointment_date = datetime.strptime(appointment_data['appointment_date'], '%Y-%m-%d').date()
            schedule = get_active_schedule_for_date(db, appointment_date)
            
            if not schedule:
                return jsonify({'error': 'No schedule available for this date'}), 400
            
            # Create appointment for authenticated user
            appointment_time = datetime.strptime(appointment_data['appointment_time'], '%H:%M').time()
            appointment = Appointment(
                client_id=client.id,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                duration=schedule.slot_duration,
                comments=data.get('comments'),
                status='BOOKED'
            )
            db.add(appointment)
        else:
            # Guest booking - create new client record
            client_data = {
                'first_name': data['first_name'],
                'last_name': data['last_name'],
                'phone': data['phone'],
                'email': data['email'],
                'address': data.get('address')  # Optional field
            }
            
            # Create appointment for guest
            appointment = create_appointment(db, client_data, appointment_data)
        
        db.commit()
        
        return jsonify({
            'message': 'Booking created successfully',
            'appointment_id': appointment.id,
            'date': appointment.appointment_date.strftime('%Y-%m-%d'),
            'time': appointment.appointment_time.strftime('%H:%M')
        }), 201
        
    except IntegrityError:
        db.rollback()
        return jsonify({'error': 'This time slot is already booked'}), 409
    except ValueError as e:
        db.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@client_bp.route('/my-appointments', methods=['GET'])
@client_token_required
def get_my_appointments(current_client_data):
    """Get all appointments for the logged-in client"""
    db = SessionLocal()
    try:
        # Get client by ID from JWT token
        client = db.query(Client).filter_by(id=current_client_data['client_id']).first()
        
        if not client:
            return jsonify({'error': 'Client not found'}), 404
        
        # Get all appointments for this client
        appointments = db.query(Appointment).filter_by(client_id=client.id).order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
        
        result = []
        for appt in appointments:
            result.append({
                'id': appt.id,
                'date': appt.appointment_date.strftime('%Y-%m-%d'),
                'time': appt.appointment_time.strftime('%H:%M'),
                'duration': appt.duration,
                'status': appt.status,
                'created_at': appt.created_at.strftime('%Y-%m-%d %H:%M:%S') if appt.created_at else None
            })
        
        return jsonify({'appointments': result}), 200
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@client_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
@client_token_required
def cancel_appointment(current_client_data, appointment_id):
    """Cancel an appointment (client can only cancel their own appointments)"""
    db = SessionLocal()
    try:
        # Get the appointment
        appointment = db.query(Appointment).filter_by(id=appointment_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Verify the appointment belongs to the logged-in client
        if appointment.client_id != current_client_data['client_id']:
            return jsonify({'error': 'Unauthorized to cancel this appointment'}), 403
        
        # Check if appointment is already cancelled
        if appointment.status == 'CANCELLED':
            return jsonify({'error': 'Appointment is already cancelled'}), 400
        
        # Update status to CANCELLED
        appointment.status = 'CANCELLED'
        db.commit()
        
        return jsonify({
            'message': 'Appointment cancelled successfully',
            'appointment': {
                'id': appointment.id,
                'date': appointment.appointment_date.strftime('%Y-%m-%d'),
                'time': appointment.appointment_time.strftime('%H:%M'),
                'status': appointment.status
            }
        }), 200
        
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()
