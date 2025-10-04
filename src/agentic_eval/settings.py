# src/agentic_eval/settings.py
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    provider: str = Field("local", alias="PROVIDER")
    output_dir: str = Field("outputs", alias="AGENTIC_EVAL_OUTDIR")

    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4o-mini", alias="OPENAI_MODEL")
    hf_model: str = Field("sshleifer/tiny-gpt2", alias="HF_MODEL")

    class Config:
        extra = "allow"
        env_file = ".env"
