from datetime import datetime, timedelta, time as dt_time
from typing import List, Dict
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session
from models import PlumberSchedule, Client, Appointment, BlockedDate, BlockedTimeSlot, DaySpecificSchedule

def get_active_schedule_for_date(db: Session, target_date) -> PlumberSchedule:
    """
    Get the active schedule for a specific date
    First checks for day-specific schedule, then falls back to default schedule
    Returns the schedule with the latest effective_from date that is <= target_date
    """
    # Check for day-specific schedule first
    day_schedule = db.query(DaySpecificSchedule).filter(
        DaySpecificSchedule.schedule_date == target_date
    ).first()
    
    if day_schedule:
        # Convert DaySpecificSchedule to a schedule-like object
        # Create a temporary object with schedule attributes
        class TempSchedule:
            def __init__(self, ds):
                self.start_time = ds.start_time
                self.end_time = ds.end_time
                self.slot_duration = ds.slot_duration
                self.is_working_day = ds.is_working_day
        
        temp = TempSchedule(day_schedule)
        if not day_schedule.is_working_day:
            return None
        return temp
    
    # Fall back to default schedule
    schedule = db.query(PlumberSchedule).filter(
        and_(
            PlumberSchedule.effective_from <= target_date,
            PlumberSchedule.is_active == True
        )
    ).order_by(PlumberSchedule.effective_from.desc()).first()
    
    return schedule

def is_date_blocked(db: Session, target_date) -> bool:
    """Check if a specific date is completely blocked"""
    blocked = db.query(BlockedDate).filter(
        BlockedDate.blocked_date == target_date
    ).first()
    
    return blocked is not None

def get_blocked_time_slots(db: Session, target_date) -> List[str]:
    """Get all blocked time slots for a specific date"""
    blocked_slots = db.query(BlockedTimeSlot).filter(
        BlockedTimeSlot.blocked_date == target_date
    ).all()
    
    return [slot.blocked_time.strftime('%H:%M') for slot in blocked_slots]

def generate_time_slots(start_time: dt_time, end_time: dt_time, slot_duration: int) -> List[str]:
    """
    Generate time slots between start and end time
    
    Args:
        start_time: Start time (time object)
        end_time: End time (time object)
        slot_duration: Duration of each slot in minutes
    
    Returns:
        List of time strings in HH:MM format
    """
    slots = []
    
    # Convert time to datetime for easier manipulation
    current_datetime = datetime.combine(datetime.today(), start_time)
    end_datetime = datetime.combine(datetime.today(), end_time)
    
    while current_datetime < end_datetime:
        slots.append(current_datetime.strftime('%H:%M'))
        current_datetime += timedelta(minutes=slot_duration)
    
    return slots

def get_booked_slots(db: Session, target_date) -> List[str]:
    """Get all booked time slots for a specific date (excludes cancelled appointments)"""
    appointments = db.query(Appointment).filter(
        and_(
            Appointment.appointment_date == target_date,
            Appointment.status == 'BOOKED'
        )
    ).all()
    
    return [appt.appointment_time.strftime('%H:%M') for appt in appointments]

def get_available_slots(db: Session, target_date) -> Dict:
    """
    Get all available time slots for a specific date
    
    Args:
        db: Database session
        target_date: Date object
    
    Returns:
        Dict with date and available slots
    """
    # Check if date is blocked
    if is_date_blocked(db, target_date):
        return {
            'date': target_date.strftime('%Y-%m-%d'),
            'slots': [],
            'message': 'This date is not available'
        }
    
    # Get active schedule for the date
    schedule = get_active_schedule_for_date(db, target_date)
    
    if not schedule:
        return {
            'date': target_date.strftime('%Y-%m-%d'),
            'slots': [],
            'message': 'No schedule available for this date'
        }
    
    # Generate all possible slots
    all_slots = generate_time_slots(
        schedule.start_time,
        schedule.end_time,
        schedule.slot_duration
    )
    
    # Get booked slots
    booked = get_booked_slots(db, target_date)
    
    # Get blocked time slots
    blocked_times = get_blocked_time_slots(db, target_date)
    
    # Filter out booked and blocked slots
    available = [slot for slot in all_slots if slot not in booked and slot not in blocked_times]
    
    return {
        'date': target_date.strftime('%Y-%m-%d'),
        'slots': available
    }

def create_appointment(db: Session, client_data: Dict, appointment_data: Dict) -> Appointment:
    """
    Create a new appointment
    
    Args:
        db: Database session
        client_data: Dict with client information
        appointment_data: Dict with appointment details
    
    Returns:
        Created Appointment object
    """
    # Create or get client
    client = Client(
        first_name=client_data['first_name'],
        last_name=client_data['last_name'],
        phone=client_data['phone'],
        email=client_data['email'],
        address=client_data.get('address')
    )
    db.add(client)
    db.flush()  # Get client ID without committing
    
    # Get schedule to determine duration
    appointment_date = datetime.strptime(appointment_data['appointment_date'], '%Y-%m-%d').date()
    schedule = get_active_schedule_for_date(db, appointment_date)
    
    if not schedule:
        raise ValueError("No schedule available for this date")
    
    # Create appointment
    appointment_time = datetime.strptime(appointment_data['appointment_time'], '%H:%M').time()
    
    appointment = Appointment(
        client_id=client.id,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        duration=schedule.slot_duration,
        comments=appointment_data.get('comments'),
        status='BOOKED'
    )
    
    db.add(appointment)
    
    return appointment

def create_schedule(db: Session, schedule_data: Dict) -> PlumberSchedule:
    """Create a new plumber schedule"""
    start_time = datetime.strptime(schedule_data['start_time'], '%H:%M').time()
    end_time = datetime.strptime(schedule_data['end_time'], '%H:%M').time()
    
    if end_time <= start_time:
        raise ValueError("End time must be after start time")
    
    effective_from = datetime.strptime(schedule_data['effective_from'], '%Y-%m-%d').date()
    
    schedule = PlumberSchedule(
        start_time=start_time,
        end_time=end_time,
        slot_duration=schedule_data['slot_duration'],
        effective_from=effective_from,
        is_active=True
    )
    
    db.add(schedule)
    
    return schedule

def block_date(db: Session, date_str: str, reason: str = None) -> BlockedDate:
    """Block a specific date"""
    blocked_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    
    # Check if already blocked
    existing = db.query(BlockedDate).filter(
        BlockedDate.blocked_date == blocked_date
    ).first()
    
    if existing:
        raise ValueError("This date is already blocked")
    
    blocked = BlockedDate(
        blocked_date=blocked_date,
        reason=reason
    )
    
    db.add(blocked)
    
    return blocked

def get_upcoming_appointments(db: Session, limit: int = 50) -> List[Dict]:
    """Get upcoming appointments"""
    today = datetime.now().date()
    
    appointments = db.query(Appointment).filter(
        Appointment.appointment_date >= today
    ).order_by(
        Appointment.appointment_date,
        Appointment.appointment_time
    ).limit(limit).all()
    
    result = []
    for appt in appointments:
        result.append({
            'id': appt.id,
            'date': appt.appointment_date.strftime('%Y-%m-%d'),
            'time': appt.appointment_time.strftime('%H:%M'),
            'client_name': f"{appt.client.first_name} {appt.client.last_name}",
            'client_phone': appt.client.phone,
            'client_email': appt.client.email,
            'client_address': appt.client.address,
            'comments': appt.comments,
            'status': appt.status
        })
    
    return result
