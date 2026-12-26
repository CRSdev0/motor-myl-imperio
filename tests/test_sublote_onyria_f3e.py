"""Sublote F3-E de Onyria: 10 diseños únicos (15 fichas con variantes).

Cubre:
* 3010 / 3170 Reflejo Maldito (Talismán) — E2
* 3011 / 3171 Perder la Razón (Talismán) — E1
* 3048 Septimus (Aliado)
* 3056 Long John Silver (Aliado)
* 3067 Hundir Barcos (Talismán)
* 3082 / 3181 Dinosaurio Allosaurus (Aliado)
* 3098 / 3197 Capitán Flint (Aliado)
* 3103 / 3202 Lobon (Aliado)
* 3325 El Cazador (Aliado)
* 3332 Conan Doyle (Talismán) — E3
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ALIADO_C1 = 3022          # Sombrerero Loco (Aliado coste 1)
ALIADO_C2 = 3005          # Peter Pan (Aliado coste 2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado coste 3)
ALIADO_C4 = 3003          # Padre Dagon (Aliado coste 4)
DINO_MEGA = 3042          # Dinosaurio Megalosaurus (Aliado Dinosaurio)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
TALISMAN_C1 = 3384        # Ciempiés SP (Talismán coste 1, anula <= 3)

FICHAS_F3E = (
    3010, 3170,
    3011, 3171,
    3048,
    3056,
    3067,
    3082, 3181,
    3098, 3197,
    3103, 3202,
    3325,
    3332,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _colocar_aliado_listo(g, jugador, def_id, zona=Zone.LINEA_DEFENSA, turno_entrada=1):
    c = colocar_onyria(g, jugador, def_id, zona)
    c.turno_entrada_juego = turno_entrada
    return c


def _cerrar_ventanas(g, max_pasos=30):
    for _ in range(max_pasos):
        if not g.elecciones:
            break
        pend = g.elecciones[0]
        if pend.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _clave_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    return decls[idx].get("clave") if isinstance(idx, int) and 0 <= idx < len(decls) else None


def _activar(g, jugador, fuente, clave):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave
    ]
    assert acts, f"No se encontró activación {clave!r} para {fuente}"
    g.aplicar(acts[0])


class TestCatalogoF3E(unittest.TestCase):
    def test_fichas_f3e_completas_en_catalogo(self):
        for cid in FICHAS_F3E:
            ent = entrada_de_onyria(cid)
            self.assertTrue(ent.get("completo"), f"#{cid} completo != True")
            self.assertTrue(ent.get("completo_carta"), f"#{cid} completo_carta != True")


class TestReflejoMaldito(unittest.TestCase):
    """#3010 / #3170 Reflejo Maldito (E2)."""

    def test_c3010_destierro_no_anulable_y_roba_con_0_cartas(self):
        g = partida_onyria(seed=101)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 3)
        reflejo = colocar_onyria(g, P0, 3010, Zone.MANO)
        tope = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        # Rival tiene anulador en mano pero Reflejo Maldito no puede ser Anulado
        _oros(g, P1, 2)
        anulador = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        a_rival = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, a_rival)

        g.aplicar(Action.jugar(reflejo.uid))
        if g.en_curso:
            ok, motivo = g.puede_anular_marco(g.en_curso[-1], fuente=anulador)
            self.assertFalse(ok)
            self.assertEqual(motivo, "inmunidad")
        _cerrar_ventanas(g)
        # Elegimos 0 cartas para barajar: aún así debe robar 1 carta
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([]))
        _cerrar_ventanas(g)
        self.assertEqual(reflejo.zona, Zone.DESTIERRO)
        self.assertEqual(tope.zona, Zone.MANO)
        self.assertEqual(a_rival.zona, Zone.LINEA_DEFENSA)

    def test_c3010_baraja_suma_coste_4_incluye_oros_y_rechaza_5(self):
        g = partida_onyria(seed=102)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 3)
        reflejo = colocar_onyria(g, P0, 3010, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)

        oro_r = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        a2_r = _colocar_aliado_listo(g, P1, ALIADO_C2)
        a2_p = _colocar_aliado_listo(g, P0, ALIADO_C2)
        a3_r = _colocar_aliado_listo(g, P1, ALIADO_C3)
        for c in (a2_r, a2_p, a3_r):
            _neutralizar(g, c)

        g.aplicar(Action.jugar(reflejo.uid))
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        # Suma 5 (2 + 3) rechazada por el validador
        self.assertFalse(pend.validador_eleccion((a2_r.uid, a3_r.uid)))
        # Suma 4 (2 + 2 + 0 de Oro) aceptada
        self.assertTrue(pend.validador_eleccion((a2_r.uid, a2_p.uid, oro_r.uid)))
        g.aplicar(Action.elegir_cartas([a2_r.uid, a2_p.uid, oro_r.uid]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([a2_r.uid, a2_p.uid, oro_r.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(a2_r.zona, Zone.CASTILLO)
        self.assertEqual(a2_p.zona, Zone.CASTILLO)
        self.assertEqual(oro_r.zona, Zone.CASTILLO)
        self.assertEqual(a3_r.zona, Zone.LINEA_DEFENSA)

    def test_c3010_bloquea_botar_y_desterrar_castillos_hasta_proximo_turno_no_combate_ni_coste(self):
        g = partida_onyria(seed=103)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 3)
        reflejo = colocar_onyria(g, P0, 3010, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        g.aplicar(Action.jugar(reflejo.uid))
        _cerrar_ventanas(g)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([]))
        _cerrar_ventanas(g)

        # En el mismo turno (turno 2): efectos Botar y Desterrar desde Castillo bloqueados
        n_cast_p1 = len(g.state.jugadores[P1].castillo)
        E.botar(g, P0, n=2, a="rival")
        self.assertEqual(len(g.state.jugadores[P1].castillo), n_cast_p1)
        tope_p1 = g.state.jugadores[P1].castillo[0]
        mov = g.desterrar_varias([tope_p1], razon="desterrada")
        self.assertEqual(mov, [])
        self.assertEqual(tope_p1.zona, Zone.CASTILLO)

        # Coste desde Castillo NO bloqueado (_prevalidado=True / razon="coste_desterrar_castillo")
        mov_coste = g.desterrar_varias(
            [tope_p1], razon="coste_desterrar_castillo", _prevalidado=True,
        )
        self.assertEqual(mov_coste, [tope_p1.uid])
        self.assertEqual(tope_p1.zona, Zone.DESTIERRO)

        # Turno del oponente (turno 3): sigue bloqueando efectos sobre Castillos
        g._avanzar_turno()
        self.assertEqual(g.state.turno, 3)
        self.assertIsNotNone(g.castillos_protegidos_efectos())
        n_cast_p0 = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=1, a="rival")
        self.assertEqual(len(g.state.jugadores[P0].castillo), n_cast_p0)

        # Comienzo de tu próximo turno (turno 4): expira la restricción
        g._avanzar_turno()
        self.assertEqual(g.state.turno, 4)
        self.assertIsNone(g.castillos_protegidos_efectos())
        E.botar(g, P0, n=1, a="rival")
        self.assertEqual(len(g.state.jugadores[P1].castillo), n_cast_p1 - 2)

    def test_c3170_variante_secreta_reflejo_maldito(self):
        g = partida_onyria(seed=104)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 3)
        reflejo = colocar_onyria(g, P0, 3170, Zone.MANO)
        tope = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        g.aplicar(Action.jugar(reflejo.uid))
        _cerrar_ventanas(g)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([]))
        _cerrar_ventanas(g)
        self.assertEqual(reflejo.zona, Zone.DESTIERRO)
        self.assertEqual(tope.zona, Zone.MANO)
        self.assertIsNotNone(g.castillos_protegidos_efectos())


