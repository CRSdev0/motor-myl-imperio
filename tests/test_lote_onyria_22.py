"""Lote 22 de Onyria (F2): nivel medio.

* 3312 Lobo Malvado.
* 3316 Blanca Nieves.
* 3317 Reina Bruja.
* 3336 Jabberwocky Desatado.
* 3343 Puertas Grandes y Pequenas.
* 3379 Don de Amma (completa)

La suite prueba el contrato de catalogo y las fichas del lote, incluida la
respuesta gratuita de #3343 a dano directo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    poner_oro_onyria, relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
ORO = 3306              # Hem Hem Real, Oro sin programa
ORO_HABILIDAD = 3014    # Drácula, Oro con habilidad
PUERTAS = 3343          # Puertas Grandes y Pequeñas
FUENTE_FIXTURE = 3109   # Semilla de Destrucción (se sustituye por un fixture)


def _activo(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria22(unittest.TestCase):
    def test_lote_22_declara_sus_fichas(self):
        for numero in (PUERTAS, 3379):
            e = entrada_de_onyria(numero)
            self.assertTrue(e["nombre"])
            self.assertTrue(e["texto"])
            self.assertTrue(e["pendiente"])

    def test_lote_22_fichas_completas(self):
        for numero in (PUERTAS, 3379):
            self.assertTrue(entrada_de_onyria(numero)["completo_carta"],
                            numero)

    # ------------------------------------------------------------ 3343
    def _fixture_dano(self, g, programa, *, jugador=P1):
        fuente = colocar_onyria(g, jugador, FUENTE_FIXTURE, Zone.MANO)
        g.habilidades[fuente.def_id] = {
            "nombre": "Fixture de dano directo",
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": programa,
            },
        }
        return fuente

    def _montar_dano_directo(self, *, atacantes=2, oro_p0=0):
        g = partida_onyria(1)
        puertas = colocar_onyria(g, P0, PUERTAS, Zone.MANO)
        for _ in range(atacantes):
            colocar_onyria(g, P1, 3052, Zone.LINEA_ATAQUE)
        neutralizar_onyria(g, def_de_onyria(3052))
        for _ in range(6):
            colocar_onyria(g, P1, 3052, Zone.CASTILLO)
        for _ in range(4):
            colocar_onyria(g, P0, 3052, Zone.CASTILLO)
        for _ in range(oro_p0):
            g.state.oro_de_prueba(P0)
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.primer_turno = False
        g.state.tp = TP.VIGILIA_LIBRE
        fuente = self._fixture_dano(
            g, [{"v": "botar", "params": {"n": 2, "a": "rival"}}])
        return g, puertas, fuente

    def _responder_con_puertas(self, g, puertas, fuente, *, sin_coste):
        g.aplicar(Action.jugar(fuente.uid))
        marco = g._marco_por_id(g.elecciones[0].marco)
        acciones = [a for a in g.respuestas_legales(P0, marco)
                    if a.uid == puertas.uid]
        if sin_coste:
            accion = next(a for a in acciones if a.sin_coste)
        else:
            accion = next(a for a in acciones if not a.sin_coste)
        g.aplicar(accion)
        responder_onyria(g)

    def test_c3343_respuesta_gratuita_previene_el_dano_directo(self):
        e = entrada_de_onyria(PUERTAS)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["destino_final"], "destierro")
        g, puertas, fuente = self._montar_dano_directo(atacantes=2)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(fuente.uid))
        marco = g._marco_por_id(g.elecciones[0].marco)
        ofrecidas = [a for a in g.respuestas_legales(P0, marco)
                     if a.uid == puertas.uid]
        self.assertTrue(any(a.sin_coste for a in ofrecidas))
        self.assertTrue(any(not a.sin_coste for a in ofrecidas))
        g.aplicar(next(a for a in ofrecidas if a.sin_coste))
        responder_onyria(g)
        self.assertIs(puertas.zona, Zone.DESTIERRO)
        # El dano directo de 2 al Castillo de P0 se reduce a 0.
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)
        self.assertTrue(any(ev.tipo == "dano_prevenido_por_escudo"
                            for ev in g.state.log.events))
        # P1 Bota 2 por cada Aliado en SU Linea de Ataque: 2 Aliados -> 4.
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)
        evento = next(ev for ev in g.state.log.events
                      if ev.tipo == "carta_jugada" and ev.datos.get("carta")
                      == puertas.uid)
        self.assertTrue(evento.datos.get("sin_pagar_coste"))

    def test_c3343_jugada_normal_paga_coste_y_bota_por_atacantes(self):
        g, puertas, fuente = self._montar_dano_directo(atacantes=1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        jugar_onyria(g, puertas)
        responder_onyria(g)
        self.assertIs(puertas.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 4)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)
        self.assertTrue(g.state.jugadores[P0].escudos_dano)

    def test_c3343_sin_dano_directo_no_hay_respuesta_gratuita(self):
        g = partida_onyria(1)
        puertas = colocar_onyria(g, P0, PUERTAS, Zone.MANO)
        g.state.oro_de_prueba(P0)
        fuente = self._fixture_dano(
            g, [{"v": "mirar", "params": {
                "zona": "mano", "de": "rival", "todas": True}}])
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.primer_turno = False
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P1)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(fuente.uid))
        # Sin dano directo (`botar`), Puertas no abre Paso D (ni con Oro).
        self.assertFalse(g.elecciones)
        self.assertIs(puertas.zona, Zone.MANO)

    def test_c3343_el_escudo_caduca_al_final_del_turno(self):
        g = partida_onyria(1)
        puertas = colocar_onyria(g, P0, PUERTAS, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.primer_turno = False
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_onyria(g, puertas)
        responder_onyria(g)
        self.assertTrue(g.state.jugadores[P0].escudos_dano)
        for _ in range(3):
            colocar_onyria(g, P0, 3052, Zone.CASTILLO)
        g.state.turno += 1
        E.botar(g, P1, n=1, a="rival")
        self.assertFalse(any(ev.tipo == "dano_prevenido_por_escudo"
                             for ev in g.state.log.events))

    # ------------------------------------------------------------ 3312
    def _lobo_en_juego(self, g):
        lobo = colocar_onyria(g, P0, 3312, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        return lobo, aliado

    def _cementerios(self, g, n=2):
        return [colocar_onyria(g, P1, 3052, Zone.CEMENTERIO)
                for _ in range(n)]

    def test_c3312_etb_roba_dos_y_descarta_una(self):
        e = entrada_de_onyria(3312)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        lobo = colocar_onyria(g, P0, 3312, Zone.MANO)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        relleno_onyria(g, P0, Zone.CASTILLO, 3)
        jugar_onyria(g, lobo)
        responder_onyria(g)
        self.assertIs(lobo.zona, Zone.LINEA_DEFENSA)
        # Jugar -1, robar +2 y descartar -1: la Mano queda igual.
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 1)

    def test_c3312_gana_fuerza_destierra_hasta_dos_del_cementerio(self):
        g = partida_onyria(1)
        lobo, aliado = self._lobo_en_juego(g)
        cementerio = self._cementerios(g)
        E.modificar_fuerza(g, P0, carta=aliado.uid, n=2, signo="gana",
                           duracion="turno", fuente=lobo)
        responder_onyria(g, opcion="cementerio_rival",
                         elegir=[c.uid for c in cementerio])
        for carta in cementerio:
            self.assertIs(carta.zona, Zone.DESTIERRO)

    def test_c3312_solo_dispara_por_aliados_propios_que_ganan(self):
        g = partida_onyria(1)
        lobo, _aliado = self._lobo_en_juego(g)
        rival = colocar_onyria(g, P1, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        E.modificar_fuerza(g, P1, carta=rival.uid, n=2, signo="gana",
                           duracion="turno", fuente=lobo)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(
            [e for e in g.state.log.events if e.tipo == "gana_fuerza_dispara"],
            [])

    def test_c3312_limite_dos_por_turno(self):
        g = partida_onyria(1)
        lobo, aliado = self._lobo_en_juego(g)
        cementerio = self._cementerios(g, 6)
        for i in range(2):
            E.modificar_fuerza(g, P0, carta=aliado.uid, n=2, signo="gana",
                               duracion="turno", fuente=lobo)
            responder_onyria(g, opcion="cementerio_rival",
                             elegir=[cementerio[i * 2].uid,
                                     cementerio[i * 2 + 1].uid])
        self.assertEqual(
            sum(1 for e in g.state.log.events if e.tipo == "gana_fuerza_dispara"),
            2)
        E.modificar_fuerza(g, P0, carta=aliado.uid, n=2, signo="gana",
                           duracion="turno", fuente=lobo)
        self.assertEqual(g.elecciones, [])

    # ------------------------------------------------------------ 3316
    def _blanca_con_aliado(self, g):
        blanca = colocar_onyria(g, P0, 3316, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        return blanca, otro

    def test_c3316_etb_baraja_hasta_un_aliado(self):
        e = entrada_de_onyria(3316)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        blanca = colocar_onyria(g, P0, 3316, Zone.MANO)
        otro = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        jugar_onyria(g, blanca)
        responder_onyria(g, elegir=[otro.uid])
        self.assertIs(blanca.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otro.zona, Zone.CASTILLO)

    def test_c3316_salida_juega_aliado_con_descuento(self):
        g = partida_onyria(1)
        _blanca, otro = self._blanca_con_aliado(g)
        mano = colocar_onyria(g, P0, 3128, Zone.MANO)  # coste 1
        neutralizar_onyria(g, def_de_onyria(3128))
        g.state.oro_de_prueba(P0)
        E.destruir(g, P0, carta=otro.uid, a="propio")
        responder_onyria(g, elegir=[mano.uid])
        self.assertIs(mano.zona, Zone.LINEA_DEFENSA)
        # Coste 1 reducido a 0: el Oro de prueba sigue en la Reserva.
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 1)

    def test_c3316_dano_juega_aliado_de_la_mano(self):
        g = partida_onyria(1)
        self._blanca_con_aliado(g)
        mano = colocar_onyria(g, P0, 3128, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(3128))
        g.state.oro_de_prueba(P0)
        g.disparar_observadores_dano_aliado(P0)
        responder_onyria(g, elegir=[mano.uid])
        self.assertIs(mano.zona, Zone.LINEA_DEFENSA)

    def test_c3316_limite_compartido_entre_salida_y_dano(self):
        g = partida_onyria(1)
        _blanca, otro = self._blanca_con_aliado(g)
        mano = colocar_onyria(g, P0, 3128, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(3128))
        g.state.oro_de_prueba(P0)
        E.destruir(g, P0, carta=otro.uid, a="propio")
        responder_onyria(g, elegir=[mano.uid])
        self.assertIs(mano.zona, Zone.LINEA_DEFENSA)
        g.disparar_observadores_dano_aliado(P0)
        self.assertEqual(g.elecciones, [])

    # ------------------------------------------------------------ 3317
    def test_c3317_etb_destierra_hasta_cost_3_y_roba_dos(self):
        e = entrada_de_onyria(3317)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        reina = colocar_onyria(g, P0, 3317, Zone.MANO)
        victima = colocar_onyria(g, P1, 3052, Zone.LINEA_DEFENSA)  # coste 2
        neutralizar_onyria(g, def_de_onyria(3052))
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        relleno_onyria(g, P0, Zone.CASTILLO, 3)
        jugar_onyria(g, reina)
        responder_onyria(g, elegir=[victima.uid])
        self.assertIs(reina.zona, Zone.LINEA_DEFENSA)
        self.assertIs(victima.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 1)

    def test_c3317_previene_efecto_oponente_destruyendo_un_aliado(self):
        g = partida_onyria(1)
        reina = colocar_onyria(g, P0, 3317, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        sacrificio = colocar_onyria(g, P0, 3128, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        neutralizar_onyria(g, def_de_onyria(3128))
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        jugar_onyria(g, danza)
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        ventana = g.elecciones[0]
        marco = g._marco_por_id(ventana.marco)
        accion = next(a for a in g.respuestas_legales(P0, marco)
                      if a.uid == reina.uid and a.uids == (sacrificio.uid,))
        g.aplicar(accion)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertIn("accion_prevenida",
                      [e.tipo for e in g.state.log.events])

    def test_c3317_sin_prevencion_el_objetivo_se_destruye(self):
        g = partida_onyria(1)
        objetivo = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        jugar_onyria(g, danza)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 3336
    def test_c3336_destierra_aliado_y_genera_oro_para_jugar(self):
        e = entrada_de_onyria(3336)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        jab = colocar_onyria(g, P0, 3336, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)  # coste 2
        neutralizar_onyria(g, def_de_onyria(3052))
        activar_onyria(g, jab, 0, aliado.uid)
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        p0 = g.state.jugadores[P0]
        self.assertEqual(p0.oro_virtual, 2)
        self.assertEqual(
            [(c.cantidad, c.restriccion.accion)
             for c in p0.creditos_oro_virtual], [(2, "jugar_carta")])

    def test_c3336_opcion_robar_tres_y_descartar_una(self):
        g = partida_onyria(1)
        jab = colocar_onyria(g, P0, 3336, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        relleno_onyria(g, P0, Zone.CASTILLO, 5)
        activar_onyria(g, jab, 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)

    def test_c3336_opcion_buscar_aliado_en_el_castillo(self):
        g = partida_onyria(2)
        jab = colocar_onyria(g, P0, 3336, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, 3052, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(3052))
        activar_onyria(g, jab, 2)
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c3336_la_eleccion_de_opcion_se_agota_por_turno(self):
        g = partida_onyria(1)
        jab = colocar_onyria(g, P0, 3336, Zone.LINEA_DEFENSA)
        relleno_onyria(g, P0, Zone.CASTILLO, 5)
        activar_onyria(g, jab, 1)
        self.assertTrue(activaciones_onyria(g, jab))
        self.assertNotIn(
            1, [a.objetivo for a in activaciones_onyria(g, jab)])
        self.assertNotIn(
            2, [a.objetivo for a in activaciones_onyria(g, jab)])

    # ------------------------------------------------------------ 3379
    def test_c3379_segundo_oro_rival_lo_pone_en_oro_pagado(self):
        e = entrada_de_onyria(3379)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        don = colocar_onyria(g, P0, 3379, Zone.MANO)
        primero = colocar_onyria(g, P1, ORO, Zone.MANO)
        poner_oro_onyria(g, primero)
        self.assertIs(don.zona, Zone.MANO)
        segundo = colocar_onyria(g, P1, ORO, Zone.MANO)
        poner_oro_onyria(g, segundo)
        responder_onyria(g, aceptar=True)
        self.assertIs(don.zona, Zone.ORO_PAGADO)

    def test_c3379_activada_destierra_oro_con_habilidad_y_busca_oro(self):
        g = partida_onyria(1)
        don = colocar_onyria(g, P0, 3379, Zone.ORO_PAGADO)
        con_habilidad = colocar_onyria(g, P0, ORO_HABILIDAD, Zone.RESERVA_ORO)
        buscado = colocar_onyria(g, P0, ORO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, don, 0, con_habilidad.uid, buscado.uid)
        self.assertIs(con_habilidad.zona, Zone.DESTIERRO)
        self.assertIs(buscado.zona, Zone.RESERVA_ORO)


if __name__ == "__main__":
    unittest.main()
