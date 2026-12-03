"""F4 oleada 3 / D.HIST: #080 Armaros, #089 Abraham (parcial), #120 Raguel
(parcial), #129 Los Senalados, #155 Yehadiel, #160 Martires (parcial),
#161 Cuatro Esposas, #176 Tesoro de Bandido, #230 Trono divino y #285
Infernum vox (fragmento datos/programas/oleada3_hist.json; #120 extiende
A1_buscar y #285 extiende base.json).

Un test por clausula (nombres test_cNNN_*, ver plantilla_cartas.py). El
contrato del historial esta en test_historial_turno.py.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    def_de, definicion_libre, entrada_de, eventos, jugar_desde_mano, partida,
    poner_oro_en_reserva, relleno, uids,
)
from myl.engine import condiciones as COND  # noqa: E402
from myl.engine import modcoste as M  # noqa: E402

P0, P1 = 0, 1


def nueva(seed):
    """Partida de la plantilla sin el historial del reparto inicial (el Oro
    inicial entra en el turno 0)."""
    g = partida(seed)
    for p in g.state.jugadores:
        p.historial.clear()
    g.primer_turno = False
    g.state.turno = 4
    return g


def responder(g, opcion=None, elegir=None, limite=40):
    """Contesta las elecciones pendientes (ventanas sin responder, la
    declaracion de disparadores opcionales los declara todos)."""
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


def responder_ventanas(g):
    while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        g.aplicar(Action.no_responder())


def iniciar(g, fuente, indice=0):
    """Activa la habilidad y solo cierra las ventanas de respuesta: las
    elecciones de cartas quedan pendientes para el test."""
    acc = [a for a in activaciones(g, fuente)
           if a.objetivo == indice or a.objetivo is None]
    assert acc, (indice, activaciones(g, fuente))
    g.aplicar(acc[0])
    responder_ventanas(g)


def declarar(g, usar=True):
    assert g.elecciones, "no hay declaracion pendiente"
    assert g.elecciones[0].parametro == "declaracion_disparadores"
    g.aplicar(Action.elegir_cartas((-1,) if usar else ()))


def elegir(g, *uids_):
    """Elige cartas en la eleccion pendiente y la confirma si sigue abierta
    (la seleccion de hasta N es acumulativa: repetirla la confirma)."""
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(tuple(uids_)))
    if g.elecciones and g.elecciones[0] is e:
        g.aplicar(Action.elegir_cartas(tuple(uids_)))


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar(g, fuente, indice=0, *objetivos, opcion=None):
    acc = [a for a in activaciones(g, fuente)
           if a.objetivo == indice or a.objetivo is None]
    assert acc, (indice, activaciones(g, fuente))
    g.aplicar(acc[0])
    responder(g, opcion=opcion, elegir=objetivos)


def a_fase_final(g, resolver=True):
    g.state.tp = TP.INICIO_FASE_FINAL
    g.auto_avanzar()
    if resolver:
        responder(g)


def def_aliado(g, *, coste=None, minimo=None, maximo=None):
    usados = {c.def_id for j in g.state.jugadores for c in j.todas()}

    def vale(d, con_entrada):
        if d.tipo is not CardType.ALIADO or d.id in usados:
            return False
        if (d.id in g.habilidades) != con_entrada:
            return False
        if d.fuerza is None or d.coste_oro is None:
            return False
        if coste is not None and d.coste_oro != coste:
            return False
        if minimo is not None and d.coste_oro < minimo:
            return False
        if maximo is not None and d.coste_oro > maximo:
            return False
        return True

    for d in DB.all():
        if vale(d, False):
            return d
    # Reserva: al conectar cartas el pool sin entrada se agota. Sirve un Aliado
    # ya conectado SIN `programa` (entrar no dispara nada).
    def _sin_alterar(d) -> bool:
        entrada = g.habilidades.get(d.id) or {}
        return not any(entrada.get(k) for k in (
            "programa", "activadas", "continuas", "restricciones",
            "modificadores_coste", "coste_propio", "limites"))

    for d in DB.all():
        if vale(d, True) and _sin_alterar(d):
            return d
    # Ultimo recurso: repetir una definicion ya presente (p. ej. el unico
    # Aliado de coste 0 del pool). El fixture no exige copias distintas. Se
    # evitan las que alteran costes (p. ej. #010 Belcebu sube el coste de tus
    # Aliados y falsea el conteo del test).
    for exigir_sin_costes in (True, False):
        for d in DB.all():
            if d.tipo is not CardType.ALIADO or d.fuerza is None:
                continue
            if d.coste_oro is None:
                continue
            if coste is not None and d.coste_oro != coste:
                continue
            if minimo is not None and d.coste_oro < minimo:
                continue
            if maximo is not None and d.coste_oro > maximo:
                continue
            if exigir_sin_costes:
                entrada = g.habilidades.get(d.id) or {}
                if entrada.get("modificadores_coste") or entrada.get("coste_propio"):
                    continue
            return d
    raise AssertionError("sin Aliado de relleno")


def poner_def(g, jugador, d, zona):
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def mano(g, j=P0):
    return g.state.jugadores[j].mano


def hist(g, jugador, evento):
    return [r for r in g.state.jugadores[jugador].historial
            if r.evento == evento]


def jugar_pagando(g, inst, objetivo=None):
    """Juega ``inst`` pagando con Oros REALES en la Reserva (los conteos que
    recorren la mesa no admiten el Oro de prueba, que no esta en la base)."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.inactivo = 1 - j
    g.state.tp = TP.VIGILIA_LIBRE
    relleno(g, j, Zone.RESERVA_ORO, g.coste_efectivo(inst, jugador=j),
            CardType.ORO)
    g.aplicar(Action.jugar(inst.uid, objetivo))


