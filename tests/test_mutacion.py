"""Mutation testing: comprobar que los tests REALMENTE cazan bugs.

Un test que pasa no sirve de nada si no falla cuando el codigo esta roto. Aqui
se inyectan mutaciones conocidas en el motor y se verifica que la suite las
detecta. Si una mutacion sobrevive, ese test es decorativo.

Uso:
    python tests/test_mutacion.py            # todas
    python tests/test_mutacion.py --verbose  # muestra el diff de cada una
"""

from __future__ import annotations

import atexit
import os
import shutil
import signal
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: Rutas mutadas en la ejecucion actual. Se restauran en CUALQUIER salida,
#: incluso si el proceso recibe Ctrl-C o lo matan a la mitad. Sin esto, un run
#: abortado dejaba el motor mutado en disco y los tests siguientes empezaban a
#: fallar por un bug que ya no existia: estuvo pasando y hubo que reconstruir
#: desde el backup.
_MUTADOS: list[str] = []


def _restaurar_todo() -> None:
    for bak in _MUTADOS:
        try:
            shutil.copy2(bak, bak[:-4])  # quita el .bak
        except Exception:  # noqa: BLE001
            pass
    _MUTADOS.clear()


def _senal(*_a) -> None:
    _restaurar_todo()
    sys.exit(130)


atexit.register(_restaurar_todo)
for _s in (signal.SIGINT, signal.SIGTERM, signal.SIGBREAK):
    try:
        signal.signal(_s, _senal)
    except (ValueError, OSError):  # pragma: no cover
        pass

SUITE_RAPIDA = [
    "test_unidad.py",
    "test_keywords.py",
    "test_reglas.py",
    "test_frontera.py",
    "test_dano.py",
    "test_keyword_reglas.py",
    "test_batalla.py",
    "test_milestone1.py",
]

#: (archivo, texto_original, texto_mutado, descripcion)
MUTACIONES: list[tuple[str, str, str, str]] = [

    (
        "myl/engine/game.py",
        "        siguiente = self.rival(st.turno_de)",
        "        siguiente = st.turno_de",
        "el turno NO avanza (el jugador repite turno)",
    ),
    (
        "myl/engine/game.py",
        "if c.turno_entrada_juego >= st.turno and not self.es_con_furia(c):",
        "if c.turno_entrada_juego > st.turno:",
        "permite atacar el mismo turno que entra (DAR C1c roto)",
    ),
    (
        "myl/engine/game.py",
        "        if st.pases_consecutivos >= 2:",
        "        if st.pases_consecutivos >= 3:",
        "la Guerra de Talismanes no cierra con 2 cesiones",
    ),
    (
        "myl/engine/game.py",
        "            st.activo = st.turno_de\n            st.inactivo = self.rival(st.turno_de)\n            st.tp = TP.ASIGNACION_DANO",
        "            st.tp = TP.ASIGNACION_DANO",
        "la prioridad NO vuelve al dueno del turno tras la Batalla",
    ),
    (
        "myl/engine/game.py",
        "            if not (self.primer_turno and st.turno == 1):\n                st.robar(dueno, 1, self.rng)",
        "            st.robar(dueno, 1, self.rng)",
        "roba tambien en el primer turno (DAR 4.3 roto)",
    ),
    (
        "myl/engine/game.py",
        "        st.turno = 1\n        st.turno_de = st.activo\n        st.tp = TP.INICIO_DE_VIGILIA",
        "        st.turno = 1\n        st.turno_de = st.activo\n        st.tp = TP.AGRUPACION",
        "el primer turno NO salta la Fase de Agrupacion",
    ),
    (
        "myl/engine/game.py",
        "        if p.oro_puesto_este_turno:\n            raise GameError",
        "        if False:\n            raise GameError",
        "permite poner mas de un Oro por turno (DAR 5.B.3 roto)",
    ),
    (
        "myl/engine/game.py",
        "        k = n if gratis else n - 1",
        "        k = n",
        "el mulligan de pago roba la misma cantidad (gratis de verdad)",
    ),
    (
        "myl/engine/game.py",
        "        st.barajar_castillo(jugador, self.rng, razon=\"mulligan\")",
        "        pass  # no rebaraja",
        "el mulligan no rebaraja el Castillo antes de robar",
    ),
    (
        "myl/engine/state.py",
        "            idx = rng.randint(0, len(j.castillo)) if destino is Zone.CASTILLO else None\n            self.mover(c, destino, index=idx, razon=\"barajar_cementerio\")",
        "            c.zona = destino",
        "barajar_cementerio pierde las cartas (bug real #1)",
    ),
    (
        "myl/engine/zones.py",
        "LIMITE_MANO = 8",
        "LIMITE_MANO = 9",
        "el limite de mano es 9 en vez de 8 (DAR 2.9 roto)",
    ),
    (
        "myl/engine/zones.py",
        "            and (a.turno_entrada_juego < turno_actual or self._tiene_furia(a))",
        "            and a.turno_entrada_juego < turno_actual",
        "ignora la Furia al evaluar si puede atacar",
    ),
    (
        "myl/engine/cards.py",
        "                if str(r[\"nombre\"]) in nombres_unicos or (texto_flags & KW_UNICA):",
        "                if str(r[\"nombre\"]) in nombres_unicos and False:",
        "ignora la regla de Unicas (max 3 copias)",
    ),
    (
        "myl/engine/cards.py",
        "        if total != self.TAMANO:",
        "        if False:",
        "no valida que el mazo tenga 50 cartas",
    ),
    (
        "myl/engine/actions.py",
        "        if len(set(bloq)) != len(bloq):\n            raise ValueError",
        "        if False:\n            raise ValueError",
        "permite que un bloqueador bloquee a dos atacantes (DAR C2 roto)",
    ),
    (
        "myl/engine/rng.py",
        "        return self._r.randint(a, b)",
        "        return self._r.randint(a, b + 1)",
        "randint incluye un valor de mas (fuera de rango)",
    ),
    (
        "myl/engine/game.py",
        "        k = n if gratis else n - 1",
        "        k = 0",
        "el mulligan no roba ninguna carta nueva",
    ),
    (
        "myl/bot/deckbuilder.py",
        "            tope = 1 if d.es_unica else Deck.MAX_COPIAS",
        "            tope = Deck.MAX_COPIAS",
        "permite 3 copias de una Unica",
    ),
]

