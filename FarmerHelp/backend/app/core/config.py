"""
Configuration settings for KrishiMitra AI.
Loads settings from environment variables with sensible defaults.
"""

import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    PROJECT_NAME: str = "KrishiMitra AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"

    # LLM Settings
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")  # options: bionic, gemini, openai, ollama, rule_engine
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "http://localhost:1234/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "qwen/qwen3.5-9b")
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))
    LLM_TIMEOUT_S: float = float(os.getenv("LLM_TIMEOUT_S", "240.0"))
    LLM_MAX_RETRIES: int = int(os.getenv("LLM_MAX_RETRIES", "1"))
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:3b-instruct-q5_K_M")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_TIMEOUT: float = float(os.getenv("OLLAMA_TIMEOUT", "240.0"))
    OLLAMA_CONNECT_TIMEOUT: float = float(os.getenv("OLLAMA_CONNECT_TIMEOUT", "10.0"))
    OLLAMA_MAX_RETRIES: int = int(os.getenv("OLLAMA_MAX_RETRIES", "1"))
    OLLAMA_STREAM: bool = os.getenv("OLLAMA_STREAM", "true").lower() in ("true", "1", "yes")
    OLLAMA_NUM_CTX: int = int(os.getenv("OLLAMA_NUM_CTX", "8192"))

    # ---------------------------------------------------------------
    # RAG + LLM Reset Configuration
    # Set RAG_LLM_MODE=true to bypass Random Forest / AgriculturalEngine.
    # Set RAG_LLM_MODE=false (default) to keep the legacy RF pipeline active.
    # Rollback: flip this back to false and restart uvicorn — no code change needed.
    # ---------------------------------------------------------------
    RAG_LLM_MODE: bool = os.getenv("RAG_LLM_MODE", "false").lower() in ("true", "1", "yes")

    # Retrieval settings (used when RAG_LLM_MODE=true)
    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "6"))
    RAG_HYBRID_ALPHA: float = float(os.getenv("RAG_HYBRID_ALPHA", "0.5"))  # 0 = pure BM25, 1 = pure TF-IDF cosine
    RAG_RERANK_ENABLED: bool = os.getenv("RAG_RERANK_ENABLED", "false").lower() in ("true", "1", "yes")

    # Embedding / knowledge base path
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "tfidf")  # "tfidf" uses local TF-IDF; future: sentence-transformers
    KNOWLEDGE_BASE_DIR: str = os.getenv(
        "KNOWLEDGE_BASE_DIR",
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "knowledge_base", "rag_documents")
    )

    # Weather API Settings
    WEATHER_API_KEY: str = os.getenv("WEATHER_API_KEY", "")

    # Database & Storage
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./krishimitra.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "krishimitra-secure-farming-key-2026")
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DATABASE: str = os.getenv("MONGODB_DATABASE", "krishimitra")

    # CORS
    CORS_ORIGINS: list = ["*"]


settings = Settings()