def con_oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


# ======================================================================
# #080 Armaros
# ======================================================================
class Armaros080(PlantillaCartas):
    def _montar(self, seed, propios=(1, 2), rivales=(0, 1, 2, 3)):
        g = nueva(seed)
        relleno(g, P0, Zone.CASTILLO, 10)
        relleno(g, P1, Zone.CASTILLO, 10)
        for c in propios:
            poner_def(g, P0, def_aliado(g, coste=c), Zone.LINEA_DEFENSA)
        riv = [poner_def(g, P1, def_aliado(g, coste=c), Zone.LINEA_DEFENSA)
               for c in rivales]
        return g, riv, colocar(g, P0, 80, Zone.MANO)

    def test_c080_entrada_del_catalogo(self):
        e = self.assert_entrada(80, completo_carta=True)
        self.assertEqual(len(e["coste_propio"]), 1)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])

    def test_c080_sin_jugadas_cuesta_su_coste(self):
        g, _, arm = self._montar(1)
        self.assertEqual(g.coste_efectivo(arm, jugador=P0), 3)

    def test_c080_reduce_un_oro_si_jugaste_aliados_de_coste_1_o_mas(self):
        g, _, arm = self._montar(2)
        jugar_desde_mano(g, poner_def(g, P0, def_aliado(g, coste=1),
                                      Zone.MANO))
        self.assertEqual(g.coste_efectivo(arm, jugador=P0), 2)

    def test_c080_un_aliado_de_coste_0_no_activa_la_reduccion(self):
        g, _, arm = self._montar(3)
        jugar_desde_mano(g, poner_def(g, P0, def_aliado(g, coste=0),
                                      Zone.MANO))
        self.assertEqual(g.coste_efectivo(arm, jugador=P0), 3)

    def test_c080_la_reduccion_es_de_un_oro_aunque_juegues_varios(self):
        g, _, arm = self._montar(4)
        for c in (1, 2):
            jugar_desde_mano(g, poner_def(g, P0, def_aliado(g, coste=c),
                                          Zone.MANO))
        self.assertEqual(g.coste_efectivo(arm, jugador=P0), 2)

    def test_c080_lo_que_jugo_el_rival_no_cuenta(self):
        g, _, arm = self._montar(5)
        g.state.registrar_historial(P1, "jugada", tipo_carta="aliado",
                                    coste=2)
        self.assertEqual(g.coste_efectivo(arm, jugador=P0), 3)

    def test_c080_la_reduccion_no_dura_al_turno_siguiente(self):
        g, _, arm = self._montar(6)
        jugar_desde_mano(g, poner_def(g, P0, def_aliado(g, coste=1),
                                      Zone.MANO))
        g._avanzar_turno()
        g._avanzar_turno()
        self.assertEqual(g.coste_efectivo(arm, jugador=P0), 3)

    def test_c080_etb_baraja_hasta_tantas_como_aliados_de_distinto_coste(self):
        # propios: coste 1 y 2 (y Armaros, coste 3) = 3 costes distintos
        g, riv, arm = self._montar(7, rivales=(0, 1, 2, 2, 3))
        jugar_pagando(g, arm)
        responder(g, elegir=uids(riv))
        barajadas = [c for c in riv if c.zona is Zone.CASTILLO]
        self.assertEqual(len(barajadas), 3)
        self.assertTrue(all(g.db.get(c.def_id).coste_oro <= 2
                            for c in barajadas))
        self.assertIs([c for c in riv
                       if g.db.get(c.def_id).coste_oro == 3][0].zona,
                      Zone.LINEA_DEFENSA)

    def test_c080_dos_aliados_del_mismo_coste_cuentan_una_vez(self):
        g, riv, arm = self._montar(8, propios=(2, 2), rivales=(0, 1, 2))
        jugar_pagando(g, arm)             # costes 2 y 3 = 2 distintos
        responder(g, elegir=uids(riv))
        self.assertEqual(len([c for c in riv if c.zona is Zone.CASTILLO]), 2)

    def test_c080_etb_roba_dos_cartas(self):
        g, riv, arm = self._montar(9)
        jugar_pagando(g, arm)
        responder(g, opcion="0")
        self.assertEqual(len(mano(g)), 2)

    def test_c080_etb_puede_barajar_menos_o_ninguna(self):
        g, riv, arm = self._montar(10)
        jugar_pagando(g, arm)
        responder(g, opcion="0")
        self.assertTrue(all(c.zona is Zone.LINEA_DEFENSA for c in riv))


