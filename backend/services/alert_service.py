"""
Alert service for sending notifications
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from sqlalchemy.orm import Session
from datetime import datetime

from backend.database.models import Alert, Threat
from backend.config import settings


class AlertService:
    """Service for generating and sending alerts"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def send_email_alert(self, threat: Threat):
        """Send email alert for detected threat"""
        try:
            if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
                print("Email configuration not set")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = settings.SMTP_USER
            msg['To'] = settings.ALERT_EMAIL
            msg['Subject'] = f"IDS Alert: {threat.attack_type.value.upper()} Threat Detected"
            
            body = f"""
            Intrusion Detection System Alert
            
            Threat Detected:
            - Type: {threat.attack_type.value}
            - Severity: {threat.severity.value}
            - Timestamp: {threat.timestamp}
            - Source IP: {threat.source_ip}
            - Destination IP: {threat.destination_ip}
            - Confidence Score: {threat.confidence_score:.2%}
            
            Description: {threat.description or 'No description available'}
            
            Please investigate this threat immediately.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            # Log alert
            alert = Alert(
                threat_id=threat.id,
                alert_type="email",
                status="sent",
                recipient=settings.ALERT_EMAIL,
                message=body,
                sent_at=datetime.utcnow()
            )
            self.db.add(alert)
            self.db.commit()
            
            return True
        except Exception as e:
            print(f"Failed to send email alert: {e}")
            # Log failed alert
            alert = Alert(
                threat_id=threat.id,
                alert_type="email",
                status="failed",
                recipient=settings.ALERT_EMAIL,
                message=str(e)
            )
            self.db.add(alert)
            self.db.commit()
            return False
    
    def create_web_alert(self, threat: Threat):
        """Create web-based alert (stored in database)"""
        alert = Alert(
            threat_id=threat.id,
            alert_type="web",
            status="pending",
            message=f"Threat detected: {threat.attack_type.value}"
        )
        self.db.add(alert)
        self.db.commit()
        return alert