class TestPerderLaRazon(unittest.TestCase):
    """#3011 / #3171 Perder la Razón (E1)."""

    def test_c3011_exhumar_y_al_ser_anulado_genera_dos_oros_aliados(self):
        g = partida_onyria(seed=111)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 3)
        # Exhumar: jugable desde Cementerio
        perder = colocar_onyria(g, P0, 3011, Zone.CEMENTERIO)
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        self.assertIn(perder, g.exhumables(P0))

        # Al ser anulado por Ciempiés (#3384), genera 2 Oros para Aliados
        _oros(g, P1, 2)
        ciempies = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        g.aplicar(Action.jugar(perder.uid, via_exhumar=True))
        # Paso D: P0 no responde, P1 juega Ciempiés para anular Perder la Razón
        if g.elecciones and g.elecciones[0].jugador == P0:
            g.aplicar(Action.no_responder())
        anular_acts = [a for a in g.acciones_legales() if a.uid == ciempies.uid]
        self.assertTrue(anular_acts)
        g.aplicar(anular_acts[0])
        _cerrar_ventanas(g)
        self.assertGreaterEqual(
            sum(c.cantidad for c in g.state.jugadores[P0].creditos_oro_virtual), 2
        )

    def test_c3011_muestra_6_juega_coste_3_sin_coste_conserva_orden_tope(self):
        g = partida_onyria(seed=112)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 2)
        perder = colocar_onyria(g, P0, 3011, Zone.MANO)
        g.state.jugadores[P0].castillo.clear()
        c0 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        c1 = colocar_onyria(g, P0, ALIADO_C3, Zone.CASTILLO)
        c2 = colocar_onyria(g, P0, ALIADO_C4, Zone.CASTILLO)  # coste 4: NO elegible
        c3 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        c4 = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        c5 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        c6 = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)  # 7ma: fuera de las 6
        for c in (c1, c2, c4, c6):
            _neutralizar(g, c)

        g.aplicar(Action.jugar(perder.uid))
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("jugar"))
        pend = g.elecciones[0]
        self.assertIn(c1.uid, pend.candidatos)
        self.assertIn(c4.uid, pend.candidatos)
        self.assertNotIn(c2.uid, pend.candidatos)
        self.assertNotIn(c6.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas([c1.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(c1.zona, Zone.LINEA_DEFENSA)
        # Las 5 restantes y c6 conservan su orden exacto sin barajar
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P0].castillo)],
            [c0.uid, c2.uid, c3.uid, c4.uid, c5.uid, c6.uid],
        )

    def test_c3011_muestra_6_pone_oro_pagado_sin_consumir_cuota_manual(self):
        g = partida_onyria(seed=113)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 2)
        perder = colocar_onyria(g, P0, 3011, Zone.MANO)
        g.state.jugadores[P0].castillo.clear()
        o0 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        c1 = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        c2 = colocar_onyria(g, P0, ALIADO_C3, Zone.CASTILLO)
        c3 = colocar_onyria(g, P0, ALIADO_C4, Zone.CASTILLO)
        c4 = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        o5 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        self.assertFalse(g.state.jugadores[P0].oro_puesto_este_turno)

        g.aplicar(Action.jugar(perder.uid))
        _cerrar_ventanas(g)
        g.aplicar(Action.elegir_opcion("poner_oro"))
        pend = g.elecciones[0]
        self.assertEqual(set(pend.candidatos), {o0.uid, o5.uid})
        g.aplicar(Action.elegir_cartas([o0.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(o0.zona, Zone.ORO_PAGADO)
        self.assertFalse(g.state.jugadores[P0].oro_puesto_este_turno)
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P0].castillo)],
            [c1.uid, c2.uid, c3.uid, c4.uid, o5.uid],
        )

    def test_c3171_variante_secreta_perder_la_razon(self):
        g = partida_onyria(seed=114)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 2)
        perder = colocar_onyria(g, P0, 3171, Zone.MANO)
        g.state.jugadores[P0].castillo.clear()
        c0 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        g.aplicar(Action.jugar(perder.uid))
        _cerrar_ventanas(g)
        g.aplicar(Action.elegir_opcion("ninguna"))
        _cerrar_ventanas(g)
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P0].castillo)],
            [c0.uid, c1.uid],
        )


