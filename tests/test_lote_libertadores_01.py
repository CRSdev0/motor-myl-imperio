"""Lote 1 de Libertadores: cartas simples de calibracion.

Cubre 2155 Bajo la Higuera, 2156 Vuelo del Raiquen, 2131 Manuel de Salas,
2138 Pucatrihuekeche, 2136 Coquena, 2117 Lucerna, 2119 Brown Bess y
2150 Yekamus.

Las decisiones de interaccion y las incertidumbres estan en
``Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_01.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE, KW_NO_BLOQUEA,
)
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, def_de_libertadores,
    neutralizar_libertadores,
    entrada_de_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


def _llenar(g, jugador, zona, numero, n):
    return [colocar_libertadores(g, jugador, numero, zona) for _ in range(n)]


def _opcion(g, clave):
    g.aplicar(Action.elegir_opcion(clave))


def _elegir(g, uids):
    g.aplicar(Action.elegir_cartas(tuple(uids)))


def _resolver_disparo(g, objetivo):
    """Acepta la declaracion de disparadores y elige el objetivo indicado."""
    for _ in range(20):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.parametro == "declaracion_disparadores":
            _elegir(g, e.candidatos)
        elif e.parametro == "objetivo":
            _elegir(g, (objetivo,))
        else:
            _elegir(g, list(e.candidatos)[:e.minimo])


class LoteLibertadores01(unittest.TestCase):
    # ------------------------------------------------------------ 2155
    def test_c2155_oponente_destierra_cinco(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2155, Zone.MANO)
        _llenar(g, P0, Zone.CASTILLO, 2001, 10)
        _llenar(g, P1, Zone.CASTILLO, 2001, 10)
        jugar_libertadores(g, t)
        self.assertEqual(len(g.elecciones), 1)
        _opcion(g, "destierra")
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 5)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 0)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c2155_oponente_declina_roba_cuatro(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2155, Zone.MANO)
        _llenar(g, P0, Zone.CASTILLO, 2001, 10)
        _llenar(g, P1, Zone.CASTILLO, 2001, 10)
        jugar_libertadores(g, t)
        _opcion(g, "no_destierra")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 4)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 10)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c2155_con_menos_de_cinco_no_ofrece_desterrar(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2155, Zone.MANO)
        _llenar(g, P0, Zone.CASTILLO, 2001, 10)
        _llenar(g, P1, Zone.CASTILLO, 2001, 4)
        jugar_libertadores(g, t)
        if g.elecciones:
            self.assertNotIn("destierra", g.elecciones[0].opciones)
            _opcion(g, "no_destierra")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 4)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 4)

    # ------------------------------------------------------------ 2156
    def test_c2156_destierra_aliado_con_exhumar_coste_2(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2156, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, t, objetivo=objetivo.uid)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c2156_indestructible_es_objetivo_legal(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2156, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2136, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, t, objetivo=objetivo.uid)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2156_no_acepta_aliado_sin_keyword(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2156, Zone.MANO)
        malo = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        with self.assertRaises(GameError):
            jugar_libertadores(g, t, objetivo=malo.uid)

    def test_c2156_no_acepta_coste_3(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2156, Zone.MANO)
        malo = colocar_libertadores(g, P1, 2146, Zone.LINEA_DEFENSA)
        with self.assertRaises(GameError):
            jugar_libertadores(g, t, objetivo=malo.uid)

    # ------------------------------------------------------------ 2131
    def test_c2131_imbloqueable_a_tus_aliados(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2131, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        ajeno = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, propio) & KW_IMBLOQUEABLE)
        self.assertFalse(
            C.keywords_con_auras(g, ajeno) & KW_IMBLOQUEABLE)

    def test_c2131_armados_ganan_furia_y_uno(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2131, Zone.LINEA_DEFENSA)
        armado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2012))
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_DEFENSA)
        armado.armas.append(arma.uid)
        sin_arma = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        # Mocha Dick base 5 + Manuel 1 = 6. Carcancho (neutralizado) base 6, sin bonus.
        self.assertEqual(g.fuerza_efectiva(armado), 6)
        self.assertEqual(g.fuerza_efectiva(sin_arma), 6)
        self.assertTrue(C.keywords_con_auras(g, armado) & KW_FURIA)
        self.assertFalse(C.keywords_con_auras(g, sin_arma) & KW_FURIA)

    def test_c2131_al_perder_el_arma_pierde_el_bonus(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2131, Zone.LINEA_DEFENSA)
        armado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2012))
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_DEFENSA)
        armado.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(armado), 6)
        armado.armas.remove(arma.uid)
        self.assertEqual(g.fuerza_efectiva(armado), 5)
        self.assertFalse(C.keywords_con_auras(g, armado) & KW_FURIA)
        self.assertTrue(C.keywords_con_auras(g, armado) & KW_IMBLOQUEABLE)

    # ------------------------------------------------------------ 2138
    def test_c2138_destruir_para_robar(self):
        g = partida_libertadores(1)
        p = colocar_libertadores(g, P0, 2138, Zone.LINEA_DEFENSA)
        _llenar(g, P0, Zone.CASTILLO, 2001, 3)
        activar_libertadores(g, p, 0)
        responder_libertadores(g)
        self.assertIs(p.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)

    def test_c2138_destruir_para_barajar_dos(self):
        g = partida_libertadores(1)
        p = colocar_libertadores(g, P0, 2138, Zone.LINEA_DEFENSA)
        propios = _llenar(g, P0, Zone.CEMENTERIO, 2001, 3)
        _llenar(g, P1, Zone.CEMENTERIO, 2001, 2)
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == p.uid and a.objetivo == 1][0]
        g.aplicar(acc)
        self.assertEqual(len(g.elecciones), 1)
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (2, 2))
        _elegir(g, (propios[0].uid, propios[1].uid))
        self.assertIs(p.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)

    def test_c2138_sin_cartas_en_cementerios_solo_ofrece_robar(self):
        g = partida_libertadores(1)
        p = colocar_libertadores(g, P0, 2138, Zone.LINEA_DEFENSA)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == p.uid]
        self.assertEqual([a.objetivo for a in acciones], [0])

    # ------------------------------------------------------------ 2136
    def test_c2136_busca_carta_a_la_mano(self):
        g = partida_libertadores(1)
        c = colocar_libertadores(g, P0, 2136, Zone.LINEA_DEFENSA)
        _llenar(g, P0, Zone.CASTILLO, 2001, 3)
        activar_libertadores(g, c)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)

    def test_c2136_una_vez_por_turno(self):
        g = partida_libertadores(1)
        c = colocar_libertadores(g, P0, 2136, Zone.LINEA_DEFENSA)
        _llenar(g, P0, Zone.CASTILLO, 2001, 3)
        activar_libertadores(g, c)
        responder_libertadores(g)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == c.uid]
        self.assertEqual(acciones, [])

    def test_c2136_indestructible_impresa(self):
        c = def_de_libertadores(2136)
        self.assertTrue(keywords_efectivas(
            colocar_libertadores(
                partida_libertadores(1), P0, 2136, Zone.LINEA_DEFENSA))
            & KW_INDESTRUCTIBLE)

    # ------------------------------------------------------------ 2117
    def test_c2117_sin_oros_busca_oro_a_reserva_sin_habilidad(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2117, Zone.MANO)
        oro = colocar_libertadores(g, P0, 2014, Zone.CASTILLO)
        _llenar(g, P0, Zone.CASTILLO, 2001, 4)
        jugar_libertadores(g, t)
        self.assertEqual(len(g.elecciones), 1)
        _elegir(g, (oro.uid,))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertTrue(C.silenciada(g, oro))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertTrue(any(e.tipo == "mostrar_carta"
                            for e in g.state.log.events))

    def test_c2117_con_oro_en_mano_no_busca(self):
        g = partida_libertadores(1)
        t = colocar_libertadores(g, P0, 2117, Zone.MANO)
        oro_mano = colocar_libertadores(g, P0, 2014, Zone.MANO)
        _llenar(g, P0, Zone.CASTILLO, 2001, 4)
        jugar_libertadores(g, t)
        self.assertEqual(g.elecciones, [])
        self.assertIs(oro_mano.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 4)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 2119
    def test_c2119_portador_gana_dos(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2119, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 7)

    def test_c2119_dispara_al_jugar_otra_arma_y_acumula(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        otro2 = colocar_libertadores(g, P0, 2046, Zone.LINEA_DEFENSA)
        brown = colocar_libertadores(g, P0, 2119, Zone.LINEA_DEFENSA)
        portador.armas.append(brown.uid)
        for destino in (otro, otro2):
            arma = colocar_libertadores(g, P0, 2159, Zone.MANO)
            jugar_libertadores(g, arma, objetivo=destino.uid)
            _resolver_disparo(g, portador.uid)
        # Mocha Dick 5 + Brown Bess 2 + dos disparos = 9.
        self.assertEqual(g.fuerza_efectiva(portador), 9)

    def test_c2119_configuracion_completa(self):
        entrada = entrada_de_libertadores(2119)
        self.assertIs(entrada["completo_carta"], True)
        self.assertEqual([p["evento"] for p in entrada["programa"]],
                         ["entrada", "cambio_portador"])

    # ------------------------------------------------------------ 2150
    def test_c2150_no_bloquea_y_anula_dano_combate(self):
        g = partida_libertadores(1)
        yek = colocar_libertadores(g, P0, 2150, Zone.LINEA_DEFENSA)
        rival = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        mano = colocar_libertadores(g, P0, 2045, Zone.MANO)
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == yek.uid][0]
        g.aplicar(acc)
        self.assertEqual(g.elecciones[0].parametro, "objetivo")
        _elegir(g, (rival.uid,))
        if g.elecciones:
            _elegir(g, (mano.uid,))
        self.assertTrue(
            C.keywords_con_auras(g, rival) & KW_NO_BLOQUEA)
        self.assertTrue(any(
            e.clave == "dano_combate" and e.datos.get("modo") == "anula"
            for e in rival.efectos_temporales))
        self.assertIs(mano.zona, Zone.DESTIERRO)

    def test_c2150_restriccion_persiste_si_yekamus_sale(self):
        g = partida_libertadores(1)
        yek = colocar_libertadores(g, P0, 2150, Zone.LINEA_DEFENSA)
        rival = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        mano = colocar_libertadores(g, P0, 2045, Zone.MANO)
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == yek.uid][0]
        g.aplicar(acc)
        _elegir(g, (rival.uid,))
        if g.elecciones:
            _elegir(g, (mano.uid,))
        g.destruir_varias([yek], razon="destruida")
        # Declina el disparo de salida.
        if g.elecciones:
            _elegir(g, ())
        self.assertTrue(
            C.keywords_con_auras(g, rival) & KW_NO_BLOQUEA)
        self.assertTrue(any(
            e.clave == "dano_combate" and e.datos.get("modo") == "anula"
            for e in rival.efectos_temporales))

    def test_c2150_salida_autodesterrar_busca_yekamus(self):
        g = partida_libertadores(1)
        yek = colocar_libertadores(g, P0, 2150, Zone.LINEA_DEFENSA)
        copia = colocar_libertadores(g, P0, 2150, Zone.CASTILLO)
        g.destruir_varias([yek], razon="destruida")
        responder_libertadores(g)
        self.assertIs(yek.zona, Zone.DESTIERRO)
        self.assertIs(copia.zona, Zone.MANO)

    def test_c2150_completa_suprime_dano_directo_del_aliado(self):
        entrada = entrada_de_libertadores(2150)
        self.assertIs(entrada["completo_carta"], True)
        g = partida_libertadores(1)
        yek = colocar_libertadores(g, P0, 2150, Zone.LINEA_DEFENSA)
        dragones = colocar_libertadores(g, P0, 2015, Zone.LINEA_DEFENSA)
        mano = colocar_libertadores(g, P0, 2045, Zone.MANO)
        for _ in range(5):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == yek.uid][0]
        g.aplicar(acc)
        _elegir(g, (dragones.uid,))
        if g.elecciones:
            _elegir(g, (mano.uid,))
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        dragones.turno_entrada_juego = 0
        g._declarar_ataque([dragones.uid])
        _resolver_disparo(g, dragones.uid)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 5)
        self.assertTrue(any(e.tipo == "dano_directo_impedido"
                            for e in g.state.log.events))


if __name__ == "__main__":
    unittest.main()
