"""Lote 08 de Onyria (F1): 8 disenos simples.

* 3143 / 3242 Abdul Alhazred
* 3144 / 3243 Dr. Armitage
* 3323 Golpe Fulminante
* 3334 Sabiduria de la Oruga
* 3017 / 3036 Frankenstein o el Nuevo/Moderno Prometeo
* 3027 / 3173 Vive
* 3110 / 3209 Elemental
* 3124 / 3223 Mycroft Holmes

Abdul Alhazred queda pendiente: sus clausulas exigen una duracion exacta que
la primitiva actual no expresa. Se documenta el motivo en ``pendiente`` y no
se declara completa. Dr. Armitage se completa con el coste compuesto general
(Botar 3 + Desterrar 1).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_EXHUMAR, KW_IMBLOQUEABLE, KW_NO_ATAQUE, KW_NO_BLOQUEA,
)
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria,
    jugar_onyria, neutralizar_onyria, partida_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052   # Aliado 2/2 sin programa (inerte de relleno)
ALIADO_C1 = 3261  # Aliado 1/3 inerte


def _activo(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria08(unittest.TestCase):
    def assert_entrada(self, numero, *, completo_carta):
        d = def_de_onyria(numero)
        e = entrada_de_onyria(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        if any(e.get(k) for k in (
                "programa", "activadas", "continuas", "restricciones",
                "resolucion_talisman", "coste_propio", "modificadores_coste",
                "limites")):
            self.assertIn(d.id, partida_onyria().habilidades)
        return e

    # ----------------------------------------------------------- 3143/3242
    def _probar_abdul_etb(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertIn("fase_final_proximo_turno", e["pendiente"])
        g = partida_onyria(1)
        abdul = colocar_onyria(g, P0, numero, Zone.MANO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g, P0)
        jugar_onyria(g, abdul)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertTrue(
            C.keywords_con_auras(g, objetivo) & (KW_NO_ATAQUE | KW_NO_BLOQUEA))
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(
            C.keywords_con_auras(g, objetivo) & (KW_NO_ATAQUE | KW_NO_BLOQUEA))
        g.state.turno += 2
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(
            C.keywords_con_auras(g, objetivo) & (KW_NO_ATAQUE | KW_NO_BLOQUEA))

    def _probar_abdul_salida(self, numero):
        g = partida_onyria(1)
        abdul = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        fuente = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        objetivo = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_C1))
        _activo(g, P0)
        g.desterrar_varias([abdul], fuente=fuente)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(abdul.zona, Zone.DESTIERRO)
        self.assertTrue(
            C.keywords_con_auras(g, objetivo) & (KW_NO_ATAQUE | KW_NO_BLOQUEA))

    def test_c3143_exhumar_impreso(self):
        g = partida_onyria(1)
        abdul = colocar_onyria(g, P0, 3143, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, abdul) & KW_EXHUMAR)

    def test_c3242_exhumar_impreso(self):
        g = partida_onyria(1)
        abdul = colocar_onyria(g, P0, 3242, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, abdul) & KW_EXHUMAR)

    def test_c3143_etb_no_ataca_ni_bloquea_hasta_fase_final(self):
        self._probar_abdul_etb(3143)

    def test_c3242_etb_no_ataca_ni_bloquea_hasta_fase_final(self):
        self._probar_abdul_etb(3242)

    def test_c3143_salida_al_destierro_por_aliado(self):
        self._probar_abdul_salida(3143)

    def test_c3242_salida_al_destierro_por_aliado(self):
        self._probar_abdul_salida(3242)

    # ----------------------------------------------------------- 3144/3243
    def _probar_armitage(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertTrue(def_de_onyria(numero).texto_flags & KW_IMBLOQUEABLE)
        g = partida_onyria(1)
        armitage = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        for n in (ALIADO, 3005, 3023, 3289):
            colocar_onyria(g, P0, n, Zone.CASTILLO)
        mano = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        subir = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        _activo(g, P0)
        acc = activaciones_onyria(g, armitage, P0)
        self.assertTrue(acc)
        activar_onyria(g, armitage, 0, mano.uid)
        responder_onyria(g, elegir=[subir.uid])
        self.assertIs(mano.zona, Zone.DESTIERRO)
        self.assertIs(subir.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 1)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 3)

    def _probar_armitage_sin_recursos(self, numero):
        g = partida_onyria(1)
        armitage = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        colocar_onyria(g, P0, 3005, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        self.assertEqual(activaciones_onyria(g, armitage, P0), [])

    def test_c3144_bota_tres_destierra_uno_y_sube_aliado(self):
        self._probar_armitage(3144)

    def test_c3144_no_se_ofrece_sin_tres_cartas_en_castillo(self):
        self._probar_armitage_sin_recursos(3144)

    def test_c3243_bota_tres_destierra_uno_y_sube_aliado(self):
        self._probar_armitage(3243)

    def test_c3243_no_se_ofrece_sin_tres_cartas_en_castillo(self):
        self._probar_armitage_sin_recursos(3243)

    # ------------------------------------------------------------- 3323
    def test_c3323_baraja_mira_y_destierra_talisman(self):
        e = self.assert_entrada(3323, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "jugar_por_turno", "n": 1}])
        g = partida_onyria(1)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        golpe = colocar_onyria(g, P0, 3323, Zone.MANO)
        barajada = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        talisman_rival = colocar_onyria(g, P1, 3284, Zone.MANO)
        colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, aliado)
        responder_onyria(g)
        g.aplicar(Action.jugar(golpe.uid, seleccion_coste=(barajada.uid,)))
        responder_onyria(g)
        self.assertIs(barajada.zona, Zone.CASTILLO)
        self.assertIs(talisman_rival.zona, Zone.DESTIERRO)
        self.assertIn(talisman_rival.uid,
                      [c.uid for c in g.state.jugadores[P1].destierro])

    def test_c3323_sin_aliado_jugado_no_se_puede_jugar(self):
        g = partida_onyria(1)
        golpe = colocar_onyria(g, P0, 3323, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        with self.assertRaises(GameError):
            jugar_onyria(g, golpe)

    def test_c3323_segundo_golpe_no_se_puede_jugar(self):
        g = partida_onyria(1)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        golpe1 = colocar_onyria(g, P0, 3323, Zone.MANO)
        golpe2 = colocar_onyria(g, P0, 3323, Zone.MANO)
        barajada = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        colocar_onyria(g, P1, 3284, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, aliado)
        responder_onyria(g)
        g.aplicar(Action.jugar(golpe1.uid, seleccion_coste=(barajada.uid,)))
        responder_onyria(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(golpe2.uid, seleccion_coste=()))

    def test_c3323_sin_carta_que_barajar_no_se_juega(self):
        g = partida_onyria(1)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        golpe = colocar_onyria(g, P0, 3323, Zone.MANO)
        colocar_onyria(g, P1, 3284, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, aliado)
        responder_onyria(g)
        antes = list(g.state.jugadores[P0].reserva_oro)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(golpe.uid, seleccion_coste=()))
        self.assertIs(golpe.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].reserva_oro, antes)

    def test_c3323_acciones_legales_con_dos_cartas_en_mano(self):
        g = partida_onyria(1)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        golpe = colocar_onyria(g, P0, 3323, Zone.MANO)
        c1 = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        c2 = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        talisman_rival = colocar_onyria(g, P1, 3284, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, aliado)
        responder_onyria(g)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P0) if a.uid == golpe.uid]
        self.assertEqual(len(acts), 2)
        self.assertEqual({a.uids for a in acts}, {(c1.uid,), (c2.uid,)})
        elegida = next(a for a in acts if a.uids == (c2.uid,))
        g.aplicar(elegida)
        responder_onyria(g)
        self.assertIs(c1.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertIs(talisman_rival.zona, Zone.DESTIERRO)

    def test_c3323_seleccion_vacia_o_invalida_rechaza_atomico(self):
        g = partida_onyria(1)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        golpe = colocar_onyria(g, P0, 3323, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        colocar_onyria(g, P1, 3284, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, aliado)
        responder_onyria(g)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        antes_oro = list(g.state.jugadores[P0].reserva_oro)
        for mala in ((), (golpe.uid,), (999999,)):
            with self.assertRaises(GameError):
                g.aplicar(Action.jugar(golpe.uid, seleccion_coste=mala))
            self.assertIs(golpe.zona, Zone.MANO)
            self.assertFalse(golpe.jugandose)
            self.assertEqual(g.en_curso, [])
            self.assertEqual(g.state.jugadores[P0].reserva_oro, antes_oro)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, golpe.uid, None, sin_pagar_coste_impreso=True)
        self.assertFalse(golpe.jugandose)
        self.assertEqual(g.en_curso, [])
        self.assertEqual(g.state.jugadores[P0].reserva_oro, antes_oro)

    # ------------------------------------------------------------- 3334
    def test_c3334_destierra_dos_coste_dos_o_menos(self):
        e = self.assert_entrada(3334, completo_carta=True)
        self.assertIn("limitar_robos_efectos", e["pendiente"])
        g = partida_onyria(1)
        sabiduria = colocar_onyria(g, P0, 3334, Zone.MANO)
        a = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        b = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        caro = colocar_onyria(g, P1, 3157, Zone.MANO)  # coste 3
        _activo(g, P0)
        jugar_onyria(g, sabiduria)
        responder_onyria(g, elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(caro.zona, Zone.MANO)
        self.assertIs(sabiduria.zona, Zone.DESTIERRO)

    def test_c3334_limita_ataques_y_robos_por_efecto(self):
        g = partida_onyria(1)
        sabiduria = colocar_onyria(g, P0, 3334, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, sabiduria)
        responder_onyria(g)
        self.assertEqual(g.limite_atacantes(P0), 1)
        self.assertEqual(g.limite_atacantes(P1), 1)
        self.assertEqual(g.limite_robos_efectos(P0), 3)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        self.assertEqual(len(E.robar(g, P0, n=5)), 3)
        self.assertEqual(E.robar(g, P0, n=2), [])
        # «Hasta el final de tu próximo turno»: rige en el turno oponente y
        # en el siguiente propio; termina al acabar este.
        for _turno in (P1, P0):
            g._avanzar_turno()
            self.assertEqual(g.state.turno_de, _turno)
            self.assertEqual(g.limite_robos_efectos(P0), 3)
            self.assertEqual(g.limite_atacantes(P1), 1)
        g._avanzar_turno()
        self.assertIsNone(g.limite_robos_efectos(P0))
        self.assertIsNone(g.limite_atacantes(P1))

    # ----------------------------------------------------------- 3017/3036
    def _probar_frankenstein(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        act = e["activadas"][0]
        self.assertEqual(act["respuesta"], {"categoria": "cancelar"})
        self.assertTrue(act["coste"].get("pagar_fuente"))

        g = partida_onyria(1)
        frank = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        descartada = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        activar_onyria(g, frank, 1, objetivo.uid)
        self.assertIs(descartada.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, objetivo))
        indices = {a.objetivo for a in g.acciones_legales(P0)
                   if a.uid == frank.uid and a.tipo.name == "ACTIVAR_HABILIDAD"}
        self.assertNotIn(1, indices)

    def test_c3017_cancela_habilidad_y_hace_perder_habilidad(self):
        self._probar_frankenstein(3017)

    def test_c3017_descarta_para_perder_habilidad(self):
        g = partida_onyria(1)
        frank = colocar_onyria(g, P0, 3017, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        activar_onyria(g, frank, 1, objetivo.uid)
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c3036_cancela_habilidad_y_hace_perder_habilidad(self):
        self._probar_frankenstein(3036)

    def test_c3036_descarta_para_perder_habilidad(self):
        g = partida_onyria(1)
        frank = colocar_onyria(g, P0, 3036, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        activar_onyria(g, frank, 1, objetivo.uid)
        self.assertTrue(C.silenciada(g, objetivo))

    # ----------------------------------------------------------- 3027/3173
    def _probar_vive(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertTrue(e.get("reduccion_por_descarte"))
        self.assertTrue(e["resolucion_talisman"])

        g = partida_onyria(1)
        vive = colocar_onyria(g, P0, numero, Zone.MANO)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        descartada = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        base_propio = g.fuerza_efectiva(propio)
        base_rival = g.fuerza_efectiva(rival)
        jugar_onyria(g, vive)
        responder_onyria(g, elegir=[descartada.uid])
        self.assertIs(descartada.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(propio), base_propio + 2)
        self.assertEqual(g.fuerza_efectiva(rival), base_rival - 2)
        self.assertTrue(C.silenciada(g, rival))
        # Roba tres (la Mano tenia la carta descartada para reducir).
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)

    def test_c3027_descarta_para_reducir_y_resuelve(self):
        self._probar_vive(3027)

    def test_c3173_descarta_para_reducir_y_resuelve(self):
        self._probar_vive(3173)

    # ----------------------------------------------------------- 3110/3209
    def _probar_elemental(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertTrue(e.get("no_jugable_sin_pagar"))
        g = partida_onyria(1)
        elemental = colocar_onyria(g, P0, numero, Zone.MANO)
        holmes = colocar_onyria(g, P0, 3002, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        m1 = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        m2 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        m3 = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, elemental)
        responder_onyria(g, elegir=[holmes.uid])
        self.assertIs(m1.zona, Zone.CEMENTERIO)
        self.assertIs(m2.zona, Zone.CEMENTERIO)
        self.assertIs(m3.zona, Zone.CEMENTERIO)
        self.assertIs(holmes.zona, Zone.MANO)
        self.assertIs(elemental.zona, Zone.DESTIERRO)

    def test_c3110_descarta_tres_y_busca_holmes(self):
        self._probar_elemental(3110)

    def test_c3209_descarta_tres_y_busca_holmes(self):
        self._probar_elemental(3209)

    # ----------------------------------------------------------- 3124/3223
    def _probar_mycroft(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        g = partida_onyria(1)
        mycroft = colocar_onyria(g, P0, numero, Zone.MANO)
        holmes = colocar_onyria(g, P0, 3002, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        tope = colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        jugar_onyria(g, mycroft)
        responder_onyria(g, opcion="rival", elegir=[holmes.uid])
        self.assertIs(holmes.zona, Zone.MANO)
        self.assertIs(tope.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.tipo_efectivo(tope).value, "Aliado")
        self.assertEqual(g.fuerza_efectiva(tope), 2)
        self.assertEqual(tope.controller, P0)
        self.assertTrue(C.silenciada(g, tope))

    def _probar_mycroft_busca(self, numero):
        g = partida_onyria(1)
        mycroft = colocar_onyria(g, P0, numero, Zone.MANO)
        holmes = colocar_onyria(g, P0, 3002, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        jugar_onyria(g, mycroft)
        responder_onyria(g, elegir=[holmes.uid])
        self.assertIs(holmes.zona, Zone.MANO)

    def test_c3124_busca_holmes_y_convierte_tope(self):
        self._probar_mycroft(3124)

    def test_c3124_busca_holmes_en_el_castillo(self):
        self._probar_mycroft_busca(3124)

    def test_c3223_busca_holmes_y_convierte_tope(self):
        self._probar_mycroft(3223)

    def test_c3223_busca_holmes_en_el_castillo(self):
        self._probar_mycroft_busca(3223)


if __name__ == "__main__":
    unittest.main()