class TestSeptimus(unittest.TestCase):
    """#3048 Septimus."""

    def test_c3048_reduccion_coste_y_continua_silencia_coste_1(self):
        g = partida_onyria(seed=121)
        _vigilia(g, P0, turno=2)
        septimus = colocar_onyria(g, P0, 3048, Zone.MANO)
        # Sin Aliados de coste <= 1: coste 7 - 3 = 4
        self.assertEqual(g.coste_efectivo(septimus), 4)
        # Con un Aliado de coste 1 en juego: coste 7
        a1 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        self.assertEqual(g.coste_efectivo(septimus), 7)

        # En juego, Septimus silencia cartas de coste 1 (propias y rivales), no coste 2
        g.state.mover(septimus, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        a1_rival = _colocar_aliado_listo(g, P1, ALIADO_C1)
        a2_rival = _colocar_aliado_listo(g, P1, ALIADO_C2)
        self.assertTrue(C.silenciada(g, a1))
        self.assertTrue(C.silenciada(g, a1_rival))
        self.assertFalse(C.silenciada(g, a2_rival))

    def test_c3048_activada_vigilia_modal_destruir_mano_y_cementerio(self):
        from myl.engine.marcos import MarcoHabilidad
        def abrir_modo(g,c,j,modo):
            decls=g._activadas_de(c)
            aa=[a for a in activaciones_onyria(g,c,j)
                if _clave_de(g,c,a)=="activada:septimus_vigilia_modal"
                and modo in (decls[0 if a.objetivo is None else a.objetivo].get("opcion"),
                             decls[0 if a.objetivo is None else a.objetivo].get("opcion_id"),
                             decls[0 if a.objetivo is None else a.objetivo].get("id"))]
            self.assertEqual(len(aa),1,(modo,decls))
            g.aplicar(aa[0])
        def marco(g,c):
            self.assertTrue(g.elecciones)
            self.assertEqual(g.elecciones[0].tipo.name,"RESPUESTA")
            m=g._marco_por_id(g.elecciones[0].marco)
            self.assertIsInstance(m,MarcoHabilidad)
            self.assertEqual(m.fuente,c.uid)
            return m

        for j in (P0,P1):
            for modo in ("destruir","jugar_mano","jugar_cementerio"):
                with self.subTest(jugador=j,modo=modo):
                    g=partida_onyria(seed=122)
                    _vigilia(g,j,turno=2);g.modo_ventana_respuesta="siempre"
                    sept=_colocar_aliado_listo(g,j,3048)
                    if modo=="destruir":
                        obj=_colocar_aliado_listo(g,1-j,ALIADO_C3)
                        _neutralizar(g,obj)
                        otra=_colocar_aliado_listo(g,1-j,ALIADO_C3)
                    else:
                        zona=Zone.MANO if modo=="jugar_mano" else Zone.CEMENTERIO
                        n=ALIADO_C4 if zona is Zone.MANO else ALIADO_C3
                        obj=colocar_onyria(g,j,n,zona)
                        _neutralizar(g,obj)
                    abrir_modo(g,sept,j,modo)
                    if modo!="jugar_mano":
                        # En mesa/Cementerio objetivo público declarado en A,
                        # no opción duplicada en E.
                        if g.elecciones and g.elecciones[0].tipo.name=="CARTAS":
                            self.assertIn(obj.uid,g.elecciones[0].candidatos)
                            g.aplicar(Action.elegir_cartas([obj.uid]))
                        m=marco(g,sept)
                        self.assertIn(obj.uid,[c["uid"] for c in m.objetivos])
                    else:
                        m=marco(g,sept)
                        self.assertNotIn(obj.uid,[c["uid"] for c in m.objetivos])
                    self.assertIs(obj.zona,Zone.LINEA_DEFENSA if modo=="destruir" else zona)
                    _cerrar_ventanas(g)
                    if g.elecciones and g.elecciones[0].tipo.name=="CARTAS":
                        # Sólo Mano puede exigir selección después de D.
                        self.assertEqual(modo,"jugar_mano")
                        self.assertIn(obj.uid,g.elecciones[0].candidatos)
                        g.aplicar(Action.elegir_cartas([obj.uid]))
                        _cerrar_ventanas(g)
                    self.assertEqual(obj.zona,Zone.CEMENTERIO if modo=="destruir" else Zone.LINEA_DEFENSA)
                    if modo=="destruir":self.assertIs(otra.zona,Zone.LINEA_DEFENSA)
                    self.assertEqual([a for a in activaciones_onyria(g,sept,j)
                        if _clave_de(g,sept,a)=="activada:septimus_vigilia_modal"],[])


class TestLongJohnSilver(unittest.TestCase):
    """#3056 Long John Silver."""

    def test_c3056_activada_muestra_mano_y_rival_mil_dos_aliados(self):
        g = partida_onyria(seed=131)
        _vigilia(g, P0, turno=2)
        ljs = _colocar_aliado_listo(g, P0, 3056)
        # Con 0 Aliados en Mano (solo Oro o vacía), no puede activar mostrar Aliado de mano
        oro_m = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        acts_sin = [
            a for a in activaciones_onyria(g, ljs, P0)
            if _clave_de(g, ljs, a) == "activada:long_john_silver_muestra_y_mil"
        ]
        self.assertEqual(acts_sin, [])
        g.state.mover(oro_m, Zone.CEMENTERIO, razon="limpiar")

        mano_a = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, mano_a)
        g.state.jugadores[P1].castillo.clear()
        r0 = colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        r1 = colocar_onyria(g, P1, ALIADO_C1, Zone.CASTILLO)
        r2 = colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        r3 = colocar_onyria(g, P1, ALIADO_C2, Zone.CASTILLO)
        r4 = colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        for c in (r1, r3):
            _neutralizar(g, c)

        _activar(g, P0, ljs, "activada:long_john_silver_muestra_y_mil")
        _cerrar_ventanas(g)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([mano_a.uid]))
        _cerrar_ventanas(g)
        for c in (r0, r1, r2, r3):
            self.assertEqual(c.zona, Zone.CEMENTERIO)
        self.assertEqual(r4.zona, Zone.CASTILLO)

    def test_c3056_disparada_carta_mostrada_guerrero_rival_bota_2(self):
        g = partida_onyria(seed=132)
        _vigilia(g, P0, turno=2)
        ljs_en_juego = _colocar_aliado_listo(g, P0, 3056)  # Aliado Guerrero
        ljs_mano = colocar_onyria(g, P0, 3056, Zone.MANO)
        g.state.jugadores[P1].castillo.clear()
        for _ in range(5):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        g.registrar_cartas_mostradas([ljs_mano.uid], P0, fuente=ljs_en_juego)
        g.despachar_mostradas_pendientes()
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)

        # Negativo: fuente Aliado NO Guerrero no dispara
        no_guerrero = _colocar_aliado_listo(g, P0, ALIADO_C1)
        g.registrar_cartas_mostradas([ljs_mano.uid], P0, fuente=no_guerrero)
        g.despachar_mostradas_pendientes()
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)


