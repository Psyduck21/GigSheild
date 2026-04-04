from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./claimpulse.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    from models import Worker, Policy, Claim, Payout, TriggerEvent, Notification, Admin
    Base.metadata.create_all(bind=engine)
    
    # Seed default admin
    db = SessionLocal()
    try:
        if not db.query(Admin).filter_by(username="admin").first():
            import hashlib
            default_admin = Admin(
                username="admin", 
                password_hash=hashlib.sha256("admin123".encode()).hexdigest()
            )
            db.add(default_admin)
            db.commit()
    finally:
        db.close()
