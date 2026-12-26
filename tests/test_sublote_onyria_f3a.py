"""Sublote F3-A de Onyria: economía de Oros, búsqueda y muestra de Castillo.

Cubre los 12 diseños únicos (19 fichas con variantes):
* 3016 / 3035 Alicia en el País de las Maravillas (Oro)
* 3021 Shub-Niggurath (Aliado)
* 3046 Gusano Blanco (Aliado)
* 3055 Ahab (Aliado)
* 3079 / 3119 / 3218 Veinte Mil Leguas de Viaje Submarino (Oro)
* 3088 / 3187 Duque Glauru (Aliado)
* 3092 / 3191 Ithaqua (Aliado)
* 3118 / 3217 El Cuervo y Otros Poemas (Oro)
* 3159 / 3258 La Isla del Doctor Moreau (Oro)
* 3266 Veela (Aliado)
* 3283 Desafío del Ingenio (Talismán)
* 3369 Necronomicon (Oro)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    poner_oro_onyria, responder_onyria, relleno_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306          # Oro sin habilidad
ALIADO_C1 = 3055        # Ahab (Aliado coste 1)
ALIADO_C2 = 3136        # Ismael (Aliado coste 2)
ALIADO_C3 = 3046        # Gusano Blanco (Aliado coste 3)
ALIADO_C4 = 3130        # Kib (Aliado coste 5; > 2 para Veela)
TOTEM_C1 = 3157         # Ciudad sin Nombre (Tótem coste 1)
TOTEM_C2 = 3075         # Antártica (Tótem coste 2)

FICHAS_F3A = (
    3016, 3035, 3021, 3046, 3055,
    3079, 3119, 3218, 3088, 3187,
    3092, 3191, 3118, 3217, 3159, 3258,
    3266, 3283, 3369,
)


def _vigilia(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _decl_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    return decls[idx] if isinstance(idx, int) and 0 <= idx < len(decls) else {}

def _clave_de(g, fuente, acc):
    return _decl_de(g, fuente, acc).get("clave")

def _opcion_de(g, fuente, acc):
    return _decl_de(g, fuente, acc).get("opcion")

def _activar(g, jugador, fuente, clave, *, opcion=None, objetivos=None, seleccion=None):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave and (opcion is None or _opcion_de(g, fuente, a) == opcion)
    ]
    if not acts:
        decls = g._activadas_de(fuente)
        motivos = []
        for idx, d in enumerate(decls):
            ok, mot, _ = g._evaluar_activacion(fuente, d.get("clave", ""), d, jugador=jugador)
            motivos.append((d.get("clave"), d.get("opcion"), ok, mot))
        raise AssertionError(f"No se encontró activación {clave!r} (opcion={opcion!r}) para #{fuente.def_id}; eval={motivos}")
    acc = acts[0]
    if seleccion is not None:
        from dataclasses import replace as _replace
        acc = _replace(acc, uids=tuple(seleccion))
    g.aplicar(acc)
    if objetivos is not None and g.elecciones:
        responder_onyria(g, elegir=list(objetivos))


def _resolver_elecciones_primera(g, max_pasos=40):
    responder_onyria(g, limite=max_pasos)


class SubloteOnyriaF3A(unittest.TestCase):
    def test_f3a_declara_todas_las_fichas_completas(self):
        for numero in FICHAS_F3A:
            e = entrada_de_onyria(numero)
            self.assertTrue(e["nombre"], numero)
            self.assertTrue(e["texto"], numero)
            self.assertTrue(e["completo_carta"], numero)

    # ========================================================== 3016 / 3035
    def _test_alicia_desde_mano(self, numero):
        g = partida_onyria(1)
        _vigilia(g, P0)
        alicia = colocar_onyria(g, P0, numero, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P1)
        _activar(g, P0, alicia, "activada:alicia_oro_poner_desde_mano")
        self.assertIs(alicia.zona, Zone.ORO_PAGADO)
        self.assertEqual(alicia.controller, P0)
        # No consumió la puesta manual de Oro del turno
        oro_mano = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        poner_oro_onyria(g, oro_mano)
        self.assertIs(oro_mano.zona, Zone.RESERVA_ORO)

        # Inválido: si P0 controla más Oros que P1 no puede activar desde mano
        g2 = partida_onyria(2)
        _vigilia(g2, P0)
        alicia2 = colocar_onyria(g2, P0, numero, Zone.MANO)
        g2.state.oro_de_prueba(P0)
        g2.state.oro_de_prueba(P0)
        g2.state.oro_de_prueba(P1)
        acts = [a for a in activaciones_onyria(g2, alicia2, P0)
                if _clave_de(g2, alicia2, a) == "activada:alicia_oro_poner_desde_mano"]
        self.assertEqual(acts, [])

    def _test_alicia_modal(self, numero):
        # Rama 1: Robar 3 y Barajar 2 de mano
        g = partida_onyria(3)
        _vigilia(g, P0)
        alicia = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        g.state.oro_de_prueba(P0)
        relleno_onyria(g, P0, Zone.CASTILLO, 6, tipo=CardType.ORO)
        mano_ini = len(g.state.jugadores[P0].mano)
        cast_ini = len(g.state.jugadores[P0].castillo)
        _activar(g, P0, alicia, "activada:alicia_oro_robar_o_jugar",
                 opcion="robar_barajar")
        _resolver_elecciones_primera(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_ini + 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), cast_ini - 1)

        # Rama 2: Jugar Arma/Tótem reduciendo coste en 1 hasta 0
        g2 = partida_onyria(4)
        _vigilia(g2, P0)
        alicia2 = colocar_onyria(g2, P0, numero, Zone.RESERVA_ORO)
        g2.state.oro_de_prueba(P0)
        totem = colocar_onyria(g2, P0, TOTEM_C2, Zone.MANO)
        neutralizar_onyria(g2, def_de_onyria(TOTEM_C2))
        _activar(g2, P0, alicia2, "activada:alicia_oro_robar_o_jugar",
                 opcion="jugar_arma_totem")
        _resolver_elecciones_primera(g2)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_alicia_no_ofrece_sin_candidata_o_sin_oro_restante(self):
        for numero in (3016, 3035):
            for con_totem in (False, True):
                with self.subTest(numero=numero, con_totem=con_totem):
                    g = partida_onyria(9)
                    _vigilia(g, P0)
                    alicia = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
                    if con_totem:
                        colocar_onyria(g, P0, TOTEM_C2, Zone.MANO)
                    relleno_onyria(g, P0, Zone.CASTILLO, 6, tipo=CardType.ORO)
                    opciones = {
                        g._activadas_de(alicia)[a.objetivo].get("opcion")
                        for a in activaciones_onyria(g, alicia, P0)
                        if _clave_de(g, alicia, a)
                        == "activada:alicia_oro_robar_o_jugar"
                    }
                    self.assertEqual(opciones, {"robar_barajar"})

    def test_alicia_no_cobra_por_accion_obsoleta_sin_portador(self):
        g = partida_onyria(9)
        _vigilia(g, P0)
        alicia = colocar_onyria(g, P0, 3016, Zone.RESERVA_ORO)
        arma = colocar_onyria(g, P0, 3012, Zone.MANO)  # Estaca
        g.state.oro_de_prueba(P0)
        idx = next(i for i, d in enumerate(g._activadas_de(alicia))
                   if d.get("opcion") == "jugar_arma_totem")
        a = Action.habilidad(alicia.uid, objetivo=idx)
        self.assertNotIn(a, g.acciones_legales(P0))
        with self.assertRaisesRegex(GameError, "no hay carta legal que jugar"):
            g.aplicar(a)
        self.assertIs(alicia.zona, Zone.RESERVA_ORO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertFalse(alicia.habilidades_usadas)

    def test_alicia_puede_jugar_totem_coste_uno_con_ultimo_oro(self):
        g = partida_onyria(13)
        _vigilia(g, P0)
        alicia = colocar_onyria(g, P0, 3016, Zone.RESERVA_ORO)
        # París #3074 cuesta 1; el antiguo alias TOTEM_C1 no lo hace.
        self.assertEqual(def_de_onyria(3074).coste_oro, 1)
        totem = colocar_onyria(g, P0, 3074, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(3074))
        _activar(g, P0, alicia, "activada:alicia_oro_robar_o_jugar",
                 opcion="jugar_arma_totem")
        _resolver_elecciones_primera(g)
        self.assertIs(alicia.zona, Zone.ORO_PAGADO)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_c3016_poner_desde_mano(self):
        self._test_alicia_desde_mano(3016)

    def test_c3016_modal_robar_o_jugar(self):
        self._test_alicia_modal(3016)

    def test_c3035_poner_desde_mano(self):
        self._test_alicia_desde_mano(3035)

    def test_c3035_modal_robar_o_jugar(self):
        self._test_alicia_modal(3035)

    # ========================================================== 3021
    def test_c3021_modal_baraja_o_bota(self):
        # Rama barajar coste <= 3
        g = partida_onyria(5)
        _vigilia(g, P0)
        shub = colocar_onyria(g, P0, 3021, Zone.LINEA_DEFENSA)
        obj = colocar_onyria(g, P1, ALIADO_C3, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_C3))
        _activar(g, P0, shub, "activada:shub_baraja_o_bota",
                 opcion="barajar_coste_3", objetivos=[obj.uid])
        self.assertIs(obj.zona, Zone.CASTILLO)

        # Rama botar 2 por cada Aliado y/o Tótem controlado (Shub + 1 Tótem = 2 -> bota 4)
        g2 = partida_onyria(6)
        _vigilia(g2, P0)
        shub2 = colocar_onyria(g2, P0, 3021, Zone.LINEA_DEFENSA)
        colocar_onyria(g2, P0, TOTEM_C1, Zone.LINEA_APOYO)
        relleno_onyria(g2, P1, Zone.CASTILLO, 8, tipo=CardType.ORO)
        _activar(g2, P0, shub2, "activada:shub_baraja_o_bota",
                 opcion="botar_por_aliados_totems")
        self.assertEqual(len(g2.state.jugadores[P1].cementerio), 4)

    def test_c3021_genera_oro_totem_y_roba(self):
        g = partida_onyria(7)
        _vigilia(g, P0)
        shub = colocar_onyria(g, P0, 3021, Zone.LINEA_DEFENSA)
        relleno_onyria(g, P0, Zone.CASTILLO, 4, tipo=CardType.ORO)
        mano_ini = len(g.state.jugadores[P0].mano)
        _activar(g, P0, shub, "activada:shub_genera_oro_totem_roba")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_ini + 1)
        t2 = colocar_onyria(g, P0, TOTEM_C2, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(TOTEM_C2))
        g.state.oro_de_prueba(P0)  # 1 físico + 1 virtual = 2
        jugar_onyria(g, t2)
        self.assertIs(t2.zona, Zone.LINEA_APOYO)

    # ========================================================== 3046
    def test_c3046_pone_oro_y_dispara_bota_tres(self):
        g = partida_onyria(8)
        _vigilia(g, P0)
        gusano = colocar_onyria(g, P0, 3046, Zone.LINEA_DEFENSA)
        oro_cem = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        relleno_onyria(g, P1, Zone.CASTILLO, 15, tipo=CardType.ORO)
        _activar(g, P0, gusano, "activada:gusano_blanco_pone_oro",
                 opcion="desde_cementerio")
        _resolver_elecciones_primera(g)
        self.assertIs(oro_cem.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 3)
        # No consumió el Oro manual de Vigilia -> poner Oro manual dispara 2da vez (total 6)
        oro_m = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        poner_oro_onyria(g, oro_m)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 6)

    def test_c3046_tope_tres_veces_por_turno(self):
        g = partida_onyria(9)
        _vigilia(g, P0)
        colocar_onyria(g, P0, 3046, Zone.LINEA_DEFENSA)
        relleno_onyria(g, P1, Zone.CASTILLO, 15, tipo=CardType.ORO)
        for _ in range(4):
            oro = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
            g.state.mover(oro, Zone.RESERVA_ORO); g._registrar_y_disparar_etb(oro)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 9)

    # ========================================================== 3055
    def test_c3055_etb_busca_aliado_no_ahab(self):
        g = partida_onyria(10)
        _vigilia(g, P0)
        ahab = colocar_onyria(g, P0, 3055, Zone.MANO)
        otro_ahab = colocar_onyria(g, P0, 3055, Zone.CASTILLO)
        kib = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_onyria(g, ahab)
        _resolver_elecciones_primera(g)
        self.assertIs(kib.zona, Zone.MANO)
        self.assertIs(otro_ahab.zona, Zone.CASTILLO)

    def test_c3055_agrupa_oro_con_historial_combinado(self):
        g = partida_onyria(11)
        _vigilia(g, P0)
        ahab = colocar_onyria(g, P0, 3055, Zone.LINEA_DEFENSA)
        oro_pag = colocar_onyria(g, P0, ORO_SIN, Zone.ORO_PAGADO)
        self.assertEqual(
            [a for a in activaciones_onyria(g, ahab, P0) if _clave_de(g, ahab, a) == "activada:ahab_agrupa_oro"],
            [],
        )
        dummy = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        g.state.registrar_historial(P1, "jugada", inst=dummy, tipo_carta="aliado")
        self.assertEqual(
            [a for a in activaciones_onyria(g, ahab, P0) if _clave_de(g, ahab, a) == "activada:ahab_agrupa_oro"],
            [],
        )
        g.state.registrar_historial(P1, "habilidad", inst=dummy, tipo_carta="aliado")
        _activar(g, P0, ahab, "activada:ahab_agrupa_oro")
        self.assertIs(oro_pag.zona, Zone.RESERVA_ORO)

    # ========================================================== 3079 / 3119 / 3218
    def _test_veinte_mil_etb(self, numero):
        g = partida_onyria(12)
        _vigilia(g, P0)
        oro = colocar_onyria(g, P0, numero, Zone.MANO)
        colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        oro_cast = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        poner_oro_onyria(g, oro)
        self.assertIs(oro_cast.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)

    def _test_veinte_mil_vigilia(self, numero):
        # FAQ nominal Imperio: la fuente debe estar en Cementerio. Desde allí
        # puede subir esa MISMA copia u otro Oro del Cementerio propio.
        for jugador in (P0,P1):
            rival=1-jugador
            for otro in (False,True):
                g=partida_onyria(13)
                g.state.turno_de=g.state.activo=jugador
                g.state.inactivo=rival
                g.primer_turno=False
                g.state.tp=TP.AGRUPACION
                oro=colocar_onyria(g,jugador,numero,Zone.CEMENTERIO)
                g.registrar_habilidades_de(oro)
                descarte=colocar_onyria(g,jugador,ALIADO_C1,Zone.MANO)
                oro_otro=colocar_onyria(g,jugador,ORO_SIN,Zone.CEMENTERIO) if otro else oro
                ajeno=colocar_onyria(g,rival,ORO_SIN,Zone.CEMENTERIO)
                g._disparar_ventana("comienzo_vigilia")
                if otro:
                    # Aceptar disparo y coste, no sustituir el oro por el de
                    # la fuente automáticamente cuando realmente hay elección.
                    for _ in range(15):
                        if not g.elecciones:break
                        e=g.elecciones[0]
                        if e.clave.startswith("subir:"):break
                        if e.tipo.value=="respuesta":g.aplicar(Action.no_responder())
                        else:g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo or 1])))
                    self.assertTrue(g.elecciones)
                    self.assertEqual(set(g.elecciones[0].candidatos),{oro.uid,oro_otro.uid})
                    g.aplicar(Action.elegir_cartas([oro_otro.uid]))
                _resolver_elecciones_primera(g)
                self.assertIs(oro_otro.zona,Zone.MANO)
                if otro:self.assertIs(oro.zona,Zone.CEMENTERIO)
                self.assertIs(descarte.zona,Zone.CEMENTERIO)
                self.assertIs(ajeno.zona,Zone.CEMENTERIO)

            # Controles de fuente en juego, con o sin otro Oro en Cementerio.
            # No disparada, no coste pagado, ningún Oro subido.
            for zona in (Zone.RESERVA_ORO,Zone.ORO_PAGADO):
                for otro in (False,True):
                    g=partida_onyria(14)
                    g.state.turno_de=g.state.activo=jugador
                    g.state.inactivo=rival
                    g.primer_turno=False
                    g.state.tp=TP.AGRUPACION
                    fuente=colocar_onyria(g,jugador,numero,zona)
                    oro_otro=colocar_onyria(g,jugador,ORO_SIN,Zone.CEMENTERIO) if otro else None
                    descarte=colocar_onyria(g,jugador,ALIADO_C1,Zone.MANO)
                    g._disparar_ventana("comienzo_vigilia")
                    self.assertFalse(g.elecciones)
                    self.assertIs(fuente.zona,zona)
                    if oro_otro is not None:self.assertIs(oro_otro.zona,Zone.CEMENTERIO)
                    self.assertIs(descarte.zona,Zone.MANO)

    def test_c3079_etb_muestra_hasta_oro(self):
        self._test_veinte_mil_etb(3079)

    def test_c3079_vigilia_sube_oro(self):
        self._test_veinte_mil_vigilia(3079)

    def test_c3119_etb_muestra_hasta_oro(self):
        self._test_veinte_mil_etb(3119)

    def test_c3119_vigilia_sube_oro(self):
        self._test_veinte_mil_vigilia(3119)

    def test_c3218_etb_muestra_hasta_oro(self):
        self._test_veinte_mil_etb(3218)

    def test_c3218_vigilia_sube_oro(self):
        self._test_veinte_mil_vigilia(3218)

    # ========================================================== 3088 / 3187
    def _test_duque_glauru(self, numero):
        g = partida_onyria(15)
        _vigilia(g, P0)
        duque1 = colocar_onyria(g, P0, numero, Zone.MANO)
        duque2 = colocar_onyria(g, P0, numero, Zone.MANO)
        otro_aliado_mano = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        c3_a = colocar_onyria(g, P0, ALIADO_C3, Zone.CASTILLO)
        c3_b = colocar_onyria(g, P0, ALIADO_C4, Zone.CASTILLO)
        c3_c = colocar_onyria(g, P0, ALIADO_C3, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        _activar(g, P0, duque1, "activada:duque_glauru_busca_coste_3")
        # Paso B ya mostró a duque1 sin preguntar por otro_aliado_mano: la primera elección es buscar en Castillo
        self.assertTrue(g.elecciones)
        self.assertNotIn(otro_aliado_mano.uid, g.elecciones[0].candidatos)
        costes_ev = [
            ev for ev in g.state.log.events
            if ev.tipo == "coste_accion" and ev.datos.get("accion") == "mostrar"
        ]
        self.assertEqual(len(costes_ev), 1)
        self.assertEqual(costes_ev[0].datos.get("cartas"), [duque1.uid])
        mostradas_uid = [ev.datos.get("uid") for ev in g.state.log.events if ev.tipo == "mostrar_carta"]
        self.assertEqual(mostradas_uid, [duque1.uid])
        self.assertNotIn(otro_aliado_mano.uid, mostradas_uid)
        _resolver_elecciones_primera(g)
        self.assertIs(duque1.zona, Zone.MANO)
        _activar(g, P0, duque2, "activada:duque_glauru_busca_coste_3")
        _resolver_elecciones_primera(g)
        en_mano = sum(1 for c in (c3_a, c3_b, c3_c) if c.zona is Zone.MANO)
        self.assertEqual(en_mano, 2)
        self.assertEqual(
            [a for a in activaciones_onyria(g, duque1, P0) if _clave_de(g, duque1, a) == "activada:duque_glauru_busca_coste_3"],
            [],
        )
        self.assertEqual(
            [a for a in activaciones_onyria(g, duque2, P0) if _clave_de(g, duque2, a) == "activada:duque_glauru_busca_coste_3"],
            [],
        )

    def test_c3088_busca_aliado_coste_3_limite_dos(self):
        self._test_duque_glauru(3088)

    def test_c3187_busca_aliado_coste_3_limite_dos(self):
        self._test_duque_glauru(3187)

    # ========================================================== 3092 / 3191
    def _test_ithaqua_etb(self, numero):
        g = partida_onyria(16)
        _vigilia(g, P0)
        ith = colocar_onyria(g, P0, numero, Zone.MANO)
        colocar_onyria(g, P0, TOTEM_C1, Zone.LINEA_APOYO)
        a1 = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        a2 = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_C1))
        neutralizar_onyria(g, def_de_onyria(ALIADO_C2))
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_onyria(g, ith)
        responder_onyria(g, elegir=[a1.uid, a2.uid])
        barajados = sum(1 for c in (a1, a2) if c.zona is Zone.CASTILLO)
        self.assertEqual(barajados, 2)

    def _test_ithaqua_oro_totem(self, numero):
        g = partida_onyria(17)
        _vigilia(g, P0)
        ith = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        _activar(g, P0, ith, "activada:ithaqua_genera_oro_totem")
        t1 = colocar_onyria(g, P0, TOTEM_C1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(TOTEM_C1))
        jugar_onyria(g, t1)
        self.assertIs(t1.zona, Zone.LINEA_APOYO)

    def test_c3092_etb_baraja_con_totem(self):
        self._test_ithaqua_etb(3092)

    def test_c3092_genera_oro_totem(self):
        self._test_ithaqua_oro_totem(3092)

    def test_c3191_etb_baraja_con_totem(self):
        self._test_ithaqua_etb(3191)

    def test_c3191_genera_oro_totem(self):
        self._test_ithaqua_oro_totem(3191)

    # ========================================================== 3118 / 3217
    def _test_cuervo_poemas_etb(self, numero):
        g = partida_onyria(18)
        _vigilia(g, P0)
        oro = colocar_onyria(g, P0, numero, Zone.MANO)
        colocar_onyria(g, P0, ALIADO_C3, Zone.CASTILLO)
        t1 = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        poner_oro_onyria(g, oro)
        _resolver_elecciones_primera(g)
        self.assertIs(t1.zona, Zone.MANO)

    def _test_cuervo_poemas_destruye(self, numero):
        g = partida_onyria(19)
        _vigilia(g, P0)
        cuervo = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        oro_sac = colocar_onyria(g, P0, ORO_SIN, Zone.RESERVA_ORO)
        obj = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_C2))
        _activar(g, P0, cuervo, "activada:cuervo_poemas_destierra_oro_destruye",
                 seleccion=[oro_sac.uid], objetivos=[obj.uid])
        self.assertIs(oro_sac.zona, Zone.DESTIERRO)
        self.assertIs(obj.zona, Zone.CEMENTERIO)

    def test_c3118_etb_muestra_coste_1(self):
        self._test_cuervo_poemas_etb(3118)

    def test_c3118_destierra_oro_destruye_coste_2(self):
        self._test_cuervo_poemas_destruye(3118)

    def test_c3217_etb_muestra_coste_1(self):
        self._test_cuervo_poemas_etb(3217)

    def test_c3217_destierra_oro_destruye_coste_2(self):
        self._test_cuervo_poemas_destruye(3217)

    # ========================================================== 3159 / 3258
    def _test_isla_moreau_etb(self, numero):
        g = partida_onyria(20)
        _vigilia(g, P0)
        isla = colocar_onyria(g, P0, numero, Zone.MANO)
        poner_oro_onyria(g, isla)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        a4 = colocar_onyria(g, P0, ALIADO_C4, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_C4))
        jugar_onyria(g, a4)
        self.assertIs(a4.zona, Zone.LINEA_DEFENSA)

    def _test_isla_moreau_baraja_roba(self, numero):
        g = partida_onyria(21)
        _vigilia(g, P0)
        isla = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        g.state.oro_de_prueba(P0)
        c1 = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        c2 = colocar_onyria(g, P1, ORO_SIN, Zone.CEMENTERIO)
        relleno_onyria(g, P0, Zone.CASTILLO, 4, tipo=CardType.ORO)
        mano_ini = len(g.state.jugadores[P0].mano)
        _activar(g, P0, isla, "activada:isla_moreau_baraja_roba")
        _resolver_elecciones_primera(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_ini + 1)
        self.assertTrue(c1.zona is Zone.CASTILLO or c2.zona is Zone.CASTILLO)

    def test_c3159_etb_genera_oro_coste_4(self):
        self._test_isla_moreau_etb(3159)

    def test_c3159_baraja_cementerios_y_roba(self):
        self._test_isla_moreau_baraja_roba(3159)

    def test_c3258_etb_genera_oro_coste_4(self):
        self._test_isla_moreau_etb(3258)

    def test_c3258_baraja_cementerios_y_roba(self):
        self._test_isla_moreau_baraja_roba(3258)

    # ========================================================== 3266
    def test_c3266_etb_agrupa_hasta_dos_oros(self):
        g = partida_onyria(22)
        _vigilia(g, P0)
        veela = colocar_onyria(g, P0, 3266, Zone.MANO)
        o1 = colocar_onyria(g, P0, ORO_SIN, Zone.ORO_PAGADO)
        o2 = colocar_onyria(g, P0, ORO_SIN, Zone.ORO_PAGADO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_onyria(g, veela)
        _resolver_elecciones_primera(g)
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.RESERVA_ORO)

    def test_c3266_muestra_tope_castillo(self):
        g = partida_onyria(23)
        _vigilia(g, P0)
        veela = colocar_onyria(g, P0, 3266, Zone.LINEA_DEFENSA)
        tope_ok = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        _activar(g, P0, veela, "activada:veela_muestra_tope")
        _resolver_elecciones_primera(g)
        self.assertIs(tope_ok.zona, Zone.MANO)

        g2 = partida_onyria(24)
        _vigilia(g2, P0)
        veela2 = colocar_onyria(g2, P0, 3266, Zone.LINEA_DEFENSA)
        tope_no = colocar_onyria(g2, P0, ALIADO_C4, Zone.CASTILLO)
        _activar(g2, P0, veela2, "activada:veela_muestra_tope")
        _resolver_elecciones_primera(g2)
        self.assertIs(tope_no.zona, Zone.CASTILLO)

    # ========================================================== 3283
    def test_c3283_talisman_baraja_busca_roba(self):
        g = partida_onyria(25)
        _vigilia(g, P0)
        tal = colocar_onyria(g, P0, 3283, Zone.MANO)
        g.state.oro_de_prueba(P0)
        c_cem = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        aliado = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        relleno_onyria(g, P0, Zone.CASTILLO, 4, tipo=CardType.ORO)
        jugar_onyria(g, tal)
        _resolver_elecciones_primera(g)
        self.assertIs(c_cem.zona, Zone.CASTILLO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertGreaterEqual(len(g.state.jugadores[P0].mano), 3)

    def test_c3283_activada_desde_cementerio_destierra_tope(self):
        g = partida_onyria(26)
        _vigilia(g, P0)
        tal = colocar_onyria(g, P0, 3283, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        relleno_onyria(g, P1, Zone.CASTILLO, 5, tipo=CardType.ORO)
        _activar(g, P0, tal, "activada:desafio_ingenio_cementerio")
        self.assertIs(tal.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)

    # ========================================================== 3369
    def test_c3369_fondo_castillo_y_roba_misma_cantidad(self):
        g = partida_onyria(27)
        _vigilia(g, P0)
        necro = colocar_onyria(g, P0, 3369, Zone.RESERVA_ORO)
        m1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        m2 = colocar_onyria(g, P0, ALIADO_C2, Zone.MANO)
        relleno_onyria(g, P0, Zone.CASTILLO, 4, tipo=CardType.ORO)
        _activar(g, P0, necro, "activada:necronomicon_fondo_roba")
        _resolver_elecciones_primera(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertTrue(m1.zona is Zone.CASTILLO or m2.zona is Zone.CASTILLO)

    def test_c3369_oros_indesterrable_y_limite_sin_coste(self):
        g = partida_onyria(28)
        _vigilia(g, P0)
        necro = colocar_onyria(g, P0, 3369, Zone.RESERVA_ORO)
        oro_p1 = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        self.assertTrue(C.tiene_keyword_por_aura(g, necro, "indesterrable"))
        self.assertTrue(C.tiene_keyword_por_aura(g, oro_p1, "indesterrable"))

        a1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        a2 = colocar_onyria(g, P0, ALIADO_C2, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_C1))
        neutralizar_onyria(g, def_de_onyria(ALIADO_C2))
        g._jugar_carta(P0, a1.uid, None, sin_pagar_coste_impreso=True, autorizado_por_efecto=True)
        self.assertIs(a1.zona, Zone.LINEA_DEFENSA)
        ok, _ = g.puede_jugar_carta(P0, a2, sin_coste=True)
        self.assertFalse(ok)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, a2.uid, None, sin_pagar_coste_impreso=True, autorizado_por_efecto=True)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        ok_normal, _ = g.puede_jugar_carta(P0, a2, sin_coste=False)
        self.assertTrue(ok_normal)
        a_p1 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        ok_p1, _ = g.puede_jugar_carta(P1, a_p1, sin_coste=True)
        self.assertTrue(ok_p1)

    def test_f3a_en_tu_turno_no_activa_en_guerra_rival(self):
        # Regression: #3021, #3046, #3055, #3369 declaran "Una vez en tu turno" y no deben activarse en Guerra rival.
        g = partida_onyria(29)
        g.primer_turno = False
        g.state.turno = 3
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0

        shub = colocar_onyria(g, P0, 3021, Zone.LINEA_DEFENSA)
        gusano = colocar_onyria(g, P0, 3046, Zone.LINEA_DEFENSA)
        ahab = colocar_onyria(g, P0, 3055, Zone.LINEA_DEFENSA)
        necro = colocar_onyria(g, P0, 3369, Zone.RESERVA_ORO)
        colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        colocar_onyria(g, P0, ORO_SIN, Zone.ORO_PAGADO)
        dummy = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        g.state.registrar_historial(P1, "jugada", inst=dummy, tipo_carta="aliado")
        g.state.registrar_historial(P1, "habilidad", inst=dummy, tipo_carta="aliado")
        relleno_onyria(g, P1, Zone.CASTILLO, 5, tipo=CardType.ORO)

        for carta, clave in (
            (shub, "activada:shub_baraja_o_bota"),
            (gusano, "activada:gusano_blanco_pone_oro"),
            (ahab, "activada:ahab_agrupa_oro"),
            (necro, "activada:necronomicon_fondo_roba"),
        ):
            self.assertEqual(
                [a for a in activaciones_onyria(g, carta, P0) if _clave_de(g, carta, a) == clave],
                [],
                f"{clave} no debe poder activarse en Guerra de Talismanes del rival",
            )


if __name__ == "__main__":
    unittest.main()