class TestHundirBarcos(unittest.TestCase):
    """#3067 Hundir Barcos."""

    def test_c3067_no_anulable_por_aliado_ni_arma_y_baraja_roba(self):
        g = partida_onyria(seed=141)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 2)
        hundir = colocar_onyria(g, P0, 3067, Zone.MANO)
        tope = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        obj = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, obj)

        f_aliado = _colocar_aliado_listo(g, P1, ALIADO_C1)
        f_arma = colocar_onyria(g, P1, ARMA_C1, Zone.LINEA_DEFENSA)
        f_talis = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)

        g.aplicar(Action.jugar(hundir.uid))
        g.aplicar(Action.elegir_cartas([obj.uid]))
        if g.en_curso:
            marco = g.en_curso[-1]
            self.assertFalse(g.puede_anular_marco(marco, fuente=f_aliado)[0])
            self.assertFalse(g.puede_anular_marco(marco, fuente=f_arma)[0])
            self.assertTrue(g.puede_anular_marco(marco, fuente=f_talis)[0])
        _cerrar_ventanas(g)
        self.assertEqual(obj.zona, Zone.CASTILLO)
        self.assertEqual(tope.zona, Zone.MANO)

    def test_c3067_descartado_por_efecto_rival_roba_2_y_oro_pagado(self):
        g = partida_onyria(seed=142)
        _vigilia(g, P1, turno=2)
        hundir = colocar_onyria(g, P0, 3067, Zone.MANO)
        c1 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        c2 = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        fuente_rival = _colocar_aliado_listo(g, P1, ALIADO_C1)

        g.descartar_varias(P0, [hundir], origen="efecto", fuente=fuente_rival)
        _cerrar_ventanas(g)
        self.assertEqual(c1.zona, Zone.MANO)
        self.assertEqual(c2.zona, Zone.MANO)
        self.assertEqual(hundir.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.tipo_efectivo(hundir), CardType.ORO)
        self.assertTrue(C.silenciada(g, hundir))

        # Negativo: efecto propio o coste NO dispara
        g2 = partida_onyria(seed=143)
        _vigilia(g2, P0, turno=2)
        h2 = colocar_onyria(g2, P0, 3067, Zone.MANO)
        f_propia = _colocar_aliado_listo(g2, P0, ALIADO_C1)
        g2.descartar_varias(P0, [h2], origen="efecto", fuente=f_propia)
        _cerrar_ventanas(g2)
        self.assertEqual(h2.zona, Zone.CEMENTERIO)

        g3 = partida_onyria(seed=144)
        _vigilia(g3, P0, turno=2)
        h3 = colocar_onyria(g3, P0, 3067, Zone.MANO)
        f_riv = _colocar_aliado_listo(g3, P1, ALIADO_C1)
        g3.descartar_varias(P0, [h3], origen="coste", fuente=f_riv)
        _cerrar_ventanas(g3)
        self.assertEqual(h3.zona, Zone.CEMENTERIO)


