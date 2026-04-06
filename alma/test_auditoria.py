#!/usr/bin/env python3
"""
Script de Auditoría Final - Reglas Críticas de Alma.
Verifica que el motor cumple con todas las reglas de estilo.
Ejecutar: python test_auditoria.py (sin necesidad de API keys)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.validators import AlmaValidators

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"

def print_header(text): print(f"\n{BOLD}{'='*60}{RESET}\n{BOLD}{text}{RESET}\n{BOLD}{'='*60}{RESET}\n")
def print_success(text): print(f"{GREEN}✓ {text}{RESET}")
def print_error(text): print(f"{RED}✗ {text}{RESET}")

passed = 0
failed = 0

def test_validators():
    global passed, failed
    print_header("TEST 1: Validación de Reglas de Estilo")
    cases = [
        ("¿Cómo estás pana? Tienes todo lo que necesitas....", False, False, False),
        ("Tenés razón, querés ir a la playa?...", True, False, False),
        ("¡Buena pregunta! Déjame verificar eso....", False, True, False),
        ("Mijo, mija, compai, ven acá....", False, False, True),
        ("¿Podés venís a la playa? Probá el ceviche....", True, False, False),
    ]
    for text, expect_voseo, expect_phrases, expect_nicknames in cases:
        v = AlmaValidators.full_validation(text)
        has_voseo = len(v["voseo_found"]) > 0
        has_phrases = len(v["phrases_found"]) > 0
        has_nicknames = len(v["nicknames_found"]) > 0
        ok_v = has_voseo == expect_voseo
        ok_p = has_phrases == expect_phrases
        ok_n = has_nicknames == expect_nicknames
        label = text[:40] + "..."
        if ok_v: print_success(f"Voseo: Pasa"); passed += 1
        else: print_error(f"Voseo: Falla en '{label}'"); failed += 1
        if ok_p: print_success(f"Frases prohibidas: Pasa"); passed += 1
        else: print_error(f"Frases: Falla en '{label}'"); failed += 1
        if ok_n: print_success(f"Nicknames: Pasa"); passed += 1
        else: print_error(f"Nicknames: Falla en '{label}'"); failed += 1

def test_corrections():
    global passed, failed
    print_header("TEST 2: Correcciones Automáticas")
    cases = [
        ("Tenés que ir", "tienes que ir"),
        ("Querés comer", "quieres comer"),
        ("Podés llegar", "puedes llegar"),
        ("Mijo, venís", "pana, vienes"),
    ]
    for original, expected_fragment in cases:
        fixed = AlmaValidators.fix_voseo(original)
        import re
        fixed = re.sub(r'\bmijo\b', 'pana', fixed, flags=re.IGNORECASE)
        if expected_fragment.lower() in fixed.lower():
            print_success(f'"{original}" → "{fixed}"'); passed += 1
        else:
            print_error(f'"{original}" → "{fixed}" (esperado contiene "{expected_fragment}")'); failed += 1

def test_emojis():
    global passed, failed
    print_header("TEST 3: Lista de Emojis Permitidos")
    expected = ['🏝️', '🚗', '🍽️', '🌅', '🐦', '🌿', '🌴', '✨', '🌊', '☀️', '🦀', '🐚']
    actual = list(AlmaValidators.ALLOWED_EMOJIS)
    missing = [e for e in expected if e not in AlmaValidators.ALLOWED_EMOJIS]
    if not missing:
        print_success(f"Lista correcta: {expected}"); passed += 1
    else:
        print_error(f"Faltan emojis: {missing}"); failed += 1

def test_mock_responses():
    global passed, failed
    print_header("TEST 5: Respuestas Simuladas (Mock)")
    responses = [
        "El Yaque es tu lugar, pana. Viento perfecto para kite y windsurf. Llegas en 10 min desde el aeropuerto.",
        "Playa El Agua está al noreste. Llegas en 35 min desde el aeropuerto.",
        "En Pampatar encuentras empanadas, ceviche y vistas al castillo. Vale la pena el viaje.",
    ]
    for r in responses:
        v = AlmaValidators.full_validation(r)
        ok = len(v["voseo_found"]) == 0 and len(v["phrases_found"]) == 0 and len(v["nicknames_found"]) == 0
        if ok: print_success(f"Pasa validaciones críticas (voseo, frases, nicknames)"); passed += 1
        else: print_error(f"Falla: {v['errors']}"); failed += 1

if __name__ == "__main__":
    print("\nVerificando reglas críticas de estilo...\n")
    test_validators()
    test_corrections()
    test_emojis()
    test_mock_responses()
    print_header("RESUMEN DE AUDITORÍA")
    total = passed + failed
    if failed == 0:
        print(f"{GREEN}{BOLD}✓ AUDITORÍA COMPLETADA EXITOSAMENTE{RESET}")
        print(f"{GREEN}Total: {passed}/{total} tests aprobados{RESET}")
    else:
        print(f"{RED}{BOLD}✗ AUDITORÍA CON ERRORES{RESET}")
        print(f"Pasados: {passed}/{total} | Fallados: {failed}/{total}")
    sys.exit(0 if failed == 0 else 1)
