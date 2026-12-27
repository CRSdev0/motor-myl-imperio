"""F4 D.NOMBRAR N1-N2: nombre nombrado vigente y prohibición de jugar por nombre.

Un test por cláusula:

* `nombrar` guarda `hasta_turno` y caduca solo;
* la prohibición alcanza al rival del controlador de la fuente, no a su dueño;
* #210 Compendium: ETB que nombra y prohíbe al oponente durante su próximo turno;
* #007/#048 Zadquiel: al hacer daño de combate, nombra una carta de la mano
  rival y no puede jugarse hasta tu próximo turno.

Interpretación de IA (EDE), no ruling oficial. Ver
`Documentacion/jugabilidad/F4_oleada3_nombrar.md` y `AMBIGUEDADES_Y_DEFAULTS.md`.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, DB, CardType, PlantillaCartas, Zone, colocar, definicion_libre,
    partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402
from test_combate_eventos import preparar as preparar_combate  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
COMPENDIUM = 210
ZADQUIEL = 7


def montar(seed=940):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    return g


def nombre_de(g, inst):
    return g.state.nombre_de(inst)


class NombreVigente(PlantillaCartas):
    def test_nombrar_guarda_el_nombre_y_caduca_por_turno(self):
        g = montar(941)
        fuente = colocar(g, P0, 210, Zone.RESERVA_ORO)
        E.nombrar(g, P0, fuente=fuente, nombre="Cush",
                  prohibe_jugar=True, duracion="proximo_turno_propio")
        victima = colocar(g, P1, 158, Zone.MANO)      # Cush
        self.assertFalse(g.puede_jugar_carta(P1, victima)[0])
        g.state.turno += 2
        self.assertTrue(g.puede_jugar_carta(P1, victima)[0])

    def test_la_prohibicion_no_alcanza_al_controlador_de_la_fuente(self):
        g = montar(942)
        fuente = colocar(g, P0, 210, Zone.RESERVA_ORO)
        E.nombrar(g, P0, fuente=fuente, nombre="Cush",
                  prohibe_jugar=True, duracion="proximo_turno_propio")
        propio = colocar(g, P0, 158, Zone.MANO)
        ajeno = colocar(g, P1, 158, Zone.MANO)
        self.assertTrue(g.puede_jugar_carta(P0, propio)[0])
        self.assertFalse(g.puede_jugar_carta(P1, ajeno)[0])


    def test_una_carta_nombrada_no_se_ofrece_como_respuesta(self):
        # Sin la prohibición, Expulsar el Mal se ofrece en el Paso D.
        g = montar(948)
        respuesta = colocar(g, P1, 96, Zone.MANO)
        exhumable = colocar(g, P0, 8, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(exhumable.uid))
        self.assertTrue(g.elecciones)
        self.assertIn(respuesta.uid,
                      [a.uid for a in g.acciones_legales()
                       if a.tipo.name == "JUGAR_CARTA"])

        # Con la prohibición por nombre, deja de ofrecerse.
        g2 = montar(949)
        fuente = colocar(g2, P0, 210, Zone.RESERVA_ORO)
        E.nombrar(g2, P0, fuente=fuente, nombre="Expulsar el Mal",
                  prohibe_jugar=True, duracion="turno")
        respuesta2 = colocar(g2, P1, 96, Zone.MANO)
        exhumable2 = colocar(g2, P0, 8, Zone.MANO)
        for _ in range(2):
            g2.state.oro_de_prueba(P0)
        g2.state.oro_de_prueba(P1)
        g2.aplicar(Action.jugar(exhumable2.uid))
        ofrecidas = [a.uid for a in g2.acciones_legales()
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertNotIn(respuesta2.uid, ofrecidas)


class Compendium210(PlantillaCartas):
    def test_c210_etb_nombra_y_el_oponente_no_puede_jugarla(self):
        g = montar(943)
        en_mano = colocar(g, P1, 158, Zone.MANO)      # Cush
        g.state.turno_de = g.state.activo = P0
        compendium = colocar(g, P0, COMPENDIUM, Zone.RESERVA_ORO)
        g._registrar_y_disparar_etb(compendium)
        responder(g, opcion=nombre_de(g, en_mano))
        self.assertFalse(g.puede_jugar_carta(P1, en_mano)[0])
        self.assertTrue(g.puede_jugar_carta(P0, en_mano)[0])

    def test_c210_la_prohibicion_caduca_al_comenzar_tu_proximo_turno(self):
        g = montar(944)
        en_mano = colocar(g, P1, 158, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        compendium = colocar(g, P0, COMPENDIUM, Zone.RESERVA_ORO)
        g._registrar_y_disparar_etb(compendium)
        responder(g, opcion=nombre_de(g, en_mano))
        self.assertFalse(g.puede_jugar_carta(P1, en_mano)[0])
        g.state.turno += 2
        self.assertTrue(g.puede_jugar_carta(P1, en_mano)[0])

    def test_c210_nombrar_otra_carta_no_prohibe_la_de_la_mano(self):
        g = montar(945)
        en_mano = colocar(g, P1, 158, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        compendium = colocar(g, P0, COMPENDIUM, Zone.RESERVA_ORO)
        g._registrar_y_disparar_etb(compendium)
        responder(g, opcion="Moloch")
        self.assertTrue(g.puede_jugar_carta(P1, en_mano)[0])


class CosteExtraPorNombre(PlantillaCartas):
    def test_c228_nombrar_recarga_las_habilidades_de_la_carta(self):
        g = montar(950)
        ser = colocar(g, P0, 228, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(ser)
        moloch = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        # Habilidad de fixture: una activada que cuesta 1 Oro.
        g.habilidades[moloch.def_id] = {
            "nombre": "fixture", "programa": [],
            "activadas": [{"clave": "t:act", "una_vez_por_turno": True,
                           "coste": {"tipo": "oro", "n": 1},
                           "programa": [{"v": "robar", "params": {"n": 1}}]}],
        }
        g.registrar_habilidades_de(moloch)
        g._registrar_y_disparar_etb(ser)
        responder(g, opcion="Moloch")
        self.assertEqual(g.coste_extra_por_nombre(moloch, "habilidades"), 1)
        g.state.oro_de_prueba(P0)
        self.assertFalse(g.puede_activar_habilidad(moloch, "t:act")[0])
        g.state.oro_de_prueba(P0)
        self.assertTrue(g.puede_activar_habilidad(moloch, "t:act")[0])

    def test_c228_el_recargo_caduca_al_comenzar_tu_proximo_turno(self):
        g = montar(951)
        ser = colocar(g, P0, 228, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(ser)
        moloch = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        g._registrar_y_disparar_etb(ser)
        responder(g, opcion="Moloch")
        self.assertEqual(g.coste_extra_por_nombre(moloch, "habilidades"), 1)
        g.state.turno += 2
        self.assertEqual(g.coste_extra_por_nombre(moloch, "habilidades"), 0)

    def test_c261_nombrar_recarga_jugar_la_carta(self):
        g = montar(952)
        tesoro = colocar(g, P0, 261, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(tesoro)
        descartada = colocar(g, P0, 33, Zone.MANO)     # coste de Barajar
        presa = colocar(g, P1, 158, Zone.MANO)         # Cush, coste 1
        antes = g.coste_efectivo(presa)
        acc = [a for a in activaciones(g, tesoro) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[descartada.uid], opcion="Cush")
        self.assertIs(descartada.zona, Zone.CASTILLO)
        self.assertEqual(g.coste_efectivo(presa), antes + 1)
        g.state.turno += 2
        self.assertEqual(g.coste_efectivo(presa), antes)


class Gehena243(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        for j in (P0, P1):
            g.state.jugadores[j].castillo.clear()
            relleno(g, j, Zone.CASTILLO, 4)
            # El test coloca sus propias copias de los nombres que usa.
            g.state.jugadores[j].castillo = type(
                g.state.jugadores[j].castillo)(
                    c for c in g.state.jugadores[j].castillo
                    if g.state.nombre_de(c) not in ("Cush", "Moloch"))
        geh = colocar(g, P0, 243, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(geh)
        return g, geh

    def test_c243_entrada_del_catalogo(self):
        e = self.assert_entrada(243, completo_carta=True)
        act = e["activadas"][0]
        nombres = [p for p in act["programa"] if p["v"] == "nombrar"]
        self.assertEqual([p["params"]["indice"] for p in nombres], [0, 1])
        self.assertEqual(nombres[0]["params"]["de_mano"], "rival")
        self.assertEqual(nombres[0]["params"]["excluir_tipo"], "talisman")
        busquedas = [p for p in act["programa"] if p["v"] == "buscar"]
        self.assertEqual([p["params"]["nombre_nombrado"] for p in busquedas],
                         [0, 1])
        self.assertEqual(busquedas[0]["params"]["castillo"], "rival")
        self.assertEqual(busquedas[0]["params"]["destino"], "destierro")
        self.assertEqual(busquedas[1]["params"]["castillo"], "propio")
        self.assertEqual(busquedas[1]["params"]["destino"], "mano")

    def test_c243_nombra_dos_de_la_mano_rival_y_busca_en_ambos_castillos(self):
        g, geh = self._montar(960)
        c1 = colocar(g, P1, 158, Zone.MANO)      # Cush (Aliado)
        c2 = colocar(g, P1, 77, Zone.MANO)       # Moloch (Aliado)
        talisman = colocar(g, P1, 24, Zone.MANO)  # Estirpe Maldita
        en_castillo_rival = colocar(g, P1, 158, Zone.CASTILLO)   # Cush
        en_castillo_propio = colocar(g, P0, 77, Zone.CASTILLO)   # Moloch
        acc = [a for a in activaciones(g, geh) if a.objetivo in (0, None)]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        # La primera eleccion solo ofrece nombres de la mano rival no-Talisman.
        self.assertIn("Cush", g.elecciones[0].opciones)
        self.assertIn("Moloch", g.elecciones[0].opciones)
        self.assertNotIn("Estirpe Maldita", g.elecciones[0].opciones)
        for nombre in ("Cush", "Moloch"):
            self.assertEqual(g.elecciones[0].parametro, "nombre")
            g.aplicar(Action.elegir_opcion(nombre))
        # Las dos busquedas (Castillo rival y propio) piden confirmar su carta.
        while g.elecciones:
            self.assertEqual(g.elecciones[0].parametro, "seleccion")
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos[:1])))
        self.assertIs(en_castillo_rival.zona, Zone.DESTIERRO)
        self.assertIn(en_castillo_propio.uid,
                      [c.uid for c in g.state.jugadores[P0].mano])
        # Las copias de la Mano no se tocaron.
        self.assertIs(c1.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.MANO)

    def test_c243_en_su_fase_final_agrupa_un_oro_y_roba(self):
        g, geh = self._montar(961)
        relleno(g, P0, Zone.CASTILLO, 5)
        oro = colocar(g, P0, 224, Zone.ORO_PAGADO)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        responder(g)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)


def tomar_dos(g):
    """Pone en la mano las dos primeras cartas miradas y ordena el resto."""
    while g.elecciones:
        e = g.elecciones[0]
        if e.tipo.value == "orden":
            g.aplicar(Action.elegir_orden(next(
                u for u in e.candidatos if u not in e.eleccion_uids)))
        else:
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:max(1, e.minimo)])))


class Tesoro261Mirar(PlantillaCartas):
    """#261: el ETB mira tantas cartas como Oros controles, pone dos en la Mano."""

    def _montar(self, seed, oros):
        g = montar(seed)
        for j in (P0, P1):
            g.state.jugadores[j].castillo.clear()
        relleno(g, P0, Zone.CASTILLO, 8)
        for _ in range(oros):
            colocar(g, P0, 227, Zone.RESERVA_ORO)   # Oro real (Vigilantes)
        # #261 es un ORO: cuenta tambi?n entre los Oros que controla.
        tesoro = colocar(g, P0, 261, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(tesoro)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        return g, tesoro

    def test_c261_entrada_del_catalogo(self):
        e = self.assert_entrada(261, completo_carta=True)
        etb = next(p for p in e["programa"] if p.get("evento") == "etb")
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "mirar")
        # Dos a la mano y el resto, ordenado, se queda en el tope.
        self.assertEqual(paso["params"]["destinos"], ["mano", "mano"])
        self.assertEqual(paso["params"]["n"]["tipo"], "conteo")

    def test_c261_mira_tantas_como_oros_y_pone_dos_en_la_mano(self):
        g, tesoro = self._montar(960, 2)
        mano = len(g.state.jugadores[P0].mano)
        castillo = len(g.state.jugadores[P0].castillo)
        g._registrar_y_disparar_etb(tesoro)
        self.assertEqual(len(g.elecciones[0].candidatos), 3)
        tomar_dos(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo - 2)

    def test_c261_con_un_solo_oro_mira_una_y_va_a_la_mano(self):
        # Sin Oros extra solo cuenta el propio Tesoro (es un Oro).
        g, tesoro = self._montar(961, 0)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(tesoro)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c261_sin_cartas_en_el_castillo_no_rompe(self):
        g, tesoro = self._montar(962, 2)
        g.state.jugadores[P0].castillo.clear()
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(tesoro)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c261_el_resto_se_ordena_sin_salir_del_castillo(self):
        g, tesoro = self._montar(963, 3)
        castillo = len(g.state.jugadores[P0].castillo)
        g._registrar_y_disparar_etb(tesoro)
        vistas = list(g.elecciones[0].candidatos)
        tomar_dos(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo - 2)
        # Las otras dos siguen en el tope, en cualquier orden.
        self.assertEqual(
            {c.uid for c in list(g.state.jugadores[P0].castillo)[:2]},
            set(vistas[2:]))


