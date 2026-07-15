"""
Centralized application configuration.

All environment-dependent values are read once here so the rest of the
codebase never touches os.environ directly. This keeps configuration
testable and makes it trivial to see the full surface area of what can be
tuned via environment variables.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- App ---
    APP_NAME: str = "Personalized Learning Path Generator"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "change-this-to-a-long-random-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ALGORITHM: str = "HS256"

    # --- Database ---
    DATABASE_URL: str = "sqlite:///./learning_path.db"

    # --- LLM ---
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    # --- Vector store ---
    VECTOR_STORE_BACKEND: str = "local"  # "local" | "pinecone"
    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "learning-path-generator"
    PINECONE_ENVIRONMENT: str = "us-east-1"

    @property
    def llm_enabled(self) -> bool:
        return bool(self.OPENAI_API_KEY)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
