"""ECL-021: el verbo `jugar` desde zona publica es un objetivo del Paso A.

* #094 Juramento (Talisman): la carta se elige en A, es publica en D y se
  revalida en E (CP-041); umbral del 0 % y excepcion «fuera del juego».
* Desde la Mano se sigue eligiendo en E (ECL-007 Q1).
* Rama «de tu mano o de un Cementerio» declarada en A (opciones / modos).
* Recargo de #208 acumulable (dos copias: +2).
* CP-068 (objetivo de jugar), CP-069 (rama), CP-070 (recargo acumulado).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, eventos,
)
from test_jugar_verbo import aliado, foto, montar, quitar_oro_de_prueba  # noqa: E402
from test_cartas_F3_jugar import (  # noqa: E402
    cp, declarar, en_mesa, no_responder_todo,
)


def jugar_juramento(g):
    j = colocar(g, 0, 94, Zone.MANO)
    g.state.oro_de_prueba(0)
    g.state.oro_de_prueba(0)
    return j, Action.jugar(j.uid)


class Juramento021(PlantillaCartas):
    def test_ecl021_objetivo_en_el_paso_a_visible_en_el_d(self):
        g = montar(80)
        g.modo_ventana_respuesta = "siempre"
        quitar_oro_de_prueba(g)
        propio = aliado(g, 0, 2, Zone.CEMENTERIO)
        ajeno = aliado(g, 1, 1, Zone.CEMENTERIO)
        aliado(g, 0, 3, Zone.CEMENTERIO)
        j, accion = jugar_juramento(g)
        g.aplicar(accion)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")
        self.assertEqual(set(e.candidatos), {propio.uid, ajeno.uid})
        g.aplicar(Action.elegir_cartas((ajeno.uid,)))
        pub = eventos(g, "objetivos_declarados")
        self.assertEqual(len(pub), 1)
        self.assertEqual(pub[0].datos["objetivos"][0]["uid"], ajeno.uid)
        # el Aliado sigue en el Cementerio mientras el rival puede responder
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertIs(ajeno.zona, Zone.CEMENTERIO)
        no_responder_todo(g)
        self.assertTrue(ajeno.zona.en_juego)
        self.assertEqual(ajeno.controller, 0)
        self.assertTrue(ajeno.jugada_sin_coste_impreso)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(j.zona, Zone.CEMENTERIO)
        self.assertEqual(len(cp(g, "CP-068")), 1)
        # al destruirse vuelve a las zonas de su dueno
        g.destruir_varias([ajeno], razon="destruida")
        self.assertIn(ajeno, list(g.state.jugadores[1].cementerio))

    def test_ecl021_objetivo_retirado_en_el_d_no_se_juega_ni_se_cobra(self):
        g = montar(81)
        g.modo_ventana_respuesta = "siempre"
        quitar_oro_de_prueba(g)
        a = aliado(g, 1, 2, Zone.CEMENTERIO)
        j, accion = jugar_juramento(g)
        g.aplicar(accion)
        if g.elecciones and g.elecciones[0].parametro == "objetivo":
            g.aplicar(Action.elegir_cartas((a.uid,)))   # unica candidata
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        g.state.mover(a, Zone.DESTIERRO, razon="respuesta del rival")
        no_responder_todo(g)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(j.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 0)
        self.assertTrue(eventos(g, "objetivo_no_vigente"))
        self.assertTrue(cp(g, "CP-041"))

    def test_ecl021_sin_candidata_no_se_ofrece_y_la_consulta_es_pura(self):
        g = montar(82)
        quitar_oro_de_prueba(g)
        aliado(g, 0, 3, Zone.CEMENTERIO)
        j, accion = jugar_juramento(g)
        antes = foto(g)
        self.assertNotIn(accion, g.acciones_legales())
        self.assertEqual(foto(g), antes)
        aliado(g, 1, 2, Zone.CEMENTERIO)
        self.assertIn(accion, g.acciones_legales())

    def test_ecl021_dos_candidatas_exigen_eleccion_explicita(self):
        g = montar(83)
        quitar_oro_de_prueba(g)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        b = aliado(g, 1, 1, Zone.CEMENTERIO)
        j, accion = jugar_juramento(g)
        oro = g.state.jugadores[0].n_oro_total("")
        g.aplicar(accion)
        self.assertEqual(g.elecciones[0].parametro, "objetivo")
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas(()))
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas((j.uid,)))
        g.aplicar(Action.elegir_cartas((b.uid,)))
        no_responder_todo(g)
        self.assertTrue(b.zona.en_juego)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[0].n_oro_total(""), oro - 2)

    def test_ecl021_desde_la_mano_se_elige_en_el_paso_e(self):
        from test_jugar_verbo import jugar
        g = montar(84)
        quitar_oro_de_prueba(g)
        a = aliado(g, 0, 2, Zone.MANO)
        aliado(g, 0, 1, Zone.MANO)
        jugar(g, origen="mano", filtro="aliado", sin_coste=True)
        self.assertEqual(g.elecciones[0].parametro, "carta_jugar")
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertTrue(a.zona.en_juego)


class Recargo208(PlantillaCartas):
    def test_c208_dos_copias_en_juego_suman_dos(self):
        g = montar(85)
        en_mesa(g, 0, 208, Zone.RESERVA_ORO)
        en_mesa(g, 1, 208, Zone.RESERVA_ORO)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        self.assertEqual(g.coste_adicional_total(a, 0, sin_pagar_coste=True), 2)
        self.assertEqual(g.coste_adicional_total(a, 1, sin_pagar_coste=True), 2)

    def test_c208_dos_copias_se_cobran_y_emiten_cp070(self):
        g = montar(86)
        quitar_oro_de_prueba(g)
        en_mesa(g, 0, 208, Zone.RESERVA_ORO)
        en_mesa(g, 1, 208, Zone.RESERVA_ORO)
        az = colocar(g, 0, 133, Zone.MANO)
        # la propia #208 de J0 en su Reserva es un Oro (1): falta otro
        self.assertNotIn(Action.jugar(az.uid, sin_coste=True),
                         g.acciones_legales())
        g.state.oro_de_prueba(0)
        self.assertIn(Action.jugar(az.uid, sin_coste=True),
                      g.acciones_legales())
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertTrue(az.zona.en_juego)
        self.assertEqual(g.state.jugadores[0].n_oro_total(""), 0)
        self.assertEqual(len(cp(g, "CP-070")), 1)

    def test_c208_una_sola_copia_no_emite_cp070(self):
        g = montar(87)
        quitar_oro_de_prueba(g)
        en_mesa(g, 1, 208, Zone.RESERVA_ORO)
        az = colocar(g, 0, 133, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertEqual(cp(g, "CP-070"), [])


class RamaMixta(PlantillaCartas):
    """«Juega un Aliado de tu mano o de un Cementerio»: la rama se declara en A."""

    def _fixture_etb(self, g):
        n = colocar(g, 0, 247, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(n.uid))
        no_responder_todo(g)
        quitar_oro_de_prueba(g)
        return n

    def test_ecl021_rama_cementerio_fija_el_objetivo_en_a(self):
        g = montar(88)
        quitar_oro_de_prueba(g)
        m = aliado(g, 0, 2, Zone.MANO)
        c = aliado(g, 0, 1, Zone.CEMENTERIO)
        c2 = aliado(g, 0, 2, Zone.CEMENTERIO)
        self._fixture_etb(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertIn("modo", e.parametro + e.clave)   # rama en el Paso A
        self.assertIn("cementerio", e.opciones)
        g.aplicar(Action.elegir_opcion("cementerio"))
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")
        self.assertEqual(set(e.candidatos), {c.uid, c2.uid})
        g.aplicar(Action.elegir_cartas((c.uid,)))
        no_responder_todo(g)
        self.assertTrue(c.zona.en_juego)
        self.assertIs(c2.zona, Zone.CEMENTERIO)
        self.assertIs(m.zona, Zone.MANO)
        self.assertEqual(len(cp(g, "CP-069")), 1)

    def test_ecl021_rama_mano_se_elige_en_e(self):
        g = montar(89)
        quitar_oro_de_prueba(g)
        m = aliado(g, 0, 2, Zone.MANO)
        n = aliado(g, 0, 1, Zone.MANO)
        c = aliado(g, 0, 1, Zone.CEMENTERIO)
        self._fixture_etb(g)
        declarar(g)
        g.aplicar(Action.elegir_opcion("mano"))
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "carta_jugar")
        self.assertEqual(set(e.candidatos), {m.uid, n.uid})
        g.aplicar(Action.elegir_cartas((n.uid,)))
        no_responder_todo(g)
        self.assertTrue(n.zona.en_juego)
        self.assertIs(c.zona, Zone.CEMENTERIO)


class FormatoYActivada(unittest.TestCase):
    def _g(self, seed):
        from tests import test_talismanes_objetivos as O
        return O.preparar(seed, 0), O

    def test_ecl021_formato_jugable_solo_zonas_publicas_y_ref_coherente(self):
        from myl.engine import GameError
        g, O = self._g(97101)
        base = {"clave": "a", "clase": "carta", "zonas": ["cementerio"],
                "jugable": {"sin_coste": True}}
        self.assertEqual(
            g._normalizar_ranuras_talisman([base])[0]["jugable"],
            {"sin_coste": True})
        for malo in ({**base, "zonas": ["en_juego"]},
                     {**base, "jugable": {"sin_coste": 1}},
                     {**base, "jugable": True}):
            with self.assertRaises(GameError):
                g._normalizar_ranuras_talisman([malo])
        ranura = g._normalizar_ranuras_talisman([base])[0]
        with self.assertRaises(GameError):          # jugar con distinto sin_coste
            g._validar_ref_jugar("jugar", {"sin_coste": False}, ranura)
        with self.assertRaises(GameError):          # otro verbo con ranura jugable
            g._validar_ref_jugar("destruir", {}, ranura)

    def test_ecl021_activada_con_opciones_mano_o_cementerio(self):
        from tests import test_talismanes_objetivos as O
        from tests.test_buscar_jugar_talismanes import poner
        from myl.engine import CardType
        g = O.preparar(97102, 0)
        d = O.def_limpia(g, CardType.ALIADO)
        f = poner(g, d, 0, Zone.LINEA_DEFENSA)
        pasos_mano = [{"v": "jugar", "params": {
            "origen": "mano", "filtro": "aliado_coste_2_o_menos",
            "sin_coste": True}}]
        g.habilidades[d.id] = {
            "nombre": "Fixture rama", "completo": False,
            "completo_carta": False,
            "activadas": [{
                "clave": "fix:rama", "una_vez_por_turno": True,
                "momentos": ["vigilia_propia"],
                "opciones": [
                    {"id": "mano", "programa": pasos_mano},
                    {"id": "cementerio",
                     "objetivos_declaracion": [{
                         "clave": "c", "clase": "carta",
                         "zonas": ["cementerio"], "de": "propio",
                         "filtro": "aliado_coste_2_o_menos", "n": 1,
                         "jugable": {"sin_coste": True}}],
                     "programa": [{"v": "jugar", "params": {
                         "carta": {"ref": "c"}, "sin_coste": True}}]},
                ]}]}
        c1 = O.aliado(g, 0, 1, Zone.CEMENTERIO)
        c2 = O.aliado(g, 0, 2, Zone.CEMENTERIO)
        acts = [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == f.uid]
        self.assertGreaterEqual(len(acts), 1)
        sel = [a for a in acts if a.meta.get("opcion") == "cementerio"
               or getattr(a, "eleccion", "") == "cementerio"] or acts[-1:]
        g.aplicar(sel[-1])
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")
        self.assertEqual(set(e.candidatos), {c1.uid, c2.uid})
        g.aplicar(Action.elegir_cartas((c2.uid,)))
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        self.assertTrue(c2.zona.en_juego)
        self.assertIs(c1.zona, Zone.CEMENTERIO)
        self.assertEqual(len(cp(g, "CP-069")), 1)
        self.assertEqual(len(cp(g, "CP-068")), 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