# ======================================================================
# #089 Abraham (parcial)
# ======================================================================
class Abraham089(PlantillaCartas):
    def _montar(self, seed, mano_n=2):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 14)
        abr = colocar(g, P0, 89, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(abr)
        cartas = relleno(g, P0, Zone.MANO, mano_n)
        return g, abr, cartas

    def _inicio_turno_rival(self, g, elegir=None):
        a_fase_final(g)
        responder(g, elegir=elegir)

    def test_c089_entrada_del_catalogo(self):
        # ECL-029 P5: la tercera clausula es un escudo EN LINEA
        # (`interrumpe_movimiento`), ya no una disparada `movida`.
        e = self.assert_entrada(89, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["comienzo_turno"])
        self.assertTrue(e["interrumpe_movimiento"])
        self.assertEqual(e["programa"][0]["turno"], "oponente")
        self.assertEqual(len(e["continuas"]), 1)

    def test_c089_no_puede_perder_su_habilidad(self):
        from myl.engine import continuas as C
        from myl.engine.cards import EFECTO_SILENCIO
        g, abr, _ = self._montar(1)
        otro = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        for c in (abr, otro):
            g.state.agregar_efecto_temporal(c, EFECTO_SILENCIO, fuente=None)
        self.assertTrue(C.silenciada(g, otro))
        self.assertFalse(C.silenciada(g, abr))

    def test_c089_sin_dano_en_tu_turno_anterior_puedes_desterrar_para_robar(self):
        g, abr, cartas = self._montar(2)
        antes = len(mano(g))
        self._inicio_turno_rival(g, elegir=[cartas[0].uid])
        self.assertEqual(g.state.turno_de, P1)
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)
        # +1 del robo de fin de turno, -1 desterrada, +1 robada
        self.assertEqual(len(mano(g)), antes + 1)

    def test_c089_si_hiciste_dano_en_tu_turno_anterior_no_se_declara(self):
        g, abr, cartas = self._montar(3)
        g.state.registrar_historial(P0, "dano_hecho", cantidad=2)
        antes = len(mano(g))
        self._inicio_turno_rival(g, elegir=[cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.MANO)
        self.assertEqual(len(mano(g)), antes + 1)       # solo el robo del turno

    def test_c089_el_dano_de_hace_dos_turnos_no_cuenta(self):
        g, abr, cartas = self._montar(4)
        g.state.turno -= 2
        g.state.registrar_historial(P0, "dano_hecho", cantidad=2)
        g.state.turno += 2
        self._inicio_turno_rival(g, elegir=[cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)

    def test_c089_no_se_declara_en_tu_propio_turno(self):
        g, abr, cartas = self._montar(5)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        a_fase_final(g)
        responder(g, elegir=[cartas[0].uid])
        self.assertEqual(g.state.turno_de, P0)
        self.assertIs(cartas[0].zona, Zone.MANO)


# ======================================================================
# #120 Raguel (parcial; extiende A1_buscar)
# ======================================================================
class Raguel120(PlantillaCartas):
    def _montar(self, seed):
        g = nueva(seed)
        colocar(g, P0, 120, Zone.LINEA_DEFENSA)
        d = next(x for x in DB.by_type(CardType.TALISMAN)
                 if x.coste_oro is not None)
        t0 = poner_def(g, P0, d, Zone.MANO)
        t1 = poner_def(g, P1, d, Zone.MANO)
        return g, t0, t1

    def test_c120_entrada_del_catalogo(self):
        # ECL-028 H1 (CP-092): completa con las dos restricciones de Oro.
        e = self.assert_entrada(120, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(len(e["modificadores_coste"]), 1)
        self.assertEqual(len(e["restricciones"]), 2)

    def test_c120_el_primer_talisman_del_turno_no_cuesta_mas(self):
        g, t0, t1 = self._montar(1)
        self.assertEqual(g.coste_efectivo(t0, jugador=P0),
                         g.db.get(t0.def_id).coste_oro)

    def test_c120_ya_jugaste_talismanes_cuesta_un_oro_adicional(self):
        g, t0, t1 = self._montar(2)
        base = g.coste_efectivo(t0, jugador=P0)
        g.state.registrar_historial(P0, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(g.coste_efectivo(t0, jugador=P0), base + 1)

    def test_c120_alcanza_a_los_dos_jugadores_segun_su_propio_historial(self):
        g, t0, t1 = self._montar(3)
        base1 = g.coste_efectivo(t1, jugador=P1)
        g.state.registrar_historial(P0, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(g.coste_efectivo(t1, jugador=P1), base1)
        g.state.registrar_historial(P1, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(g.coste_efectivo(t1, jugador=P1), base1 + 1)

    def test_c120_jugar_otros_tipos_no_activa_el_recargo(self):
        g, t0, t1 = self._montar(4)
        base = g.coste_efectivo(t0, jugador=P0)
        g.state.registrar_historial(P0, "jugada", tipo_carta="aliado",
                                    coste=2)
        self.assertEqual(g.coste_efectivo(t0, jugador=P0), base)

    def test_c120_el_recargo_se_acaba_con_el_turno(self):
        g, t0, t1 = self._montar(5)
        base = g.coste_efectivo(t0, jugador=P0)
        g.state.registrar_historial(P0, "jugada", tipo_carta="talisman",
                                    coste=1)
        g._avanzar_turno()
        g._avanzar_turno()
        self.assertEqual(g.coste_efectivo(t0, jugador=P0), base)

    def test_c120_sin_raguel_en_juego_no_hay_recargo(self):
        g, t0, t1 = self._montar(6)
        raguel = g.state.jugadores[P0].linea_defensa[0]
        g.state.mover(raguel, Zone.CEMENTERIO, razon="prueba")
        base = g.coste_efectivo(t0, jugador=P0)
        g.state.registrar_historial(P0, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(g.coste_efectivo(t0, jugador=P0), base)


# ======================================================================
# #129 Los Senalados
# ======================================================================
class Senalados129(PlantillaCartas):
    def _montar(self, seed):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 14)
        se = colocar(g, P0, 129, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(se)
        se.turno_entrada_juego = g.state.turno - 1
        return g, se

    def _atacar(self, g, se, bloqueador=None):
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([se.uid]))
        if bloqueador is not None:
            g.bloqueos = {bloqueador.uid: se.uid}
        g._asignar_dano()

    def test_c129_entrada_del_catalogo(self):
        e = self.assert_entrada(129, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["fase_final"])
        self.assertEqual(e["programa"][0]["turno"], "ambos")
        self.assertEqual(len(e["restricciones"]), 1)

    def test_c129_imbloqueable(self):
        g, se = self._montar(1)
        self.assertTrue(g.es_imbloqueable(se))

    def test_c129_no_puede_portar_armas(self):
        g, se = self._montar(2)
        otro = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        arma = relleno(g, P0, Zone.MANO, 1, CardType.ARMA)[0]
        self.assertIsNotNone(g._prohibicion_portar_arma(se))
        self.assertIsNone(g._prohibicion_portar_arma(otro))
        with self.assertRaises(Exception) as cm:
            g._validar_portador_arma(P0, arma, se.uid)
        self.assertIn("no puede portar", str(cm.exception))
        self.assertIs(g._validar_portador_arma(P0, arma, otro.uid), otro)

    def test_c129_si_hizo_dano_al_castillo_gana_2_de_fuerza_permanente(self):
        g, se = self._montar(3)
        base = g.db.get(se.def_id).fuerza
        self._atacar(g, se)
        self.assertEqual(hist(g, P0, "dano_hecho")[0].uid, se.uid)
        a_fase_final(g)
        self.assertEqual(g.fuerza_efectiva(se), base + 2)

    def test_c129_sin_dano_no_gana_fuerza(self):
        g, se = self._montar(4)
        base = g.db.get(se.def_id).fuerza
        a_fase_final(g)
        self.assertEqual(g.fuerza_efectiva(se), base)

    def test_c129_bloqueado_sin_dano_no_gana_fuerza(self):
        g, se = self._montar(5)
        base = g.db.get(se.def_id).fuerza
        bloq = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        bloq.turno_entrada_juego = g.state.turno - 1
        bloq.fuerza_mod = 10
        self._atacar(g, se, bloq)
        a_fase_final(g)
        self.assertEqual(hist(g, P0, "dano_hecho"), [])
        self.assertEqual(g.fuerza_efectiva(se), base)

    def test_c129_solo_gana_una_vez_por_el_dano_de_ese_turno(self):
        g, se = self._montar(6)
        base = g.db.get(se.def_id).fuerza
        self._atacar(g, se)
        a_fase_final(g)               # Fase Final de P0: +2
        a_fase_final(g)               # Fase Final de P1: el dano fue de otro turno
        self.assertEqual(g.fuerza_efectiva(se), base + 2)


# ======================================================================
# #155 Yehadiel
# ======================================================================
class Yehadiel155(PlantillaCartas):
    def _montar(self, seed):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 14)
        yeh = colocar(g, P0, 155, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(yeh)
        return g, yeh

    def test_c155_entrada_del_catalogo(self):
        e = self.assert_entrada(155, completo_carta=True)
        self.assertEqual(e["coste_propio"][0]["minimo"], 0)
        self.assertEqual([p["evento"] for p in e["programa"]], ["fase_final"])

    def test_c155_reduce_un_oro_por_cada_aliado_que_controles_minimo_0(self):
        g = nueva(1)
        yeh = colocar(g, P0, 155, Zone.MANO)
        self.assertEqual(g.coste_efectivo(yeh, jugador=P0), 4)
        poner_def(g, P0, def_aliado(g), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(yeh, jugador=P0), 3)
        for _ in range(5):
            poner_def(g, P0, def_aliado(g), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(yeh, jugador=P0), 0)

    def test_c155_los_aliados_del_oponente_no_reducen_el_coste(self):
        g = nueva(2)
        yeh = colocar(g, P0, 155, Zone.MANO)
        poner_def(g, P1, def_aliado(g), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(yeh, jugador=P0), 4)

    def test_c155_fase_final_hasta_tantas_como_talismanes_y_aliados_jugados(self):
        g, yeh = self._montar(3)
        for tipo in ("aliado", "talisman", "aliado", "arma"):
            g.state.registrar_historial(P0, "jugada", tipo_carta=tipo,
                                        coste=1)
        g.state.registrar_historial(P1, "jugada", tipo_carta="aliado",
                                    coste=1)
        propias = relleno(g, P0, Zone.CEMENTERIO, 4)
        rivales = relleno(g, P1, Zone.CEMENTERIO, 3)
        a_fase_final(g, resolver=False)
        declarar(g)
        self.assertIn("quedan 3 de 3", g.elecciones[0].prompt)
        elegir(g, propias[0].uid, rivales[0].uid)       # Baraja dos
        elegir(g, rivales[1].uid)                       # Destierra la tercera
        self.assertIs(propias[0].zona, Zone.CASTILLO)
        self.assertIs(rivales[0].zona, Zone.CASTILLO)
        self.assertIs(rivales[1].zona, Zone.DESTIERRO)
        self.assertIs(propias[1].zona, Zone.CEMENTERIO)

    def test_c155_sin_talismanes_ni_aliados_jugados_no_hay_nada_que_repartir(self):
        g, yeh = self._montar(4)
        relleno(g, P0, Zone.CEMENTERIO, 3)
        g.state.registrar_historial(P0, "jugada", tipo_carta="arma", coste=1)
        a_fase_final(g)
        pend = [e for e in g.elecciones if e.parametro != "declaracion_disparadores"]
        self.assertFalse(pend)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 3)

    def test_c155_es_opcional(self):
        g, yeh = self._montar(5)
        relleno(g, P0, Zone.CEMENTERIO, 2)
        g.state.registrar_historial(P0, "jugada", tipo_carta="aliado",
                                    coste=1)
        a_fase_final(g, resolver=False)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)

    def test_c155_solo_en_tu_fase_final(self):
        g, yeh = self._montar(6)
        relleno(g, P0, Zone.CEMENTERIO, 2)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.registrar_historial(P0, "jugada", tipo_carta="aliado",
                                    coste=1)
        a_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)


# ======================================================================
# #160 Martires (parcial)
# ======================================================================
class Martires160(PlantillaCartas):
    def _montar(self, seed):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 14)
        mar = colocar(g, P0, 160, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(mar)
        mar.turno_entrada_juego = g.state.turno - 1
        return g, mar

    def _atacar(self, g, mar, bloqueador=None):
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([mar.uid]))
        responder(g)
        if bloqueador is not None:
            g.bloqueos = {bloqueador.uid: mar.uid}
        g._asignar_dano()

    def test_c160_entrada_del_catalogo(self):
        e = self.assert_entrada(160, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["ataque", "fase_final"])
        self.assertEqual(e["programa"][0]["pasos"][0]["v"],
                         "regla_global_batalla")
        self.assertEqual(e["programa"][1]["turno"], "ambos")

    def test_c160_en_la_fase_final_si_atacó_lo_destierra(self):
        g, mar = self._montar(1)
        self._atacar(g, mar)
        a_fase_final(g)
        self.assertIs(mar.zona, Zone.DESTIERRO)

    def test_c160_si_no_atacó_no_se_destierra(self):
        g, mar = self._montar(2)
        a_fase_final(g)
        self.assertIs(mar.zona, Zone.LINEA_DEFENSA)

    def test_c160_se_destierra_aunque_el_ataque_fuera_bloqueado(self):
        g, mar = self._montar(3)
        bloq = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        bloq.turno_entrada_juego = g.state.turno - 1
        bloq.fuerza_mod = 3 - g.db.get(bloq.def_id).fuerza
        self._atacar(g, mar, bloq)
        a_fase_final(g)
        self.assertIs(mar.zona, Zone.DESTIERRO)

    def test_c160_solo_cuenta_el_ataque_de_este_turno(self):
        g, mar = self._montar(4)
        g.state.registrar_historial(P0, "ataque", inst=mar)
        g._avanzar_turno()
        g._avanzar_turno()
        a_fase_final(g)
        self.assertIs(mar.zona, Zone.LINEA_DEFENSA)

    def test_c160_al_atacar_no_se_pueden_jugar_cartas(self):
        g, mar = self._montar(5)
        carta = colocar(g, P0, 0, Zone.MANO)
        self.assertTrue(g.puede_jugar_carta(P0, carta)[0])
        self._atacar(g, mar)
        self.assertFalse(g.puede_jugar_carta(P0, carta)[0])
        # La prohibición es global: alcanza también al rival.
        self.assertFalse(g.puede_jugar_carta(P1, colocar(g, P1, 0,
                                                         Zone.MANO))[0])

    def test_c160_al_atacar_no_se_pueden_utilizar_habilidades(self):
        g, mar = self._montar(6)
        d = definicion_libre(g, CardType.ALIADO, excluir={160})
        fuente = colocar(g, P0, d.numero, Zone.LINEA_DEFENSA)
        g.habilidades[fuente.def_id] = {
            "nombre": d.nombre,
            "activadas": [{"clave": "fixture:act", "una_vez_por_turno": False,
                           "programa": [{"v": "robar",
                                         "params": {"n": 1}}]}],
        }
        g.registrar_habilidades_de(fuente)
        self.assertTrue(g.puede_activar_habilidad(fuente, "fixture:act")[0])
        self._atacar(g, mar)
        self.assertFalse(g.puede_activar_habilidad(fuente, "fixture:act")[0])

    def test_c160_la_prohibicion_caduca_en_la_fase_final(self):
        g, mar = self._montar(7)
        carta = colocar(g, P0, 0, Zone.MANO)
        self._atacar(g, mar)
        self.assertFalse(g.puede_jugar_carta(P0, carta)[0])
        a_fase_final(g, resolver=False)
        self.assertTrue(g.puede_jugar_carta(P0, carta)[0])

    def test_c160_las_habilidades_disparadas_siguen_funcionando(self):
        g, mar = self._montar(8)
        # «Utilizar habilidades» es ACTIVAR (AMB-129): una disparada de la
        # misma carta sigue resolviéndose.
        self.assertEqual(len(eventos(g, "ataque_dispara")), 0)
        self._atacar(g, mar)
        self.assertTrue(eventos(g, "ataque_dispara"))


# ======================================================================
# #161 Cuatro Esposas
# ======================================================================
class CuatroEsposas161(PlantillaCartas):
    def _montar(self, seed, cementerio=4):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 14)
        esp = colocar(g, P0, 161, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(esp)
        cem = relleno(g, P0, Zone.CEMENTERIO, cementerio)
        g.state.tp = TP.VIGILIA_LIBRE
        return g, esp, cem

    def test_c161_entrada_del_catalogo(self):
        e = self.assert_entrada(161, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual([p["evento"] for p in e["programa"]], ["fase_final"])

    def test_c161_no_puede_atacar(self):
        g, esp, _ = self._montar(1)
        self.assertTrue(g.es_no_atacable(esp))

    def test_c161_vigilia_baraja_hasta_tantas_cartas_como_su_fuerza(self):
        g, esp, cem = self._montar(2)
        fuerza = g.fuerza_efectiva(esp)
        self.assertEqual(fuerza, 3)
        iniciar(g, esp)
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, fuerza))
        elegir(g, *uids(cem[:3]))
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cem[:3]))
        self.assertIs(cem[3].zona, Zone.CEMENTERIO)
        self.assertEqual(sum(r.cantidad for r in hist(g, P0, "barajo")), 3)

    def test_c161_la_fuerza_modificada_cambia_el_maximo(self):
        g, esp, cem = self._montar(3, cementerio=6)
        esp.fuerza_mod = 2
        iniciar(g, esp)
        self.assertEqual(g.elecciones[0].maximo, 5)

    def test_c161_puede_barajar_menos_o_ninguna(self):
        g, esp, cem = self._montar(4)
        iniciar(g, esp)
        elegir(g)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cem))

    def test_c161_la_activada_es_de_una_vez_por_turno(self):
        g, esp, cem = self._montar(5)
        iniciar(g, esp)
        elegir(g, cem[0].uid)
        self.assertFalse(activaciones(g, esp))

    def test_c161_fase_final_si_no_barajaste_el_oponente_bota_tres(self):
        g, esp, cem = self._montar(6)
        antes = len(g.state.jugadores[P1].castillo)
        a_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 3)

    def test_c161_si_barajaste_cartas_este_turno_no_bota(self):
        g, esp, cem = self._montar(7)
        iniciar(g, esp)
        elegir(g, cem[0].uid)
        antes = len(g.state.jugadores[P1].castillo)
        a_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)

    def test_c161_barajar_cero_cartas_no_cuenta_como_barajar(self):
        g, esp, cem = self._montar(8)
        iniciar(g, esp)
        elegir(g)
        antes = len(g.state.jugadores[P1].castillo)
        a_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 3)

    def test_c161_solo_en_tu_fase_final(self):
        g, esp, cem = self._montar(9)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        antes = len(g.state.jugadores[P1].castillo)
        a_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 1)


