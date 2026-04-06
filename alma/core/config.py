"""
Configuración central de Alma.
Carga variables de entorno y expone constantes.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar .env desde el directorio del proyecto
_BASE_DIR = Path(__file__).parent.parent
load_dotenv(_BASE_DIR / ".env")


class Config:
    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")

    # Paths
    BASE_DIR: Path = _BASE_DIR
    KNOWLEDGE_PATH: Path = _BASE_DIR / "data" / "alma_knowledge.json"

    # Web server
    WEB_PORT: int = int(os.getenv("PORT", "5000"))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # Telegram webhook (opcional)
    WEBHOOK_URL: str = os.getenv("TELEGRAM_WEBHOOK_URL", "")
    WEBHOOK_SECRET: str = os.getenv("TELEGRAM_WEBHOOK_SECRET", "")

    @classmethod
    def validate(cls):
        """Valida que las variables críticas estén configuradas."""
        errors = []
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY no está configurada")
        if not cls.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN no está configurada")
        if errors:
            raise ValueError("\n".join(errors))
