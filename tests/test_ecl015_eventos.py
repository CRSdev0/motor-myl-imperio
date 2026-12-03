"""ECL-015 Q1 (usuario) para el resto de eventos: `ataque`, `descarte` y
`jugada_sin_coste`.

Toda disparada, sea obligatoria u opcional, se declara, se ordena por APNAP
(el jugador del turno primero; la eleccion ORDEN solo si un jugador tiene dos
o mas en su bloque) y abre su propio Paso D (F1 Q12). Que sea opcional solo
decide si se declara.

Fixtures inyectados en `game.habilidades` sobre definiciones reales sin
programa.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    ROBAR, correr, eventos, foto, preparar, ventana, no_responder,
    marco_de_habilidad,
)
from tests.test_salida_apnap import aliado_en_juego, declarar, robos  # noqa: E402

P0, P1 = 0, 1
MODOS = ("siempre", "solo_si_hay_respuesta")


def decl(evento, clave, opcional=False, pasos=None, **extra):
    d = {"evento": evento, "clave": clave, "op": "secuencia",
         "pasos": list(pasos or [ROBAR]), **extra}
    if opcional:
        d["opcional"] = True
    return d


def listo_para_atacar(game, *aliados):
    game.state.tp = TP.DECLARAR_ATAQUE
    for a in aliados:
        a.turno_entrada_juego = 0


def efectos_en_orden(game, tipo):
    return [e.datos["clave"] for e in eventos(game, tipo)]


class Q1Ataque(unittest.TestCase):
    def test_dos_atacantes_ordenan_sus_disparadas_con_orden(self):
        g = preparar(98101, turno_de=P0)
        a = aliado_en_juego(g, P0, decl("ataque", "fix:a"))
        b = aliado_en_juego(g, P0, decl("ataque", "fix:b"))
        listo_para_atacar(g, a, b)
        g.aplicar(Action.atacar([a.uid, b.uid]))
        e = g.elecciones[0]
        self.assertIs(e.tipo, TipoEleccion.ORDEN)
        self.assertEqual(e.jugador, P0)
        self.assertEqual(robos(g), 0)
        etiquetas = e.orden_etiquetas
        for clave in ("fix:b", "fix:a"):
            e = g.elecciones[0]
            token = next(t for t, et in {**e.candidatos_etiquetas,
                                         **e.orden_etiquetas}.items()
                         if clave in et)
            g.aplicar(Action.elegir_orden(token))
        vistas = correr(g)
        self.assertEqual(vistas, [("fix:b", P0), ("fix:a", P0)])
        self.assertEqual(robos(g), 2)
        self.assertTrue(etiquetas)

    def test_un_solo_atacante_no_pide_orden_y_abre_paso_d(self):
        for modo in MODOS:
            g = preparar(98102, turno_de=P0, modo=modo)
            a = aliado_en_juego(g, P0, decl("ataque", "fix:a"))
            listo_para_atacar(g, a)
            g.aplicar(Action.atacar([a.uid]))
            if modo == "siempre":
                self.assertIsNotNone(ventana(g))
                self.assertEqual(robos(g), 0)
                self.assertEqual(marco_de_habilidad(g).clave, "fix:a")
            correr(g)
            self.assertEqual(robos(g), 1, modo)
            self.assertEqual(g.elecciones, [], modo)

    def test_opcional_se_declara_y_omitida_no_abre_paso_d(self):
        g = preparar(98103, turno_de=P0)
        a = aliado_en_juego(g, P0, decl("ataque", "fix:a", opcional=True))
        listo_para_atacar(g, a)
        g.aplicar(Action.atacar([a.uid]))
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        self.assertIsNone(ventana(g))
        declarar(g, usar=False)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 0)

    def test_opcional_aceptada_abre_paso_d_antes_del_efecto(self):
        g = preparar(98104, turno_de=P0)
        a = aliado_en_juego(g, P0, decl("ataque", "fix:a", opcional=True))
        listo_para_atacar(g, a)
        g.aplicar(Action.atacar([a.uid]))
        declarar(g)
        self.assertIsNotNone(ventana(g))
        self.assertEqual(robos(g), 0)
        correr(g)
        self.assertEqual(robos(g), 1)

    def test_obligatoria_y_opcional_forman_un_bloque_con_orden(self):
        g = preparar(98105, turno_de=P0)
        a = aliado_en_juego(g, P0, decl("ataque", "fix:ob"))
        b = aliado_en_juego(g, P0, decl("ataque", "fix:op", opcional=True))
        listo_para_atacar(g, a, b)
        g.aplicar(Action.atacar([a.uid, b.uid]))
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        declarar(g)
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)

    def test_consulta_pura_con_orden_pendiente(self):
        g = preparar(98106, turno_de=P0)
        a = aliado_en_juego(g, P0, decl("ataque", "fix:a"))
        b = aliado_en_juego(g, P0, decl("ataque", "fix:b"))
        listo_para_atacar(g, a, b)
        g.aplicar(Action.atacar([a.uid, b.uid]))
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)

    def test_el_limite_por_turno_sigue_registrando_ataque_limite(self):
        g = preparar(98107, turno_de=P0)
        a = aliado_en_juego(g, P0, decl("ataque", "fix:a"))
        g.disparar_ataque(a)
        correr(g)
        g.disparar_ataque(a)
        correr(g)
        self.assertEqual(robos(g), 1)
        self.assertEqual(len(eventos(g, "ataque_limite")), 1)


def observador_en_mano(game, dueno, *declaraciones):
    """Carta en la Mano con disparadas `jugada_sin_coste` (como #116)."""
    # Excluir las definiciones ya presentes: si dos observadores comparten
    # def_id, el segundo pisa el programa del primero en `game.habilidades`.
    usadas = {c.def_id for j in game.state.jugadores for z in Zone
              for c in j.zona(z)}
    d = O.def_limpia(game, CardType.ALIADO, excluir=usadas)
    c = poner(game, d, dueno, Zone.MANO)
    game.habilidades[d.id] = {
        "nombre": "Fixture jugada sin coste", "programa": list(declaraciones),
        "completo": False, "completo_carta": False,
    }
    return c


def jugada_ajena(game, dueno):
    # No reutilizar una definicion con un programa de fixture ya inyectado:
    # def_limpia la neutralizaria y se perderia el disparador del observador.
    usadas = {c.def_id for j in game.state.jugadores for z in Zone
              for c in j.zona(z)}
    c = poner(game, O.def_limpia(game, CardType.ALIADO, excluir=usadas),
              dueno, Zone.MANO)
    return c, game.db.get(c.def_id)


def sin_coste(clave, opcional=False, minimo=1, **extra):
    return decl("jugada_sin_coste", clave, opcional=opcional,
                desde_zonas=["Mano"], minimo=minimo, **extra)


class Q1JugadaSinCoste(unittest.TestCase):
    def test_obligatoria_sola_abre_paso_d_antes_del_efecto(self):
        g = preparar(98201, turno_de=P0)
        observador_en_mano(g, P0, sin_coste("fix:j"))
        c, d = jugada_ajena(g, P1)
        g.disparar_jugada_sin_coste(c, d, 1)
        self.assertIsNotNone(ventana(g))
        self.assertEqual(marco_de_habilidad(g).clave, "fix:j")
        self.assertEqual(robos(g), 0)
        correr(g)
        self.assertEqual(robos(g), 1)

    def test_sin_ventana_se_resuelve_en_linea(self):
        g = preparar(98202, turno_de=P0, modo="solo_si_hay_respuesta")
        observador_en_mano(g, P0, sin_coste("fix:j"))
        c, d = jugada_ajena(g, P1)
        g.disparar_jugada_sin_coste(c, d, 1)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 1)

    def test_dos_del_mismo_jugador_ordenan_con_dos_paso_d(self):
        g = preparar(98203, turno_de=P0)
        observador_en_mano(g, P0, sin_coste("fix:x"))
        observador_en_mano(g, P0, sin_coste("fix:y"))
        c, d = jugada_ajena(g, P1)
        g.disparar_jugada_sin_coste(c, d, 1)
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)
        self.assertEqual(g.elecciones[0].jugador, P0)
        e = g.elecciones[0]
        for clave in ("fix:y", "fix:x"):
            e = g.elecciones[0]
            token = next(t for t, et in {**e.candidatos_etiquetas,
                                         **e.orden_etiquetas}.items()
                         if clave in et)
            g.aplicar(Action.elegir_orden(token))
        self.assertEqual(correr(g), [("fix:y", P0), ("fix:x", P0)])
        self.assertEqual(robos(g), 2)

    def test_ambos_jugadores_resuelve_primero_el_del_turno(self):
        g = preparar(98204, turno_de=P1)
        observador_en_mano(g, P0, sin_coste("fix:p0"))
        observador_en_mano(g, P1, sin_coste("fix:p1"))
        c, d = jugada_ajena(g, P0)
        g.disparar_jugada_sin_coste(c, d, 1)
        self.assertEqual(correr(g), [("fix:p1", P1), ("fix:p0", P0)])

    def test_opcional_omitida_no_abre_paso_d(self):
        g = preparar(98205, turno_de=P0)
        observador_en_mano(g, P0, sin_coste("fix:j", opcional=True))
        c, d = jugada_ajena(g, P1)
        g.disparar_jugada_sin_coste(c, d, 1)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        declarar(g, usar=False)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 0)

    def test_minimo_no_cumplido_no_dispara_ni_consume_uso(self):
        g = preparar(98206, turno_de=P0)
        observador_en_mano(g, P0, sin_coste("fix:j", minimo=2))
        c, d = jugada_ajena(g, P1)
        g.disparar_jugada_sin_coste(c, d, 1)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 0)
        g.disparar_jugada_sin_coste(c, d, 2)
        correr(g)
        self.assertEqual(robos(g), 1)


