"""F1 Etapa 6b: Paso D en las habilidades disparadas (ECL-006 Q12; CP-043).

Criterio: ECL-006 Q12 («Paso D de las disparadas y su relación con APNAP»,
casos 18-22 del dictamen) adoptado por el director (`F1_adopciones.md`).
Sin ampliar el catálogo: los fixtures se inyectan en `game.habilidades` sobre
definiciones reales sin programa.

Contrato probado:
  - Cada disparada utilizada recorre su propio A-E: revalidación CP-001 ->
    Paso A (marca de uso) -> Paso B (`pagar_coste_disparador`) -> Paso D
    (ventana, `MarcoHabilidad` de tipo `disparada`) -> Paso E (programa).
  - Una ventana por habilidad, en el orden de resolución (activo antes que el
    oponente, CP-026). Ninguna ventana para el bloque APNAP ni para las tareas
    descartadas antes de su Paso A (CP-001). Las continuas no tienen ventana.
  - B5: `_disparar` no avanza al siguiente disparador mientras el anterior deja
    una elección (o ventana) pendiente.
  - Modo por defecto (`solo_si_hay_respuesta`): sin respuestas posibles no hay
    ventana y el log no cambia (huellas de `test_paso_d`).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.efectos import poner_en_juego  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.marcos import MarcoHabilidad, MarcoJugada  # noqa: E402
from tests import test_guerra_prioridad as G  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    declarar_resolucion, oros, poner,
)

P0, P1 = 0, 1
ROBAR = {"v": "robar", "params": {"n": 1}}


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def preparar(seed, turno_de=P0, modo="siempre"):
    game = O.preparar(seed, turno_de)
    game.modo_ventana_respuesta = modo
    return game


def ventana(game):
    if game.elecciones and game.elecciones[0].tipo is TipoEleccion.RESPUESTA:
        return game.elecciones[0]
    return None


def no_responder(game):
    game.aplicar(Action.no_responder())


def pasar_ventanas(game):
    n = 0
    while ventana(game) is not None and n < 40:
        no_responder(game)
        n += 1
    return n


def jugar_aliado(game, carta):
    """Juega ``carta`` y cierra las ventanas de la JUGADA (Paso D del Aliado):
    queda abierta, si la hay, la ventana de su primera disparada."""
    game.aplicar(Action.jugar(carta.uid))
    guardia = 0
    while ventana(game) is not None and guardia < 10:
        guardia += 1
        if not isinstance(game._marco_por_id(ventana(game).marco), MarcoJugada):
            break
        no_responder(game)


def ordenar(game, *claves):
    """Confirma el orden APNAP de las tareas del bloque (CP-001) por clave."""
    for clave in claves:
        e = game.elecciones[0]
        assert e.tipo.value == "orden", e.tipo
        etiquetas = {**e.candidatos_etiquetas, **e.orden_etiquetas}
        token = next(u for u, t in etiquetas.items() if clave in t)
        game.aplicar(Action.elegir_orden(token))


def ordenar_todo(game):
    """Ordena las tareas del bloque en el orden en que se ofrecen."""
    while (game.elecciones
           and game.elecciones[0].tipo is TipoEleccion.ORDEN):
        e = game.elecciones[0]
        game.aplicar(Action.elegir_orden(
            next(u for u in e.candidatos if u not in e.eleccion_uids)))


def correr(game):
    """Resuelve órdenes y contesta NO_RESPONDER hasta que no quede elección.
    Devuelve las ventanas de habilidad vistas, una por marco, como
    ``(clave, controlador)``."""
    vistas = []
    ultimo = None
    guardia = 0
    while game.elecciones and guardia < 80:
        guardia += 1
        e = game.elecciones[0]
        if e.tipo is TipoEleccion.RESPUESTA:
            marco = game._marco_por_id(e.marco)
            if isinstance(marco, MarcoHabilidad) and marco.id != ultimo:
                ultimo = marco.id
                vistas.append((marco.clave, marco.controlador))
            no_responder(game)
        elif e.tipo is TipoEleccion.ORDEN:
            ordenar_todo(game)
        else:
            raise AssertionError(f"elección inesperada: {e.tipo}")
    return vistas


def eventos(game, tipo):
    return game.state.log.of_type(tipo)


def tipos(game, *nombres):
    return [e.tipo for e in game.state.log.events if e.tipo in nombres]


def declaracion_etb(pasos, clave, coste=None, una_vez=False):
    decl = {"evento": "etb", "clave": clave, "op": "secuencia",
            "pasos": list(pasos)}
    if coste is not None:
        decl["coste"] = coste
    if una_vez:
        decl["una_vez_por_turno"] = True
    return decl


def aliado_etb(game, dueno, *declaraciones, pagar=True):
    """Aliado en la Mano cuyo programa son los disparadores ETB dados."""
    d = O.def_limpia(game, CardType.ALIADO)
    a = poner(game, d, dueno, Zone.MANO)
    game.habilidades[d.id] = {
        "nombre": "Fixture disparada", "programa": list(declaraciones),
        "completo": False, "completo_carta": False,
    }
    if pagar:
        oros(game, dueno, int(d.coste_oro or 0))
    return a


def etb_simple(clave, pasos=None, **kw):
    return declaracion_etb(pasos or [ROBAR], clave, **kw)


def etb_con_coste(clave, pasos=None):
    return declaracion_etb(
        [{"op": "pagar_coste_disparador"}, *(pasos or [ROBAR])], clave,
        coste={"tipo": "accion", "accion": "descartar", "n": 1}, una_vez=True)


def descartable(game, dueno):
    """Una carta en la Mano para pagar «Descartar 1»."""
    return poner(game, O.def_limpia(game, CardType.ALIADO), dueno, Zone.MANO)


def marco_de_habilidad(game):
    return next((m for m in reversed(game.en_curso)
                 if isinstance(m, MarcoHabilidad)), None)


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(id(e) for e in game.elecciones),
        tuple(m.id for m in game.en_curso), game.rng.getstate(),
        st.rng.getstate(),
    )


# ----------------------------------------------------------------------
# Una disparada = un A-E con su propio Paso D (casos 18, 21)
# ----------------------------------------------------------------------
class VentanaPorDisparada(unittest.TestCase):
    def test_etb_sin_coste_abre_ventana_antes_de_su_efecto(self):
        game = preparar(96001)
        a = aliado_etb(game, P0, etb_simple("fix:a"))
        jugar_aliado(game, a)
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(v.jugador, P1)                 # empieza el oponente
        marco = marco_de_habilidad(game)
        self.assertIsInstance(marco, MarcoHabilidad)
        self.assertEqual((marco.tipo, marco.fuente, marco.clave),
                         ("disparada", a.uid, "fix:a"))
        self.assertEqual(marco.controlador, P0)
        # Paso E aún no ha corrido
        self.assertEqual(eventos(game, "robar"), [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])
        self.assertFalse(a.jugandose)

    def test_el_coste_ya_esta_pagado_y_el_uso_marcado_en_la_ventana(self):
        game = preparar(96002)
        a = aliado_etb(game, P0, etb_con_coste("fix:c", [ROBAR]))
        recurso = descartable(game, P0)
        jugar_aliado(game, a)
        self.assertIsNotNone(ventana(game))
        self.assertIs(recurso.zona, Zone.CEMENTERIO)    # Paso B ya pagado
        self.assertIn("fix:c", a.habilidades_usadas)    # Paso A ya marcado
        self.assertEqual(eventos(game, "robar"), [])    # Paso E pendiente
        self.assertEqual(len(eventos(game, "coste_accion")), 1)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(eventos(game, "coste_accion")), 1)

    def test_orden_A_B_D_E_en_el_log(self):
        game = preparar(96003)
        a = aliado_etb(game, P0, etb_con_coste("fix:o", [ROBAR]))
        descartable(game, P0)
        jugar_aliado(game, a)
        self.assertEqual(tipos(game, "coste_accion", "robar"),
                         ["coste_accion"])
        pasar_ventanas(game)
        self.assertEqual(tipos(game, "coste_accion", "robar"),
                         ["coste_accion", "robar"])

    def test_modo_por_defecto_sin_respuesta_no_abre_ventana(self):
        game = preparar(96004, modo="solo_si_hay_respuesta")
        a = aliado_etb(game, P0, etb_simple("fix:d"))
        jugar_aliado(game, a)
        self.assertIsNone(ventana(game))
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(game.en_curso, [])

    def test_modo_por_defecto_con_respuesta_posible_si_abre_ventana(self):
        game = preparar(96005, modo="solo_si_hay_respuesta")
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        r = _respuesta_en_respuesta(game, P1)
        a = aliado_etb(game, P0, etb_simple("fix:e"))
        jugar_aliado(game, a)
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertIsInstance(game._marco_por_id(v.marco), MarcoHabilidad)
        self.assertIn(Action.jugar(r.uid), game.acciones_legales(P1))
        game.aplicar(Action.jugar(r.uid))
        pasar_ventanas(game)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(len(eventos(game, "robar")), 2)

    def test_modo_por_defecto_con_respuesta_impagable_cierra_sola(self):
        game = preparar(96006, modo="solo_si_hay_respuesta")
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        _respuesta_en_respuesta(game, P1, pagar=False)
        a = aliado_etb(game, P0, etb_simple("fix:f"))
        jugar_aliado(game, a)
        self.assertIsNone(ventana(game))
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_pureza_de_las_consultas_en_la_ventana_de_una_disparada(self):
        game = preparar(96007)
        a = aliado_etb(game, P0, etb_simple("fix:p"))
        jugar_aliado(game, a)
        marco = marco_de_habilidad(game)
        antes = foto(game)
        for _ in range(2):
            game.acciones_legales()
            game.acciones_legales(P0)
            game.acciones_legales(P1)
            game.respuestas_legales(P1, marco)
            game.quien_decide()
        self.assertEqual(foto(game), antes)

    def test_continua_no_abre_ventana_ni_marco(self):
        # Un Aliado sin disparadores no abre ninguna ventana al entrar
        # (modo `siempre`): solo la ventana de la propia jugada.
        game = preparar(96008)
        d = O.def_limpia(game, CardType.ALIADO)
        a = poner(game, d, P0, Zone.MANO)
        oros(game, P0, int(d.coste_oro or 0))
        jugar_aliado(game, a)
        self.assertTrue(all(not isinstance(m, MarcoHabilidad)
                            for m in game.en_curso))
        pasar_ventanas(game)
        self.assertEqual([m for m in eventos(game, "habilidad_activada")], [])


def _respuesta_en_respuesta(game, dueno, *, pagar=True):
    d = O.definicion_libre(game, CardType.TALISMAN, coste=1,
                           excluir=(251,))
    t = poner(game, d, dueno, Zone.MANO)
    declarar_resolucion(game, t, [ROBAR])
    game.habilidades[d.id]["resolucion_talisman"]["respuesta"] = {
        "categoria": "en_respuesta"}
    if pagar:
        oros(game, dueno, int(d.coste_oro or 0))
    return t


# ----------------------------------------------------------------------
# Varias disparadas: una ventana cada una, en orden (casos 18, 20, 22; B5)
# ----------------------------------------------------------------------
class VariasDisparadas(unittest.TestCase):
    def test_dos_etb_de_una_carta_secuencia_A1_D1_E1_A2_D2_E2(self):
        game = preparar(96010)
        a = aliado_etb(game, P0,
                       etb_simple("fix:t1", [ROBAR], una_vez=True),
                       etb_simple("fix:t2", [ROBAR], una_vez=True))
        jugar_aliado(game, a)
        ordenar(game, "fix:t1", "fix:t2")
        # D1 abierta: T2 no ha empezado (ni uso ni efecto) y T1 no ha resuelto
        v1 = ventana(game)
        self.assertIsNotNone(v1)
        self.assertEqual(marco_de_habilidad(game).clave, "fix:t1")
        self.assertIn("fix:t1", a.habilidades_usadas)
        self.assertNotIn("fix:t2", a.habilidades_usadas)
        self.assertEqual(eventos(game, "robar"), [])
        no_responder(game)                              # P1
        no_responder(game)                              # P0 -> E1
        # E1 corrió; D2 abierta con T2 aún sin efecto
        v2 = ventana(game)
        self.assertIsNotNone(v2)
        self.assertEqual(marco_de_habilidad(game).clave, "fix:t2")
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIn("fix:t2", a.habilidades_usadas)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 2)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])

    def test_B5_eleccion_pendiente_del_primero_detiene_al_segundo(self):
        game = preparar(96011, modo="solo_si_hay_respuesta")
        modo = {"op": "elegir_entre", "clave": "modo", "opciones": [
            {"clave": "x", "pasos": [ROBAR]},
            {"clave": "y", "pasos": [ROBAR, ROBAR]},
        ]}
        a = aliado_etb(game, P0,
                       declaracion_etb([modo], "fix:m"),
                       declaracion_etb([{"v": "generar_oro",
                                         "params": {"n": 3}}], "fix:g"))
        jugar_aliado(game, a)
        ordenar(game, "fix:m", "fix:g")
        # el primero espera su elección: el segundo NO ha corrido
        self.assertTrue(game.elecciones)
        self.assertEqual(game.elecciones[0].tipo, TipoEleccion.OPCION)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 0)
        game.aplicar(Action.elegir_opcion("x"))
        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 3)
        # el orden del log: primero el efecto del primero, luego el segundo
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "etb_efecto")],
            ["fix:m", "fix:g"])

    def _atacante_con_dos_disparadas(self, game, primera):
        d = O.def_limpia(game, CardType.ALIADO)
        a = poner(game, d, P0, Zone.LINEA_ATAQUE)
        game.habilidades[d.id] = {
            "nombre": "Fixture ataque", "programa": [
                {"evento": "ataque", "clave": "fix:a1", "op": "secuencia",
                 "pasos": primera},
                {"evento": "ataque", "clave": "fix:a2", "op": "secuencia",
                 "pasos": [{"v": "generar_oro", "params": {"n": 3}}]},
            ],
            "completo": False, "completo_carta": False,
        }
        game.registrar_habilidades_de(a)
        return a

    def test_B5_ataque_eleccion_pendiente_del_primero_detiene_al_segundo(self):
        game = preparar(96015, modo="solo_si_hay_respuesta")
        a = self._atacante_con_dos_disparadas(game, [
            {"op": "elegir_entre", "clave": "modo", "opciones": [
                {"clave": "x", "pasos": [ROBAR]},
                {"clave": "y", "pasos": [ROBAR, ROBAR]}]}])
        game.disparar_ataque(a)
        # ECL-015 Q1: dos disparadas del mismo jugador forman un bloque APNAP
        # y se confirma su orden (a1 primero).
        ordenar(game, "fix:a1", "fix:a2")
        self.assertEqual(game.elecciones[0].tipo, TipoEleccion.OPCION)
        # el segundo disparador NO ha corrido mientras el primero espera
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 0)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 0)
        game.aplicar(Action.elegir_opcion("x"))
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 3)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "ataque_efecto")],
            ["fix:a1", "fix:a2"])
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_B5_ataque_ventana_del_primero_detiene_al_segundo(self):
        game = preparar(96016)
        a = self._atacante_con_dos_disparadas(game, [ROBAR])
        game.disparar_ataque(a)
        ordenar(game, "fix:a1", "fix:a2")      # ECL-015 Q1: ORDEN del bloque
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(marco_de_habilidad(game).clave, "fix:a1")
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 0)
        no_responder(game)
        no_responder(game)                  # cierra D1; corre E1
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(marco_de_habilidad(game).clave, "fix:a2")
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 0)
        vistas = correr(game)
        self.assertEqual(vistas, [("fix:a2", P0)])      # D2 (ya abierta)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 3)
        self.assertEqual(game.en_curso, [])

    def test_tarea_descartada_antes_del_paso_A_no_tiene_ventana_ni_uso(self):
        # CP-001: dos disparadas comparten el único recurso de coste; la
        # segunda se descarta tras la primera y no abre ventana ni consume uso.
        game = preparar(96012)
        oro = {"v": "generar_oro", "params": {"n": 1}}
        a = aliado_etb(game, P0,
                       etb_con_coste("fix:c1", [oro]),
                       etb_con_coste("fix:c2", [oro]))
        recurso = descartable(game, P0)
        jugar_aliado(game, a)
        ordenar(game, "fix:c1", "fix:c2")
        self.assertEqual(marco_de_habilidad(game).clave, "fix:c1")
        vistas = correr(game)
        self.assertEqual([c for c, _ in vistas], ["fix:c1"])
        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertIn("fix:c1", a.habilidades_usadas)
        self.assertNotIn("fix:c2", a.habilidades_usadas)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "etb_efecto")), 1)
        self.assertEqual(game.en_curso, [])

    def test_bloque_de_ambos_jugadores_activo_antes_que_oponente(self):
        game = preparar(96013)
        a0 = aliado_etb(game, P0, etb_simple("fix:p0"))
        # observadores de entrada de ambos jugadores (bloque APNAP)
        obs = []
        for dueno in (P0, P1):
            d = O.def_limpia(game, CardType.TOTEM)
            o = poner(game, d, dueno, Zone.LINEA_APOYO)
            game.habilidades[d.id] = {
                "nombre": "Fixture observador", "programa": [{
                    "evento": "entrada", "clave": f"fix:obs{dueno}",
                    "frecuencia_entrada": "por_carta", "op": "secuencia",
                    "pasos": [ROBAR]}],
                "completo": False, "completo_carta": False,
            }
            game.registrar_habilidades_de(o)
            obs.append(o)
        jugar_aliado(game, a0)
        vistas = correr(game)
        self.assertEqual(sorted(c for c, _ in vistas),
                         ["fix:obs0", "fix:obs1", "fix:p0"])
        # todas las ventanas del activo (2 jugadores por ventana, rival
        # primero) preceden a las del oponente: el controlador de cada
        # habilidad se lee del marco
        controladores = [j for _, j in vistas]
        self.assertEqual(controladores, sorted(controladores))
        self.assertEqual(sorted(controladores), [0, 0, 1])
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])


class BloqueSimultaneo(unittest.TestCase):
    def test_dos_aliados_simultaneos_una_ventana_por_tarea_sin_ventana_de_bloque(self):
        game = preparar(96014)
        a = aliado_etb(game, P0, etb_simple("fix:s1"), pagar=False)
        b = aliado_etb(game, P0, etb_simple("fix:s2"), pagar=False)
        poner_en_juego(game, P0, n=2, desde="mano",
                       seleccion=(a.uid, b.uid))
        vistas = correr(game)
        # una ventana por tarea (y no una del bloque): cada clave una vez
        self.assertEqual(sorted(c for c, _ in vistas), ["fix:s1", "fix:s2"])
        self.assertEqual(len(eventos(game, "etb_efecto")), 2)
        self.assertEqual(game.en_curso, [])


class Auditoria(unittest.TestCase):
    def test_auditor_sin_hallazgos_con_ventanas_en_disparadas(self):
        game = preparar(96020)
        a = aliado_etb(game, P0, etb_con_coste("fix:au", [ROBAR]),
                       etb_simple("fix:au2"))
        descartable(game, P0)
        jugar_aliado(game, a)
        pasar_ventanas(game)
        auditor = Auditor()
        auditor.revisar(game.state.log.events)
        self.assertEqual(auditor.hallazgos, [])
        self.assertEqual(game.en_curso, [])


if __name__ == "__main__":
    unittest.main()
