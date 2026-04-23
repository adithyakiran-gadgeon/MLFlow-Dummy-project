"""
Configuration and constants for the GenAI Summarizer.
Defines defaults, paths, and summarization parameters.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

# Create directories if they don't exist
for directory in [DATA_DIR, MODELS_DIR, OUTPUTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# MLflow Configuration
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MLFLOW_EXPERIMENT_NAME = os.getenv("MLFLOW_EXPERIMENT_NAME", "GenAI-Summarizer")
MLFLOW_BACKEND_STORE = os.getenv("MLFLOW_BACKEND_STORE", str(PROJECT_ROOT / "mlruns"))

# LLM Provider Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")  # 'ollama' or 'groq'

# Groq Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")

# Ollama Configuration (fallback)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Default Parameters
DEFAULT_TEMPERATURE = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
DEFAULT_TOP_P = float(os.getenv("DEFAULT_TOP_P", "0.9"))
DEFAULT_MAX_TOKENS = int(os.getenv("DEFAULT_MAX_TOKENS", "1024"))
DEFAULT_NUM_ITERATIONS = int(os.getenv("DEFAULT_NUM_ITERATIONS", "1"))
DEFAULT_STYLE = os.getenv("DEFAULT_STYLE", "concise")

# Summarization Style Options
SUMMARY_STYLES = {
    "concise": "Provide a concise summary in 1-2 sentences",
    "detailed": "Provide a detailed summary with key points and details",
    "bullet_points": "Provide a summary as bullet points highlighting main ideas",
    "executive_summary": "Provide an executive summary suitable for decision makers",
}

# System Prompt Templates (for Summarizer)
SYSTEM_PROMPTS = {
    "summarizer": """You are an expert summarizer. Your task is to create clear, accurate, and concise summaries.
- Focus on the main ideas and key points
- Remove redundancy and unnecessary details
- Maintain factual accuracy
- Use clear and professional language""",
    
    "refiner": """You are an expert at refining and improving summaries.
- Review the provided summary and the original text
- Identify areas for improvement
- Enhance clarity, conciseness, and accuracy
- Maintain all critical information""",
}

# Streamlit UI Configuration
STREAMLIT_PAGE_CONFIG = {
    "page_title": "GenAI Summarizer",
    "page_icon": "🤖",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}
