"""F3 etapa 8: `prevenir` (ECL-009 D8-D10, Q15-Q16; CP-078).

Criterio: ECL-009 («Contrato técnico: Prevenir» y casos 12-26) y la adopción en
`F3_adopciones.md`. Sin ampliar el catálogo: fixtures inyectados en
`game.habilidades` sobre definiciones reales (#041 Visión de Enoc como
respuesta de prevención, #193 Expulsar del Edén y #273 Pecado Original como
efectos del oponente).

Contrato probado:
  - Categoría de respuesta `prevenir` (Paso D) con la ranura
    `accion_prevenible`: el objeto protegido se elige en el Paso A de la
    respuesta entre los objetos que el marco respondido afectará (consulta
    pura `Game.acciones_previstas`).
  - La respuesta solo es legal si el marco es del oponente, no es
    `no prevenible` y tiene al menos una acción prevista sobre un objeto
    protegible; con «hasta N» hay que elegir al menos uno (adopción ECL-009 4).
  - Prevención parcial por objeto (CP-078): se omite solo lo prevenido; el
    resto del efecto se resuelve; si se previene todo, el marco se resuelve
    sin efecto, sin anulación y sin devolver costes. Solo frente a ese marco.
  - «No puede ser prevenido» (CP-078, D10) es inmunidad del marco: la respuesta no
    se ofrece.
  - Una prevención cuyo objeto cambió de identidad no se traslada a la copia
    nueva (`prevencion_sin_efecto`).
  - Las consultas son puras.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import DB, oros, poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    aliado_etb, declaracion_etb, jugar_aliado, marco_de_habilidad,
)

P0, P1 = 0, 1


def _def(nombre):
    return next(d for d in DB.all() if d.nombre == nombre
                and d.tipo is CardType.TALISMAN)


ENOC = _def("Visión de Enoc")          # #041, coste 1: respuesta de prevención
VOCES = _def("Voces de Hielo")         # #199, coste 1: segunda respuesta
ROBO = {"v": "robar", "params": {"n": 1}}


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


def pasar_ventanas(game):
    n = 0
    while ventana(game) is not None and n < 30:
        game.aplicar(Action.no_responder())
        n += 1
    return n


def eventos(game, tipo):
    return game.state.log.of_type(tipo)


def cp(game, numero):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == numero]


def ranura_prev(clave="p", **kw):
    base = {"clave": clave, "clase": "accion_prevenible", "de": "propio",
            "filtro": None, "n": 1}
    base.update(kw)
    return base


def preventor(game, dueno, d=ENOC, *, ranura=None, extra=None, pagar=True,
              respuesta=None, **decl):
    """Talismán de respuesta `prevenir` (fixture sobre una definición real)."""
    t = poner(game, d, dueno, Zone.MANO)
    game.habilidades[d.id] = {
        "nombre": "Fixture prevención",
        "resolucion_talisman": {
            "objetivos_declaracion": [ranura or ranura_prev()],
            "programa": [{"v": "prevenir", "params": {"carta": {"ref": "p"}}},
                         *(extra or [])],
            "respuesta": respuesta or {"categoria": "prevenir"},
            **decl,
        },
        "completo": False, "completo_carta": False,
    }
    if pagar:
        oros(game, dueno, int(d.coste_oro or 0))
    return t


def destruidor(game, dueno, *, programa=None, ranuras=None, **decl):
    """#193 como «Destruye una carta oponente» (efecto del oponente)."""
    t = O.expulsar(game, dueno, programa=programa or [O.paso("destruir")],
                   ranuras=ranuras if ranuras is not None
                  else [O.ranura(filtro="aliado")])
    if decl:
        game.habilidades[t.def_id]["resolucion_talisman"].update(decl)
    return t


def jugar_y_responder(game, objetivo, respuesta=None, *, elegir=None):
    """P0 juega ``objetivo``; P1 responde con ``respuesta`` en su Paso D."""
    game.aplicar(Action.jugar(objetivo.uid))
    if elegir is not None:
        game.aplicar(Action.elegir_cartas(list(elegir)))
    if respuesta is not None and ventana(game) is not None:
        game.aplicar(Action.jugar(respuesta.uid))
    pasar_ventanas(game)


def oro_pagado(game, j):
    return len(game.state.jugadores[j].zona(Zone.ORO_PAGADO))


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(id(e) for e in game.elecciones),
        tuple((m.id, len(getattr(m, "prevenciones", ()))) for m in game.en_curso),
        game.rng.getstate(), st.rng.getstate(), st.tp, st.turno_de,
        st.prioridad,
    )


