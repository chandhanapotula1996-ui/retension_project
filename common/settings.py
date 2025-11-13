# settings.py
from pydantic_settings import BaseSettings
from functools import lru_cache
from azure.appconfiguration.provider import load


class Settings(BaseSettings):
    app_environment_name: str = "dev"
    app_config_connectionstring: str = ""
    app_insights_connectionstring: str = ""
    log_level: str = ""
    log_directory: str = ""

    class Config:
        env_file = ".env"  # Automatically load from .env file

    def load_from_app_config(self):
        """If App Configuration connection string exists, load settings from Azure"""
        if self.app_config_connectionstring:
            config = load(connection_string=self.app_config_connectionstring)
            self.app_environment_name = config.get("App:Environment")
            self.app_insights_connectionstring = config.get("AppInsights:ConnectionString")
        return self


@lru_cache()
def get_settings() -> Settings:
    """Cached configuration loader"""
    settings = Settings()
    return settings.load_from_app_config()
