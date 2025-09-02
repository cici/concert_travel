"""Configuration settings for the concert travel application."""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings."""
    
    # OpenAI Configuration
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    
    # Ticketmaster Configuration
    ticketmaster_api_key: str = Field(..., env="TICKETMASTER_API_KEY")
    
    # Temporal Configuration
    temporal_server_url: str = Field("localhost:7233", env="TEMPORAL_SERVER_URL")
    temporal_namespace: str = Field("default", env="TEMPORAL_NAMESPACE")
    temporal_task_queue: str = Field("concert-travel", env="TEMPORAL_TASK_QUEUE")
    
    # Application Configuration
    debug: bool = Field(False, env="DEBUG")
    log_level: str = Field("INFO", env="LOG_LEVEL")
    
    # MCP Configuration
    mcp_server_timeout: int = Field(30, env="MCP_SERVER_TIMEOUT")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

# Set OpenAI API key for agents
import os
if hasattr(settings, 'openai_api_key') and settings.openai_api_key:
    os.environ['OPENAI_API_KEY'] = settings.openai_api_key