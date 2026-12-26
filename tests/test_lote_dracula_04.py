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
        self.assertEqual(act["coste"], {"tipo": "accion", "accion": "destruir",
                                        "fuente": True})
        self.assertTrue(act["una_vez_por_turno"])
        # F48: el reparto se fija en A, no en un op repartir durante E.
        ranuras = act["objetivos_declaracion"]
        self.assertEqual(len(ranuras), 2)
        self.assertEqual([r["movimiento_cementerio"] for r in ranuras],
                         ["barajar", "desterrar"])
        for r in ranuras:
            self.assertEqual((r["n"], r["minimo"]), (5, 0))
            self.assertEqual(r["zonas"], ["cementerio"])
            self.assertEqual(r["de"], "cualquiera")
            self.assertTrue(r["excluir_fuente"])
            self.assertEqual(r["presupuesto"],
                             {"grupo": "reparto_onsen_1147", "max": 5})
        self.assertEqual(ranuras[1]["distinta_de"], [ranuras[0]["clave"]])
        self.assertEqual([p["v"] for p in act["programa"]],
                         ["barajar", "desterrar"])
        self.assertEqual([p["params"]["carta"]["ref"] for p in act["programa"]],
                         [r["clave"] for r in ranuras])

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
        from myl.engine import GameError
        from myl.engine.marcos import MarcoHabilidad

        def huella(g):
            return (g.rng.getstate(), len(g.log.events),
                    tuple((c.uid, c.identidad_copia, z) for p in g.state.jugadores
                          for z in Zone for c in p.zona(z)),
                    tuple((e.clave, tuple(e.eleccion_uids)) for e in g.elecciones))

        def rechazar(g, seleccion):
            antes = huella(g)
            with self.assertRaises((GameError, ValueError)):
                g.aplicar(Action.elegir_cartas(tuple(seleccion)))
            self.assertEqual(huella(g), antes)

        def seleccionar(g, e, seleccion):
            objetivo = set(seleccion)
            for _ in range(15):
                if not g.elecciones or g.elecciones[0] is not e:
                    return
                aa = [a for a in g.acciones_legales()
                      if a.tipo.name == "ELEGIR_CARTAS"]
                directa = next((a for a in aa if set(a.uids) == objetivo), None)
                if directa is not None:
                    g.aplicar(directa)
                else:
                    parcial = next((a for a in aa if set(e.eleccion_uids)
                                   < set(a.uids) <= objetivo), None)
                    self.assertIsNotNone(parcial)
                    g.aplicar(parcial)
            self.fail("No cerro el selector declarado")

        # Subcasos reales, no se reintroduce el repartidor tardio ni se
        # invoca un verbo directamente. Los ocho blancos existen antes de A.
        for nb, nd in ((3, 2), (4, 1), (5, 0), (0, 5), (0, 0)):
            with self.subTest(barajar=nb, desterrar=nd):
                g = partida_dracula(114702 + nb * 10 + nd)
                g.modo_ventana_respuesta = "siempre"
                g.state.turno = 6
                onsen = colocar_dracula(g, P0, 1147, Zone.RESERVA_ORO)
                g.registrar_habilidades_de(onsen)
                con_castillo(g, P0)
                con_castillo(g, P1)
                propios = [poner(g, P0, ALIADO, Zone.CEMENTERIO) for _ in range(4)]
                rivales = [poner(g, P1, ALIADO, Zone.CEMENTERIO) for _ in range(4)]
                cartas = propios + rivales
                mano = poner(g, P0, ALIADO, Zone.MANO)
                mesa = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
                ba = cartas[:nb]
                de = list(reversed(cartas))[:nd]
                self.assertFalse(set(c.uid for c in ba) & set(c.uid for c in de))
                aa = [a for a in g.acciones_legales(P0)
                      if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == onsen.uid]
                self.assertTrue(aa)
                g.aplicar(aa[0])
                for verbo, objetivo, anterior in (("barajar", ba, []),
                                                    ("desterrar", de, ba)):
                    # A full first slot consumes all five; no zero-sized
                    # selector is needed or offered for the second slot.
                    if len(anterior) == 5:
                        self.assertFalse(objetivo)
                        break
                    e = g.elecciones[0]
                    self.assertEqual(e.tipo.value, "cartas")
                    self.assertEqual(e.jugador, P0)
                    self.assertFalse(e.privada)
                    self.assertIn(verbo, e.clave.lower())
                    self.assertEqual(e.minimo, 0)
                    self.assertEqual(e.maximo, 5 - len(anterior))
                    self.assertEqual(set(e.candidatos),
                                     {c.uid for c in cartas if c not in anterior})
                    self.assertNotIn(onsen.uid, e.candidatos)
                    self.assertNotIn(mano.uid, e.candidatos)
                    self.assertNotIn(mesa.uid, e.candidatos)
                    if anterior:
                        rechazar(g, [anterior[0].uid])
                    restantes = [c.uid for c in cartas if c not in anterior]
                    if len(restantes) > e.maximo:
                        rechazar(g, restantes[:e.maximo + 1])
                    seleccionar(g, e, [c.uid for c in objetivo])
                e = g.elecciones[0]
                self.assertEqual(e.tipo.value, "respuesta")
                m = g._marco_por_id(e.marco)
                self.assertIsInstance(m, MarcoHabilidad)
                self.assertEqual(m.fuente, onsen.uid)
                self.assertEqual(m.clave, "activada:onsen_destruirlo_repartir5")
                self.assertEqual({o["uid"] for o in m.objetivos},
                                 {c.uid for c in ba + de})
                self.assertIs(onsen.zona, Zone.CEMENTERIO)
                self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cartas))
                # No se permite reabrir un selector de E.
                for _ in range(20):
                    if not g.elecciones:
                        break
                    self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
                    g.aplicar(Action.no_responder())
                self.assertFalse(g.elecciones)
                for c in cartas:
                    esperado = (Zone.CASTILLO if c in ba else
                                Zone.DESTIERRO if c in de else Zone.CEMENTERIO)
                    self.assertIs(c.zona, esperado)
                    self.assertIn(c, g.state.jugadores[c.owner].zona(esperado))
                self.assertIs(onsen.zona, Zone.CEMENTERIO)
                self.assertIs(mano.zona, Zone.MANO)
                self.assertIs(mesa.zona, Zone.LINEA_DEFENSA)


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
