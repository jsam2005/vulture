"""Create admin user"""
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = SessionLocal()
try:
    # Check if admin exists
    admin = db.query(User).filter(User.username == "admin").first()
    if admin:
        print("Admin user already exists")
    else:
        # Create admin user
        hashed_password = pwd_context.hash("admin123")
        admin = User(
            username="admin",
            email="admin@ids.local",
            hashed_password=hashed_password,
            is_admin=True
        )
        db.add(admin)
        db.commit()
        print("Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")
except Exception as e:
    print(f"Error: {e}")
    db.rollback()
finally:
    db.close()

