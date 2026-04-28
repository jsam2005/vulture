"""
Packet capture service using Scapy
"""
import threading
import time
from scapy.all import sniff, get_if_list
from scapy.layers.inet import IP, TCP, UDP, ICMP
from sqlalchemy.orm import Session
from datetime import datetime

from backend.database.connection import SessionLocal
from backend.database.models import Packet
from backend.config import settings
from ml_engine.preprocessing.feature_extractor import FeatureExtractor
from ml_engine.classification.real_time_classifier import RealTimeClassifier


class PacketCaptureService:
    """Service for capturing and processing network packets"""
    
    def __init__(self):
        self.is_capturing = False
        self.capture_thread = None
        self.feature_extractor = FeatureExtractor()
        self.classifier = RealTimeClassifier()
        self.db = SessionLocal()
    
    def _packet_handler(self, packet):
        """Handle captured packet"""
        try:
            if not IP in packet:
                return
            
            # Extract basic packet info
            ip_layer = packet[IP]
            source_ip = ip_layer.src
            destination_ip = ip_layer.dst
            protocol = "unknown"
            source_port = None
            destination_port = None
            flags = ""
            packet_size = len(packet)
            
            # Extract protocol-specific info
            if TCP in packet:
                protocol = "TCP"
                tcp_layer = packet[TCP]
                source_port = tcp_layer.sport
                destination_port = tcp_layer.dport
                flags = self._extract_tcp_flags(tcp_layer)
            elif UDP in packet:
                protocol = "UDP"
                udp_layer = packet[UDP]
                source_port = udp_layer.sport
                destination_port = udp_layer.dport
            elif ICMP in packet:
                protocol = "ICMP"
            
            # Store packet in database
            db_packet = Packet(
                timestamp=datetime.utcnow(),
                source_ip=source_ip,
                destination_ip=destination_ip,
                source_port=source_port,
                destination_port=destination_port,
                protocol=protocol,
                packet_size=packet_size,
                flags=flags,
                raw_data=str(packet)[:1000]  # Store first 1000 chars
            )
            self.db.add(db_packet)
            self.db.commit()
            
            # Extract features and classify
            features = self.feature_extractor.extract_from_packet(packet)
            if features:
                prediction = self.classifier.classify(
                    features,
                    source_ip=source_ip,
                    destination_ip=destination_ip
                )
                if prediction and prediction.get("is_threat"):
                    # Threat detected - handled by classifier's alert system
                    pass
                    
        except Exception as e:
            print(f"Error processing packet: {e}")
            self.db.rollback()
    
    def _extract_tcp_flags(self, tcp_layer):
        """Extract TCP flags as string"""
        flags = []
        if tcp_layer.flags & 0x01: flags.append("FIN")
        if tcp_layer.flags & 0x02: flags.append("SYN")
        if tcp_layer.flags & 0x04: flags.append("RST")
        if tcp_layer.flags & 0x08: flags.append("PSH")
        if tcp_layer.flags & 0x10: flags.append("ACK")
        if tcp_layer.flags & 0x20: flags.append("URG")
        return ",".join(flags)
    
    def _capture_loop(self, interface=None):
        """Main capture loop"""
        try:
            if interface is None:
                interface = settings.INTERFACE
            
            # Get available interfaces
            interfaces = get_if_list()
            if interface not in interfaces:
                print(f"Interface {interface} not found. Available: {interfaces}")
                interface = interfaces[0] if interfaces else None
            
            print(f"Starting packet capture on {interface}")
            sniff(
                iface=interface,
                prn=self._packet_handler,
                stop_filter=lambda x: not self.is_capturing,
                store=False
            )
        except Exception as e:
            print(f"Capture error: {e}")
        finally:
            self.is_capturing = False
    
    def start_capture(self, interface=None):
        """Start packet capture in background thread"""
        if self.is_capturing:
            print("Capture already running")
            return
        
        self.is_capturing = True
        self.capture_thread = threading.Thread(
            target=self._capture_loop,
            args=(interface,),
            daemon=True
        )
        self.capture_thread.start()
        print("Packet capture started")
    
    def stop_capture(self):
        """Stop packet capture"""
        self.is_capturing = False
        if self.capture_thread:
            self.capture_thread.join(timeout=5)
        print("Packet capture stopped")

