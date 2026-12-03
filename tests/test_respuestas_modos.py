"""F3 etapa 8C-1: Talismanes de respuesta con MODOS, destino «Barájalo» y
prevenir un efecto que afecta al jugador (ECL-009 Q15, D9.3; CP-081 a CP-083).

Criterio: ECL-009 Q15.1 (el modo se elige en el Paso A de la respuesta y en D
solo se ofrecen los modos aplicables), Q15.2 («Cuando se resuelva, Barájalo»
con cualquier modo; anulado va al Cementerio, ECL-005 Q8.3), D9.3 (prevenir un
efecto que fuera a afectarte: alcance mínimo) y la adopción de `F3_adopciones.md`
(ECL-009 punto 2). Fixtures inyectados en `game.habilidades` sobre definiciones
reales (#041 Visión de Enoc como Talismán modal; otros Talismanes como efectos
del oponente): no se toca el catálogo.

Contrato probado:
  - `resolucion_talisman.modos_declaracion`: ≥ 2 modos `{id, respuesta,
    objetivos_declaracion, programa}` + campos comunes (`destino_final`,
    `destino_si_anulado`, `inmunidades`). Validación sin efectos.
  - Paso A: el modo se elige antes de los objetivos y del pago (elección
    pública); solo se ofrecen los modos aplicables; con uno solo no se
    pregunta; sin ninguno la carta no se ofrece. CP-081 una vez por aplicación.
  - `destino_final: "barajar_castillo"`: al resolverse va al Castillo de su
    dueño y lo baraja; anulada, al Cementerio.
  - Evento `afectar_jugador` (CP-083): pasos que afectan al jugador oponente de
    quien controla el efecto (Botar/Descartar/Robar a «tu oponente» o a cada
    jugador, mirar su Mano); la prevención omite la parte que lo afecta y el
    resto se resuelve; en «cada jugador» solo la parte de quien previene.
  - Consultas puras.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import DB, oros, poner  # noqa: E402
from tests.test_prevenir import (  # noqa: E402
    ENOC, eventos, foto, pasar_ventanas, preparar, ranura_prev, ventana,
)

P0, P1 = 0, 1


def cp(game, numero):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == numero]


def talisman_de_coste(game, coste):
    from plantilla_cartas import candidatas_fixture

    return next(
        d for d in candidatas_fixture(CardType.TALISMAN, g=game, coste=coste,
                                      excluir=(ENOC, 251))
        if d.texto_flags == 0)


def efecto(game, dueno, programa, ranuras=None, *, coste=1, **decl):
    """Talismán del oponente (efecto libre): ``programa`` y ``ranuras``."""
    t = poner(game, talisman_de_coste(game, coste), dueno, Zone.MANO)
    game.habilidades[t.def_id] = {
        "nombre": "Fixture efecto",
        "resolucion_talisman": {
            "objetivos_declaracion": ranuras or [], "programa": programa,
            **decl},
        "completo": False, "completo_carta": False,
    }
    oros(game, dueno, coste)
    return t


def modo_anular(filtro="talisman_coste_2_o_menos"):
    return {"id": "anular", "respuesta": {"categoria": "anular"},
            "objetivos_declaracion": [{
                "clave": "j", "clase": "jugada_en_curso", "de": "cualquiera",
                "filtro": filtro}],
            "programa": [{"v": "anular", "params": {"carta": {"ref": "j"}}}]}


def modo_prevenir(de="cualquiera", filtro="aliado", extra=()):
    return {"id": "prevenir", "respuesta": {"categoria": "prevenir"},
            "objetivos_declaracion": [ranura_prev("p", de=de, filtro=filtro)],
            "programa": [{"v": "prevenir", "params": {"carta": {"ref": "p"}}},
                         *extra]}


def modo_jugador(extra=()):
    return {"id": "jugador",
            "respuesta": {"categoria": "prevenir",
                          "evento": "afectar_jugador"},
            "programa": [{"v": "prevenir",
                          "params": {"evento": "afectar_jugador"}}, *extra]}


def modal(game, dueno, modos=None, *, pagar=True, **comunes):
    """Visión de Enoc (#041) como Talismán modal (fixture)."""
    t = poner(game, ENOC, dueno, Zone.MANO)
    game.habilidades[ENOC.id] = {
        "nombre": "Fixture modal",
        "resolucion_talisman": {
            "modos_declaracion": modos or [modo_anular(), modo_prevenir()],
            **comunes},
        "completo": False, "completo_carta": False,
    }
    if pagar:
        oros(game, dueno, int(ENOC.coste_oro or 0))
    return t


def lanzar(game, t, *elegidas):
    game.aplicar(Action.jugar(t.uid))
    elegir_objetivo_si_hay(game, *elegidas)


def elegir_objetivo_si_hay(game, *cartas):
    if (cartas and game.elecciones
            and game.elecciones[0].tipo is TipoEleccion.CARTAS):
        game.aplicar(Action.elegir_cartas(tuple(c.uid for c in cartas)))


def oro(game, j):
    return game.state.jugadores[j].n_oro_total("")


# ======================================================================
# Validación (sin efectos)
# ======================================================================
class Validacion(unittest.TestCase):
    def _validar(self, game, t, **kw):
        return game._validar_resolucion_talisman(
            t, P1, Zone.MANO, autorizado_por_efecto=False, **kw)

    def _con(self, seed, modos, **comunes):
        game = preparar(seed)
        t = modal(game, P1, modos, pagar=False, **comunes)
        return game, t

    def test_un_solo_modo_se_rechaza(self):
        game, t = self._con(1, [modo_anular()])
        with self.assertRaises(GameError):
            self._validar(game, t)

    def test_id_duplicado_se_rechaza(self):
        game, t = self._con(2, [modo_anular(), modo_anular()])
        with self.assertRaises(GameError):
            self._validar(game, t)

    def test_modo_mixto_sin_respuesta_es_valido_si_otro_responde(self):
        # #199: un Talisman modal puede mezclar un modo de respuesta y uno
        # ordinario (ECL-005 Q13: solo se ofrece el modo legal en cada contexto).
        sin = {"id": "x", "programa": [{"v": "robar", "params": {"n": 1}}]}
        game, t = self._con(3, [modo_anular(), sin])
        r = self._validar(game, t)
        self.assertIsNone(r.get("respuesta"))
        self.assertEqual(len(r["modos"]), 2)

    def test_modos_todos_sin_respuesta_se_rechazan(self):
        sin1 = {"id": "x", "programa": [{"v": "robar", "params": {"n": 1}}]}
        sin2 = {"id": "y", "programa": [{"v": "robar", "params": {"n": 1}}]}
        game, t = self._con(31, [sin1, sin2])
        with self.assertRaises(GameError):
            self._validar(game, t)

    def test_modo_con_campo_desconocido_se_rechaza(self):
        extra = {**modo_prevenir(), "nota": "no"}
        game, t = self._con(4, [modo_anular(), extra])
        with self.assertRaises(GameError):
            self._validar(game, t)

    def test_nivel_comun_solo_admite_campos_comunes(self):
        game, t = self._con(5, [modo_anular(), modo_prevenir()],
                            programa=[{"v": "robar", "params": {"n": 1}}])
        with self.assertRaises(GameError):
            self._validar(game, t)

    def test_cada_modo_se_valida_como_una_resolucion(self):
        malo = modo_prevenir()
        malo["programa"] = [{"v": "robar", "params": {"n": 1}}]
        game, t = self._con(6, [modo_anular(), malo])
        with self.assertRaises(GameError):          # ranura sin referencia
            self._validar(game, t)

    def test_sin_modo_devuelve_la_lista_y_con_modo_el_modo(self):
        game, t = self._con(7, [modo_anular(), modo_prevenir()],
                            destino_final="barajar_castillo")
        comun = self._validar(game, t, exigir_candidatas=False)
        self.assertEqual([m["modo"] for m in comun["modos"]],
                         ["anular", "prevenir"])
        self.assertEqual(comun["destino_final"], "barajar_castillo")
        self.assertIsNotNone(comun["respuesta"])     # es un Talismán de respuesta
        uno = self._validar(game, t, modo="prevenir", exigir_candidatas=False)
        self.assertEqual(uno["modo"], "prevenir")
        self.assertEqual(uno["respuesta"]["categoria"], "prevenir")
        self.assertEqual(uno["destino_final"], "barajar_castillo")
        self.assertNotIn("modos", uno)

    def test_modo_desconocido_se_rechaza(self):
        game, t = self._con(8, [modo_anular(), modo_prevenir()])
        with self.assertRaises(GameError):
            self._validar(game, t, modo="otro")

    def test_modo_en_un_talisman_sin_modos_se_rechaza(self):
        game = preparar(9)
        t = efecto(game, P1, [{"v": "robar", "params": {"n": 1}}])
        with self.assertRaises(GameError):
            self._validar(game, t, modo="x")

    def test_destino_barajar_castillo_es_valido_y_otros_no(self):
        game, t = self._con(10, [modo_anular(), modo_prevenir()],
                            destino_final="barajar_castillo")
        self._validar(game, t, exigir_candidatas=False)
        game.habilidades[ENOC.id]["resolucion_talisman"][
            "destino_final"] = "mazo"
        with self.assertRaises(GameError):
            self._validar(game, t, exigir_candidatas=False)

    def test_un_talisman_modal_cuenta_como_carta_con_respuesta(self):
        game = preparar(11)
        modal(game, P1)
        self.assertTrue(game._hay_cartas_con_respuesta())


# ======================================================================
# Paso A: oferta y elección del modo
# ======================================================================
class PasoA(unittest.TestCase):
    def _montar(self, seed, programa=None, ranuras=None, *, coste=1,
                modos=None, **comunes):
        """P0 juega un efecto; P1 tiene el Talismán modal y un Aliado."""
        game = preparar(seed)
        a = O.aliado(game, P1, 1, Zone.LINEA_DEFENSA)
        x = efecto(
            game, P0,
            programa or [O.paso("destruir")],
            ranuras if ranuras is not None else [O.ranura(filtro="aliado")],
            coste=coste)
        t = modal(game, P1, modos, **comunes)
        return game, a, x, t

    def _jugadas_de(self, game, t):
        return [a for a in game.acciones_legales(P1)
                if a.tipo.name == "JUGAR_CARTA" and a.uid == t.uid]

    def test_dos_modos_aplicables_piden_eleccion_publica_en_el_paso_a(self):
        game, a, x, t = self._montar(20)
        lanzar(game, x, a)
        self.assertEqual(self._jugadas_de(game, t), [Action.jugar(t.uid)])
        antes = oro(game, P1)
        game.aplicar(Action.jugar(t.uid))
        pend = game.elecciones[0]
        self.assertIs(pend.tipo, TipoEleccion.OPCION)
        self.assertEqual(pend.jugador, P1)
        self.assertEqual(sorted(pend.opciones), ["anular", "prevenir"])
        self.assertEqual(oro(game, P1), antes)          # nada cobrado en A
        self.assertEqual(eventos(game, "talisman_modo_elegido"), [])
        self.assertEqual(
            sorted(a.eleccion for a in game.acciones_legales(P1)),
            ["anular", "prevenir"])

    def test_la_accion_de_jugar_se_registra_una_sola_vez(self):
        game, a, x, t = self._montar(21)
        lanzar(game, x, a)
        n = len([e for e in eventos(game, "accion")
                 if f"uid={t.uid}" in e.datos.get("acc", "")])
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_opcion("prevenir"))
        elegir_objetivo_si_hay(game, a)
        pasar_ventanas(game)
        despues = len([e for e in eventos(game, "accion")
                       if f"uid={t.uid}" in e.datos.get("acc", "")])
        self.assertEqual(despues - n, 1)

    def test_elegir_anular_anula_la_jugada_del_oponente(self):
        game, a, x, t = self._montar(22)
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_opcion("anular"))
        elegir_objetivo_si_hay(game, x)
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "accion_prevenida"), [])
        self.assertEqual(eventos(game, "talisman_modo_elegido")[-1].datos[
            "modo"], "anular")

    def test_elegir_prevenir_protege_al_aliado(self):
        game, a, x, t = self._montar(23)
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_opcion("prevenir"))
        elegir_objetivo_si_hay(game, a)
        pasar_ventanas(game)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(eventos(game, "talisman_modo_elegido")[-1].datos[
            "modo"], "prevenir")

    def test_un_modo_no_aplicable_no_se_pregunta_ni_se_elige(self):
        game, a, x, t = self._montar(24, coste=3)   # B1 3: no se anula
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones
                         and game.elecciones[0].tipo is TipoEleccion.OPCION)
        self.assertEqual(eventos(game, "talisman_modo_elegido")[-1].datos[
            "modo"], "prevenir")

    def test_con_un_solo_modo_aplicable_se_elige_solo_y_cp081(self):
        game, a, x, t = self._montar(25, coste=3)
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        elegir_objetivo_si_hay(game, a)
        pasar_ventanas(game)
        mod = eventos(game, "talisman_modo_elegido")
        self.assertEqual(len(mod), 1)
        self.assertEqual(mod[-1].datos["modo"], "prevenir")
        self.assertEqual(len(cp(game, "CP-081")), 1)

    def test_solo_anular_aplicable_se_elige_solo(self):
        # el efecto no afecta a ningún Aliado: solo el modo anular aplica
        game, a, x, t = self._montar(
            26, programa=[{"v": "robar", "params": {"n": 1}}], ranuras=[])
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "talisman_modo_elegido")[-1].datos[
            "modo"], "anular")
        self.assertIs(x.zona, Zone.CEMENTERIO)

    def test_ningun_modo_aplicable_no_se_ofrece(self):
        game, a, x, t = self._montar(
            27, programa=[{"v": "robar", "params": {"n": 1}}], ranuras=[],
            coste=3)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._jugadas_de(game, t), [])
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_no_se_ofrece_contra_un_efecto_propio(self):
        game = preparar(28, turno_de=P1)
        a = O.aliado(game, P1, 1, Zone.LINEA_DEFENSA)
        x = efecto(game, P1, [O.paso("destruir")],
                   [O.ranura(filtro="aliado", de="propio")])
        t = modal(game, P1, [modo_prevenir(), modo_jugador()])
        lanzar(game, x, a)
        self.assertEqual(self._jugadas_de(game, t), [])

    def test_fuera_del_paso_d_no_se_juega(self):
        game, a, x, t = self._montar(29)
        game.state.turno_de = game.state.activo = P1
        game.state.activo, game.state.inactivo = P1, P0
        self.assertEqual(self._jugadas_de(game, t), [])
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_marco_no_prevenible_deja_solo_anular(self):
        game, a, x, t = self._montar(30)
        game.habilidades[x.def_id]["resolucion_talisman"][
            "inmunidades"] = ["prevenir"]
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(eventos(game, "talisman_modo_elegido")[-1].datos[
            "modo"], "anular")

    def test_cp081_una_vez_por_aplicacion_y_nunca_desde_una_consulta(self):
        game, a, x, t = self._montar(31)
        lanzar(game, x, a)
        for _ in range(3):
            game.acciones_legales(P1)
            game.respuestas_legales(P1, game.en_curso[-1])
        self.assertEqual(cp(game, "CP-081"), [])
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(cp(game, "CP-081"), [])        # aún en el Paso A
        game.aplicar(Action.elegir_opcion("anular"))
        elegir_objetivo_si_hay(game, x)
        pasar_ventanas(game)
        crit = cp(game, "CP-081")
        self.assertEqual(len(crit), 1)
        self.assertTrue(crit[0].datos["solo_auditoria"])

    def test_consultas_puras(self):
        game, a, x, t = self._montar(32)
        lanzar(game, x, a)
        marco = game.en_curso[-1]
        antes = foto(game)
        rng = game.rng.getstate()
        game.respuestas_legales(P1, marco)
        game.acciones_legales(P1)
        game._modos_aplicables_respuesta(
            P1, t, game._validar_resolucion_talisman(
                t, P1, Zone.MANO, autorizado_por_efecto=False), marco)
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.rng.getstate(), rng)

    def test_cada_jugada_vuelve_a_preguntar_el_modo(self):
        game, a, x, t = self._montar(33)
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_opcion("anular"))
        elegir_objetivo_si_hay(game, x)
        pasar_ventanas(game)
        y = efecto(game, P0, [O.paso("destruir")],
                   [O.ranura(filtro="aliado")])
        t2 = poner(game, ENOC, P1, Zone.MANO)
        oros(game, P1, 1)
        game.state.tp = TP.VIGILIA_LIBRE
        game.state.turno_de = game.state.activo = P0
        lanzar(game, y, a)
        game.aplicar(Action.jugar(t2.uid))
        self.assertIs(game.elecciones[0].tipo, TipoEleccion.OPCION)


