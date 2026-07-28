import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure the Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("WARNING: GEMINI_API_KEY not found in environment")

# We use the recommended embedding model for text
EMBEDDING_MODEL = "models/gemini-embedding-2"

def generate_embedding(text: str) -> list[float]:
    """
    Generates a 768-dimensional vector embedding for the given text using Gemini.
    """
    try:
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=text,
            task_type="retrieval_document",
            output_dimensionality=768
        )
        return result['embedding']
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return []

def generate_query_embedding(query_text: str) -> list[float]:
    """
    Generates a vector embedding for a search query.
    """
    try:
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=query_text,
            task_type="retrieval_query",
            output_dimensionality=768
        )
        return result['embedding']
    except Exception as e:
        print(f"Error generating query embedding: {e}")
        return []