def respuestas(game, jugador):
    v = ventana(game)
    marco = game._marco_por_id(v.marco) if v is not None else None
    return game.respuestas_legales(jugador, marco)


# ----------------------------------------------------------------------
# Prevenir efectos sobre cartas (caso 12) y prevención parcial (13-15)
# ----------------------------------------------------------------------
class PrevenirTalisman(unittest.TestCase):
    def _caso(self, seed, turno_de=P0):
        game = preparar(seed, turno_de)
        j, r = turno_de, 1 - turno_de
        a = O.aliado(game, r, 1)
        x = destruidor(game, j)
        p = preventor(game, r)
        return game, a, x, p, j, r

    def test_sin_prevencion_el_aliado_se_destruye(self):
        game, a, x, p, j, r = self._caso(98001)
        jugar_y_responder(game, x, None)
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_caso12_prevenir_destruccion_el_aliado_sigue_en_juego(self):
        game, a, x, p, j, r = self._caso(98002)
        jugar_y_responder(game, x, p)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(p.zona, Zone.CEMENTERIO)       # la respuesta se resolvió
        self.assertIs(x.zona, Zone.CEMENTERIO)       # resuelto, no anulado
        self.assertEqual(eventos(game, "jugada_anulada"), [])
        fin = [e for e in eventos(game, "talisman_resolucion_finalizada")
               if e.datos["carta"] == x.uid]
        self.assertEqual(len(fin), 1)
        self.assertTrue(fin[0].datos.get("sin_efecto"))
        prev = eventos(game, "accion_prevenida")
        self.assertEqual(len(prev), 1)
        self.assertEqual(prev[0].datos["objeto"], a.uid)
        self.assertEqual(prev[0].datos["fuente"], p.uid)

    def test_simetria_p1_ataca_y_p0_previene(self):
        game, a, x, p, j, r = self._caso(98003, turno_de=P1)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(p.uid))
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_costes_pagados_no_se_devuelven(self):
        game, a, x, p, j, r = self._caso(98004)
        antes = oro_pagado(game, r)
        jugar_y_responder(game, x, p)
        self.assertEqual(oro_pagado(game, r), antes + 1)
        self.assertEqual(oro_pagado(game, j), 1)

    def test_prevencion_parcial_por_objeto_solo_se_omite_lo_prevenido(self):
        game = preparar(98005)
        a = O.aliado(game, P1, 1)
        b = O.aliado(game, P1, 2)
        x = O.pecado(game, P0, programa=[O.paso("barajar")])
        p = preventor(game, P1)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.elegir_cartas([a.uid, b.uid]))
        # La respuesta ve ambos objetos y protege solo uno.
        game.aplicar(Action.jugar(p.uid))
        self.assertEqual(game.elecciones[0].tipo, TipoEleccion.CARTAS)
        self.assertEqual(set(game.elecciones[0].candidatos), {a.uid, b.uid})
        game.aplicar(Action.elegir_cartas([a.uid]))
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.CASTILLO)         # b sí se barajó
        self.assertEqual([e.datos["objeto"]
                          for e in eventos(game, "accion_prevenida")], [a.uid])
        fin = [e for e in eventos(game, "talisman_resolucion_finalizada")
               if e.datos["carta"] == x.uid]
        self.assertFalse(fin[0].datos.get("sin_efecto"))

    def test_prevenir_otros_verbos_barajar_y_desterrar(self):
        for verbo, zona in (("barajar", Zone.CASTILLO),
                            ("desterrar", Zone.DESTIERRO)):
            with self.subTest(verbo=verbo):
                game = preparar(98006)
                a = O.aliado(game, P1, 1)
                x = destruidor(game, P0, programa=[O.paso(verbo)])
                p = preventor(game, P1)
                jugar_y_responder(game, x, None)
                self.assertIs(a.zona, zona)
                game = preparar(98006)
                a = O.aliado(game, P1, 1)
                x = destruidor(game, P0, programa=[O.paso(verbo)])
                p = preventor(game, P1)
                jugar_y_responder(game, x, p)
                self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_la_prevencion_solo_vale_para_ese_marco(self):
        game = preparar(98007)
        a = O.aliado(game, P1, 1)
        x = destruidor(game, P0)
        p = preventor(game, P1)
        jugar_y_responder(game, x, p)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        # Otro efecto del mismo oponente, en el mismo turno, sí la alcanza.
        y = O.pecado(game, P0, programa=[O.paso("destruir")])
        jugar_y_responder(game, y, None, elegir=[a.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_prevenir_con_filtro_de_objeto(self):
        """`filtro` de la ranura: solo candidatas que lo cumplan."""
        game = preparar(98008)
        a = O.aliado(game, P1, 1)
        t = poner(game, O.def_limpia(game, CardType.TOTEM, 1), P1,
                  Zone.LINEA_APOYO)
        x = O.pecado(game, P0, programa=[O.paso("barajar")])
        p = preventor(game, P1, ranura=ranura_prev(filtro="totem"))
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.elegir_cartas([a.uid, t.uid]))
        game.aplicar(Action.jugar(p.uid))
        pasar_ventanas(game)
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertIs(a.zona, Zone.CASTILLO)


# ----------------------------------------------------------------------
# Legalidad de la respuesta (Q16), `no prevenible` (D10) y pureza
# ----------------------------------------------------------------------
class LegalidadRespuesta(unittest.TestCase):
    def _ventana(self, seed, *, programa=None, ranuras=None, **decl):
        game = preparar(seed)
        a = O.aliado(game, P1, 1)
        x = destruidor(game, P0, programa=programa, ranuras=ranuras, **decl)
        p = preventor(game, P1)
        game.aplicar(Action.jugar(x.uid))
        return game, a, x, p

    def test_se_ofrece_en_el_paso_d_con_una_accion_prevenible(self):
        game, a, x, p = self._ventana(98101)
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.jugar(p.uid)])

    def test_no_se_ofrece_si_el_efecto_no_afecta_a_ninguna_carta(self):
        game, a, x, p = self._ventana(
            98102, programa=[ROBO], ranuras=[])
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_no_se_ofrece_si_el_objeto_no_pasa_el_filtro(self):
        game = preparar(98103)
        O.aliado(game, P1, 1)
        x = destruidor(game, P0)
        preventor(game, P1, ranura=ranura_prev(filtro="totem"))
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_no_se_ofrece_contra_un_efecto_propio(self):
        """El efecto no es «oponente» para quien responde (caso 16)."""
        game = preparar(98104)
        mio = O.aliado(game, P0, 1)
        x = destruidor(game, P0, ranuras=[O.ranura(de="propio", filtro="aliado")])
        p = preventor(game, P0, ranura=ranura_prev(de="propio"))
        game.aplicar(Action.jugar(x.uid))
        # Ventana del rival (P1) y luego la del propio controlador (P0).
        while ventana(game) is not None and ventana(game).jugador != P0:
            game.aplicar(Action.no_responder())
        if ventana(game) is not None:
            self.assertNotIn(Action.jugar(p.uid), game.acciones_legales(P0))
        pasar_ventanas(game)
        self.assertIs(mio.zona, Zone.CEMENTERIO)

    def test_no_se_ofrece_fuera_del_paso_d(self):
        game = preparar(98105)
        O.aliado(game, P1, 1)
        p = preventor(game, P0)
        self.assertNotIn(Action.jugar(p.uid),
                         [a for a in game.acciones_legales(P0)])
        self.assertTrue(all(
            a.tipo is not ActionType.JUGAR_CARTA or a.uid != p.uid
            for a in game.acciones_legales(P0)))

    def test_d10_no_prevenible_es_inmunidad_del_marco(self):
        game, a, x, p = self._ventana(98106, inmunidades=["prevenir"])
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_consultas_puras(self):
        game, a, x, p = self._ventana(98107)
        marco = game._marco_por_id(ventana(game).marco)
        antes = foto(game)
        game.acciones_legales(P1)
        game.respuestas_legales(P1, marco)
        game.acciones_previstas(marco)
        game.puede_prevenir_marco(marco)
        self.assertEqual(foto(game), antes)

    def test_acciones_previstas_lista_los_objetos_del_marco(self):
        game, a, x, p = self._ventana(98108)
        marco = game._marco_por_id(ventana(game).marco)
        previstas = game.acciones_previstas(marco)
        # 8B: además de afectar a la carta, destruirla la saca del juego.
        self.assertEqual([p["evento"] for p in previstas],
                         ["afectar_carta", "salir_del_juego"])
        self.assertEqual(previstas[0]["verbo"], "destruir")
        for prevista in previstas:
            self.assertEqual([c.uid for c in prevista["objetos"]], [a.uid])


