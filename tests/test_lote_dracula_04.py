"""Lote 3 de la edicion Dracula: reimpresiones de Talismanes, Armas y Oros.

Texto identico a AyD. Las clausulas de respuesta complejas se validan en su
declaracion transplantada; el comportamiento del motor para ellas esta cubierto
por las suites de AyD de la misma carta. Las clausulas ordinarias se prueban
tambien aqui de extremo a extremo.

* #1147 ONSEN — ETB busca una carta que no sea Aliado ni Talisman; activada que
  lo Destruye para Barajar y/o Desterrar hasta cinco de los Cementerios.
* #1185 ACTIVAR TENSHI Z — Talisman: muestra hasta un Oro (a tu Oro Pagado) y
  un Arma/Totem (a tu mano); desde el Cementerio se Destierra para que una
  carta pierda su habilidad por el turno.
* #1195 DUELO ESPACIAL — Talisman: busca una carta en cualquiera de los cuatro
  orígenes y la pone en tu Oro Pagado como Oro sin habilidad; desde el
  Cementerio, en tu Vigilia, roba una.
* #1207 JUICIO DE VIGILANTES — baraja hasta una carta no Oro, busca una carta,
  tus Aliados ganan 2 permanentemente y el oponente paga un Oro adicional por
  afectarlos.
* #1209 SACRIFICIO SOLAR — respuesta: anula una jugada de coste 0 o sin pagar,
  o cancela una habilidad; activada desde la mano que paga un Oro y se baraja.
* #1223 FUEGO PURIFICADOR — respuesta que previene una accion propia.
* #1224 ACABAR LA ESPERANZA — convierte una carta en una del mismo tipo sin
  habilidad y muestra dos de ese tipo del Castillo.
* #1225 ESPADA DEL JUICIO — portador +2; al entrar y al comenzar tu turno
  destierra las tres primeras de un Castillo y roba; desde el Cementerio se
  Destierra para dar +2/-2 permanente.

Interpretacion conservadora (texto literal + reimpresion), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    poner_oro_dracula, relleno_dracula, responder_dracula, uids,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
ORO = 1129             # Oro
TALISMAN = 1164        # Talisman de coste 1
RELLENO = 1155         # fixture inerte


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Onsen1147(PlantillaDracula):
    def test_c1147_entrada_del_catalogo(self):
        e = self.assert_entrada(1147, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["filtro"],
                         "no_aliado_ni_talisman")
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "destruir")
        self.assertEqual(act["programa"][0]["op"], "repartir")
        self.assertEqual(act["programa"][0]["n"], 5)

    def test_c1147_etb_busca_un_oro_y_no_un_aliado(self):
        g = partida_dracula(114701)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        onsen = colocar_dracula(g, P0, 1147, Zone.MANO)
        poner_oro_dracula(g, onsen)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)

    def test_c1147_activada_reparte_hasta_cinco(self):
        e = self.assert_entrada(1147, completo_carta=True)
        repartir = e["activadas"][0]["programa"][0]
        self.assertEqual([v["v"] for v in repartir["verbos"]],
                         ["barajar", "desterrar"])


class TenshiZ1185(PlantillaDracula):
    def test_c1185_entrada_del_catalogo(self):
        e = self.assert_entrada(1185, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([r["filtro"] for r in res["programa"][0]["params"][
            "requisitos"]], ["oro", {"tipo": ["Arma", "Tótem"]}])
        self.assertEqual(e["activadas"][0]["zona"], "cementerio")

    def test_c1185_muestra_un_oro_y_un_arma(self):
        g = partida_dracula(118501)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        arma = poner(g, P0, 1162, Zone.CASTILLO)     # Espada Larga (Arma)
        t = colocar_dracula(g, P0, 1185, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[arma.uid])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIn(arma.uid, uids(g.state.jugadores[P0].mano))

    def test_c1185_desterrarlo_del_cementerio_quita_habilidad(self):
        g = partida_dracula(118502)
        t = colocar_dracula(g, P0, 1185, Zone.CEMENTERIO)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, t, 0, victima.uid)
        self.assertIs(t.zona, Zone.DESTIERRO)
        from myl.engine import continuas as C
        self.assertTrue(C.silenciada(g, victima))


class DueloEspacial1195(PlantillaDracula):
    def test_c1195_entrada_del_catalogo(self):
        e = self.assert_entrada(1195, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["programa"][0]["params"]["destino"],
                         "oro_pagado")
        self.assertEqual(res["inmunidades"], ["prevenir"])
        self.assertEqual(e["activadas"][0]["zona"], "cementerio")

    def test_c1195_pone_una_carta_en_el_oro_pagado_como_oro_sin_habilidad(self):
        g = partida_dracula(119501)
        carta = poner(g, P0, ALIADO, Zone.CASTILLO)
        t = colocar_dracula(g, P0, 1195, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.ORO_PAGADO)
        self.assertEqual(carta.owner, P0)

    def test_c1195_desde_el_cementerio_roba_una_en_la_vigilia(self):
        g = partida_dracula(119502)
        con_castillo(g, P0, 4)
        t = colocar_dracula(g, P0, 1195, Zone.CEMENTERIO)
        mano_antes = len(g.state.jugadores[P0].mano)
        activar_dracula(g, t, 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)


class JuicioDeVigilantes1207(PlantillaDracula):
    def test_c1207_entrada_del_catalogo(self):
        e = self.assert_entrada(1207, completo_carta=True)
        pasos = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in pasos],
                         ["barajar", "buscar", "modificar_fuerza",
                          "recargo_afectar"])

    def test_c1207_baraja_busca_y_refuerza(self):
        g = partida_dracula(120701)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        buscada = poner(g, P0, ORO, Zone.CASTILLO)
        con_castillo(g, P0, 4, excluir=(ORO,))
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(aliado.def_id).fuerza
        t = colocar_dracula(g, P0, 1207, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[victima.uid, buscada.uid])
        self.assertIs(victima.zona, Zone.CASTILLO)
        self.assertIs(buscada.zona, Zone.MANO)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)


class SacrificioSolar1209(PlantillaDracula):
    def test_c1209_entrada_del_catalogo(self):
        e = self.assert_entrada(1209, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([m["id"] for m in res["modos_declaracion"]],
                         ["anular", "cancelar"])
        self.assertEqual([m["respuesta"]["categoria"]
                          for m in res["modos_declaracion"]],
                         ["anular", "cancelar"])
        self.assertEqual(e["activadas"][0]["zona"], "mano")

    def test_c1209_activada_paga_oro_y_baraja_para_desterrar(self):
        e = self.assert_entrada(1209, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "barajar",
                          "fuente": True, "oro": 1})
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["desterrar", "barajar"])


class FuegoPurificador1223(PlantillaDracula):
    def test_c1223_entrada_del_catalogo(self):
        e = self.assert_entrada(1223, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["respuesta"], {"categoria": "prevenir"})
        self.assertEqual(res["objetivos_declaracion"][0]["clase"],
                         "accion_prevenible")
        self.assertEqual(res["programa"][0]["v"], "prevenir")


class AcabarLaEsperanza1224(PlantillaDracula):
    def test_c1224_entrada_del_catalogo(self):
        e = self.assert_entrada(1224, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["objetivos_declaracion"][0]["filtro"],
                         "oro_o_coste_3_o_menos")
        pasos = res["programa"]
        self.assertEqual(pasos[0]["v"], "convertir")
        self.assertEqual(pasos[0]["params"]["a"], "mismo_tipo")
        self.assertEqual(pasos[1]["v"], "mostrar")

    def test_c1224_convierte_y_muestra_dos_del_mismo_tipo(self):
        g = partida_dracula(122401)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        iguales = [
            poner(g, P0, ALIADO, Zone.CASTILLO),
            poner(g, P0, 1149, Zone.CASTILLO),
        ]
        t = colocar_dracula(g, P0, 1224, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[victima.uid])
        self.assertTrue(all(c.uid in uids(g.state.jugadores[P0].mano)
                            for c in iguales))


class EspadaDelJuicio1225(PlantillaDracula):
    def test_c1225_entrada_del_catalogo(self):
        e = self.assert_entrada(1225, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_turno"])
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 2}])
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["gana", "pierde"])

    def test_c1225_etb_destierra_tres_del_castillo_propio_y_roba(self):
        g = partida_dracula(122501)
        castillo = con_castillo(g, P0, 6)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1225, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, opcion="castillo_propio")
        self.assertEqual(len(g.state.jugadores[P0].destierro), 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_c1225_etb_destierra_tres_del_castillo_rival(self):
        g = partida_dracula(122502)
        con_castillo(g, P0, 6)
        con_castillo(g, P1, 6)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1225, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, opcion="castillo_oponente")
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)

    def test_c1225_portador_gana_2_e_imbloqueable(self):
        from myl.engine import continuas as C
        from myl.engine.keywords import KW_IMBLOQUEABLE
        g = partida_dracula(122504)
        con_castillo(g, P0, 6)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(portador.def_id).fuerza
        arma = colocar_dracula(g, P0, 1225, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, opcion="castillo_propio")
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False)
            & KW_IMBLOQUEABLE)

    def test_c1225_desterrarla_del_cementerio_da_2_de_fuerza(self):
        g = partida_dracula(122503)
        arma = colocar_dracula(g, P0, 1225, Zone.CEMENTERIO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(aliado.def_id).fuerza
        activar_dracula(g, arma, 0, aliado.uid)
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)


if __name__ == "__main__":
    unittest.main()
