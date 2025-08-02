from models import SessionLocal, Token
from datetime import datetime, timedelta
import requests

print("✅ Ollama mode activated (OpenAI removed)")

def answer_question(query: str) -> str:
    db = SessionLocal()
    now = datetime.utcnow()
    past_hour = now - timedelta(hours=1)

    count = db.query(Token).filter(
        Token.market_cap >= 100_000,
        Token.timestamp >= past_hour
    ).count()
    db.close()

    prompt = f"""
You are a crypto analyst bot that answers questions using Pump.fun token launch data.

Live token data shows:
- {count} tokens reached market cap ≥ $100,000 in the past hour

User question: "{query}"

Answer clearly and numerically if possible.
"""

    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "gemma3:1b",  # Change to your Ollama model, e.g. "mistral", "llama2"
                "messages": [
                    { "role": "user", "content": prompt }
                ],
                "stream": False
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json()["message"]["content"]
    except Exception as e:
        print(f"❌ Ollama request failed: {e}")
        return "Error: Could not get response from local model."
