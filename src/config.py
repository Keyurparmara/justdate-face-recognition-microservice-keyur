import os
from typing import Optional

from dotenv import load_dotenv
from pydantic import PostgresDsn, field_validator
from pydantic_settings import BaseSettings

load_dotenv(override=True)


class Settings(BaseSettings):
    """
    A settings class for the project defining all the necessary parameters within the
    app through an object.
    """

    APP_NAME: str = os.getenv("APP_NAME")
    APP_VERSION: str = os.getenv("APP_VERSION")
    APP_PORT: str = os.getenv("APP_PORT")
    DOCKER_PORT: str = os.getenv("DOCKER_PORT")

    DATABASE_USER: Optional[str] = os.getenv("DATABASE_USER")
    DATABASE_PASSWORD: Optional[str] = os.getenv("DATABASE_PASSWORD")
    DATABASE_HOST: Optional[str] = os.getenv("DATABASE_HOST")
    DATABASE_PORT: Optional[int] = os.getenv("DATABASE_PORT")
    DATABASE_NAME: Optional[str] = os.getenv("DATABASE_NAME")

    DATABASE_URL: Optional[PostgresDsn] = os.getenv("DATABASE_URL")

    API_KEY: Optional[str] = os.getenv("API_KEY")

    @field_validator("DATABASE_URL")
    def assemble_db_url(cls, v, values) -> str:
        """
        Create a Database URL from the settings provided in the .env file.
        """
        if isinstance(v, str):
            return v
        try:
            return str(
                PostgresDsn.build(
                    scheme="postgresql+asyncpg",
                    username=values.data.get("DATABASE_USER"),
                    password=values.data.get("DATABASE_PASSWORD"),
                    host=values.data.get("DATABASE_HOST"),
                    port=values.data.get("DATABASE_PORT"),
                    path=f"{values.data.get('DATABASE_NAME')}",
                )
            )
        except Exception:
            raise ValueError("Neither DATABASE_URL nor DATABASE_* environment variables set!")


settings = Settings()
