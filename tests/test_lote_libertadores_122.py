"""Lote 122 FINAL de Libertadores (256/256):
2018 Camahueto, 2188 El Huáscar [FAQ], 2212 Kwányip, 2223 Ta Kona [FAQ],
2225 Aho y 2165 Peral Encantado."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, CardType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import CardDef, CardInst, tiene_exhumar  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, def_de_libertadores,
    entrada_de_libertadores, jugar_libertadores, neutralizar_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _ir_a_inicio_ataque(g) -> None:
    """Lleva la partida desde Vigilia al punto TP.INICIO_ATAQUE con auto_avanzar."""
    st = g.state
    st.tp = TP.INICIO_BATALLA
    g.auto_avanzar()


class TestLoteLibertadores122(unittest.TestCase):
    # ============================================================
    # 2018 Camahueto
    # ============================================================
    def test_c2018_exhumar_impresa(self):
        """Camahueto tiene la palabra clave impresa Exhumar."""
        g = partida_libertadores(1)
        cam = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        self.assertTrue(tiene_exhumar(cam))

    def test_c2018_activada_muestra_tres_aliados_distinto_coste(self):
        """Activada 1/turno: muestra del tope hasta 3 Aliados de distinto coste;
        elige 1 a Mano, 1 a Cementerio y baraja el resto (incluyendo el 3.º)."""
        g = partida_libertadores(2)
        cam = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        # Costes: 2019 (C:1), 2001 (C:2), 2001 duplicado (C:2 - omitido), 2005 (C:3)
        a_c1 = colocar_libertadores(g, P0, 2019, Zone.CASTILLO)      # C:1 (1.º hallado)
        oro_mid = colocar_libertadores(g, P0, 2014, Zone.CASTILLO)   # no Aliado
        a_c2 = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)      # C:2 (2.º hallado)
        a_c2_dup = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)  # mismo C:2 -> salta
        a_c3 = colocar_libertadores(g, P0, 2005, Zone.CASTILLO)      # C:3 (3.º hallado)
        fondo = colocar_libertadores(g, P0, 2020, Zone.CASTILLO)     # no revelado

        acts = activaciones_libertadores(g, cam)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        self.assertTrue(g.elecciones)
        self.assertEqual(set(g.elecciones[-1].candidatos),
                         {a_c1.uid, a_c2.uid, a_c3.uid})
        g.aplicar(Action.elegir_cartas((a_c1.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(set(g.elecciones[-1].candidatos),
                         {a_c2.uid, a_c3.uid})
        g.aplicar(Action.elegir_cartas((a_c2.uid,)))
        self.assertFalse(g.elecciones)

        self.assertIs(a_c1.zona, Zone.MANO)
        self.assertIs(a_c2.zona, Zone.CEMENTERIO)
        self.assertIs(a_c3.zona, Zone.CASTILLO)
        self.assertIs(a_c2_dup.zona, Zone.CASTILLO)
        self.assertIs(oro_mid.zona, Zone.CASTILLO)
        self.assertIs(fondo.zona, Zone.CASTILLO)
        self.assertEqual(activaciones_libertadores(g, cam), [])

    def test_c2018_activada_parcial_uno_va_a_mano_y_cero_baraja(self):
        """AMB-351: con solo 1 Aliado hallado va a Mano y baraja resto; con 0
        Aliados solo baraja el Castillo; con Castillo vacío no es activable."""
        g = partida_libertadores(3)
        cam = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones_libertadores(g, cam), [])

        unico = colocar_libertadores(g, P0, 2019, Zone.CASTILLO)
        oro_a = colocar_libertadores(g, P0, 2014, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, cam)[0])
        self.assertFalse(g.elecciones)
        self.assertIs(unico.zona, Zone.MANO)
        self.assertIs(oro_a.zona, Zone.CASTILLO)

        g2 = partida_libertadores(4)
        cam2 = colocar_libertadores(g2, P0, 2018, Zone.LINEA_DEFENSA)
        o1 = colocar_libertadores(g2, P0, 2014, Zone.CASTILLO)
        o2 = colocar_libertadores(g2, P0, 2014, Zone.CASTILLO)
        g2.aplicar(activaciones_libertadores(g2, cam2)[0])
        self.assertFalse(g2.elecciones)
        self.assertEqual(set(c.uid for c in g2.state.jugadores[P0].castillo),
                         {o1.uid, o2.uid})

    def test_c2018_salida_oponente_muestra_mano_y_descarta_talisman(self):
        """Cuando Camahueto sale del juego, el oponente muestra su Mano y tú
        Descartas un Talismán de ahí."""
        g = partida_libertadores(5)
        cam = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        tal1 = colocar_libertadores(g, P1, 2028, Zone.MANO)
        tal2 = colocar_libertadores(g, P1, 2115, Zone.MANO)
        aliado_op = colocar_libertadores(g, P1, 2001, Zone.MANO)

        g.destruir_varias([cam], razon="destruida")
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[-1].jugador, P0)
        self.assertEqual(set(g.elecciones[-1].candidatos), {tal1.uid, tal2.uid})
        g.aplicar(Action.elegir_cartas((tal1.uid,)))
        self.assertIs(tal1.zona, Zone.CEMENTERIO)
        self.assertIs(tal2.zona, Zone.MANO)
        self.assertIs(aliado_op.zona, Zone.MANO)

    # ============================================================
    # 2188 El Huáscar [FAQ]
    # ============================================================
    def test_c2188_faq_duplica_fuerza_antes_si_despues_no(self):
        """FAQ El Huáscar (normativo): +1 antes de El Huáscar -> duplicado;
        +1 después de El Huáscar -> NO duplicado. Al salir El Huáscar cesa."""
        g = partida_libertadores(10)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        relleno_libertadores(g, P1, Zone.CASTILLO, 6)
        # 2019 San Martín (C:1, F:3) neutralizado para base limpia F:3.
        neutralizar_libertadores(g, def_de_libertadores(2019))
        portador = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(portador), 3)

        # +1 ANTES de anexar El Huáscar -> base 3 + 1 = 4.
        E.modificar_fuerza(g, P0, carta=portador.uid, n=1)
        self.assertEqual(g.fuerza_efectiva(portador), 4)

        # Jugar El Huáscar sobre el portador -> duplica (3 + 1) * 2 = 8.
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        oro_obj = colocar_libertadores(g, P1, 2014, Zone.RESERVA_ORO)
        huascar = colocar_libertadores(g, P0, 2188, Zone.MANO)
        jugar_libertadores(g, huascar, objetivo=portador.uid)
        responder_libertadores(g, elegir=[oro_obj.uid])
        self.assertEqual(g.fuerza_efectiva(portador), 8)

        # +1 DESPUÉS de El Huáscar -> NO se duplica: 8 + 1 = 9 (NO 10).
        E.modificar_fuerza(g, P0, carta=portador.uid, n=1)
        self.assertEqual(g.fuerza_efectiva(portador), 9)

        # Al desterrar El Huáscar, la duplicación cesa -> 3 + 1 + 1 = 5.
        g.desterrar_varias([huascar], razon="prueba")
        self.assertEqual(g.fuerza_efectiva(portador), 5)

    def test_c2188_demas_aliados_ganan_fuerza_igual_a_su_coste(self):
        """Tus demás Aliados (no el portador, no rivales) ganan Fuerza igual
        a su coste en juego."""
        g = partida_libertadores(11)
        neutralizar_libertadores(g, def_de_libertadores(2019))
        neutralizar_libertadores(g, def_de_libertadores(2001))
        neutralizar_libertadores(g, def_de_libertadores(2005))
        portador = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)  # C:1 F:3
        otro_c2 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)   # C:2 F:5
        otro_c3 = colocar_libertadores(g, P0, 2005, Zone.LINEA_DEFENSA)   # C:3 F:4
        rival_c2 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)  # C:2 F:5
        huascar = colocar_libertadores(g, P0, 2188, Zone.LINEA_DEFENSA)
        portador.armas.append(huascar.uid)
        g.state._armas_version += 1

        # Portador: solo duplica (3 * 2 = 6), NO suma su propio coste.
        self.assertEqual(g.fuerza_efectiva(portador), 6)
        # Demás propios: F:5 + C:2 = 7 y F:4 + C:3 = 7.
        self.assertEqual(g.fuerza_efectiva(otro_c2), 5 + 2)
        self.assertEqual(g.fuerza_efectiva(otro_c3), 4 + 3)
        # Rival: sin bono.
        self.assertEqual(g.fuerza_efectiva(rival_c2), 5)

    def test_c2188_etb_oro_no_agrupable_proximo_turno(self):
        """ETB: elige un Oro en juego para que no pueda ser agrupado el próximo
        turno (turno ordinal T+1)."""
        g = partida_libertadores(12)
        relleno_libertadores(g, P0, Zone.CASTILLO, 5)
        relleno_libertadores(g, P1, Zone.CASTILLO, 5)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        oro_rival = colocar_libertadores(g, P1, 2014, Zone.ORO_PAGADO)
        huascar = colocar_libertadores(g, P0, 2188, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)

        turno_actual = g.state.turno
        jugar_libertadores(g, huascar, objetivo=portador.uid)
        responder_libertadores(g, elegir=[oro_rival.uid])
        g.state.turno = turno_actual + 1
        self.assertFalse(g.state.puede_agruparse(oro_rival)[0])
        g.state.agrupar(P1)
        self.assertIs(oro_rival.zona, Zone.ORO_PAGADO)

    def test_c2188_activada_destierra_arma_o_totem_y_roba_dos(self):
        """Activada 1/turno: Destierra 1 Arma o Tótem en juego y Roba 2 cartas."""
        g = partida_libertadores(13)
        relleno_libertadores(g, P0, Zone.CASTILLO, 5)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        huascar = colocar_libertadores(g, P0, 2188, Zone.LINEA_DEFENSA)
        portador.armas.append(huascar.uid)
        totem_rival = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(activaciones_libertadores(g, huascar)[0])
        g.aplicar(Action.elegir_cartas((totem_rival.uid,)))
        self.assertIs(totem_rival.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        self.assertEqual(activaciones_libertadores(g, huascar), [])

    def test_c2188_activada_hasta_cero_y_exhumar(self):
        """El Huáscar tiene Exhumar y su activada permite elegir 0 Armas/Tótems
        y aun así Robar 2 cartas."""
        g = partida_libertadores(14)
        relleno_libertadores(g, P0, Zone.CASTILLO, 5)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        huascar = colocar_libertadores(g, P0, 2188, Zone.LINEA_DEFENSA)
        portador.armas.append(huascar.uid)
        self.assertTrue(tiene_exhumar(huascar))
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(activaciones_libertadores(g, huascar)[0])
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(huascar.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)

    # ============================================================
    # 2212 Kwányip
    # ============================================================
    def test_c2212_inmune_a_anular_y_cancelar(self):
        """Kwányip declara inmunidades contra Anular al jugarse y Cancelar sus
        habilidades."""
        e = entrada_de_libertadores(2212)
        self.assertIn("anular", e["inmunidades"])
        self.assertIn("cancelar", e["inmunidades"])

    def test_c2212_activada_vigilia_convierte_aliado_y_totem_en_armas_y_porta(self):
        """Activada 1/Vigilia propia: convierte hasta 1 Aliado y hasta 1 Tótem
        de coste <= 3 en Armas sin habilidad y las porta bajo tu control."""
        g = partida_libertadores(20)
        kw = colocar_libertadores(g, P0, 2212, Zone.LINEA_DEFENSA)
        portador2 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        aliado_op = colocar_libertadores(g, P1, 2004, Zone.LINEA_DEFENSA)  # C:4
        totem_op = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)     # Tótem C:2

        acts = activaciones_libertadores(g, kw)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        # Ranura 1 (aliado_obj): elegimos aliado_op.
        g.aplicar(Action.elegir_cartas((aliado_op.uid,)))
        # Ranura 2 (totem_obj): elegimos totem_op.
        g.aplicar(Action.elegir_cartas((totem_op.uid,)))
        # Elección de portador para aliado_op (2 portadores libres: kw y portador2).
        g.aplicar(Action.elegir_cartas((kw.uid,)))
        # Para totem_op solo queda 1 portador libre (portador2) -> anexa directo.
        self.assertFalse(g.elecciones)

        self.assertIs(g.state.tipo_efectivo(aliado_op), CardType.ARMA)
        self.assertIs(g.state.tipo_efectivo(totem_op), CardType.ARMA)
        self.assertTrue(C.silenciada(g, aliado_op))
        self.assertTrue(C.silenciada(g, totem_op))
        self.assertEqual(aliado_op.controller, P0)
        self.assertEqual(totem_op.controller, P0)
        self.assertIn(aliado_op.uid, kw.armas)
        self.assertIn(totem_op.uid, portador2.armas)
        self.assertEqual(activaciones_libertadores(g, kw), [])

    def test_c2212_activada_limita_totem_y_requiere_portador_libre(self):
        """FAQ: el aliado C4 es legal; el tótem C>3 y el autopórtate no."""
        g = partida_libertadores(21)
        kw = colocar_libertadores(g, P0, 2212, Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones_libertadores(g, kw), [])
        caro = next(d for d in g.db.all()
                    if d.tipo is CardType.TOTEM and (d.coste_oro or 0) > 3)
        totem = colocar_libertadores(g, P1, int(caro.numero), Zone.LINEA_APOYO)
        self.assertEqual(activaciones_libertadores(g, kw), [])
        aliado = colocar_libertadores(g, P1, 2004, Zone.LINEA_DEFENSA)
        acts = activaciones_libertadores(g, kw)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        escoger = Action.elegir_cartas((aliado.uid,))
        self.assertIn(escoger, g.acciones_legales(P0))
        g.aplicar(escoger)
        if g.elecciones:
            self.assertNotIn(Action.elegir_cartas((totem.uid,)),
                             g.acciones_legales(P0))
            self.assertIn(Action.elegir_cartas(()), g.acciones_legales(P0))
            g.aplicar(Action.elegir_cartas(()))
        self.assertIs(g.state.tipo_efectivo(totem), CardType.TOTEM)
        self.assertIs(g.state.tipo_efectivo(aliado), CardType.ARMA)
        self.assertIn(aliado.uid, kw.armas)
        self.assertEqual(activaciones_libertadores(g, kw), [])

        g = partida_libertadores(22)
        kw = colocar_libertadores(g, P0, 2212, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2004, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertEqual(activaciones_libertadores(g, kw), [])
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(activaciones_libertadores(g, kw))
        arma_prev = colocar_libertadores(g, P0, 2012, Zone.LINEA_DEFENSA)
        kw.armas.append(arma_prev.uid)
        g.state._armas_version += 1
        self.assertEqual(activaciones_libertadores(g, kw), [])

    def test_c2212_respuesta_bota_dos_previene_salida_del_juego(self):
        """Activada de respuesta Paso D 1/turno: Botar 2 cartas (coste, no daño)
        previene que una carta salga del juego."""
        g = partida_libertadores(22)
        kw = colocar_libertadores(g, P0, 2212, Zone.LINEA_DEFENSA)
        victima = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)  # C:1
        relleno_libertadores(g, P0, Zone.CASTILLO, 5)
        relleno_libertadores(g, P1, Zone.CASTILLO, 5)
        for _ in range(3):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P1
        talisman = colocar_libertadores(g, P1, 2229, Zone.MANO)  # Haka Pei: destruye rival C<=1
        jugar_libertadores(g, talisman)
        # Haka Pei elige victima (única rival C<=1) -> abre Paso D para P0.
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        castillo_antes = len(g.state.jugadores[P0].castillo)
        respuestas_kw = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == kw.uid
        ]
        self.assertTrue(respuestas_kw)
        g.aplicar(respuestas_kw[0])
        # El coste de Kwányip bota exactamente 2 cartas del Castillo de P0 antes
        # de que concluya el efecto restante de Haka Pei.
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_antes - 2)
        responder_libertadores(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)

    # ============================================================
    # 2223 Ta Kona [FAQ]
    # ============================================================
    def test_c2223_solo_comienzo_ataque_y_coste_adicional_max_3(self):
        """Ta Kona tiene B1=0 y coste adicional B2 = min(3, aliados_controlados)."""
        g = partida_libertadores(30)
        ta = colocar_libertadores(g, P0, 2223, Zone.MANO)
        self.assertEqual(g.coste_efectivo(ta), 0)
        self.assertEqual(g.coste_adicional_total(ta, P0), 0)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(ta, P0), 1)
        colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(ta, P0), 2)
        colocar_libertadores(g, P0, 2005, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(ta, P0), 3)
        colocar_libertadores(g, P0, 2016, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(ta, P0), 3)

    def test_c2223_no_jugable_en_vigilia_ni_guerra(self):
        """Ta Kona NO puede jugarse en Vigilia ni en Guerra de Talismanes."""
        g = partida_libertadores(31)
        ta = colocar_libertadores(g, P0, 2223, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        self.assertFalse(any(
            a.tipo is ActionType.JUGAR_CARTA and a.uid == ta.uid
            for a in g.acciones_legales()
        ))
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        self.assertFalse(any(
            a.tipo is ActionType.JUGAR_CARTA and a.uid == ta.uid
            for a in g.acciones_legales()
        ))

    def test_c2223_faq_batalla_propia_agrupa_y_batalla_adicional(self):
        """FAQ Ta Kona (normativo): jugada al comienzo de TU ataque -> al final
        de la Batalla Mitológica agrupa tus Aliados y concede una Batalla
        Mitológica adicional."""
        g = partida_libertadores(32)
        relleno_libertadores(g, P0, Zone.CASTILLO, 10)
        relleno_libertadores(g, P1, Zone.CASTILLO, 10)
        neutralizar_libertadores(g, def_de_libertadores(2019))
        atacante = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        atacante.turno_entrada_juego = 0
        ta = colocar_libertadores(g, P0, 2223, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)

        _ir_a_inicio_ataque(g)
        self.assertEqual(g.state.ventana_fase, "ataque_inicio")
        self.assertEqual(g.quien_decide(), P0)
        jugar_ta = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == ta.uid]
        self.assertEqual(len(jugar_ta), 1)
        g.aplicar(jugar_ta[0])
        responder_libertadores(g)
        if g.state.ventana_fase is not None:
            g.aplicar(Action(ActionType.CERRAR_VENTANA_FASE))
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_ATAQUE)
        g.aplicar(Action.atacar((atacante.uid,)))
        g.auto_avanzar()
        g.aplicar(Action.bloquear(()))
        g.auto_avanzar()
        g.aplicar(Action.pasar())
        g.auto_avanzar()
        g.aplicar(Action.pasar())
        g.auto_avanzar()

        self.assertIs(atacante.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tp, TP.DECLARAR_ATAQUE)
        self.assertEqual(g.state.turno_de, P0)
        self.assertTrue(any(
            ev.tipo == "batalla_adicional_iniciada" for ev in g.state.log.events
        ))

    def test_c2223_faq_batalla_oponente_agrupa_sin_batalla_adicional(self):
        """FAQ Ta Kona (normativo): jugada al comienzo del ataque OPONENTE ->
        agrupa tus Aliados al final de esa batalla, pero NO concede batalla
        adicional."""
        g = partida_libertadores(33)
        relleno_libertadores(g, P0, Zone.CASTILLO, 10)
        relleno_libertadores(g, P1, Zone.CASTILLO, 10)
        neutralizar_libertadores(g, def_de_libertadores(2019))
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P1
        atacante_p1 = colocar_libertadores(g, P1, 2019, Zone.LINEA_DEFENSA)
        atacante_p1.turno_entrada_juego = 0
        aliado_p0 = colocar_libertadores(g, P0, 2019, Zone.LINEA_ATAQUE)
        ta_p0 = colocar_libertadores(g, P0, 2223, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)

        _ir_a_inicio_ataque(g)
        self.assertEqual(g.state.ventana_fase, "ataque_inicio")
        self.assertEqual(g.quien_decide(), P0)
        jugar_ta = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == ta_p0.uid]
        self.assertEqual(len(jugar_ta), 1)
        g.aplicar(jugar_ta[0])
        responder_libertadores(g)
        if g.state.ventana_fase is not None:
            g.aplicar(Action(ActionType.CERRAR_VENTANA_FASE))
        g.auto_avanzar()

        g.aplicar(Action.atacar((atacante_p1.uid,)))
        g.auto_avanzar()
        g.aplicar(Action.bloquear(()))
        g.auto_avanzar()
        g.aplicar(Action.pasar())
        g.auto_avanzar()
        g.aplicar(Action.pasar())
        g.auto_avanzar()

        self.assertIs(aliado_p0.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(any(
            ev.tipo == "batalla_adicional_iniciada" for ev in g.state.log.events
        ))
        self.assertNotEqual(g.state.tp, TP.DECLARAR_ATAQUE)

    # ============================================================
    # 2225 Aho
    # ============================================================
    def test_c2225_exhumar_portador_mas_3_e_inmune_aliados_oponentes(self):
        """Aho tiene Exhumar, da +3 Fuerza al portador y lo protege de ser
        afectado por Aliados oponentes (no de Talismanes ni propios)."""
        g = partida_libertadores(40)
        neutralizar_libertadores(g, def_de_libertadores(2019))
        portador = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)  # F:3
        aho = colocar_libertadores(g, P0, 2225, Zone.LINEA_DEFENSA)
        portador.armas.append(aho.uid)
        g.state._armas_version += 1

        self.assertTrue(tiene_exhumar(aho))
        self.assertEqual(g.fuerza_efectiva(portador), 3 + 3)

        aliado_op = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        talisman_op = colocar_libertadores(g, P1, 2115, Zone.MANO)
        aliado_propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_ser_afectado(portador, aliado_op, registrar=False)[0])
        self.assertTrue(g.puede_ser_afectado(portador, talisman_op, registrar=False)[0])
        self.assertTrue(g.puede_ser_afectado(portador, aliado_propio, registrar=False)[0])

    def test_c2225_activada_destierra_aliado_o_totem_y_cinco_de_castillo(self):
        """Activada 1/turno: Destierra un Aliado o Tótem en juego y cinco cartas
        del tope del Castillo elegido (propio o rival)."""
        g = partida_libertadores(41)
        relleno_libertadores(g, P0, Zone.CASTILLO, 8)
        relleno_libertadores(g, P1, Zone.CASTILLO, 8)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        aho = colocar_libertadores(g, P0, 2225, Zone.LINEA_DEFENSA)
        portador.armas.append(aho.uid)
        totem_op = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        castillo_p1_antes = len(g.state.jugadores[P1].castillo)
        mano_p1_antes = len(g.state.jugadores[P1].mano)
        castillo_p0_antes = len(g.state.jugadores[P0].castillo)

        g.modo_ventana_respuesta = "siempre"
        idx = next(i for i,d in enumerate(g._activadas_de(aho))
                   if d.get("opcion") == "castillo_rival")
        acc = [a for a in activaciones_libertadores(g,aho) if a.objetivo==idx]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        # La declaracion de blanco ocurre antes de D; incluso si se
        # elige automaticamente por singleton, el marco conserva su UID.
        if g.elecciones and g.elecciones[0].tipo.value=="cartas":
            g.aplicar(Action.elegir_cartas((totem_op.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        m = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(m.fuente,aho.uid)
        self.assertTrue(any(c["uid"]==totem_op.uid for c in m.objetivos))
        self.assertTrue(any(p.get("v")=="desterrar_tope" and p["params"]["a"]=="rival"
                            for p in g._pasos_previstos(m)))
        self.assertIs(totem_op.zona,Zone.LINEA_APOYO)
        # Ciudad de los Cesares (#2013) tiene habilidad obligatoria de
        # salida: Baraja hasta una carta oponente de coste <=3 y Roba dos.
        # Su selector de A propio NO es un selector tardio de Aho. No se
        # admite ninguna otra eleccion tras D. Se elige zero del "hasta una"
        # para aislar efecto de salida y conservar el portador/Arma.
        cesares_obj=0
        for _ in range(30):
            if not g.elecciones:break
            pend=g.elecciones[0]
            if pend.tipo.value=="respuesta":
                marco=g._marco_por_id(pend.marco)
                if marco is not m:
                    self.assertEqual(marco.fuente,totem_op.uid)
                g.aplicar(Action.no_responder())
            elif pend.tipo.value=="cartas" and pend.clave.endswith(":salida:cesares_baraja_y_roba:cesares_barajar"):
                self.assertEqual(pend.jugador,P1)
                self.assertEqual(pend.minimo,0)
                self.assertLessEqual(pend.maximo,1)
                self.assertIs(totem_op.zona,Zone.DESTIERRO)
                cesares_obj+=1
                g.aplicar(Action.elegir_cartas(()))
            elif pend.tipo.value=="cartas" and pend.parametro=="declaracion_disparadores":
                self.assertEqual(pend.jugador,P1)
                self.assertTrue(pend.candidatos_etiquetas)
                self.assertEqual(len(pend.candidatos),1)
                self.assertTrue(any("cesar" in x.lower() or "césar" in x.lower() for x in pend.candidatos_etiquetas.values()),pend.candidatos_etiquetas)
                g.aplicar(Action.elegir_cartas(tuple(pend.candidatos)))
            else:
                self.fail(f"Selector inesperado tras D de Aho: {pend.clave} ({pend.tipo.value})")
        self.assertFalse(g.elecciones)
        self.assertEqual(cesares_obj,1)
        self.assertIs(totem_op.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo),castillo_p0_antes)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_p1_antes - 5 - 2)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_p1_antes + 2)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 6)
        self.assertEqual(activaciones_libertadores(g, aho), [])

    def test_c2225_portador_sale_elige_cambiar_de_portador(self):
        """AMB-353: cuando el portador de Aho sale del juego y hay otro Aliado
        propio legal, puedes elegir cambiar Aho de portador."""
        g = partida_libertadores(42)
        portador1 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        portador2 = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        aho = colocar_libertadores(g, P0, 2225, Zone.LINEA_DEFENSA)
        portador1.armas.append(aho.uid)
        g.state._armas_version += 1

        g.destruir_varias([portador1], razon="destruida")
        self.assertIs(portador1.zona, Zone.CEMENTERIO)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("Cambiar de portador"))
        self.assertFalse(g.elecciones)
        self.assertIn(aho.uid, portador2.armas)
        self.assertIs(aho.zona, Zone.LINEA_DEFENSA)

    def test_c2225_portador_sale_elige_subir_a_mano_o_automatico_sin_otro(self):
        """AMB-353: si eliges subirla a tu Mano, va a Mano; si NO hay otro
        portador legal cuando sale el portador, sube automáticamente a Mano."""
        g = partida_libertadores(43)
        portador1 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        aho = colocar_libertadores(g, P0, 2225, Zone.LINEA_DEFENSA)
        portador1.armas.append(aho.uid)
        g.state._armas_version += 1

        g.desterrar_varias([portador1], razon="desterrada")
        self.assertIs(portador1.zona, Zone.DESTIERRO)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("Subir a tu mano"))
        self.assertIs(aho.zona, Zone.MANO)

        g2 = partida_libertadores(44)
        solo = colocar_libertadores(g2, P0, 2001, Zone.LINEA_DEFENSA)
        aho2 = colocar_libertadores(g2, P0, 2225, Zone.LINEA_DEFENSA)
        solo.armas.append(aho2.uid)
        g2.state._armas_version += 1
        g2.destruir_varias([solo], razon="destruida")
        self.assertFalse(g2.elecciones)
        self.assertIs(aho2.zona, Zone.MANO)

    def test_c2225_portador_convertido_va_al_cementerio_no_reemplaza(self):
        """AMB-353: si el portador NO sale del juego sino que es convertido en
        otro tipo en mesa, Aho va al Cementerio por regla de Arma sin portador."""
        g = partida_libertadores(45)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        aho = colocar_libertadores(g, P0, 2225, Zone.LINEA_DEFENSA)
        portador.armas.append(aho.uid)
        g.state._armas_version += 1

        g.state.convertir(portador, CardType.TOTEM, fuente=None)
        self.assertFalse(g.elecciones)
        self.assertIs(aho.zona, Zone.CEMENTERIO)

    # ============================================================
    # 2165 Peral Encantado
    # ============================================================
    def test_c2165_poner_en_juego_desde_cementerio_como_oro_de_turno(self):
        """Peral Encantado puede ponerse en juego desde el Cementerio usando el
        cupo normal de 1 Oro de Vigilia (a Reserva de Oro)."""
        g = partida_libertadores(50)
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[P0].oro_puesto_este_turno = False
        g.state.jugadores[P0].ha_hecho_accion_en_vigilia = False
        peral = colocar_libertadores(g, P0, 2165, Zone.CEMENTERIO)

        poner_peral = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.PONER_ORO and a.uid == peral.uid
        ]
        self.assertEqual(len(poner_peral), 1)
        g.aplicar(poner_peral[0])
        self.assertIs(peral.zona, Zone.RESERVA_ORO)
        self.assertTrue(g.state.jugadores[P0].oro_puesto_este_turno)

    def test_c2165_etb_muestra_oro_con_habilidad_y_baraja_resto_parcial(self):
        """ETB en pool puro de Libertadores (todos los Oros tienen texto):
        encuentra el Oro con habilidad, lo pone en Mano y baraja el resto."""
        g = partida_libertadores(51)
        peral = colocar_libertadores(g, P0, 2165, Zone.RESERVA_ORO)
        aliado_tope = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        oro_hab = colocar_libertadores(g, P0, 2014, Zone.CASTILLO)
        otro_aliado = colocar_libertadores(g, P0, 2019, Zone.CASTILLO)

        g.disparar_evento_lote("etb", (peral,))
        responder_libertadores(g)
        self.assertIs(oro_hab.zona, Zone.MANO)
        self.assertIs(aliado_tope.zona, Zone.CASTILLO)
        self.assertIs(otro_aliado.zona, Zone.CASTILLO)

    def test_c2165_etb_muestra_ambos_oros_con_y_sin_habilidad_y_baraja_resto(self):
        """ETB con un Oro con habilidad y un Oro sin habilidad en Castillo:
        pone ambos en tu Mano y baraja el resto."""
        g = partida_libertadores(52)
        peral = colocar_libertadores(g, P0, 2165, Zone.RESERVA_ORO)
        def_oro_vanilla = CardDef(
            id=99901, numero="999", nombre="Oro Basico Prueba",
            slug="oro-basico-prueba", tipo=CardType.ORO,
            coste_oro=None, fuerza=None, raza="", raza_slug="",
            rareza="Oro", habilidad="", sabores="", palabras_clave="",
            ilustrador="",
        )
        g.db._defs[99901] = def_oro_vanilla

        aliado_tope = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        oro_hab = colocar_libertadores(g, P0, 2014, Zone.CASTILLO)
        oro_sin_hab = CardInst(
            uid=g.state.nuevo_uid(), def_id=99901, owner=P0,
            controller=None, zona=Zone.CASTILLO,
        )
        g.state.jugadores[P0].castillo.append(oro_sin_hab)
        g.state.identidad_copia(oro_sin_hab)
        aliado_fondo = colocar_libertadores(g, P0, 2019, Zone.CASTILLO)

        g.disparar_evento_lote("etb", (peral,))
        responder_libertadores(g)
        self.assertIs(oro_hab.zona, Zone.MANO)
        self.assertIs(oro_sin_hab.zona, Zone.MANO)
        self.assertIs(aliado_tope.zona, Zone.CASTILLO)
        self.assertIs(aliado_fondo.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main()
