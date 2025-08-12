from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import logging
import time

# Read database URL from environment variable or use default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/nexusflow"
)

# Create SQLAlchemy engine and session factory
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db():
    """
    Dependency that provides a database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def connect_to_db(max_retries: int = 5, retry_interval: int = 2):
    """
    Attempt to connect to the database with retries.
    Returns True on success, raises exception on final failure.
    """
    for attempt in range(1, max_retries + 1):
        try:
            conn = engine.connect()
            conn.close()
            return True
        except Exception as e:
            logging.error(f"Database connection failed (attempt {attempt}/{max_retries}): {e}")
            if attempt < max_retries:
                time.sleep(retry_interval)
            else:
                raise
