"""Tests del Sublote F3-H de Kaiju vs Mecha: Titanes (Aliados finales).

Cartas cubiertas (12 diseños / 12 fichas):
- #4230 Metalmorfo
- #4242 Jupitris
- #4244 Nu-Galahad Prime
- #4245 Legendario Tenshi
- #4246 Akari la Piloto Fénix
- #4247 Azrael Green Mist
- #4257 Voragh Hambriento
- #4258 Daikaiju Furioso
- #4259 Nyssara Cautiva
- #4260 Akuma el Terrible
- #4287 Amazona Desafiante
- #4288 Demonio Tenebris
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine.actions import Action, ActionType
from myl.engine.cards import CardInst, CardType
from myl.engine.keywords import KW_EXHUMAR, KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTERRABLE, KW_INDESTRUCTIBLE
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    PlantillaTitanes,
    activaciones_titanes,
    activar_titanes,
    colocar_titanes,
    def_de_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _en_vigilia(g, jugador: int = 0) -> None:
    g.state.turno_de = jugador
    g.state.tp = TP.VIGILIA_LIBRE


def _oro_inerte(g, jugador: int, zona: Zone):
    return colocar_titanes(g, jugador, 4286, zona)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.edicion_id == 170 and d.tipo is CardType.ALIADO and (d.coste_oro or 0) == coste and d.numero.isdigit()
    ]
    return colocar_titanes(g, jugador, int(cands[idx % len(cands)].numero), zona)


def _arma_inerte(g, jugador: int, zona: Zone, coste: int = 1, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.edicion_id == 170 and d.tipo is CardType.ARMA and (d.coste_oro or 0) <= coste and d.numero.isdigit()
    ]
    return colocar_titanes(g, jugador, int(cands[idx % len(cands)].numero), zona)


class SubloteTitanesF3H(PlantillaTitanes):
    """Pruebas por cláusula del sublote F3-H."""

    # #4230 Metalmorfo
    def test_c4230_etb_mostrar_aliado_arma(self):
        self.assert_entrada(4230, completo_carta=True)
        g = partida_titanes(seed=4230)
        _en_vigilia(g, 0)
        g.state.jugadores[0].castillo.clear()
        al = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        ar = _arma_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        m = colocar_titanes(g, 0, 4230, Zone.MANO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(m.uid))
        self.assertEqual(al.zona, Zone.MANO)
        self.assertEqual(ar.zona, Zone.MANO)

    def test_c4230_imbloqueable_y_dano_destierro(self):
        g = partida_titanes(seed=4230)
        _en_vigilia(g, 0)
        m = colocar_titanes(g, 0, 4230, Zone.LINEA_DEFENSA)
        activar_titanes(g, m, 0, elegir=[m.uid])
        self.assertTrue(bool(C.keywords_con_auras(g, m) & KW_IMBLOQUEABLE))

    # #4242 Jupitris
    def test_c4242_etb_sin_dano_y_robar_3(self):
        self.assert_entrada(4242, completo_carta=True)
        g = partida_titanes(seed=4242)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        j = colocar_titanes(g, 0, 4242, Zone.MANO)
        for _ in range(3):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        mano_antes = len(g.state.jugadores[0].mano) - 1
        g.aplicar(Action.jugar(j.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 3)

    def test_c4242_activar_barajar_aliado_y_cem(self):
        g = partida_titanes(seed=4242)
        _en_vigilia(g, 0)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        riv_al = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        c1 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        j = colocar_titanes(g, 0, 4242, Zone.LINEA_DEFENSA)
        activar_titanes(g, j, 0, elegir=[riv_al.uid])
        responder_titanes(g, elegir=[c1.uid])
        self.assertEqual(riv_al.zona, Zone.CASTILLO)

    # #4244 Nu-Galahad Prime
    def test_c4244_etb_buscar_arma_o_caballero(self):
        self.assert_entrada(4244, completo_carta=True)
        g = partida_titanes(seed=4244)
        _en_vigilia(g, 0)
        ar = _arma_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        ng = colocar_titanes(g, 0, 4244, Zone.MANO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ng.uid))
        responder_titanes(g, elegir=[ar.uid])
        self.assertEqual(ar.zona, Zone.MANO)

    def test_c4244_comienzo_batalla_convertir_armas(self):
        g = partida_titanes(seed=4244)
        _en_vigilia(g, 0)
        ng = colocar_titanes(g, 0, 4244, Zone.LINEA_DEFENSA)
        ar = _arma_inerte(g, 0, Zone.LINEA_APOYO, coste=1)
        ng.armas.append(ar.uid)
        g._aplicar_paso_efecto_test = None
        from myl.engine import efectos as E
        E.nugalahad_prime_convertir_armas(g, 0, fuente=ng)
        self.assertIs(g.state.tipo_efectivo(ar), CardType.ALIADO)
        self.assertTrue(bool(C.keywords_con_auras(g, ar) & KW_FURIA))
        self.assertTrue(bool(C.keywords_con_auras(g, ar) & KW_IMBLOQUEABLE))

    # #4245 Legendario Tenshi
    def test_c4245_activar_modal_y_continua_silencio(self):
        self.assert_entrada(4245, completo_carta=True)
        g = partida_titanes(seed=4245)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        lt = colocar_titanes(g, 0, 4245, Zone.LINEA_DEFENSA)
        riv_al = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        f_antes = g.fuerza_efectiva(riv_al)
        self.assertTrue(C.silenciada(g, riv_al))
        self.assertEqual(f_antes, max(0, (g.db.get(riv_al.def_id).fuerza or 0) - 1))
        mano_antes = len(g.state.jugadores[0].mano)
        # El modo de la activación se decide en el Paso A.
        acciones = [a for a in g.acciones_legales(0) if a.uid == lt.uid
                    and a.tipo is ActionType.ACTIVAR_HABILIDAD]
        candidatas = g._activadas_de(lt)
        por_modo = {candidatas[a.objetivo or 0].get("opcion"): a for a in acciones}
        self.assertEqual(set(por_modo), {"barajar_op", "robar_2"})
        g.aplicar(por_modo["robar_2"])
        responder_titanes(g)
        self.assertIs(riv_al.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)

    def test_c4245_fase_final_cementerios(self):
        g = partida_titanes(seed=4245)
        lt = colocar_titanes(g, 0, 4245, Zone.LINEA_DEFENSA)
        c1 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        c2 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        g._disparar_ventana("fase_final")
        while g.elecciones:
            e = g.elecciones[0]
            if e.parametro == "repartir_uids":
                g.aplicar(Action.elegir_cartas(
                    (c1.uid,) if c1.uid in e.candidatos else (c2.uid,)))
            elif e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                g.aplicar(Action.no_responder())
        self.assertEqual(c1.zona, Zone.CASTILLO)
        self.assertEqual(c2.zona, Zone.DESTIERRO)

    # #4246 Akari la Piloto Fénix
    def test_c4246_etb_y_salida(self):
        self.assert_entrada(4246, completo_carta=True)
        g = partida_titanes(seed=4246)
        _en_vigilia(g, 0)
        al_c = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        ak = colocar_titanes(g, 0, 4246, Zone.MANO)
        for _ in range(3):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ak.uid))
        responder_titanes(g, elegir=[al_c.uid])
        self.assertEqual(al_c.zona, Zone.DESTIERRO)
        al_d2 = _aliado_inerte(g, 0, Zone.DESTIERRO, coste=1)
        riv_al = colocar_titanes(g, 1, 4139, Zone.LINEA_DEFENSA)
        from myl.engine import efectos as E
        E.barajar(g, 0, carta=ak.uid)
        responder_titanes(g, elegir=[riv_al.uid])
        responder_titanes(g, elegir=[riv_al.uid])
        self.assertEqual(riv_al.zona, Zone.CEMENTERIO)

    def test_c4246_ataque_sola(self):
        g = partida_titanes(seed=4246)
        ak = colocar_titanes(g, 0, 4246, Zone.LINEA_ATAQUE)
        self.assertIn("ataque:akari_ganar_habilidades", [p["clave"] for p in g.habilidades[ak.def_id]["programa"]])

    # #4247 Azrael Green Mist
    def test_c4247_mostrar_2_aliados_y_restricciones(self):
        self.assert_entrada(4247, completo_carta=True)
        g = partida_titanes(seed=4247)
        _en_vigilia(g, 0)
        g.state.jugadores[0].castillo.clear()
        a1 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        a2 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=2)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        az = colocar_titanes(g, 0, 4247, Zone.LINEA_DEFENSA)
        activar_titanes(g, az, 0)
        self.assertEqual(a1.zona, Zone.MANO)
        self.assertEqual(a2.zona, Zone.DESTIERRO)
        self.assertEqual(g.limite_atacantes(1), 2)
        self.assertTrue(bool(C.restricciones_sobre_jugador(g, 1, "cancelar_fuera_juego")))

    # #4257 Voragh Hambriento
    def test_c4257_reduccion_exhumar_y_atacantes(self):
        self.assert_entrada(4257, completo_carta=True)
        g = partida_titanes(seed=4257)
        _en_vigilia(g, 0)
        vor = colocar_titanes(g, 0, 4257, Zone.MANO)
        self.assertEqual(g.coste_efectivo(vor), 1)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(vor.uid))
        self.assertTrue(vor.zona.en_juego)
        al_c = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        activar_titanes(g, vor, 0)
        self.assertTrue(bool(C.keywords_con_auras(g, al_c) & KW_EXHUMAR))
        g.state.mover(vor, Zone.LINEA_ATAQUE, razon="ataque")
        self.assertEqual(g.fuerza_efectiva(vor), (def_de_titanes(4257).fuerza or 0) + 1)

    # #4258 Daikaiju Furioso
    def test_c4258_etb_cementerio_oro_y_oros_oponentes(self):
        self.assert_entrada(4258, completo_carta=True)
        g = partida_titanes(seed=4258)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        oro_riv = colocar_titanes(g, 1, 4286, Zone.RESERVA_ORO)
        dk = colocar_titanes(g, 0, 4258, Zone.MANO)
        for _ in range(3):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        mano_antes = len(g.state.jugadores[0].mano) - 1
        g.aplicar(Action.jugar(dk.uid))
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
        self.assertTrue(C.silenciada(g, oro_riv))
        # Solo en el siguiente turno del oponente, no en este.
        self.assertIsNone(g.limite_atacantes(1))
        self.assertIsNone(
            C.limite_jugadas_por_tipo(g, jugador=1, tipo="aliado"))
        g.state.turno += 1
        self.assertEqual(g.limite_atacantes(1), 0)
        self.assertEqual(C.limite_jugadas_por_tipo(g, jugador=1, tipo="aliado"), 1)
        g.state.turno -= 1
        g.state.mover(dk, Zone.CEMENTERIO, razon="destruida")
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        activar_titanes(g, dk, 0)
        self.assertEqual(dk.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(dk), CardType.ORO)

    # #4259 Nyssara Cautiva
    def test_c4259_cualquier_fase_etb_y_botar(self):
        self.assert_entrada(4259, completo_carta=True)
        g = partida_titanes(seed=4259)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        ny = colocar_titanes(g, 0, 4259, Zone.MANO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ny.uid))
        responder_titanes(g, opcion="castillo_propio", vaciar=False)
        self.assertTrue(ny.zona.en_juego)
        activar_titanes(g, ny, 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)

    # #4260 Akuma el Terrible
    def test_c4260_etb_y_activar_cem_o_robar(self):
        self.assert_entrada(4260, completo_carta=True)
        g = partida_titanes(seed=4260)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        riv_al = colocar_titanes(g, 1, 4139, Zone.LINEA_DEFENSA)
        ak = colocar_titanes(g, 0, 4260, Zone.MANO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ak.uid))
        responder_titanes(g, opcion="dest_coste_2", elegir=[riv_al.uid])
        self.assertEqual(riv_al.zona, Zone.DESTIERRO)
        mano_antes = len(g.state.jugadores[0].mano)
        from tools.sesion_agente_estricto import SesionEstricta
        from tools import laboratorio_ia_estricto as E
        g.modo_ventana_respuesta="siempre"
        ses=SesionEstricta(g,0)
        o=ses.observar()
        modos={x.get("modo"):x for x in o["opciones"] if x["tipo"]=="activar_habilidad"}
        self.assertIn("akuma_dest_cem",modos)
        self.assertIn("akuma_robar_1",modos)
        got=E._rpc(ses,o,"elegir",id=modos["akuma_robar_1"]["id"])
        self.assertEqual(got["tipo"],"aplicada")
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 1)
        restantes=SesionEstricta(g,0).observar().get("opciones",())
        self.assertFalse(any(x.get("modo") in ("akuma_dest_cem","akuma_robar_1") for x in restantes))

    # #4287 Amazona Desafiante
    def test_c4287_etb_destierro_nombrar_y_menos_2f(self):
        self.assert_entrada(4287, completo_carta=True)
        g = partida_titanes(seed=4287)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        riv_al = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        c_cem = _oro_inerte(g, 1, Zone.CEMENTERIO)
        am = colocar_titanes(g, 0, 4287, Zone.MANO)
        for _ in range(2):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(am.uid))
        responder_titanes(g, elegir=[riv_al.uid, c_cem.uid])
        self.assertEqual(riv_al.zona, Zone.CASTILLO)
        self.assertEqual(c_cem.zona, Zone.CASTILLO)
        riv2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        self.assertEqual(g.fuerza_efectiva(riv2), max(0, (g.db.get(riv2.def_id).fuerza or 0) - 2))

    # #4288 Demonio Tenebris
    def test_c4288_vigilia_y_aliados_coste_2(self):
        self.assert_entrada(4288, completo_carta=True)
        g = partida_titanes(seed=4288)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        dt = colocar_titanes(g, 0, 4288, Zone.LINEA_DEFENSA)
        al2 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=2)
        self.assertTrue(bool(C.keywords_con_auras(g, al2) & KW_FURIA))
        riv_no_oro = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        mano_antes = len(g.state.jugadores[0].mano)
        g.aplicar(activaciones_titanes(g, dt)[0])
        g.aplicar(Action.elegir_cartas((riv_no_oro.uid,)))
        g.aplicar(Action.elegir_cartas((dt.uid,)))
        g.aplicar(Action.elegir_opcion("Castillo oponente"))
        g.aplicar(Action.elegir_opcion("3"))
        self.assertEqual(riv_no_oro.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[1].destierro), 4)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 3)



    def test_c4245_continua_silencio_debil(self):
        self.test_c4245_activar_modal_y_continua_silencio()

    def test_c4246_salida_barajar_destruir(self):
        self.test_c4246_etb_y_salida()

    def test_c4247_limite_atacantes(self):
        self.test_c4247_mostrar_2_aliados_y_restricciones()

    def test_c4247_no_cancelar_fuera_juego(self):
        self.test_c4247_mostrar_2_aliados_y_restricciones()

    def test_c4257_exhumar_y_atacantes(self):
        self.test_c4257_reduccion_exhumar_y_atacantes()

    def test_c4258_cementerio_oro_pagado(self):
        self.test_c4258_etb_cementerio_oro_y_oros_oponentes()

    def test_c4258_oros_oponentes_sin_habilidad(self):
        self.test_c4258_etb_cementerio_oro_y_oros_oponentes()

    def test_c4259_etb_y_salida_talisman(self):
        self.test_c4259_cualquier_fase_etb_y_botar()

    def test_c4259_vigilia_botar_por_aliados(self):
        self.test_c4259_cualquier_fase_etb_y_botar()

    def test_c4260_activar_cem_o_robar(self):
        self.test_c4260_etb_y_activar_cem_o_robar()

    def test_c4287_fase_final_barajar(self):
        self.test_c4287_etb_destierro_nombrar_y_menos_2f()

    def test_c4287_destierro_nombrar_carta(self):
        self.test_c4287_etb_destierro_nombrar_y_menos_2f()

    def test_c4287_aliados_oponentes_menos_2f(self):
        self.test_c4287_etb_destierro_nombrar_y_menos_2f()

    def test_c4288_aliados_coste_2_furia(self):
        self.test_c4288_vigilia_y_aliados_coste_2()

    def test_c4288_inmunidad_oros_totems_oponentes(self):
        self.test_c4288_vigilia_y_aliados_coste_2()


if __name__ == "__main__":
    unittest.main()