# ======================================================================
# #176 Tesoro de Bandido
# ======================================================================
class Tesoro176(PlantillaCartas):
    def _en_reserva(self, seed):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 12)
        tes = colocar(g, P0, 176, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(tes)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = g.state.activo = P0
        return g, tes

    def test_c176_entrada_del_catalogo(self):
        e = self.assert_entrada(176, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(len(e["continuas"]), 1)

    def test_c176_etb_busca_un_aliado_o_bandido_en_tu_castillo(self):
        g = nueva(1)
        relleno(g, P1, Zone.CASTILLO, 8)
        aliado = relleno(g, P0, Zone.CASTILLO, 1)[0]
        relleno(g, P0, Zone.CASTILLO, 2, CardType.ARMA)
        relleno(g, P0, Zone.CASTILLO, 1, CardType.TOTEM)
        rito = colocar(g, P0, 139, Zone.CASTILLO)       # Bandido (Talisman)
        tes = colocar(g, P0, 176, Zone.MANO)
        poner_oro_en_reserva(g, tes)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {aliado.uid, rito.uid})
        g.aplicar(Action.elegir_cartas((rito.uid,)))
        responder(g)
        self.assertIs(rito.zona, Zone.MANO)

    def test_c176_vigilia_sin_oros_puestos_pone_un_oro_del_cementerio_oponente(self):
        g, tes = self._en_reserva(2)
        oros = relleno(g, P1, Zone.CEMENTERIO, 2, CardType.ORO)
        no_oro = relleno(g, P1, Zone.CEMENTERIO, 1)
        activar(g, tes, 0, oros[1].uid)
        self.assertIs(oros[1].zona, Zone.RESERVA_ORO)
        self.assertEqual(oros[1].controller, P0)
        self.assertIn(oros[1], g.state.jugadores[P0].reserva_oro)
        self.assertIs(oros[0].zona, Zone.CEMENTERIO)
        self.assertIs(no_oro[0].zona, Zone.CEMENTERIO)

    def test_c176_solo_ofrece_los_oros_del_cementerio_oponente(self):
        g, tes = self._en_reserva(3)
        propio = relleno(g, P0, Zone.CEMENTERIO, 1, CardType.ORO)[0]
        rival = relleno(g, P1, Zone.CEMENTERIO, 1, CardType.ORO)[0]
        iniciar(g, tes)
        if g.elecciones:
            self.assertEqual(list(g.elecciones[0].candidatos), [rival.uid])
            responder(g)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.RESERVA_ORO)

    def test_c176_si_pusiste_un_oro_en_juego_este_turno_no_se_ofrece(self):
        g, tes = self._en_reserva(4)
        relleno(g, P1, Zone.CEMENTERIO, 1, CardType.ORO)
        oro = colocar(g, P0, 285, Zone.MANO)
        poner_oro_en_reserva(g, oro)
        responder(g)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(activaciones(g, tes))

    def test_c176_poner_oros_por_efecto_tambien_cuenta(self):
        from myl.engine import efectos as E
        g, tes = self._en_reserva(5)
        relleno(g, P1, Zone.CEMENTERIO, 2, CardType.ORO)
        self.assertTrue(activaciones(g, tes))
        E.aplicar(g, ["poner_en_juego"], P0, n=1, desde="cementerio_rival",
                  filtro="oro", fuente=None)
        responder(g)
        self.assertEqual(len(hist(g, P0, "entrada")), 1)
        self.assertFalse(activaciones(g, tes))

    def test_c176_los_oros_que_puso_el_rival_no_cuentan(self):
        g, tes = self._en_reserva(6)
        relleno(g, P1, Zone.CEMENTERIO, 1, CardType.ORO)
        g.state.registrar_historial(P1, "entrada", tipo_carta="oro")
        self.assertTrue(activaciones(g, tes))

    def test_c176_aliados_bandido_ganan_1_de_fuerza(self):
        g, tes = self._en_reserva(7)
        bandido = colocar(g, P0, 127, Zone.LINEA_DEFENSA)
        otro = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        base_b = g.db.get(bandido.def_id).fuerza
        base_o = g.db.get(otro.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(bandido), base_b + 1)
        self.assertEqual(g.fuerza_efectiva(otro), base_o)

    def test_c176_el_bono_es_solo_para_tus_aliados(self):
        g, tes = self._en_reserva(8)
        bandido = colocar(g, P1, 127, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(bandido),
                         g.db.get(bandido.def_id).fuerza)


