"""Lote 21 de Onyria (F2): nivel medio.

* 3074 Paris.
* 3081 Pulpo Colosal.
* 3089 Bokrug.
* 3097 Corsario Negro.
* 3115 Pegana.
* 3274 Dis Pater (parcial).
* 3277 Orcus (parcial).
* 3311 Caperucita Roja.
* 3188 / 3196 / 3214 variantes Foil de Bokrug, Corsario Negro y Pegana.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR, KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
BOKRUG = 3089
PULPO = 3081
PULPO_FOIL = 3180
CORSARIO = 3097
CAPERUCITA = 3311
ALIADO = 3052          # Nodens, 2/2 sin programa
ALIADO_1 = 3128        # Tormenta Feroz, coste 1
ALIADO_2 = 3005        # Peter Pan, coste 2
ALIADO_3 = 3129        # Gente Reptil, coste 3
GUERRERO = 3023        # Hook, Guerrero coste 1
GUERRERO_2 = 3055      # Ahab, Guerrero coste 1


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class LoteOnyria21(unittest.TestCase):
    # ------------------------------------------------------------ 3089 / 3188
    def _probar_bokrug_coste(self, num):
        g = partida_onyria(1)
        bokrug = colocar_onyria(g, P0, num, Zone.MANO)
        base = def_de_onyria(num).coste_oro
        self.assertEqual(g.coste_efectivo(bokrug, jugador=P0), base)
        colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(bokrug, jugador=P0), base - 1)
        colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(bokrug, jugador=P0), base - 2)

    def _probar_bokrug_activada(self, num):
        g = partida_onyria(1)
        bokrug = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g)
        activar_onyria(g, bokrug, 0, aliado.uid)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)
        self.assertEqual(g.destino_dano_combate(aliado), "destierro")
        self.assertFalse(activaciones_onyria(g, bokrug, P0))

    def test_c3089_reduce_por_aliado_de_coste_tres(self):
        self._probar_bokrug_coste(BOKRUG)

    def test_c3089_activada_furia_y_dano_al_destierro(self):
        self._probar_bokrug_activada(BOKRUG)

    def test_c3188_reduce_por_aliado_de_coste_tres(self):
        self._probar_bokrug_coste(3188)

    def test_c3188_activada_furia_y_dano_al_destierro(self):
        self._probar_bokrug_activada(3188)

    # ------------------------------------------------------------ 3081 / 3180
    def _probar_pulpo(self, num):
        g = partida_onyria(1)
        pulpo = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        a = colocar_onyria(g, P0, ALIADO_1, Zone.CEMENTERIO)
        b = colocar_onyria(g, P0, GUERRERO, Zone.CEMENTERIO)
        otro = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        _activo(g, P0)
        self.assertTrue(C.keywords_con_auras(g, pulpo) & KW_FURIA)
        relleno_onyria(g, P0, Zone.MANO, 5)
        self.assertEqual(activaciones_onyria(g, pulpo, P0), [])
        g.state.jugadores[P0].mano.clear()
        self.assertTrue(activaciones_onyria(g, pulpo, P0))
        activar_onyria(g, pulpo, 0, a.uid, b.uid)
        self.assertTrue(C.keywords_con_auras(g, a) & KW_EXHUMAR)
        self.assertTrue(C.keywords_con_auras(g, b) & KW_EXHUMAR)
        self.assertFalse(C.keywords_con_auras(g, otro) & KW_EXHUMAR)
        self.assertTrue(estado_temporal(pulpo, "no_cancelable"))
        self.assertEqual(activaciones_onyria(g, pulpo, P0), [])

    def test_c3081_furia_y_condicion_mano(self):
        self._probar_pulpo(PULPO)

    def test_c3180_furia_y_condicion_mano(self):
        self._probar_pulpo(PULPO_FOIL)

    # ------------------------------------------------------------ 3097 / 3196
    def _probar_corsario_etb(self, num):
        g = partida_onyria(1)
        corsario = colocar_onyria(g, P0, num, Zone.MANO)
        g1 = colocar_onyria(g, P0, GUERRERO, Zone.CASTILLO)
        g2 = colocar_onyria(g, P0, GUERRERO_2, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, corsario)
        self.assertIs(g1.zona, Zone.MANO)
        self.assertIs(g2.zona, Zone.MANO)

    def _probar_corsario_activada(self, num):
        g = partida_onyria(1)
        corsario = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        for _ in range(2):
            oro = colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
            neutralizar_onyria(g, def_de_onyria(3306))
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, corsario, 0)
        self.assertIs(corsario.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)

    def test_c3097_etb_muestra_dos_guerreros(self):
        self._probar_corsario_etb(CORSARIO)

    def test_c3097_activada_se_destruye_y_bota_oros_rivales(self):
        self._probar_corsario_activada(CORSARIO)

    def test_c3196_etb_muestra_dos_guerreros(self):
        self._probar_corsario_etb(3196)

    def test_c3196_activada_se_destruye_y_bota_oros_rivales(self):
        self._probar_corsario_activada(3196)

    # ------------------------------------------------------------ 3311
    def test_c3311_etb_busca_y_juega_aliado_de_coste_uno(self):
        g = partida_onyria(1)
        caperucita = colocar_onyria(g, P0, CAPERUCITA, Zone.MANO)
        barato = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        jugar_onyria(g, caperucita)
        responder_onyria(g, elegir=[barato.uid])
        self.assertIs(barato.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(barato.controller, P0)

    def test_c3311_activada_destierra_mano_y_baraja(self):
        g = partida_onyria(1)
        caperucita = colocar_onyria(g, P0, CAPERUCITA, Zone.LINEA_DEFENSA)
        pago = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        objetivo = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        cem = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
               for _ in range(3)]
        _activo(g)
        activar_onyria(g, caperucita, 0, objetivo.uid, *[c.uid for c in cem[:2]])
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)
        self.assertFalse(activaciones_onyria(g, caperucita, P0))

    # ------------------------------------------------------------ 3274
    def test_c3274_vigilia_baraja_aliado_oponente_con_tres_desterrados(self):
        g = partida_onyria(1)
        dis = colocar_onyria(g, P0, 3274, Zone.LINEA_DEFENSA)
        victima = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        for num in (3052, 3012, 3155):
            colocar_onyria(g, P0, num, Zone.DESTIERRO)
        _activo(g)
        activar_onyria(g, dis, 0)
        self.assertIs(victima.zona, Zone.CASTILLO)

    def test_c3274_salida_si_seis_desterrados_purifica(self):
        # Texto impreso: CUANDO SEA DESTRUIDO, no desterrado ni barajado.
        # La fuente destruida queda en Cementerio si no se selecciona.
        for j in (P0, P1):
            with self.subTest(j=j):
                g = partida_onyria(1 + j)
                dis = colocar_onyria(g, j, 3274, Zone.LINEA_DEFENSA)
                for num in (3052, 3012, 3155, 3129, 3005, 3128):
                    colocar_onyria(g, j, num, Zone.DESTIERRO)
                cem = [colocar_onyria(g, j, ALIADO, Zone.CEMENTERIO)
                       for _ in range(3)]
                _activo(g, j)
                g.destruir(dis)
                responder_onyria(g, elegir=[c.uid for c in cem], aceptar=True)
                self.assertTrue(all(c.zona is not Zone.CEMENTERIO for c in cem))
                self.assertIs(dis.zona, Zone.CEMENTERIO)
                self.assertEqual(list(g.state.jugadores[j].zona(Zone.CEMENTERIO)), [dis])

    def test_c3274_desterrado_si_seis_no_dispara(self):
        for j in (P0, P1):
            with self.subTest(j=j):
                g = partida_onyria(1 + j)
                dis = colocar_onyria(g, j, 3274, Zone.LINEA_DEFENSA)
                for num in (3052, 3012, 3155, 3129, 3005, 3128):
                    colocar_onyria(g, j, num, Zone.DESTIERRO)
                cem = [colocar_onyria(g, j, ALIADO, Zone.CEMENTERIO)
                       for _ in range(3)]
                _activo(g, j)
                g.desterrar_varias([dis])
                self.assertFalse(g.elecciones)
                self.assertIs(dis.zona, Zone.DESTIERRO)
                self.assertEqual(list(g.state.jugadores[j].zona(Zone.CEMENTERIO)), cem)

    # ------------------------------------------------------------ 3277
    def test_c3277_etb_destierra_del_castillo_rival_por_sombras(self):
        g = partida_onyria(1)
        orcus = colocar_onyria(g, P0, 3277, Zone.MANO)
        for num in (3026, 3064):
            sombra = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
            neutralizar_onyria(g, def_de_onyria(num))
        castillo = [colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
                    for _ in range(5)]
        jugar_onyria(g, orcus)
        responder_onyria(g, elegir=[c.uid for c in castillo[:3]])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 3)

    def test_c3277_vigilia_oponente_destierra_dos_del_tope(self):
        g = partida_onyria(1)
        orcus = colocar_onyria(g, P0, 3277, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, orcus, 0)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 2)
        self.assertFalse(activaciones_onyria(g, orcus, P0))

    def test_c3277_unica_y_exhumar_impresas(self):
        e = entrada_de_onyria(3277)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["limites"][0]["tipo"], "controlar_copias")
        g = partida_onyria(1)
        orcus = colocar_onyria(g, P0, 3277, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, orcus) & KW_EXHUMAR)

    # ------------------------------------------------------------ 3074
    def test_c3074_busca_oro_sin_habilidad_en_castillo(self):
        e = entrada_de_onyria(3074)
        self.assertTrue(e["completo_carta"])
        paso = e["activadas"][0]["programa"][0]
        self.assertEqual(paso["v"], "buscar")
        self.assertEqual(paso["params"]["filtro"], "oro_sin_habilidad")
        g = partida_onyria(1)
        paris = colocar_onyria(g, P0, 3074, Zone.LINEA_DEFENSA)
        for _ in range(3):
            # Todos los Oros impresos de Onyria tienen caja de texto, asi que
            # la busqueda estricta no encuentra candidatas.
            colocar_onyria(g, P0, 3014, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, paris, 0)
        self.assertEqual(g.state.jugadores[P0].zona(Zone.ORO_PAGADO), [])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 3)
        self.assertFalse([a for a in activaciones_onyria(g, paris, P0)
                          if a.objetivo == 0])

    def test_c3074_pone_en_tope_y_sube_dos_del_fondo(self):
        e = entrada_de_onyria(3074)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["activadas"][1]["limite"], "en_tu_turno")
        g = partida_onyria(1)
        paris = colocar_onyria(g, P0, 3074, Zone.LINEA_DEFENSA)
        h1 = colocar_onyria(g, P0, 3052, Zone.MANO)
        h2 = colocar_onyria(g, P0, 3005, Zone.MANO)
        c1 = colocar_onyria(g, P0, 3128, Zone.CASTILLO)
        c2 = colocar_onyria(g, P0, 3129, Zone.CASTILLO)
        c3 = colocar_onyria(g, P0, 3023, Zone.CASTILLO)
        _activo(g, P0)
        acc = [a for a in activaciones_onyria(g, paris, P0)
               if a.objetivo == 1]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((h1.uid,)))
        responder_onyria(g)
        self.assertIs(h1.zona, Zone.CASTILLO)
        self.assertIs(h2.zona, Zone.MANO)
        self.assertIs(c3.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.MANO)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertEqual(list(g.state.jugadores[P0].castillo), [h1, c1])
        self.assertFalse([a for a in activaciones_onyria(g, paris, P0)
                          if a.objetivo == 1])

    def test_c3074_permite_arma_o_totem_en_vigilia_oponente(self):
        e = entrada_de_onyria(3074)
        self.assertTrue(e["completo_carta"])
        ventanas = [ef.get("ventana") for c in e["continuas"]
                    for ef in c["efectos"] if ef.get("tipo") == "permite_jugar"]
        self.assertEqual(ventanas, ["vigilia_oponente", "vigilia_oponente"])
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3074, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, 3005, Zone.LINEA_DEFENSA)  # portador legal
        arma = colocar_onyria(g, P0, 3114, Zone.MANO)
        totem = colocar_onyria(g, P0, 3287, Zone.MANO)
        aliado = colocar_onyria(g, P0, 3052, Zone.MANO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.primer_turno = False
        g.state.tp = TP.INICIO_DE_VIGILIA
        _oro(g, P0, 2)
        g.auto_avanzar()
        self.assertEqual(g.state.ventana_fase, "vigilia_inicio")
        jugables = {a.uid for a in g.acciones_legales(P0)
                    if a.tipo.name == "JUGAR_CARTA"}
        self.assertIn(arma.uid, jugables)
        self.assertIn(totem.uid, jugables)
        self.assertNotIn(aliado.uid, jugables)

    def test_c3081_parcial(self):
        self.assertTrue(entrada_de_onyria(3081)["completo_carta"])

    # ------------------------------------------------------------ 3115
    def _probar_pegana_estatica(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertEqual(e["momentos_jugar"],
                         ["cualquier_fase", "cualquier_fase_oponente"])
        g = partida_onyria(1)
        pegana = colocar_onyria(g, P0, num, Zone.MANO)
        base = def_de_onyria(num).coste_oro
        _activo(g, P0)
        self.assertEqual(g.coste_efectivo(pegana, jugador=P0), base)
        _activo(g, P1)
        self.assertEqual(g.coste_efectivo(pegana, jugador=P0), base - 1)

    def _probar_pegana_prohibe(self, num):
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        en_cem = colocar_onyria(g, P1, 3013, Zone.CEMENTERIO)
        copia = colocar_onyria(g, P1, 3013, Zone.MANO)
        _activo(g, P1)
        _oro(g, P1, def_de_onyria(3013).coste_oro or 0)
        self.assertFalse(g.puede_jugar_carta(P1, copia)[0])
        self.assertIs(en_cem.zona, Zone.CEMENTERIO)

    def _probar_pegana_permite(self, num):
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
        copia = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _activo(g, P1)
        _oro(g, P1, def_de_onyria(ALIADO).coste_oro or 0)
        self.assertTrue(g.puede_jugar_carta(P1, copia)[0])

    def test_c3115_no_anulable_y_reduce_en_turno_oponente(self):
        self._probar_pegana_estatica(3115)

    def test_c3115_prohibe_no_aliado_con_nombre_en_cementerio(self):
        self._probar_pegana_prohibe(3115)

    def test_c3115_permite_aliado_con_nombre_en_cementerio(self):
        self._probar_pegana_permite(3115)

    def test_c3214_no_anulable_y_reduce_en_turno_oponente(self):
        self._probar_pegana_estatica(3214)

    def test_c3214_prohibe_no_aliado_con_nombre_en_cementerio(self):
        self._probar_pegana_prohibe(3214)

    def test_c3214_permite_aliado_con_nombre_en_cementerio(self):
        self._probar_pegana_permite(3214)



if __name__ == "__main__":
    unittest.main()
