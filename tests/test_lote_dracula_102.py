"""Lote 102 de la edicion Dracula: #1009 y #1028 EL CONDE DRACULA.

Clausulas (texto identico en las dos cartas):
1. Una vez por turno, busca un Aliado de coste 1 en tu Castillo y juÃ©galo sin
   pagar su coste.
2. Una vez en tu turno, puedes Anular un TalismÃ¡n, Robar dos cartas o hacer
   que un Aliado gane Furia por el turno.
3. Destierra dos cartas del fondo de un Castillo (efecto final de la clausula
   anterior; propio o rival, elegido por el jugador).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, entrada_de_dracula, eventos_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_EXHUMAR, KW_FURIA, KW_INDESTRUCTIBLE,
)

P0, P1 = 0, 1
CONDE = 1009
CONDE_R = 1028
SANZIANA = 1060          # Aliado coste 1 con ETB: Roba una carta
ALIADO_2 = 1152          # Aliado coste 2
TALISMAN_RESP = 1164     # Talisman coste 1 con resolucion (para Anular)


def montar(seed, numero=CONDE):
    g = partida_dracula(seed)
    conde = colocar_dracula(g, P0, numero, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(conde)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, conde


def tope_castillo(g, jugador, numero):
    inst = colocar_dracula(g, jugador, numero, Zone.CASTILLO)
    z = g.state.jugadores[jugador].zona(Zone.CASTILLO)
    z.remove(inst)
    z.appendleft(inst)
    return inst


def fondo(g, jugador, n):
    return [c.uid for c in list(g.state.jugadores[jugador].castillo)[-n:]]


def objetivos(g, conde, jugador=P0):
    return sorted(a.objetivo for a in activaciones_dracula(g, conde, jugador)
                  if a.objetivo is not None)


def respuesta_anular(g, fuente, jugador=P0):
    talisman = colocar_dracula(g, P1, TALISMAN_RESP, Zone.MANO)
    g.state.prioridad = P1
    g.state.tp = TP.GUERRA_TALISMANES
    g.state.oro_de_prueba(P1)
    ofertas = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "JUGAR_CARTA" and a.uid == talisman.uid]
    if not ofertas:
        raise AssertionError("el Talisman de prueba no se puede jugar")
    g.aplicar(ofertas[0])
    marco = g._marco_jugada(talisman.uid)
    respuestas = [a for a in g.respuestas_legales(jugador, marco)
                  if a.tipo.name == "ACTIVAR_HABILIDAD"
                  and a.uid == fuente.uid]
    return talisman, respuestas


class ElCondeDracula1009(PlantillaDracula):
    def test_c1009_entrada_del_catalogo(self):
        e = self.assert_entrada(CONDE, completo_carta=True)
        buscar, modal = e["activadas"]
        self.assertIs(buscar["una_vez_por_turno"], True)
        (paso,) = buscar["programa"]
        self.assertEqual(paso["v"], "buscar")
        params = paso["params"]
        self.assertEqual(params["origen"], "castillo_propio")
        self.assertEqual(params["destino"], "jugar")
        self.assertEqual(params["filtro"], "aliado_coste_1")
        self.assertIs(params["autorizar_jugar_desde_origen"], True)
        self.assertIs(params["sin_pagar_coste_impreso"], True)
        self.assertIs(modal["una_vez_por_turno"], True)
        self.assertEqual(modal["limite"], "en_tu_turno")
        self.assertEqual([o["id"] for o in modal["opciones"]],
                         ["anular_propio", "robar_propio", "furia_propio",
                          "anular_rival", "robar_rival", "furia_rival"])
        anular = modal["opciones"][0]
        self.assertEqual(anular["respuesta"],
                         {"categoria": "anular", "filtro": "talisman"})
        (ranura,) = anular["objetivos_declaracion"]
        self.assertEqual(ranura["clase"], "jugada_en_curso")
        self.assertEqual(ranura["filtro"], "talisman")
        furia = modal["opciones"][2]
        self.assertEqual(furia["programa"][0]["v"], "conceder_keyword")
        self.assertEqual(furia["programa"][0]["params"]["keyword"], "furia")
        for modo in modal["opciones"]:
            fondo = modo["programa"][-1]
            self.assertEqual(fondo["v"], "desterrar")
            self.assertEqual(fondo["params"]["zonas"], ["fondo_castillo"])
            self.assertEqual(fondo["params"]["n"], 2)
            self.assertEqual(fondo["params"]["a"],
                             "rival" if modo["id"].endswith("_rival") else "controlador")

    def test_c1009_palabras_clave_impresas(self):
        g, conde = montar(1029001)
        d = def_de_dracula(CONDE)
        self.assertTrue(d.texto_flags & KW_EXHUMAR)
        self.assertTrue(d.texto_flags & KW_INDESTRUCTIBLE)
        self.assertTrue(tiene_exhumar(conde))
        self.assertTrue(g.es_indestructible(conde))

    def test_c1009_busca_aliado_coste_1_y_lo_juega_sin_pagar(self):
        g, conde = montar(1029002)
        sanziana = tope_castillo(g, P0, SANZIANA)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        mano0 = len(g.state.jugadores[P0].mano)
        activar_dracula(g, conde, 0, elegir=[sanziana.uid])
        self.assertIn(sanziana.zona,
                      (Zone.LINEA_DEFENSA, Zone.LINEA_APOYO))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 1)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)
        self.assertEqual(objetivos(g, conde), [2, 3, 5, 6])

    def test_c1009_buscar_no_juega_un_aliado_de_coste_2(self):
        g, conde = montar(1029003)
        dos = tope_castillo(g, P0, ALIADO_2)
        en_juego = len(g.state.jugadores[P0].linea_defensa)
        acc = [a for a in activaciones_dracula(g, conde) if a.objetivo == 0]
        g.aplicar(acc[0])
        responder_dracula(g, vaciar=True)
        self.assertIs(dos.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), en_juego)

    def test_c1009_buscar_sin_candidatas_no_falla(self):
        g, conde = montar(1029004)
        g.state.jugadores[P0].castillo.clear()
        en_juego = len(g.state.jugadores[P0].linea_defensa)
        activar_dracula(g, conde, 0)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), en_juego)
        self.assertEqual(objetivos(g, conde), [2, 3, 5, 6])

    def test_c1009_buscar_una_vez_por_turno_y_b_contador_aparte(self):
        g, conde = montar(1029005)
        sanziana = tope_castillo(g, P0, SANZIANA)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        self.assertEqual(objetivos(g, conde), [0, 2, 3, 5, 6])
        activar_dracula(g, conde, 0, elegir=[sanziana.uid])
        self.assertEqual(objetivos(g, conde), [2, 3, 5, 6])

    def test_c1009_buscar_se_ofrece_en_la_guerra_del_rival(self):
        g, conde = montar(1029006)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P0
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertEqual(objetivos(g, conde, P0), [0])

    def test_c1009_modal_robar_dos_y_destierra_el_fondo_propio(self):
        g, conde = montar(1029007)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        bajo = fondo(g, P0, 2)
        mano0 = len(g.state.jugadores[P0].mano)
        activar_dracula(g, conde, 2, opcion="propio")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].destierro],
                         bajo)

    def test_c1009_modal_robar_destierra_del_rival(self):
        g, conde = montar(1029008)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        relleno_dracula(g, P1, Zone.CASTILLO, 5)
        bajo = fondo(g, P1, 2)
        activar_dracula(g, conde, 5)
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro],
                         bajo)

    def test_c1009_modal_furia_a_un_aliado_propio(self):
        g, conde = montar(1029009)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        aliado = colocar_dracula(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, conde, 3, elegir=[aliado.uid], opcion="propio")
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)

    def test_c1009_modal_furia_a_un_aliado_rival(self):
        g, conde = montar(1029010)
        relleno_dracula(g, P1, Zone.CASTILLO, 5)
        aliado = colocar_dracula(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, conde, 6, elegir=[aliado.uid])
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)

    def test_c1009_modal_anular_talisman_y_destierra(self):
        g, conde = montar(1029011)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        bajo = fondo(g, P0, 2)
        talisman, respuestas = respuesta_anular(g, conde)
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        responder_dracula(g, opcion="propio")
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos_dracula(g, "jugada_anulada")), 1)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].destierro],
                         bajo)

    def test_c1009_anular_no_se_ofrece_en_vigilia(self):
        g, conde = montar(1029012)
        self.assertEqual(objetivos(g, conde), [0, 2, 3, 5, 6])

    def test_c1009_modal_limite_compartido(self):
        g, conde = montar(1029013)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        activar_dracula(g, conde, 2, opcion="propio")
        self.assertEqual(objetivos(g, conde), [0])

    def test_c1009_destierra_con_menos_de_dos(self):
        g, conde = montar(1029014)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        carta = colocar_dracula(g, P1, ALIADO_2, Zone.CASTILLO)
        activar_dracula(g, conde, 5)
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro],
                         [carta.uid])

    def test_c1009_silencio_bloquea_las_dos_activadas(self):
        g, conde = montar(1029015)
        E.perder_habilidad(g, P1, carta=conde.uid)
        self.assertEqual(activaciones_dracula(g, conde), [])


class ElCondeDracula1028(PlantillaDracula):
    def test_c1028_entrada_del_catalogo(self):
        e = self.assert_entrada(CONDE_R, completo_carta=True)
        base = entrada_de_dracula(CONDE)
        self.assertEqual(e["texto"], base["texto"])
        self.assertEqual(e["activadas"], base["activadas"])

    def test_c1028_busca_y_juega_sin_pagar(self):
        g, conde = montar(1028101, CONDE_R)
        sanziana = tope_castillo(g, P0, SANZIANA)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        mano0 = len(g.state.jugadores[P0].mano)
        activar_dracula(g, conde, 0, elegir=[sanziana.uid])
        self.assertIn(sanziana.zona,
                      (Zone.LINEA_DEFENSA, Zone.LINEA_APOYO))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 1)

    def test_c1028_modal_robar_y_destierra(self):
        g, conde = montar(1028102, CONDE_R)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        bajo = fondo(g, P0, 2)
        activar_dracula(g, conde, 2, opcion="propio")
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].destierro],
                         bajo)

    def test_c1028_modal_anular(self):
        g, conde = montar(1028103, CONDE_R)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        talisman, respuestas = respuesta_anular(g, conde)
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        responder_dracula(g, opcion="propio")
        self.assertIs(talisman.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
