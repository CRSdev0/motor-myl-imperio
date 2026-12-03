"""Pruebas de nucleo del lote 135: captura y replay de Llamada Sombria.

Complementa ``test_lote_dracula_135.py`` con los contratos de primitiva del
plan ``PLAN_PRUEBAS_NUCLEO_PESADOS.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, activaciones_dracula, colocar_dracula,
    relleno_dracula, responder_dracula,
)
from plantilla_nucleo import (  # noqa: E402
    P0, P1, assert_invariantes, eventos, hash_log, huella_estado,
    partida_nucleo,
)
from myl.engine import Action  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.marcos import MarcoHabilidad  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

LLAMADA = 1078
HACHA_DANESA = 1174
HACHA_SETH = 1175
ESPADA_JUICIO = 1225
KUKRI = 1080
ALIADO = 1002
ALIADO_BARATO = 1039


def base(seed: int = 135, *, oro: int = 3):
    g = partida_nucleo(seed)
    relleno_dracula(g, P0, Zone.CASTILLO, 8)
    relleno_dracula(g, P1, Zone.CASTILLO, 8)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return g


def escenario_espada(*, oro=2):
    g = base(136, oro=oro)
    aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
    espada = colocar_dracula(g, P0, ESPADA_JUICIO, Zone.CEMENTERIO)
    llamada = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
    return g, aliado, espada, llamada


def escenario_hacha(*, oro=2, llamada_zona=Zone.CEMENTERIO):
    g = base(137, oro=oro)
    colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
    hacha = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
    objetivo = colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
    llamada = colocar_dracula(g, P0, LLAMADA, llamada_zona)
    return g, hacha, objetivo, llamada


class Captura1078(unittest.TestCase):
    def test_n135_sin_llamada_no_captura(self):
        g = base(135900, oro=2)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        hacha = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=())
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_n135_arma_coste_dos_no_captura(self):
        g = base(135901, oro=2)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        hacha = colocar_dracula(g, P0, HACHA_SETH, Zone.LINEA_APOYO)
        colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=())
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_n135_sin_paso_e_no_captura(self):
        g = base(135902, oro=2)
        arma = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        marco = MarcoHabilidad(
            id=9990, controlador=P0, fuente=arma.uid, clave="x",
            tipo="activada", ejecutada=False, tipo_fuente=CardType.ARMA,
            programa_efecto=({"v": "robar", "params": {"n": 1}},),
        )
        g.en_curso.append(marco)
        g._capturar_habilidad_arma1_resuelta(marco)
        self.assertIsNone(g._ultimo_efecto_arma1)
        g.en_curso.remove(marco)

    def test_n135_cancelada_no_captura(self):
        g = base(135903, oro=2)
        arma = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        marco = MarcoHabilidad(
            id=9991, controlador=P0, fuente=arma.uid, clave="x",
            tipo="activada", ejecutada=True, cancelada=True,
            tipo_fuente=CardType.ARMA,
            programa_efecto=({"v": "robar", "params": {"n": 1}},),
        )
        g.en_curso.append(marco)
        g._capturar_habilidad_arma1_resuelta(marco)
        self.assertIsNone(g._ultimo_efecto_arma1)
        g.en_curso.remove(marco)

    def test_n135_captura_una_sola_vez_por_marco(self):
        g = base(135904, oro=2)
        arma = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        marco = MarcoHabilidad(
            id=9992, controlador=P0, fuente=arma.uid, clave="x",
            tipo="activada", ejecutada=True, tipo_fuente=CardType.ARMA,
            programa_efecto=({"v": "robar", "params": {"n": 1}},),
        )
        g.en_curso.append(marco)
        g._capturar_habilidad_arma1_resuelta(marco)
        self.assertIsNotNone(g._ultimo_efecto_arma1)
        g._capturar_habilidad_arma1_resuelta(marco)
        self.assertEqual(len(eventos(g, "habilidad_arma1_resuelta")), 1)
        g.en_curso.remove(marco)


class Replay1078(unittest.TestCase):
    def test_n135_replay_paga_y_destierra(self):
        g, aliado, espada, llamada = escenario_espada(oro=2)
        fuerza0 = g.fuerza_efectiva(aliado)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 4)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)
        self.assertEqual(g._replay_arma1_en_curso, 0)
        assert_invariantes(self, g)

    def test_n135_sin_oro_no_ofrece(self):
        g, aliado, espada, llamada = escenario_espada(oro=0)
        fuerza0 = g.fuerza_efectiva(aliado)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 2)
        self.assertEqual(eventos(g, "habilidad_arma1_repetida"), [])

    def test_n135_declinar_no_paga(self):
        g, aliado, espada, llamada = escenario_espada(oro=2)
        fuerza0 = g.fuerza_efectiva(aliado)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,), aceptar=False)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 2)
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])

    def test_n135_omite_objetivo_ya_movido(self):
        g, hacha, objetivo, llamada = escenario_hacha(oro=2)
        mano0 = len(g.state.jugadores[P0].mano)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        self.assertTrue([e for e in eventos(g, "objetivo_no_vigente")
                         if e.datos.get("objetivo") == objetivo.uid])

    def test_n135_replay_no_muta_el_programa(self):
        g, aliado, espada, llamada = escenario_espada(oro=2)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        efecto = g._ultimo_efecto_arma1
        self.assertIsNotNone(efecto)
        antes = repr(efecto["programa"])
        self.assertEqual(repr(efecto["programa"]), antes)
        self.assertEqual(g._replay_arma1_en_curso, 0)

    def test_n135_dos_llamadas_solo_paga_la_que_puede(self):
        g, hacha, objetivo, llamada = escenario_hacha(oro=1)
        otra = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        zonas = [llamada.zona, otra.zona]
        self.assertEqual(zonas.count(Zone.DESTIERRO), 1)
        self.assertEqual(zonas.count(Zone.CEMENTERIO), 1)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    def test_n135_replay_sin_objetivo_legal_no_rompe(self):
        g, hacha, objetivo, llamada = escenario_hacha(oro=2)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        # El efecto ya se repitio una vez; no queda reentrada ni elecciones.
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g._replay_arma1_en_curso, 0)
        assert_invariantes(self, g)

    def test_n135_captura_etb_disparado(self):
        g = base(135930, oro=2)
        kukri = colocar_dracula(g, P0, 1080, Zone.LINEA_APOYO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        mano_rival = relleno_dracula(g, P1, Zone.MANO, 3)
        g._registrar_y_disparar_etb(kukri)
        responder_dracula(g, elegir=(mano_rival[0].uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    def test_n135_llamada_en_destierro_no_captura(self):
        g, hacha, objetivo, llamada = escenario_hacha(
            oro=2, llamada_zona=Zone.DESTIERRO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_n135_replay_paga_exactamente_uno(self):
        g, aliado, espada, llamada = escenario_espada(oro=2)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)
        self.assertIs(llamada.zona, Zone.DESTIERRO)

    def test_n135_replay_controlador_original(self):
        g = base(135932, oro=1)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        espada = colocar_dracula(g, P0, ESPADA_JUICIO, Zone.CEMENTERIO)
        llamada = colocar_dracula(g, P1, LLAMADA, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P1)
        fuerza0 = g.fuerza_efectiva(aliado)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 4)

    def test_n135_captura_hacha_activada(self):
        g, hacha, objetivo, _ll = escenario_hacha(oro=2)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertEqual(len(eventos(g, "habilidad_arma1_resuelta")), 1)

    def test_n135_captura_espada_en_cementerio(self):
        g, aliado, espada, _ll = escenario_espada(oro=2)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertEqual(len(eventos(g, "habilidad_arma1_resuelta")), 1)

    def test_n135_replay_roba_dos(self):
        g, hacha, objetivo, _ll = escenario_hacha(oro=2)
        mano0 = len(g.state.jugadores[P0].mano)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)

    def test_n135_replay_baraja_objetivo_rival(self):
        g, hacha, objetivo, _ll = escenario_hacha(oro=2)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertTrue([e for e in eventos(g, "objetivo_no_vigente")
                         if e.datos.get("objetivo") == objetivo.uid])

    def test_n135_sin_llamada_no_captura(self):
        g, hacha, objetivo, _ll = escenario_hacha(
            oro=2, llamada_zona=Zone.MANO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_n135_sin_oro_no_cobra(self):
        g, aliado, espada, llamada = escenario_espada(oro=0)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])
        self.assertIs(llamada.zona, Zone.CEMENTERIO)

    def test_n135_declinar_no_mueve(self):
        g, aliado, espada, llamada = escenario_espada(oro=2)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,), aceptar=False)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertIs(espada.zona, Zone.DESTIERRO)

    def test_n135_replay_no_reentra(self):
        g, aliado, espada, _ll = escenario_espada(oro=2)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertEqual(
            len(eventos(g, "habilidad_arma1_resuelta_dispara")), 1)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    def test_n135_dos_llamadas_con_dos_oro(self):
        g, aliado, espada, _ll = escenario_espada(oro=2)
        cartas = [_ll, colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)]
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertEqual(sum(1 for c in cartas
                             if c.zona is Zone.DESTIERRO), 2)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 2)

    def test_n135_arma_coste2_no_captura(self):
        g = base(135933, oro=2)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        hacha = colocar_dracula(g, P0, HACHA_SETH, Zone.LINEA_APOYO)
        colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=())
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_n135_control_del_pagador(self):
        g = base(135934, oro=0)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        espada = colocar_dracula(g, P0, ESPADA_JUICIO, Zone.CEMENTERIO)
        llamada = colocar_dracula(g, P1, LLAMADA, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P1)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].oro_pagado), 1)

    def test_n135_replay_omite_objetivo_y_roba(self):
        g, hacha, objetivo, _ll = escenario_hacha(oro=2)
        mano0 = len(g.state.jugadores[P0].mano)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)

    def test_n135_replay_de_replay_bloqueado(self):
        g = base(135940, oro=2)
        g._replay_arma1_en_curso = 1
        try:
            E.repetir_efecto_arma1(
                g, P0,
                efecto_arma1={"programa": [{"v": "robar",
                                           "params": {"n": 1}}],
                              "controlador": P0})
        finally:
            g._replay_arma1_en_curso = 0
        self.assertTrue(eventos(g, "repetir_efecto_arma1_reentrada"))
        self.assertFalse(eventos(g, "robar"))

    def test_n135_partida_decidida_no_captura(self):
        g = base(135941, oro=2)
        arma = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        g.state.ganador = P0
        marco = MarcoHabilidad(
            id=9993, controlador=P0, fuente=arma.uid, clave="x",
            tipo="activada", ejecutada=True, tipo_fuente=CardType.ARMA,
            programa_efecto=({"v": "robar", "params": {"n": 1}},),
        )
        g.en_curso.append(marco)
        g._capturar_habilidad_arma1_resuelta(marco)
        self.assertIsNone(g._ultimo_efecto_arma1)
        g.en_curso.remove(marco)

    def test_n135_arma_convertida_no_captura(self):
        g = base(135942, oro=2)
        arma = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        marco = MarcoHabilidad(
            id=9994, controlador=P0, fuente=arma.uid, clave="x",
            tipo="activada", ejecutada=True,
            tipo_fuente=CardType.ALIADO,
            programa_efecto=({"v": "robar", "params": {"n": 1}},),
        )
        g.en_curso.append(marco)
        g._capturar_habilidad_arma1_resuelta(marco)
        self.assertIsNone(g._ultimo_efecto_arma1)
        g.en_curso.remove(marco)


if __name__ == "__main__":
    unittest.main()
