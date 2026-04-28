"""
Create a demonstration dataset in CSV format for IDS training
"""
import pandas as pd
import numpy as np
import os

def create_demo_dataset(output_path='data/demo_dataset.csv', n_samples=5000):
    """Create a demonstration dataset for IDS"""
    print(f"Creating demonstration dataset with {n_samples} samples...")
    
    np.random.seed(42)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Initialize lists to store data
    data = []
    
    # Feature names (matching what the feature extractor produces)
    feature_names = [
        'protocol', 'packet_size', 'src_port', 'dst_port',
        'port_diff', 'tcp_flags', 'tcp_window', 'ttl',
        'time_since_last', 'avg_packet_size', 'std_packet_size',
        'src_ip_hash', 'dst_ip_hash'
    ]
    
    # Generate normal traffic (60%)
    n_normal = int(n_samples * 0.6)
    print(f"Generating {n_normal} normal traffic samples...")
    
    for i in range(n_normal):
        data.append({
            'protocol': np.random.choice([1, 6, 17], p=[0.1, 0.7, 0.2]),  # ICMP, TCP, UDP
            'packet_size': np.random.randint(64, 1500),
            'src_port': np.random.randint(1024, 65535),
            'dst_port': np.random.choice([80, 443, 22, 53, 25, 3306, 5432, np.random.randint(1024, 65535)], p=[0.3, 0.3, 0.1, 0.05, 0.05, 0.05, 0.05, 0.1]),
            'port_diff': 0,
            'tcp_flags': np.random.choice([0, 2, 16, 18], p=[0.1, 0.3, 0.3, 0.3]),  # None, SYN, ACK, SYN+ACK
            'tcp_window': np.random.randint(8192, 65535) if np.random.random() > 0.3 else 0,
            'ttl': np.random.choice([64, 128, 255], p=[0.4, 0.4, 0.2]),
            'time_since_last': np.random.exponential(0.1),
            'avg_packet_size': np.random.randint(200, 800),
            'std_packet_size': np.random.randint(50, 200),
            'src_ip_hash': np.random.randint(0, 1000),
            'dst_ip_hash': np.random.randint(0, 1000),
            'label': 'normal'
        })
    
    # Generate DoS attacks (20%) - high packet rate, small packets
    n_dos = int(n_samples * 0.2)
    print(f"Generating {n_dos} DoS attack samples...")
    
    for i in range(n_dos):
        data.append({
            'protocol': 6,  # TCP
            'packet_size': np.random.randint(40, 100),  # Small packets
            'src_port': np.random.randint(1024, 65535),
            'dst_port': np.random.choice([80, 443, 22]),
            'port_diff': 0,
            'tcp_flags': 2,  # SYN flood
            'tcp_window': np.random.randint(1024, 4096),
            'ttl': 64,
            'time_since_last': np.random.exponential(0.001),  # Very fast
            'avg_packet_size': np.random.randint(40, 100),
            'std_packet_size': np.random.randint(10, 30),
            'src_ip_hash': np.random.randint(0, 100),
            'dst_ip_hash': np.random.randint(900, 1000),
            'label': 'dos'
        })
    
    # Generate Probe attacks (10%) - port scanning
    n_probe = int(n_samples * 0.1)
    print(f"Generating {n_probe} Probe attack samples...")
    
    for i in range(n_probe):
        data.append({
            'protocol': 6,  # TCP
            'packet_size': np.random.randint(60, 100),
            'src_port': np.random.randint(1024, 65535),
            'dst_port': np.random.randint(1, 1024),  # Scanning common ports
            'port_diff': np.random.randint(100, 1000),
            'tcp_flags': 2,  # SYN
            'tcp_window': np.random.randint(1024, 8192),
            'ttl': 64,
            'time_since_last': np.random.exponential(0.01),
            'avg_packet_size': np.random.randint(60, 100),
            'std_packet_size': np.random.randint(5, 20),
            'src_ip_hash': np.random.randint(0, 50),
            'dst_ip_hash': np.random.randint(0, 1000),
            'label': 'probe'
        })
    
    # Generate R2L attacks (7%) - unauthorized access attempts
    n_r2l = int(n_samples * 0.07)
    print(f"Generating {n_r2l} R2L attack samples...")
    
    for i in range(n_r2l):
        data.append({
            'protocol': 6,  # TCP
            'packet_size': np.random.randint(100, 500),
            'src_port': np.random.randint(49152, 65535),  # High ephemeral ports
            'dst_port': np.random.choice([22, 23, 3306, 5432, 3389]),  # Admin ports
            'port_diff': np.random.randint(40000, 60000),
            'tcp_flags': np.random.choice([16, 18, 24], p=[0.3, 0.4, 0.3]),  # ACK, SYN+ACK, PSH+ACK
            'tcp_window': np.random.randint(4096, 16384),
            'ttl': np.random.choice([64, 128]),
            'time_since_last': np.random.exponential(0.5),
            'avg_packet_size': np.random.randint(200, 600),
            'std_packet_size': np.random.randint(50, 150),
            'src_ip_hash': np.random.randint(100, 200),
            'dst_ip_hash': np.random.randint(800, 900),
            'label': 'r2l'
        })
    
    # Generate U2R attacks (3%) - privilege escalation
    n_u2r = int(n_samples * 0.03)
    print(f"Generating {n_u2r} U2R attack samples...")
    
    for i in range(n_u2r):
        data.append({
            'protocol': 6,  # TCP
            'packet_size': np.random.randint(500, 1500),  # Larger packets
            'src_port': np.random.randint(1024, 49152),
            'dst_port': np.random.choice([22, 80, 443]),  # Common services
            'port_diff': np.random.randint(0, 1000),
            'tcp_flags': np.random.choice([16, 24], p=[0.5, 0.5]),  # ACK, PSH+ACK
            'tcp_window': np.random.randint(8192, 32768),
            'ttl': 64,
            'time_since_last': np.random.exponential(1.0),  # Slower
            'avg_packet_size': np.random.randint(600, 1200),
            'std_packet_size': np.random.randint(100, 300),
            'src_ip_hash': np.random.randint(200, 300),
            'dst_ip_hash': np.random.randint(700, 800),
            'label': 'u2r'
        })
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Shuffle the dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    print(f"\n[SUCCESS] Dataset created successfully at: {output_path}")
    print(f"  Total samples: {len(df)}")
    print(f"  Features: {len(feature_names)}")
    print(f"\nLabel distribution:")
    print(df['label'].value_counts())
    
    return output_path

if __name__ == "__main__":
    # Create dataset
    dataset_path = create_demo_dataset('data/demo_dataset.csv', n_samples=5000)
    print(f"\nDataset ready for training at: {dataset_path}")
    print("\nYou can now train models using:")
    print("  python ml_engine/training/train_models.py")

