from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # AI
    GEMINI_API_KEY: str
    GEMINI_MODEL: str = "gemini-1.5-flash"
    GEMINI_MAX_TOKENS: int = 8192
    GEMINI_TEMPERATURE: float = 0.7
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL_SECONDS: int = 3600
    
    # App
    APP_NAME: str = "KAN-PRISM"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    SECRET_KEY: str
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    
    # Execution
    MAX_AGENTS_PER_RUN: int = 40
    MIN_AGENTS_PER_RUN: int = 15
    DEBATE_ROUNDS: int = 3
    CRITIC_ITERATIONS: int = 2
    AGENT_TIMEOUT_SECONDS: int = 30
    RUN_TIMEOUT_SECONDS: int = 300
    
    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    RATE_LIMIT_PER_DAY: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
