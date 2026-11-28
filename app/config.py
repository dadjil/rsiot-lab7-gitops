from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from os import getenv
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    redis_url: str = getenv("REDIS_URL")
    stu_id: str = getenv("STU_ID")
    stu_variant: str = getenv("STU_VARIANT")
    temp_threshold: float = getenv("TEMP_THRESHOLD")
    port: int = getenv("PORT")
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )
    
    @property
    def key_prefix(self) -> str:
        return f"stu:{self.stu_id}:v{self.stu_variant}"

    @property
    def readings_key(self) -> str:
        return f"{self.key_prefix}:readings"

    @property
    def alerts_key(self) -> str:
        return f"{self.key_prefix}:alerts"


@lru_cache
def get_settings() -> Settings:
    return Settings()
