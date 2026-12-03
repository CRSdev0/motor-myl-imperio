"""F4 oleada 3 / D.KWTEMP: cartas conectadas en
``datos/programas/oleada3_kwtemp.json`` (#132 Jared, #159 Jafet y #214 Carro de
Sol completas; tras ECL-030 tambien #095, #113 y #014/#047; #024/#060 parcial).

Un test por clausula (nombres ``test_cNNN_*``, ver ``plantilla_cartas.py``). El
contrato del motor (verbos ``conceder_keyword``, ``quitar_keyword`` y
``conceder_estado``, estados temporales y entrada con palabras clave) esta en
``test_disparadores_kwtemp.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    def_de, entrada_de, eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal, keywords_efectivas  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE,
)

P0, P1 = 0, 1


# ----------------------------------------------------------------------
# Ayudas
# ----------------------------------------------------------------------
def responder(g, opcion=None, elegir=None, limite=40):
    """Contesta las elecciones pendientes (ventanas sin responder, la primera
    opcion o la preferida, y las cartas preferidas o las primeras)."""
    elegir = list(elegir or ())
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            clave = opcion if opcion in e.opciones else e.opciones[0]
            g.aplicar(Action.elegir_opcion(clave))
        elif e.tipo.value == "orden":
            g.aplicar(Action.elegir_orden(
                [c for c in e.candidatos if c not in e.eleccion_uids][0]))
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        else:
            pref = [u for u in elegir if u in e.candidatos][:e.maximo]
            if len(pref) < e.minimo:
                pref += [u for u in e.candidatos if u not in pref][
                    :e.minimo - len(pref)]
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar(g, fuente, indice=0, *objetivos, opcion=None):
    """Activa la habilidad (u opcion) ``indice`` de ``fuente`` y resuelve."""
    acc = [a for a in activaciones(g, fuente)
           if a.objetivo == indice or a.objetivo is None]
    assert acc, (indice, activaciones(g, fuente))
    g.aplicar(acc[0])
    responder(g, opcion=opcion, elegir=objetivos)


def def_aliado(g, *, coste=None, minimo=None, maximo=None):
    """Definicion de Aliado sin programa, sin palabras clave y con Fuerza."""
    usados = {c.def_id for j in g.state.jugadores for c in j.todas()}

    def vale(d, con_programa):
        if d.tipo is not CardType.ALIADO or d.id in usados:
            return False
        if (d.id in g.habilidades) != con_programa:
            return False
        if d.texto_flags != 0 or d.raza == "Héroe":
            return False
        if d.fuerza is None or d.fuerza < 2:
            return False
        c = d.coste_oro or 0
        if coste is not None and c != coste:
            return False
        if minimo is not None and c < minimo:
            return False
        if maximo is not None and c > maximo:
            return False
        return True

    for d in DB.all():
        if vale(d, False):
            return d
    # Reserva: un Aliado YA conectado pero sin disparadas ni activadas (su
    # programa no puede abrir elecciones al entrar). Evita que conectar cartas
    # agote el relleno limpio y rompa fixtures que no prueban esa carta.
    # Reserva 1: conectada y sin NADA que altere la escena.
    for d in DB.all():
        entrada = g.habilidades.get(d.id) or {}
        if (vale(d, True) and not any(entrada.get(k) for k in (
                "programa", "activadas", "continuas", "restricciones",
                "modificadores_coste", "coste_propio", "limites"))):
            return d
    # Reserva 2: conectada sin disparadas ni activadas (comportamiento previo).
    for d in DB.all():
        entrada = g.habilidades.get(d.id) or {}
        if (vale(d, True)
                and not entrada.get("modificadores_coste")
                and not entrada.get("coste_propio")
                and not entrada.get("continuas")):
            return d
    raise AssertionError("no hay Aliado de relleno con esas caracteristicas")


def poner(g, jugador, d, zona):
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def aliado(g, jugador, zona=Zone.LINEA_DEFENSA, **kw):
    return poner(g, jugador, def_aliado(g, **kw), zona)


def oros(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    for j in (P0, P1):
        relleno(g, j, Zone.CASTILLO, 14)
    return g


# ======================================================================
# #132 Jared
# ======================================================================
class Jared132(PlantillaCartas):
    def _montar(self, seed, zona=Zone.MANO, oro=1):
        g = montar(seed)
        jared = colocar(g, P0, 132, zona)
        x = aliado(g, P0)
        oros(g, P0, oro)
        return g, jared, x

    def test_c132_entrada_del_catalogo(self):
        e = self.assert_entrada(132, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["activadas"][0]["zona"], ["mano", "cementerio"])

    def test_c132_desterrarlo_de_la_mano_un_aliado_propio_pierde_su_habilidad(self):
        g, jared, x = self._montar(1)
        activar(g, jared, 0, x.uid)
        self.assertIs(jared.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, x))

    def test_c132_el_aliado_no_puede_salir_del_juego(self):
        g, jared, x = self._montar(2)
        activar(g, jared, 0, x.uid)
        self.assertFalse(g.state.puede_salir_del_juego(x))
        self.assertFalse(g.desterrar(x))
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)

    def test_c132_tambien_se_usa_desde_el_cementerio(self):
        g, jared, x = self._montar(3, zona=Zone.CEMENTERIO)
        activar(g, jared, 0, x.uid)
        self.assertIs(jared.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, x))

    def test_c132_cuesta_un_oro(self):
        g, jared, x = self._montar(4, oro=0)
        self.assertEqual(activaciones(g, jared), [])
        g.state.oro_de_prueba(P0)
        self.assertEqual(len(activaciones(g, jared)), 1)
        activar(g, jared, 0, x.uid)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c132_dura_hasta_tu_proximo_turno(self):
        g, jared, x = self._montar(5)
        activar(g, jared, 0, x.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(C.silenciada(g, x))
        g.state.expirar_efectos_comienzo_turno(P1)
        self.assertTrue(C.silenciada(g, x))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertFalse(C.silenciada(g, x))
        g.state.turno = x.no_puede_salir_hasta_turno
        self.assertTrue(g.state.puede_salir_del_juego(x))

    def test_c132_solo_aliados_que_controlas(self):
        g, jared, x = self._montar(6)
        y = aliado(g, P0)
        rival = aliado(g, P1)
        g.aplicar(activaciones(g, jared)[0])
        self.assertEqual(set(g.elecciones[0].candidatos), {x.uid, y.uid})
        self.assertNotIn(rival.uid, g.elecciones[0].candidatos)

    def test_c132_sin_aliado_propio_no_se_ofrece(self):
        g, jared, x = self._montar(7)
        g.state.jugadores[P0].linea_defensa.remove(x)
        self.assertEqual(activaciones(g, jared), [])

    def test_c132_en_juego_no_se_ofrece(self):
        g, jared, x = self._montar(8, zona=Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones(g, jared), [])


# ======================================================================
# #159 Jafet
# ======================================================================
class Jafet159(PlantillaCartas):
    def _montar_etb(self, seed, propias=3, rivales=3):
        g = montar(seed)
        cp = relleno(g, P0, Zone.CEMENTERIO, propias)
        cr = relleno(g, P1, Zone.CEMENTERIO, rivales)
        jafet = colocar(g, P0, 159, Zone.MANO)
        jugar_desde_mano(g, jafet)
        responder_hasta(g, "declaracion_disparadores")
        return g, jafet, cp, cr

    def _montar_act(self, seed, oro=2):
        g = montar(seed)
        jafet = colocar(g, P0, 159, Zone.MANO)
        x = aliado(g, P0)
        y = aliado(g, P1)
        z = aliado(g, P1)
        oros(g, P0, oro)
        return g, jafet, x, y, z

    def test_c159_entrada_del_catalogo(self):
        e = self.assert_entrada(159, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertIs(e["programa"][0]["opcional"], True)
        self.assertEqual(len(e["activadas"]), 1)

    def test_c159_etb_baraja_y_destierra_hasta_cinco_y_roba_tres(self):
        g, jafet, cp, cr = self._montar_etb(10)
        g.aplicar(Action.elegir_cartas((-1,)))
        self.assertEqual(g.elecciones[0].parametro, "repartir_uids")
        elegir_y_confirmar(g, cp[0].uid, cp[1].uid, cr[0].uid)
        if g.elecciones and g.elecciones[0].parametro == "repartir_uids":
            elegir_y_confirmar(g, cr[1].uid, cr[2].uid)
        responder(g)
        self.assertIs(cp[0].zona, Zone.CASTILLO)
        self.assertIs(cr[0].zona, Zone.CASTILLO)
        self.assertIs(cr[1].zona, Zone.DESTIERRO)
        self.assertIs(cr[2].zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)

    def test_c159_etb_es_opcional(self):
        g, jafet, cp, cr = self._montar_etb(11)
        g.aplicar(Action.elegir_cartas(()))
        responder(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cp + cr))

    def test_c159_desterrarlo_de_la_mano_dos_aliados_no_pueden_salir(self):
        g, jafet, x, y, z = self._montar_act(12)
        activar(g, jafet, 0, x.uid, y.uid)
        self.assertIs(jafet.zona, Zone.DESTIERRO)
        for c in (x, y):
            self.assertTrue(estado_temporal(c, "no_sale"))
            self.assertFalse(g.state.puede_salir_del_juego(c))
        self.assertTrue(g.state.puede_salir_del_juego(z))
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c159_cuesta_dos_oros(self):
        g, jafet, x, y, z = self._montar_act(13, oro=1)
        self.assertEqual(activaciones(g, jafet), [])
        g.state.oro_de_prueba(P0)
        self.assertEqual(len(activaciones(g, jafet)), 1)

    def test_c159_hasta_dos_aliados_de_cualquier_controlador(self):
        g, jafet, x, y, z = self._montar_act(14)
        g.aplicar(activaciones(g, jafet)[0])
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 2)
        self.assertEqual(e.minimo, 0)
        self.assertEqual(set(e.candidatos), {x.uid, y.uid, z.uid})

    def test_c159_dura_hasta_tu_proximo_turno(self):
        g, jafet, x, y, z = self._montar_act(15)
        activar(g, jafet, 0, x.uid, y.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(g.state.puede_salir_del_juego(x))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(g.state.puede_salir_del_juego(x))
        self.assertTrue(g.state.puede_salir_del_juego(y))

    def test_c159_solo_se_usa_desde_la_mano(self):
        g, jafet, x, y, z = self._montar_act(16)
        g.state.jugadores[P0].mano.remove(jafet)
        jafet.zona = Zone.LINEA_DEFENSA
        jafet.controller = P0
        g.state.jugadores[P0].linea_defensa.append(jafet)
        self.assertEqual(activaciones(g, jafet), [])


def elegir_y_confirmar(g, *uids_):
    """Elige cartas y confirma la eleccion acumulativa de «hasta N»."""
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(tuple(uids_)))
    if g.elecciones and g.elecciones[0] is e:
        g.aplicar(Action.elegir_cartas(tuple(uids_)))


def responder_hasta(g, parametro, limite=20):
    """Cierra ventanas de respuesta hasta la eleccion ``parametro``."""
    for _ in range(limite):
        if g.elecciones and g.elecciones[0].parametro == parametro:
            return
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            break
    assert g.elecciones and g.elecciones[0].parametro == parametro, (
        [e.parametro for e in g.elecciones])


# ======================================================================
# #214 Carro de Sol
# ======================================================================
class CarroDeSol214(PlantillaCartas):
    def _montar(self, seed, zona=Zone.RESERVA_ORO):
        g = montar(seed)
        carro = colocar(g, P0, 214, zona)
        barato = aliado(g, P0, maximo=2)
        return g, carro, barato

    def test_c214_entrada_del_catalogo(self):
        e = self.assert_entrada(214, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["furia", "indestructible", "imbloqueable"])

    def test_c214_un_aliado_gana_furia_por_el_turno(self):
        g, carro, x = self._montar(20)
        activar(g, carro, 0, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_c214_o_gana_indestructible(self):
        g, carro, x = self._montar(21)
        activar(g, carro, 1, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_INDESTRUCTIBLE)
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_c214_o_gana_imbloqueable(self):
        g, carro, x = self._montar(22)
        activar(g, carro, 2, x.uid)
        self.assertTrue(g.es_imbloqueable(x))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(g.es_imbloqueable(x))

    def test_c214_el_aliado_puede_ser_del_oponente(self):
        g, carro, x = self._montar(23)
        y = aliado(g, P1, maximo=2)
        activar(g, carro, 0, y.uid)
        self.assertTrue(keywords_efectivas(y) & KW_FURIA)

    def test_c214_solo_aliados_de_coste_2_o_menos(self):
        g, carro, x = self._montar(24)
        caro = aliado(g, P0, minimo=3)
        aliado(g, P0, maximo=2)
        g.aplicar(next(a for a in activaciones(g, carro) if a.objetivo == 0))
        self.assertIn(x.uid, g.elecciones[0].candidatos)
        self.assertNotIn(caro.uid, g.elecciones[0].candidatos)

    def test_c214_una_vez_por_turno_con_cualquier_modo(self):
        g, carro, x = self._montar(25)
        activar(g, carro, 0, x.uid)
        self.assertFalse([a for a in activaciones(g, carro)
                          if a.objetivo in (0, 1, 2)])

    def test_c214_desde_el_oro_pagado_tambien_da_la_keyword(self):
        g, carro, x = self._montar(26, zona=Zone.ORO_PAGADO)
        activar(g, carro, 0, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)

    def test_c214_desde_la_reserva_se_destierra_para_desterrar_una_carta(self):
        g, carro, x = self._montar(27)
        indice = len([o for o in entrada_de(214)["activadas"][0]["opciones"]])
        g.aplicar([a for a in activaciones(g, carro)
                   if a.objetivo is None or a.objetivo >= indice][0])
        responder(g, elegir=[x.uid])
        self.assertIs(carro.zona, Zone.DESTIERRO)
        self.assertIs(x.zona, Zone.DESTIERRO)

    def test_c214_desterrar_solo_cartas_de_coste_2_o_menos(self):
        g, carro, x = self._montar(28)
        caro = aliado(g, P1, minimo=3)
        aliado(g, P1, maximo=2)
        indice = len(entrada_de(214)["activadas"][0]["opciones"])
        g.aplicar([a for a in activaciones(g, carro)
                   if a.objetivo is None or a.objetivo >= indice][0])
        self.assertIn(x.uid, g.elecciones[0].candidatos)
        self.assertNotIn(caro.uid, g.elecciones[0].candidatos)

    def test_c214_si_no_esta_en_tu_reserva_no_se_destierra(self):
        g, carro, x = self._montar(29, zona=Zone.ORO_PAGADO)
        indice = len(entrada_de(214)["activadas"][0]["opciones"])
        self.assertFalse([a for a in activaciones(g, carro)
                          if a.objetivo is None or a.objetivo >= indice])


# ======================================================================
# #095 Orden Restaurado (completa tras ECL-030 C1)
# ======================================================================
class OrdenRestaurado095(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        d1 = def_aliado(g, coste=1)
        otro = def_aliado(g, minimo=2)
        a1 = poner(g, P0, d1, Zone.CASTILLO)
        a2 = poner(g, P0, otro, Zone.CASTILLO)
        orden = colocar(g, P0, 95, Zone.MANO)
        return g, orden, a1, a2

    def _jugar(self, seed):
        g, orden, a1, a2 = self._montar(seed)
        jugar_desde_mano(g, orden)
        responder(g, elegir=[a1.uid])
        return g, orden, a1, a2

    def test_c095_entrada_del_catalogo(self):
        # ECL-030 C1 (CP-098): completa; el detalle esta en test_ecl030.py
        e = self.assert_entrada(95, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["programa"][0]["v"], "buscar")
        self.assertEqual(len(e["activadas"]), 1)

    def test_c095_busca_un_aliado_de_coste_1_y_lo_juega_sin_pagar_su_coste(self):
        g, orden, a1, a2 = self._jugar(30)
        self.assertIs(a1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a2.zona, Zone.CASTILLO)
        self.assertIs(orden.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)   # solo el del Talisman

    def test_c095_solo_aliados_de_coste_1(self):
        g, orden, a1, a2 = self._montar(31)
        jugar_desde_mano(g, orden)
        for _ in range(5):
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
                continue
            break
        self.assertIn(a1.uid, e.candidatos)
        self.assertNotIn(a2.uid, e.candidatos)

    def test_c095_ese_aliado_entra_en_juego_con_furia(self):
        g, orden, a1, a2 = self._jugar(32)
        self.assertTrue(keywords_efectivas(a1) & KW_FURIA)
        self.assertTrue(g.es_con_furia(a1))
        self.assertIn(a1, g.atacantes_posibles(P0))

    def test_c095_la_jugada_de_ese_aliado_no_puede_ser_anulada(self):
        g, orden, a1, a2 = self._montar(33)
        marcos = []
        original = g._abrir_marco_jugada

        def espia(c, *args, **kw):
            marco = original(c, *args, **kw)
            marcos.append((c.uid, set(marco.inmunidades_fijadas)))
            return marco

        g._abrir_marco_jugada = espia
        jugar_desde_mano(g, orden)
        responder(g, elegir=[a1.uid])
        propios = [inm for uid, inm in marcos if uid == a1.uid]
        self.assertEqual(len(propios), 1)
        self.assertIn("anular", propios[0])
        # El Talisman que lo busca no es inmune a Anular.
        talisman = [inm for uid, inm in marcos if uid == orden.uid]
        self.assertTrue(talisman and "anular" not in talisman[0])

    def test_c095_sin_aliado_de_coste_1_no_juega_nada(self):
        g = montar(34)
        orden = colocar(g, P0, 95, Zone.MANO)
        jugar_desde_mano(g, orden)
        responder(g)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 0)
        self.assertIs(orden.zona, Zone.CEMENTERIO)

    def test_c095_desterrarla_una_carta_no_puede_ser_afectada_por_efectos_oponentes(self):
        g = montar(35)
        orden = colocar(g, P0, 95, Zone.CEMENTERIO)
        x = aliado(g, P0)
        activar(g, orden, 0, x.uid)
        self.assertIs(orden.zona, Zone.DESTIERRO)
        self.assertTrue(estado_temporal(x, "inmune_oponentes"))
        fuente_rival = colocar(g, P1, 214, Zone.ORO_PAGADO)
        self.assertFalse(g.puede_ser_afectado(x, fuente_rival, registrar=False)[0])
        self.assertFalse(g.desterrar(x, fuente=fuente_rival))

    def test_c095_y_gana_indestructible(self):
        g = montar(36)
        orden = colocar(g, P0, 95, Zone.CEMENTERIO)
        x = aliado(g, P0)
        activar(g, orden, 0, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_INDESTRUCTIBLE)

    def test_c095_la_inmunidad_dura_el_turno_e_indestructible_es_indefinido(self):
        # ECL-030 C1 (CP-098, decidido por el usuario): solo la inmunidad a
        # efectos oponentes dura el turno; Indestructible es indefinido.
        g = montar(37)
        orden = colocar(g, P0, 95, Zone.CEMENTERIO)
        x = aliado(g, P0)
        activar(g, orden, 0, x.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(estado_temporal(x, "inmune_oponentes"))
        self.assertTrue(keywords_efectivas(x) & KW_INDESTRUCTIBLE)

    def test_c095_la_carta_elegida_puede_ser_de_cualquier_controlador(self):
        g = montar(38)
        orden = colocar(g, P0, 95, Zone.CEMENTERIO)
        x = aliado(g, P0)
        y = aliado(g, P1)
        g.aplicar(activaciones(g, orden)[0])
        self.assertEqual(set(g.elecciones[0].candidatos), {x.uid, y.uid})

    def test_c095_la_activada_solo_se_ofrece_desde_el_cementerio(self):
        g = montar(39)
        orden = colocar(g, P0, 95, Zone.MANO)
        aliado(g, P0)
        self.assertEqual(activaciones(g, orden), [])


# ======================================================================
# #113 Corona de la Bestia (completa tras ECL-030 C3)
# ======================================================================
class Corona113(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        corona = colocar(g, P0, 113, Zone.RESERVA_ORO)
        relleno(g, P0, Zone.MANO, 2)
        return g, corona

    def test_c113_entrada_del_catalogo(self):
        # ECL-030 C3 (CP-099): completa; el detalle esta en test_ecl030.py
        e = self.assert_entrada(113, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertIs(e["activadas"][0]["una_vez_por_turno"], True)

    def test_c113_roba_una_carta_y_baraja_una_de_tu_mano(self):
        g, corona = self._montar(40)
        mano_antes = {c.uid for c in g.state.jugadores[P0].mano}
        castillo_antes = len(g.state.jugadores[P0].castillo)
        activar(g, corona, 0)
        mano = g.state.jugadores[P0].mano
        self.assertEqual(len(mano), 2)               # +1 robada, -1 barajada
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_antes)
        self.assertNotEqual({c.uid for c in mano}, mano_antes)

    def test_c113_una_vez_por_turno(self):
        g, corona = self._montar(41)
        activar(g, corona, 0)
        self.assertEqual(activaciones(g, corona), [])


# ======================================================================
# #014 / #047 Belfegor (completa tras ECL-030 C2)
# ======================================================================
class Belfegor014(PlantillaCartas):
    def _montar(self, seed, numero=14):
        g = montar(seed)
        belfegor = colocar(g, P0, numero, Zone.LINEA_DEFENSA)
        x = aliado(g, P0)
        return g, belfegor, x

    def test_c014_entrada_del_catalogo(self):
        # ECL-030 C2 (CP-101): completa; el Exhumar con Botar tres esta en
        # test_ecl030.py
        e = self.assert_entrada(14, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(e["exhumar_con_coste"]["n"], 3)

    def test_c014_busca_una_carta_la_pone_en_el_cementerio_y_un_aliado_gana_furia(self):
        g, belfegor, x = self._montar(50)
        tope = g.state.jugadores[P0].castillo[0]
        activar(g, belfegor, 0, x.uid, tope.uid)
        self.assertIs(tope.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 13)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)

    def test_c014_la_furia_dura_el_turno(self):
        g, belfegor, x = self._montar(51)
        activar(g, belfegor, 0, x.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_c014_el_aliado_puede_ser_del_oponente(self):
        g, belfegor, x = self._montar(52)
        y = aliado(g, P1)
        activar(g, belfegor, 0, y.uid)
        self.assertTrue(keywords_efectivas(y) & KW_FURIA)

    def test_c014_una_vez_por_turno(self):
        g, belfegor, x = self._montar(53)
        activar(g, belfegor, 0, x.uid)
        self.assertEqual(activaciones(g, belfegor), [])

    def test_c014_solo_en_tu_vigilia(self):
        g, belfegor, x = self._montar(54)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(activaciones(g, belfegor, P0), [])

    def test_c014_tus_demas_aliados_ganan_1_de_fuerza(self):
        g, belfegor, x = self._montar(55)
        base_x = g.db.get(x.def_id).fuerza
        base_b = g.db.get(belfegor.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(x), base_x + 1)
        self.assertEqual(g.fuerza_efectiva(belfegor), base_b)
        rival = aliado(g, P1)
        self.assertEqual(g.fuerza_efectiva(rival), g.db.get(rival.def_id).fuerza)

    def test_c047_reimpresion_generada(self):
        e = self.assert_entrada(47, completo_carta=True)
        self.assertEqual(e["activadas"], entrada_de(14)["activadas"])
        self.assertEqual(e["exhumar_con_coste"],
                         entrada_de(14)["exhumar_con_coste"])
        g, belfegor, x = self._montar(56, numero=47)
        activar(g, belfegor, 0, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)


# ======================================================================
# #024 / #060 Estirpe Maldita (parcial)
# ======================================================================
class Estirpe024(PlantillaCartas):
    def _montar(self, seed, numero=24):
        g = montar(seed)
        estirpe = colocar(g, P0, numero, Zone.CEMENTERIO)
        x = aliado(g, P0, maximo=2)
        return g, estirpe, x

    def test_c024_entrada_del_catalogo(self):
        e = self.assert_entrada(24, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["resolucion_talisman"]["elige"], 1)
        self.assertNotIn("FALTAN", e["pendiente"])

    def test_c024_desterrarlo_un_aliado_de_coste_2_o_menos_gana_furia(self):
        g, estirpe, x = self._montar(60)
        activar(g, estirpe, 0, x.uid)
        self.assertIs(estirpe.zona, Zone.DESTIERRO)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)

    def test_c024_sin_duracion_expresa_la_furia_es_indefinida(self):
        g, estirpe, x = self._montar(61)
        activar(g, estirpe, 0, x.uid)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        g.state.expirar_efectos_comienzo_turno(P1)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)
        g.state.mover(x, Zone.CEMENTERIO, razon="test")
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_c024_solo_aliados_de_coste_2_o_menos(self):
        g, estirpe, x = self._montar(62)
        caro = aliado(g, P0, minimo=3)
        aliado(g, P0, maximo=2)
        g.aplicar(activaciones(g, estirpe)[0])
        self.assertIn(x.uid, g.elecciones[0].candidatos)
        self.assertNotIn(caro.uid, g.elecciones[0].candidatos)

    def test_c024_el_aliado_puede_ser_del_oponente(self):
        g, estirpe, x = self._montar(63)
        y = aliado(g, P1, maximo=2)
        activar(g, estirpe, 0, y.uid)
        self.assertTrue(keywords_efectivas(y) & KW_FURIA)

    def test_c024_solo_se_usa_desde_el_cementerio(self):
        g, estirpe, x = self._montar(64)
        g.state.jugadores[P0].cementerio.remove(estirpe)
        estirpe.zona = Zone.MANO
        g.state.jugadores[P0].mano.append(estirpe)
        self.assertEqual(activaciones(g, estirpe), [])

    def test_c060_reimpresion_generada(self):
        e = self.assert_entrada(60, completo_carta=True)
        self.assertEqual(e["activadas"], entrada_de(24)["activadas"])
        g, estirpe, x = self._montar(65, numero=60)
        activar(g, estirpe, 0, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)


if __name__ == "__main__":
    unittest.main(verbosity=1)