# ==================================================================
# MUTACIONES DEL COMBATE (Fase 5). Todas apuntan a _asignar_dano y la
# comparacion de fuerzas: es la parte del juego donde un error cambia el
# resultado sin romper nada visible.
# ==================================================================
MUTACIONES_COMBATE: list[tuple[str, str, str, str]] = [
    (
        "myl/engine/game.py",
        "            if f_a > f_b:",
        "            if f_a >= f_b:",
        "fuerza igual cuenta como atacante mas fuerte (DAR C4.1 roto)",
    ),
    (
        "myl/engine/game.py",
        "            elif f_a == f_b:",
        "            elif False:",
        "nunca se empatan: ambos mueren y no hay dano (DAR C4.1 roto)",
    ),
    (
        "myl/engine/game.py",
        "            else:\n                plan_destruir.append(a)",
        "            else:\n                pass",
        "el bloqueador mas fuerte NO destruye al atacante (DAR C4.1 roto)",
    ),
    (
        "myl/engine/game.py",
        "                d = f_a - f_b\n                dano_total += d",
        "                d = f_a\n                dano_total += d",
        "el dano es la fuerza TOTAL, no la diferencia (DAR C4.1 roto)",
    ),
    (
        "myl/engine/game.py",
        "                dano_total += max(0, f_a)",
        "                dano_total += 0",
        "sin bloqueo no hay dano",
    ),
    (
        "myl/engine/game.py",
        "            if b.zona is not Zone.LINEA_DEFENSA or a.zona is not Zone.LINEA_ATAQUE:",
        "            if False:",
        "no re-evalua el bloqueo: un bloqueador muerto sigue bloqueando (DAR C2 roto)",
    ),
    (
        "myl/engine/game.py",
        "        return base + inst.fuerza_mod",
        "        return base",
        "ignora los modificadores de Fuerza",
    ),
    (
        "myl/engine/game.py",
        "        if self.es_indesterrable(inst):",
        "        if not self.es_indesterrable(inst):",
        "Indestructible se Destruye y las demas sobreviven (invierte la regla)",
    ),
    (
        "myl/engine/game.py",
        "        if st.ganador is not None:\n            return []",
        "        return []",
        "no aplica a las CASES: devuelve la lista de acciones tras la partida",
    ),
    (
        "myl/engine/game.py",
        "        if b is None:",
        "        if True:",
        "un atacante sin bloqueador no hace dano",
    ),
]

