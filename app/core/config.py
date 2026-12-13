from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.ai.prompts import PromptVersion


class Settings(BaseSettings):
    app_name: str = "Enterprise AI Operations Platform"
    database_url: str

    openai_api_key: str
    openai_model: str = "gpt-6-astra"
    openai_timeout_seconds: float = Field(default=60.0, gt=0, allow_inf_nan=False)
    assistant_prompt_version: PromptVersion = "v1"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    @property
    def checkpoint_database_url(self) -> str:
        return self.database_url.replace(
        "postgresql+psycopg://",
        "postgresql://",
        1,
    )


settings = Settings() # pyright: ignore[reportCallIssue]
