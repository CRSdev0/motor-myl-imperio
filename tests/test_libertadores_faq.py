"""Suite dedicada a las aclaraciones normativas de `12. FAQ Libertadores.pdf`.

Verifica las 6 correcciones aplicadas contra el PDF oficial del FAQ:
- #2006/#2172 Antonio Pincheira (pág. 2): no elegir Oro botado por la misma habilidad.
- #2003/#2169 TrenTren Vilu (pág. 2): no elegir Aliado botado por su propio coste.
- #2200 Cañón Naval (págs. 3-4): no desterrar cartas botadas por la misma habilidad.
- #2063 Paula Jaraquemada (pág. 3): Talismán en Vigilia oponente cuesta +1, no +2.
- #2014/#2180 Escarapela Nacional (pág. 4): dos disparos simultáneos -> solo entra 1.
- #2076 Duelo Mágico (pág. 5): cuenta en el total de Mano y en empate nadie recibe límite.
- #2031 Pistolas de Duelo (pág. 4): no repite un ETB ya disparado este turno.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, jugar_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class TestLibertadoresFAQ(unittest.TestCase):
    # -------------------------------------------------- Antonio Pincheira
    def test_faq_2006_antonio_pincheira_no_elige_oro_botado(self):
        """FAQ pág. 2: sin Oro previo en Cementerio rival, botar Oros del
        Castillo rival NO permite poner ninguno en tu Reserva."""
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        # Cementerio rival vacío; tope del Castillo rival lleno de Oros.
        for _ in range(7):
            colocar_libertadores(g, P1, 2035, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (antonio,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 6)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_faq_2006_antonio_pincheira_si_elige_oro_previo(self):
        """FAQ pág. 2: con un Oro previo en Cementerio rival, solo ese previo
        se ofrece en Paso A (los Oros botados después no son candidatos)."""
        g = partida_libertadores(2)
        antonio = colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        oro_previo = colocar_libertadores(g, P1, 2035, Zone.CEMENTERIO)
        oros_castillo = [colocar_libertadores(g, P1, 2035, Zone.CASTILLO)
                         for _ in range(7)]
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (antonio,))
        # En Paso A, la única candidata es oro_previo (nunca las del Castillo).
        self.assertTrue(g.elecciones)
        self.assertEqual(tuple(g.elecciones[0].candidatos), (oro_previo.uid,))
        g.aplicar(Action.elegir_cartas((oro_previo.uid,)))
        responder_libertadores(g)
        self.assertIs(oro_previo.zona, Zone.RESERVA_ORO)
        self.assertEqual(oro_previo.controller, P0)
        for o in oros_castillo[:6]:
            self.assertIs(o.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------ TrenTren Vilu
    def test_faq_2003_trentren_no_juega_aliado_botado_por_coste(self):
        """FAQ pág. 2: sin Aliados en Mano ni en Cementerio previo, TrenTren
        no puede activar su habilidad aunque haya Aliados coste<=4 en el tope
        del Castillo que caerían al pagar Botar 4."""
        g = partida_libertadores(3)
        tr = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)  # Aliado C:1 en Castillo
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        self.assertEqual(activaciones_libertadores(g, tr), [])

    def test_faq_2003_trentren_juega_aliado_previo_del_cementerio(self):
        """FAQ pág. 2: con un Aliado previo en Cementerio, solo ese previo se
        ofrece antes de Botar 4 y se juega tras pagar 1 Oro + Botar 4."""
        g = partida_libertadores(4)
        tr = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        previo = colocar_libertadores(g, P0, 2019, Zone.CEMENTERIO)
        botados = [colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
                   for _ in range(6)]
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        acts = activaciones_libertadores(g, tr)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        responder_libertadores(g, elegir=[previo.uid])
        self.assertIs(previo.zona, Zone.LINEA_DEFENSA)
        for b in botados[:4]:
            self.assertIs(b.zona, Zone.CEMENTERIO)

    # -------------------------------------------------------- Cañón Naval
    def test_faq_2200_canon_naval_no_destierra_cartas_botadas(self):
        """FAQ págs. 3-4: sin cartas previas en el Cementerio rival, las 5
        cartas botadas por Cañón Naval NO pueden ser desterradas por la misma
        habilidad."""
        g = partida_libertadores(5)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        canon = colocar_libertadores(g, P0, 2200, Zone.LINEA_APOYO)
        portador.armas.append(canon.uid)
        for _ in range(7):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        # Opción 1 = cementerio rival (vacío antes de botar).
        accion_rival = next(a for a in activaciones_libertadores(g, canon)
                            if a.objetivo == 1)
        g.aplicar(accion_rival)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 5)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 0)

    def test_faq_2200_canon_naval_solo_ofrece_previas_en_cementerio(self):
        """FAQ págs. 3-4: con 1 carta previa en Cementerio rival, solo esa
        previa es candidata (las 5 botadas quedan en Cementerio)."""
        g = partida_libertadores(6)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        canon = colocar_libertadores(g, P0, 2200, Zone.LINEA_APOYO)
        portador.armas.append(canon.uid)
        previa = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        for _ in range(7):
            colocar_libertadores(g, P1, 2019, Zone.CASTILLO)
        accion_rival = next(a for a in activaciones_libertadores(g, canon)
                            if a.objetivo == 1)
        g.aplicar(accion_rival)
        self.assertTrue(g.elecciones)
        self.assertEqual(tuple(g.elecciones[0].candidatos), (previa.uid,))
        g.aplicar(Action.elegir_cartas((previa.uid,)))
        responder_libertadores(g)
        self.assertIs(previa.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 5)

    # --------------------------------------------------- Paula Jaraquemada
    def test_faq_2063_paula_talisman_en_vigilia_oponente_cuesta_solo_mas_1(self):
        """FAQ pág. 3: si el oponente controla Paula Jaraquemada, jugar un
        Talismán en su Vigilia cuesta SOLO +1 Oro adicional, NO +2."""
        g = partida_libertadores(7)
        colocar_libertadores(g, P0, 2063, Zone.LINEA_DEFENSA)
        talisman_op = colocar_libertadores(g, P1, 2011, Zone.MANO)
        aliado_op = colocar_libertadores(g, P1, 2018, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = P0
        self.assertEqual(g.coste_adicional_total(talisman_op, P1), 1)
        self.assertEqual(g.coste_adicional_total(aliado_op, P1), 1)
        # Con una segunda Paula distinta en juego -> +2 (1 por cada Paula).
        colocar_libertadores(g, P0, 2063, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(talisman_op, P1), 2)

    # ------------------------------------------------- Escarapela Nacional
    def test_faq_2014_dos_escarapelas_solo_una_entra_en_vigilia_oponente(self):
        """FAQ pág. 4: dos Escarapelas disparan simultáneamente al comienzo de
        la Vigilia oponente, pero al entrar la primera la segunda no puede
        resolverse (cuota de 1 Oro por Vigilia)."""
        g = partida_libertadores(8)
        esc1 = colocar_libertadores(g, P0, 2014, Zone.MANO)
        esc2 = colocar_libertadores(g, P0, 2180, Zone.MANO)
        # P1 tiene más Oros que P0 (3 vs 0) para que la condición de cantidad
        # siga cumpliéndose incluso después de entrar la primera Escarapela!
        for _ in range(3):
            colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g, opcion="robar")
        en_reserva = [c for c in (esc1, esc2) if c.zona is Zone.RESERVA_ORO]
        en_mano = [c for c in (esc1, esc2) if c.zona is Zone.MANO]
        self.assertEqual(len(en_reserva), 1)
        self.assertEqual(len(en_mano), 1)

    def test_faq_escarapela_solo_ofrece_desde_mano_en_vigilia_rival(self):
        for ficha in (2014, 2180):
            for zona, turno in ((Zone.ORO_PAGADO, P1), (Zone.RESERVA_ORO, P1),
                                (Zone.CEMENTERIO, P1), (Zone.MANO, P0),
                                (Zone.MANO, P1)):
                with self.subTest(ficha=ficha, zona=zona, turno=turno):
                    g = partida_libertadores(8)
                    esc = colocar_libertadores(g, P0, ficha, zona)
                    for _ in range(3):
                        colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
                    relleno_libertadores(g, P0, Zone.CASTILLO, 9)
                    g.state.turno_de = g.state.activo = turno
                    g.state.inactivo = 1 - turno
                    g.state.tp = TP.INICIO_DE_VIGILIA
                    g._disparar_ventana("comienzo_vigilia")
                    legal = zona is Zone.MANO and turno == P1
                    self.assertEqual(bool(g.elecciones), legal)
                    if legal:
                        responder_libertadores(g, opcion="robar")
                        self.assertIs(esc.zona, Zone.RESERVA_ORO)
                        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
                    else:
                        self.assertIs(esc.zona, zona)
                    self.assertEqual(any(
                        e.tipo == "prohibir_poner_oro" for e in g.state.log.events), legal)
                    self.assertFalse(any(
                        e.datos.get("errores") for e in g.state.log.events))

    def test_faq_escarapela_declinar_o_salir_en_paso_d_no_impone_veto(self):
        for salir in (False, True):
            with self.subTest(salir=salir):
                g = partida_libertadores(8)
                g.modo_ventana_respuesta = "siempre"
                esc = colocar_libertadores(g, P0, 2014, Zone.MANO)
                for _ in range(2):
                    colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
                g.state.turno_de = g.state.activo = P1
                g.state.inactivo = P0
                g.state.tp = TP.INICIO_DE_VIGILIA
                g._disparar_ventana("comienzo_vigilia")
                self.assertTrue(g.elecciones)
                if salir:
                    g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
                    self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
                    g.state.mover(esc, Zone.CEMENTERIO, razon="fixture_paso_d")
                else:
                    g.aplicar(Action.elegir_cartas(()))
                responder_libertadores(g)
                self.assertIs(esc.zona, Zone.CEMENTERIO if salir else Zone.MANO)
                self.assertFalse(any(e.tipo == "prohibir_poner_oro" or
                                     e.datos.get("errores")
                                     for e in g.state.log.events))

    # -------------------------------------------------------- Duelo Mágico
    def test_faq_2076_duelo_magico_cuenta_en_total_y_empate_sin_efecto(self):
        """FAQ pág. 5: Duelo Mágico (C:1) cuenta en el total de tu Mano al
        resolverse; si ambos empatan en coste total, ningún jugador recibe las
        restricciones."""
        g = partida_libertadores(9)
        duelo = colocar_libertadores(g, P0, 2076, Zone.MANO)  # C:1
        # P0 suma 1 (solo Duelo Mágico) y P1 suma 1 (2019 C:1) -> EMPATE 1 vs 1.
        colocar_libertadores(g, P1, 2019, Zone.MANO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, duelo)
        responder_libertadores(g)
        reglas = [r for r in g.state.reglas_globales_temporales
                  if r.get("tipo") in ("limite_botar", "limite_mano")]
        self.assertEqual(reglas, [])
        ev = next(e for e in g.state.log.events if e.tipo == "duelo_magico")
        self.assertEqual(ev.datos["totales"], [1, 1])
        self.assertEqual(ev.datos["maximos"], [])

    # --------------------------------------------------- Pistolas de Duelo
    def test_faq_2031_pistolas_no_repite_etb_ya_disparado_este_turno(self):
        """FAQ pág. 4: Pistolas de Duelo no puede volver a disparar el ETB de
        un Aliado que ya disparó su ETB este turno."""
        g = partida_libertadores(10)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        # 2019 San Martín (C:1) tiene ETB; lo colocamos y disparamos su ETB hoy.
        portador = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("etb", (portador,))
        responder_libertadores(g)
        mano_tras_etb = len(g.state.jugadores[P0].mano)

        pistolas = colocar_libertadores(g, P0, 2031, Zone.LINEA_DEFENSA)
        portador.armas.append(pistolas.uid)
        g.state._armas_version += 1
        descarte = colocar_libertadores(g, P0, 2018, Zone.MANO)
        acts = [a for a in activaciones_libertadores(g, pistolas)
                if a.objetivo == 0]
        if acts:
            g.aplicar(acts[0])
            responder_libertadores(g, elegir=[descarte.uid])
        # El ETB NO vuelve a dispararse (no robó/agregó cartas extra por 2.º ETB).
        self.assertLessEqual(len(g.state.jugadores[P0].mano), mano_tras_etb)

    # ------------------------------------------ Regresiones simulación masiva
    def test_reg_reentrada_con_exhumar_lineal(self):
        """Semillas 300110/300113: evaluar _con_exhumar con muchos Aliados en
        juego no entra en recursión O(N!) al evaluar auras con controlas_otro."""
        import time
        from myl.engine import continuas as C

        g = partida_libertadores(11)
        # 2131 / cartas con auras condicionales y 12 Aliados en juego.
        for cid in (2001, 2002, 2018, 2019, 2020, 2022, 2025, 2040, 2045,
                    2242, 2243, 2256):
            colocar_libertadores(g, P0, cid, Zone.LINEA_DEFENSA)
        t0 = time.monotonic()
        for inst in list(g.state.jugadores[P0].linea_defensa):
            C.keywords_con_auras(g, inst)
        self.assertLess(time.monotonic() - t0, 2.0)

    def test_reg_2082_y_2094_enumeran_uid_costes_mostrar_y_poner_en_castillo(self):
        """Semillas 300005/300024: acciones_legales enumera UID explícitas para
        costes 'mostrar' (#2082) y 'poner_en_castillo' (#2094) con >=2 opciones."""
        # #2082 Monitor Araucano (coste mostrar 1 Arma de Mano)
        g = partida_libertadores(12)
        mon = colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        a1 = colocar_libertadores(g, P0, 2031, Zone.MANO)
        a2 = colocar_libertadores(g, P0, 2200, Zone.MANO)
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        g.state.tp = TP.VIGILIA_LIBRE
        acts = activaciones_libertadores(g, mon)
        self.assertEqual({a.uids for a in acts}, {(a1.uid,), (a2.uid,)})
        g.aplicar(acts[0])

        # #2094 Basilisco Chilote (coste poner_en_castillo 1 Aliado C>=3 + 1 Oro)
        g2 = partida_libertadores(13)
        bas = colocar_libertadores(g2, P0, 2094, Zone.MANO)
        al1 = colocar_libertadores(g2, P0, 2003, Zone.MANO)  # Aliado C>=3
        al2 = colocar_libertadores(g2, P0, 2006, Zone.MANO)  # Aliado C>=3
        g2.state.oro_de_prueba(P0)
        g2.state.tp = TP.VIGILIA_LIBRE
        acts2 = [a for a in g2.acciones_legales()
                 if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == bas.uid]
        self.assertGreaterEqual(len(acts2), 2)
        self.assertIn((al1.uid,), {a.uids for a in acts2})
        self.assertIn((al2.uid,), {a.uids for a in acts2})
        g2.aplicar(next(a for a in acts2 if a.uids == (al1.uid,)))
        self.assertIs(bas.zona, Zone.ORO_PAGADO)

    def test_reg_2076_duelo_magico_tope_en_descarte_por_limite(self):
        """Semillas 300085/300102: bajo Duelo Mágico, el descarte por exceso de
        Mano en Fase Final se limita a lo que el jugador aún puede descartar."""
        g = partida_libertadores(14)
        duelo = colocar_libertadores(g, P0, 2076, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.MANO)  # P0 suma más que P1
        colocar_libertadores(g, P1, 2018, Zone.MANO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, duelo)
        responder_libertadores(g)
        # Llenar mano de P0 a 10 cartas (exceso normal = 2, tope Duelo Mágico = 1)
        while len(g.state.jugadores[P0].mano) < 10:
            colocar_libertadores(g, P0, 2018, Zone.MANO)
        g.state.tp = TP.DESCARTE_POR_LIMITE
        g.state.turno_de = g.state.activo = P0
        acts = g.acciones_legales()
        self.assertTrue(acts)
        self.assertTrue(all(len(a.uids) == 1 for a in acts))
        g.aplicar(acts[0])
        # Ya descartó 1 este turno: no debe quedar exceso exigible.
        self.assertEqual(g._exceso_mano_efectivo(P0), 0)

    def test_reg_2115_duelo_siete_pasos_filtra_propia_y_umbral(self):
        """Semillas 300062/300109: Duelo a Siete Pasos solo ofrece 'propia' que
        tenga al menos un 'rival' de coste <= y evalúa el umbral con captura."""
        g = partida_libertadores(15)
        duelo = colocar_libertadores(g, P0, 2115, Zone.MANO)
        barato = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)  # C:1
        caro = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)    # C>=3
        rival = colocar_libertadores(g, P1, 2002, Zone.LINEA_DEFENSA)   # C>=2
        # Asegurarnos de que rival cuesta más que barato y <= caro
        c_bar = g.state.definicion_efectiva(barato).coste_oro
        c_riv = g.state.definicion_efectiva(rival).coste_oro
        c_car = g.state.definicion_efectiva(caro).coste_oro
        self.assertLess(c_bar, c_riv)
        self.assertLessEqual(c_riv, c_car)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(duelo.uid))
        # Solo 'caro' puede cubrir a 'rival': se captura sin ofrecer 'barato'.
        responder_libertadores(g, elegir=[caro.uid, rival.uid])
        self.assertIs(rival.zona, Zone.CEMENTERIO)

    def test_reg_2116_magia_serpientes_max_1_y_no_destruye_unico_objetivo(self):
        """Semillas 300011/300039: Magia de Serpientes solo permite destruir 1
        carta para reducir su coste y nunca destruye el único Aliado C<=2."""
        g = partida_libertadores(16)
        magia = colocar_libertadores(g, P0, 2116, Zone.MANO)
        unico = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)  # C:1
        # Sin Oros ni otras cartas: destruir 'unico' dejaría sin objetivo.
        self.assertEqual(g._reduccion_destruir_elegibles(magia, P0), [])
        # Con otra carta C>2 en juego: sí puede destruir esa y preservar 'unico'.
        otra = colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        eleg = g._reduccion_destruir_elegibles(magia, P0)
        self.assertEqual([c.uid for c in eleg], [otra.uid])

    def test_reg_2116_exhumar_no_destruye_unico_objetivo(self):
        """Semillas 300138/300166/300167: desde Cementerio (Exhumar), Magia de
        Serpientes tampoco puede destruir el único Aliado C<=2 para abaratar."""
        g = partida_libertadores(17)
        magia = colocar_libertadores(g, P0, 2116, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)  # único C<=2
        self.assertEqual(g._reduccion_destruir_elegibles(magia, P0), [])

    def test_reg_pagar_accion_pasa_accion_oro_con_oro_virtual_solo_jugar(self):
        """Semillas 300173/300195/300248/300475: pagar coste combinado (Oro +
        acción) en una habilidad pasa accion_oro='habilidad' a _pagar_coste y
        no exige asignar créditos de Oro virtual exclusivos para jugar cartas."""
        g = partida_libertadores(18)
        tr = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2018, Zone.MANO)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        g.state.oro_de_prueba(P0)
        # Crédito de Oro virtual solo para jugar Aliados (no aplica a habilidades).
        g.state.generar_oro_virtual(P0, 1, filtro="Aliados")
        g.state.tp = TP.VIGILIA_LIBRE
        acts = activaciones_libertadores(g, tr)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 4)

    def test_reg_abrir_orden_bloque_entrada_verbo_robo(self):
        """Semillas 300170/300449: _abrir_orden_bloque_entrada admite 'robo'
        y cualquier verbo de evento sin lanzar KeyError."""
        from types import SimpleNamespace

        g = partida_libertadores(19)
        c1 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        c2 = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        ctx = {
            "bloques": [(P0, [])],
            "tareas": [
                {"token": 1, "controlador": P0, "instancia": c1,
                 "evento_entrada": {"uids": (c1.uid,)},
                 "disparador": SimpleNamespace(clave="robo:a")},
                {"token": 2, "controlador": P0, "instancia": c2,
                 "evento_entrada": {"uids": (c2.uid,)},
                 "disparador": SimpleNamespace(clave="robo:b")},
            ],
        }
        pend = g._abrir_orden_bloque_entrada(ctx, 0, (1, 2), verbo="robo")
        self.assertEqual(pend.parametro, "orden_disparadores_robo")

    def test_reg_jugar_botar_derrota_corta_antes_de_reanudar(self):
        """Semilla 300474: si Botar para reducir el coste vacía el Castillo y
        decide la partida, jugar_botar_reanudar aborta sin continuar jugando."""
        from myl.engine.efectos import aplicar_programa

        g = partida_libertadores(20)
        ryu = colocar_libertadores(g, P0, 2238, Zone.CEMENTERIO)
        # Castillo con exactamente 3 cartas: botar 3 vacía el Castillo y pierde P0.
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        paso = {
            "op": "jugar_botar_reanudar",
            "params": {
                "jugador": P0, "uid": ryu.uid,
                "reentrada": {"via_exhumar": True},
                "maximo": 1, "minimo": 0, "por_oro": 3,
            },
        }
        res = aplicar_programa(g, [paso], P0, opcion="1")
        self.assertEqual(g.state.ganador, P1)
        self.assertTrue(res["abortar"])

    def test_reg_2094_poner_en_castillo_con_oro_virtual_solo_jugar(self):
        """Maratón 30m (16 casos, ej. 301331): Basilisco Chilote paga 1 Oro +
        poner_en_castillo sin chocar con Oro virtual exclusivo para Aliados."""
        g = partida_libertadores(21)
        bas = colocar_libertadores(g, P0, 2094, Zone.MANO)
        al = colocar_libertadores(g, P0, 2003, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.generar_oro_virtual(P0, 1, filtro="Aliados")
        g.state.tp = TP.VIGILIA_LIBRE
        acts = [a for a in g.acciones_legales()
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == bas.uid
                and a.uids == (al.uid,)]
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        self.assertIs(bas.zona, Zone.ORO_PAGADO)

    def test_reg_2076_duelo_magico_oculta_costes_mano_agotado_el_cupo(self):
        """Maratón 30m (15 casos, ej. 300722/301497): agotado el cupo de 1
        carta de Mano por Duelo Mágico, acciones_legales no ofrece costes de
        Desterrar ni Descartar desde Mano."""
        g = partida_libertadores(22)
        duelo = colocar_libertadores(g, P0, 2076, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.MANO)
        colocar_libertadores(g, P1, 2018, Zone.MANO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, duelo)
        responder_libertadores(g)
        # Agotamos el cupo de 1 carta de Mano este turno.
        descartada = colocar_libertadores(g, P0, 2018, Zone.MANO)
        g.descartar_varias(P0, [descartada])
        pablo = colocar_libertadores(g, P0, 2142, Zone.MANO)
        cristo = colocar_libertadores(g, P0, 2236, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2019, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        acts_pablo = [a for a in g.acciones_legales()
                      if a.tipo.name == "ACTIVAR_HABILIDAD"
                      and a.uid == pablo.uid]
        acts_cristo = [a for a in g.acciones_legales()
                       if a.tipo.name == "ACTIVAR_HABILIDAD"
                       and a.uid == cristo.uid and a.objetivo == 0]
        self.assertEqual(acts_pablo, [])
        self.assertEqual(acts_cristo, [])

    def test_reg_poner_en_juego_arma_sobre_portador_ya_armado_sin_keyerror(self):
        """Maratón 30m (8 casos, ej. 301044): poner un Arma en juego sobre un
        Aliado que ya porta otra Arma no lanza KeyError al sumar peso_actual."""
        from myl.engine.efectos import poner_en_juego

        g = partida_libertadores(23)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma_previa = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma_previa.uid)
        g.state._armas_version += 1
        arma_nueva = colocar_libertadores(g, P0, 2200, Zone.CEMENTERIO)
        res = poner_en_juego(g, P0, carta=arma_nueva, desde="cementerio")
        self.assertIsNotNone(res)
        responder_libertadores(g, elegir=[portador.uid])

    def test_reg_ataque_con_18_aliados_acotado_y_rapido(self):
        """Maratón 30m (seed 307202): con 18 Aliados atacables, acciones_legales
        no explota en 2^18 y ofrece el ataque completo en milisegundos."""
        import time

        g = partida_libertadores(24)
        for _ in range(18):
            a = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
            a.turno_entrada_juego = 0
        g.state.turno = 3
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        t0 = time.monotonic()
        acts = g.acciones_legales()
        self.assertLess(time.monotonic() - t0, 1.0)
        self.assertTrue(any(len(a.uids) == 18 for a in acts))
        self.assertLessEqual(len(acts), 256)

    def test_reg_2063_paula_ventana_bloqueo_conserva_descuento_con_oro_virtual(self):
        """Maratón 30m (seed 301347): Paula Jaraquemada en ventana 'bloqueo'
        conserva su descuento (-1) al suspenderse para elegir Oro virtual y
        cierra la ventana al terminar de declararse."""
        g = partida_libertadores(25)
        paula = colocar_libertadores(g, P1, 2063, Zone.MANO)
        g.state.generar_oro_virtual(P1, 1)
        g.state.generar_oro_virtual(P1, 1, filtro="Aliados")
        g.state.turno_de = P0
        g.state.activo = P1
        g.state.tp = TP.DECLARAR_BLOQUEO
        g.state.ventana_fase = "bloqueo"
        g.state.ventana_fase_jugador = P1
        g.aplicar(Action.jugar(paula.uid))
        # Suspendida eligiendo crédito virtual: la ventana sigue abierta.
        self.assertEqual(g.state.ventana_fase, "bloqueo")
        self.assertTrue(g.elecciones)
        g.aplicar(g.acciones_legales()[0])
        responder_libertadores(g)
        self.assertIs(paula.zona, Zone.LINEA_DEFENSA)
        self.assertIsNone(g.state.ventana_fase)

    def test_reg_310218_el_cuero_reserva_carta_mano_para_peaje_jugar(self):
        """Simulación 1000 (seed 310218): El Cuero (#2047) no ofrece
        reducción por descartar la única otra carta de la Mano cuando un
        peaje de jugar exige desterrar una carta de la Mano."""
        g = partida_libertadores(26)
        g.state.jugadores[P0].mano.clear()
        cuero = colocar_libertadores(g, P0, 2047, Zone.MANO)
        otra = colocar_libertadores(g, P0, 2001, Zone.MANO)
        # Peaje de jugar por tipo: desterrar 1 carta de la Mano.
        g.state.peajes_jugar_por_tipo.append({
            "tipo": "cualquiera",
            "alcance": "ambos",
            "fuente": 9999,
            "hasta_turno": g.state.turno + 2,
            "escape": {"accion": "desterrar", "desde": "mano", "n": 1},
        })
        for _ in range(5):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(cuero.uid))
        responder_libertadores(g)
        # No debe quedar rechazada; la otra carta paga el peaje de destierro
        # y El Cuero entra en Línea de Defensa.
        self.assertIs(cuero.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otra.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
