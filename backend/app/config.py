"""Application configuration.

Everything that can change between environments (credentials, clinic contact
details, limits) lives here and is read from environment variables, so nothing
needs to be hardcoded in prompts, templates or the frontend.
"""
from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(REPO_ROOT / "backend" / ".env"), extra="ignore")

    # --- AI ---------------------------------------------------------------
    # AI_MODE: "auto" uses Claude when credentials work, "claude" forces Claude,
    # "offline" uses the built-in knowledge-base responder (no network calls).
    ai_mode: str = "auto"
    anthropic_model: str = "claude-opus-5-5"
    anthropic_effort: str = "low"
    anthropic_timeout_seconds: float = 45.0

    # --- Storage ----------------------------------------------------------
    mongodb_uri: str = ""  # empty -> in-memory store (dev / tests)
    mongodb_db: str = "pranidhi"
    s3_bucket: str = ""  # empty -> private local folder (dev / tests)
    aws_region: str = "ap-south-1"
    local_upload_dir: Path = REPO_ROOT / "backend" / ".private_uploads"
    max_upload_bytes: int = 5 * 1024 * 1024

    # --- Knowledge base ---------------------------------------------------
    knowledge_base_dir: Path = REPO_ROOT / "knowledge_base"

    # --- Clinic (configurable, FR-004) -----------------------------------
    clinic_name: str = "Pranidhi Veterinary Diagnostics"
    clinic_address: str = (
        "#204, Jackie Classic Apartments, Suryanagar Colony, Sainikpuri, "
        "Secunderabad, Telangana 500094, India"
    )
    clinic_phone_primary: str = "+91 96185 87722"
    clinic_phone_secondary: str = "+91 95738 77272"
    clinic_email: str = "pranidhivet@gmail.com"
    clinic_website: str = "https://pranidhi.in"

    # --- Behaviour --------------------------------------------------------
    max_followup_questions: int = 2
    max_message_chars: int = 2000
    emergency_followup_hours: int = 24
    # Tests/demos only: pretend the current time is this (ISO with offset). Empty = real clock.
    booking_now: datetime | None = None

    # --- WhatsApp Cloud API (all four set -> channel enabled) ---------------
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_verify_token: str = ""  # any secret string you also enter in Meta's webhook settings
    whatsapp_app_secret: str = ""  # Meta app secret, used to verify X-Hub-Signature-256
    whatsapp_api_version: str = "v23.0"

    @property
    def whatsapp_enabled(self) -> bool:
        return all([self.whatsapp_access_token, self.whatsapp_phone_number_id,
                    self.whatsapp_verify_token, self.whatsapp_app_secret])

    # --- Security ---------------------------------------------------------
    admin_api_key: str = ""  # empty -> admin endpoints disabled
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    frontend_dist: Path = REPO_ROOT / "frontend" / "dist"

    def clinic(self) -> dict:
        return {
            "name": self.clinic_name,
            "address": self.clinic_address,
            "phone_primary": self.clinic_phone_primary,
            "phone_secondary": self.clinic_phone_secondary,
            "email": self.clinic_email,
            "website": self.clinic_website,
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
