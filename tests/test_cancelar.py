"""F1 Etapa 6: `cancelar` (ECL-006 Q11, adoptado por el director; CP-043).

Criterio: ECL-006 Q11 («Contrato técnico», puntos 6-9 y casos 11-17) y
`F1_adopciones.md`. Sin ampliar el catálogo: fixtures inyectados en
`game.habilidades` sobre definiciones reales (#195 Invocar Anfibios como
cancelador, #202 Xanadú y #265 Incensario Seráfico como fuentes activadas,
Aliados sin programa como fuentes de disparadas de fixture).

Contrato probado:
  - Ranura `habilidad_en_curso`: la candidata es el `MarcoHabilidad` del marco
    más interior (el que abrió la ventana), activadas y disparadas; nunca un
    `MarcoJugada` (los Talismanes se anulan, no se cancelan). `zonas_fuente`:
    solo fuentes en juego por defecto; `cualquiera` (#195) incluye las demás.
  - Verbo `cancelar`: revalida en su Paso E (en curso, no cancelada, sin
    inmunidad AHORA) y marca `cancelada`. La inmunidad impresa o dada por la
    instrucción queda fijada desde el Paso A; la continua se evalúa en cada
    momento.
  - Paso E de la habilidad cancelada: no se ejecuta su programa; el coste queda
    pagado, el uso consumido y la fuente no se toca. Evento público
    `habilidad_cancelada`; CP-043 solo auditoría, uno por aplicación efectiva.
  - La categoría `cancelar` solo se ofrece en el Paso D de un `MarcoHabilidad`.
"""
from __future__ import annotations

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.marcos import MarcoHabilidad  # noqa: E402
from tests import test_guerra_prioridad as G  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import DB, oros, poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    ROBAR, aliado_etb, correr, declaracion_etb, descartable, etb_con_coste,
    etb_simple, eventos, jugar_aliado, marco_de_habilidad, no_responder,
    ordenar, pasar_ventanas, preparar, tipos, ventana,
)

P0, P1 = 0, 1


def _def(nombre, tipo=None):
    return next(d for d in DB.all() if d.nombre == nombre
                and (tipo is None or d.tipo is tipo))


ANFIBIOS = _def("Invocar Anfibios", CardType.TALISMAN)    # #195
XANADU = _def("Xanadú", CardType.TOTEM)                    # #202
INCENSARIO = _def("Incensario Seráfico", CardType.ORO)     # #265


# ----------------------------------------------------------------------
# Fixtures
# ----------------------------------------------------------------------
def cancelador(game, dueno, *, zonas_fuente="cualquiera", de="rival",
               filtro=None, pagar=True, extra=None, **decl):
    """#195 como Talismán de respuesta `cancelar` (fixture sobre la definición
    real). ``zonas_fuente=None`` omite el campo (valor por defecto)."""
    t = poner(game, ANFIBIOS, dueno, Zone.MANO)
    ranura = {"clave": "h", "clase": "habilidad_en_curso", "de": de,
              "filtro": filtro}
    if zonas_fuente is not None:
        ranura["zonas_fuente"] = zonas_fuente
    game.habilidades[ANFIBIOS.id] = {
        "nombre": "Fixture cancelador",
        "resolucion_talisman": {
            "objetivos_declaracion": [ranura],
            "programa": [{"v": "cancelar", "params": {"carta": {"ref": "h"}}},
                         *(extra or [])],
            "respuesta": {"categoria": "cancelar"},
            **decl,
        },
        "completo": False, "completo_carta": False,
    }
    if pagar:
        oros(game, dueno, int(ANFIBIOS.coste_oro or 0))
    return t


def activada_xanadu(game, dueno, *, coste=None, programa=None, clave="fix:xan"):
    """#202 en la Línea de Apoyo con una activada de fixture."""
    f = poner(game, XANADU, dueno, Zone.LINEA_APOYO)
    decl = {"clave": clave, "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"],
            "programa": list(programa or [ROBAR])}
    if coste is not None:
        decl["coste"] = coste
    game.habilidades[XANADU.id] = {"activadas": [decl]}
    return f