class SinEfectoPrevenible(unittest.TestCase):
    def test_un_aliado_que_entra_no_tiene_efecto_que_prevenir(self):
        """El marco de la jugada de un Aliado (sin ETB) no se puede prevenir."""
        game = preparar(98210)
        O.aliado(game, P1, 1)
        p = preventor(game, P1)
        mio = O.aliado(game, P0, 1, Zone.MANO)
        oros(game, P0, int(game.db.get(mio.def_id).coste_oro or 0))
        game.aplicar(Action.jugar(mio.uid))
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])


class HastaN(unittest.TestCase):
    def test_hasta_n_exige_elegir_al_menos_un_objeto(self):
        game = preparar(98201)
        a = O.aliado(game, P1, 1)
        b = O.aliado(game, P1, 2)
        x = O.pecado(game, P0, programa=[O.paso("barajar")])
        p = preventor(game, P1, ranura=ranura_prev(n=2))
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.elegir_cartas([a.uid, b.uid]))
        game.aplicar(Action.jugar(p.uid))
        pend = game.elecciones[0]
        self.assertEqual((pend.minimo, pend.maximo), (1, 2))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas([]))
        game.aplicar(Action.elegir_cartas([a.uid, b.uid]))
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 2)

    def test_hasta_dos_con_un_solo_objeto_prevenible_se_ofrece(self):
        game = preparar(98202)
        a = O.aliado(game, P1, 1)
        x = destruidor(game, P0)
        p = preventor(game, P1, ranura=ranura_prev(n=2))
        game.aplicar(Action.jugar(x.uid))
        self.assertIn(Action.jugar(p.uid), game.acciones_legales(P1))


