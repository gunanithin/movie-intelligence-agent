from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from db.database import get_supabase_client
from services.ingestion import run_ingestion_pipeline
from services.recommendation import find_movie_matches_for_user
from services.gemini_reasoning import evaluate_movie_match
from services.notifications import send_push_notification

# Load environment variables
load_dotenv()

app = FastAPI(title="Personal AI Movie Intelligence Agent")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TokenRequest(BaseModel):
    user_id: str
    fcm_token: str

@app.post("/api/register-token")
def register_token(req: TokenRequest):
    """
    Registers a user's FCM token to their Supabase profile.
    """
    supabase = get_supabase_client()
    try:
        # We need to make sure the user profile exists first.
        # So we do an upsert or just an update.
        # It's safer to upsert just in case the profile wasn't created yet.
        supabase.table("users").upsert({
            "id": req.user_id,
            "fcm_token": req.fcm_token
        }).execute()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class InterestInput(BaseModel):
    user_id: str
    interest_text: str

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Movie Intelligence Agent API is running"}

@app.post("/api/interests")
def add_interest(interest: InterestInput):
    """
    Endpoint to add a new interest for a user.
    """
    supabase = get_supabase_client()
    try:
        # Upsert user to satisfy foreign key constraint
        supabase.table("users").upsert({
            "id": interest.user_id,
            "email": f"user_{interest.user_id}@example.com" # Dummy email for MVP
        }).execute()
        
        supabase.table("user_interests").insert({
            "user_id": interest.user_id,
            "interest_text": interest.interest_text
        }).execute()
        return {"status": "success", "message": "Interest added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def background_discovery_job(user_id: str):
    """
    Runs the full intelligence pipeline: ingest -> match -> reason -> notify
    """
    # 1. Ingest new movies from TMDB
    run_ingestion_pipeline()
    
    # 2. Find matches for the user
    matches = find_movie_matches_for_user(user_id, match_threshold=0.6, limit=3)
    
    if not matches:
        print(f"No movies found above the similarity threshold for user {user_id}. Try a different interest!")
        return

    # 3. Use Gemini to reason about top matches
    for match in matches:
        evaluation = evaluate_movie_match(
            movie_title=match["title"],
            movie_overview=match["overview"],
            user_interest=match["matched_interest"],
            similarity_score=match["similarity"]
        )
        
        # 4. If Gemini approves, send notification
        if evaluation and evaluation.get("notify"):
            send_push_notification(
                user_id=user_id,
                title=f"🎬 New Discovery: {match['title']}",
                body=evaluation.get("notification_text", "We found a movie you might love!")
            )

@app.post("/api/trigger-discovery")
def trigger_discovery(user_id: str, background_tasks: BackgroundTasks):
    """
    Endpoint to manually trigger the full discovery and notification pipeline for a user.
    """
    background_tasks.add_task(background_discovery_job, user_id)
    return {"status": "success", "message": "Discovery job started in background"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
