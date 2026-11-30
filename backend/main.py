from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import SessionLocal, WatchHistory
from recommender import get_recommendations, get_personalized_feed

app= FastAPI(title="YouTube Recommendation API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class WatchEvent(BaseModel):
    user_id: str="guest_user"
    video_id:str
    title:str
    channelTitle: str

@app.get("/")
def health_check():
    return {"status": "running", "message": "YouTube Recommender API is live"}

@app.get("/recommend")
def recommend_by_title(title:str,top_n:int=10):
    return {"query": title, "recommendations": get_recommendations(title, top_n=top_n)}

@app.post("/history")
def log_watch_history(event:WatchEvent, db: Session=Depends(get_db)):
    record=WatchHistory(
        user_id=event.user_id,
        video_id=event.video_id,
        title=event.title,
        channelTitle=event.channelTitle,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"status": "saved", "id": record.id}

@app.get("/feed")
def user_homepage_feed(user_id:str = "guest_user", top_n: int = 10, db: Session = Depends(get_db)):
    history = db.query(WatchHistory).filter(WatchHistory.user_id == user_id).all()
    watch_ids=[row.video_id for row in history]
    feed = get_personalized_feed(watch_ids, top_n=top_n)
    return {"user_id": user_id, "watched_count": len(watch_ids), "feed": feed}

@app.get("/history")
def get_watch_history(user_id: str = "guest_user", limit: int = 10, db: Session = Depends(get_db)):
    records = (
        db.query(WatchHistory)
        .filter(WatchHistory.user_id == user_id)
        .order_by(WatchHistory.watched_at.desc())
        .limit(limit)
        .all()
    )
    return {
        "user_id": user_id,
        "history": [
            {"id": r.id, "video_id": r.video_id, "title": r.title, "channelTitle": r.channelTitle}
            for r in records
        ],
    }

@app.delete("/history")
def clear_watch_history(user_id: str = "guest_user", db: Session = Depends(get_db)):
    db.query(WatchHistory).filter(WatchHistory.user_id == user_id).delete()
    db.commit()
    return {"status": "cleared", "user_id": user_id}