def cp043(game):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-043"]


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(id(e) for e in game.elecciones),
        tuple((m.id, getattr(m, "cancelada", None)) for m in game.en_curso),
        game.rng.getstate(), st.rng.getstate(),
        tuple(tuple(sorted(c.habilidades_usadas.items()))
              for j in st.jugadores for z in Zone for c in j.zona(z)),
    )


def oro_pagado(game, j):
    return len(game.state.jugadores[j].zona(Zone.ORO_PAGADO))


# ----------------------------------------------------------------------
# Cancelar una disparada (casos 11, 12, 17 del dictamen)
# ----------------------------------------------------------------------
class CancelarDisparada(unittest.TestCase):
    def _etb_cancelado(self, seed, modo="siempre", turno_de=P0):
        game = preparar(seed, turno_de, modo)
        j, r = turno_de, 1 - turno_de
        a = aliado_etb(game, j, etb_con_coste("fix:c", [ROBAR]))
        recurso = descartable(game, j)
        c = cancelador(game, r)
        jugar_aliado(game, a)
        return game, a, recurso, c, j, r

    def test_caso11_etb_cancelado_coste_pagado_uso_consumido_fuente_intacta(self):
        game, a, recurso, c, j, r = self._etb_cancelado(97001)
        marco = marco_de_habilidad(game)
        self.assertEqual((marco.tipo, marco.clave), ("disparada", "fix:c"))
        self.assertEqual(game.acciones_legales(r),
                         [Action.no_responder(), Action.jugar(c.uid)])
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])          # no se resolvió
        self.assertIs(recurso.zona, Zone.CEMENTERIO)          # coste pagado
        self.assertIn("fix:c", a.habilidades_usadas)          # uso consumido
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)             # fuente intacta
        self.assertIs(c.zona, Zone.CEMENTERIO)                # #195 se resolvió
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)
        ev = eventos(game, "habilidad_cancelada")[0]
        self.assertEqual((ev.datos["fuente"], ev.datos["clave"],
                          ev.datos["tipo_habilidad"], ev.datos["por"]),
                         (a.uid, "fix:c", "disparada", c.uid))
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])
        self.assertEqual(len(eventos(game, "coste_accion")), 1)

    def test_control_sin_cancelar_la_disparada_se_resuelve(self):
        game, a, recurso, c, j, r = self._etb_cancelado(97002)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(c.zona, Zone.MANO)
        self.assertEqual(eventos(game, "habilidad_cancelada"), [])
        self.assertEqual(cp043(game), [])

    def test_simetria_p1_cancela_a_p0_y_p0_a_p1(self):
        for seed, turno_de in ((97003, P0), (97004, P1)):
            with self.subTest(turno_de=turno_de):
                game, a, recurso, c, j, r = self._etb_cancelado(
                    seed, turno_de=turno_de)
                self.assertEqual(ventana(game).jugador, r)
                game.aplicar(Action.jugar(c.uid))
                pasar_ventanas(game)
                self.assertEqual(eventos(game, "robar"), [])
                self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)
                self.assertEqual(len(cp043(game)), 1)

    def test_modo_por_defecto_la_ventana_se_abre_porque_hay_cancelador(self):
        game, a, recurso, c, j, r = self._etb_cancelado(
            97005, modo="solo_si_hay_respuesta")
        self.assertIsNotNone(ventana(game))
        self.assertEqual(ventana(game).jugador, r)
        game.aplicar(Action.jugar(c.uid))
        self.assertIsNone(ventana(game))
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(game.en_curso, [])

    def test_cp043_una_sola_vez_y_solo_auditoria(self):
        game, a, recurso, c, j, r = self._etb_cancelado(97006)
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        avisos = cp043(game)
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)
        self.assertEqual(avisos[0].datos["version_documental"], "2026-10-06")
        self.assertEqual(
            avisos[0].datos["escenario"],
            "CANCELAR-HABILIDAD-COSTE-PAGADO-USO-CONSUMIDO-PASO-D-PROPIO")

    def test_las_consultas_son_puras(self):
        game, a, recurso, c, j, r = self._etb_cancelado(97007)
        marco = marco_de_habilidad(game)
        antes = foto(game)
        for _ in range(2):
            game.acciones_legales()
            game.acciones_legales(P0)
            game.acciones_legales(P1)
            game.respuestas_legales(P0, marco)
            game.respuestas_legales(P1, marco)
            game.puede_cancelar_marco(marco)
        self.assertEqual(foto(game), antes)

    def test_auditor_sin_hallazgos(self):
        game, a, recurso, c, j, r = self._etb_cancelado(97008)
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        auditor = Auditor()
        auditor.revisar(game.state.log.events)
        self.assertEqual(auditor.hallazgos, [])

    def test_cancelar_la_primera_disparada_no_afecta_a_la_segunda(self):
        # Caso 12 del dictamen: cada disparada tiene su ventana y su uso.
        game = preparar(97009)
        a = aliado_etb(game, P0,
                       etb_simple("fix:t1", [ROBAR], una_vez=True),
                       etb_simple("fix:t2", [{"v": "generar_oro",
                                              "params": {"n": 2}}],
                                  una_vez=True))
        c = cancelador(game, P1)
        jugar_aliado(game, a)
        ordenar(game, "fix:t1", "fix:t2")
        self.assertEqual(marco_de_habilidad(game).clave, "fix:t1")
        game.aplicar(Action.jugar(c.uid))       # P1 cancela T1
        guardia = 0
        while (ventana(game) is not None and guardia < 20
               and marco_de_habilidad(game).clave == "fix:t1"):
            guardia += 1
            no_responder(game)                   # cierra D1 -> E1 cancelado
        self.assertEqual(marco_de_habilidad(game).clave, "fix:t2")
        correr(game)
        self.assertEqual(eventos(game, "robar"), [])          # T1 cancelada
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 2)   # T2 sí
        self.assertIn("fix:t1", a.habilidades_usadas)
        self.assertIn("fix:t2", a.habilidades_usadas)
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)
        self.assertEqual(game.en_curso, [])

    def test_disparada_cancelada_no_ejecuta_ningun_paso_de_su_programa(self):
        game = preparar(97010)
        a = aliado_etb(game, P0, etb_simple(
            "fix:m", [ROBAR, {"v": "generar_oro", "params": {"n": 4}}, ROBAR]))
        c = cancelador(game, P1)
        jugar_aliado(game, a)
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 0)

    def test_el_programa_posterior_del_jugador_sigue_tras_la_cancelacion(self):
        # La cancelación solo afecta a la habilidad: el resto del proceso que
        # la contenía continúa (aquí, el cierre de la jugada del Aliado).
        game = preparar(97011)
        a = aliado_etb(game, P0, etb_simple("fix:z"))
        c = cancelador(game, P1)
        jugar_aliado(game, a)
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        jugadas = [e for e in eventos(game, "carta_jugada")
                   if e.datos["carta"] == a.uid]
        self.assertEqual(len(jugadas), 1)
        self.assertFalse(a.jugandose)
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 1)