# ======================================================================
# Destino «Barájalo en tu Castillo»
# ======================================================================
class DestinoBarajar(unittest.TestCase):
    def _montar(self, seed, **comunes):
        game = preparar(seed)
        a = O.aliado(game, P1, 1, Zone.LINEA_DEFENSA)
        x = efecto(game, P0, [O.paso("destruir")],
                   [O.ranura(filtro="aliado")], coste=3)
        t = modal(game, P1, destino_final="barajar_castillo", **comunes)
        return game, a, x, t

    def test_al_resolverse_va_al_castillo_de_su_dueno_y_lo_baraja(self):
        game, a, x, t = self._montar(40)
        castillo = len(game.state.jugadores[P1].castillo)
        lanzar(game, x, a)
        barajados = len(eventos(game, "barajar_castillo"))
        game.aplicar(Action.jugar(t.uid))
        elegir_objetivo_si_hay(game, a)
        pasar_ventanas(game)
        self.assertIs(t.zona, Zone.CASTILLO)
        self.assertIn(t, game.state.jugadores[P1].castillo)
        self.assertEqual(len(game.state.jugadores[P1].castillo), castillo + 1)
        self.assertNotIn(t, game.state.jugadores[P1].cementerio)
        nuevos = eventos(game, "barajar_castillo")[barajados:]
        self.assertEqual([e.jugador for e in nuevos], [P1])
        self.assertEqual(nuevos[0].datos["razon"], "talisman_resuelto")
        self.assertFalse(t.jugandose)

    def test_conserva_el_total_de_cartas(self):
        game, a, x, t = self._montar(41)

        def total():
            return sum(len(list(p.todas())) for p in game.state.jugadores)
        antes = total()
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        elegir_objetivo_si_hay(game, a)
        pasar_ventanas(game)
        self.assertEqual(total(), antes)

    def test_anulado_va_al_cementerio_y_no_baraja(self):
        game, a, x, t = self._montar(42)
        anulador = poner(game, talisman_de_coste(game, 1), P0, Zone.MANO)
        game.habilidades[anulador.def_id] = {
            "nombre": "Fixture anulación",
            "resolucion_talisman": {
                "respuesta": {"categoria": "anular"},
                "objetivos_declaracion": [{
                    "clave": "j", "clase": "jugada_en_curso",
                    "de": "cualquiera"}],
                "programa": [{"v": "anular",
                              "params": {"carta": {"ref": "j"}}}]},
            "completo": False, "completo_carta": False}
        oros(game, P0, 1)
        lanzar(game, x, a)
        game.aplicar(Action.jugar(t.uid))
        if game.elecciones[0].tipo is TipoEleccion.OPCION:
            game.aplicar(Action.elegir_opcion("prevenir"))
        elegir_objetivo_si_hay(game, a)
        barajados = len(eventos(game, "barajar_castillo"))
        self.assertEqual(ventana(game).jugador, P0)      # P0 responde a Visión
        game.aplicar(Action.jugar(anulador.uid))
        elegir_objetivo_si_hay(game, t)
        pasar_ventanas(game)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), barajados)


