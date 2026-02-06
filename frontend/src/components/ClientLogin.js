import React, { useState } from 'react';
import axios from 'axios';
import './ClientLogin.css';

function ClientLogin({ onLoginSuccess, onSwitchToRegister }) {
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!formData.email || !formData.password) {
      setError('Please enter both email and password');
      return;
    }

    setLoading(true);
    console.log('Attempting login with:', formData.email);

    try {
      const response = await axios.post('http://localhost:5000/api/client/login', {
        email: formData.email,
        password: formData.password
      });

      console.log('Login successful:', response.data);

      // Store the token
      localStorage.setItem('clientToken', response.data.token);
      
      // Call success callback if provided
      if (onLoginSuccess) {
        onLoginSuccess(response.data);
      }

    } catch (err) {
      console.error('Login error:', err);
      console.error('Error response:', err.response);
      setError(
        err.response?.data?.error || 
        err.message ||
        'Login failed. Please check your credentials.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="client-login-container">
      <div className="client-login-card">
        <h2>Client Login</h2>
        <p className="client-login-subtitle">Welcome back! Please login to your account</p>
        
        {error && <div className="error-message">{error}</div>}
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              type="email"
              id="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="your.email@example.com"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter your password"
              required
            />
          </div>

          <button 
            type="submit" 
            className="client-login-button"
            disabled={loading}
          >
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        {onSwitchToRegister && (
          <div className="register-link">
            Don't have an account?{' '}
            <button 
              type="button" 
              className="link-button"
              onClick={onSwitchToRegister}
            >
              Register here
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default ClientLogin;