# ----------------------------------------------------------------------
# Cancelar una activada (Paso D de la activada)
# ----------------------------------------------------------------------
class CancelarActivada(unittest.TestCase):
    def test_activada_cancelada_coste_pagado_uso_consumido_programa_no_corre(self):
        game = preparar(97020)
        f = activada_xanadu(game, P0, coste={"tipo": "oro", "n": 1})
        oros(game, P0, 1)
        c = cancelador(game, P1)
        game.aplicar(Action.habilidad(f.uid))
        v = ventana(game)
        self.assertIsNotNone(v)
        marco = marco_de_habilidad(game)
        self.assertEqual((marco.tipo, marco.clave), ("activada", "fix:xan"))
        self.assertEqual(oro_pagado(game, P0), 1)             # coste ya pagado
        self.assertIn(Action.jugar(c.uid), game.acciones_legales(P1))
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(oro_pagado(game, P0), 1)             # sin devolución
        self.assertIn("fix:xan", f.habilidades_usadas)
        self.assertIs(f.zona, Zone.LINEA_APOYO)               # fuente intacta
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)
        self.assertEqual(eventos(game, "habilidad_cancelada")[0].datos["tipo_habilidad"],
                         "activada")
        self.assertEqual(len(cp043(game)), 1)
        self.assertEqual(game.en_curso, [])
        # el uso por turno queda consumido: no se ofrece de nuevo
        self.assertNotIn(Action.habilidad(f.uid), game.acciones_legales(P0))

    def test_activada_sin_cancelar_se_resuelve(self):
        game = preparar(97021)
        f = activada_xanadu(game, P0)
        cancelador(game, P1)
        game.aplicar(Action.habilidad(f.uid))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(eventos(game, "habilidad_cancelada"), [])

    def test_incensario_activada_con_coste_de_oro_cancelada(self):
        game = preparar(97022)
        f = poner(game, INCENSARIO, P0, Zone.ORO_PAGADO)
        game.habilidades[INCENSARIO.id] = {"activadas": [{
            "clave": "fix:inc", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"], "coste": {"tipo": "oro", "n": 1},
            "programa": [{"v": "robar", "params": {"n": 2}}],
        }]}
        oros(game, P0, 1)
        c = cancelador(game, P1)
        game.aplicar(Action.habilidad(f.uid))
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(oro_pagado(game, P0), 2)
        self.assertIn("fix:inc", f.habilidades_usadas)

    def test_modo_por_defecto_activada_cancelada(self):
        game = preparar(97023, modo="solo_si_hay_respuesta")
        f = activada_xanadu(game, P0)
        c = cancelador(game, P1)
        game.aplicar(Action.habilidad(f.uid))
        self.assertEqual(ventana(game).jugador, P1)
        game.aplicar(Action.jugar(c.uid))
        self.assertIsNone(ventana(game))
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(game.en_curso, [])