# ----------------------------------------------------------------------
# Revalidación al resolver (caso 25) y formato
# ----------------------------------------------------------------------
class Revalidacion(unittest.TestCase):
    def test_caso25_la_prevencion_no_se_traslada_a_la_copia_nueva(self):
        game = preparar(98301)
        a = O.aliado(game, P1, 1)
        x = destruidor(game, P0)
        p = preventor(game, P1)
        original = game._resolver_talisman_jugado
        mutado = []

        def envoltura(jugador, uid, *args, **kwargs):
            if uid == p.uid and not mutado:
                mutado.append(1)
                game.state.mover(a, Zone.MANO, razon="test")
                game.state.mover(a, Zone.LINEA_DEFENSA, razon="test")
            return original(jugador, uid, *args, **kwargs)

        game._resolver_talisman_jugado = envoltura
        jugar_y_responder(game, x, p)
        self.assertEqual(len(eventos(game, "prevencion_sin_efecto")), 1)
        self.assertEqual(eventos(game, "accion_prevenida"), [])
        # El destruir tampoco alcanza a la copia nueva (CP-041).
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(game, "objetivo_no_vigente")), 1)

    def test_prevenir_exige_respuesta_prevenir(self):
        game = preparar(98302)
        t = poner(game, ENOC, P1, Zone.MANO)
        game.habilidades[ENOC.id] = {"resolucion_talisman": {
            "objetivos_declaracion": [ranura_prev()],
            "programa": [{"v": "prevenir",
                          "params": {"carta": {"ref": "p"}}}],
            "respuesta": {"categoria": "anular"}}}
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                t, P1, Zone.MANO, autorizado_por_efecto=False)

    def test_ranura_accion_prevenible_exige_respuesta_prevenir(self):
        game = preparar(98303)
        t = poner(game, ENOC, P1, Zone.MANO)
        game.habilidades[ENOC.id] = {"resolucion_talisman": {
            "objetivos_declaracion": [ranura_prev()],
            "programa": [ROBO]}}
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                t, P1, Zone.MANO, autorizado_por_efecto=False)

    def test_ranura_con_campos_desconocidos_o_minimo_cero_se_rechaza(self):
        game = preparar(98304)
        t = poner(game, ENOC, P1, Zone.MANO)
        for ranura in (ranura_prev(zonas=["en_juego"]),
                       ranura_prev(minimo=0), ranura_prev(evento="inventado")):
            with self.subTest(ranura=ranura):
                game.habilidades[ENOC.id] = {"resolucion_talisman": {
                    "objetivos_declaracion": [ranura],
                    "programa": [{"v": "prevenir",
                                  "params": {"carta": {"ref": "p"}}}],
                    "respuesta": {"categoria": "prevenir"}}}
                with self.assertRaises(GameError):
                    game._validar_resolucion_talisman(
                        t, P1, Zone.MANO, autorizado_por_efecto=False)

    def test_inmunidad_prevenir_es_un_valor_valido(self):
        game = preparar(98305)
        O.aliado(game, P1, 1)
        x = destruidor(game, P0, inmunidades=["prevenir"])
        game._validar_resolucion_talisman(
            x, P0, Zone.MANO, autorizado_por_efecto=False)


