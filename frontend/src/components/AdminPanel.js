import React, { useState, useEffect } from 'react';
import { createSchedule, getSchedules, updateSchedule, deactivateSchedule, deleteSchedule, createDaySchedule, getDaySchedules, deleteDaySchedule, blockDate, blockTimeSlot, getAppointments, deleteAppointment, getBlockedDates, unblockDate, getBlockedTimeSlots, unblockTimeSlot, getAvailableSlots, updateAppointmentStatus } from '../api';

function AdminPanel() {
  const [activeTab, setActiveTab] = useState('schedule');
  const [message, setMessage] = useState({ text: '', type: '' });
  const [loading, setLoading] = useState(false);
  const [appointments, setAppointments] = useState([]);
  const [blockedDates, setBlockedDates] = useState([]);
  const [schedules, setSchedules] = useState([]);
  const [blockedTimeSlots, setBlockedTimeSlots] = useState([]);
  const [daySchedules, setDaySchedules] = useState([]);
  const [availableSlotsForBlock, setAvailableSlotsForBlock] = useState([]);
  const [selectedDateForSlotBlock, setSelectedDateForSlotBlock] = useState('');
  const [slotBlockReason, setSlotBlockReason] = useState('');
  const [editingSchedule, setEditingSchedule] = useState(null);
  const [editScheduleForm, setEditScheduleForm] = useState({});
  const [sortColumn, setSortColumn] = useState('date');
  const [sortDirection, setSortDirection] = useState('asc');
  const [filterDate, setFilterDate] = useState('');
  const [filterStatus, setFilterStatus] = useState('');

  // Day schedule form
  const [dayScheduleForm, setDayScheduleForm] = useState({
    schedule_date: new Date().toISOString().split('T')[0],
    start_time: '09:00',
    end_time: '17:00',
    slot_duration: 30,
    is_working_day: true,
  });

  // Schedule form
  const [scheduleForm, setScheduleForm] = useState({
    start_time: '09:00',
    end_time: '17:00',
    slot_duration: 30,
    effective_from: new Date().toISOString().split('T')[0],
  });

  // Block date form
  const [blockDateForm, setBlockDateForm] = useState({
    blocked_date: new Date().toISOString().split('T')[0],
    reason: '',
  });

  useEffect(() => {
    if (activeTab === 'appointments') {
      fetchAppointments();
    }
    if (activeTab === 'block') {
      fetchBlockedDates();
      fetchBlockedTimeSlots();
    }
    if (activeTab === 'schedule') {
      fetchSchedules();
      fetchDaySchedules();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab]);

  const fetchAppointments = async () => {
    setLoading(true);
    try {
      const data = await getAppointments();
      setAppointments(data.appointments || []);
    } catch (error) {
      setMessage({ text: 'Error fetching appointments', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleSort = (column) => {
    if (sortColumn === column) {
      // Toggle direction if same column
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      // New column, default to ascending
      setSortColumn(column);
      setSortDirection('asc');
    }
  };

  const getSortedAppointments = () => {
    // First, apply filters
    let filtered = appointments.filter(appointment => {
      const matchesDate = !filterDate || appointment.date === filterDate;
      const matchesStatus = !filterStatus || appointment.status === filterStatus;
      return matchesDate && matchesStatus;
    });

    // Then sort
    const sorted = [...filtered].sort((a, b) => {
      let aValue, bValue;

      if (sortColumn === 'date') {
        // Combine date and time for proper sorting
        aValue = new Date(`${a.date} ${a.time}`);
        bValue = new Date(`${b.date} ${b.time}`);
      } else if (sortColumn === 'time') {
        // Sort by time only
        aValue = a.time;
        bValue = b.time;
      } else if (sortColumn === 'status') {
        // Define status priority for sorting
        const statusPriority = {
          'BOOKED': 1,
          'COMPLETED': 2,
          'CANCELLED': 3,
          'NO_SHOW': 4
        };
        aValue = statusPriority[a.status] || 999;
        bValue = statusPriority[b.status] || 999;
      }

      if (sortDirection === 'asc') {
        return aValue > bValue ? 1 : aValue < bValue ? -1 : 0;
      } else {
        return aValue < bValue ? 1 : aValue > bValue ? -1 : 0;
      }
    });

    return sorted;
  };

  const fetchBlockedDates = async () => {
    setLoading(true);
    try {
      const data = await getBlockedDates();
      setBlockedDates(data.blocked_dates || []);
    } catch (error) {
      setMessage({ text: 'Error fetching blocked dates', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const fetchSchedules = async () => {
    setLoading(true);
    try {
      const data = await getSchedules();
      setSchedules(data.schedules || []);
    } catch (error) {
      setMessage({ text: 'Error fetching schedules', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const fetchDaySchedules = async () => {
    try {
      const data = await getDaySchedules();
      setDaySchedules(data.day_schedules || []);
    } catch (error) {
      setMessage({ text: 'Error fetching day schedules', type: 'error' });
    }
  };

  const fetchBlockedTimeSlots = async () => {
    try {
      const data = await getBlockedTimeSlots(null); // Show all blocked slots
      setBlockedTimeSlots(data.blocked_timeslots || []);
    } catch (error) {
      setMessage({ text: 'Error fetching blocked time slots', type: 'error' });
    }
  };

  const fetchAvailableSlotsForDate = async (date) => {
    try {
      const data = await getAvailableSlots(date);
      setAvailableSlotsForBlock(data.slots || []);
    } catch (error) {
      setMessage({ text: 'Error fetching available slots', type: 'error' });
      setAvailableSlotsForBlock([]);
    }
  };

  const handleScheduleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await createSchedule(scheduleForm);
      setMessage({ text: response.message, type: 'success' });
      fetchSchedules();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to create schedule';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleDeactivateSchedule = async (scheduleId) => {
    if (!window.confirm('Are you sure you want to deactivate this schedule?')) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await deactivateSchedule(scheduleId);
      setMessage({ text: response.message, type: 'success' });
      fetchSchedules();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to deactivate schedule';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSchedule = async (scheduleId) => {
    if (!window.confirm('Are you sure you want to permanently delete this schedule? This action cannot be undone.')) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await deleteSchedule(scheduleId);
      setMessage({ text: response.message, type: 'success' });
      fetchSchedules();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to delete schedule';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleEditSchedule = (schedule) => {
    setEditingSchedule(schedule.id);
    setEditScheduleForm({
      start_time: schedule.start_time,
      end_time: schedule.end_time,
      slot_duration: schedule.slot_duration,
      effective_from: schedule.effective_from,
    });
  };

  const handleCancelEdit = () => {
    setEditingSchedule(null);
    setEditScheduleForm({});
  };

  const handleUpdateSchedule = async (scheduleId) => {
    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await updateSchedule(scheduleId, editScheduleForm);
      setMessage({ text: response.message, type: 'success' });
      setEditingSchedule(null);
      setEditScheduleForm({});
      fetchSchedules();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to update schedule';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleDayScheduleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await createDaySchedule(dayScheduleForm);
      setMessage({ text: response.message, type: 'success' });
      setDayScheduleForm({
        schedule_date: new Date().toISOString().split('T')[0],
        start_time: '09:00',
        end_time: '17:00',
        slot_duration: 30,
        is_working_day: true,
      });
      fetchDaySchedules();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to create day schedule';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDaySchedule = async (scheduleId) => {
    if (!window.confirm('Are you sure you want to delete this day schedule?')) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await deleteDaySchedule(scheduleId);
      setMessage({ text: response.message, type: 'success' });
      fetchDaySchedules();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to delete day schedule';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleBlockDateSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await blockDate(
        blockDateForm.blocked_date,
        blockDateForm.reason
      );
      setMessage({ text: response.message, type: 'success' });
      setBlockDateForm({
        blocked_date: new Date().toISOString().split('T')[0],
        reason: '',
      });
      fetchBlockedDates();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to block date';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleDateChangeForSlotBlock = async (date) => {
    setSelectedDateForSlotBlock(date);
    if (date) {
      await fetchAvailableSlotsForDate(date);
      await fetchBlockedTimeSlots();
    }
  };

  const handleBlockTimeSlot = async (time) => {
    if (!window.confirm(`Block ${time} on ${selectedDateForSlotBlock}?`)) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await blockTimeSlot(
        selectedDateForSlotBlock,
        time,
        slotBlockReason
      );
      setMessage({ text: response.message, type: 'success' });
      setSlotBlockReason('');
      await fetchAvailableSlotsForDate(selectedDateForSlotBlock);
      await fetchBlockedTimeSlots();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to block time slot';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleUnblockTimeSlot = async (slotId) => {
    if (!window.confirm('Are you sure you want to unblock this time slot?')) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await unblockTimeSlot(slotId);
      setMessage({ text: response.message, type: 'success' });
      await fetchBlockedTimeSlots();
      if (selectedDateForSlotBlock) {
        await fetchAvailableSlotsForDate(selectedDateForSlotBlock);
      }
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to unblock time slot';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleUnblockDate = async (dateStr) => {
    if (!window.confirm(`Are you sure you want to unblock ${dateStr}?`)) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await unblockDate(dateStr);
      setMessage({ text: response.message, type: 'success' });
      fetchBlockedDates();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to unblock date';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (appointmentId, newStatus) => {
    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await updateAppointmentStatus(appointmentId, newStatus);
      setMessage({ text: response.message, type: 'success' });
      fetchAppointments();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to update appointment status';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteAppointment = async (appointmentId) => {
    if (!window.confirm('Are you sure you want to delete this appointment? This action cannot be undone.')) {
      return;
    }

    setLoading(true);
    setMessage({ text: '', type: '' });

    try {
      const response = await deleteAppointment(appointmentId);
      setMessage({ text: response.message, type: 'success' });
      fetchAppointments();
    } catch (error) {
      const errorMsg = error.response?.data?.error || 'Failed to delete appointment';
      setMessage({ text: errorMsg, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="card">
        <h2 style={{ marginBottom: '20px', color: '#333' }}>Admin Panel</h2>
        
        {message.text && (
          <div className={`message ${message.type}`}>
            {message.text}
          </div>
        )}

        {/* Tab Navigation */}
        <div style={{ display: 'flex', gap: '10px', marginBottom: '30px', flexWrap: 'wrap' }}>
          <button
            className={`nav-button ${activeTab === 'schedule' ? 'active' : ''}`}
            onClick={() => setActiveTab('schedule')}
          >
            Manage Schedule
          </button>
          <button
            className={`nav-button ${activeTab === 'block' ? 'active' : ''}`}
            onClick={() => setActiveTab('block')}
          >
            Block Dates / Slots
          </button>
          <button
            className={`nav-button ${activeTab === 'appointments' ? 'active' : ''}`}
            onClick={() => setActiveTab('appointments')}
          >
            View Appointments
          </button>
        </div>

        {/* Schedule Management */}
        {activeTab === 'schedule' && (
          <div>
            <form onSubmit={handleScheduleSubmit} className="admin-form">
              <div className="form-group">
                <label>Start Time</label>
                <input
                  type="time"
                  value={scheduleForm.start_time}
                  onChange={(e) =>
                    setScheduleForm({ ...scheduleForm, start_time: e.target.value })
                  }
                  required
                />
              </div>

              <div className="form-group">
                <label>End Time</label>
                <input
                  type="time"
                  value={scheduleForm.end_time}
                  onChange={(e) =>
                    setScheduleForm({ ...scheduleForm, end_time: e.target.value })
                  }
                  required
                />
              </div>

              <div className="form-group">
                <label>Slot Duration (minutes)</label>
                <input
                  type="number"
                  value={scheduleForm.slot_duration}
                  onChange={(e) =>
                    setScheduleForm({ ...scheduleForm, slot_duration: parseInt(e.target.value) })
                  }
                  min="15"
                  step="15"
                  required
                />
              </div>

              <div className="form-group">
                <label>Effective From Date</label>
                <input
                  type="date"
                  value={scheduleForm.effective_from}
                  onChange={(e) =>
                    setScheduleForm({ ...scheduleForm, effective_from: e.target.value })
                  }
                  required
                />
              </div>

              <div className="form-group full-width">
                <button type="submit" className="submit-button" disabled={loading}>
                  {loading ? 'Creating...' : 'Create Schedule'}
                </button>
              </div>
            </form>

            {/* Existing Schedules */}
            <div style={{ marginTop: '40px' }}>
              <h3 style={{ marginBottom: '20px', color: '#333' }}>Default Schedules</h3>
              {loading ? (
                <div className="loading">Loading schedules...</div>
              ) : schedules.length > 0 ? (
                <table className="appointments-table">
                  <thead>
                    <tr>
                      <th>Start Time</th>
                      <th>End Time</th>
                      <th>Duration</th>
                      <th>Effective From</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {schedules.map((schedule) => (
                      <tr key={schedule.id}>
                        {editingSchedule === schedule.id ? (
                          <>
                            <td>
                              <input
                                type="time"
                                value={editScheduleForm.start_time}
                                onChange={(e) => setEditScheduleForm({ ...editScheduleForm, start_time: e.target.value })}
                                style={{ width: '100%', padding: '4px' }}
                              />
                            </td>
                            <td>
                              <input
                                type="time"
                                value={editScheduleForm.end_time}
                                onChange={(e) => setEditScheduleForm({ ...editScheduleForm, end_time: e.target.value })}
                                style={{ width: '100%', padding: '4px' }}
                              />
                            </td>
                            <td>
                              <input
                                type="number"
                                value={editScheduleForm.slot_duration}
                                onChange={(e) => setEditScheduleForm({ ...editScheduleForm, slot_duration: parseInt(e.target.value) })}
                                min="15"
                                step="15"
                                style={{ width: '100%', padding: '4px' }}
                              />
                            </td>
                            <td>
                              <input
                                type="date"
                                value={editScheduleForm.effective_from}
                                onChange={(e) => setEditScheduleForm({ ...editScheduleForm, effective_from: e.target.value })}
                                style={{ width: '100%', padding: '4px' }}
                              />
                            </td>
                            <td>
                              <span style={{
                                color: schedule.is_active ? '#28a745' : '#dc3545',
                                fontWeight: 'bold'
                              }}>
                                {schedule.is_active ? 'Active' : 'Inactive'}
                              </span>
                            </td>
                            <td>
                              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                                <button
                                  onClick={() => handleUpdateSchedule(schedule.id)}
                                  disabled={loading}
                                  style={{
                                    background: '#28a745',
                                    color: 'white',
                                    border: 'none',
                                    padding: '6px 12px',
                                    borderRadius: '4px',
                                    cursor: 'pointer',
                                    fontSize: '0.85rem'
                                  }}
                                >
                                  Save
                                </button>
                                <button
                                  onClick={handleCancelEdit}
                                  style={{
                                    background: '#6c757d',
                                    color: 'white',
                                    border: 'none',
                                    padding: '6px 12px',
                                    borderRadius: '4px',
                                    cursor: 'pointer',
                                    fontSize: '0.85rem'
                                  }}
                                >
                                  Cancel
                                </button>
                              </div>
                            </td>
                          </>
                        ) : (
                          <>
                            <td>{schedule.start_time}</td>
                            <td>{schedule.end_time}</td>
                            <td>{schedule.slot_duration} min</td>
                            <td>{schedule.effective_from}</td>
                            <td>
                              <span style={{
                                color: schedule.is_active ? '#28a745' : '#dc3545',
                                fontWeight: 'bold'
                              }}>
                                {schedule.is_active ? 'Active' : 'Inactive'}
                              </span>
                            </td>
                            <td>
                              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                                {schedule.is_active && (
                                  <>
                                    <button
                                      onClick={() => handleEditSchedule(schedule)}
                                      style={{
                                        background: '#007bff',
                                        color: 'white',
                                        border: 'none',
                                        padding: '6px 12px',
                                        borderRadius: '4px',
                                        cursor: 'pointer',
                                        fontSize: '0.85rem'
                                      }}
                                    >
                                      Edit
                                    </button>
                                    <button
                                      onClick={() => handleDeactivateSchedule(schedule.id)}
                                      style={{
                                        background: '#ffc107',
                                        color: '#333',
                                        border: 'none',
                                        padding: '6px 12px',
                                        borderRadius: '4px',
                                        cursor: 'pointer',
                                        fontSize: '0.85rem'
                                      }}
                                    >
                                      Deactivate
                                    </button>
                                  </>
                                )}
                                {!schedule.is_active && (
                                  <button
                                    onClick={() => handleDeleteSchedule(schedule.id)}
                                    style={{
                                      background: '#dc3545',
                                      color: 'white',
                                      border: 'none',
                                      padding: '6px 12px',
                                      borderRadius: '4px',
                                      cursor: 'pointer',
                                      fontSize: '0.85rem'
                                    }}
                                  >
                                    Delete
                                  </button>
                                )}
                              </div>
                            </td>
                          </>
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                  No schedules found
                </p>
              )}
            </div>

            {/* Day-Specific Schedules */}
            <div style={{ marginTop: '40px', paddingTop: '40px', borderTop: '2px solid #e0e0e0' }}>
              <h3 style={{ marginBottom: '20px', color: '#333' }}>Day-Specific Schedules</h3>
              <p style={{ marginBottom: '20px', color: '#666' }}>
                Set custom schedule for specific dates (overrides default schedule)
              </p>
              
              <form onSubmit={handleDayScheduleSubmit} className="admin-form">
                <div className="form-group">
                  <label>Select Date</label>
                  <input
                    type="date"
                    value={dayScheduleForm.schedule_date}
                    onChange={(e) =>
                      setDayScheduleForm({ ...dayScheduleForm, schedule_date: e.target.value })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Start Time</label>
                  <input
                    type="time"
                    value={dayScheduleForm.start_time}
                    onChange={(e) =>
                      setDayScheduleForm({ ...dayScheduleForm, start_time: e.target.value })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>End Time</label>
                  <input
                    type="time"
                    value={dayScheduleForm.end_time}
                    onChange={(e) =>
                      setDayScheduleForm({ ...dayScheduleForm, end_time: e.target.value })
                    }
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Slot Duration (minutes)</label>
                  <input
                    type="number"
                    value={dayScheduleForm.slot_duration}
                    onChange={(e) =>
                      setDayScheduleForm({ ...dayScheduleForm, slot_duration: parseInt(e.target.value) })
                    }
                    min="15"
                    step="15"
                    required
                  />
                </div>

                <div className="form-group full-width">
                  <button type="submit" className="submit-button" disabled={loading}>
                    {loading ? 'Saving...' : 'Set Day Schedule'}
                  </button>
                </div>
              </form>

              {/* Day Schedules List */}
              <div style={{ marginTop: '30px' }}>
                <h4 style={{ marginBottom: '15px', color: '#333' }}>Scheduled Days</h4>
                {daySchedules.length > 0 ? (
                  <table className="appointments-table">
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Start Time</th>
                        <th>End Time</th>
                        <th>Duration</th>
                        <th>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {daySchedules.map((schedule) => (
                        <tr key={schedule.id}>
                          <td>{schedule.schedule_date}</td>
                          <td>{schedule.start_time}</td>
                          <td>{schedule.end_time}</td>
                          <td>{schedule.slot_duration} min</td>
                          <td>
                            <button
                              onClick={() => handleDeleteDaySchedule(schedule.id)}
                              style={{
                                background: '#dc3545',
                                color: 'white',
                                border: 'none',
                                padding: '8px 16px',
                                borderRadius: '5px',
                                cursor: 'pointer',
                                fontSize: '0.9rem'
                              }}
                            >
                              Delete
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                ) : (
                  <p style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                    No day-specific schedules set
                  </p>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Block Date */}
        {activeTab === 'block' && (
          <div>
            <h3 style={{ marginBottom: '20px', color: '#333' }}>Block Specific Date</h3>
            <form onSubmit={handleBlockDateSubmit}>
              <div className="form-group">
                <label>Date to Block</label>
                <input
                  type="date"
                  value={blockDateForm.blocked_date}
                  onChange={(e) =>
                    setBlockDateForm({ ...blockDateForm, blocked_date: e.target.value })
                  }
                  required
                />
              </div>

              <div className="form-group">
                <label>Reason (Optional)</label>
                <input
                  type="text"
                  value={blockDateForm.reason}
                  onChange={(e) =>
                    setBlockDateForm({ ...blockDateForm, reason: e.target.value })
                  }
                  placeholder="e.g., Holiday, Personal Leave"
                />
              </div>

              <button type="submit" className="submit-button" disabled={loading}>
                {loading ? 'Blocking...' : 'Block Date'}
              </button>
            </form>

            {/* Block Weekday */}
            <div style={{ marginTop: '40px', paddingTop: '40px', borderTop: '2px solid #e0e0e0' }}>
              <h3 style={{ marginBottom: '20px', color: '#333' }}>Block Specific Time Slots</h3>
              
              <div className="form-group">
                <label>Select Date</label>
                <input
                  type="date"
                  value={selectedDateForSlotBlock}
                  onChange={(e) => handleDateChangeForSlotBlock(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '12px',
                    border: '2px solid #e0e0e0',
                    borderRadius: '8px',
                    fontSize: '1rem'
                  }}
                />
              </div>

              {selectedDateForSlotBlock && (
                <>
                  <div className="form-group">
                    <label>Reason (Optional)</label>
                    <input
                      type="text"
                      value={slotBlockReason}
                      onChange={(e) => setSlotBlockReason(e.target.value)}
                      placeholder="e.g., Personal appointment"
                    />
                  </div>

                  <div style={{ marginTop: '20px' }}>
                    <h4 style={{ marginBottom: '15px', color: '#333' }}>Available Time Slots (Click to Block)</h4>
                    {availableSlotsForBlock.length > 0 ? (
                      <div className="slots-grid">
                        {availableSlotsForBlock.map((slot) => (
                          <button
                            key={slot}
                            type="button"
                            onClick={() => handleBlockTimeSlot(slot)}
                            className="slot-button"
                            disabled={loading}
                          >
                            {slot}
                          </button>
                        ))}
                      </div>
                    ) : (
                      <p style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                        No available slots for this date
                      </p>
                    )}
                  </div>
                </>
              )}

              {/* Blocked Weekdays List */}
              <div style={{ marginTop: '30px' }}>
                <h4 style={{ marginBottom: '15px', color: '#333' }}>Currently Blocked Time Slots</h4>
                {blockedTimeSlots.length > 0 ? (
                  <table className="appointments-table">
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Time</th>
                        <th>Reason</th>
                        <th>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {blockedTimeSlots.map((blocked) => (
                        <tr key={blocked.id}>
                          <td>{blocked.blocked_date}</td>
                          <td>{blocked.blocked_time}</td>
                          <td>{blocked.reason || 'No reason provided'}</td>
                          <td>
                            <button
                              onClick={() => handleUnblockTimeSlot(blocked.id)}
                              style={{
                                background: '#dc3545',
                                color: 'white',
                                border: 'none',
                                padding: '8px 16px',
                                borderRadius: '5px',
                                cursor: 'pointer',
                                fontSize: '0.9rem'
                              }}
                            >
                              Unblock
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                ) : (
                  <p style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                    No blocked time slots
                  </p>
                )}
              </div>
            </div>

            {/* Blocked Dates List */}
            <div style={{ marginTop: '40px', paddingTop: '40px', borderTop: '2px solid #e0e0e0' }}>
              <h3 style={{ marginBottom: '20px', color: '#333' }}>Currently Blocked Dates</h3>
              {loading ? (
                <div className="loading">Loading blocked dates...</div>
              ) : blockedDates.length > 0 ? (
                <table className="appointments-table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Reason</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {blockedDates.map((blocked) => (
                      <tr key={blocked.id}>
                        <td>{blocked.blocked_date}</td>
                        <td>{blocked.reason || 'No reason provided'}</td>
                        <td>
                          <button
                            onClick={() => handleUnblockDate(blocked.blocked_date)}
                            style={{
                              background: '#dc3545',
                              color: 'white',
                              border: 'none',
                              padding: '8px 16px',
                              borderRadius: '5px',
                              cursor: 'pointer',
                              fontSize: '0.9rem'
                            }}
                          >
                            Unblock
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                  No blocked dates
                </p>
              )}
            </div>
          </div>
        )}

        {/* Appointments List */}
        {activeTab === 'appointments' && (
          <div>
            {loading ? (
              <div className="loading">Loading appointments...</div>
            ) : appointments.length > 0 ? (
              <>
                {/* Filters */}
                <div style={{ 
                  display: 'flex', 
                  gap: '15px', 
                  marginBottom: '20px', 
                  flexWrap: 'wrap',
                  alignItems: 'center'
                }}>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '5px' }}>
                    <label style={{ fontSize: '0.9rem', fontWeight: '600', color: '#333' }}>
                      Filter by Date:
                    </label>
                    <input
                      type="date"
                      value={filterDate}
                      onChange={(e) => setFilterDate(e.target.value)}
                      style={{
                        padding: '8px 12px',
                        border: '2px solid #e0e0e0',
                        borderRadius: '5px',
                        fontSize: '0.9rem'
                      }}
                    />
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '5px' }}>
                    <label style={{ fontSize: '0.9rem', fontWeight: '600', color: '#333' }}>
                      Filter by Status:
                    </label>
                    <select
                      value={filterStatus}
                      onChange={(e) => setFilterStatus(e.target.value)}
                      style={{
                        padding: '8px 12px',
                        border: '2px solid #e0e0e0',
                        borderRadius: '5px',
                        fontSize: '0.9rem',
                        cursor: 'pointer',
                        minWidth: '150px'
                      }}
                    >
                      <option value="">All Statuses</option>
                      <option value="BOOKED">BOOKED</option>
                      <option value="COMPLETED">COMPLETED</option>
                      <option value="CANCELLED">CANCELLED</option>
                      <option value="NO_SHOW">NO_SHOW</option>
                    </select>
                  </div>
                  {(filterDate || filterStatus) && (
                    <button
                      onClick={() => {
                        setFilterDate('');
                        setFilterStatus('');
                      }}
                      style={{
                        padding: '8px 16px',
                        backgroundColor: '#6c757d',
                        color: 'white',
                        border: 'none',
                        borderRadius: '5px',
                        cursor: 'pointer',
                        fontSize: '0.9rem',
                        fontWeight: '600',
                        marginTop: '20px'
                      }}
                    >
                      Clear Filters
                    </button>
                  )}
                </div>
                <div className="appointments-table-container">
                <table className="appointments-table">
                  <thead>
                    <tr>
                      <th 
                        onClick={() => handleSort('date')} 
                        style={{ cursor: 'pointer', userSelect: 'none' }}
                        title="Click to sort by date"
                      >
                        Date {sortColumn === 'date' && (sortDirection === 'asc' ? '▲' : '▼')}
                      </th>
                      <th 
                        onClick={() => handleSort('time')} 
                        style={{ cursor: 'pointer', userSelect: 'none' }}
                        title="Click to sort by time"
                      >
                        Time {sortColumn === 'time' && (sortDirection === 'asc' ? '▲' : '▼')}
                      </th>
                      <th>Client Name</th>
                      <th>Phone</th>
                      <th>Email</th>
                      <th>Address</th>
                      <th>Comments</th>
                      <th 
                        onClick={() => handleSort('status')} 
                        style={{ cursor: 'pointer', userSelect: 'none' }}
                        title="Click to sort by status"
                      >
                        Status {sortColumn === 'status' && (sortDirection === 'asc' ? '▲' : '▼')}
                      </th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {getSortedAppointments().map((appointment) => (
                      <tr key={appointment.id}>
                        <td>{appointment.date}</td>
                        <td>{appointment.time}</td>
                        <td>{appointment.client_name}</td>
                        <td>{appointment.client_phone}</td>
                        <td>{appointment.client_email}</td>
                        <td>{appointment.client_address || 'N/A'}</td>
                        <td style={{ maxWidth: '200px', whiteSpace: 'normal', wordWrap: 'break-word' }}>
                          {appointment.comments || '-'}
                        </td>
                        <td>
                          <span
                            style={{
                              padding: '5px 10px',
                              borderRadius: '5px',
                              fontSize: '0.85rem',
                              fontWeight: 'bold',
                              background:
                                appointment.status === 'BOOKED' ? '#28a745' :
                                appointment.status === 'COMPLETED' ? '#007bff' :
                                appointment.status === 'CANCELLED' ? '#dc3545' :
                                appointment.status === 'NO_SHOW' ? '#ffc107' : '#6c757d',
                              color: 'white'
                            }}
                          >
                            {appointment.status}
                          </span>
                        </td>
                        <td>
                          <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                            <select
                              value={appointment.status}
                              onChange={(e) => handleStatusChange(appointment.id, e.target.value)}
                              disabled={loading}
                              style={{
                                padding: '8px 12px',
                                border: '2px solid #e0e0e0',
                                borderRadius: '5px',
                                fontSize: '0.9rem',
                                cursor: 'pointer',
                                background: 'white'
                              }}
                            >
                              <option value="BOOKED">BOOKED</option>
                              <option value="COMPLETED">COMPLETED</option>
                              <option value="CANCELLED">CANCELLED</option>
                              <option value="NO_SHOW">NO_SHOW</option>
                            </select>
                            <button
                              onClick={() => handleDeleteAppointment(appointment.id)}
                              disabled={loading}
                              style={{
                                padding: '8px 16px',
                                backgroundColor: '#dc3545',
                                color: 'white',
                                border: 'none',
                                borderRadius: '5px',
                                cursor: loading ? 'not-allowed' : 'pointer',
                                fontSize: '0.9rem',
                                fontWeight: 'bold',
                                opacity: loading ? 0.6 : 1
                              }}
                            >
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              </>
            ) : (
              <p style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
                {appointments.length === 0 ? 'No upcoming appointments' : 'No appointments match the selected filters'}
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default AdminPanel;