# ----------------------------------------------------------------------
# Lo que NO se cancela (casos 13, 14, 16)
# ----------------------------------------------------------------------
class NoCancelable(unittest.TestCase):
    def test_caso13_un_talisman_en_su_paso_d_no_ofrece_cancelar(self):
        game = preparar(97030)
        x = G.talisman(game, P0)
        c = cancelador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        self.assertIsNotNone(ventana(game))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        self.assertNotIn(Action.jugar(c.uid), game.acciones_legales(P1))
        self.assertEqual(game.respuestas_legales(P1, game.en_curso[-1]), [])
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)    # x se resolvió
        self.assertIs(c.zona, Zone.MANO)

    def test_cancelar_nunca_toca_un_marco_de_jugada(self):
        game = preparar(97031)
        x = G.talisman(game, P0)
        game.aplicar(Action.jugar(x.uid))
        marco_jugada = game.en_curso[-1]
        self.assertFalse(game.puede_cancelar_marco(marco_jugada)[0])
        from myl.engine.efectos import cancelar
        self.assertEqual(cancelar(game, P1, carta=x.uid), [])
        self.assertFalse(getattr(marco_jugada, "cancelada", False))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_caso14_inmunidad_impresa_de_la_carta_no_ofrece_cancelar(self):
        game = preparar(97032)
        a = aliado_etb(game, P0, etb_simple("fix:i"))
        game.habilidades[a.def_id]["inmunidades"] = ["cancelar"]
        c = cancelador(game, P1)
        jugar_aliado(game, a)
        marco = marco_de_habilidad(game)
        self.assertEqual(marco.inmunidades_fijadas, frozenset({"cancelar"}))
        self.assertEqual(game.puede_cancelar_marco(marco), (False, "inmunidad"))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(c.zona, Zone.MANO)

    def test_inmunidad_de_la_declaracion_concreta(self):
        game = preparar(97033)
        decl = etb_simple("fix:j")
        decl["inmunidades"] = ["cancelar"]
        a = aliado_etb(game, P0, decl)
        cancelador(game, P1)
        jugar_aliado(game, a)
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_inmunidad_de_anular_no_protege_de_cancelar(self):
        game = preparar(97034)
        a = aliado_etb(game, P0, etb_simple("fix:k"))
        game.habilidades[a.def_id]["inmunidades"] = ["anular"]
        c = cancelador(game, P1)
        jugar_aliado(game, a)
        self.assertIn(Action.jugar(c.uid), game.acciones_legales(P1))

    def _continua_no_cancelable(self, game, activa, objetivo="habilidades_propias"):
        fuente = G.fuente_en_juego(game, P0)
        decl = _Declaracion(
            clave="fix:no_cancelar",
            texto="Tus habilidades no pueden ser Canceladas",
            condiciones=[{"tipo": "fixture_no_cancelar"}], objetivo=objetivo,
            prohibe="ser_cancelado",
        )
        decl.alcance = "controlador"
        game.restricciones_declaradas.setdefault(fuente.def_id, []).append(decl)
        return fuente

    def test_caso15_inmunidad_continua_ganada_entre_D_y_E_la_cancelacion_falla(self):
        activa = [False]
        with mock.patch.dict(C.CONDICIONES,
                             {"fixture_no_cancelar": lambda g, j: activa[0]}):
            game = preparar(97035)
            a = aliado_etb(game, P0, etb_con_coste("fix:n", [ROBAR]))
            recurso = descartable(game, P0)
            c = cancelador(game, P1)
            self._continua_no_cancelable(game, activa)
            jugar_aliado(game, a)
            game.aplicar(Action.jugar(c.uid))        # declarada: cancelable
            marco = marco_de_habilidad(game)
            self.assertEqual(game.puede_cancelar_marco(marco), (True, ""))
            activa[0] = True                         # inmunidad ganada
            pasar_ventanas(game)
        fallo = eventos(game, "cancelacion_fallida")
        self.assertEqual(len(fallo), 1)
        self.assertEqual((fallo[0].datos["fuente"], fallo[0].datos["por"],
                          fallo[0].datos["motivo"]), (a.uid, c.uid, "inmunidad"))
        self.assertEqual(eventos(game, "habilidad_cancelada"), [])
        self.assertEqual(cp043(game), [])
        self.assertEqual(len(eventos(game, "robar")), 1)    # la habilidad corrió
        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertIs(c.zona, Zone.CEMENTERIO)              # #195 sin efecto
        self.assertEqual(oro_pagado(game, P1), 1)           # su coste se pierde
        self.assertEqual(game.en_curso, [])

    def test_inmunidad_continua_perdida_antes_de_declarar_es_cancelable(self):
        activa = [True]
        with mock.patch.dict(C.CONDICIONES,
                             {"fixture_no_cancelar": lambda g, j: activa[0]}):
            game = preparar(97036)
            a = aliado_etb(game, P0, etb_simple("fix:q"))
            c = cancelador(game, P1)
            self._continua_no_cancelable(game, activa)
            jugar_aliado(game, a)
            self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
            activa[0] = False
            self.assertEqual(game.acciones_legales(P1),
                             [Action.no_responder(), Action.jugar(c.uid)])
            game.aplicar(Action.jugar(c.uid))
            pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)

    def test_inmunidad_continua_de_la_propia_fuente(self):
        activa = [True]
        with mock.patch.dict(C.CONDICIONES,
                             {"fixture_no_cancelar": lambda g, j: activa[0]}):
            game = preparar(97037)
            f = poner(game, XANADU, P0, Zone.LINEA_APOYO)
            game.habilidades[XANADU.id] = {"activadas": [{
                "clave": "fix:s", "una_vez_por_turno": True,
                "momentos": ["vigilia_propia"], "programa": [ROBAR]}]}
            decl = _Declaracion(
                clave="fix:no_cancelar_esta", texto="Esta habilidad no puede "
                "ser cancelada", condiciones=[{"tipo": "fixture_no_cancelar"}],
                objetivo="habilidades_de_si_misma", prohibe="ser_cancelado",
            )
            decl.alcance = "controlador"
            game.restricciones_declaradas.setdefault(f.def_id, []).append(decl)
            cancelador(game, P1)
            game.aplicar(Action.habilidad(f.uid))
            self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])


