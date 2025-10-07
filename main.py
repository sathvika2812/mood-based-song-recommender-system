# main.py
from fastapi import FastAPI
from textblob import TextBlob
import random
import json
from models import MoodRequest

app = FastAPI(title="Mood-Based Music Recommender API")

# Load songs database
with open("songs.json") as f:
    songs_db = json.load(f)


# ----------------------------
# Mood Detection Helper
# ----------------------------
def detect_mood(text: str) -> str:
    analysis = TextBlob(text)
    polarity = analysis.sentiment.polarity
    if polarity > 0.3:
        return "happy"
    elif polarity < -0.3:
        return "sad"
    else:
        # Neutral text → randomly assign calm or energetic
        return random.choice(["calm", "energetic"])


# ----------------------------
# Routes
# ----------------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to the Mood-Based Music Recommender API 🎵",
        "try_example": "/recommend?text=I%20feel%20amazing%20today",
        "docs": "/docs"
    }


# ✅ New: GET route for browser demo
@app.get("/recommend")
def recommend_songs_get(text: str):
    """
    Example: http://127.0.0.1:8000/recommend?text=I%20am%20happy%20today
    """
    mood = detect_mood(text)
    songs = songs_db.get(mood, [])
    return {"mood": mood, "recommendations": random.sample(songs, min(5, len(songs)))}


# Original POST route (for API testing tools)
@app.post("/recommend")
def recommend_songs_post(request: MoodRequest):
    mood = detect_mood(request.text)
    songs = songs_db.get(mood, [])
    return {"mood": mood, "recommendations": random.sample(songs, min(5, len(songs)))}


@app.get("/songs")
def list_all_songs():
    return songs_db


@app.get("/songs/{mood}")
def list_songs_by_mood(mood: str):
    songs = songs_db.get(mood)
    if not songs:
        return {"error": "Mood not found"}
    return {mood: songs}
