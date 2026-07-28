import os
import time
import requests
from dotenv import load_dotenv
from db.database import get_supabase_client
from db.pinecone_db import get_pinecone_index
from services.embeddings import generate_embedding

load_dotenv()

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = "https://api.themoviedb.org/3"

def fetch_upcoming_movies():
    """
    Fetches upcoming movies from TMDB API.
    """
    if not TMDB_API_KEY:
        print("Error: TMDB_API_KEY not configured")
        return []

    url = f"{TMDB_BASE_URL}/movie/upcoming?language=en-US&page=1&api_key={TMDB_API_KEY}"
    
    try:
        headers = {
            "accept": "application/json",
            "User-Agent": "MovieIntelligenceAgent/1.0"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get("results", [])
    except Exception as e:
        print(f"Error fetching from TMDB: {e}")
        return []

def get_movie_details(movie_id: int):
    """
    Fetches deeper details for a movie (genres, keywords).
    """
    url = f"{TMDB_BASE_URL}/movie/{movie_id}?append_to_response=keywords&api_key={TMDB_API_KEY}"
    try:
        headers = {
            "accept": "application/json",
            "User-Agent": "MovieIntelligenceAgent/1.0"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching movie {movie_id} details: {e}")
        return None

def run_ingestion_pipeline():
    """
    Fetches movies, gets details, generates embeddings, and saves to Pinecone (vectors) and Supabase (metadata).
    """
    print("Starting TMDB Ingestion Pipeline...")
    movies = fetch_upcoming_movies()
    supabase = get_supabase_client()
    pinecone_index = get_pinecone_index()
    
    added_count = 0
    for movie in movies:
        movie_id = movie["id"]
        
        # Check if movie already exists in DB
        existing = supabase.table("movies").select("id").eq("id", movie_id).execute()
        if existing.data and len(existing.data) > 0:
            continue # Already ingested
            
        details = get_movie_details(movie_id)
        if not details:
            continue
            
        time.sleep(0.3) # Avoid TMDB rate limit connection resets
            
        # Extract genres and keywords
        genres = [g["name"] for g in details.get("genres", [])]
        keywords = [k["name"] for k in details.get("keywords", {}).get("keywords", [])]
        
        title = details.get("title", "")
        overview = details.get("overview", "")
        release_date = details.get("release_date")
        
        # Construct text for embedding
        text_to_embed = f"Title: {title}. Genres: {', '.join(genres)}. Keywords: {', '.join(keywords)}. Overview: {overview}"
        embedding = generate_embedding(text_to_embed)
        
        if not embedding:
            continue
            
        # Save Metadata to Supabase
        try:
            supabase.table("movies").insert({
                "id": movie_id,
                "title": title,
                "overview": overview,
                "release_date": release_date if release_date else None,
                "genres": genres,
                "keywords": keywords
            }).execute()
            
            # Save Vector to Pinecone
            pinecone_index.upsert(
                vectors=[
                    {
                        "id": f"movie_{movie_id}",
                        "values": embedding,
                        "metadata": {
                            "type": "movie",
                            "movie_id": movie_id,
                            "title": title
                        }
                    }
                ]
            )
            
            added_count += 1
            print(f"Ingested: {title}")
        except Exception as e:
            print(f"Error saving movie {movie_id} to DB/Pinecone: {e}")
            
    print(f"Ingestion Pipeline complete. Added {added_count} new movies.")
    return added_count
