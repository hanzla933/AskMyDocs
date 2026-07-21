"""App settings, loaded from environment variables / .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    gemini_api_key: str
    embedding_model: str = "models/gemini-embedding-001"
    llm_model: str = "gemini-flash-lite-latest"

    chunk_size: int = 500
    chunk_overlap: int = 50

    top_k: int = 5

    upload_dir: str = "./data/uploads"
    chroma_persist_dir: str = "./data/chroma"

    allowed_origins: str = "http://localhost:5500,http://127.0.0.1:5500,http://localhost:3000"

    @property
    def allowed_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",")]


settings = Settings()
