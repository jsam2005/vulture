# Setup Guide

## Prerequisites

- Python 3.9 or higher
- Node.js 16+ and npm
- PostgreSQL 15+ (or use Docker)
- Network interface access (for packet capture - may require admin/root)

## Installation Steps

### 1. Clone and Setup Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings:
# - Database connection string
# - Email configuration (for alerts)
# - Network interface name
```

### 3. Initialize Database

```bash
# Create database tables and admin user
python scripts/init_db.py
```

### 4. Train ML Models

```bash
# Option 1: Use sample dataset (auto-generated)
python ml_engine/training/train_models.py

# Option 2: Use your own dataset
# Place your dataset at data/NSL-KDD.csv or update the path in train_models.py
```

### 5. Setup Frontend

```bash
cd frontend
npm install
```

### 6. Run the Application

**Terminal 1 - Backend:**
```bash
uvicorn backend.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

### 7. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

**Default Login:**
- Username: `admin`
- Password: `admin123`

⚠️ **Change the default password in production!**

## Docker Setup (Alternative)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Network Interface Configuration

On Windows, you may need to:
1. Install Npcap or WinPcap for packet capture
2. Update `INTERFACE` in `.env` to your network interface name
3. Run with administrator privileges

On Linux:
1. Run with sudo/root privileges for packet capture
2. Update `INTERFACE` in `.env` (e.g., `eth0`, `wlan0`)

## Troubleshooting

### Packet Capture Issues
- Ensure you have proper permissions (admin/root)
- Check network interface name in `.env`
- Install required packet capture libraries (Npcap/WinPcap on Windows)

### Database Connection Issues
- Verify PostgreSQL is running
- Check connection string in `.env`
- Ensure database exists

### ML Model Issues
- Train models first using `train_models.py`
- Check model files exist in `ml_engine/models/`
- Verify preprocessor is saved correctly

### Email Alerts Not Working
- Configure SMTP settings in `.env`
- For Gmail, use App Password (not regular password)
- Check firewall/network settings

## Next Steps

1. Start packet capture from the dashboard
2. Monitor real-time threats
3. Configure email alerts
4. Review and acknowledge detected threats

