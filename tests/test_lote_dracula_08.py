"""Lote 7 de la edicion Dracula.

* #1181 DHAMPIR FEROCE — Furia; al entrar o salir Roba dos y el oponente Bota
  tres; al atacar hasta dos Aliados son inmunes a efectos oponentes por el
  turno.
* #1084 CEMENTERIO DE KINGSTEAD — Exhumar; ETB opcional convierte una carta en
  una del mismo tipo sin habilidad hasta tu proximo turno; al comenzar tu turno
  puede Destruirse para que el oponente Bote tres.
* #1220 PNYX — Exhumar; ETB baraja una carta de coste 2 o menos y roba; una vez
  por turno hasta una carta en juego y hasta una del Cementerio/Destierro
  pierden su habilidad hasta tu proximo turno.
* #1110 PATRULLA NOCTURNA — Furia; ETB opcional busca un Arma; tus Aliados
  pueden portar un Arma adicional y ganan 1 de Fuerza.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
ORO = 1129
ARMA = 1082            # Rifle Winchester
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class DhampirFeroce1181(PlantillaDracula):
    def test_c1181_entrada_del_catalogo(self):
        e = self.assert_entrada(1181, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida", "ataque"])
        ataque = e["programa"][2]
        self.assertEqual(ataque["pasos"][0]["params"]["estado"],
                         "inmune_oponentes")

    def test_c1181_etb_roba_dos_y_oponente_bota_tres(self):
        g = partida_dracula(118101)
        con_castillo(g, P0, 4, excluir=(1181,))
        con_castillo(g, P1, 5)
        c = colocar_dracula(g, P0, 1181, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)

    def test_c1181_salida_roba_dos_y_oponente_bota_tres(self):
        g = partida_dracula(118102)
        con_castillo(g, P0, 4, excluir=(1181,))
        con_castillo(g, P1, 5)
        c = colocar_dracula(g, P0, 1181, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(c)
        from myl.engine import efectos as E
        E.destruir(g, P0, 1, carta=c.uid, a="propio")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)

    def test_c1181_al_atacar_hasta_dos_aliados_inmunes(self):
        g = partida_dracula(118103)
        c = colocar_dracula(g, P0, 1181, Zone.LINEA_DEFENSA)
        a = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        c.turno_entrada_juego = g.state.turno - 1
        g.registrar_habilidades_de(c)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([c.uid])
        responder_dracula(g, elegir=[a.uid, b.uid])
        self.assertTrue(estado_temporal(a, "inmune_oponentes"))
        self.assertTrue(estado_temporal(b, "inmune_oponentes"))


class Kingstead1084(PlantillaDracula):
    def test_c1084_entrada_del_catalogo(self):
        e = self.assert_entrada(1084, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_turno"])
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["duracion"],
                         "proximo_turno")

    def test_c1084_etb_convierte_una_carta_sin_habilidad(self):
        g = partida_dracula(108401)
        victima = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo = colocar_dracula(g, P0, 1084, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(castillo)
        g._registrar_y_disparar_etb(castillo)
        responder_dracula(g, elegir=[victima.uid])
        self.assertTrue(C.silenciada(g, victima))

    def test_c1084_al_comenzar_el_turno_se_destruye_y_bota_tres(self):
        g = partida_dracula(108402)
        con_castillo(g, P1, 5)
        k = colocar_dracula(g, P0, 1084, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(k)
        g._disparar_ventana("comienzo_turno")
        responder_dracula(g, aceptar=True)
        self.assertIs(k.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)


class Pnyx1220(PlantillaDracula):
    def test_c1220_entrada_del_catalogo(self):
        e = self.assert_entrada(1220, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        (act,) = e["activadas"]
        self.assertEqual([r["clave"] for r in act["objetivos_declaracion"]],
                         ["en_juego", "fuera"])
        for paso in act["programa"]:
            self.assertEqual(paso["params"]["duracion"], "proximo_turno")

    def test_c1220_etb_baraja_coste_2_y_roba(self):
        g = partida_dracula(122001)
        con_castillo(g, P0, 5, excluir=(1220,))
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)   # coste 2
        pnyx = colocar_dracula(g, P0, 1220, Zone.MANO)
        jugar_dracula(g, pnyx)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c1220_activada_silencia_una_en_juego_y_una_fuera(self):
        g = partida_dracula(122002)
        pnyx = colocar_dracula(g, P0, 1220, Zone.LINEA_APOYO)
        en_juego = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        en_cementerio = poner(g, P1, ALIADO, Zone.CEMENTERIO)
        activar_dracula(g, pnyx, 0, en_juego.uid, en_cementerio.uid)
        self.assertTrue(C.silenciada(g, en_juego))
        self.assertTrue(C.silenciada(g, en_cementerio))


class PatrullaNocturna1110(PlantillaDracula):
    def test_c1110_entrada_del_catalogo(self):
        e = self.assert_entrada(1110, completo_carta=True)
        self.assertTrue(e["programa"][0]["opcional"])
        cont = e["continuas"][0]
        self.assertEqual([ef["tipo"] for ef in cont["efectos"]],
                         ["capacidad_armas", "fuerza"])

    def test_c1110_etb_busca_un_arma(self):
        g = partida_dracula(111001)
        arma = poner(g, P0, ARMA, Zone.CEMENTERIO)
        c = colocar_dracula(g, P0, 1110, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, opcion="cementerio_propio",
                          elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1110_ataque_busca_en_cementerio_con_nueva_copia(self):
        from myl.engine.timing import TP
        from myl.engine import Action
        for misma_vuelta in (False, True):
            with self.subTest(misma_vuelta=misma_vuelta):
                g = partida_dracula(111003)
                arma = poner(g, P0, ARMA, Zone.CEMENTERIO)
                segunda = poner(g, P0, ARMA, Zone.CEMENTERIO)
                c = colocar_dracula(g, P0, 1110, Zone.MANO)
                jugar_dracula(g, c)
                responder_dracula(g, opcion="cementerio_propio",
                                  elegir=[arma.uid])
                self.assertIs(arma.zona, Zone.MANO)
                if not misma_vuelta:
                    g.state.turno += 2
                g.state.tp = TP.DECLARAR_ATAQUE
                version = g.state.identidad_copia(c)
                g.aplicar(Action.atacar([c.uid]))
                self.assertNotEqual(g.state.identidad_copia(c), version)
                responder_dracula(g, opcion="cementerio_propio",
                                  elegir=[segunda.uid])
                self.assertIs(segunda.zona, Zone.MANO)

    def test_c1110_aliados_portan_arma_adicional_y_ganan_1(self):
        g = partida_dracula(111002)
        c = colocar_dracula(g, P0, 1110, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(otro.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(otro), base + 1)
        self.assertEqual(g.capacidad_armas(otro), 2)
        self.assertEqual(
            g.fuerza_efectiva(c), g.db.get(c.def_id).fuerza + 1)


if __name__ == "__main__":
    unittest.main()