class TestDinosaurioAllosaurus(unittest.TestCase):
    """#3082 / #3181 Dinosaurio Allosaurus."""

    def test_c3082_furia_descarte_por_aliado_y_cementerio_condicionado(self):
        g = partida_onyria(seed=151)
        _vigilia(g, P0, turno=2)
        allo = colocar_onyria(g, P0, 3082, Zone.MANO)
        self.assertTrue(C.keywords_con_auras(g, allo, registrar=False) & K.KW_FURIA)

        descartable = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        en_castillo = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        fuente_aliado = _colocar_aliado_listo(g, P1, ALIADO_C2)
        g.descartar_varias(P0, [allo], origen="efecto", fuente=fuente_aliado)
        # Declarar opcional: aceptar
        if g.elecciones:
            pend = g.elecciones[0]
            if pend.tipo.name == "SI_NO":
                g.aplicar(Action.eleccion(True))
            else:
                g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        # Pagar coste Desterrar 1 de Mano (si pide elegir) y luego elegir Aliado en Castillo
        while g.elecciones:
            _cerrar_ventanas(g)
            if not g.elecciones:
                break
            pend = g.elecciones[0]
            if descartable.uid in pend.candidatos:
                g.aplicar(Action.elegir_cartas([descartable.uid]))
            elif en_castillo.uid in pend.candidatos:
                g.aplicar(Action.elegir_cartas([en_castillo.uid]))
            else:
                break
        _cerrar_ventanas(g)
        self.assertEqual(descartable.zona, Zone.DESTIERRO)
        self.assertEqual(en_castillo.zona, Zone.MANO)
        self.assertEqual(allo.zona, Zone.CEMENTERIO)

        # Con <= 4 cartas en mano: jugable desde Cementerio y cuesta 1 (2 - 1)
        self.assertLessEqual(len(g.state.jugadores[P0].mano), 4)
        self.assertIn(allo, g.exhumables(P0))
        self.assertEqual(g.coste_efectivo(allo), 1)

        # Con >= 5 cartas en mano y sin Dinosaurio: NO jugable desde Cementerio
        for _ in range(5):
            colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        self.assertNotIn(allo, g.exhumables(P0))

        # Controlando Dinosaurio: vuelve a ser jugable y cuesta 1
        _colocar_aliado_listo(g, P0, DINO_MEGA)
        self.assertIn(allo, g.exhumables(P0))
        self.assertEqual(g.coste_efectivo(allo), 1)

    def test_c3181_variante_foil_dinosaurio_allosaurus(self):
        g = partida_onyria(seed=152)
        _vigilia(g, P0, turno=2)
        allo = colocar_onyria(g, P0, 3181, Zone.CEMENTERIO)
        self.assertIn(allo, g.exhumables(P0))
        self.assertEqual(g.coste_efectivo(allo), 1)


