import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Alerts.css';

function Alerts() {
  const [threats, setThreats] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    severity: '',
    attack_type: '',
    acknowledged: ''
  });

  useEffect(() => {
    fetchThreats();
    fetchStats();
    const interval = setInterval(() => {
      fetchThreats();
      fetchStats();
    }, 15000); // Refresh every 15 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchThreats = async () => {
    try {
      const params = new URLSearchParams();
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== '') params.append(key, value);
      });
      
      const response = await axios.get(`/api/alerts/threats?${params.toString()}`);
      setThreats(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load threats');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/alerts/stats');
      setStats(response.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleAcknowledge = async (threatId) => {
    try {
      await axios.post(`/api/alerts/threats/${threatId}/acknowledge`);
      fetchThreats();
    } catch (err) {
      alert('Failed to acknowledge threat');
      console.error(err);
    }
  };

  const handleFilterChange = (e) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value
    });
  };

  const handleSearch = () => {
    setLoading(true);
    fetchThreats();
  };

  if (loading && threats.length === 0) {
    return <div className="loading">Loading alerts...</div>;
  }

  return (
    <div className="container">
      <h1>Threats & Alerts</h1>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <h3>Total Threats (24h)</h3>
            <div className="value">{stats.total_threats}</div>
          </div>
          <div className="stat-card">
            <h3>Unacknowledged</h3>
            <div className="value" style={{ color: stats.unacknowledged > 0 ? '#dc3545' : '#28a745' }}>
              {stats.unacknowledged}
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <h2>Filters</h2>
        <div className="filters">
          <select
            name="severity"
            value={filters.severity}
            onChange={handleFilterChange}
          >
            <option value="">All Severities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
          <select
            name="attack_type"
            value={filters.attack_type}
            onChange={handleFilterChange}
          >
            <option value="">All Attack Types</option>
            <option value="dos">DoS</option>
            <option value="probe">Probe</option>
            <option value="r2l">R2L</option>
            <option value="u2r">U2R</option>
          </select>
          <select
            name="acknowledged"
            value={filters.acknowledged}
            onChange={handleFilterChange}
          >
            <option value="">All</option>
            <option value="false">Unacknowledged</option>
            <option value="true">Acknowledged</option>
          </select>
          <button onClick={handleSearch} className="btn btn-primary">
            Filter
          </button>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      <div className="card">
        <h2>Detected Threats</h2>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Attack Type</th>
                <th>Severity</th>
                <th>Source IP</th>
                <th>Destination IP</th>
                <th>Confidence</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {threats.map((threat) => (
                <tr key={threat.id}>
                  <td>{new Date(threat.timestamp).toLocaleString()}</td>
                  <td>
                    <span className={`badge badge-${threat.attack_type.toLowerCase()}`}>
                      {threat.attack_type.toUpperCase()}
                    </span>
                  </td>
                  <td>
                    <span className={`badge badge-${threat.severity.toLowerCase()}`}>
                      {threat.severity.toUpperCase()}
                    </span>
                  </td>
                  <td>{threat.source_ip}</td>
                  <td>{threat.destination_ip}</td>
                  <td>{(threat.confidence_score * 100).toFixed(1)}%</td>
                  <td>
                    {threat.is_acknowledged ? (
                      <span className="badge badge-normal">Acknowledged</span>
                    ) : (
                      <span className="badge badge-critical">Active</span>
                    )}
                  </td>
                  <td>
                    {!threat.is_acknowledged && (
                      <button
                        onClick={() => handleAcknowledge(threat.id)}
                        className="btn btn-primary btn-sm"
                      >
                        Acknowledge
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default Alerts;

