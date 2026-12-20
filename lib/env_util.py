"""Load .env without ever printing secret values."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def load_env() -> None:
    root = Path(__file__).resolve().parents[1]
    load_dotenv(root / ".env")
    load_dotenv()


def require_env(name: str) -> str:
    load_env()
    value = (os.getenv(name) or "").strip()
    if not value:
        raise SystemExit(f"Missing {name}. Copy .env.example to .env and set {name}.")
    return value


def optional_env(name: str, default: str = "") -> str:
    load_env()
    return (os.getenv(name) or default).strip()
