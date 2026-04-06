"""
Validadores de reglas de estilo para Alma.
Detecta voseo, frases prohibidas, nicknames incorrectos y emojis no permitidos.
"""
import re
from typing import Dict, Any, List


class AlmaValidators:
    """Validaciones de estilo para respuestas de Alma."""

    ALLOWED_EMOJIS = {"🏝️", "🚗", "🍽️", "🌅", "🐦", "🌿", "🌴", "✨", "🌊", "☀️", "🦀", "🐚"}

    # Patrones de voseo argentino/uruguayo (PROHIBIDOS en Venezuela)
    VOSEO_PATTERNS = [
        r'\btenés\b', r'\bquerés\b', r'\bnecesitás\b', r'\bpodés\b',
        r'\bandás\b', r'\bvenís\b', r'\bsabés\b',
        r'\bbuscá\b', r'\belegí\b', r'\bprobá\b', r'\bfijate\b',
        r'\bcontame\b', r'\bdecime\b',
    ]

    VOSEO_REPLACEMENTS = {
        'tenés': 'tienes',
        'querés': 'quieres',
        'necesitás': 'necesitas',
        'podés': 'puedes',
        'andás': 'andas',
        'venís': 'vienes',
        'sabés': 'sabes',
        'buscá': 'busca',
        'elegí': 'elige',
        'probá': 'prueba',
        'fijate': 'fíjate',
        'contame': 'cuéntame',
        'decime': 'dime',
    }

    PROHIBITED_PHRASES = [
        r'¡buena pregunta!',
        r'buena pregunta',
        r'déjame verificar eso',
        r'dejame verificar eso',
        r'déjame verificar',
        r'dejame verificar',
    ]

    PROHIBITED_NICKNAMES = [
        r'\bmijo\b',
        r'\bmija\b',
        r'\bcompai\b',
    ]

    @classmethod
    def check_voseo(cls, text: str) -> List[str]:
        """Retorna lista de palabras de voseo encontradas."""
        found = []
        text_lower = text.lower()
        for pattern in cls.VOSEO_PATTERNS:
            matches = re.findall(pattern, text_lower)
            found.extend(matches)
        return found

    @classmethod
    def fix_voseo(cls, text: str) -> str:
        """Corrige automáticamente palabras de voseo."""
        for voseo, tuteo in cls.VOSEO_REPLACEMENTS.items():
            text = re.sub(r'\b' + re.escape(voseo) + r'\b', tuteo, text, flags=re.IGNORECASE)
        return text

    @classmethod
    def check_prohibited_phrases(cls, text: str) -> List[str]:
        """Retorna lista de frases prohibidas encontradas."""
        found = []
        text_lower = text.lower()
        for pattern in cls.PROHIBITED_PHRASES:
            if re.search(pattern, text_lower):
                found.append(pattern)
        return found

    @classmethod
    def check_prohibited_nicknames(cls, text: str) -> List[str]:
        """Retorna lista de nicknames prohibidos encontrados."""
        found = []
        text_lower = text.lower()
        for pattern in cls.PROHIBITED_NICKNAMES:
            if re.search(pattern, text_lower):
                found.append(pattern)
        return found

    @classmethod
    def check_emojis(cls, text: str) -> Dict[str, Any]:
        """Verifica los emojis usados en el texto."""
        found_emojis = [emoji for emoji in cls.ALLOWED_EMOJIS if emoji in text]
        disallowed = []

        count = sum(text.count(emoji) for emoji in cls.ALLOWED_EMOJIS)

        return {
            "count": count,
            "emojis": found_emojis,
            "exceeds_limit": count > 2,
            "disallowed": disallowed,
        }

    @classmethod
    def full_validation(cls, text: str) -> Dict[str, Any]:
        """Validación completa del texto."""
        voseo = cls.check_voseo(text)
        phrases = cls.check_prohibited_phrases(text)
        nicknames = cls.check_prohibited_nicknames(text)
        emojis = cls.check_emojis(text)

        errors = []
        if voseo:
            errors.append(f"Voseo detectado: {voseo}")
        if phrases:
            errors.append(f"Frases prohibidas: {phrases}")
        if nicknames:
            errors.append(f"Nicknames prohibidos: {nicknames}")
        if emojis["exceeds_limit"]:
            errors.append(f"Demasiados emojis: {emojis['count']} (máx 2)")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "voseo_found": voseo,
            "phrases_found": phrases,
            "nicknames_found": nicknames,
            "emojis": emojis,
        }
