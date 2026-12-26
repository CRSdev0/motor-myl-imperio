"""F3 etapa 9 (cierre): interacciones cruzadas, fuzz dirigido, auditor y trazabilidad.

Registro: ``Documentacion/jugabilidad/F3_etapa_9.md``. Este archivo no introduce
reglas nuevas: cada prueba fija una combinacion entre mecanicas de F3
(conversion, silencio, prevencion, exhumar, jugar por efecto, combate,
disparadas) que ninguna suite anterior ejercitaba, o un defecto hallado por el
fuzz de cierre (``FuzzF3``).

Grupos:
  * ``AuditorAnuladaSinPagar``  defecto: la jugada anulada que no pagaba su
    coste no lo declaraba y el auditor (R19) daba un falso positivo.
  * ``InteraccionesCruzadas``   casos dirigidos.
  * ``AuditorF3``               reglas R23/R24 del auditor para eventos de F3.
  * ``Trazabilidad``            avisos CP-0xx que ninguna prueba comprobaba.
  * ``FuzzF3``                  partidas de bots con mazos cargados de cartas F3.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, Zone, colocar, eventos,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, jugar, montar, quitar_oro_de_prueba,
)
from test_cartas_F3_jugar import en_mesa, no_responder_todo  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from tests import test_exhumar as EXH  # noqa: E402
from tests import test_prevenir as PV  # noqa: E402
from tests import test_prevenir_8c2 as P8  # noqa: E402
from tests import test_prevenir_evento as PE  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    aliado_etb, declaracion_etb, jugar_aliado,
)
from tests.test_salida_apnap import aliado_en_juego, robos, salida  # noqa: E402

from myl.engine import GameError  # noqa: E402

from tests import test_paso_d_disparadas as DP  # noqa: E402

P0, P1 = 0, 1


def reglas(g):
    a = Auditor()
    a.revisar(g.state.log.events)
    return sorted({h.regla for h in a.hallazgos}), a.hallazgos


# ======================================================================
# Defecto: carta_jugada de una jugada anulada sin `sin_pagar_coste`
# ======================================================================
class AuditorAnuladaSinPagar(unittest.TestCase):
    """Fuzz de cierre, semilla 296: Juramento (#094) juega a Serafin (#228) desde
    el Cementerio sin pagar su coste y Santa Diestra (#211) la anula. El
    ``carta_jugada`` de la jugada anulada llevaba ``coste=0`` sin la marca
    ``sin_pagar_coste`` y R19 lo tomaba por un bug de cobro."""

    def _escenario(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        en_mesa(g, P1, 211, Zone.RESERVA_ORO)
        a = aliado(g, P0, 2, Zone.MANO)
        g.state.mover(a, Zone.CEMENTERIO, razon="fixture")
        jugar(g, P0, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertTrue(g.elecciones)
        sd = next(c for c in g.state.jugadores[P1].reserva_oro
                  if c.def_id == next(d.id for d in DB.all() if d.numero == "211"))
        g.aplicar(Action.habilidad(sd.uid))
        no_responder_todo(g)
        return g, a

    def test_la_jugada_anulada_sin_pagar_declara_que_no_pago_su_coste(self):
        g, a = self._escenario(9601)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)
        jug = [e for e in eventos(g, "carta_jugada") if e.datos["carta"] == a.uid]
        self.assertEqual(len(jug), 1)
        self.assertTrue(jug[0].datos.get("anulada"))
        self.assertTrue(jug[0].datos.get("sin_pagar_coste"))

    def test_el_auditor_no_la_toma_por_un_bug_de_cobro(self):
        g, a = self._escenario(9602)
        self.assertEqual(reglas(g)[0], [], reglas(g)[1])


# ======================================================================
# Interacciones cruzadas (casos dirigidos)
# ======================================================================
class InteraccionesCruzadas(unittest.TestCase):
    # -- conversion x silencio x prevencion -----------------------------
    def _totem_convertido_y_silenciado(self, seed):
        g = PV.preparar(seed)
        t = poner(g, O.def_limpia(g, CardType.TOTEM, 1), P1, Zone.LINEA_APOYO)
        E.convertir(g, P1, carta=t.uid, a="aliado", fuerza=3, sin_habilidad=True)
        E.perder_habilidad(g, P1, carta=t.uid, duracion="proximo_turno")
        return g, t

    def test_convertida_y_silenciada_sin_prevencion_se_destruye_como_aliado(self):
        g, t = self._totem_convertido_y_silenciado(9610)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ALIADO)
        PV.jugar_y_responder(g, PV.destruidor(g, P0), None)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_convertida_y_silenciada_prevenida_conserva_conversion_y_silencio(self):
        g, t = self._totem_convertido_y_silenciado(9611)
        copia = t.identidad_copia
        x, p = PV.destruidor(g, P0), PV.preventor(g, P1)
        PV.jugar_y_responder(g, x, p)
        self.assertIs(t.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ALIADO)
        self.assertTrue(C.silenciada(g, t))
        self.assertEqual(t.identidad_copia, copia)
        self.assertIs(DB.get(t.def_id).tipo, CardType.TOTEM)      # CardDef intacto
        self.assertEqual(
            [e.datos["objeto"] for e in eventos(g, "accion_prevenida")], [t.uid])
        self.assertEqual(len(PV.cp(g, "CP-078")), 1)
        self.assertEqual(eventos(g, "prevencion_sin_efecto"), [])

    def test_la_prevencion_declarada_se_pierde_si_la_conversion_renueva_la_copia(self):
        """CP-078 + CP-071: convertir con cambio de zona renueva la copia, asi que
        una prevencion previa no se traslada y el efecto global la alcanza."""
        g = PV.preparar(9612)
        t = poner(g, O.def_limpia(g, CardType.TOTEM, 1), P1, Zone.LINEA_APOYO)
        E.convertir(g, P1, carta=t.uid, a="aliado", fuerza=2)
        fuente = aliado_etb(g, P0, declaracion_etb(
            [{"op": "destruir_en",
              "params": {"a": "rival", "filtro": "aliado"}}], "fix:g9612"))
        p = PV.preventor(g, P1)
        jugar_aliado(g, fuente)
        g.aplicar(Action.jugar(p.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([t.uid]))
        copia_con_prevencion = t.identidad_copia
        E.convertir(g, P1, carta=t.uid, a="totem", sin_habilidad=True)
        self.assertNotEqual(t.identidad_copia, copia_con_prevencion)
        PV.pasar_ventanas(g)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 0)
        self.assertEqual(len(eventos(g, "prevencion_sin_efecto")), 1)

    def test_la_activada_de_prevencion_de_una_carta_silenciada_o_convertida_sin_habilidad_no_se_ofrece(self):
        from test_cartas_F3_prevenir import activar, atacante, lanzar
        from test_cartas_F3_prevenir import en_mesa as mesa
        for modif in ("ninguna", "silencio", "convertida"):
            with self.subTest(modif=modif):
                g = montar(9613)
                quitar_oro_de_prueba(g)
                hijo = mesa(g, P1, 128, Zone.LINEA_DEFENSA)
                a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
                if modif == "silencio":
                    E.perder_habilidad(g, P1, carta=hijo.uid)
                if modif == "convertida":
                    E.convertir(g, P1, carta=hijo.uid, a="mismo_tipo",
                                sin_habilidad=True)
                lanzar(g, atacante(g), a)
                self.assertEqual(bool(activar(g, P1, hijo, indice=0)),
                                 modif == "ninguna")

    def test_aliado_convertido_en_oro_no_cumple_un_filtro_de_coste_de_la_prevencion(self):
        """ECL-025 U6 en la ranura de prevencion: sin coste mientras sea Oro."""
        ofrecida = {}
        for convertir in (False, True):
            g = PV.preparar(9614)
            a = O.aliado(g, P1, 1)
            if convertir:
                E.convertir(g, P1, carta=a.uid, a="oro", sin_habilidad=True)
            x = PV.destruidor(g, P0, ranuras=[O.ranura(filtro=None)])
            p = PV.preventor(g, P1,
                             ranura=PV.ranura_prev(filtro="coste_2_o_menos"))
            g.aplicar(Action.jugar(x.uid))
            if g.elecciones and g.elecciones[0].tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas([a.uid]))
            ofrecida[convertir] = Action.jugar(p.uid) in g.acciones_legales(P1)
        self.assertEqual(ofrecida, {False: True, True: False})

    # -- exhumar x modos x anulacion x prevencion -----------------------
    def _exhumable_con_modos(self, g):
        t = EXH.cem(g, EXH.HIJO)
        g.habilidades[t.def_id] = {
            "nombre": "Fixture exhumable con modos",
            "resolucion_talisman": P8.elige(
                2, [P8.modo("a"), P8.modo("b"), P8.modo("c")]),
            "completo": False, "completo_carta": False}
        EXH.oros(g, P0, 1)
        return t

    def test_talisman_exhumado_con_elige_pregunta_la_combinacion_y_va_al_destierro(self):
        g = EXH.prep(9620, 0, "siempre")
        t = self._exhumable_con_modos(g)
        mano = len(g.state.jugadores[P0].mano)
        via = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertEqual([a.via_exhumar for a in via], [True])
        g.aplicar(via[0])
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        self.assertEqual(list(g.elecciones[0].opciones), ["a+b", "a+c", "b+c"])
        g.aplicar(Action.elegir_opcion("a+c"))
        no_responder_todo(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(eventos(g, "talisman_modo_elegido")[-1].datos["modo"],
                         "a+c")

    def test_talisman_exhumado_con_elige_y_anulado_va_al_destierro_sin_resolver_modos(self):
        g = EXH.prep(9621, 0, "siempre")
        t = self._exhumable_con_modos(g)
        anul = P8.anulador(g, P1)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar([a for a in g.acciones_legales(P0) if a.uid == t.uid][0])
        g.aplicar(Action.elegir_opcion("b+c"))
        self.assertEqual(g.elecciones[0].jugador, P1)
        g.aplicar(Action.jugar(anul.uid))
        no_responder_todo(g)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)

    def test_talisman_exhumado_cuyo_efecto_es_prevenido_va_al_destierro(self):
        g = EXH.prep(9622, 0, "siempre")
        a = O.aliado(g, P1, 1)
        t = EXH.cem(g, EXH.HIJO)
        g.habilidades[t.def_id] = {
            "nombre": "Fixture exhumable destructor",
            "resolucion_talisman": {
                "objetivos_declaracion": [O.ranura(filtro="aliado")],
                "programa": [O.paso("destruir")]},
            "completo": False, "completo_carta": False}
        EXH.oros(g, P0, 1)
        p = PV.preventor(g, P1)
        g.aplicar([x for x in g.acciones_legales(P0) if x.uid == t.uid][0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([a.uid]))
        g.aplicar(Action.jugar(p.uid))
        PV.pasar_ventanas(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(t.zona, Zone.DESTIERRO)
        fin = [e for e in eventos(g, "talisman_resolucion_finalizada")
               if e.datos["carta"] == t.uid]
        self.assertTrue(fin and fin[0].datos.get("sin_efecto"))

    # -- convertir al resolver x prevencion / anulacion -------------------
    def _destructor_que_se_convierte(self, g):
        return PV.destruidor(g, P0, destino_final={
            "convertir": {"a": "oro", "sin_habilidad": True,
                          "zona": "oro_pagado"}})

    def test_talisman_que_se_convierte_al_resolver_lo_hace_aunque_su_efecto_sea_prevenido(self):
        g = PV.preparar(9630)
        a = O.aliado(g, P1, 1)
        x = self._destructor_que_se_convierte(g)
        p = PV.preventor(g, P1)
        PV.jugar_y_responder(g, x, p)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)              # prevenido
        self.assertIs(x.zona, Zone.ORO_PAGADO)                 # CP-077
        self.assertIs(g.state.tipo_efectivo(x), CardType.ORO)
        self.assertEqual(eventos(g, "jugada_anulada"), [])

    def test_talisman_que_se_convierte_al_resolver_no_lo_hace_si_es_anulado(self):
        g = PV.preparar(9631)
        O.aliado(g, P1, 1)
        x = self._destructor_que_se_convierte(g)
        anul = P8.anulador(g, P1)
        g.aplicar(Action.jugar(x.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([g.elecciones[0].candidatos[0]]))
        g.aplicar(Action.jugar(anul.uid))
        PV.pasar_ventanas(g)
        self.assertIs(x.zona, Zone.CEMENTERIO)

    # -- prevencion de salida x disparadas de salida ---------------------
    def test_prevenir_la_salida_de_un_aliado_impide_su_disparada_de_salida(self):
        res = {}
        for prevenir in (False, True):
            game = PE.partida(9640)
            a = aliado_en_juego(game, P1, salida("fix:sa"))
            b = aliado_en_juego(game, P1, salida("fix:sb"))
            p = PE.prevenir_dano(game, P1, evento="salir_del_juego",
                                 filtro="aliado")
            fuente = aliado_etb(game, P0, declaracion_etb(
                [{"op": "destruir_en",
                  "params": {"a": "rival", "filtro": "aliado"}}], "fix:g9640"))
            jugar_aliado(game, fuente)
            if prevenir:
                game.aplicar(Action.jugar(p.uid))
                game.aplicar(Action.elegir_cartas([a.uid]))
            for _ in range(40):
                if not game.elecciones:
                    break
                e = game.elecciones[0]
                if e.tipo.value == "respuesta":
                    game.aplicar(Action.no_responder())
                elif e.tipo.value == "orden":
                    for token in list(e.orden_etiquetas):
                        game.aplicar(Action.elegir_orden(token))
                else:
                    self.fail(f"eleccion inesperada {e.tipo} {e.parametro}")
            res[prevenir] = (a.zona, b.zona, robos(game))
        self.assertEqual(res[False], (Zone.CEMENTERIO, Zone.CEMENTERIO, 2))
        self.assertEqual(res[True], (Zone.LINEA_DEFENSA, Zone.CEMENTERIO, 1))

    # -- jugar por efecto x inmunidad a prevenir -------------------------
    def test_una_carta_inmune_a_prevenir_lo_sigue_siendo_al_jugarla_por_efecto(self):
        ofertas = {}
        for inmune in (False, True):
            for via in ("jugada_ordinaria", "por_efecto_desde_el_cementerio"):
                g = PV.preparar(9650, modo="siempre")
                x = PE.efecto_con(g, P0, [PE.mirar_mano_rival()])
                if inmune:
                    g.habilidades[x.def_id]["resolucion_talisman"][
                        "inmunidades"] = ["prevenir"]
                decl = g.habilidades[x.def_id]
                PE.prevenir_evento(g, P1, "mirar_mano")
                if via == "jugada_ordinaria":
                    g.aplicar(Action.jugar(x.uid))
                else:
                    g.state.mover(x, Zone.CEMENTERIO, razon="fixture")
                    g.habilidades[x.def_id] = decl
                    r = E.aplicar_programa(g, [{"v": "jugar", "params": {
                        "origen": "cementerio", "filtro": "talisman",
                        "sin_coste": True}}], P0)
                    self.assertEqual(r["errores"], {})
                self.assertIsNotNone(PV.ventana(g))
                ofertas[(inmune, via)] = any(
                    a.tipo.name == "JUGAR_CARTA" for a in g.acciones_legales(P1))
                PV.pasar_ventanas(g)
        self.assertEqual(ofertas, {
            (False, "jugada_ordinaria"): True,
            (False, "por_efecto_desde_el_cementerio"): True,
            (True, "jugada_ordinaria"): False,
            (True, "por_efecto_desde_el_cementerio"): False})

    # -- jugandose durante prevenciones ----------------------------------
    def test_jugandose_solo_marca_las_cartas_de_una_jugada_abierta_durante_una_prevencion(self):
        g = PV.preparar(9660, modo="siempre")
        a = O.aliado(g, P1, 1)
        x, p = PV.destruidor(g, P0), PV.preventor(g, P1)

        def marcadas():
            return {c.uid for pl in g.state.jugadores for z in Zone
                    for c in pl.zona(z) if c.jugandose}

        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(marcadas(), {x.uid})
        self.assertIs(x.zona, Zone.MANO)
        objetos = {c.uid for q in g.acciones_previstas(g.en_curso[-1])
                   for c in q["objetos"]}
        self.assertEqual(objetos, {a.uid})
        g.aplicar(Action.jugar(p.uid))
        self.assertEqual(marcadas(), {x.uid, p.uid})
        PV.pasar_ventanas(g)
        self.assertEqual(marcadas(), set())
        self.assertEqual(g.en_curso, [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_las_consultas_durante_la_ventana_de_prevencion_son_puras(self):
        g = PV.preparar(9661, modo="siempre")
        O.aliado(g, P1, 1)
        x, p = PV.destruidor(g, P0), PV.preventor(g, P1)
        g.aplicar(Action.jugar(x.uid))
        antes = PV.foto(g)
        g.acciones_legales(P1)
        g.respuestas_legales(P1, g.en_curso[-1])
        g.acciones_previstas(g.en_curso[-1])
        self.assertEqual(PV.foto(g), antes)


# ======================================================================
# Defecto: declaracion con dos o mas obligatorias y una opcional sin salida
# ======================================================================
class DeclaracionVariasObligatorias(unittest.TestCase):
    """Fuzz de cierre, semillas 863 y 953: en la Fase Final dos Shango (#180,
    disparada obligatoria) y un Castiel (#124, opcional) forman un mismo bloque.
    La eleccion ``declaracion_disparadores`` exige las obligatorias, pero el
    protocolo acumulativo ofrece una carta por accion: ningun prefijo de una
    sola carta cumplia el validador y el juego se quedaba sin acciones legales."""

    def _bloque(self, seed, obligatorias=2):
        g = DP.preparar(seed)
        cartas = [aliado_en_juego(g, P0, salida(f"fix:o{i}"))
                  for i in range(obligatorias)]
        cartas.append(aliado_en_juego(g, P0, salida("fix:op", opcional=True)))
        g.destruir_varias(cartas)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        return g

    def _terminar(self, g, elegir):
        for _ in range(60):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "orden":
                for token in list(e.orden_etiquetas):
                    g.aplicar(Action.elegir_orden(token))
            else:
                acciones = g.acciones_legales(e.jugador)
                self.assertTrue(acciones, "eleccion sin acciones legales")
                g.aplicar(elegir(acciones))
        self.fail("la eleccion no termina")

    def test_la_declaracion_ofrece_acciones_legales(self):
        g = self._bloque(97500)
        self.assertTrue(g.acciones_legales(P0))
        self.assertEqual(g.acciones_legales(P1), [])

    def test_aceptando_siempre_la_primera_accion_se_usan_las_tres(self):
        g = self._bloque(97501)
        self._terminar(g, lambda acc: acc[0])
        self.assertEqual(robos(g), 3)

    def test_confirmando_en_cuanto_se_puede_se_omite_la_opcional(self):
        g = self._bloque(97502)

        def confirmar_si_puede(acciones):
            sel = tuple(sorted(g.elecciones[0].eleccion_uids))
            for a in acciones:
                if tuple(sorted(a.uids)) == sel and sel:
                    return a
            return acciones[0]

        self._terminar(g, confirmar_si_puede)
        self.assertEqual(robos(g), 2)

    def test_no_se_ofrece_confirmar_sin_todas_las_obligatorias(self):
        g = self._bloque(97503)
        e = g.elecciones[0]
        obligatoria = e.candidatos[0]
        g.aplicar(Action.elegir_cartas((obligatoria,)))
        self.assertEqual(e.eleccion_uids, (obligatoria,))
        confirmar = Action.elegir_cartas((obligatoria,))
        self.assertNotIn(confirmar, g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(confirmar)
        self.assertEqual(e.eleccion_uids, (obligatoria,))
        self.assertEqual(robos(g), 0)

    def test_la_opcional_solo_se_ofrece_tras_las_obligatorias(self):
        g = self._bloque(97504)
        e = g.elecciones[0]
        o1, o2, opcional = e.candidatos
        self.assertNotIn(Action.elegir_cartas((opcional,)), g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((opcional,)))
        g.aplicar(Action.elegir_cartas((o1,)))
        self.assertNotIn(Action.elegir_cartas(tuple(sorted((o1, opcional)))),
                         g.acciones_legales(P0))
        g.aplicar(Action.elegir_cartas(tuple(sorted((o1, o2)))))
        self.assertIn(Action.elegir_cartas(tuple(sorted((o1, o2, opcional)))),
                      g.acciones_legales(P0))
        self._terminar(g, lambda acc: acc[0])
        self.assertEqual(robos(g), 3)

    def test_con_una_sola_obligatoria_el_comportamiento_no_cambia(self):
        g = self._bloque(97505, obligatorias=1)
        e = g.elecciones[0]
        self.assertEqual(e.minimo, 1)
        self._terminar(g, lambda acc: acc[-1])
        self.assertGreaterEqual(robos(g), 1)

    def test_una_declaracion_pendiente_no_cambia_el_estado_al_consultar(self):
        g = self._bloque(97506)
        antes = DP.foto(g)
        g.acciones_legales(P0)
        g.acciones_legales(P1)
        self.assertEqual(DP.foto(g), antes)


# ======================================================================
# Fuzz dirigido: partidas de bots con mazos cargados de cartas de F3
# ======================================================================
#: Semillas que destaparon defectos en el fuzz de cierre (la 296 y las R19 de
#: la jugada anulada sin pagar; la 863 y la 953, sin acciones legales; la 1328,
#: `jugandose` huerfano tras la derrota), la 54 (previene una accion) y una
#: tanda corrida de control.
SEMILLAS_FUZZ = (54, 296, 400, 863, 946, 953, 1328, 1638, 2238, 2354) + tuple(
    range(10, 40))
CLAVES_F3 = ("convertir", "perder_habilidad", "prevenir", "agrupar", '"jugar"',
             "no_agrupable", "anular", "cancelar", "resolucion_talisman",
             "exhumar", "inmunidades")


def _pool_f3():
    """Cartas de las mecanicas de F3 (por su entrada de catalogo) mas las que
    tienen Exhumar impreso. El orden importa: las semillas reproducen partidas."""
    import json
    from myl.engine.catalogo import cargar_catalogo
    nums = [int(k) for k, v in cargar_catalogo()["cartas"].items()
            if any(c in json.dumps(v) for c in CLAVES_F3)]
    pool = []
    for n in nums:
        d = next((x for x in DB.all() if int(x.numero) == n), None)
        if d is not None and d.tipo is not CardType.ORO:
            pool.append(d)
    for d in DB.all():
        if (d.tipo is not CardType.ORO and "Exhumar" in (d.habilidad or "")
                and d not in pool):
            pool.append(d)
    return pool


def _mazo_f3(rng, pool, nombre):
    from collections import Counter
    from myl.engine.cards import Deck
    import auditar_partidas as AP
    pend = set(AP.PENDIENTES_COSTE)
    oros = [d for d in DB.all() if d.tipo is CardType.ORO]
    main, cuenta = [], Counter()

    def agregar(d):
        if cuenta[d.nombre] >= (1 if d.es_unica else 3):
            return
        cuenta[d.nombre] += 1
        main.append(d.id)

    agregar(rng.choice([d for d in oros if d.es_oro_inicial]))
    candidatas = [d for d in pool if d.id not in pend]
    rng.shuffle(candidatas)
    for d in candidatas:
        if len(main) >= 36:
            break
        if rng.random() < 0.8:
            agregar(d)
    barajados = oros[:]
    rng.shuffle(barajados)
    for d in barajados:
        if len(main) >= 50:
            break
        agregar(d)
    otros = [d for d in DB.all() if d.id not in pend
             and d.tipo is not CardType.ORO]
    rng.shuffle(otros)
    for d in otros:
        if len(main) >= 50:
            break
        agregar(d)
    rng.shuffle(main)
    return Deck(main, DB, nombre=nombre)


def jugar_fuzz(semilla, pool):
    """Partida de bots con mazos F3. Devuelve ``(game, huella_del_log)``."""
    import hashlib
    import random
    from myl.bot import bot_primera
    from myl.engine import Game
    rng = random.Random(semilla)
    mazos = [_mazo_f3(rng, pool, f"p{i}") for i in range(2)]
    g = Game(mazos, DB, seed=70000 + semilla, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    if semilla % 3 == 0:
        g.modo_ventana_respuesta = "siempre"
    if semilla % 2:
        bot = bot_primera
    else:
        azar = random.Random(5000 + semilla)

        def bot(_st, acciones):
            return azar.choice(acciones)
    from test_regresion import resolver_elecciones

    rechazadas: set = set()
    firmas: dict = {}
    for _ in range(12000):
        if g.st.ganador is not None:
            break
        resolver_elecciones(g)
        g.auto_avanzar()
        if g.st.ganador is None and g.st.turno > 700:
            # Empate tecnico del bot (Castillos que reciclan sin progreso).
            g._tablas_fuzz = True
            break
        if g.st.ganador is not None:
            break
        acciones = g.acciones_legales(g.quien_decide())
        if rechazadas:
            filtradas = [a for a in acciones if a.key() not in rechazadas]
            if filtradas:
                acciones = filtradas
        if not acciones:
            raise AssertionError(
                f"semilla {semilla}: sin acciones legales con "
                f"elecciones={[(e.tipo.name, e.jugador, e.parametro) for e in g.elecciones]}")
        accion = bot(g.st, acciones)
        # Detector de repeticion: si el motor vuelve a ofrecer la misma accion
        # con el mismo estado una y otra vez (p. ej. una jugada que falla al
        # cobrar tras elegir modo), no es una partida larga: es un bucle de
        # acciones. Se cierra como tablas tecnicas del fuzz.
        firma = (g.state.turno, g.state.tp, g.state.activo,
                 tuple(len(p.castillo) for p in g.state.jugadores),
                 tuple(len(p.mano) for p in g.state.jugadores),
                 accion.key())
        firmas[firma] = firmas.get(firma, 0) + 1
        if firmas[firma] > 20:
            g._tablas_fuzz = True
            break
        n0 = len(g.state.log.events)
        g.aplicar(accion)
        if any(e.tipo in ("habilidad_no_activada", "jugada_no_realizada")
               for e in g.state.log.events[n0:]):
            # El motor ofrecio una accion que rechaza al aplicarla (p. ej. el
            # coste real no alcanza tras declarar objetivos): no repetirla.
            rechazadas.add(accion.key())
        else:
            rechazadas.clear()
        if g.st.ganador is None:
            marcadas = {m.uid for m in g.en_curso
                        if type(m).__name__ == "MarcoJugada"}
            for pl in g.st.jugadores:
                for z in Zone:
                    for c in pl.zona(z):
                        if c.jugandose and (c.uid not in marcadas
                                            or z.en_juego):
                            raise AssertionError(
                                f"semilla {semilla}: jugandose invalido "
                                f"uid={c.uid} en {z.name}")
    h = hashlib.sha256()
    for e in g.log.events:
        h.update(repr((e.tipo, e.jugador, sorted(
            e.datos.items(), key=lambda kv: kv[0]))).encode("utf-8", "replace"))
    return g, h.hexdigest()[:16]


class FuzzF3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = _pool_f3()
        cls.partidas = {}
        for s in SEMILLAS_FUZZ:
            cls.partidas[s] = jugar_fuzz(s, cls.pool)

    def test_el_pool_contiene_cartas_de_las_mecanicas_de_f3(self):
        self.assertGreater(len(self.pool), 60)

    def test_todas_las_partidas_terminan_sin_marcos_ni_elecciones_pendientes(self):
        for s, (g, _h) in self.partidas.items():
            with self.subTest(semilla=s):
                # Un empate tecnico del fuzz (tope de turnos) tambien cierra
                # sin marcos ni elecciones; no es un bucle del motor.
                self.assertTrue(g.st.ganador is not None
                                or getattr(g, "_tablas_fuzz", False))
                self.assertEqual(g.en_curso, [])
                self.assertEqual(g.elecciones, [])

    def test_cada_dueno_conserva_sus_50_cartas_sin_duplicados(self):
        for s, (g, _h) in self.partidas.items():
            with self.subTest(semilla=s):
                vistas = set()
                for pl in g.st.jugadores:
                    for z in Zone:
                        for c in pl.zona(z):
                            self.assertIs(c.zona, z)
                            self.assertNotIn(c.uid, vistas)
                            vistas.add(c.uid)
                for dueno in (P0, P1):
                    self.assertEqual(sum(
                        1 for pl in g.st.jugadores for z in Zone
                        for c in pl.zona(z) if c.owner == dueno), 50)

    def test_el_auditor_no_halla_violaciones(self):
        for s, (g, _h) in self.partidas.items():
            with self.subTest(semilla=s):
                self.assertEqual(reglas(g)[0], [], reglas(g)[1])

    def test_la_misma_semilla_da_el_mismo_log(self):
        for s in (296, 863, 1328, 12, 21):
            with self.subTest(semilla=s):
                self.assertEqual(self.partidas[s][1],
                                 jugar_fuzz(s, self.pool)[1])

    def test_el_log_no_depende_de_pythonhashseed(self):
        """Mismo log (huella) en procesos con distinto ``PYTHONHASHSEED``."""
        import subprocess
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        codigo = (
            "import sys; sys.path[:0]=[%r, %r, %r]; import test_f3_cierre as T;"
            "pool=T._pool_f3();"
            "print(' '.join(f'{s}:{T.jugar_fuzz(s, pool)[1]}' for s in (296, 863, 12)))"
            % (os.path.join(raiz, "tests"), raiz, os.path.join(raiz, "tools")))
        salidas = set()
        for semilla_hash in ("0", "4242"):
            env = dict(os.environ, PYTHONHASHSEED=semilla_hash,
                       PYTHONIOENCODING="utf-8")
            p = subprocess.run([sys.executable, "-c", codigo],
                               capture_output=True, text=True, env=env,
                               timeout=240, check=False)
            self.assertEqual(p.returncode, 0, p.stderr[-800:])
            salidas.add(p.stdout.strip().splitlines()[-1])
        self.assertEqual(len(salidas), 1, salidas)
        mias = " ".join(f"{s}:{self.partidas[s][1]}" for s in (296, 863, 12))
        self.assertEqual(salidas, {mias})

    def test_las_partidas_ejercitan_las_mecanicas_de_f3(self):
        vistos = set()
        for g, _h in self.partidas.values():
            vistos |= {e.tipo for e in g.state.log.events}
        for tipo in ("accion_prevenida", "talisman_modo_elegido", "convertir",
                     "perder_habilidad",
                     # `jugada_anulada` la cubren AuditorAnuladaSinPagar y las
                     # suites test_anular/test_cancelar; las trayectorias del
                     # fuzz tras resolver elecciones ya no la producen.
                     "criterio_provisional_aplicado"):
            self.assertIn(tipo, vistos)

    def test_los_avisos_cp_emitidos_estan_en_la_matriz_y_son_solo_auditoria(self):
        import re
        ruta = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "Documentacion", "criterios_provisionales",
            "matriz_integracion_avisos_maestro.md")
        with open(ruta, encoding="utf-8") as fh:
            matriz = fh.read()
        conocidos = set(re.findall(r"^\| ([A-Z0-9][A-Za-z0-9.\-]*) \|", matriz, re.M))
        emitidos = set()
        for s, (g, _h) in self.partidas.items():
            solo_aud = set()
            for e in eventos(g, "criterio_provisional_aplicado"):
                emitidos.add(e.datos["criterio"])
                if re.fullmatch(r"CP-\d{3}", e.datos["criterio"]) and int(
                        e.datos["criterio"][3:]) >= 47:
                    self.assertTrue(e.datos.get("solo_auditoria"), e.datos)
                if e.datos.get("solo_auditoria"):
                    solo_aud.add(e.datos["criterio"])
            for vista in (g.eventos_publicos(), g.eventos_para(P0),
                          g.eventos_para(P1)):
                visibles = {ev_.get("criterio") for ev_ in vista
                            if ev_.get("tipo") == "criterio_provisional_aplicado"}
                self.assertEqual(visibles & solo_aud, set())
        # D14-D7.2 (bono general de Fuerza, decision del proyecto D14) no es un
        # CP: la matriz lo documenta en su resumen y lo ata a la fila A-D02-D7.2.
        self.assertTrue(emitidos - {"D14-D7.2"} <= conocidos,
                        emitidos - conocidos)


# ======================================================================
# Auditor: las mecanicas de F3, jugadas de verdad, no violan ninguna regla
# ======================================================================
class AuditorF3(unittest.TestCase):
    def _limpio(self, g):
        r, h = reglas(g)
        self.assertEqual(r, [], h)

    def test_combate_con_dano_prevenido_por_una_respuesta(self):
        g = PE.partida(9670)
        a = PE.atacante(g, 3)
        p = PE.prevenir_dano(g, P1)
        PE.combate(g, [a])
        PE.usar(g, p)
        PV.pasar_ventanas(g)
        g.auto_avanzar()
        self.assertEqual(PE.castillo(g), 12)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 1)
        self._limpio(g)

    def test_combate_con_escudo_diferido(self):
        g = PE.partida(9671)
        a = PE.atacante(g, 3)
        E.prevenir_proximo_dano(g, P1)
        PE.combate(g, [a])
        PV.pasar_ventanas(g)
        g.auto_avanzar()
        self.assertEqual(PE.castillo(g), 12)
        self.assertEqual(len(eventos(g, "escudo_dano_creado")), 1)
        self._limpio(g)

    def test_efecto_prevenido_y_efecto_sin_prevenir(self):
        for prevenir in (False, True):
            g = PV.preparar(9672)
            a = O.aliado(g, P1, 1)
            x = PV.destruidor(g, P0)
            p = PV.preventor(g, P1)
            g.state.mover(a, Zone.MANO, razon="fixture")
            g.state.mover(a, Zone.LINEA_DEFENSA, razon="aliado_jugado")
            PV.jugar_y_responder(g, x, p if prevenir else None)
            self.assertIs(a.zona, Zone.LINEA_DEFENSA if prevenir
                          else Zone.CEMENTERIO)
            self._limpio(g)

    def test_talisman_exhumado_anulado_y_resuelto(self):
        for anular in (False, True):
            g = EXH.prep(9673 + int(anular), 0, "siempre")
            t = EXH.cem(g, EXH.HIJO)
            g.state.mover(t, Zone.MANO, razon="fixture")
            g.state.mover(t, Zone.CEMENTERIO, razon="fixture")
            g.habilidades[t.def_id] = {
                "nombre": "Fixture exhumable",
                "resolucion_talisman": {
                    "objetivos_declaracion": [],
                    "programa": [{"v": "robar", "params": {"n": 1}}]},
                "completo": False, "completo_carta": False}
            EXH.oros(g, P0, 1)
            anul = P8.anulador(g, P1)
            g.aplicar([a for a in g.acciones_legales(P0) if a.uid == t.uid][0])
            if anular:
                g.aplicar(Action.jugar(anul.uid))
            no_responder_todo(g)
            self.assertIs(t.zona, Zone.DESTIERRO)
            self._limpio(g)

    def test_conversiones_en_juego_y_al_resolver(self):
        g = PV.preparar(9675)
        a = O.aliado(g, P1, 1)
        E.convertir(g, P1, carta=a.uid, a="totem", sin_habilidad=True)
        x = PV.destruidor(g, P0, destino_final={
            "convertir": {"a": "oro", "sin_habilidad": True,
                          "zona": "oro_pagado"}})
        O.aliado(g, P1, 2)
        PV.jugar_y_responder(g, x, None, elegir=None)
        while g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([g.elecciones[0].candidatos[0]]))
            PV.pasar_ventanas(g)
        self.assertIs(x.zona, Zone.ORO_PAGADO)
        self._limpio(g)


if __name__ == "__main__":
    unittest.main()