class TestCapitanFlint(unittest.TestCase):
    """#3098 / #3197 Capitán Flint."""

    def test_c3098_continua_aliados_mas_1_fuerza(self):
        g = partida_onyria(seed=161)
        _vigilia(g, P0, turno=2)
        flint = _colocar_aliado_listo(g, P0, 3098)
        from plantilla_onyria import neutralizar_onyria
        aliado_p = _colocar_aliado_listo(g, P0, ALIADO_C1)
        aliado_r = _colocar_aliado_listo(g, P1, ALIADO_C1)
        neutralizar_onyria(g, g.db.get(aliado_p.def_id))
        self.assertEqual(g.fuerza_efectiva(flint), def_de_onyria(3098).fuerza + 1)
        self.assertEqual(g.fuerza_efectiva(aliado_p), def_de_onyria(ALIADO_C1).fuerza + 1)
        self.assertEqual(g.fuerza_efectiva(aliado_r), def_de_onyria(ALIADO_C1).fuerza)

    def test_c3098_carta_mostrada_guerrero_destierra_2_cementerio(self):
        g = partida_onyria(seed=162)
        _vigilia(g, P0, turno=2)
        guerrero = _colocar_aliado_listo(g, P0, 3056)  # Aliado Guerrero
        flint_mano = colocar_onyria(g, P0, 3098, Zone.MANO)
        cem1 = colocar_onyria(g, P1, ORO_SIN, Zone.CEMENTERIO)
        cem2 = colocar_onyria(g, P1, ORO_SIN, Zone.CEMENTERIO)

        g.registrar_cartas_mostradas([flint_mano.uid], P0, fuente=guerrero)
        g.despachar_mostradas_pendientes()
        if g.elecciones:
            pend = g.elecciones[0]
            if pend.tipo.name == "SI_NO":
                g.aplicar(Action.eleccion(True))
            else:
                g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        _cerrar_ventanas(g)
        if g.elecciones:
            g.aplicar(Action.elegir_opcion("rival"))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(cem1.zona, Zone.DESTIERRO)
        self.assertEqual(cem2.zona, Zone.DESTIERRO)

    def test_c3197_variante_foil_capitan_flint_continua(self):
        g = partida_onyria(seed=163)
        _vigilia(g, P0, turno=2)
        flint = _colocar_aliado_listo(g, P0, 3197)
        self.assertEqual(g.fuerza_efectiva(flint), def_de_onyria(3197).fuerza + 1)

    def test_c3197_variante_foil_capitan_flint_mostrada(self):
        g = partida_onyria(seed=164)
        _vigilia(g, P0, turno=2)
        no_guerrero = _colocar_aliado_listo(g, P0, ALIADO_C1)
        flint_mano = colocar_onyria(g, P0, 3197, Zone.MANO)
        cem1 = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        cem2 = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        g.registrar_cartas_mostradas([flint_mano.uid], P0, fuente=no_guerrero)
        g.despachar_mostradas_pendientes()
        self.assertEqual(cem1.zona, Zone.CEMENTERIO)
        self.assertEqual(cem2.zona, Zone.CEMENTERIO)


