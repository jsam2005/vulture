"""
Start real-time packet capture for IDS
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.packet_capture import PacketCaptureService
from backend.config import settings
from scapy.all import get_if_list
import time

def get_network_interfaces():
    """Get available network interfaces"""
    interfaces = get_if_list()
    return interfaces

def start_capture():
    """Start real-time packet capture"""
    print("=" * 60)
    print("IDS Real-Time Packet Capture")
    print("=" * 60)
    
    # Get available interfaces
    interfaces = get_network_interfaces()
    print(f"\nAvailable network interfaces:")
    for i, iface in enumerate(interfaces, 1):
        print(f"  {i}. {iface}")
    
    # Use configured interface or first available
    interface = settings.INTERFACE
    if interface not in interfaces:
        if interfaces:
            interface = interfaces[0]
            print(f"\nInterface '{settings.INTERFACE}' not found.")
            print(f"Using first available: {interface}")
        else:
            print("\n[ERROR] No network interfaces found!")
            print("Make sure you have network adapters available.")
            return
    
    print(f"\nStarting packet capture on: {interface}")
    print("Press Ctrl+C to stop...\n")
    
    # Create and start capture service
    service = PacketCaptureService()
    
    try:
        service.start_capture(interface=interface)
        
        # Keep running
        while True:
            time.sleep(1)
            if not service.is_capturing:
                break
                
    except KeyboardInterrupt:
        print("\n\nStopping packet capture...")
        service.stop_capture()
        print("Packet capture stopped.")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        service.stop_capture()

if __name__ == "__main__":
    start_capture()

