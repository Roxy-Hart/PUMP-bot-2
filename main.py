import os
from dotenv import load_dotenv

# ✅ Load environment variables from .env if needed
load_dotenv(dotenv_path=r"C:\Users\parad\Downloads\pumpai\data\.env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fetch_pumpfun import fetch_tokens_and_store
from query_logic import answer_question
import uvicorn

app = FastAPI()

# ✅ Enable CORS for frontend access (Web / Mobile etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def root():
    return {"message": "Pump.fun backend is live using Ollama!"}

@app.get("/query")
def ask(q: str):
    try:
        # ✅ Refresh data from Pump.fun
        fetch_tokens_and_store()

        # ✅ Get answer from Ollama model
        result = answer_question(q)

        return {"response": result}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": f"{str(e)}"}

if __name__ == "__main__":
    uvicorn.run("main:app", port=8000, reload=True)
