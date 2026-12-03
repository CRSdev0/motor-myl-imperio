"""Contratos sintéticos de los 18 criterios aceptados del bloque C.

Cubre las piezas que no estaban implementadas o probadas tras B.5:

* C1-55/C1-06L: inmunidad a efectos de Armas, sin impedir la anexión.
* C2-59/C2-P1/C2-P2/C2-P3: no ganar habilidades, protecciones directas y
  reanudación de continuas.
* C3-39A/C3-39B/C3-54: continua que cesa, último portador y fuente silenciada.
* C4-35/C4-36/C4-58A/C4-58B: simultaneidad y «no puede salir».

No se añaden cartas al catálogo; las declaraciones y disparadas son fixtures.
Los criterios C1-56, C1-17, C2-60, C2-E y C3-50 tienen cobertura en las suites
existentes de control, silencio, duración y disparadas.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, Zone, colocar, definicion_libre, partida,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_INDESTRUCTIBLE,
)
from myl.engine.triggers import Disparador  # noqa: E402

P0, P1 = 0, 1


def _aliado(g):
    d = definicion_libre(g, CardType.ALIADO)
    return colocar(g, P0, d.numero, Zone.LINEA_DEFENSA)


def _arma(g):
    d = definicion_libre(g, CardType.ARMA)
    return colocar(g, P0, d.numero, Zone.LINEA_APOYO)


def _decl_aura(g, arma, *, fuerza=0, keyword=None):
    efectos = []
    if fuerza:
        efectos.append({"tipo": "fuerza", "valor": fuerza})
    if keyword:
        efectos.append({"tipo": "keyword", "keyword": keyword})
    g.continuas_declaradas[arma.def_id] = [C._Declaracion(
        clave="fixture:c_aura_arma",
        texto="Aura de prueba del Arma.",
        ambito="portador",
        efectos=efectos,
        condiciones=[],
        requiere_tipo="arma",
    )]


def _inmune_arma(g, portador, *, modo="arma"):
    g.restricciones_declaradas[portador.def_id] = [C._Declaracion(
        clave="fixture:c_inmune_arma",
        texto="No puede ser afectado por Armas.",
        objetivo="propia",
        prohibe="ser_afectado",
        fuentes_bloqueadas=modo,
    )]


def _no_ganar(g, portador):
    g.restricciones_declaradas[portador.def_id] = [C._Declaracion(
        clave="fixture:c_no_ganar",
        texto="No puede ganar habilidades.",
        objetivo="propia",
        prohibe="ganar_habilidad",
    )]


class C1InmunidadArmas(unittest.TestCase):
    def test_c1_55_inmunidad_bloquea_aura_de_arma(self):
        g = partida(71001)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, fuerza=2, keyword="furia")
        base = g.fuerza_efectiva(portador)
        portador.armas.append(arma.uid)

        _inmune_arma(g, portador)
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(
            C.keywords_con_auras(g, portador) & KW_FURIA)

        # C1-06L: la relación de portar no desaparece por la inmunidad.
        self.assertIn(arma.uid, portador.armas)
        g.restricciones_declaradas[portador.def_id] = []
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c1_55_arma_oponente_usa_controlador_efectivo(self):
        g = partida(71002)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, fuerza=2)
        portador.armas.append(arma.uid)
        _inmune_arma(g, portador, modo="arma_oponente")

        arma.controller = P1
        self.assertFalse(g.puede_ser_afectado(portador, arma)[0])
        arma.controller = P0
        self.assertTrue(g.puede_ser_afectado(portador, arma)[0])

    def test_c1_17_abu_no_impide_jugar_arma_sobre_rival(self):
        g = partida(71004)
        colocar(g, P0, 224, Zone.LINEA_APOYO)      # Abu Simbel
        d_arma = definicion_libre(g, CardType.ARMA)
        arma = colocar(g, P0, d_arma.numero, Zone.MANO)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        for _ in range(3):
            g.state.oro_de_prueba(P0)

        g.aplicar(Action.jugar(arma.uid, objetivo=rival.uid))

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, rival.armas)
        self.assertEqual((arma.owner, arma.controller), (P0, P1))
        self.assertEqual(g.state.log.of_type("control_cambiado"), [])

    def test_c1_06l_anexion_legal_aunque_el_bono_este_impedido(self):
        g = partida(71003)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, fuerza=2)
        _inmune_arma(g, portador)
        for _ in range(3):
            g.state.oro_de_prueba(P0)

        self.assertIs(g._validar_portador_arma(P0, arma, portador.uid),
                      portador)


class C2Habilidades(unittest.TestCase):
    def test_c2_59_no_ganar_bloquea_aura_pero_no_impresa(self):
        g = partida(72001)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)  # Indestructible
        arma = _arma(g)
        _decl_aura(g, arma, keyword="furia")
        portador.armas.append(arma.uid)
        _no_ganar(g, portador)

        kws = C.keywords_con_auras(g, portador)
        self.assertFalse(kws & KW_FURIA)
        self.assertTrue(kws & KW_INDESTRUCTIBLE)

    def test_c2_p2_continuo_se_reanuda_al_cesar_el_bloqueo(self):
        g = partida(72002)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, keyword="furia")
        portador.armas.append(arma.uid)
        _no_ganar(g, portador)
        self.assertFalse(C.keywords_con_auras(g, portador) & KW_FURIA)

        g.restricciones_declaradas[portador.def_id] = []
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c2_60_no_ganar_y_no_perder_son_independientes(self):
        g = partida(72005)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)  # Indestructible
        _no_ganar(g, portador)
        g.restricciones_declaradas[portador.def_id].append(C._Declaracion(
            clave="fixture:c_no_pierde",
            texto="No puede perder su habilidad.",
            objetivo="propia", prohibe="perder_habilidad",
        ))
        E.perder_habilidad(g, P1, carta=portador.uid, duracion="turno")
        self.assertTrue(C.protegida(g, portador))
        self.assertTrue(C.keywords_con_auras(g, portador)
                        & KW_INDESTRUCTIBLE)

    def test_c2_p1_proteccion_directa_no_es_ganar_habilidad(self):
        g = partida(72003)
        portador = _aliado(g)
        _no_ganar(g, portador)
        g.restricciones_declaradas[portador.def_id].append(C._Declaracion(
            clave="fixture:c_no_destruido",
            texto="No puede ser destruido.",
            objetivo="propia", prohibe="ser_destruido",
        ))
        self.assertFalse(g.puede_destruir(portador))

    def test_c2_p3_arma_con_bono_bloqueado_se_anexa(self):
        g = partida(72004)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, keyword="indestructible")
        _no_ganar(g, portador)
        for _ in range(3):
            g.state.oro_de_prueba(P0)

        self.assertIs(g._validar_portador_arma(P0, arma, portador.uid),
                      portador)


class C3Salidas(unittest.TestCase):
    def test_c3_39a_la_continua_cesa_antes_de_la_salida(self):
        g = partida(73001)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, keyword="indestructible")
        portador.armas.append(arma.uid)
        self.assertTrue(g.es_indestructible(portador))

        g.destruir(arma)
        self.assertFalse(g.es_indestructible(portador))
        self.assertTrue(g.puede_destruir(portador))

    def test_c3_39b_ultimo_portador_en_disparada_de_salida(self):
        g = partida(73002)
        portador = _aliado(g)
        arma = _arma(g)
        portador.armas.append(arma.uid)
        base = g.fuerza_efectiva(portador)
        g.registro.registrar(arma.uid, Disparador(
            "salida", "fixture:c_ultimo_portador", [],
            params={"programa": [{"v": "modificar_fuerza", "params": {
                "carta": {"ref": "portador"}, "n": 2, "signo": "gana",
            }}]},
        ))

        g.destruir(arma)
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)

    def test_c3_39b_salida_por_perdida_de_portador_conserva_contexto(self):
        g = partida(73004)
        d_totem = definicion_libre(g, CardType.TOTEM)
        fuente = colocar(g, P0, d_totem.numero, Zone.LINEA_APOYO)
        g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
            clave="fixture:c_capacidad_dos",
            texto="Tus Aliados pueden portar dos Armas.",
            ambito="aliados_propios",
            efectos=[{"tipo": "capacidad_armas", "n": 2}],
            condiciones=[],
        )]
        portador = _aliado(g)
        a1 = _arma(g)
        a2 = _arma(g)
        portador.armas.extend((a1.uid, a2.uid))
        base = g.fuerza_efectiva(portador)
        g.registro.registrar(a1.uid, Disparador(
            "salida", "fixture:c_salida_capacidad", [],
            params={"programa": [{"v": "modificar_fuerza", "params": {
                "carta": {"ref": "portador"}, "n": 2, "signo": "gana",
            }}]},
        ))
        g.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_totem_sale")
        g._revalidar_armas(force=True)

        self.assertEqual(portador.armas, [a2.uid])
        self.assertIs(a1.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)

    def test_c3_54_fuente_silenciada_no_dispara_su_salida(self):
        g = partida(73003)
        portador = _aliado(g)
        arma = _arma(g)
        portador.armas.append(arma.uid)
        g.registro.registrar(arma.uid, Disparador(
            "salida", "fixture:c_salida_silenciada", [], params={}))

        E.perder_habilidad(g, P0, carta=arma.uid, duracion="turno")
        g.destruir(arma)
        eventos = [e for e in g.state.log.of_type("salida_dispara")
                   if e.datos.get("carta") == arma.uid]
        self.assertEqual(len(eventos), 1)
        self.assertTrue(eventos[0].datos.get("suprimida"))
        self.assertFalse(any(e.tipo == "salida_efecto"
                             for e in g.state.log.events))


class C4Salidas(unittest.TestCase):
    def _pareja_con_indestructible(self, seed, *, destierro=False):
        g = partida(seed)
        portador = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, keyword="indestructible" if not destierro
                   else "indesterrable")
        portador.armas.append(arma.uid)
        return g, portador, arma

    def test_c4_35_destruccion_simultanea_salva_al_portador(self):
        for orden in ((0, 1), (1, 0)):
            g, portador, arma = self._pareja_con_indestructible(74001 + orden[0])
            lista = [portador, arma] if orden[0] == 0 else [arma, portador]
            g.destruir_varias(lista)
            self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
            self.assertIs(arma.zona, Zone.CEMENTERIO)

    def test_c4_36_destierro_simultaneo_salva_al_portador(self):
        for orden in ((0, 1), (1, 0)):
            g, portador, arma = self._pareja_con_indestructible(
                74010 + orden[0], destierro=True)
            lista = [portador, arma] if orden[0] == 0 else [arma, portador]
            g.desterrar_varias(lista)
            self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
            self.assertIs(arma.zona, Zone.DESTIERRO)

    def test_c4_58a_no_puede_salir_bloquea_destruir_y_desterrar(self):
        g = partida(74020)
        portador = _aliado(g)
        g.restricciones_declaradas[portador.def_id] = [C._Declaracion(
            clave="fixture:c_no_sale", texto="No puede salir del juego.",
            objetivo="propia", prohibe="salir_del_juego",
        )]
        self.assertFalse(g.state.puede_salir_del_juego(portador))
        self.assertFalse(g.destruir(portador))
        self.assertFalse(g.desterrar(portador))
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)

    def test_c4_58b_simultaneo_con_no_sale_conserva_al_portador(self):
        for orden in ((0, 1), (1, 0)):
            g = partida(74030 + orden[0])
            portador = _aliado(g)
            arma = _arma(g)
            E.conceder_estado(g, P0, estado="no_sale", carta=portador.uid,
                              duracion="turno", fuente=arma)
            lista = [portador, arma] if orden[0] == 0 else [arma, portador]
            g.destruir_varias(lista)
            self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
            self.assertIs(arma.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
