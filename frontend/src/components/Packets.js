import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Packets.css';

function Packets() {
  const [packets, setPackets] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    source_ip: '',
    destination_ip: '',
    protocol: ''
  });
  const [captureStatus, setCaptureStatus] = useState('stopped');

  useEffect(() => {
    fetchPackets();
    fetchStats();
    checkCaptureStatus();
    const interval = setInterval(() => {
      fetchPackets();
      fetchStats();
      checkCaptureStatus();
    }, 10000); // Refresh every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const checkCaptureStatus = async () => {
    try {
      const response = await axios.get('/api/packets/capture-status');
      setCaptureStatus(response.data.status);
    } catch (err) {
      console.error('Failed to get capture status:', err);
    }
  };

  const fetchPackets = async () => {
    try {
      const params = new URLSearchParams();
      Object.entries(filters).forEach(([key, value]) => {
        if (value) params.append(key, value);
      });
      
      const response = await axios.get(`/api/packets/?${params.toString()}`);
      setPackets(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load packets');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/packets/stats');
      setStats(response.data);
    } catch (err) {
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
    fetchPackets();
  };

  if (loading && packets.length === 0) {
    return <div className="loading">Loading packets...</div>;
  }

  return (
    <div className="container">
      <h1>Network Packets</h1>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <h3>Total Packets</h3>
            <div className="value">{stats.total_packets.toLocaleString()}</div>
          </div>
          <div className="stat-card">
            <h3>Last Hour</h3>
            <div className="value">{stats.packets_last_hour}</div>
          </div>
          <div className="stat-card">
            <h3>Unique IPs</h3>
            <div className="value">{stats.unique_ips}</div>
          </div>
        </div>
      )}

      <div className="card">
        <h2>Packet Capture Control</h2>
        <div style={{ marginBottom: '20px', display: 'flex', gap: '10px', alignItems: 'center' }}>
          <button
            onClick={async () => {
              try {
                if (captureStatus === 'stopped') {
                  await axios.post('/api/packets/start-capture');
                  setCaptureStatus('running');
                  alert('Packet capture started! Real-time monitoring is now active.');
                } else {
                  await axios.post('/api/packets/stop-capture');
                  setCaptureStatus('stopped');
                  alert('Packet capture stopped.');
                }
              } catch (err) {
                console.error(err);
                alert('Error: ' + (err.response?.data?.detail || err.message));
              }
            }}
            className={captureStatus === 'running' ? 'btn btn-danger' : 'btn btn-primary'}
            style={{ padding: '10px 20px' }}
          >
            {captureStatus === 'running' ? '⏹ Stop Capture' : '▶ Start Capture'}
          </button>
          <span style={{ color: captureStatus === 'running' ? '#28a745' : '#666' }}>
            Status: {captureStatus === 'running' ? '🟢 Capturing...' : '⚪ Stopped'}
          </span>
        </div>
        <p style={{ fontSize: '12px', color: '#666', marginTop: '10px' }}>
          ⚠️ Note: Packet capture requires administrator privileges on Windows. Install Npcap for Windows packet capture.
        </p>
      </div>

      <div className="card">
        <h2>Packet Filters</h2>
        <div className="filters">
          <input
            type="text"
            name="source_ip"
            placeholder="Source IP"
            value={filters.source_ip}
            onChange={handleFilterChange}
          />
          <input
            type="text"
            name="destination_ip"
            placeholder="Destination IP"
            value={filters.destination_ip}
            onChange={handleFilterChange}
          />
          <select
            name="protocol"
            value={filters.protocol}
            onChange={handleFilterChange}
          >
            <option value="">All Protocols</option>
            <option value="TCP">TCP</option>
            <option value="UDP">UDP</option>
            <option value="ICMP">ICMP</option>
          </select>
          <button onClick={handleSearch} className="btn btn-primary">
            Search
          </button>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      <div className="card">
        <h2>Recent Packets</h2>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Source IP</th>
                <th>Source Port</th>
                <th>Destination IP</th>
                <th>Destination Port</th>
                <th>Protocol</th>
                <th>Size</th>
              </tr>
            </thead>
            <tbody>
              {packets.map((packet) => (
                <tr key={packet.id}>
                  <td>{new Date(packet.timestamp).toLocaleString()}</td>
                  <td>{packet.source_ip}</td>
                  <td>{packet.source_port || '-'}</td>
                  <td>{packet.destination_ip}</td>
                  <td>{packet.destination_port || '-'}</td>
                  <td>
                    <span className="badge badge-normal">{packet.protocol}</span>
                  </td>
                  <td>{packet.packet_size} bytes</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default Packets;

