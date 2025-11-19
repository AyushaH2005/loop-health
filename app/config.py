import os
from pydantic import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    TTS_API_KEY: str = os.getenv("TTS_API_KEY", "")  # e.g., ElevenLabs
    STT_API_KEY: str = os.getenv("STT_API_KEY", "")  # optional
    VECTOR_INDEX_PATH: str = os.getenv("VECTOR_INDEX_PATH", "data/faiss.index")
    METADATA_DB_PATH: str = os.getenv("METADATA_DB_PATH", "data/metadata.db")
    HOSPITAL_CSV_PATH: str = os.getenv("HOSPITAL_CSV_PATH", "data/hospitals.csv")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    TOP_K: int = int(os.getenv("TOP_K", "5"))
    ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "*")
    class Config:
        env_file = ".env"

settings = Settings()