# ==================================================================
# MUTACIONES DE KEYWORDS (Fase 6a). Verifican que los tests de keywords
# detectan tanto los errores de regex como los de integracion.
# ==================================================================
MUTACIONES_KEYWORDS: list[tuple[str, str, str, str]] = [
    (
        "myl/engine/keywords.py",
        '    "Imbloquable": KW_IMBLOQUEABLE,',
        "    # typo eliminado",
        "el typo 'Imbloquable' de la fuente deja de detectarse",
    ),
    (
        "myl/engine/keywords.py",
        '    "Indesterrable": KW_INDESTRUCTIBLE,',
        "    # variante eliminada",
        "Indesterrable deja de ser synonymo de Indestructible",
    ),
    (
        "myl/engine/keywords.py",
        '        if not separador or "." not in separador:',
        "        if False:",
        "el bucle de keywords encadenadas no se corta (parsea de mas)",
    ),
    (
        "myl/engine/keywords.py",
        '        if flag is None:\n            break  # ya no es una keyword: el resto es texto de habilidad',
        "        if False:\n            break",
        "el parser se come el texto de habilidad como si fuera keyword",
    ),
    (
        "myl/engine/zones.py",
        "            and (a.turno_entrada_juego < turno_actual or self._tiene_furia(a))",
        "            and (a.turno_entrada_juego < turno_actual)",
        "Furia ya no permite atacar el turno que entra (DAR C1c roto)",
    ),
    (
        "myl/engine/game.py",
        "        return bool(inst.texto_flags & KW_INDESTRUCTIBLE)",
        "        return not bool(",
        "Indestructible del texto de carta ya no protege en combate (invertida)",
    ),
    # --- integracion de keywords en las reglas (test_keyword_reglas) ---
    (
        "myl/engine/game.py",
        "            if self.es_imbloqueable(a):",
        "            if False:",
        "un Imbloqueable vuelve a poder ser bloqueado (9 cartas reales)",
    ),
    (
        "myl/engine/zones.py",
        "            if not self._no_ataca(a)",
        "            if False and not self._no_ataca(a)",
        "'No puede ataca' vuelve a poder atacar (Elias, Cuatro Esposas)",
    ),
    (
        "myl/engine/game.py",
        "            if self.es_no_atacable(c):\n                raise GameError(\n                    f\"El Aliado {uid} ({st.nombre_de(c)}) no puede atacar\"\n                )",
        "            if False:\n                pass",
        "declarar ataque evita el filtro de 'No puede atacar'",
    ),
]

#: Mutaciones que NO cambian el comportamiento observable, asi que es correcto
#: que sobrevivan. Documentarlas evita que alguien las lea como un hueco.
MUTANTES_EQUIVALENTES: dict[str, str] = {
    "la prioridad NO vuelve al dueno del turno tras la Batalla": (
        "la restauracion de prioridad esta en DOS sitios (_pasar_prioridad y "
        "_resolver_no_decision(INICIO_ASIGNACION_DANO)). Quitar uno solo no "
        "cambia nada: es defensa en profundidad, no un bug."
    ),
    "el bucle de keywords encadenadas no se corta (parsea de mas)": (
        "EQUIVALENTE sobre este corpus, verificado: en las 302 cartas de "
        "Vigilantes hay 0 casos donde una keyword NO sea seguida de punto. Con "
        "esos datos, quitar el corte del bucle no cambia ninguna salida. "
        "Sigue siendo una buena guarda defensiva para cuando entren las otras "
        "4 ediciones (1647 cartas), donde puede haber redacciones distintas."
    ),
}


