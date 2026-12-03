"""Determinismo de los nucleos 131/134/135.

Cada guion se ejecuta dos veces y se comparan huella de estado y hash del log.
Los tests de `PYTHONHASHSEED` lanzan un subproceso con dos semillas de hash.
"""
from __future__ import annotations

import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import Zone, activaciones_dracula, colocar_dracula  # noqa: E402
from plantilla_nucleo import (  # noqa: E402
    P0, P1, Action, hash_log, huella_estado, partida_nucleo, poner,
    responder_dracula, viva,
)
from myl.engine import efectos as E  # noqa: E402

PSICO = 1186
ALIADO = 1152
ALIADO_1 = 1039
BATHORY = 1194
LLAMADA = 1078
ESPADA = 1225
NOMBRES = (1001, 1002, 1003, 1004, 1005, 1006)


def huella_131(seed: int) -> str:
    g = partida_nucleo(seed)
    psico = viva(g, P0, PSICO, Zone.MANO)
    poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
    for _ in range(8):
        poner(g, P0, ALIADO_1, Zone.CASTILLO)
        poner(g, P1, ALIADO_1, Zone.CASTILLO)
    g.state.oro_de_prueba(P0)
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(psico.uid))
    for _ in range(20):
        if not g.elecciones:
            break
        e = g.elecciones[0]
        if e.clave.startswith("jugar_pago_extra"):
            g.aplicar(Action.elegir_opcion("1"))
        elif e.parametro == "_modo_talisman":
            g.aplicar(Action.elegir_opcion("carta_coste_2"))
        elif e.tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:max(1, e.minimo)])))
        else:
            responder_dracula(g)
    responder_dracula(g)
    return f"{huella_estado(g)}|{hash_log(g)}"


def huella_134(seed: int) -> str:
    g = partida_nucleo(seed)
    bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
    for n in NOMBRES:
        poner(g, P0, n, Zone.CASTILLO)
        poner(g, P1, n, Zone.CASTILLO)
    g.state.registrar_historial(P0, "ataque", inst=bathory)
    E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
              signo="pierde", n=1, duracion="turno")
    responder_dracula(g)
    return f"{huella_estado(g)}|{hash_log(g)}"


def huella_135(seed: int) -> str:
    g = partida_nucleo(seed)
    aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
    espada = colocar_dracula(g, P0, ESPADA, Zone.CEMENTERIO)
    colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
    for _ in range(8):
        poner(g, P0, ALIADO_1, Zone.CASTILLO)
        poner(g, P1, ALIADO_1, Zone.CASTILLO)
    g.state.oro_de_prueba(P0)
    g.state.oro_de_prueba(P0)
    g.aplicar(activaciones_dracula(g, espada, P0)[0])
    responder_dracula(g, elegir=(aliado.uid,))
    return f"{huella_estado(g)}|{hash_log(g)}"


_GUIONES = {"131": huella_131, "134": huella_134, "135": huella_135}


def _subproceso(core: str, seed: int, hashseed: str) -> str:
    code = (
        "import sys; sys.path.insert(0, 'tests')\n"
        "from test_nucleo_pesados_determinismo import _GUIONES\n"
        f"print(_GUIONES[{core!r}]({seed}))\n"
    )
    env = dict(os.environ, PYTHONHASHSEED=hashseed,
               PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", code],
                       capture_output=True, text=True, env=env, timeout=120)
    if r.returncode != 0:
        raise AssertionError(r.stderr[-600:])
    return r.stdout.strip()


class DeterminismoNucleo(unittest.TestCase):
    def test_131_repetible_en_proceso(self):
        for seed in range(900001, 900011):
            with self.subTest(seed=seed):
                self.assertEqual(huella_131(seed), huella_131(seed))

    def test_134_repetible_en_proceso(self):
        for seed in range(900101, 900111):
            with self.subTest(seed=seed):
                self.assertEqual(huella_134(seed), huella_134(seed))

    def test_135_repetible_en_proceso(self):
        for seed in range(900201, 900211):
            with self.subTest(seed=seed):
                self.assertEqual(huella_135(seed), huella_135(seed))

    def test_131_hashseed_subproceso(self):
        self.assertEqual(_subproceso("131", 900301, "0"),
                         _subproceso("131", 900301, "12345"))

    def test_134_hashseed_subproceso(self):
        self.assertEqual(_subproceso("134", 900302, "0"),
                         _subproceso("134", 900302, "12345"))

    def test_135_hashseed_subproceso(self):
        self.assertEqual(_subproceso("135", 900303, "0"),
                         _subproceso("135", 900303, "12345"))


if __name__ == "__main__":
    unittest.main()
