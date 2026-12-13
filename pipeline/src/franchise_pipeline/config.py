"""Settings from environment variables (and a git-ignored .env at the repo root)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[3]

USER_AGENT = "franchise-map-my-pipeline/0.1 (+https://github.com/the-KW22/franchise-map-my)"


@dataclass(frozen=True)
class Settings:
    database_url: str | None
    database_user: str | None
    database_password: str | None
    brands_file: Path
    manual_dir: Path
    raw_dir: Path
    deploy_hook_url: str | None = None

    def connect_kwargs(self) -> dict[str, str]:
        kwargs = {}
        if self.database_user:
            kwargs["user"] = self.database_user
        if self.database_password:
            kwargs["password"] = self.database_password
        return kwargs


def _libpq_url(url: str) -> str:
    """Accept the API's JDBC form (jdbc:postgresql://...) as well as a plain postgresql:// URI."""
    return url.removeprefix("jdbc:")


def load_settings() -> Settings:
    load_dotenv(REPO_ROOT / ".env")
    env = os.environ
    # PIPELINE_DATABASE_URL wins; otherwise reuse the API's DATABASE_URL (JDBC form is fine).
    url = env.get("PIPELINE_DATABASE_URL") or env.get("DATABASE_URL")
    data = Path(env.get("PIPELINE_DATA_DIR", REPO_ROOT / "data"))
    return Settings(
        database_url=_libpq_url(url) if url else None,
        database_user=env.get("DATABASE_USER"),
        database_password=env.get("DATABASE_PASSWORD"),
        brands_file=Path(env.get("PIPELINE_BRANDS_FILE", data / "brands.yaml")),
        manual_dir=data / "manual",
        raw_dir=Path(env.get("PIPELINE_RAW_DIR", data / "raw")),
        deploy_hook_url=env.get("VERCEL_DEPLOY_HOOK_URL") or None,
    )
