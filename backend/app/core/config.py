from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import (
    BaseModel,
    Field,
    PositiveInt,
    PostgresDsn,
    RedisDsn,
    SecretStr,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"
MAX_PORT_NUMBER = 65535

Port = Annotated[int, Field(gt=0, le=MAX_PORT_NUMBER)]
RedisDatabase = Annotated[int, Field(ge=0, lt=16)]


class Environment(StrEnum):
    DEV = "development"
    TEST = "testing"
    PROD = "production"


class JWTSettings(BaseModel):
    secret_key: SecretStr
    algorithm: str
    access_token_expire_minutes: PositiveInt
    refresh_token_expire_days: PositiveInt


class DatabaseSettings(BaseModel):
    host: str
    port: Port
    name: str
    username: str
    password: SecretStr

    @property
    def url(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            host=self.host,
            port=self.port,
            path=self.name,
            username=self.username,
            password=self.password.get_secret_value()
        )


class RedisSettings(BaseModel):
    host: str
    port: Port
    db: RedisDatabase
    username: str | None = None
    password: SecretStr | None = None
    ssl: bool

    @property
    def url(self) -> RedisDsn:
        return RedisDsn.build(
            scheme="rediss" if self.ssl else "redis",
            host=self.host,
            port=self.port,
            path=str(self.db),
            username=self.username,
            password=(
                self.password.get_secret_value()
                if self.password is not None
                else None
            )
        )


class Settings(BaseSettings):
    env: Environment
    jwt: JWTSettings
    db: DatabaseSettings
    redis: RedisSettings

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        case_sensitive=False,
        env_nested_delimiter="__"
    )


settings = Settings()
