"""
Punto de entrada principal para Alma.
Permite ejecutar el bot, la web, o ambos simultáneamente.
"""
import os
import sys
import argparse
import threading
import logging

# Agregar el directorio del proyecto al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config import Config
from core.alma_engine import AlmaEngine
from interfaces.telegram_bot import create_bot
from interfaces.web_server import create_web_server

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_telegram_only(alma_engine: AlmaEngine):
    logger.info("Iniciando solo el bot de Telegram...")
    bot = create_bot(alma_engine)
    bot.run()


def run_web_only(alma_engine: AlmaEngine, port: int = None):
    logger.info("Iniciando solo el servidor web...")
    web = create_web_server(alma_engine, port)
    web.run()


def run_both(alma_engine: AlmaEngine, web_port: int = None):
    logger.info("Iniciando bot de Telegram y servidor web...")
    bot = create_bot(alma_engine)
    web = create_web_server(alma_engine, web_port)

    telegram_thread = threading.Thread(
        target=bot.run,
        name="TelegramBot",
        daemon=True
    )
    telegram_thread.start()

    logger.info("Servidor web corriendo en el thread principal...")
    web.run(port=web_port or Config.WEB_PORT)


def main():
    parser = argparse.ArgumentParser(
        description="Alma - Guía de Margarita",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py --telegram          # Solo bot de Telegram
  python main.py --web               # Solo servidor web
  python main.py --both              # Ambos servicios
  python main.py --web --port 5000   # Web en puerto específico
        """
    )
    parser.add_argument('--telegram', '-t', action='store_true', help='Ejecutar solo el bot de Telegram')
    parser.add_argument('--web', '-w', action='store_true', help='Ejecutar solo el servidor web')
    parser.add_argument('--both', '-b', action='store_true', help='Ejecutar ambos servicios (por defecto)')
    parser.add_argument('--port', '-p', type=int, default=None, help='Puerto para el servidor web (default: 5000)')

    args = parser.parse_args()

    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Error de configuración: {e}")
        logger.error("Verifica tu archivo .env")
        sys.exit(1)

    logger.info("Inicializando Alma Engine...")
    try:
        alma_engine = AlmaEngine()
        stats = alma_engine.get_stats()
        logger.info(f"Alma Engine listo: {stats['keywords_mapped']} keywords mapeados")
    except Exception as e:
        logger.error(f"Error inicializando Alma Engine: {e}")
        sys.exit(1)

    if args.telegram:
        run_telegram_only(alma_engine)
    elif args.web:
        run_web_only(alma_engine, args.port)
    elif args.both or (not args.telegram and not args.web):
        run_both(alma_engine, args.port)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
