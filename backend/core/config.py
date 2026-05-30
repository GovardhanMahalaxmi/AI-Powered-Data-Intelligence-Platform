from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    APP_ENV: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: str = "INFO"

    # LLM
    LLM_PROVIDER: Literal["oci", "openai", "anthropic"] = "oci"
    OCI_COMPARTMENT_ID: str = ""
    OCI_GENAI_ENDPOINT: str = "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com"
    OCI_MODEL_ID: str = "cohere.command-r-plus"
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Oracle ADW
    ORACLE_ADW_DSN: str = "localhost:1521/FREEPDB1"
    ORACLE_ADW_USER: str = "admin"
    ORACLE_ADW_PASSWORD: str = ""
    ORACLE_WALLET_DIR: str = "/opt/oracle/wallet"

    # dbt
    DBT_PROJECT_DIR: str = "./dbt"
    DBT_TARGET: str = "dev"

    # Query safety
    MAX_SQL_ROWS: int = 500
    QUERY_TIMEOUT_SECONDS: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