# ----------------------------------------------------------------------
# Alcance de zonas de la fuente (Q11.4/Q11.5, caso 17)
# ----------------------------------------------------------------------
class ZonasDeLaFuente(unittest.TestCase):
    def _etb_con_fuente_fuera(self, seed, zonas_fuente):
        game = preparar(seed)
        a = aliado_etb(game, P0, etb_simple("fix:f"))
        c = cancelador(game, P1, zonas_fuente=zonas_fuente)
        jugar_aliado(game, a)
        self.assertEqual(marco_de_habilidad(game).fuente, a.uid)
        # la fuente sale del juego antes de que la habilidad se resuelva (CP-022)
        game.state.mover(a, Zone.CEMENTERIO, razon="fixture")
        return game, a, c

    def test_cancelador_generico_solo_alcanza_fuentes_en_juego(self):
        for zf in (None, "en_juego"):
            with self.subTest(zonas_fuente=zf):
                game, a, c = self._etb_con_fuente_fuera(97040, zf)
                self.assertEqual(game.acciones_legales(P1),
                                 [Action.no_responder()])

    def test_cancelador_cualquiera_alcanza_una_fuente_fuera_del_juego(self):
        game, a, c = self._etb_con_fuente_fuera(97041, "cualquiera")
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.jugar(c.uid)])
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)
        self.assertIs(a.zona, Zone.CEMENTERIO)                 # no se toca

    def test_fuente_en_juego_cancelador_generico_si_funciona(self):
        game = preparar(97042)
        a = aliado_etb(game, P0, etb_simple("fix:g"))
        c = cancelador(game, P1, zonas_fuente=None)
        jugar_aliado(game, a)
        game.aplicar(Action.jugar(c.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)

    def test_fuente_que_sale_tras_declarar_con_cancelador_generico_falla(self):
        game = preparar(97043)
        a = aliado_etb(game, P0, etb_simple("fix:h"))
        c = cancelador(game, P1, zonas_fuente="en_juego")
        jugar_aliado(game, a)
        game.aplicar(Action.jugar(c.uid))          # declarada con fuente en juego
        game.state.mover(a, Zone.CEMENTERIO, razon="fixture")   # sale en el Paso D
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "cancelacion_fallida")), 1)
        self.assertEqual(eventos(game, "habilidad_cancelada"), [])
        self.assertEqual(len(eventos(game, "robar")), 1)


