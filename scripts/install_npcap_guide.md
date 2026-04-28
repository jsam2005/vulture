# Installing Npcap for Windows Packet Capture

## Why Npcap is Required

Windows doesn't provide native packet capture capabilities. Npcap is needed for Scapy to capture network packets.

## Installation Steps

1. **Download Npcap**
   - Go to: https://npcap.com/dist/
   - Download the latest installer (e.g., `npcap-1.x.x.exe`)

2. **Install Npcap**
   - Run the installer as Administrator
   - **IMPORTANT**: Check "Install Npcap in WinPcap API-compatible Mode"
   - Complete the installation

3. **Restart Your Computer**
   - Npcap requires a system restart to work properly

4. **Verify Installation**
   - After restart, run: `python scripts/start_real_capture.py`
   - You should see network interfaces listed

## Alternative: Use Simulated Real-Time Data

If you can't install Npcap right now, we can simulate real-time packet capture for demonstration purposes.

