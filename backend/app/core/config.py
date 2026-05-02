import os
from pathlib import Path


def _load_env_file() -> None:
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    def __init__(self) -> None:
        _load_env_file()

        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "your-deepseek-api-key-here")
        self.deepseek_base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.deepseek_model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.backend_host = os.getenv("BACKEND_HOST", "127.0.0.1")
        self.backend_port = int(os.getenv("BACKEND_PORT", "8000"))

        frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://127.0.0.1:5173")
        default_origins = ["http://localhost:5173", "http://127.0.0.1:5173", frontend_origin]
        configured_origins = _split_csv(os.getenv("ALLOWED_ORIGINS", ""))
        self.allowed_origins = sorted(set(default_origins + configured_origins))


settings = Settings()
