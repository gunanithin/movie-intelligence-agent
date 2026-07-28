import google.generativeai as genai
import os
import json

def evaluate_movie_match(movie_title: str, movie_overview: str, user_interest: str, similarity_score: float):
    """
    Asks Gemini to evaluate if this movie is a strong match for the user, 
    and to generate a notification message.
    """
    import time
    from google.api_core.exceptions import ResourceExhausted

    model = genai.GenerativeModel("gemini-flash-latest") # Use the stable flash-latest alias which has 1500/day quota
    
    prompt = f"""
    You are a personal AI movie intelligence agent. 
    Your goal is to find things the user would love but might miss.

    User Interest: {user_interest}
    
    Movie Title: {movie_title}
    Overview: {movie_overview}
    Vector Similarity Score: {similarity_score:.2f} (out of 1.0)
    
    Should we notify the user about this movie? 
    Respond in JSON format:
    {{
        "notify": true or false,
        "reason": "Short explanation of why it matches or doesn't match",
        "notification_text": "A personalized message to send as a push notification (max 150 chars)"
    }}
    """
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(response_mime_type="application/json")
            )
            return json.loads(response.text)
        except ResourceExhausted as e:
            if attempt < max_retries - 1:
                print(f"Rate limit hit. Retrying in 60 seconds (Attempt {attempt+1}/{max_retries})...")
                time.sleep(60)
            else:
                print(f"Error in Gemini reasoning (Quota exceeded): {e}")
                return None
        except Exception as e:
            if "429" in str(e):
                if attempt < max_retries - 1:
                    print(f"Rate limit hit. Retrying in 60 seconds (Attempt {attempt+1}/{max_retries})...")
                    time.sleep(60)
                else:
                    print(f"Error in Gemini reasoning (Quota exceeded): {e}")
                    return None
            else:
                print(f"Error in Gemini reasoning: {e}")
                return None