# ======================================================================
# #230 Trono divino
# ======================================================================
class Trono230(PlantillaCartas):
    def _montar(self, seed, armas=1, totems=1):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 12)
        tr = colocar(g, P0, 230, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(tr)
        if armas:
            # #287 conecto la ultima Arma libre: el fixture coloca Armas
            # concretas (colocar no registra sus habilidades) en vez de pedir
            # relleno sin entrada.
            for numero in (170, 172)[:armas]:
                colocar(g, P0, numero, Zone.LINEA_APOYO)
        if totems:
            for numero in (144, 174)[:totems]:
                colocar(g, P0, numero, Zone.LINEA_APOYO)
        return g, tr

    def _vigilia(self, g):
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()

    def test_c230_entrada_del_catalogo(self):
        e = self.assert_entrada(230, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["comienzo_vigilia"])
        self.assertEqual(len(e["restricciones"]), 1)

    def test_c230_con_dos_armas_y_o_totems_mira_la_primera_y_la_pone_en_la_mano(self):
        g, tr = self._montar(1)
        top = g.state.jugadores[P0].castillo[0]
        self._vigilia(g)
        declarar(g)
        elegir(g, top.uid)
        self.assertIs(top.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 11)

    def test_c230_o_la_pone_en_el_cementerio(self):
        g, tr = self._montar(2)
        top = g.state.jugadores[P0].castillo[0]
        self._vigilia(g)
        declarar(g)
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(top.zona, Zone.CEMENTERIO)
        self.assertEqual(len(mano(g)), 0)

    def test_c230_solo_mira_la_primera_carta(self):
        g, tr = self._montar(3)
        top, segunda = list(g.state.jugadores[P0].castillo)[:2]
        self._vigilia(g)
        declarar(g)
        self.assertEqual(tuple(g.elecciones[0].candidatos), (top.uid,))
        elegir(g, top.uid)
        self.assertIs(segunda.zona, Zone.CASTILLO)

    def test_c230_dos_armas_o_dos_totems_tambien_valen(self):
        for armas, totems in ((2, 0), (0, 2)):
            g, tr = self._montar(4, armas=armas, totems=totems)
            self._vigilia(g)
            self.assertTrue(g.elecciones, (armas, totems))
            self.assertEqual(g.elecciones[0].parametro,
                             "declaracion_disparadores")

    def test_c230_con_menos_de_dos_no_se_declara(self):
        g, tr = self._montar(5, armas=1, totems=0)
        self._vigilia(g)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 12)

    def test_c230_las_cartas_del_oponente_no_cuentan(self):
        g, tr = self._montar(6, armas=1, totems=0)
        relleno(g, P1, Zone.LINEA_APOYO, 1, CardType.TOTEM)
        self._vigilia(g)
        self.assertFalse(g.elecciones)

    def test_c230_es_opcional(self):
        g, tr = self._montar(7)
        self._vigilia(g)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 12)

    def test_c230_solo_en_tu_vigilia(self):
        g, tr = self._montar(8)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self._vigilia(g)
        self.assertFalse(g.elecciones and g.elecciones[0].jugador == P0
                         and g.elecciones[0].parametro
                         == "declaracion_disparadores")

    # -- la primera Arma o Totem de coste 2 o mas no puede ser Anulado -------
    def _def_tipo(self, g, tipo, coste_min=None, coste_max=None):
        candidatos = []
        for d in DB.all():
            if (d.tipo is tipo
                    and d.coste_oro is not None
                    and (coste_min is None or d.coste_oro >= coste_min)
                    and (coste_max is None or d.coste_oro <= coste_max)):
                candidatos.append(d)
        libres = [d for d in candidatos if d.id not in g.habilidades]
        if libres:
            return libres[0]
        if candidatos:
            return candidatos[0]
        raise AssertionError("sin carta")

    def _anulable(self, g, inst, objetivo=None, jugador=P0):
        """Juega ``inst`` pagando con Oros reales y devuelve si el marco de su
        jugada se puede anular al llegar al Paso D."""
        visto = []
        orig = g._paso_d_y_e_jugada

        def espia(*a, **k):
            visto.append(g.puede_anular_marco(g.en_curso[-1]))
            return orig(*a, **k)

        g._paso_d_y_e_jugada = espia
        g.state.turno_de = g.state.activo = jugador
        g.state.inactivo = 1 - jugador
        g.state.tp = TP.VIGILIA_LIBRE
        relleno(g, jugador, Zone.RESERVA_ORO,
                g.coste_efectivo(inst, jugador=jugador), CardType.ORO)
        g.aplicar(Action.jugar(inst.uid, objetivo))
        responder(g)
        return visto[0]

    def _mano_con(self, g, tipo, coste_min=None, coste_max=None, jugador=P0):
        return poner_def(g, jugador, self._def_tipo(g, tipo, coste_min,
                                                    coste_max), Zone.MANO)

    def test_c230_la_primera_arma_de_coste_2_o_mas_no_puede_ser_anulada(self):
        g, tr = self._montar(10, armas=0, totems=0)
        port = poner_def(g, P0, def_aliado(g), Zone.LINEA_DEFENSA)
        arma = self._mano_con(g, CardType.ARMA, coste_min=2)
        ok, motivo = self._anulable(g, arma, port.uid)
        self.assertFalse(ok)
        self.assertEqual(motivo, "inmunidad")

    def test_c230_la_primera_totem_de_coste_2_o_mas_no_puede_ser_anulado(self):
        g, tr = self._montar(11, armas=0, totems=0)
        totem = self._mano_con(g, CardType.TOTEM, coste_min=2)
        self.assertFalse(self._anulable(g, totem)[0])

    def test_c230_la_segunda_si_puede_ser_anulada(self):
        g, tr = self._montar(12, armas=0, totems=0)
        t1 = self._mano_con(g, CardType.TOTEM, coste_min=2)
        t2 = self._mano_con(g, CardType.TOTEM, coste_min=2)
        self.assertFalse(self._anulable(g, t1)[0])
        self.assertEqual(self._anulable(g, t2), (True, ""))

    def test_c230_un_totem_de_coste_1_no_gasta_la_inmunidad(self):
        g, tr = self._montar(13, armas=0, totems=0)
        barato = self._mano_con(g, CardType.TOTEM, coste_max=1)
        caro = self._mano_con(g, CardType.TOTEM, coste_min=2)
        self.assertEqual(self._anulable(g, barato), (True, ""))
        self.assertFalse(self._anulable(g, caro)[0])

    def test_c230_un_aliado_no_es_inmune(self):
        g, tr = self._montar(14, armas=0, totems=0)
        aliado = self._mano_con(g, CardType.ALIADO, coste_min=2)
        self.assertEqual(self._anulable(g, aliado), (True, ""))

    def test_c230_solo_las_jugadas_de_tu_turno_y_tuyas(self):
        g, tr = self._montar(15, armas=0, totems=0)
        del_rival = self._mano_con(g, CardType.TOTEM, coste_min=2, jugador=P1)
        self.assertEqual(self._anulable(g, del_rival, jugador=P1),
                         (True, ""))

    def test_c230_sin_trono_en_juego_no_hay_inmunidad(self):
        g, tr = self._montar(16, armas=0, totems=0)
        g.state.mover(tr, Zone.CEMENTERIO, razon="prueba")
        totem = self._mano_con(g, CardType.TOTEM, coste_min=2)
        self.assertEqual(self._anulable(g, totem), (True, ""))


