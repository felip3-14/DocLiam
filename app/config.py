from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    database_url: str = "sqlite:///data/app.db"
    redis_url: str = "redis://localhost:6379/0"
    
    # Twilio (optional)
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_from_sms: Optional[str] = None
    twilio_from_whatsapp: Optional[str] = None
    
    # OpenAI (optional)
    openai_api_key: Optional[str] = None
    
    # Reminder settings
    reminder_default_minutes_before: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
