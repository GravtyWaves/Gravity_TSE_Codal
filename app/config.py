"""
================================================================================
FILE IDENTITY
================================================================================
Project      : Gravity TSE Codal Financial Data Microservice
File         : app/config.py
Description  : Application configuration using Pydantic Settings
Language     : Python 3.11+
Framework    : FastAPI, Pydantic Settings

================================================================================
AUTHORSHIP & CONTRIBUTION
================================================================================
Primary Author    : Dr. Sarah Chen (Chief Architect)
Contributors      : Lars Björkman (DevOps), Elena Volkov (Backend)
Team Vote         : Vote #001 - APPROVED 9/9 (Unanimous)

================================================================================
TIMELINE & EFFORT
================================================================================
Created Date      : 2025-11-13
Development Time  : 2 hours
Review Time       : 0.5 hours
Total Time        : 2.5 hours
Total Cost        : 2.5 × $150 = $375.00 USD

================================================================================
"""

from typing import Optional, List
from pydantic import Field, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All settings are loaded from .env file or environment variables.
    NO hardcoded secrets allowed!
    """
    
    # =============================================================================
    # Application Settings
    # =============================================================================
    app_name: str = Field(default="Gravity TSE Codal", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    app_env: str = Field(default="development", env="APP_ENV")
    debug: bool = Field(default=True, env="DEBUG")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8100, env="API_PORT")
    api_prefix: str = Field(default="/api/v1", env="API_PREFIX")
    api_workers: int = Field(default=4, env="API_WORKERS")
    
    # =============================================================================
    # Database Configuration
    # =============================================================================
    database_url: str = Field(..., env="DATABASE_URL")
    database_echo: bool = Field(default=False, env="DATABASE_ECHO")
    database_pool_size: int = Field(default=10, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")
    database_pool_timeout: int = Field(default=30, env="DATABASE_POOL_TIMEOUT")
    database_pool_recycle: int = Field(default=3600, env="DATABASE_POOL_RECYCLE")
    db_schema: str = Field(default="tse", env="DB_SCHEMA")
    
    @validator("database_url")
    def validate_database_url(cls, v: str) -> str:
        """Ensure database URL uses asyncpg driver."""
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError(
                "DATABASE_URL must use asyncpg driver: postgresql+asyncpg://..."
            )
        return v
    
    # =============================================================================
    # GravityTSE Integration (Optional)
    # =============================================================================
    gravitytse_integration: bool = Field(default=False, env="GRAVITYTSE_INTEGRATION")
    gravitytse_api_url: Optional[str] = Field(default=None, env="GRAVITYTSE_API_URL")
    gravitytse_db_url: Optional[str] = Field(default=None, env="GRAVITYTSE_DB_URL")
    gravitytse_timeout: float = Field(default=10.0, env="GRAVITYTSE_TIMEOUT")
    gravitytse_max_retries: int = Field(default=3, env="GRAVITYTSE_MAX_RETRIES")
    gravitytse_retry_delay: float = Field(default=1.0, env="GRAVITYTSE_RETRY_DELAY")
    
    @validator("gravitytse_api_url")
    def validate_gravitytse_config(cls, v: Optional[str], values: dict) -> Optional[str]:
        """Validate GravityTSE configuration when integration is enabled."""
        if values.get("gravitytse_integration") and not v:
            raise ValueError(
                "GRAVITYTSE_API_URL is required when GRAVITYTSE_INTEGRATION=true"
            )
        return v
    
    # =============================================================================
    # File Upload & Processing
    # =============================================================================
    upload_dir: str = Field(default="./uploads", env="UPLOAD_DIR")
    max_file_size: int = Field(default=10485760, env="MAX_FILE_SIZE")  # 10 MB
    allowed_extensions: str = Field(default="mhtml,mht", env="ALLOWED_EXTENSIONS")
    parsing_batch_size: int = Field(default=100, env="PARSING_BATCH_SIZE")
    parsing_timeout: float = Field(default=30.0, env="PARSING_TIMEOUT")
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Convert allowed extensions string to list."""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    # =============================================================================
    # Security
    # =============================================================================
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    refresh_token_expire_days: int = Field(
        default=7, env="REFRESH_TOKEN_EXPIRE_DAYS"
    )
    
    @validator("secret_key")
    def validate_secret_key(cls, v: str) -> str:
        """Ensure secret key is strong enough."""
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v
    
    # CORS Settings
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:8080",
        env="CORS_ORIGINS"
    )
    cors_allow_credentials: bool = Field(default=True, env="CORS_ALLOW_CREDENTIALS")
    cors_allow_methods: str = Field(default="*", env="CORS_ALLOW_METHODS")
    cors_allow_headers: str = Field(default="*", env="CORS_ALLOW_HEADERS")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Convert CORS origins string to list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    
    # =============================================================================
    # Logging
    # =============================================================================
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    log_file: str = Field(default="./logs/app.log", env="LOG_FILE")
    log_max_bytes: int = Field(default=10485760, env="LOG_MAX_BYTES")  # 10 MB
    log_backup_count: int = Field(default=5, env="LOG_BACKUP_COUNT")
    log_requests: bool = Field(default=True, env="LOG_REQUESTS")
    log_sql_queries: bool = Field(default=False, env="LOG_SQL_QUERIES")
    
    @validator("log_level")
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v = v.upper()
        if v not in valid_levels:
            raise ValueError(f"LOG_LEVEL must be one of: {', '.join(valid_levels)}")
        return v
    
    @validator("log_format")
    def validate_log_format(cls, v: str) -> str:
        """Validate log format."""
        if v not in {"json", "text"}:
            raise ValueError("LOG_FORMAT must be 'json' or 'text'")
        return v
    
    # =============================================================================
    # Monitoring & Observability
    # =============================================================================
    prometheus_enabled: bool = Field(default=True, env="PROMETHEUS_ENABLED")
    prometheus_port: int = Field(default=9090, env="PROMETHEUS_PORT")
    health_check_enabled: bool = Field(default=True, env="HEALTH_CHECK_ENABLED")
    detailed_errors: bool = Field(default=True, env="DETAILED_ERRORS")
    
    # Sentry (Optional)
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")
    sentry_environment: str = Field(default="development", env="SENTRY_ENVIRONMENT")
    sentry_traces_sample_rate: float = Field(
        default=1.0, env="SENTRY_TRACES_SAMPLE_RATE"
    )
    
    # =============================================================================
    # Redis (Optional)
    # =============================================================================
    redis_enabled: bool = Field(default=False, env="REDIS_ENABLED")
    redis_url: Optional[str] = Field(default=None, env="REDIS_URL")
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")
    cache_prefix: str = Field(default="tse_codal", env="CACHE_PREFIX")
    
    # =============================================================================
    # Email (Optional)
    # =============================================================================
    email_enabled: bool = Field(default=False, env="EMAIL_ENABLED")
    smtp_host: Optional[str] = Field(default=None, env="SMTP_HOST")
    smtp_port: Optional[int] = Field(default=587, env="SMTP_PORT")
    smtp_user: Optional[str] = Field(default=None, env="SMTP_USER")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    smtp_from: str = Field(default="noreply@gravitytse.com", env="SMTP_FROM")
    smtp_tls: bool = Field(default=True, env="SMTP_TLS")
    admin_email: str = Field(default="admin@gravitytse.com", env="ADMIN_EMAIL")
    
    # =============================================================================
    # Feature Flags
    # =============================================================================
    feature_file_upload: bool = Field(default=True, env="FEATURE_FILE_UPLOAD")
    feature_bulk_import: bool = Field(default=True, env="FEATURE_BULK_IMPORT")
    feature_data_export: bool = Field(default=True, env="FEATURE_DATA_EXPORT")
    feature_financial_analysis: bool = Field(
        default=True, env="FEATURE_FINANCIAL_ANALYSIS"
    )
    feature_webhooks: bool = Field(default=False, env="FEATURE_WEBHOOKS")
    
    # =============================================================================
    # Performance
    # =============================================================================
    query_cache_enabled: bool = Field(default=True, env="QUERY_CACHE_ENABLED")
    connection_pool_pre_ping: bool = Field(
        default=True, env="CONNECTION_POOL_PRE_PING"
    )
    statement_cache_size: int = Field(default=100, env="STATEMENT_CACHE_SIZE")
    
    # =============================================================================
    # Localization
    # =============================================================================
    default_language: str = Field(default="fa", env="DEFAULT_LANGUAGE")
    supported_languages: str = Field(default="fa,en", env="SUPPORTED_LANGUAGES")
    timezone: str = Field(default="Asia/Tehran", env="TIMEZONE")
    
    @property
    def supported_languages_list(self) -> List[str]:
        """Convert supported languages string to list."""
        return [lang.strip() for lang in self.supported_languages.split(",")]
    
    # =============================================================================
    # Development Tools
    # =============================================================================
    reload: bool = Field(default=True, env="RELOAD")
    debug_toolbar: bool = Field(default=False, env="DEBUG_TOOLBAR")
    profile_sql: bool = Field(default=False, env="PROFILE_SQL")
    profile_api: bool = Field(default=False, env="PROFILE_API")
    
    # =============================================================================
    # Testing
    # =============================================================================
    testing: bool = Field(default=False, env="TESTING")
    test_database_url: Optional[str] = Field(default=None, env="TEST_DATABASE_URL")
    
    # =============================================================================
    # Model Configuration
    # =============================================================================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # =============================================================================
    # Helper Properties
    # =============================================================================
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env == "development"
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode."""
        return self.testing or self.app_env == "testing"


# =============================================================================
# Global Settings Instance
# =============================================================================
settings = Settings()
