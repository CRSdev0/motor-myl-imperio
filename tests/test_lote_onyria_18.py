"""Lote 18 de Onyria (F2): nivel medio.

* 3034 Nunca Jamas.
* 3085 Prendick.
* 3117 Casa de Opio.
* 3121 Dinosaurio Stegosaurus.
* 3123 Gnoll.
* 3158 El Mundo Perdido.
* 3268 Abramelin.
* 3272 Odiseo.
* 3184 / 3216 / 3220 / 3222 variantes Foil de Prendick, Casa de Opio,
  Stegosaurus y Gnoll.

Las variantes repiten literalmente el texto del representante y replican su
programa; cada clausula se prueba sobre la variante con su propio test_cNNNN_*.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_EXHUMAR, KW_FURIA, KW_INDESTRUCTIBLE, KW_INDESTERRABLE, KW_UNICA,
)
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    relleno_onyria, responder_onyria,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
GNOLL = 3123
GNOLL_FOIL = 3222
PRENDICK = 3085
PRENDICK_FOIL = 3184
CASA_OPIO = 3117
CASA_OPIO_FOIL = 3216
STEGOSAURUS = 3121
STEGOSAURUS_FOIL = 3220
ODISEO = 3272
MUNDO = 3158
MUNDO_FOIL = 3257
ALIADO = 3052
ALIADO_1 = 3128
ALIADO_2 = 3005
HEROE_1 = 3059        # Jim Hawkins
HEROE_2 = 3060        # Hombre Invisible


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


class LoteOnyria18(unittest.TestCase):
    # ------------------------------------------------------------ 3123 / 3222
    def _probar_gnoll_exhumar(self, num):
        g = partida_onyria(1)
        gnoll = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, gnoll) & KW_EXHUMAR)

    def _probar_gnoll_descarte(self, num):
        g = partida_onyria(1)
        gnoll = colocar_onyria(g, P0, num, Zone.MANO)
        objetivo = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.primer_turno = False
        base = g.fuerza_efectiva(objetivo)
        E.descartar(g, P0, n=1, solo_carta=gnoll.uid)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(gnoll.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(objetivo), base + 2)

    def _probar_gnoll_con_cuatro(self, num):
        g = partida_onyria(1)
        gnoll = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        buscado = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, gnoll, 0, buscado.uid)
        self.assertIs(buscado.zona, Zone.CEMENTERIO)

    def _probar_gnoll_con_cinco(self, num):
        g = partida_onyria(1)
        gnoll = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        _activo(g)
        self.assertEqual(activaciones_onyria(g, gnoll, P0), [])

    def test_c3123_exhumar_impresa(self):
        self._probar_gnoll_exhumar(GNOLL)

    def test_c3123_descartado_da_dos_de_fuerza(self):
        self._probar_gnoll_descarte(GNOLL)

    def test_c3123_con_cuatro_cartas_busca_aliado_al_cementerio(self):
        self._probar_gnoll_con_cuatro(GNOLL)

    def test_c3123_con_cinco_cartas_no_se_ofrece(self):
        self._probar_gnoll_con_cinco(GNOLL)

    def test_c3222_exhumar_impresa(self):
        self._probar_gnoll_exhumar(GNOLL_FOIL)

    def test_c3222_descartado_da_dos_de_fuerza(self):
        self._probar_gnoll_descarte(GNOLL_FOIL)

    def test_c3222_con_cuatro_cartas_busca_aliado_al_cementerio(self):
        self._probar_gnoll_con_cuatro(GNOLL_FOIL)

    def test_c3222_con_cinco_cartas_no_se_ofrece(self):
        self._probar_gnoll_con_cinco(GNOLL_FOIL)

    # ------------------------------------------------------------ 3272
    def test_c3272_etb_muestra_dos_heroes(self):
        g = partida_onyria(1)
        odiseo = colocar_onyria(g, P0, ODISEO, Zone.MANO)
        h1 = colocar_onyria(g, P0, HEROE_1, Zone.CASTILLO)
        h2 = colocar_onyria(g, P0, HEROE_2, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(HEROE_1))
        neutralizar_onyria(g, def_de_onyria(HEROE_2))
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, odiseo)
        self.assertIs(h1.zona, Zone.MANO)
        self.assertIs(h2.zona, Zone.MANO)

    def test_c3272_ataque_heroe_gana_dos(self):
        g = partida_onyria(1)
        odiseo = colocar_onyria(g, P0, ODISEO, Zone.LINEA_DEFENSA)
        heroe = colocar_onyria(g, P0, HEROE_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(HEROE_1))
        _activo(g, tp=TP.DECLARAR_ATAQUE)
        base = g.fuerza_efectiva(heroe)
        g._declarar_ataque([heroe.uid])
        responder_onyria(g, elegir=[heroe.uid])
        self.assertEqual(g.fuerza_efectiva(heroe), base + 2)

    # ------------------------------------------------- parciales del lote
    # ------------------------------------------------------------ 3034
    def test_c3034_exhumar_y_condicion_controlas_aliados(self):
        e = entrada_de_onyria(3034)
        self.assertTrue(e["completo_carta"])
        self.assertTrue(def_de_onyria(3034).texto_flags & KW_EXHUMAR)
        g = partida_onyria(1)
        nunca = colocar_onyria(g, P0, 3034, Zone.MANO)
        for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO):
            g.state.jugadores[P0].zona(zona).clear()
        with self.assertRaises(GameError):
            jugar_onyria(g, nunca)
        g2 = partida_onyria(2)
        nunca2 = colocar_onyria(g2, P0, 3034, Zone.MANO)
        colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_onyria(g2, nunca2)
        self.assertIs(nunca2.zona, Zone.LINEA_APOYO)

    def test_c3034_fuerza_4_no_ataca_y_habilidad_cuesta_oro(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3034, Zone.LINEA_APOYO)
        grande = colocar_onyria(g, P0, 3376, Zone.LINEA_DEFENSA)  # 4/4
        pequeno = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3376))
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(grande), 4)
        self.assertFalse(C.puede_atacar_con(g, grande)[0])
        self.assertTrue(C.puede_atacar_con(g, pequeno)[0])
        self.assertEqual(g.coste_tasa_habilidad(grande, P0), 1)
        self.assertEqual(g.coste_tasa_habilidad(pequeno, P1), 0)

    def test_c3034_hasta_dos_aliados_ganan_o_pierden_dos(self):
        g = partida_onyria(2)
        nunca = colocar_onyria(g, P0, 3034, Zone.LINEA_APOYO)
        a = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        base_a, base_b = g.fuerza_efectiva(a), g.fuerza_efectiva(b)
        activar_onyria(g, nunca, 0, a.uid, b.uid)
        self.assertEqual(g.fuerza_efectiva(a), base_a + 2)
        self.assertEqual(g.fuerza_efectiva(b), base_b + 2)

        g2 = partida_onyria(3)
        nunca2 = colocar_onyria(g2, P0, 3034, Zone.LINEA_APOYO)
        c = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        base_c = g2.fuerza_efectiva(c)
        activar_onyria(g2, nunca2, 1, c.uid)
        self.assertEqual(g2.fuerza_efectiva(c), max(0, base_c - 2))

    # ------------------------------------------------------------ 3085 / 3184
    def _probar_prendick_etb(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        pre = colocar_onyria(g, P0, num, Zone.MANO)
        arma = colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        aliado.armas.append(arma.uid)
        base = g.fuerza_efectiva(aliado)
        jugar_onyria(g, pre)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)

        g2 = partida_onyria(2)
        pre2 = colocar_onyria(g2, P0, num, Zone.MANO)
        otro = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        base2 = g2.fuerza_efectiva(otro)
        jugar_onyria(g2, pre2)
        self.assertEqual(g2.fuerza_efectiva(otro), base2)

    def _probar_prendick_activada(self, num):
        g = partida_onyria(2)
        pre = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        armado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        arma = colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        armado.armas.append(arma.uid)
        relleno_onyria(g, P1, Zone.CASTILLO, 5)
        fuerza = g.fuerza_efectiva(armado)
        activar_onyria(g, pre, 0, armado.uid)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 5 - fuerza)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), fuerza)
        self.assertEqual(activaciones_onyria(g, pre), [])

    def _probar_prendick_sin_armado(self, num):
        g = partida_onyria(1)
        pre = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones_onyria(g, pre), [])

    def test_c3085_etb_si_controla_armas_aliados_mas2(self):
        self._probar_prendick_etb(PRENDICK)

    def test_c3085_activa_oponente_muestra_y_cementerio(self):
        self._probar_prendick_activada(PRENDICK)

    def test_c3085_sin_aliado_armado_no_se_ofrece(self):
        self._probar_prendick_sin_armado(PRENDICK)

    def test_c3184_etb_si_controla_armas_aliados_mas2(self):
        self._probar_prendick_etb(PRENDICK_FOIL)

    def test_c3184_activa_oponente_muestra_y_cementerio(self):
        self._probar_prendick_activada(PRENDICK_FOIL)

    def test_c3184_sin_aliado_armado_no_se_ofrece(self):
        self._probar_prendick_sin_armado(PRENDICK_FOIL)

    # ------------------------------------------------------------ 3117 / 3216
    def _probar_casa_opio_estatica(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertEqual(e["momentos_jugar"],
                         ["cualquier_fase", "cualquier_fase_oponente"])

    def _probar_casa_opio_coste(self, num):
        g = partida_onyria(1)
        casa = colocar_onyria(g, P0, num, Zone.MANO)
        self.assertEqual(g.coste_efectivo(casa), 2)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(g.coste_efectivo(casa), 1)

    def _probar_casa_opio_jugada(self, num):
        g = partida_onyria(1)
        casa = colocar_onyria(g, P0, num, Zone.LINEA_APOYO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.disparar_evento_lote(
            "jugada", [casa], hecho={"tipo": "aliado", "jugador_abs": P1})
        responder_onyria(g)
        p0 = g.state.jugadores[P0]
        self.assertEqual(p0.oro_virtual, 1)
        # Fe de Erratas Imperio: Tótems y Armas, no Aliados.
        self.assertEqual(p0.creditos_oro_virtual[-1].restriccion.tipos,
                         ("Armas", "Tótems"))
        # Credit type checked at actual declaration/payment, not just metadata.
        for num_jugada, legal in ((3114,True),(3254,True),(3128,False)):
            with self.subTest(casa=num, carta=num_jugada):
                q=partida_onyria(2)
                fuente=colocar_onyria(q,P0,num,Zone.LINEA_APOYO)
                portador=colocar_onyria(q,P0,ALIADO_2,Zone.LINEA_DEFENSA)
                neutralizar_onyria(q,def_de_onyria(ALIADO_2))
                obj=colocar_onyria(q,P0,num_jugada,Zone.MANO)
                _activo(q)
                q.disparar_evento_lote(
                    "jugada",[fuente],hecho={"tipo":"aliado","jugador_abs":P1})
                responder_onyria(q)
                jugador=q.state.jugadores[P0]
                self.assertEqual(jugador.oro_virtual,1)
                self.assertEqual(len(jugador.reserva_oro),0)
                acciones=[a for a in q.acciones_legales(P0)
                          if a.tipo.name=="JUGAR_CARTA" and a.uid==obj.uid]
                self.assertEqual(bool(acciones),legal)
                if legal:
                    if num_jugada==3114:
                        self.assertTrue(any(a.objetivo==portador.uid for a in acciones))
                        accion=next(a for a in acciones if a.objetivo==portador.uid)
                    else:
                        accion=acciones[0]
                    q.aplicar(accion)
                    responder_onyria(q)
                    self.assertEqual(jugador.oro_virtual,0)
                    self.assertTrue(obj.zona.en_juego)
                else:
                    self.assertIs(obj.zona,Zone.MANO)
                    self.assertEqual(jugador.oro_virtual,1)

    def _probar_casa_opio_habilidad(self, num):
        g = partida_onyria(1)
        casa = colocar_onyria(g, P0, num, Zone.LINEA_APOYO)
        otra = colocar_onyria(g, P1, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.disparar_habilidad_usada(otra, P1)
        responder_onyria(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        p0=g.state.jugadores[P0]
        self.assertEqual(p0.creditos_oro_virtual[-1].restriccion.tipos,
                         ("Armas", "Tótems"))
        # Shared once per turn between the printed rival play and use events.
        g.disparar_evento_lote(
            "jugada", [casa], hecho={"tipo": "aliado", "jugador_abs": P1})
        responder_onyria(g)
        self.assertEqual(p0.oro_virtual,1)

    def test_c3117_no_anulable_y_cualquier_fase(self):
        self._probar_casa_opio_estatica(CASA_OPIO)

    def test_c3117_coste_reducido_en_turno_oponente(self):
        self._probar_casa_opio_coste(CASA_OPIO)

    def test_c3117_jugada_rival_genera_oro(self):
        self._probar_casa_opio_jugada(CASA_OPIO)

    def test_c3117_habilidad_rival_genera_oro(self):
        self._probar_casa_opio_habilidad(CASA_OPIO)

    def test_c3216_no_anulable_y_cualquier_fase(self):
        self._probar_casa_opio_estatica(CASA_OPIO_FOIL)

    def test_c3216_coste_reducido_en_turno_oponente(self):
        self._probar_casa_opio_coste(CASA_OPIO_FOIL)

    def test_c3216_jugada_rival_genera_oro(self):
        self._probar_casa_opio_jugada(CASA_OPIO_FOIL)

    def test_c3216_habilidad_rival_genera_oro(self):
        self._probar_casa_opio_habilidad(CASA_OPIO_FOIL)

    # ------------------------------------------------------------ 3121 / 3220
    def _probar_stego_cementerio(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        p = g.state.jugadores[P0]
        p.mano.clear()
        stego = colocar_onyria(g, P0, num, Zone.CEMENTERIO)
        descarte = colocar_onyria(g, P0, 3052, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(3052))
        _activo(g, P0)
        self.assertTrue(C.keywords_con_auras(g, stego) & KW_FURIA)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.uid == stego.uid and a.objetivo == 0]
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(stego.zona, Zone.LINEA_DEFENSA)

    def _probar_stego_silencia_oro(self, num):
        g = partida_onyria(1)
        stego = colocar_onyria(g, P0, num, Zone.MANO)
        oro = colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
        neutralizar_onyria(g, def_de_onyria(3306))
        _activo(g, P0)
        activar_onyria(g, stego, 1, oro.uid)
        self.assertIs(stego.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, oro))

    def test_c3121_furia_y_juega_desde_cementerio_descartando(self):
        self._probar_stego_cementerio(STEGOSAURUS)

    def test_c3121_descartarlo_silencia_un_oro_oponente(self):
        self._probar_stego_silencia_oro(STEGOSAURUS)

    def test_c3220_furia_y_juega_desde_cementerio_descartando(self):
        self._probar_stego_cementerio(STEGOSAURUS_FOIL)

    def test_c3220_descartarlo_silencia_un_oro_oponente(self):
        self._probar_stego_silencia_oro(STEGOSAURUS_FOIL)

    # ------------------------------------------------------- 3158 / 3257
    def _probar_mundo_armas(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        a1 = colocar_onyria(g, P0, 3114, Zone.MANO)
        a2 = colocar_onyria(g, P0, 3213, Zone.MANO)  # mismo nombre
        jugar_onyria(g, a1, aliado.uid)
        self.assertIn(a1.uid, aliado.armas)
        with self.assertRaises(GameError):
            jugar_onyria(g, a2, aliado.uid)

        g2 = partida_onyria(1)
        colocar_onyria(g2, P0, num, Zone.RESERVA_ORO)
        aliado2 = colocar_onyria(g2, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        b1 = colocar_onyria(g2, P0, 3114, Zone.MANO)
        b2 = colocar_onyria(g2, P0, 3288, Zone.MANO)  # distinto nombre
        jugar_onyria(g2, b1, aliado2.uid)
        jugar_onyria(g2, b2, aliado2.uid)
        self.assertIn(b1.uid, aliado2.armas)
        self.assertIn(b2.uid, aliado2.armas)

    def _probar_mundo_anulacion(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        trig = e["programa"][0]
        self.assertEqual(trig["veces_por_turno"], 2)
        self.assertEqual(trig["cuando"],
                         {"jugador": "propio", "tipos": ["aliado"]})
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.RESERVA_ORO)
        victima = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        arma = colocar_onyria(g, P0, 3114, Zone.MANO)
        jac = colocar_onyria(g, P1, 3371, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        jugar_onyria(g, victima)
        ventana = g.elecciones[0]
        marco = g._marco_por_id(ventana.marco)
        acc = next(a for a in g.respuestas_legales(P1, marco)
                   if a.uid == jac.uid)
        g.aplicar(acc)
        responder_onyria(g)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, victima))
        self.assertIs(arma.zona, Zone.MANO)

    def test_c3158_dos_armas_de_distinto_nombre(self):
        self._probar_mundo_armas(MUNDO)

    def test_c3158_anulacion_pone_aliado_sin_habilidad(self):
        self._probar_mundo_anulacion(MUNDO)

    def test_c3257_dos_armas_de_distinto_nombre(self):
        self._probar_mundo_armas(MUNDO_FOIL)

    def test_c3257_anulacion_pone_aliado_sin_habilidad(self):
        self._probar_mundo_anulacion(MUNDO_FOIL)

    # ------------------------------------------------------------ 3268
    def test_c3268_unica_e_indestructible(self):
        e = entrada_de_onyria(3268)
        self.assertTrue(e["completo_carta"])
        # Official INM-059 front, SHA 6BB2AF916342CFE6ECF8EDCB276E3EDE9FA9E2FFAC78B35BB5BFEC43BCB3E6D4.
        flags=def_de_onyria(3268).texto_flags
        self.assertTrue(flags & KW_UNICA)
        self.assertTrue(flags & KW_INDESTERRABLE)
        self.assertFalse(flags & KW_INDESTRUCTIBLE)
        for j in (P0,P1):
            with self.subTest(jugador=j):
                g=partida_onyria(12+j)
                inst=colocar_onyria(g,j,3268,Zone.LINEA_DEFENSA)
                causa=colocar_onyria(g,1-j,3251,Zone.MANO)
                self.assertFalse(g.puede_desterrar(inst,fuente=causa))
                self.assertTrue(g.puede_destruir(inst,fuente=causa))
                self.assertEqual(E.desterrar(g,1-j,carta=inst.uid,fuente=causa,a="rival"),[])
                self.assertTrue(inst.zona.en_juego)
                self.assertIn(inst.uid,E.destruir(g,1-j,carta=inst.uid,fuente=causa))
                self.assertIs(inst.zona,Zone.CEMENTERIO)

    def test_c3268_aliados_oponentes_fuerza_1_sin_modificadores(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3268, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(rival), 1)
        self.assertEqual(E.modificar_fuerza(
            g, P0, carta=rival.uid, n=2, signo="gana", duracion="turno"), [])
        self.assertEqual(g.fuerza_efectiva(rival), 1)
        base = g.fuerza_efectiva(propio)
        self.assertEqual(E.modificar_fuerza(
            g, P0, carta=propio.uid, n=2, signo="gana", duracion="turno"),
            [propio.uid])
        self.assertEqual(g.fuerza_efectiva(propio), base + 2)

    def test_c3268_descarta_para_anular_talisman(self):
        g = partida_onyria(2)
        abra = colocar_onyria(g, P0, 3268, Zone.LINEA_DEFENSA)
        descarte = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        victima = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        jugar_onyria(g, danza, victima.uid)
        ventana = g.elecciones[0]
        marco = g._marco_por_id(ventana.marco)
        accion = next(a for a in g.respuestas_legales(P0, marco)
                      if a.uid == abra.uid)
        g.aplicar(accion)
        responder_onyria(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIn("jugada_anulada",
                      [e.tipo for e in g.state.log.events])


if __name__ == "__main__":
    unittest.main()
