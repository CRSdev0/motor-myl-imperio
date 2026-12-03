"""ARMAS-FINAL.1: silencio del portador y continuas de Armas.

Contratos A-F del encargo:

* A: el Aliado pierde sus habilidades propias; el Arma no silenciada sigue
  concediendo Fuerza y palabras clave.
* B: el Arma pierde sus habilidades; deja de conceder sus continuas, pero las
  habilidades propias del Aliado no se tocan.
* C: ``prohibe="ganar_habilidad"`` bloquea las palabras clave del Arma y
  conserva la Fuerza independiente y las habilidades impresas.
* D: silencio del Aliado + prohibición de ganar habilidades; al retirar solo la
  prohibición, las keywords del Arma vuelven aunque el Aliado siga silenciado.
* E: el Arma sale del juego; no quedan bonificaciones fantasma y el Aliado
  sigue sin sus habilidades impresas mientras dure el silencio.
* F: al terminar el silencio, el Aliado recupera sus habilidades propias y
  mantiene las del Arma, sin duplicar Fuerza ni keywords.

Se usan cartas reales: #141 Armadura Celestial, #171 Alas de Ángel,
#88 Matusalén, #123 Ángel Raziel (el filtro del programa es por nombre) y
#77 Moloch (Indestructible impresa). No se añaden cartas al catálogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    CardType, Zone, colocar, definicion_libre, partida,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_INDESTRUCTIBLE, KW_INDESTERRABLE, KW_IMBLOQUEABLE,
)

P0 = 0
ALIADO = 88          # Matusalén: sin keywords impresas
ALIADO_ANGEL = 123   # Ángel Raziel: el filtro de #171 es por nombre
ALIADO_INDESTRUCTIBLE = 77  # Moloch: Indestructible impresa
ALIADO_INDESTERRABLE = 16   # Semyazza: Indesterrable impresa
ARMADURA = 141
ALAS = 171


def _fuerza_base(g, carta):
    return g.db.get(carta.def_id).fuerza or 0


def _montar(numero_arma, numero_portador, seed):
    g = partida(seed)
    portador = colocar(g, P0, numero_portador, Zone.LINEA_DEFENSA)
    arma = colocar(g, P0, numero_arma, Zone.LINEA_APOYO)
    portador.armas.append(arma.uid)
    g.registrar_habilidades_de(arma)
    g.registrar_habilidades_de(portador)
    return g, portador, arma


def _no_ganar(g, portador):
    g.restricciones_declaradas[portador.def_id] = [C._Declaracion(
        clave="fixture:armas_final_1_no_ganar",
        texto="No puede ganar habilidades.",
        objetivo="propia",
        prohibe="ganar_habilidad",
    )]


def _montar_con_malleus(numero_arma, numero_portador, seed):
    """Aliado con Arma y silencio continuo real de #191 en la Reserva."""
    g, portador, arma = _montar(numero_arma, numero_portador, seed)
    malleus = colocar(g, P0, 191, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(malleus)
    E.nombrar(
        g, P0, efecto="elegido",
        nombre=g.state.nombre_de(portador), fuente=malleus,
    )
    return g, portador, arma, malleus


def _no_ganar_externo(g):
    """Restricción externa que no se apaga al silenciar al portador."""
    d = definicion_libre(g, CardType.TOTEM)
    fuente = colocar(g, P0, d.numero, Zone.LINEA_APOYO)
    g.restricciones_declaradas[fuente.def_id] = [C._Declaracion(
        clave="fixture:armas_final_1_no_ganar_externo",
        texto="Los Aliados no pueden ganar habilidades.",
        objetivo="aliado",
        alcance="ambos",
        prohibe="ganar_habilidad",
    )]
    return fuente


def _kw(g, carta):
    return C.keywords_con_auras(g, carta)


class ContratoASilencioDelAliado(unittest.TestCase):
    def test_141_conserva_fuerza_e_indesterrable(self):
        g, portador, arma = _montar(ARMADURA, ALIADO, 98101)
        base = _fuerza_base(g, portador)
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")

        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertIn(arma.uid, portador.armas)

    def test_171_conserva_las_tres_keywords(self):
        g, portador, arma = _montar(ALAS, ALIADO_ANGEL, 98102)
        base = _fuerza_base(g, portador)
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")

        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertIn(arma.uid, portador.armas)


class ContratoBSilencioContinuo(unittest.TestCase):
    def test_191_141_conserva_fuerza_e_indesterrable(self):
        g, portador, arma, malleus = _montar_con_malleus(
            ARMADURA, ALIADO, 98801)
        base = _fuerza_base(g, portador)
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertEqual(portador.armas, [arma.uid])

        g.state.mover(malleus, Zone.CEMENTERIO, razon="fixture_armas_final_2")
        self.assertFalse(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertEqual(portador.armas, [arma.uid])

    def test_191_171_conserva_las_tres_keywords(self):
        g, portador, arma, malleus = _montar_con_malleus(
            ALAS, ALIADO_ANGEL, 98802)
        base = _fuerza_base(g, portador)
        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(malleus, Zone.CEMENTERIO, razon="fixture_armas_final_2")
        self.assertFalse(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_191_prohibicion_externa_bloquea_y_se_retira_sin_quitar_silencio(self):
        g, portador, _arma, malleus = _montar_con_malleus(
            ARMADURA, ALIADO, 98803)
        base = _fuerza_base(g, portador)
        fuente = _no_ganar_externo(g)

        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.restricciones_declaradas[fuente.def_id] = []
        self.assertTrue(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(malleus, Zone.CEMENTERIO, razon="fixture_armas_final_2")
        self.assertFalse(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_191_arma_sale_deja_de_conceder_y_conserva_el_silencio(self):
        g, portador, arma, malleus = _montar_con_malleus(
            ARMADURA, ALIADO_INDESTRUCTIBLE, 98804)
        base = _fuerza_base(g, portador)
        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(arma, Zone.CEMENTERIO, razon="fixture_armas_final_2")

        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertNotIn(arma.uid, portador.armas)

        g.state.mover(malleus, Zone.CEMENTERIO, razon="fixture_armas_final_2")
        self.assertFalse(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)

    def test_191_impresa_vs_concedida(self):
        g, portador, _arma, _malleus = _montar_con_malleus(
            ARMADURA, ALIADO_INDESTRUCTIBLE, 98805)
        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_191_misma_keyword_impresa_y_concedida(self):
        g, portador, arma, malleus = _montar_con_malleus(
            ARMADURA, ALIADO_INDESTERRABLE, 98806)
        self.assertTrue(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(arma, Zone.CEMENTERIO, razon="fixture_armas_final_2")
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(malleus, Zone.CEMENTERIO, razon="fixture_armas_final_2")
        self.assertFalse(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)


class ContratoBSilencioDelArma(unittest.TestCase):
    def test_141_arma_silenciada_deja_de_conceder_pero_conserva_impresas(self):
        g, portador, arma = _montar(ARMADURA, ALIADO_INDESTRUCTIBLE, 98201)
        base = _fuerza_base(g, portador)
        self.assertTrue(any(
            "Indestructible" in k
            for k in g.db.get(portador.def_id).palabras_clave))

        E.perder_habilidad(g, P0, carta=arma.uid, duracion="fin_de_turno")

        self.assertFalse(C.silenciada(g, portador))
        self.assertTrue(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertIn(arma.uid, portador.armas)

    def test_171_arma_silenciada_deja_de_conceder_las_tres(self):
        g, portador, arma = _montar(ALAS, ALIADO_ANGEL, 98202)
        base = _fuerza_base(g, portador)

        E.perder_habilidad(g, P0, carta=arma.uid, duracion="fin_de_turno")

        self.assertFalse(C.silenciada(g, portador))
        self.assertTrue(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertIn(arma.uid, portador.armas)


class ContratoCProhibicionDeGanar(unittest.TestCase):
    def test_141_bloquea_indesterrable_y_conserva_fuerza_e_impresas(self):
        g, portador, _arma = _montar(
            ARMADURA, ALIADO_INDESTRUCTIBLE, 98301)
        base = _fuerza_base(g, portador)
        _no_ganar(g, portador)

        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.restricciones_declaradas[portador.def_id] = []
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_171_bloquea_sus_tres_keywords_y_se_reanuda(self):
        g, portador, _arma = _montar(ALAS, ALIADO_ANGEL, 98302)
        base = _fuerza_base(g, portador)
        _no_ganar(g, portador)

        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.restricciones_declaradas[portador.def_id] = []
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)


class ContratoDSilencioYProhibicion(unittest.TestCase):
    def test_141_retirar_solo_la_prohibicion_reactiva_el_arma(self):
        g, portador, arma = _montar(ARMADURA, ALIADO, 98401)
        base = _fuerza_base(g, portador)
        fuente = _no_ganar_externo(g)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")

        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.restricciones_declaradas[fuente.def_id] = []
        self.assertTrue(C.silenciada(g, portador))
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_171_retirar_solo_la_prohibicion_reactiva_el_arma(self):
        g, portador, arma = _montar(ALAS, ALIADO_ANGEL, 98402)
        base = _fuerza_base(g, portador)
        fuente = _no_ganar_externo(g)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")

        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))
        self.assertFalse(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.restricciones_declaradas[fuente.def_id] = []
        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)


class ContratoEDesaparicionDelArma(unittest.TestCase):
    def test_141_sin_arma_no_quedan_bonificaciones(self):
        g, portador, arma = _montar(
            ARMADURA, ALIADO_INDESTRUCTIBLE, 98501)
        base = _fuerza_base(g, portador)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(arma, Zone.CEMENTERIO, razon="fixture_armas_final_1")

        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertNotIn(arma.uid, portador.armas)

    def test_171_sin_arma_no_quedan_bonificaciones(self):
        g, portador, arma = _montar(ALAS, ALIADO_ANGEL, 98502)
        base = _fuerza_base(g, portador)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)

        g.state.mover(arma, Zone.CEMENTERIO, razon="fixture_armas_final_1")

        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)
        self.assertNotIn(arma.uid, portador.armas)


class ContratoFRecuperacion(unittest.TestCase):
    def test_141_al_expirar_el_silencio_vuelven_impresas_y_arma_sin_duplicar(self):
        g, portador, _arma = _montar(
            ARMADURA, ALIADO_INDESTRUCTIBLE, 98601)
        base = _fuerza_base(g, portador)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")
        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.expirar_efectos_fin_turno()

        self.assertFalse(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_171_al_expirar_el_silencio_vuelven_todas(self):
        g, portador, _arma = _montar(ALAS, ALIADO_ANGEL, 98602)
        base = _fuerza_base(g, portador)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")

        g.state.expirar_efectos_fin_turno()

        self.assertFalse(C.silenciada(g, portador))
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertTrue(_kw(g, portador) & KW_IMBLOQUEABLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)


class OrigenDeCadaKeyword(unittest.TestCase):
    def test_impresa_se_pierde_y_concedida_por_el_arma_se_conserva(self):
        g, portador, _arma = _montar(
            ARMADURA, ALIADO_INDESTRUCTIBLE, 98701)
        self.assertTrue(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")

        self.assertFalse(_kw(g, portador) & KW_INDESTRUCTIBLE)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

    def test_misma_keyword_de_dos_fuentes_depende_de_la_que_quede(self):
        g, portador, arma = _montar(
            ARMADURA, ALIADO_INDESTERRABLE, 98702)
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.mover(arma, Zone.CEMENTERIO, razon="fixture_armas_final_1")
        self.assertFalse(_kw(g, portador) & KW_INDESTERRABLE)

        g.state.expirar_efectos_fin_turno()
        self.assertTrue(_kw(g, portador) & KW_INDESTERRABLE)


if __name__ == "__main__":
    unittest.main()
