"""
Application configuration using Pydantic settings
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./ids.db"
    MONGODB_URL: Optional[str] = None
    
    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    ALERT_EMAIL: str = ""
    
    # Security
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Application
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:3000"
    
    # ML
    MODEL_PATH: str = "./ml_engine/models/"
    BATCH_SIZE: int = 100
    PREDICTION_THRESHOLD: float = 0.7
    
    # Packet Capture
    INTERFACE: str = "eth0"  # Change to your network interface
    CAPTURE_BUFFER_SIZE: int = 1000
    CAPTURE_TIMEOUT: int = 5
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

