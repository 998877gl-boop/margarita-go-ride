"""Servidor web Flask para Alma - Landing page + API."""
import logging
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from core.config import Config
from core.alma_engine import AlmaEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlmaWebServer:
    def __init__(self, alma_engine: AlmaEngine, port: int = None):
        self.alma = alma_engine
        self.port = port or Config.WEB_PORT
        self.app = Flask(__name__, template_folder='../templates', static_folder='../static')
        CORS(self.app)
        self._setup_routes()

    def _setup_routes(self):
        @self.app.route('/')
        def landing_page():
            return render_template('landing.html')

        @self.app.route('/api/chat', methods=['POST'])
        def api_chat():
            data = request.get_json()
            if not data or 'message' not in data:
                return jsonify({"status": "error", "error": "Se requiere 'message'"}), 400
            user_message = data.get('message', '').strip()
            user_id = data.get('user_id', 'web_user')
            if not user_message:
                return jsonify({"status": "error", "error": "Mensaje vacío"}), 400
            try:
                response = self.alma.get_response(user_message=user_message, user_id=user_id, interface_type="web")
                return jsonify({"status": "ok", "response": response, "user_id": user_id})
            except Exception as e:
                logger.error(f"Error en API chat: {e}")
                return jsonify({"status": "error", "error": "Error procesando el mensaje"}), 500

        @self.app.route('/api/health')
        def health_check():
            return jsonify({"status": "healthy", "service": "alma-web", "version": "mvp-v7", "stats": self.alma.get_stats()})

        @self.app.errorhandler(404)
        def not_found(e):
            return jsonify({"status": "error", "error": "Ruta no encontrada"}), 404

    def run(self, host: str = '0.0.0.0', port: int = None, debug: bool = None):
        self.app.run(host=host, port=port or self.port, debug=debug if debug is not None else Config.DEBUG)


def create_web_server(alma_engine: AlmaEngine, port: int = None) -> AlmaWebServer:
    return AlmaWebServer(alma_engine, port)
