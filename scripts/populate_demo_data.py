"""
Populate database with demo data for demonstration
"""
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import Packet, Threat, AttackType, AlertSeverity
from datetime import datetime, timedelta
import random

def populate_demo_data():
    """Add sample packets and threats to database"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_packets = db.query(Packet).count()
        if existing_packets > 0:
            print(f"Database already has {existing_packets} packets. Skipping population.")
            return
        
        print("Populating database with demo data...")
        
        # Sample IP addresses
        source_ips = ["192.168.1.100", "10.0.0.5", "172.16.0.10", "192.168.1.50"]
        dest_ips = ["192.168.1.1", "8.8.8.8", "1.1.1.1", "192.168.1.200"]
        protocols = ["TCP", "UDP", "ICMP", "TCP", "TCP", "UDP"]  # More TCP
        
        # Create sample packets (last 24 hours)
        print("Creating sample packets...")
        packets_created = 0
        for i in range(500):  # Create 500 sample packets
            hours_ago = random.uniform(0, 24)
            timestamp = datetime.utcnow() - timedelta(hours=hours_ago)
            
            protocol = random.choice(protocols)
            source_ip = random.choice(source_ips)
            dest_ip = random.choice(dest_ips)
            
            packet = Packet(
                timestamp=timestamp,
                source_ip=source_ip,
                destination_ip=dest_ip,
                source_port=random.randint(1024, 65535) if protocol in ["TCP", "UDP"] else None,
                destination_port=random.choice([80, 443, 22, 53, 3306, 5432, random.randint(1024, 65535)]) if protocol in ["TCP", "UDP"] else None,
                protocol=protocol,
                packet_size=random.randint(64, 1500),
                flags="SYN,ACK" if protocol == "TCP" and random.random() > 0.5 else "SYN" if protocol == "TCP" else "",
                raw_data=f"Sample packet data {i}"
            )
            db.add(packet)
            packets_created += 1
            
            if packets_created % 100 == 0:
                db.commit()
                print(f"  Created {packets_created} packets...")
        
        db.commit()
        print(f"Created {packets_created} sample packets")
        
        # Create sample threats
        print("Creating sample threats...")
        threats_created = 0
        
        # DoS attacks
        for i in range(15):
            hours_ago = random.uniform(0, 24)
            timestamp = datetime.utcnow() - timedelta(hours=hours_ago)
            
            threat = Threat(
                timestamp=timestamp,
                attack_type=AttackType.DOS,
                severity=AlertSeverity.HIGH,
                source_ip=random.choice(source_ips),
                destination_ip=random.choice(dest_ips),
                confidence_score=random.uniform(0.85, 0.98),
                description="DoS attack detected - high packet rate from source",
                is_acknowledged=random.choice([True, False])
            )
            db.add(threat)
            threats_created += 1
        
        # Probe attacks
        for i in range(10):
            hours_ago = random.uniform(0, 24)
            timestamp = datetime.utcnow() - timedelta(hours=hours_ago)
            
            threat = Threat(
                timestamp=timestamp,
                attack_type=AttackType.PROBE,
                severity=AlertSeverity.MEDIUM,
                source_ip=random.choice(source_ips),
                destination_ip=random.choice(dest_ips),
                confidence_score=random.uniform(0.75, 0.90),
                description="Port scanning activity detected",
                is_acknowledged=random.choice([True, False])
            )
            db.add(threat)
            threats_created += 1
        
        # R2L attacks
        for i in range(5):
            hours_ago = random.uniform(0, 24)
            timestamp = datetime.utcnow() - timedelta(hours=hours_ago)
            
            threat = Threat(
                timestamp=timestamp,
                attack_type=AttackType.R2L,
                severity=AlertSeverity.CRITICAL,
                source_ip=random.choice(source_ips),
                destination_ip=random.choice(dest_ips),
                confidence_score=random.uniform(0.90, 0.99),
                description="Unauthorized access attempt detected",
                is_acknowledged=False
            )
            db.add(threat)
            threats_created += 1
        
        # U2R attacks
        for i in range(3):
            hours_ago = random.uniform(0, 24)
            timestamp = datetime.utcnow() - timedelta(hours=hours_ago)
            
            threat = Threat(
                timestamp=timestamp,
                attack_type=AttackType.U2R,
                severity=AlertSeverity.CRITICAL,
                source_ip=random.choice(source_ips),
                destination_ip=random.choice(dest_ips),
                confidence_score=random.uniform(0.92, 0.99),
                description="Privilege escalation attempt detected",
                is_acknowledged=False
            )
            db.add(threat)
            threats_created += 1
        
        db.commit()
        print(f"Created {threats_created} sample threats")
        
        print("\n[SUCCESS] Demo data populated successfully!")
        print(f"  - Packets: {packets_created}")
        print(f"  - Threats: {threats_created}")
        print("\nRefresh your browser to see the data!")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    populate_demo_data()

