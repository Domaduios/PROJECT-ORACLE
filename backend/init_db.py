"""
Initialize database and create default admin user.
Run this script to setup the database for the first time.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.database import Base, engine, SessionLocal
from app.core.security import get_password_hash
from app.models import User

def init_database():
    """Initialize database with tables and default user."""
    print("=" * 60)
    print(" PROJECT ORACLE - Database Initialization")
    print("=" * 60)
    print()

    # Create all tables
    print("[1/2] Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("     ✅ Tables created successfully!")
    except Exception as e:
        print(f"     ❌ Error creating tables: {e}")
        return False

    print()

    # Create default admin user
    print("[2/2] Creating default admin user...")
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing = db.query(User).filter(User.email == "admin@oracle.local").first()
        if existing:
            print("     ℹ️  Admin user already exists")
            print(f"        Email: admin@oracle.local")
            print(f"        ID: {existing.id}")
        else:
            # Create new admin user
            admin = User(
                email="admin@oracle.local",
                username="admin",
                hashed_password=get_password_hash("admin123"),
                full_name="Admin User",
                is_active=True
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print("     ✅ Admin user created successfully!")
            print(f"        Email: admin@oracle.local")
            print(f"        Password: admin123")
            print(f"        ID: {admin.id}")
    except Exception as e:
        print(f"     ❌ Error creating user: {e}")
        db.rollback()
        return False
    finally:
        db.close()

    print()
    print("=" * 60)
    print(" Database initialized successfully!")
    print("=" * 60)
    print()
    print("You can now start the application with START-APP.bat")
    print()
    return True

if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
