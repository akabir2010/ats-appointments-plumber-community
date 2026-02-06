from flask import Blueprint, request, jsonify
from datetime import datetime
from sqlalchemy import and_
from database import SessionLocal
from services import create_schedule, block_date, get_upcoming_appointments
from config import Config
from routes.auth_routes import token_required

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# Legacy password check (for backward compatibility during migration)
def check_admin_password(password: str) -> bool:
    """Check if provided password matches admin password"""
    if password is None:
        return False
    return password == Config.ADMIN_PASSWORD


@admin_bp.route('/schedule', methods=['POST'])
@token_required
def create_plumber_schedule(current_user):
    """Create a new plumber schedule (Admin only)"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['start_time', 'end_time', 'slot_duration', 'effective_from']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    db = SessionLocal()
    try:
        schedule_data = {
            'start_time': data['start_time'],
            'end_time': data['end_time'],
            'slot_duration': data['slot_duration'],
            'effective_from': data['effective_from']
        }
        
        schedule = create_schedule(db, schedule_data)
        db.commit()
        
        return jsonify({
            'message': 'Schedule created successfully',
            'schedule_id': schedule.id,
            'effective_from': schedule.effective_from.strftime('%Y-%m-%d')
        }), 201
        
    except ValueError as e:
        db.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/schedules', methods=['GET'])
@token_required
def get_all_schedules(current_user):
    """Get all schedules (Admin only)"""
    db = SessionLocal()
    try:
        from models import PlumberSchedule
        schedules = db.query(PlumberSchedule).order_by(
            PlumberSchedule.effective_from.desc()
        ).all()
        
        result = [{
            'id': s.id,
            'start_time': s.start_time.strftime('%H:%M'),
            'end_time': s.end_time.strftime('%H:%M'),
            'slot_duration': s.slot_duration,
            'effective_from': s.effective_from.strftime('%Y-%m-%d'),
            'is_active': s.is_active
        } for s in schedules]
        
        return jsonify({'schedules': result}), 200
    finally:
        db.close()


@admin_bp.route('/schedule/<int:schedule_id>', methods=['PUT'])
@token_required
def update_schedule(current_user, schedule_id):
    """Update an active schedule (Admin only)"""
    data = request.get_json()
    
    db = SessionLocal()
    try:
        from models import PlumberSchedule
        schedule = db.query(PlumberSchedule).filter(
            PlumberSchedule.id == schedule_id
        ).first()
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        # Update fields if provided
        if 'start_time' in data:
            start_time = datetime.strptime(data['start_time'], '%H:%M').time()
            schedule.start_time = start_time
        
        if 'end_time' in data:
            end_time = datetime.strptime(data['end_time'], '%H:%M').time()
            schedule.end_time = end_time
        
        if 'slot_duration' in data:
            schedule.slot_duration = data['slot_duration']
        
        if 'effective_from' in data:
            effective_from = datetime.strptime(data['effective_from'], '%Y-%m-%d').date()
            schedule.effective_from = effective_from
        
        # Validate times if both are updated
        if schedule.end_time <= schedule.start_time:
            return jsonify({'error': 'End time must be after start time'}), 400
        
        db.commit()
        
        return jsonify({
            'message': 'Schedule updated successfully',
            'schedule': {
                'id': schedule.id,
                'start_time': schedule.start_time.strftime('%H:%M'),
                'end_time': schedule.end_time.strftime('%H:%M'),
                'slot_duration': schedule.slot_duration,
                'effective_from': schedule.effective_from.strftime('%Y-%m-%d'),
                'is_active': schedule.is_active
            }
        }), 200
    except ValueError as e:
        db.rollback()
        return jsonify({'error': 'Invalid date or time format'}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/schedule/<int:schedule_id>', methods=['DELETE'])
@token_required
def delete_schedule(current_user, schedule_id):
    """Delete a schedule permanently (Admin only). Can only delete inactive schedules."""
    
    db = SessionLocal()
    try:
        from models import PlumberSchedule
        schedule = db.query(PlumberSchedule).filter(
            PlumberSchedule.id == schedule_id
        ).first()
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        # Only allow deletion of inactive schedules
        if schedule.is_active:
            return jsonify({'error': 'Cannot delete active schedule. Please deactivate it first.'}), 400
        
        db.delete(schedule)
        db.commit()
        
        return jsonify({'message': 'Schedule deleted successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/schedule/<int:schedule_id>/deactivate', methods=['PATCH'])
@token_required
def deactivate_schedule(current_user, schedule_id):
    """Deactivate a schedule (Admin only)"""
    
    db = SessionLocal()
    try:
        from models import PlumberSchedule
        schedule = db.query(PlumberSchedule).filter(
            PlumberSchedule.id == schedule_id
        ).first()
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        schedule.is_active = False
        db.commit()
        
        return jsonify({'message': 'Schedule deactivated successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/block-date', methods=['POST'])
@token_required
def block_specific_date(current_user):
    """Block a specific date (Admin only)"""
    data = request.get_json()
    
    # Validate required fields
    if 'blocked_date' not in data:
        return jsonify({'error': 'Missing required field: blocked_date'}), 400
    
    db = SessionLocal()
    try:
        blocked = block_date(db, data['blocked_date'], data.get('reason'))
        db.commit()
        
        return jsonify({
            'message': 'Date blocked successfully',
            'blocked_date': blocked.blocked_date.strftime('%Y-%m-%d'),
            'reason': blocked.reason
        }), 201
        
    except ValueError as e:
        db.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/day-schedule', methods=['POST'])
@token_required
def create_day_schedule(current_user):
    """Create or update a day-specific schedule (Admin only)"""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['schedule_date', 'start_time', 'end_time', 'slot_duration']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    db = SessionLocal()
    try:
        from models import DaySpecificSchedule
        
        schedule_date = datetime.strptime(data['schedule_date'], '%Y-%m-%d').date()
        start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        if end_time <= start_time:
            return jsonify({'error': 'End time must be after start time'}), 400
        
        # Check if schedule already exists for this date
        existing = db.query(DaySpecificSchedule).filter(
            DaySpecificSchedule.schedule_date == schedule_date
        ).first()
        
        if existing:
            # Update existing
            existing.start_time = start_time
            existing.end_time = end_time
            existing.slot_duration = data['slot_duration']
            existing.is_working_day = data.get('is_working_day', True)
            message = 'Schedule updated successfully'
        else:
            # Create new
            day_schedule = DaySpecificSchedule(
                schedule_date=schedule_date,
                start_time=start_time,
                end_time=end_time,
                slot_duration=data['slot_duration'],
                is_working_day=data.get('is_working_day', True)
            )
            db.add(day_schedule)
            message = 'Schedule created successfully'
        
        db.commit()
        
        return jsonify({
            'message': message,
            'schedule_date': schedule_date.strftime('%Y-%m-%d')
        }), 201
        
    except ValueError as e:
        db.rollback()
        return jsonify({'error': 'Invalid date or time format'}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/day-schedules', methods=['GET'])
@token_required
def get_day_schedules(current_user):
    """Get all day-specific schedules (Admin only)"""
    db = SessionLocal()
    try:
        from models import DaySpecificSchedule
        schedules = db.query(DaySpecificSchedule).order_by(
            DaySpecificSchedule.schedule_date.desc()
        ).all()
        
        result = [{
            'id': s.id,
            'schedule_date': s.schedule_date.strftime('%Y-%m-%d'),
            'start_time': s.start_time.strftime('%H:%M'),
            'end_time': s.end_time.strftime('%H:%M'),
            'slot_duration': s.slot_duration,
            'is_working_day': s.is_working_day
        } for s in schedules]
        
        return jsonify({'day_schedules': result}), 200
    finally:
        db.close()


@admin_bp.route('/day-schedule/<int:schedule_id>', methods=['DELETE'])
@token_required
def delete_day_schedule(current_user, schedule_id):
    """Delete a day-specific schedule (Admin only)"""
    
    db = SessionLocal()
    try:
        from models import DaySpecificSchedule
        schedule = db.query(DaySpecificSchedule).filter(
            DaySpecificSchedule.id == schedule_id
        ).first()
        
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        db.delete(schedule)
        db.commit()
        
        return jsonify({'message': 'Day schedule deleted successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/block-timeslot', methods=['POST'])
@token_required
def block_time_slot(current_user):
    """Block a specific time slot on a specific date (Admin only)"""
    data = request.get_json()
    
    # Validate required fields
    if 'blocked_date' not in data or 'blocked_time' not in data:
        return jsonify({'error': 'Missing required fields: blocked_date and blocked_time'}), 400
    
    db = SessionLocal()
    try:
        from models import BlockedTimeSlot
        
        blocked_date = datetime.strptime(data['blocked_date'], '%Y-%m-%d').date()
        blocked_time = datetime.strptime(data['blocked_time'], '%H:%M').time()
        
        # Check if already blocked
        existing = db.query(BlockedTimeSlot).filter(
            and_(
                BlockedTimeSlot.blocked_date == blocked_date,
                BlockedTimeSlot.blocked_time == blocked_time
            )
        ).first()
        
        if existing:
            return jsonify({'error': 'This time slot is already blocked'}), 409
        
        blocked_slot = BlockedTimeSlot(
            blocked_date=blocked_date,
            blocked_time=blocked_time,
            reason=data.get('reason')
        )
        
        db.add(blocked_slot)
        db.commit()
        
        return jsonify({
            'message': 'Time slot blocked successfully',
            'blocked_date': blocked_date.strftime('%Y-%m-%d'),
            'blocked_time': blocked_time.strftime('%H:%M'),
            'reason': blocked_slot.reason
        }), 201
        
    except ValueError as e:
        db.rollback()
        return jsonify({'error': 'Invalid date or time format'}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/blocked-timeslots', methods=['GET'])
@token_required
def get_blocked_time_slots_admin(current_user):
    """Get all blocked time slots (Admin only)"""
    date_str = request.args.get('date')  # Optional: filter by date
    
    db = SessionLocal()
    try:
        from models import BlockedTimeSlot
        
        query = db.query(BlockedTimeSlot)
        
        if date_str:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            query = query.filter(BlockedTimeSlot.blocked_date == target_date)
        
        blocked_slots = query.order_by(
            BlockedTimeSlot.blocked_date,
            BlockedTimeSlot.blocked_time
        ).all()
        
        result = [{
            'id': bs.id,
            'blocked_date': bs.blocked_date.strftime('%Y-%m-%d'),
            'blocked_time': bs.blocked_time.strftime('%H:%M'),
            'reason': bs.reason
        } for bs in blocked_slots]
        
        return jsonify({'blocked_timeslots': result}), 200
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400
    finally:
        db.close()


@admin_bp.route('/unblock-timeslot/<int:slot_id>', methods=['DELETE'])
@token_required
def unblock_time_slot(current_user, slot_id):
    """Unblock a specific time slot (Admin only)"""
    
    db = SessionLocal()
    try:
        from models import BlockedTimeSlot
        
        blocked = db.query(BlockedTimeSlot).filter(
            BlockedTimeSlot.id == slot_id
        ).first()
        
        if not blocked:
            return jsonify({'error': 'Blocked time slot not found'}), 404
        
        db.delete(blocked)
        db.commit()
        
        return jsonify({'message': 'Time slot unblocked successfully'}), 200
        
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()


@admin_bp.route('/appointments', methods=['GET'])
@token_required
def get_admin_appointments(current_user):
    """Get upcoming appointments (Admin only)"""
    
    db = SessionLocal()
    try:
        appointments = get_upcoming_appointments(db)
        return jsonify({'appointments': appointments}), 200
    finally:
        db.close()


@admin_bp.route('/appointments/<int:appointment_id>', methods=['DELETE'])
@token_required
def delete_appointment(current_user, appointment_id):
    """Delete an appointment (Admin only)"""
    
    db = SessionLocal()
    try:
        from models import Appointment
        appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        db.delete(appointment)
        db.commit()
        
        return jsonify({'message': 'Appointment deleted successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@admin_bp.route('/appointments/<int:appointment_id>/status', methods=['PUT'])
@token_required
def update_appointment_status(current_user, appointment_id):
    """Update appointment status (Admin only)"""
    data = request.get_json()
    new_status = data.get('status')
    
    if not new_status:
        return jsonify({'error': 'Status is required'}), 400
    
    # Validate status
    valid_statuses = ['BOOKED', 'COMPLETED', 'CANCELLED', 'NO_SHOW']
    if new_status not in valid_statuses:
        return jsonify({'error': f'Invalid status. Must be one of: {valid_statuses}'}), 400
    
    db = SessionLocal()
    try:
        from models import Appointment
        appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        appointment.status = new_status
        db.commit()
        
        return jsonify({
            'message': 'Appointment status updated successfully',
            'appointment_id': appointment_id,
            'new_status': new_status
        }), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@admin_bp.route('/blocked-dates', methods=['GET'])
@token_required
def get_blocked_dates(current_user):
    """Get all blocked dates (Admin only)"""
    
    db = SessionLocal()
    try:
        from models import BlockedDate
        blocked_dates = db.query(BlockedDate).order_by(BlockedDate.blocked_date).all()
        
        result = [{
            'id': bd.id,
            'blocked_date': bd.blocked_date.strftime('%Y-%m-%d'),
            'reason': bd.reason
        } for bd in blocked_dates]
        
        return jsonify({'blocked_dates': result}), 200
    finally:
        db.close()


@admin_bp.route('/unblock-date/<date_str>', methods=['DELETE'])
@token_required
def unblock_date(current_user, date_str):
    """Unblock a specific date (Admin only)"""
    
    db = SessionLocal()
    try:
        from models import BlockedDate
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        blocked = db.query(BlockedDate).filter(
            BlockedDate.blocked_date == target_date
        ).first()
        
        if not blocked:
            return jsonify({'error': 'Date is not blocked'}), 404
        
        db.delete(blocked)
        db.commit()
        
        return jsonify({'message': 'Date unblocked successfully'}), 200
        
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400
    except Exception as e:
        db.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500
    finally:
        db.close()
