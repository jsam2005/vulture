# Real-Time Network Packet Capture Setup

## Windows Requirements

For packet capture on Windows, you need to install **Npcap**:

1. Download Npcap from: https://npcap.com/
2. Install it (choose "Install Npcap in WinPcap API-compatible Mode")
3. Restart your computer if prompted

## Starting Real-Time Capture

### Option 1: Via Dashboard (Recommended)

1. Open http://localhost:3000
2. Login with admin/admin123
3. Go to the **Packets** page
4. Click **"Start Capture"** button
5. Packets will start being captured and displayed in real-time

### Option 2: Via API

```bash
# Start capture
curl -X POST http://localhost:8000/api/packets/start-capture \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"

# Stop capture
curl -X POST http://localhost:8000/api/packets/stop-capture \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Option 3: Via Python Script

```bash
python scripts/start_real_capture.py
```

## Network Interface Configuration

The system will automatically detect your network interface. To specify a different one:

1. Edit `.env` file
2. Change `INTERFACE=eth0` to your interface name
3. Common Windows interfaces:
   - `Ethernet` - Wired connection
   - `Wi-Fi` - Wireless connection
   - `Local Area Connection` - Another wired connection

## How It Works

1. **Packet Capture**: Scapy captures packets from your network interface
2. **Feature Extraction**: Each packet is analyzed and features are extracted
3. **ML Classification**: Features are sent to the trained ML model
4. **Threat Detection**: If a threat is detected, it's saved to the database
5. **Real-Time Display**: Dashboard updates automatically showing:
   - New packets
   - Detected threats
   - Statistics
   - Charts

## Troubleshooting

### "No libpcap provider available"
- Install Npcap (see above)
- Restart your computer
- Run the application as Administrator

### "Interface not found"
- Check available interfaces: `python -c "from scapy.all import get_if_list; print(get_if_list())"`
- Update `INTERFACE` in `.env` file

### "Permission denied"
- Run the application as Administrator
- On Windows, right-click PowerShell/Command Prompt and select "Run as Administrator"

### No packets appearing
- Make sure you have network traffic
- Check if the interface is correct
- Verify Npcap is installed correctly
- Check backend logs for errors

## Security Note

⚠️ **Important**: Packet capture requires administrator/root privileges. Only run on networks you own or have permission to monitor.