# ----------------------------------------------------------------------
# Filtros de la ranura: controlador relativo y carta fuente
# ----------------------------------------------------------------------
class RanuraHabilidad(unittest.TestCase):
    def test_de_propio_no_ofrece_cancelar_la_habilidad_rival(self):
        game = preparar(97050)
        a = aliado_etb(game, P0, etb_simple("fix:p"))
        cancelador(game, P1, de="propio")
        jugar_aliado(game, a)
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_de_cualquiera_permite_cancelar_la_propia_habilidad(self):
        game = preparar(97051)
        a = aliado_etb(game, P0, etb_simple("fix:r"))
        c = cancelador(game, P0, de="cualquiera")
        jugar_aliado(game, a)
        # el oponente decide primero; el controlador responde después
        no_responder(game)
        self.assertEqual(ventana(game).jugador, P0)
        self.assertIn(Action.jugar(c.uid), game.acciones_legales(P0))

    def test_filtro_de_la_carta_fuente(self):
        game = preparar(97052)
        a = aliado_etb(game, P0, etb_simple("fix:s"))
        cancelador(game, P1, filtro="totem_coste_2_o_menos")
        jugar_aliado(game, a)
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_filtro_que_cumple_la_fuente_la_ofrece(self):
        game = preparar(97053)
        a = aliado_etb(game, P0, etb_simple("fix:t"))
        c = cancelador(game, P1, filtro="aliado")
        jugar_aliado(game, a)
        self.assertIn(Action.jugar(c.uid), game.acciones_legales(P1))


# ----------------------------------------------------------------------
# Cancelar desde una activada de respuesta (Rafael, Huitzilin: sin zona)
# ----------------------------------------------------------------------
class CancelarConActivadaDeRespuesta(unittest.TestCase):
    def _preparar(self, seed):
        game = preparar(seed)
        a = aliado_etb(game, P0, etb_simple("fix:v"))
        f = poner(game, XANADU, P1, Zone.LINEA_APOYO)
        game.habilidades[XANADU.id] = {"activadas": [{
            "clave": "fix:resp", "una_vez_por_turno": True,
            "respuesta": {"categoria": "cancelar"},
            "programa": [{"v": "cancelar", "params": {}}],
        }]}
        return game, a, f

    def test_activada_de_respuesta_cancela_la_disparada(self):
        game, a, f = self._preparar(97060)
        jugar_aliado(game, a)
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.habilidad(f.uid)])
        game.aplicar(Action.habilidad(f.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "habilidad_cancelada")), 1)
        ev = eventos(game, "habilidad_cancelada")[0]
        self.assertEqual((ev.datos["fuente"], ev.datos["por"]), (a.uid, f.uid))
        self.assertIn("fix:resp", f.habilidades_usadas)
        self.assertEqual(game.en_curso, [])

    def test_no_se_ofrece_frente_a_un_talisman(self):
        game, a, f = self._preparar(97061)
        x = G.talisman(game, P0)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_no_se_ofrece_si_la_fuente_esta_fuera_del_juego(self):
        game, a, f = self._preparar(97062)
        jugar_aliado(game, a)
        game.state.mover(a, Zone.CEMENTERIO, razon="fixture")
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])


