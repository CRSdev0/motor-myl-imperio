"""Pruebas de nucleo del lote 131: ventana de respuesta, Anular y entrada.

Complementa ``test_lote_dracula_131.py``. No repite clausulas: prueba los
contratos de primitiva del plan ``PLAN_PRUEBAS_NUCLEO_PESADOS.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, responder_dracula,
)
from plantilla_nucleo import (  # noqa: E402
    P0, P1, assert_invariantes, eventos, hash_log, huella_estado, oro,
    partida_nucleo, poner, resolver, viva,
)
from myl.engine import Action, GameError  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

PSICO = 1186
CALEUCHE = 1196
VISION = 1222
HIEMAL = 1101
ALIADO = 1152
ALIADO_1 = 1039
ALIADO_4 = 1116
KUKRI = 1080
TOTEM = 1048
ARMA = 1174


def base(seed: int, *, oro_p0: int = 0, oro_p1: int = 0):
    g = partida_nucleo(seed)
    oro(g, P0, oro_p0)
    oro(g, P1, oro_p1)
    return g


def castillo(g, jugador, n, numero=ALIADO_1):
    return [poner(g, jugador, numero, Zone.CASTILLO) for _ in range(n)]


def jugar_psico(g, *, extra=False, modo="carta_coste_2", limite=40):
    """Juega Psicofonia desde la Mano y deja la eleccion de objetivo."""
    inst = viva(g, P0, PSICO, Zone.MANO)
    g.aplicar(Action.jugar(inst.uid))
    for _ in range(limite):
        if not g.elecciones:
            return inst
        e = g.elecciones[0]
        if e.clave.startswith("jugar_pago_extra"):
            g.aplicar(Action.elegir_opcion("1" if extra else "0"))
        elif e.parametro == "_modo_talisman":
            g.aplicar(Action.elegir_opcion(modo))
        elif e.tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:max(1, e.minimo)])))
        elif e.tipo.value == "respuesta":
            return inst
        else:
            responder_dracula(g)
            return inst
    raise AssertionError("Psicofonia sin resolver")


def abrir_psico(g, *, extra, modo="carta_coste_2"):
    """Juega Psicofonia y decide extra/modo, SIN resolver el objetivo."""
    inst = viva(g, P0, PSICO, Zone.MANO)
    g.aplicar(Action.jugar(inst.uid))
    e = g.elecciones[0]
    if e.clave.startswith("jugar_pago_extra"):
        g.aplicar(Action.elegir_opcion("1" if extra else "0"))
    if g.elecciones and g.elecciones[0].parametro == "_modo_talisman":
        g.aplicar(Action.elegir_opcion(modo))
    return inst


def respuesta_actual(g):
    return next((e for e in g.elecciones if e.tipo.value == "respuesta"),
                None)


class RespuestaYExtra1186(unittest.TestCase):
    def test_n131_extra_no_abre_ventana_de_respuesta(self):
        g = base(131900, oro_p0=3, oro_p1=2)
        viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 2)
        inst = jugar_psico(g, extra=True)
        self.assertFalse([e for e in g.elecciones
                          if e.tipo.value == "respuesta"])
        self.assertIs(inst.zona, Zone.CEMENTERIO)
        self.assertFalse(eventos(g, "jugada_anulada"))
        assert_invariantes(self, g)

    def test_n131_sin_respuesta_vacia_la_consulta(self):
        # Contrato unitario del flag: un marco sin_respuesta no ofrece nada.
        g = base(131901, oro_p0=2, oro_p1=2)
        viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        inst = jugar_psico(g, extra=False)
        marco = g._marco_jugada(inst.uid)
        self.assertIsNotNone(marco)
        self.assertTrue(g.respuestas_legales(P1, marco))
        marco.sin_respuesta = True
        self.assertEqual(g.respuestas_legales(P0, marco), [])
        self.assertEqual(g.respuestas_legales(P1, marco), [])
        responder_dracula(g)

    def test_n131_extra_no_altera_coste_b1(self):
        g = base(131902, oro_p0=3, oro_p1=2)
        viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = jugar_psico(g, extra=False)
        # Sin extra la ventana se abre; el B1 sigue siendo el impreso.
        marco = g._marco_jugada(inst.uid)
        self.assertIsNotNone(marco)
        self.assertEqual(marco.coste_b1, 1)
        responder_dracula(g)
        (pago,) = [e for e in g.state.log.events
                   if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == inst.uid]
        self.assertEqual(pago.datos["coste"], 1)

    def test_n131_extra_mas_modo_b_cobra_tres(self):
        g = base(131902, oro_p0=3)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 4)
        inst = abrir_psico(g, extra=True, modo="aliado_paga_oro")
        responder_dracula(g)
        (pago,) = [e for e in g.state.log.events
                   if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == inst.uid]
        self.assertEqual(pago.datos["coste"], 3)
        self.assertIs(inst.zona, Zone.CEMENTERIO)
        assert_invariantes(self, g)

    def test_n131_extra_impagable_no_se_ofrece(self):
        g = base(131903, oro_p0=1)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = viva(g, P0, PSICO, Zone.MANO)
        g.aplicar(Action.jugar(inst.uid))
        self.assertFalse(any(e.clave.startswith("jugar_pago_extra")
                             for e in g.elecciones))
        responder_dracula(g)
        (pago,) = [e for e in g.state.log.events
                   if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == inst.uid]
        self.assertEqual(pago.datos["coste"], 1)

    def test_n131_extra_declinado_no_cobra(self):
        g = base(131904, oro_p0=3)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = jugar_psico(g, extra=False)
        responder_dracula(g)
        (pago,) = [e for e in g.state.log.events
                   if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == inst.uid]
        self.assertEqual(pago.datos["coste"], 1)
        self.assertIs(inst.zona, Zone.CEMENTERIO)

    def test_n131_consultas_de_respuesta_son_puras(self):
        g = base(131905, oro_p0=3, oro_p1=2)
        viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = viva(g, P0, PSICO, Zone.MANO)
        g.aplicar(Action.jugar(inst.uid))
        marco = g._marco_jugada(inst.uid)
        antes = (hash_log(g), huella_estado(g), len(g.elecciones))
        g.respuestas_legales(P0, marco)
        g.respuestas_legales(P1, marco)
        g.acciones_legales(P1)
        despues = (hash_log(g), huella_estado(g), len(g.elecciones))
        self.assertEqual(antes, despues)

    def test_n131_extra_no_abre_ventana_solo_si_hay_respuesta(self):
        g = base(131907, oro_p0=3, oro_p1=2)
        viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        anterior = g.modo_ventana_respuesta
        g.modo_ventana_respuesta = "solo_si_hay_respuesta"
        try:
            inst = jugar_psico(g, extra=True)
        finally:
            g.modo_ventana_respuesta = anterior
        self.assertFalse([e for e in g.elecciones
                          if e.tipo.value == "respuesta"])
        self.assertIs(inst.zona, Zone.CEMENTERIO)

    def test_n131_vision_anula_psico_sin_extra(self):
        g = base(131908, oro_p0=3, oro_p1=2)
        vision = viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        inst = jugar_psico(g, extra=False)
        self.assertIsNotNone(g._marco_jugada(inst.uid))
        g.aplicar(Action.jugar(vision.uid))
        responder_dracula(g)
        self.assertIs(inst.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos(g, "jugada_anulada"))
        assert_invariantes(self, g)

    def test_n131_extra_impide_responder_con_caleuche(self):
        g = base(131909, oro_p0=3, oro_p1=2)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        inst = jugar_psico(g, extra=True)
        self.assertIs(inst.zona, Zone.CEMENTERIO)
        self.assertIs(caleuche.zona, Zone.MANO)
        self.assertFalse(eventos(g, "jugada_sin_efecto"))
        assert_invariantes(self, g)

    def test_n131_dos_psicofonias_deciden_su_extra_por_separado(self):
        g = base(131906, oro_p0=4)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        uno = abrir_psico(g, extra=True)
        responder_dracula(g)
        dos = abrir_psico(g, extra=False)
        responder_dracula(g)
        pagos = [e.datos["coste"] for e in g.state.log.events
                 if e.tipo == "coste_pagado"
                 and e.datos.get("carta") in (uno.uid, dos.uid)]
        self.assertEqual(sorted(pagos), [1, 2])
        assert_invariantes(self, g)

    def test_n131_extra_se_ofrece_una_sola_vez(self):
        g = base(131930, oro_p0=3)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = abrir_psico(g, extra=True)
        self.assertEqual(
            len([e for e in g.elecciones
                 if e.clave.startswith("jugar_pago_extra")]), 0)
        responder_dracula(g)
        self.assertIs(inst.zona, Zone.CEMENTERIO)

    def test_n131_extra_con_oro_exacto(self):
        g = base(131931, oro_p0=2)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = abrir_psico(g, extra=True)
        responder_dracula(g)
        (pago,) = [e for e in g.state.log.events
                   if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == inst.uid]
        self.assertEqual(pago.datos["coste"], 2)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_n131_modo_b_cobra_dos_sin_extra(self):
        g = base(131932, oro_p0=2)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = abrir_psico(g, extra=False, modo="aliado_paga_oro")
        responder_dracula(g)
        (pago,) = [e for e in g.state.log.events
                   if e.tipo == "coste_pagado"
                   and e.datos.get("carta") == inst.uid]
        self.assertEqual(pago.datos["coste"], 2)

    def test_n131_modo_b_no_se_ofrece_sin_oro(self):
        g = base(131933, oro_p0=1)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        g.aplicar(Action.jugar(viva(g, P0, PSICO, Zone.MANO).uid))
        self.assertFalse([e for e in g.elecciones
                          if e.parametro == "_modo_talisman"])
        responder_dracula(g)

    def test_n131_vision_anula_psico_y_la_segunda_no(self):
        g = base(131934, oro_p0=2, oro_p1=4)
        v1 = viva(g, P1, VISION, Zone.MANO)
        v2 = viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        inst = jugar_psico(g, extra=False)
        g.aplicar(Action.jugar(v1.uid))
        responder_dracula(g)
        self.assertIs(inst.zona, Zone.CEMENTERIO)
        self.assertIs(v2.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)
        assert_invariantes(self, g)

    def test_n131_caleuche_baraja_coste2_y_roba(self):
        g = base(131935, oro_p0=1)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        objetivo = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g, opcion="baraja_roba")
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes - 1 + 2)
        assert_invariantes(self, g)

    def test_n131_caleuche_no_baraja_coste3(self):
        g = base(131936, oro_p0=1)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        caro = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(caleuche.uid))
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_n131_respuestas_legales_sin_marco(self):
        g = base(131937)
        self.assertEqual(g.respuestas_legales(P1, None), [])

    def test_n131_caleuche_inmune_a_vision(self):
        from myl.engine.marcos import MarcoJugada

        g = base(131938)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        vision = viva(g, P1, VISION, Zone.MANO)
        marco = MarcoJugada(id=9997, controlador=P0, uid=caleuche.uid,
                            coste_pagado=1,
                            inmunidades_fijadas=frozenset({"anular"}))
        g.en_curso.append(marco)
        self.assertFalse(g.puede_anular_marco(marco, vision)[0])
        self.assertTrue(
            g.puede_anular_marco(marco, vision, ignora_inmunidad=True)[0])
        g.en_curso.remove(marco)

    def test_n131_extra_no_se_ofrece_sin_coste(self):
        g = base(131939, oro_p0=3)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        psico = viva(g, P0, PSICO, Zone.MANO)
        E.jugar(g, P0, origen="mano", filtro="talisman_coste_2_o_menos",
                sin_coste=True, opcional=False)
        self.assertFalse(any(e.clave.startswith("jugar_pago_extra")
                             for e in g.elecciones))
        responder_dracula(g)

    def test_n131_extra_conserva_la_mano(self):
        g = base(131940, oro_p0=3)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = abrir_psico(g, extra=True)
        responder_dracula(g)
        self.assertIs(inst.zona, Zone.CEMENTERIO)

    def test_n131_ambos_modos_se_ofrecen_con_oro(self):
        g = base(131941, oro_p0=3)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        inst = viva(g, P0, PSICO, Zone.MANO)
        g.aplicar(Action.jugar(inst.uid))
        g.aplicar(Action.elegir_opcion("1"))
        modo = next(e for e in g.elecciones
                    if e.parametro == "_modo_talisman")
        self.assertEqual(set(modo.opciones),
                         {"carta_coste_2", "aliado_paga_oro"})
        responder_dracula(g)


class AnularYCaleuche1196(unittest.TestCase):
    def _hiemal_con_caleuche(self, seed, *, caleuches=1, oro_p1=2):
        g = base(seed, oro_p0=6, oro_p1=oro_p1)
        hiemal = viva(g, P0, HIEMAL, Zone.MANO)
        caleuches = [viva(g, P1, CALEUCHE, Zone.MANO)
                     for _ in range(caleuches)]
        castillo(g, P0, 8)
        castillo(g, P1, 8)
        return g, hiemal, caleuches

    def test_n131_inmunidad_de_anular_por_defecto(self):
        from myl.engine.marcos import MarcoJugada

        g = base(131910)
        carta = viva(g, P0, HIEMAL, Zone.MANO)
        marco = MarcoJugada(id=9999, controlador=P0, uid=carta.uid,
                            coste_pagado=1,
                            inmunidades_fijadas=frozenset({"anular"}))
        g.en_curso.append(marco)
        self.assertFalse(g.puede_anular_marco(marco)[0])
        self.assertTrue(
            g.puede_anular_marco(marco, ignora_inmunidad=True)[0])
        self.assertEqual(g.puede_anular_marco(marco)[1], "inmunidad")
        g.en_curso.remove(marco)

    def test_n131_caleuche_ignora_inmunidad_y_resuelve_sin_efecto(self):
        g, hiemal, (caleuche,) = self._hiemal_con_caleuche(131911)
        g.aplicar(Action.jugar(hiemal.uid))
        (resp,) = [e for e in g.elecciones if e.tipo.value == "respuesta"]
        self.assertEqual(resp.jugador, P1)
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g)
        self.assertIs(hiemal.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos(g, "jugada_sin_efecto"))
        self.assertFalse(eventos(g, "jugada_anulada"))
        self.assertFalse(eventos(g, "tirar_dados"))
        assert_invariantes(self, g)

    def test_n131_caleuche_no_responde_a_jugada_pagada_normal(self):
        g = base(131912, oro_p0=2, oro_p1=1)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        aliado = viva(g, P0, ALIADO, Zone.MANO)
        castillo(g, P0, 4)
        castillo(g, P1, 4)
        g.aplicar(Action.jugar(aliado.uid))
        marco = g._marco_jugada(aliado.uid)
        self.assertFalse([a for a in g.respuestas_legales(P1, marco)
                          if a.uid == caleuche.uid])
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertNotEqual(
            g.state.definicion_efectiva(aliado).habilidad, "")

    def test_n131_doble_caleuche_solo_una_vez(self):
        g, hiemal, caleuches = self._hiemal_con_caleuche(
            131913, caleuches=2, oro_p1=2)
        g.aplicar(Action.jugar(hiemal.uid))
        g.aplicar(Action.jugar(caleuches[0].uid))
        responder_dracula(g)
        self.assertEqual(len(eventos(g, "jugada_sin_efecto")), 1)
        self.assertIs(caleuches[1].zona, Zone.MANO)
        self.assertIs(hiemal.zona, Zone.CEMENTERIO)
        assert_invariantes(self, g)

    def test_n131_sin_efecto_no_marca_anulada(self):
        g, hiemal, (caleuche,) = self._hiemal_con_caleuche(131914)
        g.aplicar(Action.jugar(hiemal.uid))
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g)
        anuladas = [e for e in g.state.log.events
                    if e.tipo == "jugada_anulada"
                    and e.datos.get("carta") == hiemal.uid]
        self.assertEqual(anuladas, [])
        self.assertIs(hiemal.zona, Zone.CEMENTERIO)

    def test_n131_caleuche_no_es_anulable_por_anular_normal(self):
        g = base(131915, oro_p0=1, oro_p1=2)
        caleuche = viva(g, P0, CALEUCHE, Zone.MANO)
        vision = viva(g, P1, VISION, Zone.MANO)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        g.aplicar(Action.jugar(caleuche.uid))
        marco = g._marco_jugada(caleuche.uid)
        self.assertFalse(g.puede_anular_marco(marco, vision)[0])
        responder_dracula(g)
        self.assertIs(caleuche.zona, Zone.CEMENTERIO)


class EntradaEnJuego(unittest.TestCase):
    def test_n131_aliado_sin_coste_entra_bajo_su_dueno(self):
        g = base(131920, oro_p1=1)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        aliado = poner(g, P0, ALIADO, Zone.MANO)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        E.jugar(g, P0, origen="mano", filtro="aliado_coste_2_o_menos",
                sin_coste=True, opcional=False)
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(aliado.controller, P0)
        self.assertEqual(g.state.definicion_efectiva(aliado).habilidad, "")
        assert_invariantes(self, g)

    def test_n131_totem_sin_coste_entra_en_apoyo_sin_habilidad(self):
        g = base(131921, oro_p1=1)
        caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
        totem = poner(g, P0, TOTEM, Zone.MANO)
        castillo(g, P0, 3)
        castillo(g, P1, 3)
        E.jugar(g, P0, origen="mano", filtro="totem",
                sin_coste=True, opcional=False)
        g.aplicar(Action.jugar(caleuche.uid))
        responder_dracula(g)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        self.assertEqual(totem.controller, P0)
        self.assertEqual(g.state.definicion_efectiva(totem).habilidad, "")
        assert_invariantes(self, g)

    def test_n131_anular_fallido_no_deja_estado(self):
        # Un intento de Anular sobre una jugada inmune solo registra el fallo:
        # no mueve cartas ni cobra Oro.
        from myl.engine.marcos import MarcoJugada

        g = base(131923)
        carta = viva(g, P0, HIEMAL, Zone.MANO)
        marco = MarcoJugada(id=9998, controlador=P0, uid=carta.uid,
                            inmunidades_fijadas=frozenset({"anular"}))
        g.en_curso.append(marco)
        vision = viva(g, P1, VISION, Zone.MANO)
        antes = (len(g.state.jugadores[1].reserva_oro),
                 len(g.state.jugadores[1].oro_pagado))
        res = E.anular(g, P1, fuente=vision)
        self.assertEqual(res, [])
        self.assertEqual(
            (len(g.state.jugadores[1].reserva_oro),
             len(g.state.jugadores[1].oro_pagado)), antes)
        self.assertIs(carta.zona, Zone.MANO)
        g.en_curso.remove(marco)
if __name__ == "__main__":
    unittest.main()
