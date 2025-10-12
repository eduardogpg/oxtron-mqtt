from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from datetime import datetime
from decouple import config

Base = declarative_base()

class PingPong(Base):
    __tablename__ = 'ping_pong'
    
    id = Column(Integer, primary_key=True)
    device_id = Column(String(50), nullable=False)
    message_type = Column(String(10), nullable=False)  # 'ping' or 'pong'
    timestamp = Column(DateTime, default=datetime.utcnow)
    latency_ms = Column(Float, nullable=True)
    
    def __repr__(self):
        return f"<PingPong(device_id='{self.device_id}', type='{self.message_type}', latency={self.latency_ms}ms, timestamp='{self.timestamp}')>"

def get_database_session():
    """Create database connection and return session"""
    db_url = config('PG_DSN', default='postgresql://iotuser:secret@localhost:5432/iot')
    # Fix the database URL format if it's in the old format
    if not db_url.startswith('postgresql://'):
        # Convert from "dbname=iot user=iotuser password=secret host=db" format
        parts = db_url.split()
        dbname = parts[0].split('=')[1]
        user = parts[1].split('=')[1]
        password = parts[2].split('=')[1]
        host = parts[3].split('=')[1]
        db_url = f'postgresql://{user}:{password}@{host}:5432/{dbname}'
    
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()

def save_ping_pong(device_id, message_type, latency_ms=None):
    """Save ping/pong data to database"""
    session = get_database_session()
    try:
        ping_pong = PingPong(
            device_id=device_id,
            message_type=message_type,
            latency_ms=latency_ms
        )
        session.add(ping_pong)
        session.commit()
        print(f"Saved ping/pong: {ping_pong}")
    except Exception as e:
        print(f"Error saving ping/pong: {e}")
        session.rollback()
    finally:
        session.close()
