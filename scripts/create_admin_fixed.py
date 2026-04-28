"""Create admin user with bcrypt fix"""
import bcrypt
from sqlalchemy.orm import Session
from backend.database.connection import SessionLocal
from backend.database.models import User

db = SessionLocal()
try:
    # Check if admin exists
    admin = db.query(User).filter(User.username == "admin").first()
    if admin:
        print("Admin user already exists")
    else:
        # Create admin user using bcrypt directly
        password = "admin123"
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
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
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()

