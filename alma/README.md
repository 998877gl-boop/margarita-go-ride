# Alma - Guía de Margarita 🌴

Chatbot de Telegram + Landing page para turismo en Isla de Margarita (Venezuela).

## Stack
- Python 3.11
- python-telegram-bot 21.9
- Flask 3.1 + Flask-CORS
- Google Gemini 1.5 Flash
- python-dotenv

## Setup en Replit

1. Fork/import este repo en Replit
2. En el panel **Secrets**, agrega:
   - `GEMINI_API_KEY` → tu API key de Google AI Studio
   - `TELEGRAM_BOT_TOKEN` → token de @BotFather
3. Haz click en **Run**

## Setup local

```bash
cd alma
pip install -r requirements.txt
cp .env.example .env
# Edita .env con tus keys
python main.py --both
```

## Comandos
```bash
python main.py --telegram   # Solo bot Telegram
python main.py --web        # Solo web (puerto 5000)
python main.py --both       # Ambos (por defecto)
```

## Endpoints web
- `GET /` — Landing page
- `POST /api/chat` — Chat con Alma (`{"message": "hola"}`)
- `GET /api/health` — Health check

## Ámbito del bot
- Playa El Agua, Playa El Yaque, Pampatar
- Aeropuerto PMV, Vialidad, Gastronomía, Seguridad, Cultura
