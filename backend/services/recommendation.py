from db.database import get_supabase_client
from db.pinecone_db import get_pinecone_index
from services.embeddings import generate_query_embedding

def find_movie_matches_for_user(user_id: str, match_threshold: float = 0.7, limit: int = 5):
    """
    Finds movie matches for a user based on their stored interests by querying Pinecone.
    """
    supabase = get_supabase_client()
    pinecone_index = get_pinecone_index()
    
    # 1. Fetch user interests (We need the text to embed, or if we stored vector in Pinecone)
    # Since we are using Pinecone, we store user interest vectors in Pinecone with metadata `type: 'interest'`
    # Let's assume we can also just fetch the raw text from Supabase and generate the embedding on the fly
    # or fetch the vector from Pinecone. For simplicity and freshness, let's fetch raw text from Supabase,
    # embed it, and query Pinecone for movies.
    
    interests_response = supabase.table("user_interests").select("interest_text").eq("user_id", user_id).execute()
    interests = interests_response.data
    
    if not interests:
        print(f"No interests found for user {user_id}")
        return []

    all_matches = {}
    
    for interest in interests:
        interest_text = interest["interest_text"]
        
        # 2. Generate embedding for the interest
        query_embedding = generate_query_embedding(interest_text)
        if not query_embedding:
            continue
            
        # 3. Query Pinecone for movies
        query_result = pinecone_index.query(
            vector=query_embedding,
            top_k=limit,
            include_metadata=True,
            filter={
                "type": "movie"
            }
        )
        print(f"Pinecone returned {len(query_result.matches)} potential matches.")
        
        
        # 4. Process matches
        for match in query_result.matches:
            if match.score > match_threshold:
                movie_id = int(match.metadata["movie_id"])
                
                # Fetch full movie details from Supabase
                movie_response = supabase.table("movies").select("*").eq("id", movie_id).execute()
                if movie_response.data:
                    movie_data = movie_response.data[0]
                    movie_data["similarity"] = match.score
                    
                    if movie_id not in all_matches or match.score > all_matches[movie_id]["similarity"]:
                        movie_data["matched_interest"] = interest_text
                        all_matches[movie_id] = movie_data
                    
    # Sort combined matches by similarity
    sorted_matches = sorted(list(all_matches.values()), key=lambda x: x["similarity"], reverse=True)
    print(f"Total valid matches above threshold ({match_threshold}): {len(sorted_matches)}")
    return sorted_matches[:limit]
