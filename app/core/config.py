import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Load environment variables dari file .env
load_dotenv()

# ==========================
# SECTION: SERVER CONFIG
# ==========================
@dataclass
class ServerConfig:
    host: str
    port: int
    debug: bool

    def __post_init__(self):
        if not self.host:
            raise ValueError("SERVER_HOST is required")

# ==========================
# SECTION: DATABASE CONFIG
# ==========================
@dataclass
class DatabaseConfig:
    url: str
    min_size: int
    max_size: int
    command_timeout: int
    enable_migrations: bool = True

    def __post_init__(self):
        if not self.url:
            raise ValueError("DATABASE_URL is required")


# ==========================
# SECTION: APP CONFIG
# ==========================
@dataclass
class AppConfig:
    server: ServerConfig
    database: DatabaseConfig


def create_app_config() -> AppConfig:
    """Create application configuration from environment variables."""

    # Database config
    database = DatabaseConfig(
        url=os.getenv("DATABASE_URL", ""),
        min_size=int(os.getenv("DATABASE_MIN_SIZE", "2")),
        max_size=int(os.getenv("DATABASE_MAX_SIZE", "10")),
        command_timeout=int(os.getenv("DATABASE_COMMAND_TIMEOUT", "60")),
        enable_migrations=os.getenv("ENABLE_MIGRATIONS", "True").lower() == "true"
    )

    # Server config
    server = ServerConfig(
        host=os.getenv("SERVER_HOST", "localhost"),
        port=int(os.getenv("SERVER_PORT", "8000")),
        debug=os.getenv("SERVER_DEBUG", "True").lower() == "true"
    )

    # Build main AppConfig
    return AppConfig(
        server=server,
        database=database
    )


# Global config instance - lazy loaded to avoid validation errors at import time
_app_config = None

def get_app_config() -> AppConfig:
    """Get application config (lazy loaded)"""
    global _app_config
    if _app_config is None:
        _app_config = create_app_config()
    return _app_config

# For backward compatibility
app_config = None
try:
    app_config = create_app_config()
except ValueError:
    pass  # Will be initialized lazily when needed