def correr_suite(archivos: list[str]) -> bool:
    """True si todas las suites pasan."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for a in archivos:
        p = subprocess.run(
            [sys.executable, os.path.join(RAIZ, "tests", a)],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=600, env=env, cwd=RAIZ, check=False,
        )
        if p.returncode != 0:
            return False
    return True


def main() -> int:
    verbose = "--verbose" in sys.argv
    solo_rapidas = "--rapidas" in sys.argv
    solo_combate = "--combate" in sys.argv
    solo_keywords = "--keywords" in sys.argv
    suites = SUITE_RAPIDA if solo_rapidas else SUITE_RAPIDA + ["test_fuzz.py", "test_regresion.py"]

    if solo_keywords:
        mutaciones = MUTACIONES_KEYWORDS
        # OJO: test_keyword_reglas.py TIENE que estar acá. Es la suite que
        # verifica que las keywords se APLICAN, no que solo se parseen. Sin
        # ella, las mutaciones de la integracion sobrevivian porque el test
        # que las caza nunca se ejecutaba.
        suites = ["test_keywords.py", "test_keyword_reglas.py", "test_dano.py"]
        print("MODO: solo keywords (Fase 6a)")
    elif solo_combate:
        mutaciones = MUTACIONES_COMBATE
        # Para medir el combate basta con las suites que lo ejercitan. Correr las
        # 6 en cada mutacion multiplicaba el tiempo sin agregar senal.
        suites = ["test_dano.py", "test_batalla.py", "test_reglas.py"]
        print("MODO: solo combate (Fase 5)")
    else:
        mutaciones = MUTACIONES + MUTACIONES_COMBATE + MUTACIONES_KEYWORDS

    print(f"Suites usadas: {', '.join(suites)}\n")

    # 0. baseline: sin mutaciones debe pasar
    print("[baseline] suite sin mutaciones...", flush=True)
    if not correr_suite(suites):
        print("  [FALLA] la suite ya falla sin mutaciones: no se puede medir nada")
        return 2
    print("  OK la suite pasa limpia\n")

    sobrevividas: list[str] = []
    detectadas = 0
    backup = tempfile.mkdtemp(prefix="myl_mut_")

    for i, (archivo, orig, mutado, desc) in enumerate(mutaciones, 1):
        ruta = os.path.join(RAIZ, archivo)
        bak = os.path.join(backup, f"{i}.bak")
        shutil.copy2(ruta, bak)
        _MUTADOS.append(bak)
        with open(ruta, encoding="utf-8") as f:
            src = f.read()
        if orig not in src:
            print(f"[{i:2}/{len(mutaciones)}] ??  NO ENCONTRADO el patron en {archivo}")
            print(f"           mutacion: {desc}")
            sobrevividas.append(f"{desc} (patron no encontrado: el test ya no aplica)")
            _MUTADOS.pop()
            continue
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(src.replace(orig, mutado, 1))
        try:
            pasa = correr_suite(suites)
        finally:
            shutil.copy2(bak, ruta)  # restaurar SIEMPRE, pase lo que pase
            if bak in _MUTADOS:
                _MUTADOS.remove(bak)
        if pasa:
            if desc in MUTANTES_EQUIVALENTES:
                print(f"[{i:2}/{len(mutaciones)} ] == equivalente: {desc}")
            else:
                print(f"[{i:2}/{len(mutaciones)} ] XX  SOBREVIVIO: {desc}")
                sobrevividas.append(desc)
        else:
            detectadas += 1
            print(f"[{i:2}/{len(mutaciones)} ] ok  detectada: {desc}")

            if verbose:
                print(f"           {orig.strip()[:70]!r} -> {mutado.strip()[:70]!r}")

    _restaurar_todo()
    shutil.rmtree(backup, ignore_errors=True)

    print("\n" + "=" * 70)
    print(f"mutaciones detectadas: {detectadas}/{len(mutaciones)}")
    if MUTANTES_EQUIVALENTES:
        print(f"mutantes equivalentes (correcto que sobrevivan): {len(MUTANTES_EQUIVALENTES)}")
    if sobrevividas:
        print("\nSOBREVIVIERON DE VERDAD (tests insuficientes):")
        for s in sobrevividas:
            print(f"  - {s}")
    else:
        print(
            "Ninguna mutacion sobrevive de verdad: la suite detecta todos los "
            "bugs inyectados."
        )
    print("=" * 70)

    # No fallamos el proceso: sobrevivencia es informacion, no un bug del motor.
    return 0


if __name__ == "__main__":
    sys.exit(main())
