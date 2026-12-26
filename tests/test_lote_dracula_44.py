"""Lote 43 de la edicion Dracula: #1011 y #1210.

* #1011 JONATHAN HARKER - Vigilia: Baraja un Arma propia de coste 1+ para
  jugar un Arma de coste 1+ de Mano/Cementerio con -1 (min. 0); una vez por
  turno, Destruye un Aliado propio para Anular un Arma o Totem.
* #1210 DAGA RITUAL - Exhumar; el portador gana 2 de Fuerza, Furia y su dano
  de combate va al Destierro; al hacer dano de combate, elige entre un Oro del
  Destierro rival a tu Oro Pagado o buscar un Aliado y un Arma del Castillo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula, uids,
)
from myl.engine import Action, continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
HARKER = 1011
DAGA = 1210
ALIADO2 = 1152          # Aliado 2/2 inerte
ARMA1 = 1082            # Rifle Winchester, coste 1
ARMA2 = 1047            # Revolver Webley, coste 2
TOTEM1 = 1048           # Abadia de Carfax, coste 1
ORO = 1129


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def en_vigilia(g, jugador=0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def activaciones(g, fuente, jugador):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


class JonathanHarker1011(PlantillaDracula):
    def test_c1011_entrada_del_catalogo(self):
        e = self.assert_entrada(HARKER, completo_carta=True)
        claves = [a["clave"] for a in e["activadas"]]
        self.assertEqual(claves,
                         ["activada:harker_baraja_arma_juega_arma",
                          "activada:harker_destruye_aliado_anula"])
        self.assertEqual(e["activadas"][0]["coste"]["filtro"],
                         "arma_coste_1_o_mas")
        self.assertEqual([o["id"] for o in e["activadas"][1]["opciones"]],
                         ["arma", "totem"])

    def test_c1011_baraja_arma_y_juega_otra_con_reduccion(self):
        g = partida_dracula(101101)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        en_juego = colocar_dracula(g, P0, ARMA1, Zone.LINEA_APOYO)
        en_mano = colocar_dracula(g, P0, ARMA2, Zone.MANO)
        en_vigilia(g, P0)
        g.state.oro_de_prueba(P0)       # coste 2 - 1 = 1
        (acc,) = [a for a in activaciones(g, harker, P0)
                  if a.objetivo == 0]
        g.aplicar(acc)
        responder_dracula(g, elegir=[en_mano.uid])
        self.assertIs(en_juego.zona, Zone.CASTILLO)
        self.assertIs(en_mano.zona, Zone.LINEA_APOYO)
        pagos = eventos_dracula(g, "coste_pagado")
        self.assertEqual(pagos[-1].datos["coste"], 1)

    def test_c1011_no_se_ofrece_sin_arma_en_juego(self):
        g = partida_dracula(101102)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        colocar_dracula(g, P0, ARMA2, Zone.MANO)
        en_vigilia(g, P0)
        g.state.oro_de_prueba(P0)
        self.assertFalse([a for a in activaciones(g, harker, P0)
                          if a.objetivo == 0])

    def test_c1011_sin_arma_que_jugar_no_puede_pagar(self):
        g = partida_dracula(101103)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        en_juego = colocar_dracula(g, P0, ARMA1, Zone.LINEA_APOYO)
        en_vigilia(g, P0)
        g.state.oro_de_prueba(P0)
        self.assertFalse([a for a in activaciones(g, harker, P0)
                          if a.objetivo == 0])
        self.assertIs(en_juego.zona, Zone.LINEA_APOYO)
        self.assertEqual(list(uids(g.state.jugadores[P0].zona(Zone.ORO_PAGADO))), [])

    def test_c1011_minimo_cero(self):
        g = partida_dracula(101104)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        colocar_dracula(g, P0, ARMA1, Zone.LINEA_APOYO)
        en_mano = colocar_dracula(g, P0, ARMA1, Zone.MANO)   # coste 1
        en_vigilia(g, P0)                                    # sin Oro
        (acc,) = [a for a in activaciones(g, harker, P0)
                  if a.objetivo == 0]
        g.aplicar(acc)
        responder_dracula(g, elegir=[en_mano.uid])
        self.assertIs(en_mano.zona, Zone.LINEA_APOYO)
        self.assertEqual(eventos_dracula(g, "coste_pagado")[-1].datos["coste"],
                         0)

    def test_c1011_una_vez_por_turno(self):
        g = partida_dracula(101105)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        colocar_dracula(g, P0, ARMA1, Zone.LINEA_APOYO)
        en_mano = colocar_dracula(g, P0, ARMA2, Zone.MANO)
        en_vigilia(g, P0)
        g.state.oro_de_prueba(P0)
        (acc,) = [a for a in activaciones(g, harker, P0)
                  if a.objetivo == 0]
        g.aplicar(acc)
        responder_dracula(g, elegir=[en_mano.uid])
        self.assertFalse([a for a in activaciones(g, harker, P0)
                          if a.objetivo == 0])

    def test_c1011_destruye_aliado_para_anular_arma(self):
        g = partida_dracula(101106)
        harker = colocar_dracula(g, P1, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA1, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        (acc,) = activaciones(g, harker, P1)
        g.aplicar(acc)
        responder_dracula(g)
        self.assertIs(harker.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos_dracula(g, "jugada_anulada")), 1)

    def test_c1011_destruye_aliado_para_anular_totem(self):
        g = partida_dracula(101107)
        harker = colocar_dracula(g, P1, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        totem = poner(g, P0, TOTEM1, Zone.MANO)
        jugar_dracula(g, totem)
        (acc,) = activaciones(g, harker, P1)
        g.aplicar(acc)
        responder_dracula(g)
        self.assertIs(harker.zona, Zone.CEMENTERIO)
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos_dracula(g, "jugada_anulada")), 1)

    def test_c1011_no_anula_aliado(self):
        g = partida_dracula(101108)
        harker = colocar_dracula(g, P1, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        aliado = poner(g, P0, ALIADO2, Zone.MANO)
        jugar_dracula(g, aliado)
        self.assertFalse(activaciones(g, harker, P1))

    def test_c1011_no_se_ofrece_sin_jugada_en_curso(self):
        g = partida_dracula(101109)
        harker = colocar_dracula(g, P1, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        en_vigilia(g, P1)
        self.assertFalse(activaciones(g, harker, P1))


class DagaRitual1210(PlantillaDracula):
    def test_c1210_entrada_del_catalogo(self):
        self.assert_entrada(DAGA, completo_carta=True)

    def test_c1210_portador_gana_fuerza_furia_y_destierro(self):
        g = partida_dracula(121001)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        daga = colocar_dracula(g, P0, DAGA, Zone.LINEA_APOYO)
        base = g.fuerza_efectiva(portador)
        portador.armas.append(daga.uid)
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False) & KW_FURIA)
        self.assertEqual(g.destino_dano_combate(portador), "destierro")

    def test_c1210_sin_portador_no_aplica(self):
        g = partida_dracula(121002)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, DAGA, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(portador), 2)
        self.assertFalse(
            C.keywords_con_auras(g, portador, registrar=False) & KW_FURIA)
        self.assertEqual(g.destino_dano_combate(portador), "cementerio")

    def test_c1210_dano_combate_oro_del_destierro_rival(self):
        g = partida_dracula(121003)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        daga = colocar_dracula(g, P0, DAGA, Zone.LINEA_APOYO)
        portador.armas.append(daga.uid)
        g.registrar_habilidades_de(daga)
        oro = poner(g, P1, ORO, Zone.DESTIERRO)
        g.disparar_evento_lote("dano_combate", [daga])
        responder_dracula(g, opcion="oro")
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro.controller, P0)

    def test_c1210_blanco_oro_capturado_antes_respuesta_y_sin_redirigir(self):
        for jugador in (P0, P1):
            with self.subTest(jugador=jugador):
                rival = 1 - jugador
                g = partida_dracula(121077 + jugador)
                g.modo_ventana_respuesta = "siempre"
                g.state.turno_de = g.state.activo = jugador
                g.state.inactivo = rival
                portador = poner(g, jugador, ALIADO2, Zone.LINEA_DEFENSA)
                daga = colocar_dracula(g, jugador, DAGA, Zone.LINEA_APOYO)
                portador.armas.append(daga.uid)
                g.registrar_habilidades_de(daga)
                objetivo = poner(g, rival, 1014, Zone.DESTIERRO)
                otro = poner(g, rival, 1019, Zone.DESTIERRO)
                propio = poner(g, jugador, ORO, Zone.DESTIERRO)
                no_oro = poner(g, rival, ALIADO2, Zone.DESTIERRO)
                g.disparar_evento_lote("dano_combate", [daga])
                objetivos = []
                for _ in range(18):
                    self.assertTrue(g.elecciones)
                    e = g.elecciones[0]
                    if e.tipo.value == "respuesta":
                        self.assertTrue(objetivos, "Abrió D antes de capturar el Oro.")
                        break
                    if e.tipo.value == "opcion":
                        self.assertIn("oro", e.opciones)
                        g.aplicar(Action.elegir_opcion("oro"))
                    elif objetivo.uid in e.candidatos:
                        self.assertEqual(set(e.candidatos), {objetivo.uid, otro.uid})
                        objetivos.append(objetivo.uid)
                        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
                    else:
                        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
                else:
                    self.fail("No apareció la ventana de respuesta.")
                m = g._marco_por_id(g.elecciones[0].marco)
                self.assertEqual([r["uid"] for r in m.objetivos], [objetivo.uid])
                g.state.mover(objetivo, Zone.CEMENTERIO, razon="sonda_caducidad")
                responder_dracula(g, opcion="oro")
                self.assertIs(objetivo.zona, Zone.CEMENTERIO)
                self.assertTrue(all(c.zona is Zone.DESTIERRO for c in (otro, propio, no_oro)))
                self.assertEqual(list(g.state.jugadores[jugador].zona(Zone.ORO_PAGADO)), [])

    def test_c1210_dano_combate_busca_aliado_y_arma(self):
        g = partida_dracula(121004)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        daga = colocar_dracula(g, P0, DAGA, Zone.LINEA_APOYO)
        portador.armas.append(daga.uid)
        g.registrar_habilidades_de(daga)
        aliado = relleno_dracula(g, P0, Zone.CASTILLO, 1,
                                 tipo=CardType.ALIADO)[0]
        arma = relleno_dracula(g, P0, Zone.CASTILLO, 1,
                               tipo=CardType.ARMA)[0]
        g.disparar_evento_lote("dano_combate", [daga])
        responder_dracula(g, opcion="buscar")
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1210_sin_candidatas_no_mueve_nada(self):
        g = partida_dracula(121005)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        daga = colocar_dracula(g, P0, DAGA, Zone.LINEA_APOYO)
        portador.armas.append(daga.uid)
        g.registrar_habilidades_de(daga)
        antes = list(uids(g.state.jugadores[P0].mano))
        g.disparar_evento_lote("dano_combate", [daga])
        responder_dracula(g, opcion="buscar")
        self.assertEqual(list(uids(g.state.jugadores[P0].mano)), antes)
        self.assertEqual(list(uids(g.state.jugadores[P0].zona(
            Zone.ORO_PAGADO))), [])

    def test_c1210_no_dispara_sin_dano_de_combate(self):
        g = partida_dracula(121006)
        portador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        daga = colocar_dracula(g, P0, DAGA, Zone.LINEA_APOYO)
        portador.armas.append(daga.uid)
        g.registrar_habilidades_de(daga)
        otro = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("dano_combate", [otro])
        self.assertFalse(g.elecciones)
        self.assertEqual(list(uids(g.state.jugadores[P0].zona(
            Zone.ORO_PAGADO))), [])


if __name__ == "__main__":
    unittest.main()
