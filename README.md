# Personalized YouTube Video Recommendation System

Full-stack content-based YouTube recommendation engine built with **Python, FastAPI, Scikit-Learn, SQLAlchemy (SQLite), and Streamlit**.

## Project Structure
- backend/recommender.py : TF-IDF & Cosine Similarity engine
- backend/database.py    : SQLAlchemy ORM & SQLite watch history schema
- backend/main.py        : FastAPI REST endpoints (/recommend, /feed, /history)
- frontend/app.py        : Streamlit interactive user interface
- data/                  : YouTube trending video metadata dataset

## Local Setup
1. pip install -r requirements.txt
2. uvicorn main:app --app-dir backend --reload
3. streamlit run frontend/app.py
