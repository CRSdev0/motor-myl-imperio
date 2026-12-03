"""Lote 133 de la edicion Dracula: #1035 MURCIELAGO.

Clausulas de #1035 MURCIELAGO:
1. Cuando entra en juego, un Aliado oponente pierde tanta Fuerza como Aliados
   controles.
2. ... y distribuye esa misma cantidad de Fuerza entre tus Aliados
   permanentemente.
3. Roba dos cartas.
4. Una vez por turno, un jugador Bota cartas igual a los Aliados de distinta
   Fuerza en juego.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
MURCIELAGO = 1035
ALIADO_1 = 1039       # Rey de los Locolicos: Aliado de Fuerza 1
ALIADO_2 = 1152       # Duque Godofredo: Aliado de Fuerza 2
ALIADO_4 = 1006       # Vlad el Empalador: Aliado de Fuerza 4
TOTEM = 1083          # Bistritz: Totem (no es Aliado)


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


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona,
                           controlador=controlador)


def viva(g, jugador, numero, zona):
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador, n, numero=ALIADO_1):
    return [poner(g, jugador, numero, Zone.CASTILLO) for _ in range(n)]


def oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def resolver(g, *, objetivo=None, reparto=None, quien=None, limite=60):
    """Resuelve las elecciones del ETB/activada de Murcielago.

    ``reparto`` es ``{uid: cantidad}`` para las elecciones de cantidad; los
    Aliados sin entrada reciben 0 (salvo el ultimo, que recibe el resto).
    ``quien`` elige el jugador que Bota en la activada.
    """
    reparto = dict(reparto or {})
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        tipo = e.tipo.value
        if tipo == "orden":
            pendientes = [c for c in e.candidatos
                          if c not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(pendientes[0]))
        elif tipo == "cartas":
            if objetivo is not None and objetivo in e.candidatos:
                g.aplicar(Action.elegir_cartas((objetivo,)))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.n])))
        elif tipo == "opcion":
            if e.clave.startswith("repartir_fuerza:"):
                uid = int(e.clave.rsplit(":", 1)[1])
                cantidad = int(reparto.pop(uid, 0))
                g.aplicar(Action.elegir_opcion(str(cantidad)))
            elif e.clave == "murcielago_quien_bota":
                g.aplicar(Action.elegir_opcion(quien or "propio"))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            responder_dracula(g)
            return
    raise AssertionError("elecciones sin terminar")


def jugar_murcielago(g, **kw):
    carta = viva(g, P0, MURCIELAGO, Zone.MANO)
    oro(g, P0, 2)
    g.aplicar(Action.jugar(carta.uid))
    resolver(g, **kw)
    return carta


def activaciones(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


def _hasta_reparto(g, objetivo=None, limite=40):
    """Avanza orden/objetivo hasta la primera eleccion de cantidad."""
    for _ in range(limite):
        if not g.elecciones:
            break
        e = g.elecciones[0]
        if e.tipo.value == "opcion" and e.clave.startswith("repartir_fuerza"):
            return e
        if e.tipo.value == "orden":
            pend = [c for c in e.candidatos if c not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(pend[0]))
        elif e.tipo.value == "cartas":
            if objetivo is not None and objetivo in e.candidatos:
                g.aplicar(Action.elegir_cartas((objetivo,)))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.n])))
        else:
            break
    raise AssertionError("no se abrio la eleccion de reparto")


class Murcielago1035(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1035_entrada_del_catalogo(self):
        e = self.assert_entrada(MURCIELAGO, completo_carta=True)
        (fuerza, robo) = e["programa"]
        self.assertEqual(fuerza["evento"], "etb")
        self.assertEqual(robo["evento"], "etb")
        ranura = fuerza["objetivos_declaracion"][0]
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["filtro"], "aliado")
        perder, repartir = fuerza["pasos"]
        self.assertEqual(perder["v"], "modificar_fuerza")
        self.assertEqual(perder["params"]["signo"], "pierde")
        self.assertEqual(perder["params"]["duracion"], "permanente")
        self.assertEqual(perder["params"]["n"]["tipo"], "conteo")
        self.assertEqual(repartir["v"], "repartir_fuerza")
        self.assertEqual(repartir["params"]["duracion"], "permanente")
        self.assertEqual(repartir["params"]["n"]["tipo"], "conteo")
        self.assertEqual(robo["pasos"][0]["params"]["n"], 2)
        (activada,) = e["activadas"]
        self.assertTrue(activada["una_vez_por_turno"])
        elegir = activada["programa"][0]
        self.assertEqual(elegir["op"], "elegir_entre")
        claves = [o["clave"] for o in elegir["opciones"]]
        self.assertEqual(claves, ["propio", "rival"])
        for opcion in elegir["opciones"]:
            botar = opcion["pasos"][0]
            self.assertEqual(botar["v"], "botar")
            self.assertEqual(botar["params"]["n"]["distintos"], "fuerza")
            self.assertEqual(botar["params"]["a"], opcion["clave"])

    # --- clausula 1: perdida de Fuerza --------------------------------
    def test_c1035_pierde_tanta_fuerza_como_aliados_controlas(self):
        g = base(133001)
        castillo(g, P0, 8)
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)   # Fuerza 4
        poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO_2, Zone.LINEA_ATAQUE)
        # Murcielago entra y se cuenta a si mismo: 3 Aliados controlados.
        jugar_murcielago(g, objetivo=rival.uid)
        self.assertEqual(g.fuerza_efectiva(rival), 1)        # 4 - 3

    def test_c1035_la_perdida_es_permanente(self):
        g = base(133002)
        castillo(g, P0, 8)
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO_2, Zone.LINEA_ATAQUE)
        jugar_murcielago(g, objetivo=rival.uid)
        self.assertEqual(g.fuerza_efectiva(rival), 1)        # 4 - 3
        g._avanzar_turno()
        self.assertEqual(g.fuerza_efectiva(rival), 1)

    def test_c1035_el_objetivo_es_un_aliado_oponente(self):
        g = base(133003)
        castillo(g, P0, 8)
        a = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        b = poner(g, P1, ALIADO_2, Zone.LINEA_ATAQUE)
        totem = poner(g, P1, TOTEM, Zone.LINEA_APOYO)
        murcielago = viva(g, P0, MURCIELAGO, Zone.MANO)
        oro(g, P0, 2)
        g.aplicar(Action.jugar(murcielago.uid))
        # Antes del objetivo hay una eleccion de orden de entradas.
        while g.elecciones and g.elecciones[0].tipo.value == "orden":
            e = g.elecciones[0]
            pend = [c for c in e.candidatos if c not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(pend[0]))
        eleccion = next(e for e in g.elecciones
                        if e.tipo.value == "cartas")
        self.assertIn(a.uid, eleccion.candidatos)
        self.assertIn(b.uid, eleccion.candidatos)
        self.assertNotIn(totem.uid, eleccion.candidatos)
        resolver(g, objetivo=a.uid)

    def test_c1035_sin_aliado_oponente_roba_igual(self):
        g = base(133004)
        castillo(g, P0, 8)
        propio = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P0].mano)
        jugar_murcielago(g)
        self.assertEqual(g.fuerza_efectiva(propio), 2)      # no reparte
        # Se crea la carta (1), se juega (-1) y se roban dos (+2).
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 2)

    def test_c1035_roba_dos_cartas(self):
        g = base(133005)
        castillo(g, P0, 8)
        poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        murcielago = viva(g, P0, MURCIELAGO, Zone.MANO)
        antes = len(g.state.jugadores[P0].mano)
        oro(g, P0, 2)
        g.aplicar(Action.jugar(murcielago.uid))
        resolver(g, objetivo=g.state.jugadores[P1].linea_defensa[0].uid)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes - 1 + 2)

    # --- clausula 2: reparto ------------------------------------------
    def test_c1035_reparte_la_misma_cantidad(self):
        g = base(133010)
        castillo(g, P0, 8)
        a = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)   # 1
        b = poner(g, P0, ALIADO_2, Zone.LINEA_ATAQUE)    # 2
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        # Orden del reparto: a (Defensa), Murcielago (Defensa) y b (Ataque).
        murcielago = jugar_murcielago(g, objetivo=rival.uid,
                                      reparto={a.uid: 1})
        self.assertEqual(g.fuerza_efectiva(a), 2)
        # Murcielago no recibe nada y b (el ultimo) recibe el resto: 2.
        self.assertEqual(g.fuerza_efectiva(murcielago), 3)
        self.assertEqual(g.fuerza_efectiva(b), 4)
        # El reparto suma exactamente N = 3 (1 + 0 + 2).
        incrementos = (g.fuerza_efectiva(a) - 1
                       + g.fuerza_efectiva(b) - 2
                       + g.fuerza_efectiva(murcielago) - 3)
        self.assertEqual(incrementos, 3)

    def test_c1035_el_reparto_puede_concentrarse_en_uno(self):
        g = base(133011)
        castillo(g, P0, 8)
        a = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        b = poner(g, P0, ALIADO_2, Zone.LINEA_ATAQUE)
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        # Orden del reparto: Defensa (a, Murcielago) y luego Ataque (b).
        # Murcielago se lleva 0 y b recibe el resto (3).
        jugar_murcielago(g, objetivo=rival.uid, reparto={a.uid: 0})
        self.assertEqual(g.fuerza_efectiva(a), 1)
        self.assertEqual(g.fuerza_efectiva(b), 5)

    def test_c1035_el_reparto_es_permanente(self):
        g = base(133012)
        castillo(g, P0, 8)
        a = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        jugar_murcielago(g, objetivo=rival.uid, reparto={a.uid: 2})
        self.assertEqual(g.fuerza_efectiva(a), 3)
        g._avanzar_turno()
        self.assertEqual(g.fuerza_efectiva(a), 3)

    def test_c1035_con_un_solo_aliado_recibe_todo(self):
        g = base(133013)
        castillo(g, P0, 8)
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        murcielago = jugar_murcielago(g, objetivo=rival.uid)
        # Solo Murcielago: N = 1; pierde 1 y el propio Murcielago recibe el 1.
        self.assertEqual(g.fuerza_efectiva(rival), 3)
        self.assertEqual(g.fuerza_efectiva(murcielago), 4)

    def test_c1035_las_cantidades_no_superan_el_presupuesto(self):
        g = base(133014)
        castillo(g, P0, 8)
        a = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        b = poner(g, P0, ALIADO_2, Zone.LINEA_ATAQUE)
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        murcielago = viva(g, P0, MURCIELAGO, Zone.MANO)
        oro(g, P0, 2)
        g.aplicar(Action.jugar(murcielago.uid))
        eleccion = _hasta_reparto(g, objetivo=rival.uid)
        # N = 3 (Murcielago + a + b): la primera eleccion ofrece 0..3.
        self.assertEqual(eleccion.opciones, ("0", "1", "2", "3"))
        self.assertEqual(eleccion.clave, f"repartir_fuerza:{a.uid}")
        resolver(g, reparto={a.uid: 3})
        self.assertEqual(g.fuerza_efectiva(a), 4)

    def test_c1035_reparto_con_varios_pasos(self):
        g = base(133015)
        castillo(g, P0, 8)
        a = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)   # 1
        b = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)   # 2
        c = poner(g, P0, ALIADO_1, Zone.LINEA_ATAQUE)    # 1
        rival = poner(g, P1, ALIADO_4, Zone.LINEA_DEFENSA)
        # Orden: a, b, Murcielago (Defensa) y c (Ataque). N = 4.
        murcielago = jugar_murcielago(g, objetivo=rival.uid,
                                      reparto={a.uid: 1, b.uid: 1})
        self.assertEqual(g.fuerza_efectiva(a), 2)
        self.assertEqual(g.fuerza_efectiva(b), 3)
        self.assertEqual(g.fuerza_efectiva(murcielago), 3)
        self.assertEqual(g.fuerza_efectiva(c), 3)        # 1 + resto (2)

    # --- clausula 4: activada ----------------------------------------
    def _montar_fuerzas(self, seed, fuerzas):
        g = base(seed)
        castillo(g, P0, 8)
        castillo(g, P1, 8)
        murcielago = viva(g, P0, MURCIELAGO, Zone.LINEA_DEFENSA)
        for j, numero in fuerzas:
            poner(g, j, numero, Zone.LINEA_DEFENSA)
        return g, murcielago

    def test_c1035_bota_las_fuerzas_distintas(self):
        # Fuerzas en juego: 3 (Murcielago), 1, 2, 4 -> 4 valores distintos.
        g, murcielago = self._montar_fuerzas(
            133020, [(P0, ALIADO_1), (P0, ALIADO_2), (P1, ALIADO_4)])
        acts = activaciones(g, P0, murcielago.uid)
        self.assertEqual(len(acts), 1)
        antes = len(g.state.jugadores[P0].castillo)
        g.aplicar(acts[0])
        resolver(g, quien="propio")
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 4)

    def test_c1035_no_cuenta_aliados_repetidos(self):
        # Valores de Fuerza: 3 (Murcielago), 1 y 2 -> 3 distintos.
        g, murcielago = self._montar_fuerzas(
            133021, [(P0, ALIADO_1), (P0, ALIADO_1),
                     (P1, ALIADO_2), (P1, ALIADO_2)])
        acts = activaciones(g, P0, murcielago.uid)
        antes = len(g.state.jugadores[P0].castillo)
        g.aplicar(acts[0])
        resolver(g, quien="propio")
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 3)

    def test_c1035_el_controlador_elige_quien_bota(self):
        g, murcielago = self._montar_fuerzas(
            133022, [(P0, ALIADO_1), (P1, ALIADO_2), (P1, ALIADO_4)])
        acts = activaciones(g, P0, murcielago.uid)
        antes_p0 = len(g.state.jugadores[P0].castillo)
        antes_p1 = len(g.state.jugadores[P1].castillo)
        g.aplicar(acts[0])
        resolver(g, quien="rival")
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes_p0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes_p1 - 4)

    def test_c1035_una_vez_por_turno(self):
        g, murcielago = self._montar_fuerzas(
            133023, [(P0, ALIADO_1), (P1, ALIADO_2)])
        g.aplicar(activaciones(g, P0, murcielago.uid)[0])
        resolver(g, quien="propio")
        self.assertEqual(activaciones(g, P0, murcielago.uid), [])

    def test_c1035_la_activada_necesita_ventana(self):
        g, murcielago = self._montar_fuerzas(
            133024, [(P0, ALIADO_1), (P1, ALIADO_2)])
        g.state.tp = TP.INICIO_BATALLA
        g.state.activo = P1
        g.state.turno_de = P1
        self.assertEqual(activaciones(g, P0, murcielago.uid), [])


if __name__ == "__main__":
    unittest.main()
