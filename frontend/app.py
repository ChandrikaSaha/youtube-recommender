import requests 
import streamlit as st

import os
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="YouTube Recommender", page_icon="▶️",layout="wide")
if "active_video" not in st.session_state:
    st.session_state.active_video = None

def fetch_api(endpoint: str, params: dict = None)-> dict:
    try:
        res = requests.get(f"{API_URL}{endpoint}", params=params, timeout=5)
        res.raise_for_status()
        return res.json()
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Cannot connect to FastAPI backend. Make sure Uvicorn is running on port 8000.")
        return {}
    except Exception as e:
        st.error(f"⚠️ API Error: {e}")
        return {}

def watch_video(video: dict):
    """Logs a watch event to FastAPI -> SQLite, sets active player, and refreshes feed."""
    st.session_state.active_video = video
    payload = {
        "user_id": user_id,
        "video_id": video["video_id"],
        "title": video["title"],
        "channelTitle": video["channelTitle"],
    }
    try:
        requests.post(f"{API_URL}/history", json=payload, timeout=5)
        st.toast(f"Watched: {video['title'][:40]}...")
    except Exception:
        st.toast("Could not save watch history to backend.")

# Sidebar: User profile, search controls & watch history
st.sidebar.title("▶️ Profile & Search")
user_id = st.sidebar.text_input("User ID", value="guest_user")
search_query = st.sidebar.text_input("Search by video title", placeholder="e.g., Kohli, Sadak 2, Song")

st.sidebar.divider()
st.sidebar.subheader("🕒 Recent Watch History")
history_data = fetch_api("/history", params={"user_id": user_id, "limit": 5})
history_items = history_data.get("history", [])

if history_items:
    for item in history_items:
        st.sidebar.caption(f"• {item['title'][:45]}...")
    if st.sidebar.button("🗑️ Clear History"):
        requests.delete(f"{API_URL}/history", params={"user_id": user_id}, timeout=5)
        st.session_state.active_video = None
        st.rerun()
    else:
        st.sidebar.caption("No videos watched yet.")
def render_video_grid(videos: list[dict], section_key: str):
    """Displays videos in a clean 2-column YouTube-style grid."""
    if not videos:
        st.warning("No matching videos found.")
        return

    cols = st.columns(2)
    for idx, vid in enumerate(videos):
        with cols[idx % 2]:
            with st.container(border=True):
                thumb_url = f"https://i.ytimg.com/vi/{vid['video_id']}/hqdefault.jpg"
                st.image(thumb_url, width="stretch")
                st.subheader(vid["title"])
                st.caption(f"Channel: {vid['channelTitle']}")
                st.button(
                    "▶️ Watch Video",
                    key=f"{section_key}_{vid['video_id']}_{idx}",
                    on_click=watch_video,
                    args=(vid,),
                )
# Main Page Header
st.title("▶️ Personalized YouTube Recommender")
# Embedded Video Player
if st.session_state.active_video:
    active = st.session_state.active_video
    with st.container(border=True):
        col_player, col_info = st.columns([2, 1])
        with col_player:
            st.video(f"https://youtube.com{active['video_id']}")
        with col_info:
            st.subheader(active["title"])
            st.write(f"**Channel:** {active['channelTitle']}")
            if st.button("✖️ Close Player"):
                st.session_state.active_video = None
                st.rerun()
if search_query.strip():
    st.header(f"🔍 Recommendations matching '{search_query}'")
    res = fetch_api("/recommend", params={"title": search_query, "top_n": 10})
    render_video_grid(res.get("recommendations", []), section_key="search")

# Mode 2: Personalized Homepage Feed
else:
    res = fetch_api("/feed", params={"user_id": user_id, "top_n": 10})
    watched_count = res.get("watched_count", 0)
    if watched_count == 0:
        st.info("👋 New user detected! Showing **Top 10 Trending** videos. Click **Watch Video** on any card to personalize your feed.")
    else:
        st.success(f"✨ Personalized Feed for **{user_id}** (based on **{watched_count}** watched videos)")
    render_video_grid(res.get("feed", []), section_key="feed")