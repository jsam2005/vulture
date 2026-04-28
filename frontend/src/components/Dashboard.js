import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts';
import './Dashboard.css';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8'];

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/dashboard/stats');
      setStats(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  if (error || !stats) {
    return <div className="error">{error || 'No data available'}</div>;
  }

  const attackData = Object.entries(stats.attack_distribution).map(([name, value]) => ({
    name: name.toUpperCase(),
    value
  }));

  const severityData = Object.entries(stats.severity_distribution).map(([name, value]) => ({
    name: name.toUpperCase(),
    value
  }));

  return (
    <div className="container">
      <h1>IDS Dashboard</h1>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Packets</h3>
          <div className="value">{stats.total_packets.toLocaleString()}</div>
        </div>
        <div className="stat-card">
          <h3>Total Threats</h3>
          <div className="value">{stats.total_threats}</div>
        </div>
        <div className="stat-card">
          <h3>Active Threats</h3>
          <div className="value" style={{ color: stats.active_threats > 0 ? '#dc3545' : '#28a745' }}>
            {stats.active_threats}
          </div>
        </div>
        <div className="stat-card">
          <h3>Threats (24h)</h3>
          <div className="value">{stats.threats_last_24h}</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="card">
          <h2>Attack Type Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={attackData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {attackData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h2>Severity Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={severityData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card">
        <h2>Traffic Over Time (Last 24 Hours)</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={stats.traffic_over_time}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="time" tickFormatter={(time) => new Date(time).toLocaleTimeString()} />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="count" stroke="#8884d8" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>Recent Threats</h2>
        <table className="table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Attack Type</th>
              <th>Severity</th>
              <th>Source IP</th>
              <th>Confidence</th>
            </tr>
          </thead>
          <tbody>
            {stats.recent_threats.map((threat) => (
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
                <td>{(threat.confidence_score * 100).toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Dashboard;

