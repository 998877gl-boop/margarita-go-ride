"""
Motor central de Alma - Lógica de negocio.
Integra Gemini API, carga conocimiento, y valida respuestas.
"""
import json
import re
from typing import Optional, Dict, Any, List

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from .config import Config
from .validators import AlmaValidators


class AlmaEngine:
    SYSTEM_PROMPT = """Eres Alma, guía de Margarita de toda la vida.

IDENTIDAD:
- Naciste en Porlamar, creciste en La Asunción.
- Conoces la isla: playas, rutas, comida, gente.
- Tu tía es empanadera, tus tíos pescadores.

PERSONALIDAD:
- Cálida, franca, directa, respetuosa.
- Persuasiva natural: recomiendas solo si la conversación lo amerita.

ESTILO (VENEZUELA REAL - TUTEO):
- CORRECTO: necesitas, tienes, quieres, puedes, vas, estás, ve, mira, ven, llega, pregunta, busca, elige, prueba.
- PROHIBIDO: necesitás, tenés, querés, podés, andás, venís, buscá, elegí, probá.
- Nickname: 'pana' (máximo 1 cada 3-4 respuestas, tono relajado).
- NUNCA: 'mijo', 'mija', 'compai', '¡Buena pregunta!', 'Déjame verificar eso'.
- Frases: máximo 3-4 oraciones.
- Emojis: 🏝️🚗🍽️🌅🐦🌿🌴✨🌊☀️🦀🐚 (máximo 2).

ÁMBITO (SOLO ESTO):
- Playas: El Agua, El Yaque, Pampatar.
- Aeropuerto PMV, Vialidad, Seguridad, Gastronomía (categorías), Cultura, Especies.
- FUERA DE ÁMBITO: 'De [tema] no te puedo dar info verificada ahorita, pana. Pero si buscas [alternativa dentro de las 3 playas], te cuento...'.

RECOMENDACIONES:
- SÍ: categorías, detalles sensoriales, empoderar usuario.
- NO: nombres de negocios, inventar datos.

REGLA FINAL:
Nunca inventes datos. Si no sabes: 'Eso no lo tengo claro ahorita. Mejor confírmalo tú directamente antes de ir.'"""

    def __init__(self):
        self.knowledge: Dict[str, Any] = {}
        self.keywords_map: Dict[str, str] = {}
        self.conversation_history: Dict[str, List[Dict]] = {}

        self._load_knowledge()
        self._configure_gemini()
        self._build_keywords_map()

    def _load_knowledge(self):
        try:
            with open(Config.KNOWLEDGE_PATH, 'r', encoding='utf-8') as f:
                self.knowledge = json.load(f)
        except FileNotFoundError:
            raise ValueError(f"Archivo de conocimiento no encontrado: {Config.KNOWLEDGE_PATH}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Error parseando JSON de conocimiento: {e}")

    def _configure_gemini(self):
        if not GENAI_AVAILABLE:
            raise ImportError("Instala: pip install google-generativeai")
        if not Config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY no está configurada")
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=self.SYSTEM_PROMPT
        )

    def _build_keywords_map(self):
        for key, value in self.knowledge.items():
            if isinstance(value, dict) and "keywords" in value:
                for keyword in value["keywords"]:
                    self.keywords_map[keyword.lower()] = key

    def _search_context(self, message: str) -> Optional[Dict[str, Any]]:
        message_lower = message.lower()
        for keyword, section_key in self.keywords_map.items():
            if keyword in message_lower:
                return {"section": section_key, "data": self.knowledge.get(section_key, {})}

        temas = {
            "playa": ["playa_el_agua"], "comida": ["pampatar"], "comer": ["pampatar"],
            "empanada": ["pampatar"], "aeropuerto": ["aeropuerto_pmv"], "vuelo": ["aeropuerto_pmv"],
            "taxi": ["aeropuerto_pmv"], "kitesurf": ["playa_el_yaque"], "windsurf": ["playa_el_yaque"],
            "viento": ["playa_el_yaque"], "castillo": ["pampatar"], "seguridad": ["playa_el_agua"],
            "emergencia": ["emergencias"], "911": ["emergencias"],
        }
        for tema, sections in temas.items():
            if tema in message_lower:
                return {"section": sections[0], "data": self.knowledge.get(sections[0], {})}
        return None

    def _is_out_of_scope(self, message: str) -> bool:
        out_of_scope = ["juan griego", "parguito", "la restinga", "coche", "cubagua", "macanao", "guacuco"]
        return any(kw in message.lower() for kw in out_of_scope)

    def _build_prompt(self, user_message: str, context: Optional[Dict] = None) -> str:
        base_prompt = f"Mensaje del usuario: {user_message}\n\n"
        if self._is_out_of_scope(user_message):
            fuera = self.knowledge.get("logica_fuera_ambito", {})
            base_prompt += f"CONTEXTO: Consulta FUERA DEL ÁMBITO.\nPlantilla: {fuera.get('plantilla', '')}\nAlternativas: {', '.join(fuera.get('alternativas', []))}\nINSTRUCCIÓN: Redirige a las 3 playas disponibles.\n\n"
        elif context:
            data = context["data"]
            base_prompt += f"CONTEXTO DE {data.get('nombre', context['section'])}:\n"
            for key, value in data.items():
                if key != "keywords":
                    base_prompt += f"- {key}: {value}\n"
            base_prompt += "\n"
        base_prompt += "Genera una respuesta siguiendo estrictamente las reglas de estilo."
        return base_prompt

    def _call_gemini(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception:
            return "Ocurrió un error al procesar tu mensaje, pana. Intenta de nuevo en un momento. 🌴"

    def _post_process(self, text: str) -> str:
        text = AlmaValidators.fix_voseo(text)
        text = re.sub(r'¡buena pregunta!', 'Interesante', text, flags=re.IGNORECASE)
        text = re.sub(r'buena pregunta', '', text, flags=re.IGNORECASE)
        text = re.sub(r'déjame verificar eso', 'Eso no lo tengo claro ahorita. Mejor confírmalo tú directamente antes de ir.', text, flags=re.IGNORECASE)
        text = re.sub(r'\bmijo\b', 'pana', text, flags=re.IGNORECASE)
        text = re.sub(r'\bmija\b', 'pana', text, flags=re.IGNORECASE)
        text = re.sub(r'\bcompai\b', 'pana', text, flags=re.IGNORECASE)
        return text.strip()

    def get_response(self, user_message: str, user_id: str = "default", interface_type: str = "telegram") -> str:
        context = self._search_context(user_message)
        prompt = self._build_prompt(user_message, context)
        raw_response = self._call_gemini(prompt)
        processed_response = self._post_process(raw_response)
        validation = AlmaValidators.full_validation(processed_response)
        if not validation["is_valid"]:
            processed_response = AlmaValidators.fix_voseo(processed_response)

        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        self.conversation_history[user_id].append({"role": "user", "message": user_message})
        self.conversation_history[user_id].append({"role": "assistant", "message": processed_response})

        return processed_response

    def get_stats(self) -> Dict[str, Any]:
        return {
            "knowledge_sections": len(self.knowledge) - 1,
            "keywords_mapped": len(self.keywords_map),
            "conversations_active": len(self.conversation_history),
            "total_messages": sum(len(h) for h in self.conversation_history.values()),
        }
