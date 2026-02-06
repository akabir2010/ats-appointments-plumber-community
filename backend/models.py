"""
DEPRECATED: This file has been reorganized into the models/ folder.
Please import from the models package instead.

Example:
    from models import PlumberSchedule, Client, Appointment
"""

# For backward compatibility, re-export all models
from models import (
    PlumberSchedule,
    DaySpecificSchedule,
    Client,
    Appointment,
    BlockedDate,
    BlockedTimeSlot
)

__all__ = [
    'PlumberSchedule',
    'DaySpecificSchedule',
    'Client',
    'Appointment',
    'BlockedDate',
    'BlockedTimeSlot'
]
