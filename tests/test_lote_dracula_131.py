"""Lote 131 de la edicion Dracula: #1186 PSICOFONIA y #1196 EL CALEUCHE.

Clausulas de #1186 PSICOFONIA:
1. Si pagaste dos Oros por este Talisman, no se pueden jugar cartas ni
   utilizar habilidades en respuesta a esta carta.
2. Una carta de coste 2 o menos pierde su habilidad, es Desterrada y Roba una
   carta.
3. Paga un Oro para que un Aliado pierda su habilidad, sea Desterrado y Roba
   dos cartas.

Clausulas de #1196 EL CALEUCHE:
1. No puede ser Anulado.
2. En respuesta a que se juegue una carta sin pagar su coste o que no pueda ser
   Anulada, esa carta entra en juego sin habilidad por el turno; si es
   Talisman, se resuelve sin efecto.
3. Baraja una carta de coste 2 o menos y Roba dos cartas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)
from myl.engine import Action, GameError  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
PSICO = 1186
CALEUCHE = 1196
VISION = 1222        # Visión de Enoc: anula un Talismán de coste 2 o menos
HIEMAL = 1101        # Talismán 2, «No puede ser Anulado»
ALIADO = 1152        # Duque Godofredo: Aliado de coste 2
ALIADO_1 = 1039      # Rey de los Locolicos: Aliado de coste 1
ALIADO_4 = 1116      # Monjas de Budapest: Aliado de coste 4


def base(seed: int):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def viva(g, jugador, numero, zona):
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador, n, numero=ALIADO):
    return [poner(g, jugador, numero, Zone.CASTILLO) for _ in range(n)]


def _perdio_habilidad(g, inst):
    """¿Se registró «pierde su habilidad» sobre la copia?"""
    return any(e.tipo == "perder_habilidad"
               and e.datos.get("carta") == inst.uid
               for e in g.state.log.events)


def oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def avanzar_hasta_respuesta(g, *, extra=False, modo=None):
    """Resuelve pago extra / modo / objetivos y devuelve la respuesta."""
    while g.elecciones:
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            return e
        if e.clave.startswith("jugar_pago_extra"):
            g.aplicar(Action.elegir_opcion("1" if extra else "0"))
        elif e.parametro == "_modo_talisman":
            g.aplicar(Action.elegir_opcion(modo or e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
    return None


class Psicofonia1186(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1186_entrada_del_catalogo(self):
        e = self.assert_entrada(PSICO, completo_carta=True)
        self.assertEqual(e["pago_extra_sin_respuesta"], {"oro": 1})
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["carta_coste_2", "aliado_paga_oro"])
        self.assertEqual(modos[1]["coste"], {"tipo": "oro", "n": 1})

    def test_c1186_sin_pago_extra_el_rival_puede_anularla(self):
        g = base(131001)
        psico = viva(g, P0, PSICO, Zone.MANO)
        vision = viva(g, P1, VISION, Zone.MANO)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        castillo(g, P1, 2, ALIADO_1)
        oro(g, P0, 3)
        oro(g, P1, 2)
        g.aplicar(Action.jugar(psico.uid))
        resp = avanzar_hasta_respuesta(g)
        self.assertIsNotNone(resp)
        self.assertEqual(resp.jugador, P1)
        marco = g._marco_jugada(psico.uid)
        self.assertEqual([a.uid for a in g.respuestas_legales(P1, marco)],
                         [vision.uid])
        g.aplicar(Action.jugar(vision.uid))
        responder_dracula(g)
        self.assertIs(psico.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos_dracula(g, "jugada_anulada"))

    def test_c1186_pagando_dos_oros_no_hay_respuesta(self):
        g = base(131002)
        psico = viva(g, P0, PSICO, Zone.MANO)
        objetivo = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        vision = viva(g, P1, VISION, Zone.MANO)
        castillo(g, P0, 3, ALIADO_1)
        castillo(g, P1, 2, ALIADO_1)
        oro(g, P0, 3)
        oro(g, P1, 2)
        g.aplicar(Action.jugar(psico.uid))
        (extra,) = g.elecciones
        self.assertTrue(extra.clave.startswith("jugar_pago_extra"))
        self.assertEqual(extra.opciones, ("0", "1"))
        resp = avanzar_hasta_respuesta(g, extra=True, modo="carta_coste_2")
        self.assertIsNone(resp)          # Paso D vacío: nadie responde
        self.assertIs(psico.zona, Zone.CEMENTERIO)
        self.assertFalse(eventos_dracula(g, "jugada_anulada"))
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(vision.zona, Zone.MANO)
        (pago,) = [e for e in g.state.log.events if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == psico.uid]
        self.assertEqual(pago.datos["coste"], 2)

    def test_c1186_el_pago_extra_no_se_ofrece_si_no_alcanza_el_oro(self):
        g = base(131003)
        psico = viva(g, P0, PSICO, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 1)                     # 1 Oro para el coste, sin extra
        g.aplicar(Action.jugar(psico.uid))
        self.assertFalse(any(e.clave.startswith("jugar_pago_extra")
                             for e in g.elecciones))

    def test_c1186_el_pago_extra_se_puede_declinar(self):
        g = base(131004)
        psico = viva(g, P0, PSICO, Zone.MANO)
        objetivo = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 3)
        g.aplicar(Action.jugar(psico.uid))
        self.assertTrue(g.elecciones[0].clave.startswith("jugar_pago_extra"))
        g.aplicar(Action.elegir_opcion("0"))
        (modo,) = g.elecciones
        self.assertEqual(modo.opciones, ("carta_coste_2", "aliado_paga_oro"))
        responder_dracula(g, opcion="carta_coste_2")
        self.assertIs(psico.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        (pago,) = [e for e in g.state.log.events if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == psico.uid]
        self.assertEqual(pago.datos["coste"], 1)

    # --- clausula 2: carta de coste 2 o menos -------------------------
    def test_c1186_modo_carta_pierde_habilidad_se_destierra_y_roba_una(self):
        g = base(131010)
        psico = viva(g, P0, PSICO, Zone.MANO)
        objetivo = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 1)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(psico.uid))
        responder_dracula(g, opcion="carta_coste_2")
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertTrue(_perdio_habilidad(g, objetivo))
        # La mano pierde el Talismán jugado y gana la robada.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 1)
        (robo,) = [e for e in g.state.log.events if e.tipo == "robar"]
        self.assertEqual(robo.datos["n"], 1)

    def test_c1186_la_carta_de_coste_3_no_es_candidata(self):
        g = base(131011)
        psico = viva(g, P0, PSICO, Zone.MANO)
        caro = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)   # coste 4
        barato = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)   # coste 2
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 2)
        validado = g._validar_resolucion_talisman(
            psico, P0, Zone.MANO, autorizado_por_efecto=False,
            modo="carta_coste_2")
        ranura = validado["objetivos_declaracion"][0]
        candidatas = [c.uid for c in g._candidatas_ranura_talisman(
            P0, ranura, set(), psico)]
        self.assertNotIn(caro.uid, candidatas)
        self.assertIn(barato.uid, candidatas)

    def test_c1186_el_modo_carta_alcanza_una_carta_propia(self):
        g = base(131012)
        psico = viva(g, P0, PSICO, Zone.MANO)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 1)
        g.aplicar(Action.jugar(psico.uid))
        responder_dracula(g, opcion="carta_coste_2")
        self.assertIs(propio.zona, Zone.DESTIERRO)

    # --- clausula 3: Aliado + 1 Oro -----------------------------------
    def test_c1186_modo_aliado_cobra_un_oro_y_roba_dos(self):
        g = base(131020)
        psico = viva(g, P0, PSICO, Zone.MANO)
        aliado = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)   # coste 4
        castillo(g, P0, 4, ALIADO_1)
        oro(g, P0, 2)                      # 1 del Talismán + 1 del modo
        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(psico.uid))
        responder_dracula(g, opcion="aliado_paga_oro")
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        self.assertTrue(_perdio_habilidad(g, aliado))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)
        (robo,) = [e for e in g.state.log.events if e.tipo == "robar"]
        self.assertEqual(robo.datos["n"], 2)

    def test_c1186_el_modo_aliado_no_se_ofrece_sin_oro_para_el_extra(self):
        g = base(131021)
        psico = viva(g, P0, PSICO, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)      # coste 2: modo A
        castillo(g, P0, 4, ALIADO_1)
        oro(g, P0, 1)                      # solo el coste del Talismán
        g.aplicar(Action.jugar(psico.uid))
        # El modo B no se ofrece (su Oro extra no se puede pagar): solo queda
        # el modo A y la elección de modo ni siquiera aparece.
        self.assertFalse(g.elecciones)
        (elegido,) = [e for e in g.state.log.events
                      if e.tipo == "talisman_modo_elegido"]
        self.assertEqual(elegido.datos["modo"], "carta_coste_2")

    def test_c1186_el_modo_aliado_admite_cualquier_coste(self):
        g = base(131022)
        psico = viva(g, P0, PSICO, Zone.MANO)
        aliado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        castillo(g, P0, 4, ALIADO_1)
        oro(g, P0, 2)
        g.aplicar(Action.jugar(psico.uid))
        responder_dracula(g, opcion="aliado_paga_oro")
        self.assertIs(aliado.zona, Zone.DESTIERRO)


class Caleuche1196(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1196_entrada_del_catalogo(self):
        e = self.assert_entrada(CALEUCHE, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        modos = [m["id"] for m in
                 e["resolucion_talisman"]["modos_declaracion"]]
        self.assertEqual(modos, ["permanente_sin_habilidad",
                                 "talisman_sin_efecto", "baraja_roba"])
        resp = e["resolucion_talisman"]["modos_declaracion"][0]["respuesta"]
        self.assertEqual(resp["jugada"], "sin_coste_o_no_anulable")
        self.assertEqual(resp["filtro"], "permanente")

    def test_c1196_no_puede_ser_anulado(self):
        g = base(131100)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        vision = viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        castillo(g, P1, 3, ALIADO_1)
        oro(g, P0, 1)
        oro(g, P1, 2)
        g.aplicar(Action.jugar(caleuche.uid))
        resp = avanzar_hasta_respuesta(g, modo="baraja_roba")
        marco = g._marco_jugada(caleuche.uid)
        if resp is not None:
            self.assertEqual(resp.jugador, P1)
        if marco is not None:
            self.assertFalse(g.puede_anular_marco(marco)[0])
            res = g.habilidades[vision.def_id]["resolucion_talisman"]
            for modo in res["modos_declaracion"]:
                if modo.get("respuesta", {}).get("categoria") != "anular":
                    continue
                self.assertFalse(g._respuesta_aplicable(
                    g._normalizar_respuesta(modo["respuesta"]), marco, P1,
                    fuente=vision))
        responder_dracula(g)
        self.assertIs(caleuche.zona, Zone.CEMENTERIO)
        self.assertIn(vision.uid,
                      [c.uid for c in g.state.jugadores[P1].mano])

    # --- clausula 2: permanente jugado sin coste ----------------------
    def test_c1196_permanente_sin_coste_entra_sin_habilidad(self):
        g = base(131110)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        aliado = poner(g, P0, ALIADO, Zone.MANO)
        castillo(g, P0, 3, ALIADO_1)
        castillo(g, P1, 3, ALIADO_1)
        oro(g, P1, 1)
        E.jugar(g, P0, origen="mano", filtro="aliado_coste_2_o_menos",
                sin_coste=True, opcional=False)
        (resp,) = g.elecciones
        self.assertEqual(resp.tipo.value, "respuesta")
        self.assertEqual(resp.jugador, P1)
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(aliado.controller, P0)
        self.assertEqual(g.state.definicion_efectiva(aliado).habilidad, "")
        self.assertFalse([e for e in g.state.log.events
                          if e.tipo.startswith("etb")])

    def test_c1196_una_jugada_pagada_y_anulable_no_es_objetivo(self):
        g = base(131111)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        aliado = viva(g, P0, ALIADO, Zone.MANO)
        castillo(g, P0, 3, ALIADO_1)
        castillo(g, P1, 3, ALIADO_1)
        oro(g, P0, 2)
        oro(g, P1, 1)
        g.aplicar(Action.jugar(aliado.uid))
        resp = avanzar_hasta_respuesta(g)
        if resp is not None:
            marco = g._marco_jugada(aliado.uid)
            self.assertEqual(
                [a.uid for a in g.respuestas_legales(P1, marco)
                 if a.uid == caleuche.uid], [])
            responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(aliado.controller, P0)
        self.assertNotEqual(g.state.definicion_efectiva(aliado).habilidad, "")

    # --- clausula 2: Talisman No anulable -----------------------------
    def test_c1196_talisman_no_anulable_se_resuelve_sin_efecto(self):
        g = base(131120)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        hiemal = viva(g, P0, HIEMAL, Zone.MANO)
        castillo(g, P0, 6, ALIADO_1)
        castillo(g, P1, 10, ALIADO_1)
        oro(g, P0, 2)
        oro(g, P1, 1)
        g.aplicar(Action.jugar(hiemal.uid))
        (resp,) = g.elecciones
        self.assertEqual(resp.jugador, P1)
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g)
        self.assertIs(hiemal.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos_dracula(g, "jugada_sin_efecto"))
        self.assertFalse(eventos_dracula(g, "tirar_dados"))
        self.assertFalse(eventos_dracula(g, "jugada_anulada"))

    # --- clausula 3: barajar + robar ---------------------------------
    def test_c1196_baraja_coste_2_y_roba_dos(self):
        g = base(131130)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        objetivo = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 1)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(caleuche.uid))
        self.assertFalse(g.elecciones)     # único modo aplicable y un objetivo
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        # La mano pierde el Talismán jugado y gana las dos robadas.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)
        (robo,) = [e for e in g.state.log.events if e.tipo == "robar"]
        self.assertEqual(robo.datos["n"], 2)

    def test_c1196_no_baraja_una_carta_de_coste_3(self):
        g = base(131131)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        caro = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3, ALIADO_1)
        oro(g, P0, 1)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(caleuche.uid))
        self.assertFalse(eventos_dracula(g, "barajar_castillo"))
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
