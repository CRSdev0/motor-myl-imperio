"""F4 oleada 3 / D.CANT: cantidades dinamicas (contrato generico del motor).

Formulas nuevas de ``efectos._resolver_cantidad_dinamica`` (se suman a literal,
``coste_carta``, ``diferencia_de_oro``, ``fuerza_fuente`` y ``conteo``):

* ``fuerza_carta`` / ``coste_carta`` con ``carta``: ``{"ref": clave}`` (objetivo
  del Paso A, revalidado al resolver: si ya no vale, esa parte es cero),
  ``"portador"``, ``"fuente"``, ``{"paso": clave}`` o un UID. Fuerza y coste
  EFECTIVOS (``fuerza_efectiva``, ``coste_en_juego``); una carta no Oro
  convertida en Oro no tiene coste (ECL-025 U6).
* ``conteo_distintos``: valores distintos de ``tipo`` o ``coste``.
* ``resultado_paso``: movimientos de un paso previo medidos con
  ``op: registro_pasos`` (abrir/cerrar); sobrevive a las elecciones.
* ``hasta`` y ``repartir`` aceptan cualquier formula como maximo.

Se prueba con fixtures sobre definiciones reales; no se toca el catalogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from myl.engine.efectos import _aplicar_paso  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_auditoria_robar import (  # noqa: E402
    DB, carta, castillo, nueva,
)
from tests.test_u1_objetivos import activadora, activar  # noqa: E402
from tests.test_paso_d_disparadas import preparar  # noqa: E402

P0, P1 = 0, 1


def arma_def():
    return next(d for d in DB.all() if d.tipo is CardType.ARMA)


def aliado_def(coste=None):
    return next(d for d in DB.all() if d.tipo is CardType.ALIADO
                and (coste is None or d.coste_oro == coste)
                and d.fuerza is not None)


def paso_robar(n):
    return {"v": "robar", "n": n}


def cartas_en_mano(game, jugador=P0):
    return len(game.state.jugadores[jugador].mano)


def evento(game, tipo):
    return [e for e in game.state.log.events if e.tipo == tipo]


class FuerzaYCosteDeCarta(unittest.TestCase):
    def test_fuerza_del_portador_usa_la_vista_efectiva(self):
        game = nueva()
        castillo(game, P0, 12)
        aliado = carta(game, aliado_def().numero, P0, Zone.LINEA_DEFENSA)
        arma = carta(game, arma_def().numero, P0, Zone.LINEA_APOYO)
        aliado.armas.append(arma.uid)
        aliado.fuerza_mod = 2
        esperado = game.fuerza_efectiva(aliado)
        self.assertGreaterEqual(esperado, 2)
        resultado = _aplicar_paso(game, paso_robar(
            {"tipo": "fuerza_carta", "carta": "portador"}), P0, fuente=arma)
        self.assertFalse(resultado.get("errores"))
        self.assertEqual(cartas_en_mano(game), esperado)

    def test_fuerza_sin_portador_es_cero_y_deja_evento(self):
        game = nueva()
        castillo(game, P0, 6)
        arma = carta(game, arma_def().numero, P0, Zone.LINEA_APOYO)
        _aplicar_paso(game, paso_robar(
            {"tipo": "fuerza_carta", "carta": "portador"}), P0, fuente=arma)
        self.assertEqual(cartas_en_mano(game), 0)
        self.assertTrue(evento(game, "robar_cantidad_no_resuelta"))

    def test_fuerza_de_carta_fuera_de_juego_es_la_impresa(self):
        # ECL-027 P3 (CP-090): antes «no se resuelve» (0); ahora un Aliado fuera
        # del juego vale su Fuerza impresa.
        game = nueva()
        castillo(game, P0, 6)
        d = aliado_def()
        fuera = carta(game, d.numero, P1, Zone.CEMENTERIO)
        _aplicar_paso(game, paso_robar(
            {"tipo": "fuerza_carta", "carta": fuera.uid}), P0)
        self.assertEqual(cartas_en_mano(game), d.fuerza)
        self.assertFalse(evento(game, "robar_cantidad_no_resuelta"))

    def test_fuerza_de_carta_no_aliado_fuera_de_juego_no_se_resuelve(self):
        game = nueva()
        castillo(game, P0, 6)
        d = next(d for d in DB.by_type(CardType.ARMA))
        fuera = carta(game, d.numero, P1, Zone.CEMENTERIO)
        _aplicar_paso(game, paso_robar(
            {"tipo": "fuerza_carta", "carta": fuera.uid}), P0)
        self.assertEqual(cartas_en_mano(game), 0)
        self.assertTrue(evento(game, "robar_cantidad_no_resuelta"))

    def test_coste_de_la_fuente_en_juego(self):
        game = nueva()
        castillo(game, P0, 12)
        d = aliado_def(3)
        c = carta(game, d.numero, P0, Zone.LINEA_DEFENSA)
        _aplicar_paso(game, paso_robar(
            {"tipo": "coste_carta", "carta": "fuente"}), P0, fuente=c)
        self.assertEqual(cartas_en_mano(game), game.coste_en_juego(c))
        self.assertEqual(cartas_en_mano(game), 3)

    def test_carta_no_oro_convertida_en_oro_no_tiene_coste(self):
        game = nueva()
        castillo(game, P0, 12)
        c = carta(game, aliado_def(3).numero, P0, Zone.LINEA_DEFENSA)
        _aplicar_paso(game, {"v": "convertir", "params": {
            "carta": c.uid, "a": "oro", "sin_habilidad": True}}, P0)
        self.assertIs(game.state.tipo_efectivo(c), CardType.ORO)
        _aplicar_paso(game, paso_robar(
            {"tipo": "coste_carta", "carta": c.uid}), P0)
        self.assertEqual(cartas_en_mano(game), 0)

    def test_coste_de_carta_fuera_de_juego_es_el_impreso(self):
        game = nueva()
        castillo(game, P0, 12)
        c = carta(game, aliado_def(2).numero, P1, Zone.CEMENTERIO)
        _aplicar_paso(game, paso_robar(
            {"tipo": "coste_carta", "carta": c.uid}), P0)
        self.assertEqual(cartas_en_mano(game), 2)

    def test_formato_antiguo_coste_objetivo_sigue_igual(self):
        game = nueva()
        castillo(game, P0, 12)
        c = carta(game, aliado_def(3).numero, P1, Zone.LINEA_DEFENSA)
        _aplicar_paso(game, paso_robar({"tipo": "coste_objetivo"}), P0,
                      objetivo_uid=c.uid)
        self.assertEqual(cartas_en_mano(game), 3)


class ConteoDistintos(unittest.TestCase):
    def _poner(self, game, jugador, defs, zona):
        return [carta(game, d.numero, jugador, zona) for d in defs]

    def test_por_coste_cuenta_valores_distintos_en_juego(self):
        game = nueva()
        castillo(game, P0, 12)
        defs = [aliado_def(1), aliado_def(1), aliado_def(2), aliado_def(3)]
        # dos Aliados de coste 1 (misma definicion) cuentan como un valor
        self._poner(game, P0, defs, Zone.LINEA_DEFENSA)
        _aplicar_paso(game, paso_robar({
            "tipo": "conteo_distintos", "por": "coste", "filtro": "aliado"}), P0)
        self.assertEqual(cartas_en_mano(game), 3)

    def test_por_coste_ignora_los_oros_sin_coste(self):
        game = nueva()
        castillo(game, P0, 12)
        oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        self._poner(game, P0, [aliado_def(2), oro], Zone.LINEA_DEFENSA)
        _aplicar_paso(game, paso_robar({
            "tipo": "conteo_distintos", "por": "coste"}), P0)
        self.assertEqual(cartas_en_mano(game), 1)

    def test_por_tipo_en_el_destierro_propio(self):
        game = nueva()
        castillo(game, P0, 12)
        tipos = [CardType.ALIADO, CardType.ALIADO, CardType.ARMA,
                 CardType.TALISMAN]
        for t in tipos:
            d = next(x for x in DB.all() if x.tipo is t)
            carta(game, d.numero, P0, Zone.DESTIERRO)
        # el Destierro rival no cuenta con a=propio
        carta(game, next(x for x in DB.all() if x.tipo is CardType.TOTEM).numero,
              P1, Zone.DESTIERRO)
        _aplicar_paso(game, paso_robar({
            "tipo": "conteo_distintos", "por": "tipo", "zona": "destierro"}), P0)
        self.assertEqual(cartas_en_mano(game), 3)

    def test_alcance_ambos_y_formula_invalida(self):
        game = nueva()
        castillo(game, P0, 12)
        self._poner(game, P0, [aliado_def(1)], Zone.LINEA_DEFENSA)
        self._poner(game, P1, [aliado_def(2)], Zone.LINEA_DEFENSA)
        _aplicar_paso(game, paso_robar({
            "tipo": "conteo_distintos", "por": "coste", "a": "ambos"}), P0)
        self.assertEqual(cartas_en_mano(game), 2)
        _aplicar_paso(game, paso_robar({
            "tipo": "conteo_distintos", "por": "color"}), P0)
        self.assertEqual(cartas_en_mano(game), 2)
        self.assertTrue(evento(game, "robar_cantidad_no_resuelta"))


class ResultadoDePaso(unittest.TestCase):
    ABRIR = {"op": "registro_pasos", "accion": "abrir", "clave": "k"}
    CERRAR = {"op": "registro_pasos", "accion": "cerrar", "clave": "k"}

    def _fuente(self, game):
        return carta(game, aliado_def().numero, P0, Zone.LINEA_DEFENSA)

    def _correr(self, game, pasos, fuente):
        from myl.engine.efectos import _aplicar_lista

        return _aplicar_lista(game, pasos, P0, fuente=fuente)

    def test_tantas_como_cartas_que_botaste(self):
        game = nueva()
        castillo(game, P0, 12)
        castillo(game, P1, 12)
        f = self._fuente(game)
        self._correr(game, [
            self.ABRIR, {"v": "botar", "n": 3, "a": "rival"}, self.CERRAR,
            paso_robar({"tipo": "resultado_paso", "clave": "k"}),
        ], f)
        self.assertEqual(cartas_en_mano(game), 3)

    def test_tantas_como_cartas_que_descartaste(self):
        game = nueva()
        castillo(game, P0, 12)
        castillo(game, P1, 30)
        f = self._fuente(game)
        for d in (aliado_def(1), aliado_def(2)):
            carta(game, d.numero, P0, Zone.MANO)
        self._correr(game, [
            self.ABRIR, {"v": "descartar", "params": {"n": 2}}, self.CERRAR,
            {"v": "botar", "n": {"tipo": "resultado_paso", "clave": "k",
                                 "de_zona": "mano", "a_zona": "cementerio"},
             "a": "rival"},
        ], f)
        self.assertEqual(30 - len(game.state.jugadores[P1].castillo), 2)

    def test_robar_y_botar_se_registran_aunque_no_pasen_por_mover(self):
        # Las rutas que cambian de zona sin pasar por `mover` (robar, botar,
        # danar Castillo, agrupar) avisan igualmente al registro.
        game = nueva()
        castillo(game, P0, 12)
        f = self._fuente(game)
        self._correr(game, [
            self.ABRIR, paso_robar(3), self.CERRAR,
            {"v": "botar", "n": {"tipo": "resultado_paso", "clave": "k",
                                 "de_zona": "castillo", "a_zona": "mano"},
             "a": "propio"},
        ], f)
        self.assertEqual(cartas_en_mano(game), 3)
        self.assertEqual(len(game.state.jugadores[P0].cementerio), 3)

    def test_solo_cuenta_lo_ocurrido_entre_abrir_y_cerrar(self):
        game = nueva()
        castillo(game, P0, 12)
        castillo(game, P1, 12)
        f = self._fuente(game)
        self._correr(game, [
            {"v": "botar", "n": 2, "a": "rival"},       # antes: no cuenta
            self.ABRIR, {"v": "botar", "n": 3, "a": "rival"}, self.CERRAR,
            {"v": "botar", "n": 4, "a": "rival"},       # despues: no cuenta
            paso_robar({"tipo": "resultado_paso", "clave": "k"}),
        ], f)
        self.assertEqual(cartas_en_mano(game), 3)

    def test_filtro_y_zona_de_destino(self):
        game = nueva()
        top = castillo(game, P0, 12)
        f = self._fuente(game)
        self._correr(game, [
            self.ABRIR, {"v": "botar", "n": 6, "a": "propio"}, self.CERRAR,
        ], f)
        n_aliados = sum(1 for c in top[:6]
                        if DB.get(c.def_id).tipo is CardType.ALIADO)
        self.assertGreater(n_aliados, 0)
        castillo(game, P0, 12)
        game.state.jugadores[P0].mano.clear()
        self._correr(game, [
            paso_robar({"tipo": "resultado_paso", "clave": "k",
                        "a_zona": "cementerio", "filtro": "aliado"}),
        ], f)
        self.assertEqual(cartas_en_mano(game), n_aliados)
        # a una zona en la que no acabo nada: cero
        game.state.jugadores[P0].mano.clear()
        self._correr(game, [
            paso_robar({"tipo": "resultado_paso", "clave": "k",
                        "a_zona": "destierro"}),
        ], f)
        self.assertEqual(cartas_en_mano(game), 0)

    def test_medida_coste_suma_el_coste_impreso(self):
        game = nueva()
        top = castillo(game, P0, 12)
        f = self._fuente(game)
        self._correr(game, [
            self.ABRIR, {"v": "botar", "n": 4, "a": "propio"}, self.CERRAR,
        ], f)
        esperado = sum(DB.get(c.def_id).coste_oro or 0 for c in top[:4])
        self.assertGreater(esperado, 0)
        castillo(game, P1, 40)
        self._correr(game, [
            {"v": "botar", "n": {"tipo": "resultado_paso", "clave": "k",
                                 "medida": "coste"}, "a": "rival"},
        ], f)
        self.assertEqual(40 - len(game.state.jugadores[P1].castillo), esperado)

    def test_registro_inexistente_es_cero_y_no_inventa(self):
        game = nueva()
        castillo(game, P0, 12)
        f = self._fuente(game)
        self._correr(game, [
            paso_robar({"tipo": "resultado_paso", "clave": "nunca"}),
        ], f)
        self.assertEqual(cartas_en_mano(game), 0)
        self.assertTrue(evento(game, "robar_cantidad_no_resuelta"))

    def test_registros_de_fuentes_distintas_no_se_mezclan(self):
        game = nueva()
        castillo(game, P0, 12)
        castillo(game, P1, 12)
        f1, f2 = self._fuente(game), self._fuente(game)
        self._correr(game, [
            self.ABRIR, {"v": "botar", "n": 3, "a": "rival"}, self.CERRAR],
            f1)
        self._correr(game, [
            paso_robar({"tipo": "resultado_paso", "clave": "k"})], f2)
        self.assertEqual(cartas_en_mano(game), 0)

    def test_accion_invalida_da_error_sin_efecto(self):
        game = nueva()
        f = self._fuente(game)
        r = _aplicar_paso(game, {"op": "registro_pasos", "accion": "x",
                                 "clave": "k"}, P0, fuente=f)
        self.assertTrue(r["errores"])

    def test_sobrevive_a_la_eleccion_que_suspende_el_programa(self):
        # buscar 1 del Castillo abre una eleccion; el robar posterior mide el
        # movimiento resuelto despues de ella.
        game = nueva()
        castillo(game, P0, 12)
        objetivo = carta(game, aliado_def().numero, P0, Zone.CASTILLO)
        f = self._fuente(game)
        res = self._correr(game, [
            self.ABRIR,
            {"v": "buscar", "params": {"n": 1, "destino": "cementerio",
                                       "filtro": "aliado"}},
            self.CERRAR,
            paso_robar({"tipo": "resultado_paso", "clave": "k",
                        "a_zona": "cementerio", "filtro": "aliado"}),
        ], f)
        self.assertTrue(res["pendientes"])
        self.assertEqual(cartas_en_mano(game), 0)
        while game.elecciones:
            e = game.elecciones[0]
            if e.tipo.value == "opcion":
                game.aplicar(Action.elegir_opcion(e.opciones[0]))
            elif objetivo.uid in e.candidatos:
                game.aplicar(Action.elegir_cartas((objetivo.uid,)))
            else:
                game.aplicar(Action.elegir_cartas(
                    tuple(e.candidatos[:max(1, e.minimo)])))
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertEqual(cartas_en_mano(game), 1)


class HastaYRepartirDinamicos(unittest.TestCase):
    def test_hasta_con_maximo_calculado_pregunta_hasta_ese_maximo(self):
        game = nueva()
        castillo(game, P0, 12)
        for d in (aliado_def(1), aliado_def(2)):
            carta(game, d.numero, P0, Zone.LINEA_DEFENSA)
        res = _aplicar_paso(game, {
            "op": "hasta",
            "n": {"tipo": "conteo", "filtro": "aliado"},
            "v": "robar", "params": {}}, P0)
        self.assertTrue(res["pendientes"])
        self.assertEqual(game.elecciones[0].opciones, ("0", "1", "2"))
        game.aplicar(Action.elegir_opcion("2"))
        self.assertEqual(cartas_en_mano(game), 2)

    def test_hasta_con_maximo_cero_no_pregunta(self):
        game = nueva()
        castillo(game, P0, 12)
        res = _aplicar_paso(game, {
            "op": "hasta", "n": {"tipo": "conteo", "filtro": "aliado"},
            "v": "robar", "params": {}}, P0)
        self.assertFalse(res.get("pendientes"))
        self.assertFalse(game.elecciones)
        self.assertEqual(cartas_en_mano(game), 0)

    def test_repartir_acepta_una_formula_como_presupuesto(self):
        game = nueva()
        for _ in range(3):
            carta(game, aliado_def(1).numero, P1, Zone.CEMENTERIO)
        carta(game, aliado_def(1).numero, P0, Zone.LINEA_DEFENSA)
        carta(game, aliado_def(2).numero, P0, Zone.LINEA_DEFENSA)
        res = _aplicar_paso(game, {
            "op": "repartir", "n": {"tipo": "conteo", "filtro": "aliado"},
            "zonas": ["cementerio"],
            "verbos": [{"v": "barajar", "params": {"n": 1,
                                                   "objetivo": "cementerio"}},
                       {"v": "desterrar", "params": {"n": 1,
                                                     "zonas": ["cementerio"]}}],
        }, P0)
        self.assertFalse(res.get("errores"))
        self.assertTrue(res["pendientes"])
        self.assertIn("2", res["pendientes"][0].prompt)


class HastaEnBarajar(unittest.TestCase):
    """Hueco adoptado (plan F4 §5): «Baraja hasta N» pide la cantidad."""

    def _dos_cartas(self):
        game = nueva()
        a = carta(game, aliado_def(1).numero, P0, Zone.LINEA_DEFENSA)
        b = carta(game, aliado_def(2).numero, P1, Zone.LINEA_DEFENSA)
        return game, a, b

    def test_op_hasta_pregunta_la_cantidad_y_luego_las_cartas(self):
        game, a, b = self._dos_cartas()
        _aplicar_paso(game, {"op": "hasta", "n": 2, "v": "barajar",
                             "params": {"objetivo": "en_juego"}}, P0)
        self.assertEqual(game.elecciones[0].opciones, ("0", "1", "2"))
        game.aplicar(Action.elegir_opcion("1"))
        e = game.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 1))
        game.aplicar(Action.elegir_cartas((b.uid,)))
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_op_hasta_permite_elegir_cero(self):
        game, a, b = self._dos_cartas()
        _aplicar_paso(game, {"op": "hasta", "n": 2, "v": "barajar",
                             "params": {"objetivo": "en_juego"}}, P0)
        game.aplicar(Action.elegir_opcion("0"))
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)

    def test_parametro_hasta_abre_una_seleccion_de_cero_a_n(self):
        game, a, b = self._dos_cartas()
        _aplicar_paso(game, {"v": "barajar", "params": {
            "n": 2, "objetivo": "en_juego", "hasta": True}}, P0)
        e = game.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        game.aplicar(Action.elegir_cartas((a.uid,)))
        game.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)


class RefDelPasoA(unittest.TestCase):
    def _montar(self, seed, n, modo="solo_si_hay_respuesta"):
        game = preparar(seed, modo=modo)
        f = activadora(
            game, programa=[{"v": "botar", "params": {"n": n, "a": "rival"}}],
            objetivos=[O.ranura("o1", de="cualquiera")])
        return game, f

    def _cerrar_ventanas(self, game):
        while game.elecciones and game.elecciones[0].tipo.value == "respuesta":
            game.aplicar(Action.no_responder())

    def _activar(self, game, f, objetivo):
        game.aplicar(activar(game, f))
        game.aplicar(Action.elegir_cartas([objetivo.uid]))
        self._cerrar_ventanas(game)

    def test_el_oponente_bota_tantas_como_el_coste_del_objetivo(self):
        game, f = self._montar(
            98001, {"tipo": "coste_carta", "carta": {"ref": "o1"}})
        elegido = O.aliado(game, P1, 3)
        O.aliado(game, P1, 1)
        antes = len(game.state.jugadores[P1].castillo)
        self._activar(game, f, elegido)
        self.assertEqual(antes - len(game.state.jugadores[P1].castillo), 3)

    def test_fuerza_del_objetivo_con_vista_efectiva(self):
        game, f = self._montar(
            98002, {"tipo": "fuerza_carta", "carta": {"ref": "o1"}})
        elegido = O.aliado(game, P1, 2)
        elegido.fuerza_mod = 2
        esperado = game.fuerza_efectiva(elegido)
        antes = len(game.state.jugadores[P1].castillo)
        self._activar(game, f, elegido)
        self.assertEqual(antes - len(game.state.jugadores[P1].castillo),
                         esperado)

    def test_objetivo_que_deja_de_ser_valido_aporta_cero(self):
        game, f = self._montar(
            98003, {"tipo": "coste_carta", "carta": {"ref": "o1"}},
            modo="siempre")
        elegido = O.aliado(game, P1, 3)
        O.aliado(game, P1, 1)
        game.aplicar(activar(game, f))
        game.aplicar(Action.elegir_cartas([elegido.uid]))
        # El objetivo sale del juego antes del Paso E (CP-041: solo esa parte).
        game.state.mover(elegido, Zone.CEMENTERIO, razon="fixture")
        antes = len(game.state.jugadores[P1].castillo)
        self._cerrar_ventanas(game)
        self.assertEqual(len(game.state.jugadores[P1].castillo), antes)
        self.assertTrue(evento(game, "objetivo_no_vigente"))

    def test_ref_en_cantidad_cuenta_como_uso_de_la_ranura(self):
        # Una ranura solo usada por la cantidad es valida (no "sin uso").
        game, f = self._montar(
            98004, {"tipo": "coste_carta", "carta": {"ref": "o1"}})
        O.aliado(game, P1, 1)
        self.assertIsNotNone(activar(game, f))

    def test_ref_en_cantidad_con_formula_o_forma_invalida_se_rechaza(self):
        for n in (
            {"tipo": "conteo", "carta": {"ref": "o1"}},
            {"tipo": "coste_carta", "carta": {"ref": "o1"}, "x": 1},
            {"tipo": "coste_carta", "carta": {"ref": "zz"}},
        ):
            game = preparar(98005)
            programa = [{"v": "botar", "params": {"n": n, "a": "rival"}}]
            with self.assertRaises(GameError, msg=str(n)):
                game._ranuras_de_habilidad(
                    {"objetivos_declaracion": [O.ranura("o1")]}, programa)


if __name__ == "__main__":
    unittest.main()
