"""
Alert management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

from backend.database.connection import get_db
from backend.database.models import Alert, Threat, AlertSeverity, AttackType
from backend.api.auth import get_current_user, User

router = APIRouter()


class AlertResponse(BaseModel):
    id: int
    threat_id: int
    alert_type: str
    status: str
    recipient: Optional[str]
    message: str
    sent_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ThreatResponse(BaseModel):
    id: int
    timestamp: datetime
    attack_type: str
    severity: str
    source_ip: str
    destination_ip: str
    confidence_score: float
    description: Optional[str]
    is_acknowledged: bool
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get recent alerts"""
    alerts = db.query(Alert).order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts


@router.get("/threats", response_model=List[ThreatResponse])
async def get_threats(
    severity: Optional[str] = None,
    attack_type: Optional[str] = None,
    acknowledged: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detected threats"""
    query = db.query(Threat)
    
    if severity:
        query = query.filter(Threat.severity == severity)
    if attack_type:
        query = query.filter(Threat.attack_type == attack_type)
    if acknowledged is not None:
        query = query.filter(Threat.is_acknowledged == acknowledged)
    
    threats = query.order_by(Threat.timestamp.desc()).offset(skip).limit(limit).all()
    return threats


@router.post("/threats/{threat_id}/acknowledge")
async def acknowledge_threat(
    threat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Acknowledge a threat"""
    threat = db.query(Threat).filter(Threat.id == threat_id).first()
    if not threat:
        raise HTTPException(status_code=404, detail="Threat not found")
    
    threat.is_acknowledged = True
    db.commit()
    return {"message": "Threat acknowledged"}


@router.get("/stats")
async def get_alert_stats(
    hours: int = 24,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get alert and threat statistics"""
    since = datetime.utcnow() - timedelta(hours=hours)
    
    total_threats = db.query(Threat).filter(Threat.timestamp >= since).count()
    unacknowledged = db.query(Threat).filter(
        Threat.timestamp >= since,
        Threat.is_acknowledged == False
    ).count()
    
    # Count by attack type
    attack_types = {}
    for attack_type in AttackType:
        count = db.query(Threat).filter(
            Threat.timestamp >= since,
            Threat.attack_type == attack_type
        ).count()
        attack_types[attack_type.value] = count
    
    # Count by severity
    severities = {}
    for severity in AlertSeverity:
        count = db.query(Threat).filter(
            Threat.timestamp >= since,
            Threat.severity == severity
        ).count()
        severities[severity.value] = count
    
    return {
        "total_threats": total_threats,
        "unacknowledged": unacknowledged,
        "attack_types": attack_types,
        "severities": severities,
        "time_range_hours": hours
    }

