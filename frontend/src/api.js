import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});
// Add token to requests if available
api.interceptors.request.use(
  (config) => {
    // Check for admin token first, then client token
    const adminToken = localStorage.getItem('authToken');
    const clientToken = localStorage.getItem('clientToken');
    
    if (adminToken) {
      config.headers.Authorization = `Bearer ${adminToken}`;
    } else if (clientToken) {
      config.headers.Authorization = `Bearer ${clientToken}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle 401 errors (token expired/invalid)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('authToken');
      localStorage.removeItem('user');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);
// Client APIs
export const getAvailableSlots = async (date) => {
  const response = await api.get(`/availability?date=${date}`);
  return response.data;
};

export const createBooking = async (bookingData) => {
  const response = await api.post('/bookings', bookingData);
  return response.data;
};

// Admin APIs (token-based authentication)
export const createSchedule = async (scheduleData) => {
  const response = await api.post('/admin/schedule', scheduleData);
  return response.data;
};

export const getSchedules = async () => {
  const response = await api.get('/admin/schedules');
  return response.data;
};

export const updateSchedule = async (scheduleId, scheduleData) => {
  const response = await api.put(`/admin/schedule/${scheduleId}`, scheduleData);
  return response.data;
};

export const deactivateSchedule = async (scheduleId) => {
  const response = await api.patch(`/admin/schedule/${scheduleId}/deactivate`);
  return response.data;
};

export const deleteSchedule = async (scheduleId) => {
  const response = await api.delete(`/admin/schedule/${scheduleId}`);
  return response.data;
};

export const createDaySchedule = async (scheduleData) => {
  const response = await api.post('/admin/day-schedule', scheduleData);
  return response.data;
};

export const getDaySchedules = async () => {
  const response = await api.get('/admin/day-schedules');
  return response.data;
};

export const deleteDaySchedule = async (scheduleId) => {
  const response = await api.delete(`/admin/day-schedule/${scheduleId}`);
  return response.data;
};

export const blockDate = async (dateStr, reason) => {
  const response = await api.post('/admin/block-date', {
    blocked_date: dateStr,
    reason: reason,
  });
  return response.data;
};

export const blockWeekday = async (weekday, reason) => {
  const response = await api.post('/admin/block-weekday', {
    weekday: weekday,
    reason: reason,
  });
  return response.data;
};

export const getBlockedWeekdays = async () => {
  const response = await api.get('/admin/blocked-weekdays');
  return response.data;
};

export const unblockWeekday = async (weekday) => {
  const response = await api.delete(`/admin/unblock-weekday/${weekday}`);
  return response.data;
};

export const blockTimeSlot = async (date, time, reason) => {
  const response = await api.post('/admin/block-timeslot', {
    blocked_date: date,
    blocked_time: time,
    reason: reason,
  });
  return response.data;
};

export const getBlockedTimeSlots = async (date = null) => {
  let url = '/admin/blocked-timeslots';
  if (date) {
    url += `?date=${date}`;
  }
  const response = await api.get(url);
  return response.data;
};

export const unblockTimeSlot = async (slotId) => {
  const response = await api.delete(`/admin/unblock-timeslot/${slotId}`);
  return response.data;
};

export const getAppointments = async () => {
  const response = await api.get('/admin/appointments');
  return response.data;
};

export const deleteAppointment = async (appointmentId) => {
  const response = await api.delete(`/admin/appointments/${appointmentId}`);
  return response.data;
};

export const getBlockedDates = async () => {
  const response = await api.get('/admin/blocked-dates');
  return response.data;
};

export const unblockDate = async (dateStr) => {
  const response = await api.delete(`/admin/unblock-date/${dateStr}`);
  return response.data;
};

export const updateAppointmentStatus = async (appointmentId, status) => {
  const response = await api.put(`/admin/appointments/${appointmentId}/status`, {
    status: status,
  });
  return response.data;
};

export default api;
