from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    db_user: str
    db_password: str
    db_host: str
    db_port: int
    db_name: str

    jwt_secret_key: str
    jwt_refresh_secret_key:str
    jwt_algorithm: str
    jwt_expiration_minutes: int
    jwt_refresh_secret_key_expiration_days:int

    app_name: str
    debug: bool

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create a single settings instance
settings = Settings()