class Zadquiel007(PlantillaCartas):
    def _montar_activada(self, seed, *, arma=True, rival=True):
        g = partida(seed)
        z = colocar(g, P0, ZADQUIEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(z)
        otro = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        enemigo = colocar(g, P1, 158, Zone.LINEA_DEFENSA) if rival else None
        carta = None
        if arma:
            d = definicion_libre(g, CardType.ARMA, coste=3)
            carta = colocar(g, P0, d.numero, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        return g, z, otro, enemigo, carta

    def _activar(self, g, z):
        acts = activaciones(g, z, P0)
        self.assertTrue(acts)
        g.aplicar(acts[0])

    def test_c007_al_hacer_dano_nombra_una_carta_de_la_mano_rival(self):
        g = montar(946)
        atq = colocar(g, P0, ZADQUIEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(atq)
        victima = colocar(g, P1, 158, Zone.MANO)      # Cush
        preparar_combate(g, atq)
        g._asignar_dano()
        responder(g, opcion=nombre_de(g, victima))
        self.assertFalse(g.puede_jugar_carta(P1, victima)[0])
        # La entrada declara el disparador de daño y la activada del Arma.
        e = self.assert_entrada(ZADQUIEL, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "dano_combate")
        self.assertEqual(
            e["programa"][0]["pasos"][0]["params"]["de_mano"], "rival")
        self.assertEqual(e["activadas"][0]["programa"][0]["v"], "jugar")

    def test_c007_la_prohibicion_caduca_al_comenzar_tu_proximo_turno(self):
        g = montar(947)
        atq = colocar(g, P0, ZADQUIEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(atq)
        victima = colocar(g, P1, 158, Zone.MANO)
        preparar_combate(g, atq)
        g._asignar_dano()
        responder(g, opcion=nombre_de(g, victima))
        self.assertFalse(g.puede_jugar_carta(P1, victima)[0])
        g.state.turno += 2
        self.assertTrue(g.puede_jugar_carta(P1, victima)[0])

    def test_c007_activa_juega_un_arma_sobre_si_mismo_con_un_oro_menos(self):
        g, z, _otro, _enemigo, arma = self._montar_activada(
            9470, rival=False)
        self._activar(g, z)
        responder(g)
        self.assertIn(arma.zona, (Zone.LINEA_APOYO, Zone.LINEA_DEFENSA))
        self.assertIn(arma.uid, z.armas)
        # Coste impreso 3 - 1 = 2 Oros fisicos.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 2)

    def test_c007_activa_puede_poner_el_arma_sobre_un_aliado_oponente(self):
        g, z, _otro, enemigo, arma = self._montar_activada(9471)
        self._activar(g, z)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "portador")
        self.assertEqual(set(e.candidatos), {z.uid, enemigo.uid})
        g.aplicar(Action.elegir_cartas((enemigo.uid,)))
        responder(g)
        self.assertIn(arma.uid, enemigo.armas)
        self.assertNotIn(arma.uid, z.armas)
        # El control del Arma sigue al portador oponente.
        self.assertEqual(arma.controller, P1)

    def test_c007_activa_funciona_aunque_la_fuente_ya_porte_un_arma(self):
        g, z, _otro, enemigo, arma = self._montar_activada(9475)
        previa = colocar(g, P0, 108, Zone.LINEA_APOYO)
        z.armas.append(previa.uid)
        self._activar(g, z)
        responder(g)
        # La fuente ya no es candidata, pero el Aliado oponente si: no se
        # pierde la jugada por mirar solo los portadores propios.
        self.assertIn(arma.uid, enemigo.armas)
        self.assertNotIn(arma.uid, z.armas)

    def test_c007_activa_no_ofrece_otros_aliados_propios(self):
        g, z, otro, enemigo, _arma = self._montar_activada(9472)
        self._activar(g, z)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {z.uid, enemigo.uid})
        self.assertNotIn(otro.uid, e.candidatos)

    def test_c007_activa_una_vez_por_turno(self):
        g, z, _otro, _enemigo, _arma = self._montar_activada(9473, rival=False)
        self._activar(g, z)
        responder(g)
        self.assertFalse(activaciones(g, z, P0))
        self.assertTrue(g.state.log.events)

    def test_c007_activa_exige_un_arma_en_la_mano(self):
        g, z, _otro, _enemigo, _arma = self._montar_activada(
            9474, rival=False, arma=False)
        self.assertFalse(activaciones(g, z, P0))

    def test_c048_es_reimpresion_completa_de_zadquiel(self):
        e = self.assert_entrada(48, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "dano_combate")
        self.assertEqual(e["activadas"][0]["programa"][0]["v"], "jugar")


if __name__ == "__main__":
    unittest.main()
