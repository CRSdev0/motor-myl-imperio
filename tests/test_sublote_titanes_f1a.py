"""Pruebas dirigidas del Sublote F1-A (Combate, Fuerza, Daño y Límites de Ataque).

Cartas cubiertas (10 diseños únicos, 18 fichas):
- #4134 / #4194 Draig Wych
- #4110 / #4170 Kai Piloto Prodigio
- #4116 / #4176 Huida de Marte
- #4106 / #4166 Lupus B7
- #4157 / #4217 Santuario de la Fuerza
- #4098 Cráneo de Duvel
- #4122 / #4182 Unión Espacial
- #4094 Estación Gaia
- #4130 / #4190 Obona
- #4132 / #4192 Andinia-X 2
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
from myl.engine import modcoste as M  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.plantilla_titanes import (  # noqa: E402
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    activaciones_titanes,
    colocar_titanes,
    eventos_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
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


def _aliado_de_fuerza(g, jugador: int, zona: Zone, min_f: int) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ALIADO)
        if x.fuerza is not None and x.fuerza >= min_f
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


def _arma_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return relleno_titanes(g, jugador, zona, 1, tipo=CardType.ARMA)[0]


def _equipar_arma(portador: CardInst, arma: CardInst) -> None:
    if arma.uid not in portador.armas:
        portador.armas.append(arma.uid)


class SubloteTitanesF1A(PlantillaTitanes):

    # ---- #4134 / #4194 Draig Wych ----------------------------------------
    def _test_draig(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        draig = colocar_titanes(g, 0, numero, Zone.MANO)
        tope = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, draig)
        responder_titanes(g)
        self.assertIs(draig.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_con_furia(draig))
        self.assertIs(tope.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(tope), CardType.ORO)
        self.assertTrue(tope.conversion and tope.conversion.habilidad == "sin_habilidad")

    def test_c4134_etb_pone_tope_en_oro_pagado_sin_habilidad(self):
        self._test_draig(4134, 601)

    def test_c4194_etb_pone_tope_en_oro_pagado_sin_habilidad(self):
        self._test_draig(4194, 602)

    # ---- #4110 / #4170 Kai Piloto Prodigio -------------------------------
    def _test_kai_piloto(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        kai = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(kai))
        objetivo = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(objetivo)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, kai, 0, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), f_base + 1)
        self.assertTrue(g.es_con_furia(objetivo))
        self.assertTrue(any(
            ef.datos.get("modo") == "doble"
            for ef in objetivo.efectos_temporales
        ))
        self.assertEqual(activaciones_titanes(g, kai, 0), [])

    def test_c4110_activada_fuerza_furia_doble_dano(self):
        self._test_kai_piloto(4110, 603)

    def test_c4170_activada_fuerza_furia_doble_dano(self):
        self._test_kai_piloto(4170, 604)

    # ---- #4116 / #4176 Huida de Marte ------------------------------------
    def _test_huida(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        huida = colocar_titanes(g, 0, numero, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)

        jugar_titanes(g, huida)
        responder_titanes(g)
        self.assertIs(huida.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(g.limite_atacantes(0), 2)
        self.assertEqual(g.limite_atacantes(1), 2)

    def test_c4116_destierra_limita_atacantes_y_roba_dos(self):
        self._test_huida(4116, 605)

    def test_c4176_destierra_limita_atacantes_y_roba_dos(self):
        self._test_huida(4176, 606)

    # ---- #4106 / #4166 Lupus B7 ------------------------------------------
    def _test_lupus(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        # Coste propio: 2 Aliados de coste 2 -> suma 4 -> Lupus (C:5) cuesta 1 (mín 1)
        a1 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 2)
        a2 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 2)
        lupus = colocar_titanes(g, 0, numero, Zone.MANO)
        self.assertEqual(g.coste_efectivo(lupus, jugador=0), 1)
        g.state.oro_de_prueba(0)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(lupus.uid))
        responder_titanes(g)
        self.assertIs(lupus.zona, Zone.LINEA_DEFENSA)

        # Activada: elige otras 2 cartas (a1 coste 2 + oro coste 0 -> rival bota 2)
        oro_propio = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        activar_titanes(g, lupus, 0, elegir=[a1.uid, oro_propio.uid])
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c4106_reduce_coste_y_botar_por_coste_de_otras_dos(self):
        self._test_lupus(4106, 607)

    def test_c4106_activada_requiere_exactamente_dos_otras_cartas(self):
        g = partida_titanes(seed=608)
        lupus = colocar_titanes(g, 0, 4106, Zone.LINEA_DEFENSA)
        _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 2)  # solo 1 otra carta
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_titanes(g, lupus, 0), [])

    def test_c4166_reduce_coste_y_botar_por_coste_de_otras_dos(self):
        self._test_lupus(4166, 609)

    # ---- #4157 / #4217 Santuario de la Fuerza ----------------------------
    def _test_santuario_subir(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        sant = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        aliado1 = _aliado_de_coste(g, 0, Zone.MANO, 1)

        jugar_titanes(g, aliado1)
        responder_titanes(g, aceptar=True)
        self.assertIs(sant.zona, Zone.MANO)

    def _test_santuario_continuas_y_descuento(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.LINEA_APOYO)
        # Aliado de coste 3 en mano cuesta 2 (min 1)
        aliado3 = _aliado_de_coste(g, 0, Zone.MANO, 3)
        self.assertEqual(g.coste_efectivo(aliado3, jugador=0), 2)
        # Aliado recién entrado en juego gana +1F y puede atacar sin tener Furia
        aliado1 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        aliado1.turno_entrada_juego = g.state.turno
        self.assertTrue(g.es_ataque_al_entrar(aliado1))
        self.assertFalse(g.es_con_furia(aliado1))
        self.assertEqual(
            g.fuerza_efectiva(aliado1),
            DB_TITANES.get(aliado1.def_id).fuerza + 1,
        )

    def test_c4157_sube_de_cementerio_al_jugar_aliado(self):
        self._test_santuario_subir(4157, 610)

    def test_c4157_descuento_coste3_ataca_al_entrar_y_fuerza(self):
        self._test_santuario_continuas_y_descuento(4157, 611)

    def test_c4217_sube_de_cementerio_al_jugar_aliado(self):
        self._test_santuario_subir(4217, 612)

    def test_c4217_descuento_coste3_ataca_al_entrar_y_fuerza(self):
        self._test_santuario_continuas_y_descuento(4217, 613)

    # ---- #4098 Cráneo de Duvel -------------------------------------------
    def test_c4098_activada_tope_y_fondo_con_mano_y_con_mano_vacia(self):
        self.assert_entrada(4098, completo_carta=True)
        g = partida_titanes(seed=614)
        craneo = colocar_titanes(g, 0, 4098, Zone.ORO_PAGADO)
        en_mano = relleno_titanes(g, 0, Zone.MANO, 1)[0]
        cast = relleno_titanes(g, 0, Zone.CASTILLO, 3)
        fondo = cast[-1]

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, craneo, 0, elegir=[en_mano.uid])
        self.assertIs(en_mano.zona, Zone.CASTILLO)
        self.assertIs(list(g.state.jugadores[0].castillo)[0], en_mano)
        self.assertIs(fondo.zona, Zone.MANO)

        # Medida de lo posible con Mano vacía: igual puede activarse y sube el fondo
        g2 = partida_titanes(seed=615)
        craneo2 = colocar_titanes(g2, 0, 4098, Zone.RESERVA_ORO)
        cast2 = relleno_titanes(g2, 0, Zone.CASTILLO, 2)
        g2.state.turno_de = g2.state.activo = 0
        g2.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g2, craneo2, 0)
        self.assertIs(cast2[-1].zona, Zone.MANO)

    def test_c4098_en_reserva_da_fuerza_no_en_oro_pagado(self):
        g = partida_titanes(seed=616)
        aliado = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(aliado)
        craneo = colocar_titanes(g, 0, 4098, Zone.RESERVA_ORO)
        self.assertEqual(g.fuerza_efectiva(aliado), f_base + 1)
        # Al moverse a Oro Pagado deja de dar +1F
        g.state.jugadores[0].reserva_oro.remove(craneo)
        craneo.zona = Zone.ORO_PAGADO
        g.state.jugadores[0].oro_pagado.append(craneo)
        self.assertEqual(g.fuerza_efectiva(aliado), f_base)

    def test_c4098_en_reserva_fase_final_agrupa_solo_atacantes_del_turno(self):
        g = partida_titanes(seed=617)
        colocar_titanes(g, 0, 4098, Zone.RESERVA_ORO)
        atq_este = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        atq_no = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 2)
        g.state.registrar_historial(0, "ataque", inst=atq_este)

        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_titanes(g)
        self.assertIs(atq_este.zona, Zone.LINEA_DEFENSA)
        self.assertIs(atq_no.zona, Zone.LINEA_ATAQUE)

    # ---- #4122 / #4182 Unión Espacial ------------------------------------
    def _test_union_resolucion(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        union = colocar_titanes(g, 0, numero, Zone.MANO)
        grande = _aliado_de_fuerza(g, 1, Zone.LINEA_DEFENSA, 4)
        chico = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        # Aseguramos que chico tiene F < 4
        self.assertLess(g.fuerza_efectiva(chico), 4)

        jugar_titanes(g, union)
        responder_titanes(g)
        self.assertIs(grande.zona, Zone.CASTILLO)
        self.assertIs(chico.zona, Zone.LINEA_DEFENSA)
        self.assertIs(union.zona, Zone.CEMENTERIO)

    def _test_union_cementerio(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        _oro_inerte(g, 1, Zone.ORO_PAGADO)
        self.assertEqual(g.limite_atacantes(0), 1)
        self.assertEqual(g.limite_atacantes(1), 2)

    def test_c4122_silencia_y_baraja_aliados_fuerza4(self):
        self._test_union_resolucion(4122, 618)

    def test_c4122_en_cementerio_limita_atacantes_a_oros(self):
        self._test_union_cementerio(4122, 619)

    def test_c4182_silencia_y_baraja_aliados_fuerza4(self):
        self._test_union_resolucion(4182, 620)

    def test_c4182_en_cementerio_limita_atacantes_a_oros(self):
        self._test_union_cementerio(4182, 621)

    # ---- #4094 Estación Gaia ---------------------------------------------
    def test_c4094_etb_roba_descarta_y_rival_destierra_dos(self):
        self.assert_entrada(4094, completo_carta=True)
        g = partida_titanes(seed=622)
        gaia = colocar_titanes(g, 0, 4094, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)

        jugar_titanes(g, gaia)
        responder_titanes(g)
        self.assertIs(gaia.zona, Zone.LINEA_APOYO)
        # Robó 2 y descartó 1 -> 1 en mano, 1 en cementerio; rival desterró 2
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)

    def test_c4094_continua_aumenta_coste_en_juego_y_fuerza(self):
        g = partida_titanes(seed=623)
        aliado = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(aliado)
        colocar_titanes(g, 0, 4094, Zone.LINEA_APOYO)
        self.assertEqual(M.coste_en_juego(g, aliado), 2)
        self.assertEqual(g.fuerza_efectiva(aliado), f_base + 1)

    # ---- #4130 / #4190 Obona ---------------------------------------------
    def _test_obona_furia(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        aliado1 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        self.assertTrue(g.es_con_furia(aliado1))

    def _test_obona_salida_roba(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        obona = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        a1 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        a2 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.destruir(a1)
        responder_titanes(g, aceptar=True)
        g.destruir(a2)
        responder_titanes(g, aceptar=True)
        # Dos salidas -> 2 robos; tercera salida (la propia Obona) supera el tope 2/turno
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        g.destruir(obona)
        responder_titanes(g, aceptar=True)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4130_continua_aliados_coste1_ganan_furia(self):
        self._test_obona_furia(4130, 624)

    def test_c4130_disparada_salida_roba_hasta_dos_por_turno(self):
        self._test_obona_salida_roba(4130, 625)

    def test_c4190_continua_aliados_coste1_ganan_furia(self):
        self._test_obona_furia(4190, 626)

    def test_c4190_disparada_salida_roba_hasta_dos_por_turno(self):
        self._test_obona_salida_roba(4190, 627)

    # ---- #4132 / #4192 Andinia-X 2 ---------------------------------------
    def _test_andinia_subir_y_descuento(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        andinia = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        arma = _arma_inerte(g, 0, Zone.MANO)

        jugar_titanes(g, arma, objetivo=portador.uid)
        responder_titanes(g, aceptar=True)
        self.assertIs(andinia.zona, Zone.MANO)
        # Con un Arma en Cementerio, Andinia-X 2 (C:3) puede jugarse por 2 mostrando ese Arma
        _arma_inerte(g, 0, Zone.CEMENTERIO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        jugables = [
            a for a in g.acciones_legales(0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == andinia.uid
        ]
        self.assertTrue(jugables, "Andinia-X 2 debe reducirse a coste 2 mostrando Arma de Cementerio")

    def _test_andinia_dano_destierro(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        sin_arma = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        arma = _arma_inerte(g, 0, Zone.LINEA_ATAQUE)
        _equipar_arma(portador, arma)
        self.assertEqual(C.destino_dano_combate(g, portador), "destierro")
        self.assertNotEqual(C.destino_dano_combate(g, sin_arma), "destierro")

    def test_c4132_sube_al_jugar_arma_y_reduce_coste_mostrando(self):
        self._test_andinia_subir_y_descuento(4132, 628)

    def test_c4132_continua_portadores_dano_al_destierro(self):
        self._test_andinia_dano_destierro(4132, 629)

    def test_c4192_sube_al_jugar_arma_y_reduce_coste_mostrando(self):
        self._test_andinia_subir_y_descuento(4192, 630)

    def test_c4192_continua_portadores_dano_al_destierro(self):
        self._test_andinia_dano_destierro(4192, 631)


if __name__ == "__main__":
    unittest.main()
