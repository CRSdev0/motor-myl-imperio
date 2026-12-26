"""Lote 134 de la edicion Dracula: #1194 BATHORY.

Clausulas de #1194 BATHORY:
1. Cuando este Aliado sea afectado por un efecto oponente...
2. ... si ataco este turno o el anterior...
3. ... Destierra un Aliado que lo haya bloqueado este turno o el anterior...
4. ... y dos cartas del fondo de un Castillo.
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
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
BATHORY = 1194
ALIADO = 1152         # Duque Godofredo: Aliado de Fuerza 2
ALIADO_2 = 1039       # Rey de los Locolicos: Aliado de Fuerza 1
ABRAHAM = 1041        # activada: un Aliado gana 1 de Fuerza e Indestructible
BOLA = 1159           # Talisman: Destruye una carta en juego que no sea Oro
NOMBRES_CASTILLO = (1001, 1002, 1003, 1004, 1005, 1006)


def base(seed: int, *, turno_de: int = P0):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = P1 if turno_de == P0 else P0
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador, numeros=NOMBRES_CASTILLO):
    return [poner(g, jugador, n, Zone.CASTILLO) for n in numeros]


def historial_ataque(g, jugador, inst, *, turno=None):
    if turno is None:
        g.state.registrar_historial(jugador, "ataque", inst=inst)
        return
    anterior = g.state.turno
    g.state.turno = turno
    g.state.registrar_historial(jugador, "ataque", inst=inst)
    g.state.turno = anterior


def historial_bloqueo(g, jugador, bloqueador, atacante, *, turno=None):
    if turno is None:
        g.state.registrar_historial(jugador, "bloqueo", inst=bloqueador,
                                    objeto=atacante)
        return
    anterior = g.state.turno
    g.state.turno = turno
    g.state.registrar_historial(jugador, "bloqueo", inst=bloqueador,
                                objeto=atacante)
    g.state.turno = anterior


def efectos(g, nombre):
    return [e for e in g.state.log.events if e.tipo == nombre]


def disparos(g):
    return efectos(g, "afectado_dispara")


def desterrar_y_elegir(g, *, castillo_opcion="propio", bloqueador=None):
    """Resuelve las elecciones de Bathory (bloqueador y Castillo)."""
    for _ in range(30):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "cartas":
            elegido = bloqueador if (bloqueador is not None
                                     and bloqueador in e.candidatos) \
                else e.candidatos[0]
            g.aplicar(Action.elegir_cartas((elegido,)))
        elif e.tipo.value == "opcion":
            if e.clave in ("bathory_castillo", f"habilidad_modo:{e.jugador}:afectado:bathory_destierra_bloqueador_y_fondo"):
                g.aplicar(Action.elegir_opcion(castillo_opcion))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "respuesta":
            responder_dracula(g)
        else:
            responder_dracula(g)
            return
    raise AssertionError("elecciones sin terminar")


class Bathory1194(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1194_entrada_del_catalogo(self):
        e = self.assert_entrada(BATHORY, completo_carta=True)
        (trigger,) = e["programa"]
        self.assertEqual(trigger["evento"], "afectado")
        self.assertNotIn("op", trigger)
        condicion = trigger["condiciones"][0]
        self.assertEqual(condicion["tipo"], "alguna")
        self.assertEqual([c["turno"] for c in condicion["condiciones"]],
                         ["este", "anterior"])
        for sub in condicion["condiciones"]:
            self.assertEqual(sub["evento"], "ataque")
            self.assertTrue(sub["fuente"])
        modos = trigger["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["propio", "rival"])
        for modo in modos:
            bloqueador,desterrar=modo["pasos"]
            (ranura,) = modo["objetivos_declaracion"]
            self.assertEqual(ranura["clave"], "bathory_bloqueador_historico")
            self.assertEqual((ranura["minimo"],ranura["n"]), (1,1))
            self.assertTrue(ranura["en_medida_de_lo_posible"])
            self.assertEqual(bloqueador, {"v":"desterrar",
                "params":{"carta":{"ref":ranura["clave"]}}})
            self.assertEqual(desterrar["v"], "desterrar")
            self.assertEqual(desterrar["params"]["zonas"], ["fondo_castillo"])
            self.assertEqual(desterrar["params"]["a"],
                             "controlador" if modo["id"] == "propio" else "rival")

    # --- clausula 1: disparo por efecto oponente ----------------------
    def test_c1194_dispara_con_un_efecto_oponente(self):
        g = base(134001)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1194_no_dispara_con_un_efecto_propio(self):
        g = base(134002)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P0, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])
        self.assertEqual(len(g.state.jugadores[P0].castillo), 6)

    def test_c1194_no_dispara_por_un_efecto_sobre_otra_carta(self):
        g = base(134003)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=otro.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_c1194_dispara_si_la_destruyen(self):
        g = base(134004)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        E.aplicar(g, ["destruir"], P1, n=1, carta=bathory.uid, a="rival")
        self.assertIs(bathory.zona, Zone.CEMENTERIO)
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1194_dispara_con_un_verbo_que_elige_al_resolver(self):
        # "Destruye hasta una carta de coste 3 o menos" sin objetivo declarado:
        # el verbo abre su propia elección y mueve después. El evento posterior
        # también debe dispararse (instantánea previa en _resolver_eleccion).
        g = base(134019)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        E.aplicar(g, ["destruir"], P1, n=1, hasta=True, a="todos",
                  filtro="coste_3_o_menos")
        eleccion = next(e for e in g.elecciones if e.tipo.value == "cartas")
        self.assertIn(bathory.uid, eleccion.candidatos)
        g.aplicar(Action.elegir_cartas((bathory.uid,)))
        self.assertIs(bathory.zona, Zone.CEMENTERIO)
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.DESTIERRO)

    def test_c1194_un_solo_disparo_por_efecto(self):
        g = base(134005, turno_de=P1)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        abraham = colocar_dracula(g, P1, ABRAHAM, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        acts = [a for a in g.acciones_legales(P1)
                if a.tipo.name == "ACTIVAR_HABILIDAD"
                and a.uid == abraham.uid]
        g.aplicar(acts[0])
        g.aplicar(Action.elegir_cartas((bathory.uid,)))
        desterrar_y_elegir(g)
        # Dos verbos del mismo efecto (Fuerza + keyword) -> un solo disparo.
        self.assertEqual(len(disparos(g)), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    # --- clausula 2: ataco este turno o el anterior -------------------
    def test_c1194_no_dispara_sin_ataque(self):
        g = base(134006)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_c1194_dispara_si_ataco_el_turno_anterior(self):
        g = base(134007)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory, turno=g.state.turno - 1)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 1)

    def test_c1194_no_dispara_si_ataco_hace_dos_turnos(self):
        g = base(134008)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory, turno=g.state.turno - 2)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_c1194_el_historial_de_ataque_se_anota_al_declarar(self):
        g = base(134009)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bathory.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([bathory.uid])
        self.assertEqual(
            g.state.contar_historial(P0, "este", "ataque",
                                     uid=bathory.uid,
                                     token=bathory.orden_entrada), 1)

    # --- clausula 3: bloqueador --------------------------------------
    def test_c1194_el_bloqueo_se_registra_al_declarar(self):
        g = base(134010)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        for c in (bathory, bloqueador):
            c.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([bathory.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([(bloqueador.uid, bathory.uid)])
        registros = [r for r in g.state.jugadores[P0].historial
                     if r.evento == "bloqueo"]
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].uid, bloqueador.uid)
        self.assertEqual(registros[0].objeto_uid, bathory.uid)

    def test_c1194_destierra_al_bloqueador(self):
        g = base(134011)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.DESTIERRO)

    def test_c1194_elige_entre_dos_bloqueadores(self):
        g = base(134012)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        uno = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        otro = poner(g, P1, ALIADO_2, Zone.LINEA_ATAQUE)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, uno, bathory)
        historial_bloqueo(g, P0, otro, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        eleccion_castillo = g.elecciones[0]
        self.assertEqual(eleccion_castillo.tipo.value, "opcion")
        self.assertIn("propio", eleccion_castillo.opciones)
        g.aplicar(Action.elegir_opcion("propio"))
        self.assertTrue(g.elecciones)
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.tipo.value, "cartas")
        self.assertEqual(eleccion.parametro, "objetivo")
        self.assertEqual(set(eleccion.candidatos), {uno.uid, otro.uid})
        desterrar_y_elegir(g, bloqueador=otro.uid, castillo_opcion="rival")
        self.assertIs(otro.zona, Zone.DESTIERRO)
        self.assertIs(uno.zona, Zone.LINEA_DEFENSA)

    def test_c1194_no_destierra_bloqueador_que_ya_salio(self):
        g = base(134013)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        g.state.mover(bloqueador, Zone.CEMENTERIO, razon="prueba")
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1194_no_destierra_bloqueador_de_hace_dos_turnos(self):
        g = base(134014)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory,
                          turno=g.state.turno - 2)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.LINEA_DEFENSA)

    # --- clausula 4: fondo de un Castillo ----------------------------
    def test_c1194_destierra_las_dos_del_fondo(self):
        g = base(134015)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g, castillo_opcion="propio")
        self.assertEqual([g.state.nombre_de(c)
                          for c in g.state.jugadores[P0].destierro],
                         ["MUMA PADURII", "VLAD EL EMPALADOR"])
        self.assertEqual([g.state.nombre_de(c)
                          for c in g.state.jugadores[P0].castillo],
                         ["EL LOBO", "PALADÍN HARKER", "BALAUR",
                          "ÁNGEL JEREMIEL"])

    def test_c1194_puede_elegir_el_castillo_rival(self):
        g = base(134016)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        castillo(g, P1)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g, castillo_opcion="rival")
        self.assertEqual(len(g.state.jugadores[P0].castillo), 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 4)

    def test_c1194_sin_bloqueador_igual_destierra_del_fondo(self):
        g = base(134017)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1194_dispara_con_un_talisman_oponente(self):
        g = base(134018, turno_de=P1)
        bathory = colocar_dracula(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        bola = colocar_dracula(g, P1, BOLA, Zone.MANO)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        g.state.oro_de_prueba(P1)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(bola.uid))
        g.aplicar(Action.elegir_cartas((bathory.uid,)))
        desterrar_y_elegir(g)
        self.assertIs(bathory.zona, Zone.CEMENTERIO)
        self.assertIs(bloqueador.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)


if __name__ == "__main__":
    unittest.main()
