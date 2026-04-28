"""
Database models for IDS
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, Enum
from sqlalchemy.sql import func
from datetime import datetime
import enum
from backend.database.connection import Base


class AttackType(str, enum.Enum):
    """Attack type enumeration"""
    NORMAL = "normal"
    DOS = "dos"
    PROBE = "probe"
    R2L = "r2l"
    U2R = "u2r"
    UNKNOWN = "unknown"


class AlertSeverity(str, enum.Enum):
    """Alert severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Packet(Base):
    """Network packet model"""
    __tablename__ = "packets"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=func.now(), index=True)
    source_ip = Column(String(45), index=True)
    destination_ip = Column(String(45), index=True)
    source_port = Column(Integer)
    destination_port = Column(Integer)
    protocol = Column(String(10))
    packet_size = Column(Integer)
    flags = Column(String(50))
    raw_data = Column(Text)
    created_at = Column(DateTime, default=func.now())


class Threat(Base):
    """Detected threat model"""
    __tablename__ = "threats"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=func.now(), index=True)
    attack_type = Column(Enum(AttackType), index=True)
    severity = Column(Enum(AlertSeverity), index=True)
    source_ip = Column(String(45), index=True)
    destination_ip = Column(String(45), index=True)
    confidence_score = Column(Float)
    packet_id = Column(Integer)
    features = Column(Text)  # JSON string of extracted features
    description = Column(Text)
    is_acknowledged = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())


class Alert(Base):
    """Alert notification model"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    threat_id = Column(Integer, index=True)
    alert_type = Column(String(50))  # email, web, push
    status = Column(String(20))  # sent, failed, pending
    recipient = Column(String(255))
    message = Column(Text)
    sent_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())