# ----------------------------------------------------------------------
# Verbo directo y validación de fixtures
# ----------------------------------------------------------------------
class VerboYValidacion(unittest.TestCase):
    def test_verbo_directo_con_uid_marca_la_habilidad_en_curso(self):
        game = preparar(97070)
        a = aliado_etb(game, P0, etb_simple("fix:d"))
        jugar_aliado(game, a)
        from myl.engine.efectos import cancelar
        self.assertEqual(cancelar(game, P1, carta=a.uid), [a.uid])
        self.assertTrue(marco_de_habilidad(game).cancelada)
        # no se cancela dos veces
        self.assertEqual(cancelar(game, P1, carta=a.uid), [])
        self.assertEqual(eventos(game, "cancelacion_fallida")[-1].datos["motivo"],
                         "ya_cancelada")
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(game.en_curso, [])

    def test_verbo_directo_con_uid_invalido_o_sin_habilidad(self):
        game = preparar(97071)
        from myl.engine.efectos import cancelar
        with self.assertRaises(Exception):
            cancelar(game, P1, carta=True)
        self.assertEqual(cancelar(game, P1, carta=9999), [])
        self.assertEqual(eventos(game, "cancelacion_fallida")[-1].datos["motivo"],
                         "no_vigente")

    def test_cancelar_exige_categoria_de_respuesta_cancelar(self):
        game = preparar(97072)
        t = cancelador(game, P0)
        game.habilidades[t.def_id]["resolucion_talisman"]["respuesta"] = {
            "categoria": "anular"}
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_cancelar_exige_ranura_habilidad_en_curso(self):
        game = preparar(97073)
        t = cancelador(game, P0)
        res = game.habilidades[t.def_id]["resolucion_talisman"]
        res["objetivos_declaracion"] = []
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_ranura_habilidad_valida_sus_campos(self):
        for malo in ({"zonas_fuente": "otra"}, {"n": 2}, {"minimo": 0},
                     {"de": "nadie"}, {"filtro": "no_existe"},
                     {"distinta_de": ["x"]}, {"zonas": ["Mano"]}):
            with self.subTest(malo=malo):
                game = preparar(97074)
                t = cancelador(game, P0)
                ranura = game.habilidades[t.def_id]["resolucion_talisman"][
                    "objetivos_declaracion"][0]
                ranura.update(malo)
                antes = foto(game)
                with self.assertRaises(GameError):
                    game.aplicar(Action.jugar(t.uid))
                self.assertEqual(foto(game), antes)

    def test_anular_no_referencia_una_ranura_de_habilidad(self):
        game = preparar(97075)
        t = cancelador(game, P0)
        res = game.habilidades[t.def_id]["resolucion_talisman"]
        res["programa"][0] = {"v": "anular", "params": {"carta": {"ref": "h"}}}
        res["respuesta"] = {"categoria": "anular"}
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_cancelar_sin_candidata_no_se_ofrece_ni_se_juega(self):
        game = preparar(97076)
        t = cancelador(game, P0)
        self.assertNotIn(Action.jugar(t.uid), game.acciones_legales(P0))
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_aplicar_programa_cancelar_revalida_el_objetivo_capturado(self):
        # El objetivo capturado en A deja de estar en curso antes del Paso E.
        game = preparar(97077)
        a = aliado_etb(game, P0, etb_simple("fix:e"))
        c = cancelador(game, P1)
        jugar_aliado(game, a)
        game.aplicar(Action.jugar(c.uid))
        # la habilidad termina (se cierra su marco) antes de que #195 resuelva
        marco = marco_de_habilidad(game)
        game.en_curso.remove(marco)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "cancelacion_fallida")), 1)
        self.assertEqual(eventos(game, "habilidad_cancelada"), [])
        self.assertIs(c.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
