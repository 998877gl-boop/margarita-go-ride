"""Bot de Telegram para Alma."""
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)
from core.config import Config
from core.alma_engine import AlmaEngine

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)


class AlmaTelegramBot:
    def __init__(self, alma_engine: AlmaEngine):
        self.alma = alma_engine
        self.application: Application | None = None

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("🏖️ Playas", callback_data='menu_playas'), InlineKeyboardButton("🚗 Vialidad", callback_data='menu_vialidad')],
            [InlineKeyboardButton("🍽️ Sabores", callback_data='menu_gastronomia'), InlineKeyboardButton("🌅 Explorar", callback_data='menu_explorar')],
            [InlineKeyboardButton("❓ Ayuda", callback_data='menu_ayuda')],
        ]
        await update.message.reply_text(
            "Soy Alma, guía de Margarita de toda la vida. 🌴\n\nNací en Porlamar, crecí en La Asunción. Conozco las playas, la gente, la comida.\n\n¿Qué necesitas?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Temas que manejo:\n\n🏖️ *Playas*: El Agua, El Yaque, Pampatar\n🚗 *Vialidad*: Cómo moverte\n🍽️ *Gastronomía*: Dónde comer\n🛡️ *Seguridad*: Tips\n\nEscribe lo que necesites.",
            parse_mode='Markdown'
        )

    async def menu_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        texts = {
            'menu_playas': "Las playas que conozco:\n\n🏖️ *El Agua* - Arena blanca, relax\n🏄 *El Yaque* - Kitesurf, viento perfecto\n🏰 *Pampatar* - Castillo, empanadas\n\n¿Cuál te interesa?",
            'menu_vialidad': "Para moverte por Margarita:\n\n🚗 *Carro alquilado* - Más independencia\n🚕 *Taxi* - Acuerda el precio antes de subir\n\nNo hay Uber, pero los taxis funcionan bien.",
            'menu_gastronomia': "La comida:\n\n🥟 *Pampatar* - Feria de empanadas\n🦐 *El Yaque* - Ceviche fresco\n🍽️ *El Agua* - Bulevar gastronómico\n\n¿Te provoca algo?",
            'menu_explorar': "Puedo ayudarte con:\n\n🏰 *Castillo de Pampatar*\n🐢 *Especies locales*\n🎭 *Cultura margariteña*\n\nPregunta lo que necesites.",
            'menu_ayuda': "Ejemplos:\n\n• \"Cómo llego a El Yaque desde el aeropuerto\"\n• \"Dónde como empanadas buenas\"\n• \"Está segura Playa El Agua\"\n\nEstoy aquí. ✨",
        }
        text = texts.get(query.data, "Esa opción no la conozco. Intenta con otra.")
        await query.edit_message_text(text=text, parse_mode='Markdown')

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_message = update.message.text
        user_id = str(update.effective_user.id)
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
        try:
            response = self.alma.get_response(user_message=user_message, user_id=user_id, interface_type="telegram")
        except Exception as e:
            logger.error(f"Error en AlmaEngine: {e}")
            response = "Ocurrió un error, pana. Intenta de nuevo. 🌴"
        await update.message.reply_text(response)

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.error(f"Error: {context.error}")

    def setup(self) -> Application:
        self.application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CallbackQueryHandler(self.menu_callback))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.application.add_error_handler(self.error_handler)
        return self.application

    def run(self):
        if not self.application:
            self.setup()
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)


def create_bot(alma_engine: AlmaEngine) -> AlmaTelegramBot:
    return AlmaTelegramBot(alma_engine)
