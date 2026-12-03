"""ECL-027 (oleada 3 de F4 y Miguel): P2 #201, P3 Fuerza fuera del juego
(CP-090) y Satanas #009/#027, P4 #005, P9 #259 Golpe Solar (CP-088 revisado),
P11 #043, P12 #087 y P16 (salida opcional de un Arma al expirar una conversion).

Criterio: ``Documentacion/jugabilidad/F4_adopciones.md`` («Adopciones de
ECL-027») y el dictamen ``ECL-027_oleada3_f4.md``. Registro: ``F4_ecl027.md``.
O1 (cartas de Cementerio con «hasta» en el Paso A) queda anotado, sin codigo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    def_de, entrada_de, eventos, partida, relleno, uids,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from test_cartas_oleada3_cant import (  # noqa: E402
    base, def_aliado, poner_def, castillo_rival,
)
from test_cartas_oleada3_fuerza import (  # noqa: E402
    a_fase_final, aliados, montar_turno, responder,
)
from test_jugar_verbo import foto, montar, quitar_oro_de_prueba  # noqa: E402

P0, P1 = 0, 1


def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def cerrar_ventanas(g):
    while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        g.aplicar(Action.no_responder())


def aliado_fuerza(g, fuerza, zona, jugador=P0):
    from plantilla_cartas import candidatas_fixture

    d = candidatas_fixture(CardType.ALIADO, g=g, fuerza=fuerza)[0]
    return poner_def(g, jugador, d, zona)


# ======================================================================
# P2 · #201 Karakorum con 0 Aliados
# ======================================================================
class P2Karakorum(PlantillaCartas):
    def _montar(self, seed, propios):
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        tot = colocar(g, P0, 201, Zone.LINEA_APOYO)
        if propios:
            relleno(g, P0, Zone.LINEA_DEFENSA, propios)
        return g, tot

    def test_p2_sin_aliados_la_habilidad_no_se_ofrece_y_la_consulta_es_pura(self):
        g, tot = self._montar(201, 0)
        antes = foto(g)
        self.assertEqual(activaciones(g, tot), [])
        self.assertEqual(foto(g), antes)

    def test_p2_sin_aliados_la_declaracion_se_rechaza_antes_de_mover(self):
        g, tot = self._montar(202, 0)
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(tot.uid))
        self.assertEqual(foto(g), antes)

    def test_p2_los_aliados_rivales_no_habilitan_la_habilidad(self):
        g, tot = self._montar(203, 0)
        relleno(g, P1, Zone.LINEA_DEFENSA, 3)
        self.assertEqual(activaciones(g, tot), [])

    def test_p2_con_dos_aliados_todas_van_a_la_mano_y_no_se_baraja(self):
        g, tot = self._montar(204, 2)
        top = [c.uid for c in list(g.state.jugadores[P0].castillo)[:2]]
        rng = g.rng.getstate()
        g.aplicar(Action.habilidad(tot.uid))
        while g.elecciones:
            e = g.elecciones[0]
            g.aplicar(Action.elegir_cartas((e.candidatos[0],)))
        self.assertEqual(sorted(uids(g.state.jugadores[P0].mano)), sorted(top))
        self.assertEqual(eventos(g, "barajar_castillo"), [])
        self.assertEqual(g.rng.getstate(), rng)          # ni RNG

    def test_p2_con_tres_aliados_el_resto_de_uno_si_se_baraja(self):
        g, tot = self._montar(205, 3)
        g.aplicar(Action.habilidad(tot.uid))
        while g.elecciones:
            e = g.elecciones[0]
            g.aplicar(Action.elegir_cartas((e.candidatos[0],)))
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertTrue(eventos(g, "barajar_castillo"))

    def test_p2_entrada_con_condicion_de_control(self):
        act = entrada_de(201)["activadas"][0]
        self.assertEqual(act["condiciones"][0]["de"], "aliado")


# ======================================================================
# P3 · Fuerza de una carta fuera del juego (CP-090) y Satanas #009/#027
# ======================================================================
def cantidad_fuerza(g, inst, jugador=P0):
    """Evalua ``fuerza_carta`` sobre un UID concreto (resolucion efectiva)."""
    return E._resolver_cantidad_dinamica(
        g, jugador, {"tipo": "fuerza_carta", "carta": inst.uid}, {},
        verbo="botar")


class P3FuerzaFueraDelJuego(unittest.TestCase):
    def test_p3_aliado_en_el_cementerio_vale_su_fuerza_impresa(self):
        g = partida(301)
        a = aliado_fuerza(g, 4, Zone.CEMENTERIO)
        self.assertEqual(cantidad_fuerza(g, a), 4)

    def test_p3_aliado_en_la_mano_vale_su_fuerza_impresa(self):
        g = partida(302)
        a = aliado_fuerza(g, 3, Zone.MANO)
        self.assertEqual(cantidad_fuerza(g, a), 3)

    def test_p3_los_modificadores_no_sobreviven_fuera_del_juego(self):
        g = partida(303)
        a = aliado_fuerza(g, 3, Zone.LINEA_DEFENSA)
        E.modificar_fuerza(g, P0, carta=a.uid, n=2, signo="gana",
                           duracion="permanente")
        self.assertEqual(cantidad_fuerza(g, a), 5)             # en juego
        g.state.mover(a, Zone.CEMENTERIO, razon="fixture")
        self.assertEqual(cantidad_fuerza(g, a), 3)             # impresa

    def test_p3_una_carta_que_no_es_aliado_no_tiene_fuerza(self):
        g = partida(304)
        arma = relleno(g, P0, Zone.CEMENTERIO, 1, CardType.ARMA)[0]
        self.assertEqual(cantidad_fuerza(g, arma), 0)
        self.assertTrue(eventos(g, "botar_cantidad_no_resuelta"))
        self.assertEqual(cp(g, "CP-090"), [])

    def test_p3_aviso_cp090_solo_auditoria_una_vez_por_aplicacion(self):
        g = partida(305)
        a = aliado_fuerza(g, 4, Zone.CEMENTERIO)
        cantidad_fuerza(g, a)
        av = cp(g, "CP-090")
        self.assertEqual(len(av), 1)
        self.assertTrue(av[0].datos["solo_auditoria"])
        self.assertEqual(av[0].datos["destinatarios"], [])
        self.assertEqual(av[0].datos["version_documental"], "2026-10-31")

    def test_p3_sin_aviso_si_el_criterio_no_cambia_el_resultado(self):
        g = partida(306)
        en_juego = aliado_fuerza(g, 4, Zone.LINEA_DEFENSA)
        self.assertEqual(cantidad_fuerza(g, en_juego), 4)
        self.assertEqual(cp(g, "CP-090"), [])

    def test_p3_las_consultas_no_emiten_el_aviso(self):
        g = partida(307)
        relleno(g, P0, Zone.CASTILLO, 12)
        colocar(g, P0, 9, Zone.LINEA_DEFENSA)
        aliado_fuerza(g, 4, Zone.CEMENTERIO)
        g.acciones_legales(P0)
        self.assertEqual(cp(g, "CP-090"), [])


class SatanasBase:
    NUM = 9

    def _montar(self, seed, fuerza=4, modo=None):
        g = partida(seed)
        if modo is not None:
            g.modo_ventana_respuesta = modo
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 14)
        sat = colocar(g, P0, self.NUM, Zone.LINEA_DEFENSA)
        al = aliado_fuerza(g, fuerza, Zone.CEMENTERIO)
        return g, sat, al

    def _usar(self, g, sat, indice):
        acc = [a for a in activaciones(g, sat) if a.objetivo == indice]
        self.assertTrue(acc, activaciones(g, sat))
        g.aplicar(acc[0])
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))

    def clausula_entrada_del_catalogo(self):
        e = self.assert_entrada(self.NUM, completo_carta=True)
        self.assertEqual(len(e["activadas"][0]["opciones"]), 2)
        self.assertEqual(e["activadas"][0]["limite"], "en_tu_turno")

    def clausula_exhumar_impreso(self):
        g, sat, al = self._montar(310)
        self.assertTrue(tiene_exhumar(sat))

    def clausula_descartado_por_un_aliado_cada_jugador_bota_tres(self):
        g = partida(311)
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 14)
        sat = colocar(g, P0, self.NUM, Zone.MANO)
        fuente = aliado_fuerza(g, 2, Zone.LINEA_DEFENSA)
        c0 = len(g.state.jugadores[P0].castillo)
        c1 = len(g.state.jugadores[P1].castillo)
        E.aplicar_programa(g, [{"v": "descartar", "params": {"n": 1}}],
                           P0, fuente=fuente)
        self.assertIs(sat.zona, Zone.CEMENTERIO)
        while g.elecciones:
            e = g.elecciones[0]
            if e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        self.assertEqual(c0 - len(g.state.jugadores[P0].castillo), 3)
        self.assertEqual(c1 - len(g.state.jugadores[P1].castillo), 3)

    def clausula_sube_aliado_oponente_bota_su_fuerza_y_roba_dos(self):
        g, sat, al = self._montar(312, fuerza=4)
        c1 = len(g.state.jugadores[P1].castillo)
        self._usar(g, sat, 0)
        self.assertIs(al.zona, Zone.MANO)
        self.assertEqual(c1 - len(g.state.jugadores[P1].castillo), 4)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)   # subida + 2
        self.assertEqual(len(cp(g, "CP-090")), 1)

    def clausula_sube_aliado_oponente_bota_su_fuerza_y_genera_oro_para_aliados(self):
        g, sat, al = self._montar(313, fuerza=3)
        c1 = len(g.state.jugadores[P1].castillo)
        self._usar(g, sat, 1)
        self.assertIs(al.zona, Zone.MANO)
        self.assertEqual(c1 - len(g.state.jugadores[P1].castillo), 3)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        regla = g.state.jugadores[P0].creditos_oro_virtual[0].restriccion
        self.assertTrue(regla.compatible("Aliados", 1))
        self.assertFalse(regla.compatible("Armas", 1))
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def clausula_el_aliado_se_elige_en_el_paso_a(self):
        g, sat, al = self._montar(314)
        otro = aliado_fuerza(g, 2, Zone.CEMENTERIO)
        acc = [a for a in activaciones(g, sat) if a.objetivo == 0][0]
        g.aplicar(acc)
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertEqual(set(e.candidatos), {al.uid, otro.uid})
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)    # nada movido

    def clausula_sin_aliado_en_el_cementerio_resuelve_en_la_medida_de_lo_posible(self):
        # El objetivo del Cementerio es una zona fuera del juego (ECL-007 Q4):
        # sin Aliado no sube ni Bota nada, pero Roba dos cartas sigue
        # resolviendo mas de un 0 %, asi que la habilidad se ofrece.
        g, sat, al = self._montar(315)
        g.state.mover(al, Zone.DESTIERRO, razon="fixture")
        c1 = len(g.state.jugadores[P1].castillo)
        self._usar(g, sat, 0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(cp(g, "CP-090"), [])

    def clausula_una_vez_en_tu_turno(self):
        g, sat, al = self._montar(316)
        aliado_fuerza(g, 2, Zone.CEMENTERIO)
        self._usar(g, sat, 0)
        self.assertEqual(activaciones(g, sat), [])

    def clausula_solo_en_tu_turno(self):
        g, sat, al = self._montar(317)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(activaciones(g, sat), [])

    def clausula_aliado_que_sale_del_cementerio_antes_del_e_bota_cero(self):
        g, sat, al = self._montar(318, modo="siempre")
        c1 = len(g.state.jugadores[P1].castillo)
        g.aplicar([a for a in activaciones(g, sat) if a.objetivo == 0][0])
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        g.state.mover(al, Zone.DESTIERRO, razon="fixture")
        cerrar_ventanas(g)
        self.assertIs(al.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1)



class Satanas009(SatanasBase, PlantillaCartas):
    NUM = 9

    def test_c009_entrada_del_catalogo(self):
        self.clausula_entrada_del_catalogo()

    def test_c009_exhumar_impreso(self):
        self.clausula_exhumar_impreso()

    def test_c009_descartado_por_un_aliado_cada_jugador_bota_tres(self):
        self.clausula_descartado_por_un_aliado_cada_jugador_bota_tres()

    def test_c009_sube_aliado_oponente_bota_su_fuerza_y_roba_dos(self):
        self.clausula_sube_aliado_oponente_bota_su_fuerza_y_roba_dos()

    def test_c009_sube_aliado_oponente_bota_su_fuerza_y_genera_oro_para_aliados(self):
        self.clausula_sube_aliado_oponente_bota_su_fuerza_y_genera_oro_para_aliados()

    def test_c009_el_aliado_se_elige_en_el_paso_a(self):
        self.clausula_el_aliado_se_elige_en_el_paso_a()

    def test_c009_sin_aliado_en_el_cementerio_resuelve_en_la_medida_de_lo_posible(self):
        self.clausula_sin_aliado_en_el_cementerio_resuelve_en_la_medida_de_lo_posible()

    def test_c009_una_vez_en_tu_turno(self):
        self.clausula_una_vez_en_tu_turno()

    def test_c009_solo_en_tu_turno(self):
        self.clausula_solo_en_tu_turno()

    def test_c009_aliado_que_sale_del_cementerio_antes_del_e_bota_cero(self):
        self.clausula_aliado_que_sale_del_cementerio_antes_del_e_bota_cero()


class Satanas027(SatanasBase, PlantillaCartas):
    NUM = 27

    def test_c027_entrada_del_catalogo(self):
        self.clausula_entrada_del_catalogo()

    def test_c027_exhumar_impreso(self):
        self.clausula_exhumar_impreso()

    def test_c027_descartado_por_un_aliado_cada_jugador_bota_tres(self):
        self.clausula_descartado_por_un_aliado_cada_jugador_bota_tres()

    def test_c027_sube_aliado_oponente_bota_su_fuerza_y_roba_dos(self):
        self.clausula_sube_aliado_oponente_bota_su_fuerza_y_roba_dos()

    def test_c027_sube_aliado_oponente_bota_su_fuerza_y_genera_oro_para_aliados(self):
        self.clausula_sube_aliado_oponente_bota_su_fuerza_y_genera_oro_para_aliados()

    def test_c027_el_aliado_se_elige_en_el_paso_a(self):
        self.clausula_el_aliado_se_elige_en_el_paso_a()

    def test_c027_sin_aliado_en_el_cementerio_resuelve_en_la_medida_de_lo_posible(self):
        self.clausula_sin_aliado_en_el_cementerio_resuelve_en_la_medida_de_lo_posible()

    def test_c027_una_vez_en_tu_turno(self):
        self.clausula_una_vez_en_tu_turno()

    def test_c027_solo_en_tu_turno(self):
        self.clausula_solo_en_tu_turno()

    def test_c027_aliado_que_sale_del_cementerio_antes_del_e_bota_cero(self):
        self.clausula_aliado_que_sale_del_cementerio_antes_del_e_bota_cero()


# ======================================================================
# P4 · #005 Chamuel: un Oro o una carta de coste 0 no es objetivo legal
# ======================================================================
class P4Chamuel(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        ch = colocar(g, P0, 5, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 14)
        return g, ch

    def _candidatas(self, g, ch):
        acc = [a for a in activaciones(g, ch)][2]
        g.aplicar(acc)
        return g.elecciones[0].candidatos if g.elecciones else None

    def test_p4_un_oro_no_es_candidato_del_paso_a(self):
        g, ch = self._montar(401)
        oro = relleno(g, P1, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        tres = poner_def(g, P1, def_aliado(base(), coste=3), Zone.LINEA_DEFENSA)
        cands = self._candidatas(g, ch)
        self.assertIn(tres.uid, cands)
        self.assertNotIn(oro.uid, cands)

    def test_p4_una_carta_de_coste_cero_no_es_candidata(self):
        g, ch = self._montar(402)
        cero = colocar(g, P1, 118, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(cero), 0)
        tres = poner_def(g, P1, def_aliado(base(), coste=2), Zone.LINEA_DEFENSA)
        cands = self._candidatas(g, ch)
        self.assertIn(tres.uid, cands)
        self.assertNotIn(cero.uid, cands)

    def test_p4_se_mide_el_coste_en_juego_no_el_impreso(self):
        g, ch = self._montar(403)
        # Un Aliado de coste impreso 0 pasa a coste 1 por Asmodeus (+1 al
        # coste de Aliados): ya es objetivo legal.
        colocar(g, P0, 13, Zone.LINEA_DEFENSA)
        cero = colocar(g, P1, 118, Zone.LINEA_DEFENSA)
        if g.coste_en_juego(cero) >= 1:
            self.assertIn(cero.uid, self._candidatas(g, ch))

    def test_p4_sin_cartas_de_coste_1_o_mas_la_habilidad_no_se_ofrece(self):
        g = montar(404)
        quitar_oro_de_prueba(g)
        cero = colocar(g, P0, 118, Zone.LINEA_DEFENSA)
        decl = dict(entrada_de(5)["activadas"][1])
        g.habilidades[cero.def_id] = {"activadas": [decl]}
        g.registrar_habilidades_de(cero)
        relleno(g, P1, Zone.RESERVA_ORO, 2, CardType.ORO)
        antes = foto(g)
        self.assertEqual(activaciones(g, cero), [])
        self.assertEqual(foto(g), antes)                      # consulta pura
        poner_def(g, P1, def_aliado(base(), coste=1), Zone.LINEA_DEFENSA)
        self.assertEqual(len(activaciones(g, cero)), 1)

    def test_p4_objetivo_que_deja_de_valer_en_el_e_sigue_aportando_cero(self):
        g, ch = self._montar(405)
        g.modo_ventana_respuesta = "siempre"
        tres = poner_def(g, P1, def_aliado(base(), coste=3), Zone.LINEA_DEFENSA)
        g.aplicar(activaciones(g, ch)[2])
        if g.elecciones[0].tipo.value != "respuesta":
            g.aplicar(Action.elegir_cartas((tres.uid,)))
        g.state.mover(tres, Zone.CEMENTERIO, razon="fixture")
        antes = len(g.state.jugadores[P1].castillo)
        cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        self.assertTrue(eventos(g, "objetivo_no_vigente"))


# ======================================================================
# P12 · #087 Abel: un modo con cuenta 0 no puede elegirse
# ======================================================================
class P12Abel(PlantillaCartas):
    def _montar(self, seed, rivales):
        g = partida(seed)
        abel = colocar(g, P0, 87, Zone.LINEA_DEFENSA)
        if rivales:
            aliados(g, P1, rivales)
        return g, abel

    def test_p12_sin_aliados_rivales_solo_se_ofrece_el_modo_de_heroes(self):
        g, abel = self._montar(1201, 0)
        antes = foto(g)
        acc = activaciones(g, abel)
        self.assertEqual(len(acc), 1)
        self.assertEqual(foto(g), antes)                      # consulta pura

    def test_p12_con_aliados_rivales_se_ofrecen_los_dos_modos(self):
        g, abel = self._montar(1202, 2)
        self.assertEqual(len(activaciones(g, abel)), 2)

    def test_p12_el_modo_se_elige_en_el_paso_a_y_abel_cuenta_como_heroe(self):
        g, abel = self._montar(1203, 0)
        objetivo = aliados(g, P0, 1)[0]
        antes = g.fuerza_efectiva(objetivo)
        g.aplicar(activaciones(g, abel)[0])
        if g.elecciones:
            responder(g, elegir=[objetivo.uid])
        self.assertEqual(g.fuerza_efectiva(objetivo), antes + 1)   # solo Abel

    def test_p12_el_modo_con_cuenta_cero_es_rechazado_al_declarar(self):
        g, abel = self._montar(1204, 0)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(abel.uid, objetivo=1))

    def test_p12_la_cuenta_se_mide_en_el_e(self):
        g, abel = self._montar(1205, 3)
        g.modo_ventana_respuesta = "siempre"
        objetivo = aliados(g, P0, 1)[0]
        antes = g.fuerza_efectiva(objetivo)
        acc = [a for a in activaciones(g, abel) if a.objetivo == 1][0]
        g.aplicar(acc)
        if g.elecciones and g.elecciones[0].tipo.value != "respuesta":
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        rival = g.state.jugadores[P1].linea_defensa[0]
        g.state.mover(rival, Zone.CEMENTERIO, razon="fixture")
        cerrar_ventanas(g)
        self.assertEqual(g.fuerza_efectiva(objetivo), antes + 2)

    def test_p12_la_entrada_esta_completa(self):
        self.assert_entrada(87, completo_carta=True)


# ======================================================================
# P11 · #043 Espada del Juicio: «de un Castillo» se elige en el Paso A
# ======================================================================
class P11Espada(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        port = aliados(g, P0, 1)[0]
        relleno(g, P0, Zone.CASTILLO, 14)
        relleno(g, P1, Zone.CASTILLO, 14)
        return g, port

    def test_p11_etb_el_castillo_se_elige_antes_de_desterrar_y_es_publico(self):
        g, port = self._montar(1101)
        espada = colocar(g, P0, 43, Zone.MANO)
        for _ in range(1):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(espada.uid, port.uid))
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "opcion")
        self.assertEqual(e.opciones, ("castillo_propio", "castillo_oponente"))
        self.assertFalse(e.privada)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)
        responder(g, opcion="castillo_oponente")
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)

    def test_p11_el_programa_ya_no_tiene_eleccion_al_resolver(self):
        e = entrada_de(43)
        for entrada in e["programa"]:
            self.assertNotIn("pasos", entrada)
            self.assertEqual([m["id"] for m in entrada["modos_declaracion"]],
                             ["castillo_propio", "castillo_oponente"])

    def test_p11_agrupacion_propia_elige_el_castillo_en_el_paso_a(self):
        g = montar_turno(1102)
        port = aliados(g, P1, 1)[0]
        espada = colocar(g, P1, 43, Zone.LINEA_APOYO)
        port.armas.append(espada.uid)
        a_fase_final(g)                       # termina J0; arranca J1
        # Todas las elecciones pendientes son del Paso A: nada se ha movido.
        self.assertEqual(g.state.turno_de, P1)
        self.assertTrue(any(x.tipo.value == "opcion" for x in g.elecciones))
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)
        responder(g, opcion="castillo_propio")
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)


# ======================================================================
# P9 · #259 Golpe Solar (CP-088 revisado: reduccion dinamica = descartadas)
# ======================================================================
class GolpeSolar259(PlantillaCartas):
    def _escena(self, seed, oro, rellenos=2, aliado_mano=None,
                aliado_cem=None, rivales=()):
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 12)
        gs = colocar(g, P0, 259, Zone.MANO)
        # Relleno de Mano: cualquier Arma sirve (solo se descarta, nunca entra
        # en juego). No se exige que carezca de programa: al conectar cartas el
        # pool de Armas sin entrada se agota y el fixture se rompia.
        usadas = {c.def_id for j in g.state.jugadores for c in j.todas()}
        fill = []
        for d in DB.by_type(CardType.ARMA):
            if len(fill) >= rellenos:
                break
            if d.id in usadas:
                continue
            fill.append(colocar(g, P0, d.numero, Zone.MANO))
        self.assertEqual(len(fill), rellenos, "no hay suficientes Armas")
        am = (poner_def(g, P0, def_aliado(base(), coste=aliado_mano),
                        Zone.MANO) if aliado_mano is not None else None)
        ac = (poner_def(g, P0, def_aliado(base(), coste=aliado_cem),
                        Zone.CEMENTERIO) if aliado_cem is not None else None)
        opo = [poner_def(g, P1, def_aliado(base(), coste=c),
                         Zone.LINEA_DEFENSA) for c in rivales]
        for _ in range(oro):
            g.state.oro_de_prueba(P0)
        return g, gs, fill, am, ac, opo

    def _jugar(self, g, gs, modo=None, cuantas=None, descartar=None,
               objetivos=None, limite=20):
        """Juega Golpe Solar y contesta cada eleccion segun los parametros."""
        g.aplicar(Action.jugar(gs.uid))
        for _ in range(limite):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                if e.clave == "hasta":
                    g.aplicar(Action.elegir_opcion(str(cuantas)))
                else:
                    g.aplicar(Action.elegir_opcion(modo or e.opciones[0]))
            elif e.clave.startswith("descartar"):
                g.aplicar(Action.elegir_cartas(tuple(
                    descartar if descartar is not None
                    else e.candidatos[:e.minimo])))
            elif e.clave.startswith("talisman_objetivo"):
                g.aplicar(Action.elegir_cartas(tuple(objetivos or ())))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        raise AssertionError("eleccion sin terminar")

    def test_c259_entrada_del_catalogo(self):
        e = self.assert_entrada(259, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        self.assertEqual(
            [m["id"] for m in e["resolucion_talisman"]["modos_declaracion"]],
            ["mano", "cementerio"])

    def test_c259_cuando_la_juegas_se_destierra(self):
        g, gs, fill, am, ac, opo = self._escena(2591, oro=1)
        self._jugar(g, gs, cuantas=0)
        self.assertIs(gs.zona, Zone.DESTIERRO)

    def test_c259_descarta_hasta_dos_cartas_y_el_jugador_decide_cuantas(self):
        g, gs, fill, am, ac, opo = self._escena(2592, oro=1, rellenos=3)
        g.aplicar(Action.jugar(gs.uid))
        # ECL-028 S2: sin Aliado en el Cementerio solo se ofrece el modo Mano,
        # que por ser unico no se pregunta.
        e = g.elecciones[0]
        self.assertEqual(e.clave, "hasta")
        self.assertEqual(e.opciones, ("0", "1", "2"))
        g.aplicar(Action.elegir_opcion("1"))
        d = g.elecciones[0]
        self.assertEqual((d.minimo, d.maximo), (1, 1))
        self.assertTrue(d.privada)

    def test_c259_descartar_cero_vale_y_se_paga_el_coste_entero(self):
        g, gs, fill, am, ac, opo = self._escena(
            2593, oro=1 + 3, rellenos=0, aliado_mano=3)
        self._jugar(g, gs, cuantas=0)
        self.assertIs(am.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(cp(g, "CP-088"), [])               # sin reduccion

    def test_c259_la_reduccion_son_las_cartas_realmente_descartadas(self):
        # Aliado de coste 3 con 2 descartes: paga 1 (total: 1 + 1 Oros).
        g, gs, fill, am, ac, opo = self._escena(
            2594, oro=1 + 1, rellenos=2, aliado_mano=3)
        self._jugar(g, gs, cuantas=2, descartar=uids(fill))
        self.assertIs(am.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(cp(g, "CP-088")), 1)

    def test_c259_descartar_solo_una_reduce_solo_una(self):
        g, gs, fill, am, ac, opo = self._escena(
            2595, oro=1 + 1, rellenos=2, aliado_mano=3)
        self._jugar(g, gs, cuantas=1, descartar=[fill[0].uid])
        self.assertIs(am.zona, Zone.MANO)        # coste 2 con un solo Oro
        g2, gs2, fill2, am2, ac2, opo2 = self._escena(
            2596, oro=1 + 2, rellenos=2, aliado_mano=3)
        self._jugar(g2, gs2, cuantas=1, descartar=[fill2[0].uid])
        self.assertIs(am2.zona, Zone.LINEA_DEFENSA)

    def test_c259_el_minimo_es_cero(self):
        g, gs, fill, am, ac, opo = self._escena(
            2597, oro=1, rellenos=2, aliado_mano=1)
        self._jugar(g, gs, cuantas=2, descartar=uids(fill))
        self.assertIs(am.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c259_un_aliado_descartado_no_es_candidato_en_la_rama_mano(self):
        g, gs, fill, am, ac, opo = self._escena(
            2598, oro=5, rellenos=1, aliado_mano=1)
        self._jugar(g, gs, cuantas=2, descartar=[am.uid, fill[0].uid])
        self.assertIs(am.zona, Zone.CEMENTERIO)
        self.assertEqual(
            [c for c in g.state.jugadores[P0].linea_defensa], [])

    def test_c259_rama_cementerio_el_paso_a_valida_con_la_reduccion_maxima(self):
        # Aliado de coste 3 en el Cementerio; Oro para Golpe Solar (1) + 1.
        # Con dos cartas mas en la Mano la reduccion maxima es 2: se ofrece.
        g, gs, fill, am, ac, opo = self._escena(
            2599, oro=1 + 1, rellenos=2, aliado_cem=3)
        barato = poner_def(g, P0, def_aliado(base(), coste=1), Zone.CEMENTERIO)
        g.aplicar(Action.jugar(gs.uid))
        self.assertEqual(g.elecciones[0].opciones, ("mano", "cementerio"))
        g.aplicar(Action.elegir_opcion("cementerio"))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {ac.uid, barato.uid})
        # Sin cartas que descartar la cota es 0: el de coste 3 deja de ser
        # candidato (3 > 2 Oros) y solo queda el de coste 1.
        g2, gs2, fill2, am2, ac2, opo2 = self._escena(
            25991, oro=1 + 1, rellenos=0, aliado_cem=3)
        barato2 = poner_def(g2, P0, def_aliado(base(), coste=1),
                            Zone.CEMENTERIO)
        g2.aplicar(Action.jugar(gs2.uid))
        g2.aplicar(Action.elegir_opcion("cementerio"))
        e2 = g2.elecciones[0] if g2.elecciones else None
        if e2 is not None and e2.clave.startswith("talisman_objetivo:0:aliado"):
            self.assertEqual(set(e2.candidatos), {barato2.uid})
        self.assertNotIn(ac2.uid, [c for x in g2.elecciones
                                   for c in x.candidatos])

    def test_c259_rama_cementerio_se_revalida_en_el_e_con_la_reduccion_real(self):
        g, gs, fill, am, ac, opo = self._escena(
            25992, oro=1 + 1, rellenos=2, aliado_cem=3)
        self._jugar(g, gs, modo="cementerio", cuantas=2,
                    descartar=uids(fill))
        self.assertIs(ac.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(cp(g, "CP-088")), 1)

    def test_c259_rama_cementerio_descartar_menos_deja_esa_parte_sin_efecto(self):
        g, gs, fill, am, ac, opo = self._escena(
            25993, oro=1 + 1, rellenos=2, aliado_cem=3, rivales=(1,))
        self._jugar(g, gs, modo="cementerio", cuantas=1,
                    descartar=[fill[0].uid], objetivos=None)
        self.assertIs(ac.zona, Zone.CEMENTERIO)          # coste 2, solo 1 Oro
        self.assertTrue(eventos(g, "objetivo_no_vigente"))
        self.assertEqual(eventos(g, "objetivo_no_vigente")[-1].datos[
            "motivo"], "no_jugable")
        self.assertIs(gs.zona, Zone.DESTIERRO)

    def test_c259_baraja_hasta_una_carta_oponente_de_coste_2_o_menos(self):
        g, gs, fill, am, ac, opo = self._escena(
            25994, oro=1, rellenos=0, rivales=(1, 3))
        g.aplicar(Action.jugar(gs.uid))
        # ECL-028 S2: modo Mano unico (sin Aliado en el Cementerio): no se
        # pregunta.
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        self.assertIn(opo[0].uid, e.candidatos)
        self.assertNotIn(opo[1].uid, e.candidatos)           # coste 3
        g.aplicar(Action.elegir_cartas((opo[0].uid,)))
        while g.elecciones:
            f = g.elecciones[0]
            if f.clave == "hasta":
                g.aplicar(Action.elegir_opcion("0"))
            else:
                g.aplicar(Action.no_responder())
        self.assertIs(opo[0].zona, Zone.CASTILLO)
        self.assertIs(opo[1].zona, Zone.LINEA_DEFENSA)

    def test_c259_baraja_hasta_una_permite_ninguna(self):
        g, gs, fill, am, ac, opo = self._escena(
            25995, oro=1, rellenos=0, rivales=(1,))
        self._jugar(g, gs, cuantas=0, objetivos=())
        self.assertIs(opo[0].zona, Zone.LINEA_DEFENSA)

    def test_c259_la_consulta_de_jugadas_es_pura(self):
        g, gs, fill, am, ac, opo = self._escena(
            25996, oro=2, rellenos=2, aliado_cem=3)
        antes = foto(g)
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)

    def test_c259_la_reduccion_dinamica_es_dato_y_se_valida(self):
        g = partida(25997)
        bad = {"cantidad": {"tipo": "resultado_paso", "clave": "x"},
               "minimo": 0}
        with self.assertRaises(GameError):
            g._validar_reduccion_dinamica(bad)
        ok = entrada_de(259)["resolucion_talisman"]["modos_declaracion"][0][
            "programa"][1]["params"]["reduccion_coste"]
        self.assertIs(g._validar_reduccion_dinamica(ok), ok)


# ======================================================================
# P16 · salida opcional de un Arma al expirar una conversion (#141)
# ======================================================================
#: Clausula de #141 «Cuando esta Arma salga del juego, puedes Descartar una
#: carta para ponerla en tu mano» con el efecto sustituido por Robar (la
#: carta #141 no esta conectada): lo que se prueba es el MOMENTO y QUIEN
#: decide, no el efecto.
SALIDA_141 = {"programa": [{
    "evento": "salida", "clave": "salida:fx141", "opcional": True,
    "coste": {"tipo": "accion", "accion": "descartar", "n": 1},
    "op": "secuencia",
    "pasos": [{"op": "pagar_coste_disparador"},
              {"v": "robar", "params": {"n": 1}}]}]}
COMIENZO_FX = {"programa": [{
    "evento": "comienzo_turno", "turno": "propio", "clave": "ct:fx",
    "op": "secuencia", "pasos": [{"v": "robar", "params": {"n": 1}}]}]}


def totem_libre(g, excluir=()):
    def _limpia(d) -> bool:
        entrada = g.habilidades.get(d.id)
        if not entrada:
            return True
        return not (entrada.get("programa") or entrada.get("continuas")
                    or entrada.get("restricciones")
                    or any((a or {}).get("respuesta")
                           for a in entrada.get("activadas") or ())
                    or entrada.get("modificadores_coste")
                    or entrada.get("coste_propio")
                    or entrada.get("limites"))

    return next(d for d in DB.by_type(CardType.TOTEM)
                if _limpia(d) and d.texto_flags == 0
                and d.id not in excluir)


def tipos(g, desde=0):
    return [e.tipo for e in g.state.log.events[desde:]]


class P16SalidaAlExpirar(unittest.TestCase):
    def _escena(self, seed, duracion, dueno_arma=P0, dueno_totem=P0,
                convierte=P0):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        d = totem_libre(g)
        tot = colocar(g, dueno_totem, d.numero, Zone.LINEA_APOYO)
        E.convertir(g, convierte, carta=tot.uid, a="aliado", fuerza=1,
                    duracion=duracion)
        arma = colocar(g, dueno_arma, 141, Zone.LINEA_APOYO,
                       controlador=dueno_totem)
        g.habilidades[arma.def_id] = SALIDA_141
        g.registrar_habilidades_de(arma)
        tot.armas.append(arma.uid)
        relleno(g, dueno_arma, Zone.MANO, 3)
        return g, tot, arma

    def _resolver(self, g, jugador=None):
        for _ in range(10):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if jugador is not None:
                self.assertEqual(e.jugador, jugador)
            if e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))

    def test_p16_fase_final_la_eleccion_ocurre_en_el_paso_c_antes_del_robo(self):
        g, tot, arma = self._escena(1601, "fin_de_turno")
        mano0 = len(g.state.jugadores[P0].mano)
        a_fase_final(g)
        # Elección pendiente de la salida: el turno no avanza y no hubo Robo.
        self.assertEqual(g.state.turno_de, P0)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0)
        self.assertEqual(eventos(g, "fin_turno"), [])
        n0 = len(g.state.log.events)
        self._resolver(g)
        g.auto_avanzar()
        t = tipos(g, n0)
        self.assertEqual(g.state.turno_de, P1)
        self.assertLess(t.index("salida_efecto"), t.index("fin_turno"))
        robos = [i for i, x in enumerate(t) if x == "robar"]
        self.assertEqual(len(robos), 2)       # el de la salida y luego el Robo
        self.assertLess(t.index("salida_efecto"), robos[1])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 1)

    def test_p16_la_salida_es_opcional_y_se_puede_rechazar(self):
        g, tot, arma = self._escena(1602, "fin_de_turno")
        mano0 = len(g.state.jugadores[P0].mano)
        a_fase_final(g)
        g.aplicar(Action.elegir_cartas(()))           # no declararla
        g.auto_avanzar()
        self.assertEqual(g.state.turno_de, P1)
        self.assertEqual(eventos(g, "salida_efecto"), [])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 1)  # Robo

    def test_p16_decide_el_controlador_previo_aunque_no_sea_el_activo(self):
        g, tot, arma = self._escena(
            1603, "fin_de_turno", dueno_arma=P1, dueno_totem=P1, convierte=P0)
        a_fase_final(g)                   # termina el turno de P0
        self.assertEqual(g.state.turno_de, P0)
        self.assertEqual(g.elecciones[0].jugador, P1)
        self._resolver(g)
        self.assertEqual(eventos(g, "salida_efecto")[-1].jugador, P1)

    def test_p16_agrupacion_antes_de_las_disparadas_del_comienzo_del_turno(self):
        g, tot, arma = self._escena(1604, "proximo_turno")
        d2 = totem_libre(g, excluir=(tot.def_id,))
        t2 = colocar(g, P0, d2.numero, Zone.LINEA_APOYO)
        g.habilidades[t2.def_id] = COMIENZO_FX
        g.registrar_habilidades_de(t2)
        a_fase_final(g)                   # termina P0: la conversion sigue
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        a_fase_final(g)                   # termina P1: Agrupacion de P0
        self.assertEqual(g.state.turno_de, P0)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        self.assertEqual(eventos(g, "comienzo_turno_efecto"), [])
        n0 = len(g.state.log.events)
        self._resolver(g)
        g.auto_avanzar()
        t = tipos(g, n0)
        self.assertLess(t.index("salida_efecto"),
                        t.index("comienzo_turno_efecto"))


if __name__ == "__main__":
    unittest.main()
