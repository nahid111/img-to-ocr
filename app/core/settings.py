"""Application settings using Pydantic settings."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore',
    )

    # Server Configuration
    host: str = Field(default='0.0.0.0', description='Server host')
    port: int = Field(default=8080, description='Server port')
    debug: bool = Field(default=True, description='Debug mode')

    # Application Configuration
    app_name: str = Field(
        default='OCR Image Text Extraction API', description='Application name'
    )
    app_description: str = Field(
        default='Extract text from JPG images using Google Cloud Vision API',
        description='Application description',
    )
    app_version: str = Field(default='1.0.0', description='Application version')

    # API Configuration
    docs_url: str = Field(default='/docs', description='OpenAPI docs URL')
    redoc_url: str = Field(default='/redoc', description='ReDoc URL')
    openapi_url: str = Field(
        default='/openapi.json', description='OpenAPI JSON URL'
    )

    # File Upload Configuration
    max_file_size_mb: int = Field(
        default=10, description='Maximum file size in MB'
    )
    allowed_mime_types: list[str] = Field(
        default=['image/jpeg'], description='Allowed MIME types for uploads'
    )
    allowed_extensions: list[str] = Field(
        default=['.jpg', '.jpeg'], description='Allowed file extensions'
    )

    # Google Cloud Configuration
    google_application_credentials: str | None = Field(
        default=None,
        description='Path to Google Cloud service account key file',
    )
    google_cloud_project: str | None = Field(
        default=None, description='Google Cloud project ID'
    )

    # Logging Configuration
    log_level: Literal['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'] = Field(
        default='INFO', description='Logging level'
    )
    log_format: str = Field(
        default='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        description='Log format string',
    )

    # Health Check Configuration
    health_check_timeout: int = Field(
        default=30, description='Health check timeout in seconds'
    )

    # Performance Configuration
    request_timeout: int = Field(
        default=20, description='Request timeout in seconds'
    )
    worker_timeout: int = Field(
        default=300, description='Worker timeout in seconds'
    )
    max_workers: int | None = Field(
        default=None, description='Maximum number of workers'
    )
    rate_limit: str = Field(
        default='20/minute', description='Rate limit for API requests'
    )

    @property
    def max_file_size_bytes(self) -> int:
        """Get maximum file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024

    @property
    def server_url(self) -> str:
        """Get the full server URL."""
        return f'http://{self.host}:{self.port}'

    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.debug or self.log_level == 'DEBUG'

    def is_production(self) -> bool:
        """Check if running in production mode."""
        return not self.is_development()


settings = Settings()
