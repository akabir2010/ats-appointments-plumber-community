import React, { useState, useEffect } from 'react';
import DatePicker from 'react-datepicker';
import 'react-datepicker/dist/react-datepicker.css';
import { getAvailableSlots, createBooking } from '../api';
import axios from 'axios';

function ClientBooking({ clientUser }) {
  const [selectedDate, setSelectedDate] = useState(null);
  const [availableSlots, setAvailableSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ text: '', type: '' });
  const [myAppointments, setMyAppointments] = useState([]);
  const [loadingAppointments, setLoadingAppointments] = useState(true);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    phone: '',
    email: '',
    address: '',
    comments: '',
  });

  // Check authentication status
  useEffect(() => {
    const token = localStorage.getItem('clientToken');
    setIsAuthenticated(!!token);
  }, []);

  // Pre-fill form data with logged-in user's information
  useEffect(() => {
    if (clientUser) {
      setFormData({
        first_name: clientUser.first_name || '',
        last_name: clientUser.last_name || '',
        email: clientUser.email || '',
        phone: clientUser.phone || '',
        address: clientUser.address || '',
        comments: '',
      });
    }
  }, [clientUser]);

  // Fetch user's appointments on component mount only if authenticated
  useEffect(() => {
    if (isAuthenticated) {
      fetchMyAppointments();
    } else {
      setLoadingAppointments(false);
    }
  }, [isAuthenticated]);

  // Fetch available slots when date changes
  useEffect(() => {
    if (selectedDate) {
      fetchAvailableSlots();
    }
  }, [selectedDate]);

  const fetchMyAppointments = async () => {
    setLoadingAppointments(true);
    try {
      const token = localStorage.getItem('clientToken');
      if (!token) {
        console.log('No client token found');
        setLoadingAppointments(false);
        return;
      }

      const response = await axios.get('http://localhost:5000/api/my-appointments', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      console.log('My appointments:', response.data.appointments);
      setMyAppointments(response.data.appointments || []);
    } catch (error) {
      console.error('Error fetching appointments:', error);
      setMyAppointments([]);
    } finally {
      setLoadingAppointments(false);
    }
  };

  const handleCancelAppointment = async (appointmentId) => {
    if (!window.confirm('Are you sure you want to cancel this appointment?')) {
      return;
    }

    try {
      const token = localStorage.getItem('clientToken');
      const response = await axios.post(
        `http://localhost:5000/api/appointments/${appointmentId}/cancel`,
        {},
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      setMessage({ 
        text: response.data.message || 'Appointment cancelled successfully', 
        type: 'success' 
      });

      // Refresh appointments list
      fetchMyAppointments();
      
      // Refresh available slots if a date is selected
      if (selectedDate) {
        fetchAvailableSlots();
      }
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to cancel appointment';
      setMessage({ text: errorMsg, type: 'error' });
    }
  };

  const fetchAvailableSlots = async () => {
    setLoading(true);
    setSelectedSlot(null);
    setMessage({ text: '', type: '' });
    
    try {
      const dateStr = selectedDate.toISOString().split('T')[0];
      const data = await getAvailableSlots(dateStr);
      
      setAvailableSlots(data.slots || []);
      
      if (data.message) {
        setMessage({ text: data.message, type: 'info' });
      } else if (data.slots.length === 0) {
        setMessage({ text: 'No available slots for this date', type: 'info' });
      }
    } catch (error) {
      setMessage({ text: 'Error fetching available slots', type: 'error' });
      setAvailableSlots([]);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!selectedDate || !selectedSlot) {
      setMessage({ text: 'Please select a date and time slot', type: 'error' });
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const bookingData = {
        ...formData,
        appointment_date: selectedDate.toISOString().split('T')[0],
        appointment_time: selectedSlot,
      };

      const response = await createBooking(bookingData);
      
      setMessage({ 
        text: `Booking confirmed for ${response.date} at ${response.time}!`, 
        type: 'success' 
      });
      
      // Refresh appointments list
      fetchMyAppointments();
      
      // Reset form
      setFormData({
        first_name: '',
        last_name: '',
        phone: '',
        email: '',
        address: '',
      });
      setSelectedDate(null);
      setSelectedSlot(null);
      setAvailableSlots([]);
      
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to create booking';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h2 style={{ marginBottom: '30px', color: '#333' }}>Current Appointments</h2>
      
      {/* My Appointments Section - Only show for authenticated users */}
      {isAuthenticated && (
        <div style={{ marginBottom: '40px', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
          <h3 style={{ marginTop: '0', color: '#555', fontSize: '20px' }}>My Appointments</h3>
          
          {loadingAppointments ? (
            <div style={{ textAlign: 'center', padding: '20px', color: '#666' }}>
              Loading your appointments...
            </div>
          ) : myAppointments.length > 0 ? (
            <div style={{ display: 'grid', gap: '15px' }}>
            {myAppointments.map((appt) => (
              <div 
                key={appt.id} 
                style={{
                  padding: '15px',
                  backgroundColor: 'white',
                  borderRadius: '6px',
                  border: '1px solid #ddd',
                  display: 'grid',
                  gridTemplateColumns: 'auto 1fr auto auto',
                  gap: '15px',
                  alignItems: 'center'
                }}
              >
                <div>
                  <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#667eea' }}>
                    {appt.date.split('-')[2]}
                  </div>
                  <div style={{ fontSize: '12px', color: '#666', textTransform: 'uppercase' }}>
                    {new Date(appt.date + 'T12:00:00').toLocaleDateString('en-US', { month: 'short' })}
                  </div>
                </div>
                <div>
                  <div style={{ fontWeight: '500', fontSize: '16px', color: '#333' }}>
                    {appt.time} ({appt.duration} min)
                  </div>
                  <div style={{ fontSize: '14px', color: '#666', marginTop: '4px' }}>
                    {new Date(appt.date + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
                  </div>
                </div>
                <div>
                  <span style={{
                    padding: '6px 12px',
                    borderRadius: '20px',
                    fontSize: '12px',
                    fontWeight: '600',
                    backgroundColor: appt.status === 'BOOKED' ? '#d4edda' : appt.status === 'CANCELLED' ? '#f8d7da' : '#fff3cd',
                    color: appt.status === 'BOOKED' ? '#155724' : appt.status === 'CANCELLED' ? '#721c24' : '#856404'
                  }}>
                    {appt.status}
                  </span>
                </div>
                <div>
                  {appt.status === 'BOOKED' && (
                    <button
                      onClick={() => handleCancelAppointment(appt.id)}
                      style={{
                        padding: '8px 16px',
                        backgroundColor: '#dc3545',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        fontSize: '14px',
                        cursor: 'pointer',
                        fontWeight: '500',
                        transition: 'background-color 0.2s'
                      }}
                      onMouseOver={(e) => e.target.style.backgroundColor = '#c82333'}
                      onMouseOut={(e) => e.target.style.backgroundColor = '#dc3545'}
                    >
                      Cancel
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div style={{ textAlign: 'center', padding: '30px', color: '#666' }}>
            <p style={{ margin: '0', fontSize: '16px' }}>You don't have any appointments yet.</p>
            <p style={{ margin: '10px 0 0 0', fontSize: '14px' }}>Book your first appointment below!</p>
          </div>
        )}
        </div>
      )}
      
      <h3 style={{ marginTop: '0', marginBottom: '20px', color: '#555' }}>Book New Appointment</h3>
      
      {message.text && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        {/* Date Selection */}
        <div className="form-group">
          <label>Select Date</label>
          <div className="date-picker-wrapper">
            <DatePicker
              selected={selectedDate}
              onChange={(date) => setSelectedDate(date)}
              minDate={new Date()}
              dateFormat="yyyy-MM-dd"
              placeholderText="Click to select a date"
              className="date-input"
            />
          </div>
        </div>

        {/* Available Slots */}
        {selectedDate && (
          <div className="form-group">
            <label>Available Time Slots</label>
            {loading ? (
              <div className="loading">Loading slots...</div>
            ) : availableSlots.length > 0 ? (
              <div className="slots-grid">
                {availableSlots.map((slot) => (
                  <button
                    key={slot}
                    type="button"
                    className={`slot-button ${selectedSlot === slot ? 'selected' : ''}`}
                    onClick={() => setSelectedSlot(slot)}
                  >
                    {slot}
                  </button>
                ))}
              </div>
            ) : (
              <p style={{ color: '#666', marginTop: '10px' }}>
                No available slots for this date
              </p>
            )}
          </div>
        )}

        {/* Client Information Form */}
        {selectedSlot && (
          <>
            <div className="form-group">
              <label>First Name *</label>
              <input
                type="text"
                name="first_name"
                value={formData.first_name}
                onChange={handleInputChange}
                required
                placeholder="Enter your first name"
                readOnly={isAuthenticated}
                style={isAuthenticated ? { backgroundColor: '#f8f9fa', cursor: 'not-allowed' } : {}}
              />
            </div>

            <div className="form-group">
              <label>Last Name *</label>
              <input
                type="text"
                name="last_name"
                value={formData.last_name}
                onChange={handleInputChange}
                required
                placeholder="Enter your last name"
                readOnly={isAuthenticated}
                style={isAuthenticated ? { backgroundColor: '#f8f9fa', cursor: 'not-allowed' } : {}}
              />
            </div>

            <div className="form-group">
              <label>Phone Number *</label>
              <input
                type="tel"
                name="phone"
                value={formData.phone}
                onChange={handleInputChange}
                required
                placeholder="Enter your phone number"
                readOnly={isAuthenticated}
                style={isAuthenticated ? { backgroundColor: '#f8f9fa', cursor: 'not-allowed' } : {}}
              />
            </div>

            <div className="form-group">
              <label>Email *</label>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleInputChange}
                required
                placeholder="Enter your email"
                readOnly={isAuthenticated}
                style={isAuthenticated ? { backgroundColor: '#f8f9fa', cursor: 'not-allowed' } : {}}
              />
            </div>

            <div className="form-group">
              <label>Address {isAuthenticated ? '' : '(Optional)'}</label>
              <textarea
                name="address"
                value={formData.address}
                onChange={handleInputChange}
                placeholder="Enter your address (optional)"
                readOnly={isAuthenticated}
                style={isAuthenticated ? { backgroundColor: '#f8f9fa', cursor: 'not-allowed' } : {}}
              />
            </div>

            <div className="form-group">
              <label>Comments or Special Requests (Optional)</label>
              <textarea
                name="comments"
                value={formData.comments}
                onChange={handleInputChange}
                placeholder="Add any special requests or comments for your appointment..."
                rows="4"
                style={{ resize: 'vertical', minHeight: '80px' }}
              />
            </div>

            <button 
              type="submit" 
              className="submit-button"
              disabled={loading}
            >
              {loading ? 'Booking...' : 'Confirm Booking'}
            </button>
          </>
        )}
      </form>
    </div>
  );
}

export default ClientBooking;
