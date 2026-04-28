"""
Feature extraction from network packets
"""
import numpy as np
from scapy.all import IP, TCP, UDP, ICMP
from datetime import datetime


class FeatureExtractor:
    """Extract ML features from network packets"""
    
    def __init__(self):
        self.packet_history = []  # Store recent packets for temporal features
        self.max_history = 100
    
    def extract_from_packet(self, packet):
        """Extract features from a single packet"""
        try:
            if not IP in packet:
                return None
            
            ip_layer = packet[IP]
            features = {}
            
            # Basic IP features
            features['src_ip'] = ip_layer.src
            features['dst_ip'] = ip_layer.dst
            features['protocol'] = self._get_protocol_num(packet)
            features['packet_size'] = len(packet)
            features['ttl'] = ip_layer.ttl
            
            # Port features
            features['src_port'] = 0
            features['dst_port'] = 0
            features['port_diff'] = 0
            
            # TCP/UDP specific
            if TCP in packet:
                tcp = packet[TCP]
                features['src_port'] = tcp.sport
                features['dst_port'] = tcp.dport
                features['port_diff'] = abs(tcp.sport - tcp.dport)
                features['tcp_flags'] = self._extract_tcp_flags_num(tcp)
                features['tcp_window'] = tcp.window
            elif UDP in packet:
                udp = packet[UDP]
                features['src_port'] = udp.sport
                features['dst_port'] = udp.dport
                features['port_diff'] = abs(udp.sport - udp.dport)
                features['tcp_flags'] = 0
                features['tcp_window'] = 0
            else:
                features['tcp_flags'] = 0
                features['tcp_window'] = 0
            
            # Temporal features (time since last packet)
            if self.packet_history:
                time_diff = (datetime.now() - self.packet_history[-1]['timestamp']).total_seconds()
                features['time_since_last'] = time_diff
            else:
                features['time_since_last'] = 0
            
            # Update history
            self.packet_history.append({
                'timestamp': datetime.now(),
                'src_ip': features['src_ip'],
                'dst_ip': features['dst_ip'],
                'size': features['packet_size']
            })
            if len(self.packet_history) > self.max_history:
                self.packet_history.pop(0)
            
            # Statistical features from history
            if len(self.packet_history) > 1:
                recent_sizes = [p['size'] for p in self.packet_history[-10:]]
                features['avg_packet_size'] = np.mean(recent_sizes)
                features['std_packet_size'] = np.std(recent_sizes)
            else:
                features['avg_packet_size'] = features['packet_size']
                features['std_packet_size'] = 0
            
            return self._convert_to_array(features)
            
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None
    
    def _get_protocol_num(self, packet):
        """Convert protocol to numeric value"""
        if TCP in packet:
            return 6  # TCP
        elif UDP in packet:
            return 17  # UDP
        elif ICMP in packet:
            return 1  # ICMP
        else:
            return 0
    
    def _extract_tcp_flags_num(self, tcp):
        """Extract TCP flags as numeric value"""
        flags = 0
        if tcp.flags & 0x01: flags += 1  # FIN
        if tcp.flags & 0x02: flags += 2  # SYN
        if tcp.flags & 0x04: flags += 4  # RST
        if tcp.flags & 0x08: flags += 8  # PS
        if tcp.flags & 0x10: flags += 16  # ACK
        if tcp.flags & 0x20: flags += 32  # URG
        return flags
    
    def _convert_to_array(self, features):
        """Convert feature dict to numpy array for ML model"""
        # Order matters - must match training data
        feature_order = [
            'protocol', 'packet_size', 'src_port', 'dst_port',
            'port_diff', 'tcp_flags', 'tcp_window', 'ttl',
            'time_since_last', 'avg_packet_size', 'std_packet_size'
        ]
        
        # Handle IP addresses (simplified - use hash or categorical encoding)
        # For now, we'll use a simple hash
        src_ip_hash = hash(features['src_ip']) % 1000
        dst_ip_hash = hash(features['dst_ip']) % 1000
        
        array = [
            features.get('protocol', 0),
            features.get('packet_size', 0),
            features.get('src_port', 0),
            features.get('dst_port', 0),
            features.get('port_diff', 0),
            features.get('tcp_flags', 0),
            features.get('tcp_window', 0),
            features.get('ttl', 64),
            features.get('time_since_last', 0),
            features.get('avg_packet_size', 0),
            features.get('std_packet_size', 0),
            src_ip_hash,
            dst_ip_hash
        ]
        
        return np.array(array, dtype=np.float32)

