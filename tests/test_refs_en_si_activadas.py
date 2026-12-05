"""Nucleo: refs de objetivo dentro de ramas `si` de una activada (#1233).

El validador de activadas (`Game._ranuras_de_habilidad`) desciende por
`entonces`/`si_no` con `ramas_si=True`, pero sigue sin abrir `elegir_entre` ni
otros constructores. Estas pruebas fijan el alcance del cambio.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    TP, Zone, activaciones_dracula, colocar_dracula, def_de_dracula,
    partida_dracula, relleno_dracula,
)

P0 = 0
FIXTURE = 1152


def montar(seed, programa):
    g = partida_dracula(seed)
    d = def_de_dracula(FIXTURE)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:ref_si",
        "texto": "prueba",
        "una_vez_por_turno": True,
        "objetivos_declaracion": [{
            "clave": "c", "clase": "carta", "zonas": ["en_juego"],
            "de": "cualquiera", "filtro": "aliado",
            "n": 1, "minimo": 1,
        }],
        "programa": programa,
    }]}
    inst = colocar_dracula(g, P0, FIXTURE, Zone.LINEA_DEFENSA)
    relleno_dracula(g, P0, Zone.CASTILLO, 4)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = 1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, inst


class RefsEnSiActivadas(unittest.TestCase):
    def test_acepta_ref_en_rama_si(self):
        programa = [{
            "op": "si",
            "condicion": {"tipo": "turno_propio"},
            "entonces": [{"v": "destruir", "params": {
                "carta": {"ref": "c"}}}],
            "si_no": [{"v": "robar", "params": {"n": 1}}],
        }]
        g, inst = montar(1049101, programa)
        g.registrar_habilidades_de(inst)
        self.assertTrue([
            a for a in activaciones_dracula(g, inst)
            if a.objetivo is None])

    def test_sigue_rechazando_ref_dentro_de_elegir_entre(self):
        programa = [{
            "op": "elegir_entre",
            "clave": "e",
            "opciones": [{"clave": "a", "pasos": [
                {"v": "destruir", "params": {"carta": {"ref": "c"}}}]}],
        }]
        g, inst = montar(1049102, programa)
        g.registrar_habilidades_de(inst)
        puede, motivo = g.puede_activar_habilidad(inst, "t:ref_si")
        self.assertFalse(puede)
        self.assertIn("referencias de objetivo", motivo)

    def test_acepta_ref_en_condicion_pura_de_si(self):
        # F2 Onyria: «luego, si ese Aliado tiene Fuerza 0…» consulta la copia
        # capturada sin moverla; el ref de la condicion cuenta como uso de la
        # ranura.
        programa = [
            {"v": "modificar_fuerza", "params": {
                "carta": {"ref": "c"}, "n": 2, "signo": "pierde",
                "duracion": "turno"}},
            {"op": "si",
             "condicion": {"tipo": "carta_capturada_cumple",
                           "carta": {"ref": "c"}, "filtro": "fuerza_0"},
             "entonces": [{"v": "robar", "params": {"n": 1}}]},
        ]
        g, inst = montar(1049103, programa)
        g.registrar_habilidades_de(inst)
        self.assertTrue([a for a in activaciones_dracula(g, inst)
                         if a.objetivo is None])

    def test_rechaza_ref_en_condicion_no_pura(self):
        programa = [{
            "op": "si",
            "condicion": {"tipo": "turno_propio", "carta": {"ref": "c"}},
            "entonces": [{"v": "robar", "params": {"n": 1}}],
        }]
        g, inst = montar(1049104, programa)
        g.registrar_habilidades_de(inst)
        puede, motivo = g.puede_activar_habilidad(inst, "t:ref_si")
        self.assertFalse(puede)
        self.assertIn("ref", motivo)


if __name__ == "__main__":
    unittest.main()
