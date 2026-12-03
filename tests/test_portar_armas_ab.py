"""Pruebas de los lotes A y B del encargo de portar Armas.

Cubre:
* A: portador propio/oponente en jugada ordinaria, restricciones escritas,
  sin coste, sin portador valido, coherencia acciones/ejecutor, control.
* B1: requisitos iniciales vs continuos y limpieza de portador invalido.
* B2: capacidad de multiples Armas y retirada de excedentes.
* B3: recuperacion de control que invalida al portador.
* B4: continua de proteccion antes de la disparada de entrada.

Las cartas ficticias son declaraciones inyectadas en la partida; no se anaden
entradas al catalogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    partida, relleno,
)
from myl.engine import GameError  # noqa: E402
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.actions import ActionType  # noqa: E402

P0, P1 = 0, 1


def _oro(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class _ListaEspia(list):
    """Lista de Armas que registra el maximo anexado a la vez."""

    def __init__(self):
        super().__init__()
        self.maximo = 0

    def _registrar(self):
        self.maximo = max(self.maximo, len(self))

    def append(self, item):
        super().append(item)
        self._registrar()

    def extend(self, items):
        super().extend(items)
        self._registrar()

    def insert(self, indice, item):
        super().insert(indice, item)
        self._registrar()


def _arma_y_portador(g, *, jugador=0, arma=187, portador=77,
                     zona_portador=Zone.LINEA_DEFENSA):
    a = colocar(g, jugador, arma, Zone.MANO)
    p = colocar(g, 1 - jugador if jugador == 0 else 0, portador, zona_portador)
    _oro(g, jugador, 3)
    return a, p


class LoteA(PlantillaCartas):
    def test_arma_ordinaria_sobre_aliado_propio_y_oponente(self):
        for rival in (False, True):
            with self.subTest(rival=rival):
                g = partida(11001 + int(rival))
                arma = colocar(g, P0, 187, Zone.MANO)
                portador = colocar(g, P1 if rival else P0, 77,
                                    Zone.LINEA_DEFENSA)
                _oro(g, P0, 2)
                accion = Action.jugar(arma.uid, objetivo=portador.uid)
                self.assertIn(accion, g.acciones_legales(P0))
                g.aplicar(accion)
                self.assertIs(arma.zona, Zone.LINEA_APOYO)
                self.assertEqual(arma.owner, P0)
                self.assertEqual(arma.controller, portador.controller)
                self.assertIn(arma.uid, portador.armas)

    def test_restriccion_escrita_solo_propios_rechaza_rival(self):
        g = partida(11003)
        arma = colocar(g, P0, 187, Zone.MANO)
        g.habilidades.setdefault(arma.def_id, {})["portadores"] = "propios"
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        self.assertNotIn(Action.jugar(arma.uid, objetivo=rival.uid),
                         g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(arma.uid, objetivo=rival.uid))
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(rival.armas, [])

    def test_restriccion_escrita_solo_oponente_rechaza_propio(self):
        g = partida(11004)
        arma = colocar(g, P0, 187, Zone.MANO)
        g.habilidades.setdefault(arma.def_id, {})["portadores"] = "oponentes"
        propio = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        self.assertNotIn(Action.jugar(arma.uid, objetivo=propio.uid),
                         g.acciones_legales(P0))
        self.assertIn(Action.jugar(arma.uid, objetivo=rival.uid),
                      g.acciones_legales(P0))

    def test_sin_portador_valido_no_ofrece_ni_cobra(self):
        g = partida(11005)
        arma = colocar(g, P0, 187, Zone.MANO)
        _oro(g, P0, 2)
        oro_antes = len(g.state.jugadores[P0].oro_pagado)
        self.assertFalse(any(
            a.tipo is ActionType.JUGAR_CARTA and a.uid == arma.uid
            for a in g.acciones_legales(P0)
        ))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(arma.uid, objetivo=None))
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), oro_antes)

    def test_jugar_sin_coste_sobre_rival(self):
        g = partida(11006)
        arma = colocar(g, P0, 187, Zone.MANO)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        resultado = E.jugar(
            g, P0, origen="mano", filtro="arma", portador=rival.uid,
            sin_coste=True,
        )
        self.assertTrue(resultado["movida"])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, rival.armas)

    def test_acciones_y_ejecutor_coinciden(self):
        g = partida(11007)
        arma = colocar(g, P0, 187, Zone.MANO)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        accion = Action.jugar(arma.uid, objetivo=rival.uid)
        self.assertIn(accion, g.acciones_legales(P0))
        g.aplicar(accion)
        self.assertIn(arma.uid, rival.armas)

    def test_aura_continua_usa_al_controlador_del_portador(self):
        g = partida(11009)
        arma = colocar(g, P0, 187, Zone.MANO)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        aliado_p0 = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        g.aplicar(Action.jugar(arma.uid, objetivo=rival.uid))
        g.continuas_declaradas[arma.def_id] = [C._Declaracion(
            clave="fixture:aura_arma",
            texto="Tus Aliados ganan 1 de Fuerza.",
            ambito="aliados_propios",
            efectos=[{"tipo": "fuerza", "valor": 1}],
            condiciones=[],
        )]
        base_rival = g.db.get(rival.def_id).fuerza
        base_p0 = g.db.get(aliado_p0.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(rival), base_rival + 1)
        self.assertEqual(g.fuerza_efectiva(aliado_p0), base_p0)

    def test_disparada_de_ataque_usa_al_controlador_del_portador(self):
        g = partida(11010)
        arma = colocar(g, P0, 287, Zone.MANO)      # Espada Divina
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 8)
        relleno(g, P1, Zone.CASTILLO, 8)
        _oro(g, P0, 5)
        g.aplicar(Action.jugar(arma.uid, objetivo=rival.uid))
        while g.elecciones:
            e = g.elecciones[0]
            if e.opciones:
                g.aplicar(Action.elegir_opcion(
                    "totems" if "totems" in e.opciones else tuple(e.opciones)[0]))
            elif e.candidatos:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
            else:
                g.aplicar(Action.elegir_cartas(()))
        rival.turno_entrada_juego = -1
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        mano_b = len(g.state.jugadores[P1].mano)
        castillo_a = len(g.state.jugadores[P0].castillo)
        g._declarar_ataque([rival.uid])
        while g.elecciones:
            e = g.elecciones[0]
            if e.opciones:
                g.aplicar(Action.elegir_opcion(
                    "totems" if "totems" in e.opciones else tuple(e.opciones)[0]))
            elif e.candidatos:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
            else:
                g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_b + 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_a - 3)

    def test_permiso_temporal_no_restringe_al_portador_rival(self):
        g = partida(11011)
        arma = colocar(g, P0, 187, Zone.MANO)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        g.habilidades.setdefault(arma.def_id, {})[
            "momentos_jugar"] = ["fase_final_propia"]
        _oro(g, P0, 2)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.activo = g.state.turno_de = 0
        g.state.inactivo = 1
        g.state.prioridad = 0
        self.assertIn(Action.jugar(arma.uid, objetivo=rival.uid),
                      g.acciones_legales(P0))

    def test_control_y_disparada_usan_al_controlador_del_portador(self):
        g = partida(11008)
        arma = colocar(g, P0, 187, Zone.MANO)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        colocar(g, P0, 77, Zone.LINEA_DEFENSA)  # objetivo de la activada
        _oro(g, P0, 2)
        g.aplicar(Action.jugar(arma.uid, objetivo=rival.uid))
        self.assertEqual((arma.owner, arma.controller), (P0, P1))
        # La activada del Arma se ofrece al controlador (P1), no al dueño.
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        _oro(g, P1, 2)
        acts = [a for a in g.acciones_legales(P1)
                if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == arma.uid]
        self.assertTrue(acts)
        self.assertEqual(g.acciones_legales(P0), [])


class LoteB1(PlantillaCartas):
    def test_requisito_inicial_de_fuerza_se_comprueba_al_portar(self):
        g = partida(11101)
        arma = colocar(g, P0, 187, Zone.MANO)
        g.habilidades.setdefault(arma.def_id, {})["requisitos_portador"] = {
            "fuerza_min": 5,
        }
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        self.assertNotIn(Action.jugar(arma.uid, objetivo=portador.uid),
                         g.acciones_legales(P0))
        portador.fuerza_mod = 3          # 2 + 3 = 5
        self.assertIn(Action.jugar(arma.uid, objetivo=portador.uid),
                      g.acciones_legales(P0))
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        self.assertIn(arma.uid, portador.armas)

    def test_requisito_inicial_de_coste_se_comprueba_al_portar(self):
        g = partida(11105)
        arma = colocar(g, P0, 187, Zone.MANO)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        coste = g.db.get(portador.def_id).coste_oro or 0
        requisitos = g.habilidades.setdefault(arma.def_id, {})
        requisitos["requisitos_portador"] = {"coste_min": coste + 1}
        _oro(g, P0, 2)
        self.assertNotIn(Action.jugar(arma.uid, objetivo=portador.uid),
                         g.acciones_legales(P0))
        requisitos["requisitos_portador"] = {"coste_max": coste}
        self.assertIn(Action.jugar(arma.uid, objetivo=portador.uid),
                      g.acciones_legales(P0))

    def test_requisito_inicial_de_raza_se_comprueba_al_portar(self):
        g = partida(11106)
        arma = colocar(g, P0, 187, Zone.MANO)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        definicion = g.state.definicion_efectiva(portador)
        requisitos = g.habilidades.setdefault(arma.def_id, {})
        _oro(g, P0, 2)
        for clave in ("raza", "raza_slug"):
            with self.subTest(clave=clave):
                correcta = getattr(definicion, clave)
                self.assertTrue(correcta)
                requisitos["requisitos_portador"] = {
                    clave: "raza_inexistente"}
                self.assertNotIn(
                    Action.jugar(arma.uid, objetivo=portador.uid),
                    g.acciones_legales(P0))
                requisitos["requisitos_portador"] = {clave: correcta}
                self.assertIn(
                    Action.jugar(arma.uid, objetivo=portador.uid),
                    g.acciones_legales(P0))

    def test_requisito_inicial_no_se_revalida_al_cambiar_fuerza(self):
        g = partida(11102)
        arma = colocar(g, P0, 187, Zone.MANO)
        g.habilidades.setdefault(arma.def_id, {})["requisitos_portador"] = {
            "fuerza_min": 5,
        }
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        portador.fuerza_mod = 3
        _oro(g, P0, 2)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        portador.fuerza_mod = -3
        g._revalidar_armas(force=True)
        self.assertIn(arma.uid, portador.armas)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_requisito_continuo_se_reevalua_y_va_al_cementerio(self):
        g = partida(11103)
        arma = colocar(g, P0, 187, Zone.MANO)
        g.habilidades.setdefault(arma.def_id, {})[
            "requisitos_portador_continuos"] = {"fuerza_min": 5}
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        portador.fuerza_mod = 3
        _oro(g, P0, 2)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        portador.fuerza_mod = -3
        g._revalidar_armas(force=True)
        self.assertNotIn(arma.uid, portador.armas)
        self.assertIs(arma.zona, Zone.CEMENTERIO)

    def test_portador_convertido_en_oro_limpia_el_arma(self):
        g = partida(11104)
        arma = colocar(g, P0, 187, Zone.MANO)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        E.convertir(g, P0, carta=portador.uid, a="oro", sin_habilidad=True)
        g._revalidar_armas(force=True)
        self.assertEqual(portador.armas, [])
        self.assertIs(arma.zona, Zone.CEMENTERIO)


class LoteB2(PlantillaCartas):
    def _fuente_capacidad(self, g, capacidad=2):
        d = definicion_libre(g, CardType.TOTEM)
        fuente = colocar(g, P0, d.numero, Zone.LINEA_APOYO)
        g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
            clave="fixture:capacidad_armas",
            texto="Tus Aliados pueden portar dos Armas.",
            ambito="aliados_propios",
            efectos=[{"tipo": "capacidad_armas", "n": capacidad}],
            condiciones=[],
        )]
        return fuente

    def test_sin_permiso_la_segunda_arma_se_rechaza(self):
        g = partida(11201)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        _oro(g, P0, 4)
        g.aplicar(Action.jugar(a1.uid, objetivo=portador.uid))
        self.assertNotIn(Action.jugar(a2.uid, objetivo=portador.uid),
                         g.acciones_legales(P0))

    def test_capacidad_dos_permite_segunda_arma_y_conserva_orden(self):
        g = partida(11202)
        fuente = self._fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        _oro(g, P0, 4)
        self.assertEqual(g.capacidad_armas(portador), 2)
        g.aplicar(Action.jugar(a1.uid, objetivo=portador.uid))
        g.aplicar(Action.jugar(a2.uid, objetivo=portador.uid))
        self.assertEqual(portador.armas, [a1.uid, a2.uid])

    def test_perder_capacidad_conserva_la_ultima_y_excedente_al_dueno(self):
        g = partida(11203)
        fuente = self._fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        _oro(g, P0, 4)
        g.aplicar(Action.jugar(a1.uid, objetivo=portador.uid))
        g.aplicar(Action.jugar(a2.uid, objetivo=portador.uid))
        a1.owner = P1                      # Arma ajena al portador
        g.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_fuente_sale")
        g._revalidar_armas(force=True)
        self.assertEqual(portador.armas, [a2.uid])
        self.assertIs(a1.zona, Zone.CEMENTERIO)
        self.assertIn(a1, g.state.jugadores[P1].cementerio)
        self.assertIn(a2.uid, portador.armas)

    def test_revalidacion_aplica_limite_uno_sin_declaracion(self):
        g = partida(11205)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.LINEA_APOYO)
        a2 = colocar(g, P0, 142, Zone.LINEA_APOYO)
        portador.armas.extend((a1.uid, a2.uid))
        self.assertEqual(g.capacidad_armas(portador), 1)
        g._revalidar_armas(force=True)
        self.assertEqual(portador.armas, [a2.uid])
        self.assertIs(a1.zona, Zone.CEMENTERIO)

    def test_poner_en_juego_lote_dos_armas_capacidad_uno_sin_exceso(self):
        g = partida(11206)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        espia = _ListaEspia()
        portador.armas = espia
        resultado = E.poner_en_juego(
            g, P0, n=2, desde="mano", filtro="arma",
            seleccion=(a1.uid, a2.uid), portador=portador.uid)
        self.assertEqual(resultado["estado"], "pendiente_cupo_portador")
        self.assertEqual(espia.maximo, 0)
        self.assertEqual(g.elecciones[0].minimo, 1)
        g.aplicar(Action.elegir_cartas((a1.uid,)))
        self.assertEqual(espia.maximo, 1)
        self.assertEqual(portador.armas, [a1.uid])
        self.assertIs(a2.zona, Zone.CEMENTERIO)
        self.assertIn(a2, g.state.jugadores[a2.owner].cementerio)

    def test_poner_en_juego_lote_dos_armas_capacidad_dos_entran(self):
        g = partida(11207)
        self._fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        espia = _ListaEspia()
        portador.armas = espia
        resultado = E.poner_en_juego(
            g, P0, n=2, desde="mano", filtro="arma",
            seleccion=(a1.uid, a2.uid), portador=portador.uid)
        self.assertFalse(g.elecciones)
        self.assertEqual(set(resultado["entrantes"]), {a1.uid, a2.uid})
        self.assertEqual(espia.maximo, 2)
        self.assertEqual(portador.armas, [a1.uid, a2.uid])

    def test_poner_en_juego_lote_tres_armas_capacidad_dos_recorta(self):
        g = partida(11208)
        self._fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        a3 = colocar(g, P0, 187, Zone.MANO)
        espia = _ListaEspia()
        portador.armas = espia
        resultado = E.poner_en_juego(
            g, P0, n=3, desde="mano", filtro="arma",
            seleccion=(a1.uid, a2.uid, a3.uid), portador=portador.uid)
        self.assertEqual(resultado["estado"], "pendiente_cupo_portador")
        self.assertEqual(g.elecciones[0].minimo, 2)
        self.assertEqual(espia.maximo, 0)
        g.aplicar(Action.elegir_cartas((a1.uid, a2.uid)))
        self.assertEqual(espia.maximo, 2)
        self.assertEqual(portador.armas, [a1.uid, a2.uid])
        self.assertIs(a3.zona, Zone.CEMENTERIO)
        self.assertIn(a3, g.state.jugadores[a3.owner].cementerio)

    def test_capacidad_desaparece_si_la_fuente_es_silenciada(self):
        g = partida(11204)
        fuente = self._fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.MANO)
        a2 = colocar(g, P0, 142, Zone.MANO)
        _oro(g, P0, 4)
        g.aplicar(Action.jugar(a1.uid, objetivo=portador.uid))
        g.aplicar(Action.jugar(a2.uid, objetivo=portador.uid))
        E.perder_habilidad(g, P1, carta=fuente.uid, duracion="turno")
        g._revalidar_armas(force=True)
        self.assertEqual(portador.armas, [a2.uid])
        self.assertIs(a1.zona, Zone.CEMENTERIO)


class LoteB3(PlantillaCartas):
    def _escenario(self, seed, *, con_abu):
        g = partida(seed)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA, controlador=P1)
        aliado.owner = P0
        arma = colocar(g, P1, 142, Zone.LINEA_APOYO)
        aliado.armas.append(arma.uid)
        if con_abu:
            colocar(g, P0, 224, Zone.LINEA_APOYO)
        return g, aliado, arma

    def test_recuperar_control_con_prohibicion_envia_arma_al_dueno(self):
        g, aliado, arma = self._escenario(11301, con_abu=True)
        self.assertEqual(E.ganar_control(g, P0, carta=aliado.uid, nuevo=P0),
                         [aliado.uid])
        self.assertEqual(aliado.controller, P0)
        self.assertEqual(arma.owner, P1)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertNotIn(arma.uid, aliado.armas)

    def test_recuperar_control_sin_prohibicion_conserva_el_arma(self):
        g, aliado, arma = self._escenario(11302, con_abu=False)
        self.assertEqual(E.ganar_control(g, P0, carta=aliado.uid, nuevo=P0),
                         [aliado.uid])
        self.assertEqual(aliado.controller, P0)
        self.assertEqual(arma.controller, P0)
        self.assertIn(arma.uid, aliado.armas)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)


class LoteB4(PlantillaCartas):
    def _arma_con_etb_y_continua(self, g):
        arma = colocar(g, P0, 142, Zone.MANO)
        g.habilidades[arma.def_id] = {
            "programa": [{
                "evento": "etb", "clave": "fixture:etb_destruye_portador",
                "op": "secuencia", "pasos": [{
                    "v": "destruir", "params": {"carta": "portador"},
                }],
            }],
            "continuas": [{
                "clave": "fixture:portador_indestructible",
                "texto": "El portador gana Indestructible.",
                "ambito": "portador", "requiere_tipo": "arma",
                "condiciones": [], "efectos": [{
                    "tipo": "keyword", "keyword": "indestructible",
                }],
            }],
        }
        g.continuas_declaradas[arma.def_id] = [C._Declaracion(
            clave="fixture:portador_indestructible",
            texto="El portador gana Indestructible.",
            ambito="portador", requiere_tipo="arma",
            efectos=[{"tipo": "keyword", "keyword": "indestructible"}],
            condiciones=[],
        )]
        return arma

    def test_fuente_silenciada_al_entrar_no_aplica_la_continua(self):
        g = partida(11402)
        arma = self._arma_con_etb_y_continua(g)
        d_aliado = definicion_libre(g, CardType.ALIADO)
        portador = colocar(g, P0, d_aliado.numero, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        # La fuente entra sin habilidad: ni su continua ni su ETB deben
        # aplicarse. Es la comprobación B4.2 de la frontera aceptada.
        E.entrada_sin_habilidad(
            g, P1, tipos=("arma",), quien="oponente")
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))

        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertFalse(g.es_indestructible(portador))
        self.assertTrue(g.puede_destruir(portador))

    def test_continua_de_indestructible_actua_antes_del_etb(self):
        g = partida(11401)
        arma = self._arma_con_etb_y_continua(g)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador.armas)


if __name__ == "__main__":
    unittest.main()
