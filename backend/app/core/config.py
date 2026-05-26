from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Ollive AI"
    debug: bool = False
    environment: str = "development"
    log_level: str = "INFO"

    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "openai/gpt-4o"
    llm_provider: str = "openrouter"
    max_tokens: int = 1024
    http_timeout: int = 5
    database_url: str = "postgresql://postgres:postgres@localhost:5432/ollive"
    ingestion_url: str = "http://localhost:8000/logs"

    class Config:
        env_file = ".env"


settings = Settings()
