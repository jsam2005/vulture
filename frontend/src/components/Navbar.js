import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <div className="navbar-brand">
          <Link to="/">IDS Dashboard</Link>
        </div>
        <div className="navbar-menu">
          <Link
            to="/"
            className={location.pathname === '/' ? 'active' : ''}
          >
            Dashboard
          </Link>
          <Link
            to="/packets"
            className={location.pathname === '/packets' ? 'active' : ''}
          >
            Packets
          </Link>
          <Link
            to="/alerts"
            className={location.pathname === '/alerts' ? 'active' : ''}
          >
            Alerts
          </Link>
        </div>
        <div className="navbar-user">
          <span>{user?.username}</span>
          <button onClick={logout} className="btn-logout">
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;

