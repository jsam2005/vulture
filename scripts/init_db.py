"""
Initialize database tables
"""
import asyncio
from backend.database.connection import Base, engine
from backend.database.models import User
from backend.services.alert_service import AlertService
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def init_database():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


def create_admin_user():
    """Create default admin user"""
    from sqlalchemy.orm import Session
    from backend.database.connection import SessionLocal
    
    db = SessionLocal()
    try:
        # Check if admin exists
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print("Admin user already exists")
            return
        
        # Create admin user
        hashed_password = pwd_context.hash("admin123")  # Change in production!
        admin = User(
            username="admin",
            email="admin@ids.local",
            hashed_password=hashed_password,
            is_admin=True
        )
        db.add(admin)
        db.commit()
        print("Admin user created: username=admin, password=admin123")
        print("⚠️  WARNING: Change default password in production!")
    except Exception as e:
        print(f"Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
    create_admin_user()

