"""
Dashboard data endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from pydantic import BaseModel

from backend.database.connection import get_db
from backend.database.models import Packet, Threat, Alert
from backend.api.auth import get_current_user, User

router = APIRouter()


class DashboardStats(BaseModel):
    total_packets: int
    total_threats: int
    active_threats: int
    threats_last_24h: int
    attack_distribution: dict
    severity_distribution: dict
    recent_threats: list
    traffic_over_time: list


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get comprehensive dashboard statistics"""
    try:
        # Total counts
        total_packets = db.query(Packet).count() or 0
        total_threats = db.query(Threat).count() or 0
        
        # Active (unacknowledged) threats
        active_threats = db.query(Threat).filter(Threat.is_acknowledged == False).count() or 0
        
        # Threats in last 24 hours
        last_24h = datetime.utcnow() - timedelta(hours=24)
        threats_last_24h = db.query(Threat).filter(Threat.timestamp >= last_24h).count() or 0
        
        # Attack type distribution
        attack_distribution = {}
        try:
            attack_counts = db.query(
                Threat.attack_type,
                func.count(Threat.id)
            ).group_by(Threat.attack_type).all()
            for attack_type, count in attack_counts:
                attack_distribution[attack_type.value if attack_type else "unknown"] = count
        except:
            attack_distribution = {}
        
        # Severity distribution
        severity_distribution = {}
        try:
            severity_counts = db.query(
                Threat.severity,
                func.count(Threat.id)
            ).group_by(Threat.severity).all()
            for severity, count in severity_counts:
                severity_distribution[severity.value if severity else "unknown"] = count
        except:
            severity_distribution = {}
    
        # Recent threats (last 10)
        recent_threats_data = db.query(Threat).order_by(
            Threat.timestamp.desc()
        ).limit(10).all()
        recent_threats = [
            {
                "id": t.id,
                "timestamp": t.timestamp.isoformat(),
                "attack_type": t.attack_type.value if t.attack_type else "unknown",
                "severity": t.severity.value if t.severity else "unknown",
                "source_ip": t.source_ip,
                "confidence_score": t.confidence_score
            }
            for t in recent_threats_data
        ]
        
        # Traffic over time (last 24 hours, hourly buckets)
        traffic_over_time = []
        for i in range(24):
            hour_start = datetime.utcnow() - timedelta(hours=24-i)
            hour_end = hour_start + timedelta(hours=1)
            count = db.query(Packet).filter(
                Packet.timestamp >= hour_start,
                Packet.timestamp < hour_end
            ).count() or 0
            traffic_over_time.append({
                "time": hour_start.isoformat(),
                "count": count
            })
        
        return {
            "total_packets": total_packets,
            "total_threats": total_threats,
            "active_threats": active_threats,
            "threats_last_24h": threats_last_24h,
            "attack_distribution": attack_distribution,
            "severity_distribution": severity_distribution,
            "recent_threats": recent_threats,
            "traffic_over_time": traffic_over_time
        }
    except Exception as e:
        # Return default values if there's an error
        return {
            "total_packets": 0,
            "total_threats": 0,
            "active_threats": 0,
            "threats_last_24h": 0,
            "attack_distribution": {},
            "severity_distribution": {},
            "recent_threats": [],
            "traffic_over_time": []
        }