# ======================================================================
# #285 Infernum vox (extiende base.json)
# ======================================================================
class Infernum285(PlantillaCartas):
    def _montar(self, seed, zona=Zone.MANO):
        g = nueva(seed)
        for j in (P0, P1):
            relleno(g, j, Zone.CASTILLO, 14)
        inf = colocar(g, P0, 285, zona)
        g.registrar_habilidades_de(inf)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = g.state.activo = P0
        return g, inf

    def test_c285_entrada_del_catalogo(self):
        e = self.assert_entrada(285, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(len(e["continuas"]), 1)

    def test_c285_etb_roba_una_carta(self):
        g, inf = self._montar(1)
        poner_oro_en_reserva(g, inf)
        responder(g)
        self.assertEqual(len(mano(g)), 1)

    def test_c285_vigilia_sin_oros_puestos_lo_pones_de_tu_mano_en_tu_reserva(self):
        g, inf = self._montar(2)
        acc = activaciones(g, inf)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        responder(g)
        self.assertIs(inf.zona, Zone.RESERVA_ORO)
        self.assertIn(inf, g.state.jugadores[P0].reserva_oro)
        self.assertEqual(inf.controller, P0)
        self.assertEqual(len(mano(g)), 1)          # su ETB: roba una carta

    def test_c285_ponerlo_asi_no_consume_el_oro_de_turno(self):
        g, inf = self._montar(3)
        g.aplicar(activaciones(g, inf)[0])
        responder(g)
        self.assertFalse(g.state.jugadores[P0].oro_puesto_este_turno)
        self.assertEqual(len(hist(g, P0, "entrada")), 1)

    def test_c285_si_pusiste_un_oro_en_juego_este_turno_no_se_ofrece(self):
        g, inf = self._montar(4)
        otro = colocar(g, P0, 176, Zone.MANO)
        poner_oro_en_reserva(g, otro)
        responder(g)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(activaciones(g, inf))

    def test_c285_los_oros_del_rival_no_impiden_ponerlo(self):
        g, inf = self._montar(5)
        g.state.registrar_historial(P1, "entrada", tipo_carta="oro")
        self.assertTrue(activaciones(g, inf))

    def test_c285_no_se_ofrece_fuera_de_la_vigilia_propia(self):
        g, inf = self._montar(6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertFalse(activaciones(g, inf, P0))

    def test_c285_mira_seis_cartas_del_tope_de_un_castillo_y_las_devuelve(self):
        g, inf = self._montar(7, zona=Zone.RESERVA_ORO)
        antes = [c.uid for c in g.state.jugadores[P0].castillo]
        iniciar(g, inf)
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            elif e.tipo.value == "orden":
                g.aplicar(Action.elegir_orden(
                    [c for c in e.candidatos if c not in e.eleccion_uids][0]))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        mirada = eventos(g, "mirar_resuelto")
        self.assertEqual(len(mirada), 1)
        self.assertEqual(mirada[0].datos["cantidad"], 6)
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P0].castillo),
                         sorted(antes))

    def test_c285_los_aliados_oponentes_pierden_1_de_fuerza(self):
        g, inf = self._montar(8, zona=Zone.RESERVA_ORO)
        riv = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        propio = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        self.assertEqual(g.fuerza_efectiva(riv),
                         g.db.get(riv.def_id).fuerza - 1)
        self.assertEqual(g.fuerza_efectiva(propio),
                         g.db.get(propio.def_id).fuerza)

    def test_c285_la_perdida_de_fuerza_solo_rige_en_juego(self):
        g, inf = self._montar(9, zona=Zone.MANO)
        riv = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        self.assertEqual(g.fuerza_efectiva(riv), g.db.get(riv.def_id).fuerza)


if __name__ == "__main__":
    unittest.main()