# ----------------------------------------------------------------------
# Auditoría: CP-078 solo auditoría y una vez por prevención efectiva
# ----------------------------------------------------------------------
class AvisosCriterios(unittest.TestCase):
    def test_cp078_una_vez_por_prevencion_efectiva_solo_auditoria(self):
        game = preparar(98401)
        O.aliado(game, P1, 1)
        x = destruidor(game, P0)
        p = preventor(game, P1)
        jugar_y_responder(game, x, p)
        avisos = cp(game, "CP-078")
        self.assertEqual(len(avisos), 1)
        self.assertTrue(avisos[0].datos.get("solo_auditoria"))

    def test_cp078_no_se_emite_sin_prevencion(self):
        game = preparar(98402)
        O.aliado(game, P1, 1)
        x = destruidor(game, P0)
        preventor(game, P1)
        jugar_y_responder(game, x, None)
        self.assertEqual(cp(game, "CP-078"), [])


# ----------------------------------------------------------------------
# Activadas y disparadas (marcos de habilidad)
# ----------------------------------------------------------------------
class PrevenirHabilidades(unittest.TestCase):
    def _totem_activada(self, game, dueno):
        d = O.def_limpia(game, CardType.TOTEM, 1)
        f = poner(game, d, dueno, Zone.LINEA_APOYO)
        game.habilidades[d.id] = {"activadas": [{
            "clave": "fix:prev", "texto": "prevenir",
            "coste": {"tipo": "accion", "accion": "desterrar",
                      "fuente": True},
            "respuesta": {"categoria": "prevenir"},
            "objetivos_declaracion": [ranura_prev()],
            "programa": [{"v": "prevenir",
                          "params": {"carta": {"ref": "p"}}}],
        }]}
        return f

    def test_activada_de_respuesta_previene_un_talisman(self):
        game = preparar(98501)
        a = O.aliado(game, P1, 1)
        f = self._totem_activada(game, P1)
        x = destruidor(game, P0)
        game.aplicar(Action.jugar(x.uid))
        acc = [q for q in game.acciones_legales(P1)
               if q.tipo is ActionType.ACTIVAR_HABILIDAD and q.uid == f.uid]
        self.assertEqual(len(acc), 1)
        game.aplicar(acc[0])
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(f.zona, Zone.DESTIERRO)        # su coste quedó pagado
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)

    def test_prevenir_el_efecto_de_una_disparada_etb(self):
        game = preparar(98502)
        a = O.aliado(game, P1, 1)
        f = self._totem_activada(game, P1)
        decl = declaracion_etb([O.paso("destruir")], "fix:etb")
        decl["objetivos_declaracion"] = [O.ranura(filtro="aliado")]
        fuente = aliado_etb(game, P0, decl)
        jugar_aliado(game, fuente)
        if ventana(game) is None:           # un único candidato: sin elección
            self.fail("la disparada debía abrir su Paso D")
        marco = marco_de_habilidad(game)
        self.assertEqual(marco.tipo, "disparada")
        acc = [q for q in game.acciones_legales(P1)
               if q.tipo is ActionType.ACTIVAR_HABILIDAD and q.uid == f.uid]
        self.assertEqual(len(acc), 1)
        game.aplicar(acc[0])
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_efecto_global_destruir_en_solo_se_salva_el_prevenido(self):
        game = preparar(98503)
        a = O.aliado(game, P1, 1)
        b = O.aliado(game, P1, 2)
        f = self._totem_activada(game, P1)
        decl = declaracion_etb([{"op": "destruir_en",
                                 "params": {"a": "rival", "filtro": "aliado"}}],
                               "fix:etb_global")
        fuente = aliado_etb(game, P0, decl)
        jugar_aliado(game, fuente)
        marco = marco_de_habilidad(game)
        previstas = game.acciones_previstas(marco)
        self.assertEqual({c.uid for q in previstas for c in q["objetos"]},
                         {a.uid, b.uid})
        # Con dos candidatas la respuesta pregunta cuál proteger.
        acc = [q for q in game.acciones_legales(P1)
               if q.tipo is ActionType.ACTIVAR_HABILIDAD and q.uid == f.uid][0]
        game.aplicar(acc)
        game.aplicar(Action.elegir_cartas([a.uid]))
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)


if __name__ == "__main__":
    unittest.main()
