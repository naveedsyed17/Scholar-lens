"""
Central configuration for the backend. All values are loaded from
environment variables (see .env.example at the project root).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+psycopg://scholarlens:scholarlens@localhost:5432/scholarlens"

    # LLM (Groq - fast inference, generous free tier)
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # Embeddings (local, free)
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384  # all-MiniLM-L6-v2 output size

    # Uploads
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_MB: int = 25

    # Chunking
    CHUNK_SIZE_CHARS: int = 1500
    CHUNK_OVERLAP_CHARS: int = 200

    # Retrieval
    TOP_K_CHUNKS: int = 6


settings = Settings()