def descartable(game, dueno):
    return poner(game, O.def_limpia(game, CardType.ALIADO), dueno, Zone.MANO)


class Q1Descarte(unittest.TestCase):
    def test_obligatoria_sola_abre_paso_d_antes_del_efecto(self):
        g = preparar(98301, turno_de=P0)
        aliado_en_juego(g, P0, decl("descarte", "fix:d"))
        g.descartar_varias(P1, [descartable(g, P1)])
        self.assertIsNotNone(ventana(g))
        self.assertEqual(marco_de_habilidad(g).clave, "fix:d")
        self.assertEqual(robos(g), 0)
        correr(g)
        self.assertEqual(robos(g), 1)

    def test_sin_ventana_se_resuelve_en_linea(self):
        g = preparar(98302, turno_de=P0, modo="solo_si_hay_respuesta")
        aliado_en_juego(g, P0, decl("descarte", "fix:d"))
        g.descartar_varias(P1, [descartable(g, P1)])
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 1)

    def test_dos_del_mismo_jugador_ordenan_con_dos_paso_d(self):
        g = preparar(98303, turno_de=P0)
        aliado_en_juego(g, P0, decl("descarte", "fix:x"))
        aliado_en_juego(g, P0, decl("descarte", "fix:y"))
        g.descartar_varias(P1, [descartable(g, P1)])
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)
        self.assertEqual(g.elecciones[0].jugador, P0)
        for clave in ("fix:y", "fix:x"):
            e = g.elecciones[0]
            token = next(t for t, et in {**e.candidatos_etiquetas,
                                         **e.orden_etiquetas}.items()
                         if clave in et)
            g.aplicar(Action.elegir_orden(token))
        self.assertEqual(correr(g), [("fix:y", P0), ("fix:x", P0)])
        self.assertEqual(robos(g), 2)

    def test_ambos_jugadores_resuelve_primero_el_del_turno(self):
        g = preparar(98304, turno_de=P1)
        aliado_en_juego(g, P0, decl("descarte", "fix:p0"))
        aliado_en_juego(g, P1, decl("descarte", "fix:p1"))
        g.descartar_varias(P0, [descartable(g, P0)])
        self.assertEqual(correr(g), [("fix:p1", P1), ("fix:p0", P0)])

    def test_opcional_omitida_no_abre_paso_d(self):
        g = preparar(98305, turno_de=P0)
        aliado_en_juego(g, P0, decl("descarte", "fix:d", opcional=True))
        g.descartar_varias(P1, [descartable(g, P1)])
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        declarar(g, usar=False)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 0)

    def test_requiere_descartada_solo_si_la_observadora_se_descarta(self):
        g = preparar(98306, turno_de=P0)
        obs = observador_en_mano(
            g, P0, decl("descarte", "fix:s", requiere_descartada=True,
                        desde_zonas=["Mano"]))
        otra = descartable(g, P0)
        g.descartar_varias(P0, [otra])
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 0)
        g.descartar_varias(P0, [obs])
        correr(g)
        self.assertEqual(robos(g), 1)

    def test_el_limite_por_turno_sigue_registrando_descarte_limite(self):
        g = preparar(98307, turno_de=P0)
        aliado_en_juego(g, P0, decl("descarte", "fix:d"))
        g.descartar_varias(P1, [descartable(g, P1)])
        correr(g)
        g.descartar_varias(P1, [descartable(g, P1)])
        correr(g)
        self.assertEqual(robos(g), 1)
        self.assertEqual(len(eventos(g, "descarte_limite")), 1)

    def test_el_evento_descarte_dispara_conserva_sus_datos(self):
        g = preparar(98308, turno_de=P0)
        aliado_en_juego(g, P0, decl("descarte", "fix:d"))
        carta = descartable(g, P1)
        g.descartar_varias(P1, [carta], origen="efecto")
        correr(g)
        (e,) = eventos(g, "descarte_dispara")
        self.assertEqual((e.datos["descarta"], e.datos["origen"],
                          e.datos["cartas"], e.datos["suprimida"]),
                         (P1, "efecto", [carta.uid], False))
        self.assertEqual(len(eventos(g, "descarte_efecto")), 1)

    def test_consulta_pura_con_orden_pendiente(self):
        g = preparar(98309, turno_de=P0)
        aliado_en_juego(g, P0, decl("descarte", "fix:x"))
        aliado_en_juego(g, P0, decl("descarte", "fix:y"))
        g.descartar_varias(P1, [descartable(g, P1)])
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)


if __name__ == "__main__":
    unittest.main()
