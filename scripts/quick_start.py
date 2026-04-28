"""
Quick start script to initialize and run the IDS system
"""
import os
import sys
import subprocess

def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    try:
        import fastapi
        import scapy
        import sklearn
        import pandas
        print("✓ Python dependencies OK")
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False
    return True

def check_env_file():
    """Check if .env file exists"""
    if not os.path.exists('.env'):
        print("⚠ .env file not found. Creating from template...")
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', '.env')
            print("✓ Created .env file. Please edit it with your settings.")
        else:
            print("✗ .env.example not found")
            return False
    else:
        print("✓ .env file exists")
    return True

def init_database():
    """Initialize database"""
    print("\nInitializing database...")
    try:
        from scripts.init_db import init_database, create_admin_user
        init_database()
        create_admin_user()
        print("✓ Database initialized")
        return True
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        print("Make sure PostgreSQL is running and DATABASE_URL is correct in .env")
        return False

def check_models():
    """Check if ML models exist"""
    model_path = "ml_engine/models"
    if not os.path.exists(model_path) or not os.listdir(model_path):
        print("\n⚠ ML models not found. Training models...")
        print("This may take several minutes...")
        try:
            from ml_engine.training.train_models import ModelTrainer, create_sample_dataset
            trainer = ModelTrainer()
            dataset_path = "data/NSL-KDD.csv"
            if not os.path.exists(dataset_path):
                dataset_path = create_sample_dataset()
            trainer.train_all_models(dataset_path=dataset_path)
            print("✓ Models trained")
            return True
        except Exception as e:
            print(f"✗ Model training failed: {e}")
            print("You can train models later using: python ml_engine/training/train_models.py")
            return False
    else:
        print("✓ ML models found")
        return True

def main():
    """Main setup function"""
    print("=" * 50)
    print("AI-Powered IDS - Quick Start")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check env file
    if not check_env_file():
        sys.exit(1)
    
    # Initialize database
    if not init_database():
        print("\n⚠ Continuing without database initialization...")
    
    # Check models
    check_models()
    
    print("\n" + "=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print("\nTo start the application:")
    print("1. Backend: uvicorn backend.main:app --reload")
    print("2. Frontend: cd frontend && npm start")
    print("\nDefault login: admin / admin123")
    print("⚠ Change password in production!")

if __name__ == "__main__":
    main()

