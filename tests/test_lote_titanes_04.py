"""Pruebas dirigidas del Lote 04 (Fase F0) de Kaiju vs Mecha: Titanes.

Cartas cubiertas (8 diseños únicos, 9 fichas):
- #4249 Mano de Destrucción
- #4300 Guerrillero Rodríguez
- #4005 / #4035 Diadema Celestial
- #4028 Supremacía Kaiju
- #4271 Conde Drácula
- #4032 Cañón Helios
- #4052 Colapso Global
- #4274 Jabberwocky
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import Action, CardInst, CardType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.plantilla_titanes import (  # noqa: E402
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    eventos_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
    poner_oro_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_de_coste(g, jugador: int, zona: Zone, coste: int) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ALIADO)
        if x.coste_oro == coste
    )
    neutralizar_titanes(g, d)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


def _talisman_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return relleno_titanes(g, jugador, zona, 1, tipo=CardType.TALISMAN)[0]


def _equipar_arma(portador: CardInst, arma: CardInst) -> None:
    if arma.uid not in portador.armas:
        portador.armas.append(arma.uid)


class LoteTitanes04(PlantillaTitanes):

    # ---- #4249 Mano de Destrucción ---------------------------------------
    def test_c4249_convierte_oro_oponente_o_destierra_coste4(self):
        self.assert_entrada(4249, completo_carta=True)
        g = partida_titanes(seed=401)
        mano = colocar_titanes(g, 0, 4249, Zone.MANO)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        jugar_titanes(g, mano)
        responder_titanes(g, opcion="desterrar", elegir=[rival2.uid])
        self.assertIs(rival2.zona, Zone.DESTIERRO)
        self.assertIs(mano.zona, Zone.CEMENTERIO)

    def test_c4249_activada_cementerio_busca_oro_a_pagado(self):
        g = partida_titanes(seed=402)
        mano = colocar_titanes(g, 0, 4249, Zone.CEMENTERIO)
        oro_cast = _oro_inerte(g, 0, Zone.CASTILLO)
        g.state.jugadores[0].oro_puesto_este_turno = False
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE

        activar_titanes(g, mano, 0, elegir=[oro_cast.uid])
        self.assertIs(mano.zona, Zone.DESTIERRO)
        self.assertIs(oro_cast.zona, Zone.ORO_PAGADO)

    # ---- #4300 Guerrillero Rodríguez -------------------------------------
    def test_c4300_etb_roba_una_carta(self):
        self.assert_entrada(4300, completo_carta=True)
        g = partida_titanes(seed=403)
        guerr = colocar_titanes(g, 0, 4300, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        jugar_titanes(g, guerr)
        responder_titanes(g)
        self.assertIs(guerr.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4300_inmune_a_oros_oponentes(self):
        g = partida_titanes(seed=404)
        guerr = colocar_titanes(g, 0, 4300, Zone.LINEA_DEFENSA)
        oro_rival = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        oro_propio = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        self.assertFalse(g.puede_ser_afectado(guerr, oro_rival, registrar=False)[0])
        self.assertTrue(g.puede_ser_afectado(guerr, oro_propio, registrar=False)[0])

    def test_c4300_solo_se_puede_poner_en_juego_desde_mano(self):
        g = partida_titanes(seed=405)
        colocar_titanes(g, 0, 4300, Zone.LINEA_DEFENSA)
        # Intentar jugar Horda Tenebris (Exhumar) desde el Cementerio no debe ser legal
        horda = colocar_titanes(g, 1, 4276, Zone.CEMENTERIO)
        g.state.oro_de_prueba(1)
        g.state.oro_de_prueba(1)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        jugables = [
            a for a in g.acciones_legales(1)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == horda.uid
        ]
        self.assertEqual(jugables, [])

    # ---- #4005 y #4035 Diadema Celestial ---------------------------------
    def _test_diadema_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        diadema = colocar_titanes(g, 0, numero, Zone.MANO)
        aliado = _aliado_de_coste(g, 0, Zone.CASTILLO, 1)
        tal = _talisman_inerte(g, 0, Zone.CASTILLO)

        poner_oro_titanes(g, diadema)
        responder_titanes(g)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(tal.zona, Zone.MANO)

    def _test_diadema_continuas(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        bloqueador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(bloqueador)
        atacante = _aliado_de_coste(g, 1, Zone.LINEA_ATAQUE, 1)
        g.bloqueos = {bloqueador.uid: atacante.uid}
        self.assertEqual(g.fuerza_efectiva(bloqueador), f_base + 1)

    def _test_diadema_escudo_dano(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        # Poner Diadema en el tope del Castillo + 3 cartas debajo
        diadema = colocar_titanes(g, 0, numero, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        # Botar 4 por daño: al botar Diadema deja de botar y se Destierra
        g.state.botar_castillo(0, 4, es_dano=True)
        self.assertIs(diadema.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 3)

    def test_c4005_etb_muestra_aliado_y_talisman(self):
        self._test_diadema_etb(4005, 406)

    def test_c4005_continua_bloqueadores_ganan_fuerza(self):
        self._test_diadema_continuas(4005, 407)

    def test_c4005_escudo_dano_detiene_botar_y_destierra(self):
        self._test_diadema_escudo_dano(4005, 408)

    def test_c4035_etb_muestra_aliado_y_talisman(self):
        self._test_diadema_etb(4035, 409)

    def test_c4035_continua_bloqueadores_ganan_fuerza(self):
        self._test_diadema_continuas(4035, 410)

    def test_c4035_escudo_dano_detiene_botar_y_destierra(self):
        self._test_diadema_escudo_dano(4035, 411)

    # ---- #4028 Supremacía Kaiju ------------------------------------------
    def test_c4028_destierra_reparte_cementerios_busca_y_silencia_proximo_oro(self):
        self.assert_entrada(4028, completo_carta=True)
        g = partida_titanes(seed=412)
        sup = colocar_titanes(g, 0, 4028, Zone.MANO)
        cem = relleno_titanes(g, 1, Zone.CEMENTERIO, 2)
        cast = relleno_titanes(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, sup)
        responder_titanes(g, elegir=[cem[0].uid, cem[1].uid, cast[0].uid])
        self.assertIs(sup.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        # El próximo Oro que ponga en juego J1 entra sin habilidad por el turno
        oro_rival = colocar_titanes(g, 1, 4268, Zone.MANO)
        poner_oro_titanes(g, oro_rival)
        responder_titanes(g)
        self.assertTrue(C.silenciada(g, oro_rival))

    # ---- #4271 Conde Drácula ---------------------------------------------
    def test_c4271_etb_mira_cuatro_mano_cementerio_baraja(self):
        self.assert_entrada(4271, completo_carta=True)
        g = partida_titanes(seed=413)
        dracula = colocar_titanes(g, 0, 4271, Zone.MANO)
        cast = relleno_titanes(g, 0, Zone.CASTILLO, 4)

        jugar_titanes(g, dracula)
        responder_titanes(g, elegir=[cast[0].uid, cast[1].uid])
        self.assertIs(dracula.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c4271_activada_desterrarlo_anula_talisman_coste2(self):
        g = partida_titanes(seed=414)
        dracula = colocar_titanes(g, 1, 4271, Zone.LINEA_DEFENSA)
        # J0 juega Cienpiés-SP? No, juega Golpe Solar o Visión Heroica (coste 1 <= 2)
        vision = colocar_titanes(g, 0, 4266, Zone.MANO)
        rival1 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        jugar_titanes(g, vision)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 1:
                cands = [
                    a for a in g.acciones_legales(1)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == dracula.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                clave = "barajar" if "barajar" in e.opciones else e.opciones[0]
                g.aplicar(Action.elegir_opcion(clave))
            else:
                pref = [rival1.uid] if rival1.uid in e.candidatos else list(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(tuple(pref)))
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g)
        self.assertIs(dracula.zona, Zone.DESTIERRO)
        self.assertIs(rival1.zona, Zone.LINEA_DEFENSA)

    # ---- #4032 Cañón Helios ----------------------------------------------
    def test_c4032_continua_portador_fuerza_y_furia(self):
        self.assert_entrada(4032, completo_carta=True)
        g = partida_titanes(seed=415)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(portador)
        helios = colocar_titanes(g, 0, 4032, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, helios)
        self.assertEqual(g.fuerza_efectiva(portador), f_base + 2)
        self.assertTrue(g.es_con_furia(portador))

    def test_c4032_etb_roba_dos(self):
        g = partida_titanes(seed=416)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        helios = colocar_titanes(g, 0, 4032, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)

        jugar_titanes(g, helios, objetivo=portador.uid)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4032_al_atacar_fija_bloqueador_oponente(self):
        g = partida_titanes(seed=417)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        helios = colocar_titanes(g, 0, 4032, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, helios)
        defensor_rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar((portador.uid,)))
        responder_titanes(g, elegir=[defensor_rival.uid])
        self.assertTrue(
            eventos_titanes(g, "bloqueo_forzado")
            or getattr(g, "bloqueos_forzados", None)
            or defensor_rival.efectos_temporales
        )

    def test_c4032_activada_desterrarlo_anula_talisman(self):
        g = partida_titanes(seed=418)
        portador = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        helios = colocar_titanes(g, 1, 4032, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, helios)
        vision = colocar_titanes(g, 0, 4266, Zone.MANO)

        jugar_titanes(g, vision)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 1:
                cands = [
                    a for a in g.acciones_legales(1)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == helios.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                clave = "barajar" if "barajar" in e.opciones else e.opciones[0]
                g.aplicar(Action.elegir_opcion(clave))
            else:
                pref = [portador.uid] if portador.uid in e.candidatos else list(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(tuple(pref)))
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g)
        self.assertIs(helios.zona, Zone.DESTIERRO)
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)

    # ---- #4052 Colapso Global --------------------------------------------
    def test_c4052_previene_busqueda_oponente_y_roba_una(self):
        self.assert_entrada(4052, completo_carta=True)
        g = partida_titanes(seed=419)
        colapso = colocar_titanes(g, 1, 4052, Zone.MANO)
        g.state.oro_de_prueba(1)
        relleno_titanes(g, 1, Zone.CASTILLO, 2)
        # J0 juega Trempilcahue en modo buscar
        tremp = colocar_titanes(g, 0, 4279, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        jugar_titanes(g, tremp)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 1:
                cands = [
                    a for a in g.acciones_legales(1)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == colapso.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                clave = "buscar" if "buscar" in e.opciones else e.opciones[0]
                g.aplicar(Action.elegir_opcion(clave))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g)
        self.assertIs(colapso.zona, Zone.CEMENTERIO)
        # J1 robó 1 por Colapso Global
        self.assertEqual(len(g.state.jugadores[1].mano), 1)
        # J0 no pudo buscar (solo robó 1 de la segunda parte de Trempilcahue)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    # ---- #4274 Jabberwocky -----------------------------------------------
    def test_c4274_reduce_coste_sin_aliados_coste1(self):
        self.assert_entrada(4274, completo_carta=True)
        g = partida_titanes(seed=420)
        jabb = colocar_titanes(g, 0, 4274, Zone.MANO)
        relleno_titanes(g, 1, Zone.CASTILLO, 2)
        # Sin Aliados de coste <= 1, Jabberwocky cuesta 1 en vez de 2
        g.state.oro_de_prueba(0)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        jugables = [
            a for a in g.acciones_legales(0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == jabb.uid
        ]
        self.assertTrue(jugables)

    def test_c4274_no_anulable(self):
        g = partida_titanes(seed=421)
        jabb = colocar_titanes(g, 0, 4274, Zone.MANO)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        relleno_titanes(g, 1, Zone.CASTILLO, 2)

        jugar_titanes(g, jabb)
        responder_titanes(g)
        self.assertIs(jabb.zona, Zone.LINEA_DEFENSA)
        self.assertIs(cienpies.zona, Zone.MANO)

    def test_c4274_etb_convierte_tope_castillo_rival_en_oro_pagado(self):
        g = partida_titanes(seed=422)
        jabb = colocar_titanes(g, 0, 4274, Zone.MANO)
        tope = _aliado_de_coste(g, 1, Zone.CASTILLO, 2)

        jugar_titanes(g, jabb)
        responder_titanes(g)
        self.assertIs(tope.zona, Zone.ORO_PAGADO)
        self.assertEqual(tope.controller, 0)
        self.assertIs(g.state.tipo_efectivo(tope), CardType.ORO)

    def test_c4274_al_atacar_convierte_tope_castillo_rival_en_oro_pagado(self):
        g = partida_titanes(seed=423)
        jabb = colocar_titanes(g, 0, 4274, Zone.LINEA_DEFENSA)
        jabb.turno_entrada_juego = 0
        tope = _aliado_de_coste(g, 1, Zone.CASTILLO, 2)

        g.state.turno = 2
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar((jabb.uid,)))
        responder_titanes(g)
        self.assertIs(tope.zona, Zone.ORO_PAGADO)
        self.assertEqual(tope.controller, 0)


if __name__ == "__main__":
    unittest.main()
