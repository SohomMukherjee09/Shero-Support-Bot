import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).resolve().parents[4] / ".env")

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_embeddings(chunks):
    embeddings = []

    for chunk in chunks:
        result = client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk["text"]
        )
        embeddings.append(result.embeddings[0].values)

    return embeddings