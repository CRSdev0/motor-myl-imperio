"""Lote 01 de Onyria (F0): reimpresiones exactas, 8 disenos.

* 3322 Invocar Anfibios (Vigilantes #195)
* 3306 Hem Hem Real (Vigilantes #223)
* 3294 Santa Diestra (Vigilantes #211)
* 3301 Guitarra Morisca (Vigilantes #218)
* 3278 Nanna (Dracula #1172)
* 3309 Hidromiel (Vigilantes #226)
* 3383 Dragon Dorado (Libertadores #2246)
* 3297 Carro de Sol (Vigilantes #214)

Los programas se reutilizan de la entrada ya probada de la edicion de origen;
aqui se comprueba que la copia carga y resuelve sus clausulas con el catalogo
de Onyria.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_INDESTRUCTIBLE,
)
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, def_de_onyria, entrada_de_onyria,
    eventos_onyria, partida_onyria, poner_oro_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3265  # Aliado Dragon 2/2 inerte de relleno


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria01(unittest.TestCase):
    # ------------------------------------------------------------ 3322
    def test_c3322_cancela_habilidad_de_otra_carta(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        anfibios = colocar_onyria(g, P0, 3322, Zone.MANO)
        _oro(g, P0, 1)
        _activo(g, P1)
        acts = [a for a in g.acciones_legales(P1) if a.uid == hem.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == anfibios.uid]
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        responder_onyria(g)
        self.assertIs(anfibios.zona, Zone.CEMENTERIO)
        self.assertEqual(
            len(eventos_onyria(g, "habilidad_cancelada")), 1)
        self.assertTrue(eventos_onyria(g, "mostrar_resuelto"))

    def test_c3322_estructura_cancela_zonas_cualquiera(self):
        r = entrada_de_onyria(3322)["resolucion_talisman"]
        self.assertEqual(r["respuesta"], {"categoria": "cancelar"})
        self.assertEqual(r["objetivos_declaracion"][0]["clase"],
                         "habilidad_en_curso")
        self.assertEqual(r["objetivos_declaracion"][0]["zonas_fuente"],
                         "cualquiera")
        self.assertEqual([p["v"] for p in r["programa"]],
                         ["mostrar", "cancelar"])

    # ------------------------------------------------------------ 3306
    def test_c3306_un_aliado_no_hace_dano_de_combate(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P0, 3306, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, hem, 0, aliado.uid)
        self.assertTrue(any(
            e.clave == "dano_combate" and e.datos.get("modo") == "anula"
            for e in aliado.efectos_temporales))

    def test_c3306_subir_para_robar_dos_y_dar_dos(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P0, 3306, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, hem, 1, aliado.uid)
        self.assertIs(hem.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)

    # ------------------------------------------------------------ 3294
    def test_c3294_anula_jugada_sin_pagar_su_coste(self):
        e = entrada_de_onyria(3294)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["respuesta"],
                         {"categoria": "anular", "sin_pagar_coste": True})
        self.assertEqual(act["programa"], [{"v": "anular"}])

    def test_c3294_sin_jugada_gratuita_no_se_ofrece(self):
        g = partida_onyria(1)
        santa = colocar_onyria(g, P0, 3294, Zone.RESERVA_ORO)
        acts = [a for a in g.acciones_legales(P0) if a.uid == santa.uid]
        self.assertEqual(acts, [])

    # ------------------------------------------------------------ 3301
    def test_c3301_destruir_para_suprimir_todo_el_dano(self):
        g = partida_onyria(1)
        guitarra = colocar_onyria(g, P0, 3301, Zone.RESERVA_ORO)
        activar_onyria(g, guitarra, 0)
        self.assertIs(guitarra.zona, Zone.CEMENTERIO)
        self.assertTrue(g.state.jugadores[P0].supresiones_dano)

    def test_c3301_desterrar_del_cementerio_baraja_tres(self):
        g = partida_onyria(1)
        guitarra = colocar_onyria(g, P0, 3301, Zone.CEMENTERIO)
        cartas = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                  for _ in range(4)]
        activar_onyria(g, guitarra, 1, *[c.uid for c in cartas[:3]])
        self.assertIs(guitarra.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 3)

    # ------------------------------------------------------------ 3278
    def test_c3278_unica_y_desterrarse_para_anular_talisman(self):
        e = entrada_de_onyria(3278)
        self.assertTrue(def_de_onyria(3278).es_unica)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["respuesta"],
                         {"categoria": "anular", "filtro": "talisman"})
        self.assertEqual(act["objetivos_declaracion"][0]["clase"],
                         "jugada_en_curso")
        self.assertEqual(act["objetivos_declaracion"][0]["de"], "rival")
        self.assertEqual(act["objetivos_declaracion"][0]["filtro"],
                         "talisman")

    # ------------------------------------------------------------ 3309
    def test_c3309_etb_baraja_tres_de_un_cementerio_y_roba_dos(self):
        g = partida_onyria(1)
        hidromiel = colocar_onyria(g, P0, 3309, Zone.MANO)
        en_cementerio = [colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
                         for _ in range(4)]
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        poner_oro_onyria(g, hidromiel)
        responder_onyria(g, elegir=[c.uid for c in en_cementerio[:3]])
        self.assertIs(hidromiel.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)

    def test_c3309_estructura_etb(self):
        p = entrada_de_onyria(3309)["programa"][0]["pasos"]
        self.assertEqual(p[0]["v"], "barajar")
        self.assertEqual(p[0]["params"]["de"], "elegir")
        self.assertEqual(p[1]["v"], "robar")

    # ------------------------------------------------------------ 3383
    def test_c3383_unica_destierro_y_baraja_tantas_como_coste(self):
        e = entrada_de_onyria(3383)
        self.assertTrue(def_de_onyria(3383).es_unica)
        self.assertEqual(e["destino_final"], "destierro")
        self.assertEqual(e["resolucion_talisman"]["respuesta"],
                         {"categoria": "anular"})
        baraja = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(baraja["v"], "barajar")
        self.assertEqual(baraja["params"]["n"]["tipo"], "coste_carta")

    # ------------------------------------------------------------ 3297
    def test_c3297_aliado_coste_2_gana_furia(self):
        g = partida_onyria(1)
        carro = colocar_onyria(g, P0, 3297, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, carro, 0, aliado.uid)
        self.assertTrue(keywords_efectivas(aliado) & KW_FURIA)

    def test_c3297_aliado_coste_2_gana_indestructible(self):
        g = partida_onyria(1)
        carro = colocar_onyria(g, P0, 3297, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, carro, 1, aliado.uid)
        self.assertTrue(keywords_efectivas(aliado) & KW_INDESTRUCTIBLE)
        self.assertFalse(keywords_efectivas(aliado) & KW_FURIA)

    def test_c3297_desterrarlo_para_desterrar_coste_2(self):
        g = partida_onyria(1)
        carro = colocar_onyria(g, P0, 3297, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, carro, 3, objetivo.uid)
        self.assertIs(carro.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
