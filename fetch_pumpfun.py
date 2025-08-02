import requests
from datetime import datetime
from models import SessionLocal, Token
from dotenv import load_dotenv
import os

load_dotenv()
MORALIS_API_KEY = os.getenv("MORALIS_API_KEY")
CREATOR_ADDRESS = "TSLvdd1pWpHVjahSpsvCXUbgwsL3JAcvokwaKt1eokM"

TOKENS_URL = f"https://solana-gateway.moralis.io/account/mainnet/{CREATOR_ADDRESS}/tokens"
HEADERS = {
    "accept": "application/json",
    "X-API-Key": MORALIS_API_KEY
}

def fetch_tokens_and_store():
    db = SessionLocal()

    try:
        res = requests.get(TOKENS_URL, headers=HEADERS, timeout=15)
        res.raise_for_status()
        token_data = res.json()
        tokens = token_data.get("tokens", [])

        if not tokens:
            print("❌ No tokens returned for address.")
            return

        for token in tokens:
            mint = token.get("mint")
            name = token.get("name", mint[:6])
            symbol = token.get("symbol", "PUMP")

            # Fetch price info
            price_url = f"https://solana-gateway.moralis.io/token/mainnet/{mint}/price"
            try:
                price_res = requests.get(price_url, headers=HEADERS, timeout=10)
                price_res.raise_for_status()
                price_data = price_res.json()
                market_cap = price_data.get("marketCap", 0)
            except Exception as e:
                print(f"⚠️ Price fetch failed for {mint}: {e}")
                market_cap = 0

            token = Token(
                name=name,
                symbol=symbol,
                market_cap=market_cap,
                timestamp=datetime.utcnow()
            )
            db.merge(token)

        db.commit()
        print("✅ All tokens fetched and stored.")
    except Exception as e:
        print("❌ Failed to fetch token list:", e)
    finally:
        db.close()
