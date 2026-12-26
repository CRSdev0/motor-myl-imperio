"""Sublote F1-E de Kaiju vs Mecha: Titanes (10 diseños / 13 fichas).

Cartas cubiertas:
  - #4081 Aplastar
  - #4083 Luz Desafiante
  - #4085 Resistir
  - #4284 Furia de Titán
  - #4238 León Indiferente
  - #4138 / #4198 Lord Blagrot (+ Foil)
  - #4121 / #4181 Destrucción Urbana (+ Foil)
  - #4093 El Fantasma
  - #4270 Rayo Gaia
  - #4010 / #4020 Reina Nyssara (+ Foil)
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine import efectos as E
from myl.engine.actions import Action
from myl.engine.cards import CardInst, CardType
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    PlantillaTitanes,
    activar_titanes,
    activaciones_titanes,
    colocar_titanes,
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_de_coste_y_raza(g, jugador: int, zona: Zone, coste: int,
                            raza: str | None = None,
                            min_f: int | None = None,
                            max_f: int | None = None) -> CardInst:
    for d in sorted(g.db._defs.values(), key=lambda x: x.id):
        if d.tipo is not CardType.ALIADO or d.coste_oro != coste:
            continue
        if raza is not None and (d.raza or "").casefold() != raza.casefold():
            continue
        f = d.fuerza or 0
        if min_f is not None and f < min_f:
            continue
        if max_f is not None and f > max_f:
            continue
        if d.id in g.habilidades:
            continue
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    for d in sorted(g.db._defs.values(), key=lambda x: x.id):
        if d.tipo is not CardType.ALIADO or d.coste_oro != coste:
            continue
        if raza is not None and (d.raza or "").casefold() != raza.casefold():
            continue
        f = d.fuerza or 0
        if min_f is not None and f < min_f:
            continue
        if max_f is not None and f > max_f:
            continue
        from tests.plantilla_titanes import neutralizar_titanes
        neutralizar_titanes(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    raise AssertionError(
        f"Sin Aliado inerte coste={coste} raza={raza} min_f={min_f} max_f={max_f}")


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


class SubloteTitanesF1E(PlantillaTitanes):

    # ---- #4081 Aplastar --------------------------------------------------
    def test_c4081_juega_aliado_cementerio_con_reduccion_y_daikaiju(self):
        self.assert_entrada(4081, completo_carta=True)
        g = partida_titanes(seed=951)
        aplastar = colocar_titanes(g, 0, 4081, Zone.MANO)
        # Mecha-Daikaiju (#4008) coste 3 -> con Aplastar cuesta 1 Oro (-2, min 1)
        dk = colocar_titanes(g, 0, 4008, Zone.CEMENTERIO)
        # 3 Oros en reserva: 2 para Aplastar + 1 para Mecha-Daikaiju
        _oro_inerte(g, 0, Zone.RESERVA_ORO)  # 1 Oro para Daikaiju (coste 3 - 2 = 1)
        jugar_titanes(g, aplastar)
        responder_titanes(g)
        self.assertIs(dk.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].zona(Zone.RESERVA_ORO)), 0)

    def test_c4081_destierra_aliados_razas_hasta_coste_3(self):
        g = partida_titanes(seed=952)
        aplastar = colocar_titanes(g, 0, 4081, Zone.MANO)
        cab = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 2, raza="Caballero")
        her = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1, raza="Héroe")
        dra = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1, raza="Dragón")
        jugar_titanes(g, aplastar)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((cab.uid, her.uid)))
        responder_titanes(g)
        self.assertIs(cab.zona, Zone.DESTIERRO)
        self.assertIs(her.zona, Zone.DESTIERRO)
        self.assertIs(dra.zona, Zone.LINEA_DEFENSA)

    # ---- #4083 Luz Desafiante --------------------------------------------
    def test_c4083_juega_aliado_cementerio_con_reduccion_y_tenshi(self):
        self.assert_entrada(4083, completo_carta=True)
        g = partida_titanes(seed=953)
        luz = colocar_titanes(g, 0, 4083, Zone.MANO)
        # Tenshi Z (#4009) coste 3 -> con Luz Desafiante cuesta 1 Oro (-2, min 1)
        tz = colocar_titanes(g, 0, 4009, Zone.CEMENTERIO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)  # 1 Oro para Tenshi (coste 3 - 2 = 1)
        jugar_titanes(g, luz)
        responder_titanes(g)
        self.assertIs(tz.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].zona(Zone.RESERVA_ORO)), 0)

    def test_c4083_destierra_aliados_razas_hasta_coste_3(self):
        g = partida_titanes(seed=954)
        luz = colocar_titanes(g, 0, 4083, Zone.MANO)
        dra = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 2, raza="Dragón")
        fae = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1, raza="Faerie")
        cab = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1, raza="Caballero")
        jugar_titanes(g, luz)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((dra.uid, fae.uid)))
        responder_titanes(g)
        self.assertIs(dra.zona, Zone.DESTIERRO)
        self.assertIs(fae.zona, Zone.DESTIERRO)
        self.assertIs(cab.zona, Zone.LINEA_DEFENSA)

    # ---- #4085 Resistir --------------------------------------------------
    def test_c4085_reemplaza_talismanes_a_destierro_incluido_resistir(self):
        self.assert_entrada(4085, completo_carta=True)
        g = partida_titanes(seed=955)
        res = colocar_titanes(g, 0, 4085, Zone.MANO)
        otro_tal = colocar_titanes(g, 1, 4081, Zone.MANO)
        jugar_titanes(g, res)
        responder_titanes(g)
        # Decisión confirmada A1: el propio Resistir es Desterrado al cerrar su jugada
        self.assertIs(res.zona, Zone.DESTIERRO)
        # Otro Talismán que vaya al Cementerio también es Desterrado
        g.state.mover(otro_tal, Zone.CEMENTERIO, razon="descartada")
        self.assertIs(otro_tal.zona, Zone.DESTIERRO)

    def test_c4085_busca_arma_en_castillo_o_cementerio_y_juega_menos1(self):
        g = partida_titanes(seed=956)
        res = colocar_titanes(g, 0, 4085, Zone.MANO)
        portador = _aliado_de_coste_y_raza(g, 0, Zone.LINEA_DEFENSA, 1)
        arma = colocar_titanes(g, 0, 4032, Zone.CASTILLO)  # Cañón Helios coste 1 -> 0
        jugar_titanes(g, res)
        responder_titanes(g, elegir=[arma.uid, portador.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    # ---- #4284 Furia de Titán --------------------------------------------
    def test_c4284_en_linea_ataque_no_sale_por_efectos_y_dano_destierro(self):
        self.assert_entrada(4284, completo_carta=True)
        g = partida_titanes(seed=957)
        furia = colocar_titanes(g, 0, 4284, Zone.MANO)
        aliado = _aliado_de_coste_y_raza(g, 0, Zone.LINEA_ATAQUE, 1)
        fuente_r = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1)
        jugar_titanes(g, furia, objetivo=aliado.uid)
        responder_titanes(g)
        self.assertIs(furia.zona, Zone.DESTIERRO)
        # No puede salir por efectos mientras está en Línea de Ataque
        g.destruir(aliado, fuente=fuente_r)
        self.assertIs(aliado.zona, Zone.LINEA_ATAQUE)
        # Su daño de combate va al Destierro
        self.assertEqual(g.destino_dano_combate(aliado), "destierro")

    def test_c4284_fuera_linea_ataque_rival_no_ataca_con_mayor_fuerza(self):
        g = partida_titanes(seed=958)
        furia = colocar_titanes(g, 0, 4284, Zone.MANO)
        propio_f2 = _aliado_de_coste_y_raza(g, 0, Zone.LINEA_DEFENSA, 1, min_f=2, max_f=2)
        rival_f4 = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 3, min_f=4)
        rival_f2 = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1, max_f=2)
        jugar_titanes(g, furia, objetivo=propio_f2.uid)
        responder_titanes(g)
        g.state.turno = 2
        g.state.turno_de = g.state.activo = 1
        self.assertFalse(C.puede_atacar_con(g, rival_f4)[0])
        self.assertTrue(C.puede_atacar_con(g, rival_f2)[0])
        # Decisión confirmada A2: si el Aliado elegido sale del juego, deja de aplicar
        g.destruir(propio_f2)
        self.assertTrue(C.puede_atacar_con(g, rival_f4)[0])

    # ---- #4238 León Indiferente ------------------------------------------
    def test_c4238_cuesta_mas1_si_controlas_aliados_y_roba_dos_si_pagaste_oro(self):
        self.assert_entrada(4238, completo_carta=True)
        g = partida_titanes(seed=959)
        leon = colocar_titanes(g, 0, 4238, Zone.MANO)
        self.assertEqual(g.coste_efectivo(leon, jugador=0), 0)
        _aliado_de_coste_y_raza(g, 0, Zone.LINEA_DEFENSA, 1)
        self.assertEqual(g.coste_efectivo(leon, jugador=0), 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        jugar_titanes(g, leon)
        responder_titanes(g, opcion="rival")
        # Convirtió 2 del tope rival en Aliados F2 sin habilidad + robó 2 por haber pagado Oro
        aliados_p0 = list(g.state.jugadores[0].linea_defensa)
        convertidos = [c for c in aliados_p0 if c.owner == 1]
        self.assertEqual(len(convertidos), 2)
        for c in convertidos:
            self.assertEqual(g.fuerza_efectiva(c), 2)
            self.assertFalse(g.state.puede_salir_del_juego(c))
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4238_sin_aliados_coste0_no_roba(self):
        g = partida_titanes(seed=960)
        leon = colocar_titanes(g, 0, 4238, Zone.MANO)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        jugar_titanes(g, leon)
        responder_titanes(g, opcion="rival")
        self.assertEqual(len(g.state.jugadores[0].mano), 0)
        self.assertEqual(len(g.state.jugadores[0].linea_defensa), 2)

    # ---- #4138 / #4198 Lord Blagrot --------------------------------------
    def _test_lord_blagrot(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        blagrot = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        t1 = colocar_titanes(g, 0, 4081, Zone.CEMENTERIO)
        t2 = colocar_titanes(g, 0, 4083, Zone.CEMENTERIO)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, blagrot, 0, elegir=[t1.uid])
        self.assertIs(t1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(t1), 1)
        self.assertEqual(g.state.nombre_de(t1), "Leyaden")
        # Segunda vez en el mismo turno (hasta dos veces por turno)
        activar_titanes(g, blagrot, 0, elegir=[t2.uid])
        self.assertIs(t2.zona, Zone.LINEA_DEFENSA)
        # Activar habilidad concedida de Leyaden -> oponente bota 1
        cem_r0 = len(g.state.jugadores[1].cementerio)
        activar_titanes(g, t1, 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), cem_r0 + 1)

    def test_c4138_convierte_dos_talismanes_en_leyaden_con_habilidad(self):
        self._test_lord_blagrot(4138, 961)

    def test_c4198_convierte_dos_talismanes_en_leyaden_con_habilidad(self):
        self._test_lord_blagrot(4198, 962)

    # ---- #4121 / #4181 Destrucción Urbana --------------------------------
    def _test_destruccion_urbana(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        du = colocar_titanes(g, 0, numero, Zone.MANO)
        c1 = _aliado_de_coste_y_raza(g, 1, Zone.CEMENTERIO, 1)
        c2 = _aliado_de_coste_y_raza(g, 1, Zone.CEMENTERIO, 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        jugar_titanes(g, du)
        responder_titanes(g, opcion="cementerio_rival", elegir=[c1.uid, c2.uid])
        self.assertIs(c1.zona, Zone.LINEA_APOYO)
        self.assertIs(c2.zona, Zone.LINEA_APOYO)
        self.assertIs(g.state.tipo_efectivo(c1), CardType.TOTEM)
        # Activar habilidad concedida del Tótem (destruirlo -> robar 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        acts_c1 = [a for a in g.acciones_legales(0) if a.uid == c1.uid]
        self.assertTrue(acts_c1)
        decl = g._activadas_de(c1)
        roba = [a for a in acts_c1 if a.tipo.value == "activar_habilidad"
                and decl[a.objetivo or 0].get("opcion") == "robar_2"]
        self.assertEqual(len(roba), 1)
        g.aplicar(roba[0])
        responder_titanes(g)
        self.assertIs(c1.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4121_convierte_dos_cartas_en_totems_con_habilidad_modal(self):
        self._test_destruccion_urbana(4121, 963)

    def test_c4181_convierte_dos_cartas_en_totems_con_habilidad_modal(self):
        self._test_destruccion_urbana(4181, 964)

    # ---- #4093 El Fantasma -----------------------------------------------
    def test_c4093_paga_coste_silencia_destruye_y_juega_bajo_tu_control(self):
        self.assert_entrada(4093, completo_carta=True)
        g = partida_titanes(seed=965)
        fantasma = colocar_titanes(g, 0, 4093, Zone.LINEA_APOYO)
        rival = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 1)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, fantasma, 0)
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(rival.controller, 0)
        self.assertEqual(len(g.state.jugadores[0].zona(Zone.RESERVA_ORO)), 0)

    def test_c4093_cartas_oponentes_no_disparan_al_salir(self):
        g = partida_titanes(seed=966)
        colocar_titanes(g, 0, 4093, Zone.LINEA_APOYO)
        gilga_r = colocar_titanes(g, 1, 4289, Zone.LINEA_DEFENSA)
        puede, _motivo = C.puede_disparar_habilidades(g, gilga_r, "salida")
        self.assertFalse(puede)

    # ---- #4270 Rayo Gaia -------------------------------------------------
    def test_c4270_en_respuesta_destierra_y_habilita_en_destierro_3_turnos(self):
        self.assert_entrada(4270, completo_carta=True)
        g = partida_titanes(seed=967)
        rayo = colocar_titanes(g, 1, 4270, Zone.MANO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        # Aliado coste <= 2 con continua/activada: #4138 Lord Blagrot (coste 1)
        blagrot = colocar_titanes(g, 1, 4138, Zone.LINEA_DEFENSA)
        t_cem = colocar_titanes(g, 1, 4081, Zone.CEMENTERIO)
        # #4122 Unión: hay que amenazar una salida real (Fuerza >= 4).
        # Blagrot solo era un falso positivo del pronóstico sin filtro.
        amenazado = colocar_titanes(g, 0, 4007, Zone.LINEA_DEFENSA)
        self.assertLess(g.fuerza_efectiva(blagrot), 4)
        self.assertGreaterEqual(g.fuerza_efectiva(amenazado), 4)
        union = colocar_titanes(g, 0, 4122, Zone.MANO)
        jugar_titanes(g, union)
        resps = [a for a in g.acciones_legales(1) if a.uid == rayo.uid]
        self.assertTrue(resps, "Rayo Gaia debe ofrecerse en respuesta a salida por efecto oponente")
        g.aplicar(resps[0])
        responder_titanes(g)
        self.assertIs(blagrot.zona, Zone.DESTIERRO)
        self.assertTrue(g.habilidad_activa_en_destierro(blagrot))
        # En turno 2 (propio de P1), aún dentro de los 3 turnos ordinales, puede activar Lord Blagrot desde Destierro
        g.state.turno = 2
        g.state.turno_de = g.state.activo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, blagrot, 0, elegir=[t_cem.uid])
        self.assertIs(t_cem.zona, Zone.LINEA_DEFENSA)
        # Al turno 4 (pasados 3 turnos ordinales: 1, 2, 3), expira
        g.state.turno = 4
        self.assertFalse(g.habilidad_activa_en_destierro(blagrot))

    # ---- #4010 / #4020 Reina Nyssara -------------------------------------
    def _test_nyssara_activada(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        nyssara = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        # Talismán coste 1 en Castillo rival (#4085 Resistir -> coste 0 con -1 min 0)
        tal = colocar_titanes(g, 1, 4085, Zone.CASTILLO)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, nyssara, 0, opcion="castillo_rival", elegir=[tal.uid])
        responder_titanes(g, opcion="castillo_rival", elegir=[tal.uid])
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def _test_nyssara_salida_copia(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        nyssara = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        # Aliado oponente con habilidad activada (#4138 Lord Blagrot, Faerie coste 1)
        blagrot_r = colocar_titanes(g, 1, 4138, Zone.LINEA_DEFENSA)
        # Talismán propio que destierra Faerie coste 1 (#4083 Luz Desafiante)
        luz = colocar_titanes(g, 0, 4083, Zone.MANO)
        jugar_titanes(g, luz)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((blagrot_r.uid,)))
        responder_titanes(g)
        self.assertIs(blagrot_r.zona, Zone.DESTIERRO)
        # Nyssara ganó las habilidades de Lord Blagrot por el resto del juego
        clave = "act:lord_blagrot_convertir_leyaden"
        indices = [i for i, a in enumerate(g._activadas_de(nyssara))
                   if a.get("clave") == clave]
        self.assertEqual(len(indices), 1, "Nyssara copio la activada exacta")
        idx = indices[0]
        # Aislar negativo: Luz ya cumplio su efecto; no dejar Talisman CEM.
        if luz.zona is Zone.CEMENTERIO:
            g.state.mover(luz, Zone.DESTIERRO, razon="fixture_sin_talisman")
        self.assertFalse(any(a.objetivo == idx for a in activaciones_titanes(g, nyssara, 0)))
        # Positivo: una carta real elegible, no meramente contar activaciones.
        t = colocar_titanes(g, 0, 4046, Zone.CEMENTERIO)
        self.assertTrue(any(a.objetivo == idx for a in activaciones_titanes(g, nyssara, 0)))
        activar_titanes(g, nyssara, idx, elegir=[t.uid])
        self.assertIs(t.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.nombre_de(t), "Leyaden")
        self.assertEqual(g.fuerza_efectiva(t), 1)
        self.assertTrue(any(a.get("clave") == "act:leyaden_bota_1"
                            for a in g._activadas_de(t)))

    def test_c4010_activada_busca_talisman_juega_menos1_y_roba_dos(self):
        self._test_nyssara_activada(4010, 968)

    def test_c4010_salida_aliado_oponente_por_talisman_gana_habilidades(self):
        self._test_nyssara_salida_copia(4010, 969)

    def test_c4020_activada_busca_talisman_juega_menos1_y_roba_dos(self):
        self._test_nyssara_activada(4020, 970)

    def test_c4020_salida_aliado_oponente_por_talisman_gana_habilidades(self):
        self._test_nyssara_salida_copia(4020, 971)


if __name__ == "__main__":
    unittest.main()
