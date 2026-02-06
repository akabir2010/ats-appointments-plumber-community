import React, { useState, useEffect } from 'react';
import './App.css';
import ClientBooking from './components/ClientBooking';
import AdminPanel from './components/AdminPanel';
import Login from './components/Login';
import ClientRegister from './components/ClientRegister';
import ClientLogin from './components/ClientLogin';

function App() {
  const [view, setView] = useState('client-login');
  const [isAdminAuthenticated, setIsAdminAuthenticated] = useState(false);
  const [isClientAuthenticated, setIsClientAuthenticated] = useState(false);
  const [adminUser, setAdminUser] = useState(null);
  const [clientUser, setClientUser] = useState(null);

  // Check if user is already logged in
  useEffect(() => {
    const adminToken = localStorage.getItem('authToken');
    const storedAdminUser = localStorage.getItem('user');
    const clientToken = localStorage.getItem('clientToken');
    
    if (adminToken && storedAdminUser) {
      setIsAdminAuthenticated(true);
      setAdminUser(JSON.parse(storedAdminUser));
    }
    
    if (clientToken) {
      setIsClientAuthenticated(true);
      // Fetch client profile
      fetchClientProfile(clientToken);
    }
  }, []);

  const fetchClientProfile = async (token) => {
    try {
      const response = await fetch('http://localhost:5000/api/client/profile', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        setClientUser(data.client);
      } else {
        // Token might be invalid, clear it
        localStorage.removeItem('clientToken');
        setIsClientAuthenticated(false);
      }
    } catch (error) {
      console.error('Failed to fetch client profile:', error);
    }
  };

  const handleAdminLoginSuccess = (userData, token) => {
    setIsAdminAuthenticated(true);
    setAdminUser(userData);
    setView('admin');
    console.log('Admin login successful:', userData);
  };

  const handleClientLoginSuccess = (data) => {
    setIsClientAuthenticated(true);
    setClientUser(data.client);
    setView('client-booking');
    console.log('Client login successful:', data);
  };

  const handleClientRegisterSuccess = (data) => {
    setIsClientAuthenticated(true);
    setClientUser(data.client);
    setView('client-booking');
    console.log('Client registration successful:', data);
  };

  const handleAdminLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
    setIsAdminAuthenticated(false);
    setAdminUser(null);
    setView('client-login');
  };

  const handleClientLogout = () => {
    localStorage.removeItem('clientToken');
    setIsClientAuthenticated(false);
    setClientUser(null);
    setView('client-login');
  };

  return (
    <div className="App">
      <div className="header">
        <h1>🔧 ATS-Appointments Plumber Booking</h1>
        <p>Simple and Easy Appointment Scheduling</p>
        {isAdminAuthenticated && adminUser && (
          <div className="user-info">
            <span>Welcome, {adminUser.username} (Admin)</span>
            <button onClick={handleAdminLogout} className="logout-button">
              Logout
            </button>
          </div>
        )}
        {isClientAuthenticated && clientUser && (
          <div className="user-info">
            <span>Welcome, {clientUser.first_name} {clientUser.last_name}</span>
            <button onClick={handleClientLogout} className="logout-button">
              Logout
            </button>
          </div>
        )}
      </div>

      {/* Show navigation only if appropriate */}
      {(view === 'client-booking' || view === 'admin' || view === 'client-login' || view === 'client-register') && (
        <div className="navigation">
          {/* Show "Book Appointment" only when client is authenticated */}
          {isClientAuthenticated && (
            <button
              className={`nav-button ${view === 'client-booking' ? 'active' : ''}`}
              onClick={() => setView('client-booking')}
            >
              Book Appointment
            </button>
          )}
          
          {/* Show "Client Login" only when no one is authenticated */}
          {!isClientAuthenticated && !isAdminAuthenticated && (
            <button
              className={`nav-button ${view === 'client-login' ? 'active' : ''}`}
              onClick={() => setView('client-login')}
            >
              Client Login
            </button>
          )}
          
          {/* Show "Admin Panel" only when no one is authenticated or admin is authenticated */}
          {!isClientAuthenticated && (
            <button
              className={`nav-button ${view === 'admin' ? 'active' : ''}`}
              onClick={() => setView('admin')}
            >
              Admin Panel
            </button>
          )}
        </div>
      )}

      {/* Render appropriate view */}
      {view === 'client-login' && (
        <ClientLogin 
          onLoginSuccess={handleClientLoginSuccess}
          onSwitchToRegister={() => setView('client-register')}
        />
      )}
      
      {view === 'client-register' && (
        <ClientRegister 
          onRegisterSuccess={handleClientRegisterSuccess}
          onSwitchToLogin={() => setView('client-login')}
        />
      )}
      
      {view === 'client-booking' && isClientAuthenticated && (
        <ClientBooking clientUser={clientUser} />
      )}
      
      {view === 'admin' && (
        isAdminAuthenticated ? (
          <AdminPanel user={adminUser} />
        ) : (
          <Login onLoginSuccess={handleAdminLoginSuccess} />
        )
      )}
    </div>
  );
}

export default App;