# ======================================================================
# Evento `afectar_jugador` (CP-083)
# ======================================================================
def preventor_jugador(game, dueno, extra=()):
    t = poner(game, ENOC, dueno, Zone.MANO)
    game.habilidades[ENOC.id] = {
        "nombre": "Fixture afecta al jugador",
        "resolucion_talisman": {
            "objetivos_declaracion": [],
            "respuesta": {"categoria": "prevenir",
                          "evento": "afectar_jugador"},
            "programa": [{"v": "prevenir",
                          "params": {"evento": "afectar_jugador"}}, *extra]},
        "completo": False, "completo_carta": False}
    oros(game, dueno, int(ENOC.coste_oro or 0))
    return t


def paso(v, **p):
    return {"v": v, "params": p}


class AfectaAlJugador(unittest.TestCase):
    def _montar(self, seed, programa):
        game = preparar(seed)
        for _ in range(3):
            poner(game, O.def_limpia(game, CardType.ALIADO, 1), P1, Zone.MANO)
            poner(game, O.def_limpia(game, CardType.ALIADO, 1), P0, Zone.MANO)
        x = efecto(game, P0, programa)
        t = preventor_jugador(game, P1)
        return game, x, t

    def _previstas(self, game):
        return [a["evento"] for a in game.acciones_previstas(game.en_curso[-1])]

    def test_los_pasos_que_afectan_al_jugador_oponente(self):
        casos = {
            "botar rival": (paso("botar", n=1, a="rival"), True),
            "botar oponente": (paso("botar", n=1, a="oponente"), True),
            "botar cada jugador": (paso("botar", n=1, a="cada_jugador"), True),
            "descartar rival": (paso("descartar", n=1, a="rival"), True),
            "robar rival": (paso("robar", n=1, a="rival"), True),
            "mirar su mano": (paso("mirar", zona="mano", de="rival",
                                   todas=True), True),
            "botar propio": (paso("botar", n=1), False),
            "robar propio": (paso("robar", n=1), False),
            "descartar propio": (paso("descartar", n=1), False),
            "robar a si mismo": (paso("robar", n=1, a="controlador"), False),
        }
        for i, (nombre, (p, afecta)) in enumerate(casos.items()):
            with self.subTest(nombre):
                game, x, t = self._montar(50 + i, [p])
                game.aplicar(Action.jugar(x.uid))
                self.assertEqual("afectar_jugador" in self._previstas(game),
                                 afecta)

    def test_se_ofrece_solo_si_el_efecto_va_a_afectarle(self):
        game, x, t = self._montar(60, [paso("botar", n=2, a="rival")])
        game.aplicar(Action.jugar(x.uid))
        self.assertIn(Action.jugar(t.uid), game.acciones_legales(P1))
        game2, x2, t2 = self._montar(61, [paso("robar", n=1)])
        game2.aplicar(Action.jugar(x2.uid))
        self.assertNotIn(Action.jugar(t2.uid), game2.acciones_legales(P1))

    def test_no_se_ofrece_contra_un_efecto_propio(self):
        game = preparar(62, turno_de=P1)
        x = efecto(game, P1, [paso("botar", n=2, a="rival")])
        t = preventor_jugador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        self.assertNotIn(Action.jugar(t.uid), game.acciones_legales(P1))

    def test_la_prevencion_omite_la_parte_que_afecta_y_el_resto_se_resuelve(self):
        game, x, t = self._montar(
            64, [paso("botar", n=2, a="rival"), paso("robar", n=1)])
        castillo = len(game.state.jugadores[P1].castillo)
        c0 = len(game.state.jugadores[P0].castillo)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(game.state.jugadores[P1].castillo), castillo)
        self.assertEqual(len(game.state.jugadores[P0].castillo), c0 - 1)
        self.assertEqual(len(eventos(game, "robar")), 1)    # el resto se resuelve
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(eventos(game, "jugada_anulada"), [])

    def test_cada_jugador_solo_omite_la_parte_de_quien_previene(self):
        game, x, t = self._montar(
            65, [paso("botar", n=2, a="cada_jugador")])
        c0 = len(game.state.jugadores[P0].castillo)
        c1 = len(game.state.jugadores[P1].castillo)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(game.state.jugadores[P1].castillo), c1)
        self.assertEqual(len(game.state.jugadores[P0].castillo), c0 - 2)

    def test_mirar_la_mano_se_previene(self):
        game, x, t = self._montar(66, [paso("mirar", zona="mano", de="rival",
                                           todas=True)])
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(list(game.elecciones), [])

    def test_sin_prevencion_el_efecto_afecta_al_jugador(self):
        game, x, t = self._montar(67, [paso("botar", n=2, a="rival")])
        castillo = len(game.state.jugadores[P1].castillo)
        game.aplicar(Action.jugar(x.uid))
        pasar_ventanas(game)
        self.assertEqual(len(game.state.jugadores[P1].castillo), castillo - 2)

    def test_cp083_una_vez_por_parte_prevenida_y_no_desde_consultas(self):
        game, x, t = self._montar(
            68, [paso("botar", n=1, a="rival"),
                 paso("descartar", n=1, a="rival")])
        game.aplicar(Action.jugar(x.uid))
        game.acciones_legales(P1)
        game.respuestas_legales(P1, game.en_curso[-1])
        self.assertEqual(cp(game, "CP-083"), [])
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        crit = cp(game, "CP-083")
        self.assertEqual(len(crit), 2)                 # una por parte omitida
        self.assertEqual(cp(game, "CP-080"), [])
        self.assertTrue(all(e.datos["solo_auditoria"] for e in crit))

    def test_una_prevencion_del_marco_no_protege_de_otro_marco(self):
        game, x, t = self._montar(69, [paso("botar", n=1, a="rival")])
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        y = efecto(game, P0, [paso("botar", n=2, a="rival")])
        game.state.tp = TP.VIGILIA_LIBRE
        castillo = len(game.state.jugadores[P1].castillo)
        game.aplicar(Action.jugar(y.uid))
        pasar_ventanas(game)
        self.assertEqual(len(game.state.jugadores[P1].castillo), castillo - 2)

    def test_consultas_puras(self):
        game, x, t = self._montar(70, [paso("botar", n=2, a="rival")])
        game.aplicar(Action.jugar(x.uid))
        marco = game.en_curso[-1]
        antes = foto(game)
        rng = game.rng.getstate()
        game.acciones_previstas(marco)
        game.respuestas_legales(P1, marco)
        game.acciones_legales(P1)
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.rng.getstate(), rng)


if __name__ == "__main__":
    unittest.main()
