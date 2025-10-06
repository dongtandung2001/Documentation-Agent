"""Configuration management for API Gateway"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    """Application settings"""

    # Application
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")

    # Security
    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    JWT_EXPIRATION_MINUTES: int = Field(default=60, env="JWT_EXPIRATION_MINUTES")

    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000"],
        env="CORS_ORIGINS"
    )

    # Redis (for rate limiting and caching)
    REDIS_HOST: str = Field(default="localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(default=6379, env="REDIS_PORT")
    REDIS_DB: int = Field(default=0, env="REDIS_DB")
    REDIS_PASSWORD: str = Field(default=None, env="REDIS_PASSWORD")

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    RATE_LIMIT_BURST: int = Field(default=10, env="RATE_LIMIT_BURST")

    # gRPC Service Endpoints
    CODEBASE_ANALYSIS_GRPC_HOST: str = Field(
        default="localhost",
        env="CODEBASE_ANALYSIS_GRPC_HOST"
    )
    CODEBASE_ANALYSIS_GRPC_PORT: int = Field(
        default=50051,
        env="CODEBASE_ANALYSIS_GRPC_PORT"
    )

    DOCUMENT_GENERATION_GRPC_HOST: str = Field(
        default="localhost",
        env="DOCUMENT_GENERATION_GRPC_HOST"
    )
    DOCUMENT_GENERATION_GRPC_PORT: int = Field(
        default=50052,
        env="DOCUMENT_GENERATION_GRPC_PORT"
    )

    DATABASE_SERVICE_GRPC_HOST: str = Field(
        default="localhost",
        env="DATABASE_SERVICE_GRPC_HOST"
    )
    DATABASE_SERVICE_GRPC_PORT: int = Field(
        default=50053,
        env="DATABASE_SERVICE_GRPC_PORT"
    )

    AGENTIC_CORE_GRPC_HOST: str = Field(
        default="localhost",
        env="AGENTIC_CORE_GRPC_HOST"
    )
    AGENTIC_CORE_GRPC_PORT: int = Field(
        default=50054,
        env="AGENTIC_CORE_GRPC_PORT"
    )

    # Circuit Breaker
    CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = Field(
        default=5,
        env="CIRCUIT_BREAKER_FAILURE_THRESHOLD"
    )
    CIRCUIT_BREAKER_RECOVERY_TIMEOUT: int = Field(
        default=60,
        env="CIRCUIT_BREAKER_RECOVERY_TIMEOUT"
    )
    CIRCUIT_BREAKER_EXPECTED_EXCEPTION: tuple = (Exception,)

    # Health Check
    HEALTH_CHECK_INTERVAL: int = Field(default=30, env="HEALTH_CHECK_INTERVAL")

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