class TestLobon(unittest.TestCase):
    """#3103 / #3202 Lobon."""

    def test_c3103_imbloqueable_y_etb_destruye_oponente_coste_2(self):
        g = partida_onyria(seed=171)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 2)
        lobon = colocar_onyria(g, P0, 3103, Zone.MANO)
        self.assertTrue(C.keywords_con_auras(g, lobon, registrar=False) & K.KW_IMBLOQUEABLE)
        obj2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        obj3 = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, obj2)
        _neutralizar(g, obj3)

        g.aplicar(Action.jugar(lobon.uid))
        _cerrar_ventanas(g)
        if g.elecciones:
            pend = g.elecciones[0]
            if pend.tipo.name == "SI_NO":
                g.aplicar(Action.eleccion(True))
            else:
                g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        if g.elecciones:
            pend = g.elecciones[0]
            self.assertIn(obj2.uid, pend.candidatos)
            self.assertNotIn(obj3.uid, pend.candidatos)
            g.aplicar(Action.elegir_cartas([obj2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(obj2.zona, Zone.CEMENTERIO)
        self.assertEqual(obj3.zona, Zone.LINEA_DEFENSA)

    def test_c3103_activada_vigilia_muestra_manos_y_destierra_aliado(self):
        g = partida_onyria(seed=172)
        _vigilia(g, P0, turno=2)
        lobon = _colocar_aliado_listo(g, P0, 3103)
        a_p0 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        o_p0 = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        a_p1 = colocar_onyria(g, P1, ALIADO_C2, Zone.MANO)
        o_p1 = colocar_onyria(g, P1, ORO_SIN, Zone.MANO)

        _activar(g, P0, lobon, "activada:lobon_muestra_manos_destierra_aliado")
        _cerrar_ventanas(g)
        while g.elecciones:
            pend = g.elecciones[0]
            g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
            _cerrar_ventanas(g)
        self.assertEqual(a_p0.zona, Zone.DESTIERRO)
        self.assertEqual(a_p1.zona, Zone.DESTIERRO)
        self.assertEqual(o_p0.zona, Zone.MANO)
        self.assertEqual(o_p1.zona, Zone.MANO)

    def test_c3202_variante_foil_lobon_etb(self):
        g = partida_onyria(seed=173)
        _vigilia(g, P0, turno=2)
        _oros(g, P0, 2)
        lobon = colocar_onyria(g, P0, 3202, Zone.MANO)
        obj2 = _colocar_aliado_listo(g, P1, TOTEM_C2)
        _neutralizar(g, obj2)
        g.aplicar(Action.jugar(lobon.uid))
        _cerrar_ventanas(g)
        if g.elecciones:
            pend = g.elecciones[0]
            if pend.tipo.name == "SI_NO":
                g.aplicar(Action.eleccion(True))
            else:
                g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([obj2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(obj2.zona, Zone.CEMENTERIO)

    def test_c3202_variante_foil_lobon_activada(self):
        g = partida_onyria(seed=174)
        _vigilia(g, P0, turno=2)
        lobon = _colocar_aliado_listo(g, P0, 3202)
        a_p0 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        o_p1 = colocar_onyria(g, P1, ORO_SIN, Zone.MANO)
        _activar(g, P0, lobon, "activada:lobon_muestra_manos_destierra_aliado")
        _cerrar_ventanas(g)
        while g.elecciones:
            pend = g.elecciones[0]
            g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
            _cerrar_ventanas(g)
        self.assertEqual(a_p0.zona, Zone.DESTIERRO)
        self.assertEqual(o_p1.zona, Zone.MANO)


class TestElCazador(unittest.TestCase):
    """#3325 El Cazador."""

    def test_c3325_guerra_jugable_sin_coste_y_etb_hasta_dos_coste_2(self):
        g = partida_onyria(seed=181)
        _vigilia(g, P1, turno=2)
        cazador = colocar_onyria(g, P0, 3325, Zone.MANO)
        at1 = _colocar_aliado_listo(g, P1, ALIADO_C1, Zone.LINEA_ATAQUE)
        at2 = _colocar_aliado_listo(g, P1, ALIADO_C2, Zone.LINEA_ATAQUE)
        at3 = _colocar_aliado_listo(g, P1, ALIADO_C3, Zone.LINEA_ATAQUE)
        # Con solo 2 ataques del rival: NO gratis
        g.state.registrar_historial(P1, "ataque", inst=at1)
        g.state.registrar_historial(P1, "ataque", inst=at2)
        self.assertFalse(g.puede_sin_coste_alternativo(P0, cazador)[0])

        # Con 3 ataques del rival: SÍ jugable sin coste en Guerra de Talismanes
        g.state.registrar_historial(P1, "ataque", inst=at3)
        self.assertTrue(g.puede_sin_coste_alternativo(P0, cazador)[0])

        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        acts_gratis = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA and a.uid == cazador.uid and a.sin_coste
        ]
        self.assertTrue(acts_gratis)
        g.aplicar(acts_gratis[0])
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn(at1.uid, pend.candidatos)
        self.assertIn(at2.uid, pend.candidatos)
        self.assertNotIn(at3.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas([at1.uid, at2.uid]))
        _cerrar_ventanas(g)
        for a in (at1, at2):
            self.assertTrue(C.silenciada(g, a))
            self.assertTrue(g.es_indestructible(a))
            self.assertEqual(g.fuerza_efectiva(a), 0)

        g._concluir_efectos_de_turno()
        self.assertFalse(C.silenciada(g, at1))
        self.assertFalse(g.es_indestructible(at1))
        self.assertGreater(g.fuerza_efectiva(at1), 0)


class TestConanDoyle(unittest.TestCase):
    """#3332 Conan Doyle (E3)."""

    def test_c3332_no_anulable_descuento_salida_efecto_fase_final_y_modos(self):
        g = partida_onyria(seed=191)
        _vigilia(g, P0, turno=2)
        conan = colocar_onyria(g, P0, 3332, Zone.MANO)
        self.assertEqual(g.coste_efectivo(conan), 2)

        # Salida por efecto propio NO reduce el coste de P0
        a_propio = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, a_propio)
        f_propia = _colocar_aliado_listo(g, P0, ALIADO_C2)
        E.destruir(g, P0, carta=a_propio.uid, a="todos", fuente=f_propia)
        self.assertEqual(g.coste_efectivo(conan), 2)

        # Salida de cualquier Aliado (propio o rival) por efecto controlado por P1: reduce a 1
        a_rival = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, a_rival)
        f_rival = _colocar_aliado_listo(g, P1, ALIADO_C2)
        E.destruir(g, P1, carta=a_rival.uid, a="todos", fuente=f_rival)
        self.assertEqual(g.coste_efectivo(conan), 1)

        # Jugable en Fase Final del oponente (paso b) con 1 Oro, modo Cementerio
        _oros(g, P0, 1)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.prioridad = P0
        acts_ff = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA and a.uid == conan.uid
        ]
        self.assertTrue(acts_ff)
        # No hay Aliados propios en Mano: solo modo Cementerio. Una
        # opcion inexistente no debe ser elegida artificialmente.
        self.assertIs(a_propio.zona, Zone.CEMENTERIO)
        _oros(g, P1, 1)
        f_an = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        g.modo_ventana_respuesta = "siempre"
        g.aplicar(acts_ff[0])
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertEqual(set(g.elecciones[0].candidatos), {a_propio.uid})
            g.aplicar(Action.elegir_cartas([a_propio.uid]))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        m = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(m.uid, conan.uid)
        self.assertEqual(m.coste_pagado, 1)
        self.assertEqual({(x["ref"], x["uid"]) for x in m.objetivos},
                         {("aliado", a_propio.uid)})
        self.assertIs(a_propio.zona, Zone.CEMENTERIO)
        self.assertFalse(g.puede_anular_marco(m, fuente=f_an)[0])
        self.assertFalse(any(a.tipo is ActionType.JUGAR_CARTA and a.uid == f_an.uid
                             for a in g.acciones_legales(P1)))
        _cerrar_ventanas(g)
        self.assertEqual(a_propio.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a_propio.controller, P0)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)
        self.assertEqual(conan.zona, Zone.CEMENTERIO)

        # También funciona en Fase Final propia, modo Mano
        g2 = partida_onyria(seed=192)
        _vigilia(g2, P0, turno=2)
        _oros(g2, P0, 2)
        conan2 = colocar_onyria(g2, P0, 3332, Zone.MANO)
        aliado_m = colocar_onyria(g2, P0, ALIADO_C2, Zone.MANO)
        _neutralizar(g2, aliado_m)
        g2.state.tp = TP.FASE_FINAL_LIBRE
        g2.state.prioridad = P0
        acts_ff2 = [
            a for a in g2.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA and a.uid == conan2.uid
        ]
        self.assertTrue(acts_ff2)
        g2.aplicar(acts_ff2[0])
        if g2.elecciones and g2.elecciones[0].tipo.name == "OPCION":
            g2.aplicar(Action.elegir_opcion("mano"))
        _cerrar_ventanas(g2)
        if g2.elecciones:
            g2.aplicar(Action.elegir_cartas([aliado_m.uid]))
            _cerrar_ventanas(g2)
        self.assertEqual(aliado_m.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
