from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        extra="ignore",
    )

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    data_dir: str = str(BACKEND_DIR / "data")
    chroma_dir: str = str(BACKEND_DIR / "vector_store")
    embedding_model: str = "all-MiniLM-L6-v2"
    top_k: int = 4
    max_distance_threshold: float = 1.15
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    def resolved_data_dir(self) -> Path:
        p = Path(self.data_dir)
        return p if p.is_absolute() else (BACKEND_DIR / p).resolve()

    def resolved_chroma_dir(self) -> Path:
        p = Path(self.chroma_dir)
        return p if p.is_absolute() else (BACKEND_DIR / p).resolve()

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

settings = Settings()