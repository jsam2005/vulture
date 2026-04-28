"""
Simulate real-time packet capture for demonstration
This generates realistic network traffic data when Npcap is not available
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database.connection import SessionLocal
from backend.database.models import Packet, Threat, AttackType, AlertSeverity
from ml_engine.preprocessing.feature_extractor import FeatureExtractor
from ml_engine.classification.real_time_classifier import RealTimeClassifier
from datetime import datetime, timedelta
import random
import time
import numpy as np

def simulate_packet_capture():
    """Simulate real-time packet capture"""
    print("=" * 60)
    print("IDS Simulated Real-Time Packet Capture")
    print("=" * 60)
    print("\n[INFO] Npcap not available. Using simulated packet capture.")
    print("This generates realistic network traffic for demonstration.\n")
    
    db = SessionLocal()
    feature_extractor = FeatureExtractor()
    classifier = RealTimeClassifier()
    
    # Sample data
    source_ips = ["192.168.1.100", "10.0.0.5", "172.16.0.10", "192.168.1.50", "192.168.1.75"]
    dest_ips = ["192.168.1.1", "8.8.8.8", "1.1.1.1", "192.168.1.200", "10.0.0.1"]
    protocols = ["TCP", "UDP", "ICMP", "TCP", "TCP", "UDP"]
    common_ports = [80, 443, 22, 53, 3306, 5432, 3389, 8080]
    
    packet_count = 0
    threat_count = 0
    
    try:
        print("Starting simulated packet capture...")
        print("Packets will be generated every 1-3 seconds")
        print("Press Ctrl+C to stop...\n")
        
        while True:
            # Simulate packet arrival
            time.sleep(random.uniform(1, 3))
            
            # Generate realistic packet
            protocol = random.choice(protocols)
            source_ip = random.choice(source_ips)
            dest_ip = random.choice(dest_ips)
            
            # Create packet data
            if protocol == "TCP":
                source_port = random.randint(1024, 65535)
                dest_port = random.choice(common_ports + [random.randint(1024, 65535)])
                flags = random.choice(["SYN", "ACK", "SYN,ACK", "FIN", "RST"])
            elif protocol == "UDP":
                source_port = random.randint(1024, 65535)
                dest_port = random.choice([53, 67, 68, 123, random.randint(1024, 65535)])
                flags = ""
            else:  # ICMP
                source_port = None
                dest_port = None
                flags = ""
            
            packet_size = random.randint(64, 1500)
            
            # Create packet record
            packet = Packet(
                timestamp=datetime.utcnow(),
                source_ip=source_ip,
                destination_ip=dest_ip,
                source_port=source_port,
                destination_port=dest_port,
                protocol=protocol,
                packet_size=packet_size,
                flags=flags,
                raw_data=f"Simulated packet {packet_count}"
            )
            db.add(packet)
            db.commit()
            db.refresh(packet)
            
            packet_count += 1
            
            # Simulate feature extraction and classification
            # Create synthetic features based on packet data
            features = np.array([
                6 if protocol == "TCP" else (17 if protocol == "UDP" else 1),  # protocol
                packet_size,  # packet_size
                source_port or 0,  # src_port
                dest_port or 0,  # dst_port
                abs((source_port or 0) - (dest_port or 0)),  # port_diff
                2 if "SYN" in flags else (16 if "ACK" in flags else 0),  # tcp_flags
                random.randint(8192, 65535) if protocol == "TCP" else 0,  # tcp_window
                64,  # ttl
                random.uniform(0.01, 0.5),  # time_since_last
                packet_size,  # avg_packet_size
                50,  # std_packet_size
                hash(source_ip) % 1000,  # src_ip_hash
                hash(dest_ip) % 1000  # dst_ip_hash
            ], dtype=np.float32)
            
            # Classify packet
            result = classifier.classify(features, source_ip=source_ip, destination_ip=dest_ip)
            
            if result and result.get("is_threat"):
                threat_count += 1
                print(f"[THREAT DETECTED] {result['attack_type'].value.upper()} - "
                      f"Confidence: {result['confidence']:.2%} - "
                      f"Source: {source_ip}")
            
            # Print status every 10 packets
            if packet_count % 10 == 0:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] "
                      f"Captured: {packet_count} packets | "
                      f"Threats: {threat_count}")
            
    except KeyboardInterrupt:
        print(f"\n\nStopping simulated capture...")
        print(f"Total packets captured: {packet_count}")
        print(f"Total threats detected: {threat_count}")
        print("Capture stopped.")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    simulate_packet_capture()

