from datetime import datetime 
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL="sqlite:///./watch_history.db"
engine = create_engine(DATABASE_URL,connect_args={"check_same_thread":False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base= declarative_base()
class WatchHistory(Base):
    __tablename__ = "watch_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, default="guest_user")
    video_id = Column(String, index=True)
    title = Column(String)
    channelTitle = Column(String)
    watched_at = Column(DateTime, default=datetime.utcnow)
Base.metadata.create_all(bind=engine)