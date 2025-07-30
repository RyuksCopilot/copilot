from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
llm_model = "gemini-2.5-flash-lite"  # Default model for LLMs