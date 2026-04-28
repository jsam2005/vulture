"""
Packet capture and management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

from backend.database.connection import get_db
from backend.database.models import Packet, Threat
from backend.services.packet_capture import PacketCaptureService
from backend.api.auth import get_current_user, User

router = APIRouter()


class PacketResponse(BaseModel):
    id: int
    timestamp: datetime
    source_ip: str
    destination_ip: str
    source_port: Optional[int]
    destination_port: Optional[int]
    protocol: str
    packet_size: int
    
    class Config:
        from_attributes = True


class PacketStats(BaseModel):
    total_packets: int
    packets_last_hour: int
    unique_ips: int
    protocols: dict


@router.get("/", response_model=List[PacketResponse])
async def get_packets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get recent packets"""
    packets = db.query(Packet).order_by(Packet.timestamp.desc()).offset(skip).limit(limit).all()
    return packets


@router.get("/stats", response_model=PacketStats)
async def get_packet_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get packet statistics"""
    try:
        total = db.query(Packet).count()
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent = db.query(Packet).filter(Packet.timestamp >= one_hour_ago).count()
        
        # Get unique IPs
        unique_ips = db.query(Packet.source_ip).distinct().count()
        
        # Get protocol distribution
        protocols = {}
        try:
            protocol_counts = db.query(Packet.protocol, func.count(Packet.id)).group_by(Packet.protocol).all()
            for protocol, count in protocol_counts:
                protocols[protocol or "unknown"] = count
        except Exception as e:
            # If no packets, return empty dict
            protocols = {}
        
        return {
            "total_packets": total or 0,
            "packets_last_hour": recent or 0,
            "unique_ips": unique_ips or 0,
            "protocols": protocols
        }
    except Exception as e:
        # Return default values if there's an error
        return {
            "total_packets": 0,
            "packets_last_hour": 0,
            "unique_ips": 0,
            "protocols": {}
        }


@router.post("/start-capture")
async def start_capture(
    background_tasks: BackgroundTasks,
    interface: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Start packet capture"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = PacketCaptureService()
    background_tasks.add_task(service.start_capture, interface)
    return {"message": "Packet capture started"}


@router.post("/stop-capture")
async def stop_capture(current_user: User = Depends(get_current_user)):
    """Stop packet capture"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    service = PacketCaptureService()
    service.stop_capture()
    return {"message": "Packet capture stopped"}


@router.get("/capture-status")
async def get_capture_status(current_user: User = Depends(get_current_user)):
    """Get packet capture status"""
    service = PacketCaptureService()
    return {"status": "running" if service.is_capturing else "stopped"}


@router.get("/search")
async def search_packets(
    source_ip: Optional[str] = None,
    destination_ip: Optional[str] = None,
    protocol: Optional[str] = None,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Search packets with filters"""
    query = db.query(Packet)
    
    if source_ip:
        query = query.filter(Packet.source_ip == source_ip)
    if destination_ip:
        query = query.filter(Packet.destination_ip == destination_ip)
    if protocol:
        query = query.filter(Packet.protocol == protocol)
    if start_time:
        query = query.filter(Packet.timestamp >= start_time)
    if end_time:
        query = query.filter(Packet.timestamp <= end_time)
    
    packets = query.order_by(Packet.timestamp.desc()).offset(skip).limit(limit).all()
    return packets

