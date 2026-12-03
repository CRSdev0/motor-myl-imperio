"""ECL-017 (decidido por el usuario, F3_adopciones): disparadas nacidas durante
efectos y durante el pago de costes.

Q1: una disparada nacida durante un efecto (salida, descarte por efecto) se
declara al terminar el efecto completo más externo (todo el Paso E de la carta
o habilidad, con el cierre del Talismán), no al terminar el verbo. La nacida se
usa antes que las pendientes del bloque (CP-057).

Q2: las disparadas que nacen al pagar un coste (p. ej. Descartar) se declaran
en el paso C de esa habilidad o disparada, tras el pago completo y antes de su
Paso D y de su efecto; nunca en mitad del pago.

Fixtures inyectados en `game.habilidades` sobre definiciones reales sin
programa (no se toca el catálogo).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.triggers import Disparador  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, agregar_etb, buscar_jugar, declarar_resolucion, oros, poner,
)
from tests.test_cancelar import XANADU  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    correr, eventos, foto, preparar, no_responder, ventana,
)
from tests.test_salida_apnap import aliado_en_juego, salida  # noqa: E402

P0, P1 = 0, 1
MODOS = ("siempre", "solo_si_hay_respuesta")


def robar(n):
    return {"v": "robar", "params": {"n": n}}


def correr_vistas(game):
    """Como `correr`, pero devuelve los tipos de elección vistos."""
    vistos = []
    ids = set()
    guardia = 0
    while game.elecciones and guardia < 80:
        guardia += 1
        e = game.elecciones[0]
        if not vistos or vistos[-1] is not e.tipo:
            vistos.append(e.tipo)
        if e.tipo is TipoEleccion.RESPUESTA:
            no_responder(game)
        elif e.tipo is TipoEleccion.ORDEN:
            game.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        else:
            raise AssertionError(f"elección inesperada: {e.tipo}")
    return vistos


def tipos_log(game, *nombres):
    return [e.tipo for e in game.state.log.events if e.tipo in nombres]


def indice(game, tipo, desde=0):
    return next(i for i, e in enumerate(game.state.log.events)
                if i >= desde and e.tipo == tipo)


def robos(game):
    return [(e.jugador, e.datos["n"]) for e in eventos(game, "robar")]


def talisman(game, programa):
    t = poner(game, O.EXPULSAR, P0, Zone.MANO)
    declarar_resolucion(game, t, programa, objetivos_declaracion=[])
    oros(game, P0, int(O.EXPULSAR.coste_oro))
    return t


class Q1HastaElFinalDelEfecto(unittest.TestCase):
    def test_caso1_talisman_destruye_luego_roba_y_despues_la_salida(self):
        for modo in MODOS:
            g = preparar(99101, turno_de=P0, modo=modo)
            x = aliado_en_juego(g, P1, salida("fix:x", pasos=[robar(1)]))
            t = talisman(g, [
                {"v": "destruir", "params": {"carta": x.uid}}, robar(2)])
            g.aplicar(Action.jugar(t.uid))
            correr(g)
            # Primero el robo del Talismán (2), luego la salida de X (1).
            self.assertEqual(robos(g), [(P0, 2), (P1, 1)], modo)
            self.assertLess(indice(g, "talisman_resolucion_finalizada"),
                            indice(g, "salida_dispara"), modo)
            self.assertIs(t.zona, Zone.CEMENTERIO, modo)

    def test_caso2_dos_salidas_del_talisman_en_un_bloque_tras_su_cierre(self):
        for modo in MODOS:
            g = preparar(99102, turno_de=P0, modo=modo)
            x = aliado_en_juego(g, P1, salida("fix:x", pasos=[robar(1)]))
            y = aliado_en_juego(g, P1, salida("fix:y", pasos=[robar(2)]))
            t = talisman(g, [
                {"v": "destruir", "params": {"carta": x.uid}},
                {"v": "desterrar", "params": {"carta": y.uid, "a": "rival"}},
            ])
            g.aplicar(Action.jugar(t.uid))
            vistos = []
            ids = set()
            guardia = 0
            while g.elecciones and guardia < 40:
                guardia += 1
                if not vistos or vistos[-1] is not g.elecciones[0].tipo:
                    vistos.append(g.elecciones[0].tipo)
                if g.elecciones[0].tipo is TipoEleccion.ORDEN:
                    # La ORDEN llega con el Talismán ya en el Cementerio.
                    self.assertTrue(eventos(g, "talisman_resolucion_finalizada"),
                                    modo)
                    self.assertIs(t.zona, Zone.CEMENTERIO, modo)
                correr_vistas_un_paso(g)
            self.assertEqual(vistos.count(TipoEleccion.ORDEN), 1, modo)
            self.assertEqual(len(eventos(g, "salida_dispara")), 2, modo)
            self.assertLess(indice(g, "talisman_resolucion_finalizada"),
                            indice(g, "salida_dispara"), modo)

    def test_caso3_a_termina_entero_luego_la_nacida_y_luego_b(self):
        for modo in MODOS:
            g = preparar(99103, turno_de=P0, modo=modo)
            z = aliado_en_juego(g, P1, salida("fix:z", pasos=[robar(1)]))
            destruir_z = {"v": "destruir",
                          "params": {"n": 1, "a": "rival", "carta": z.uid}}
            a = aliado_en_juego(g, P0, salida(
                "fix:a", pasos=[destruir_z, robar(3)]))
            b = aliado_en_juego(g, P1, salida("fix:b", pasos=[robar(2)]))
            g.destruir_varias([a, b])
            correr(g)
            # A entero (3), luego Z (1), luego B (2).
            self.assertEqual([n for _j, n in robos(g)], [3, 1, 2], modo)
            self.assertIs(z.zona, Zone.CEMENTERIO, modo)

    def test_caso4_etb_de_la_jugada_anidada_tras_el_ultimo_paso(self):
        for modo in MODOS:
            g = preparar(99104, turno_de=P0, modo=modo)
            aliado = O.aliado(g, P0, zona=Zone.CASTILLO)
            agregar_etb(g, aliado, [robar(1)])
            t = talisman(g, [])
            declarar_resolucion(g, t, [
                {"v": "buscar", "params": {
                    "n": 1, "origen": "castillo_propio", "destino": "jugar",
                    "seleccion": [aliado.uid], "jugador_juega": P0,
                    "autorizar_jugar_desde_origen": True,
                    "sin_pagar_coste_impreso": True}},
                robar(3)], objetivos_declaracion=[])
            g.aplicar(Action.jugar(t.uid))
            correr(g)
            self.assertEqual([n for _j, n in robos(g)], [3, 1], modo)

    def test_la_salida_de_un_verbo_suelto_sigue_siendo_inmediata(self):
        # Sin efecto contenedor (llamada directa), no hay nada que esperar.
        g = preparar(99105, turno_de=P0)
        x = aliado_en_juego(g, P1, salida("fix:x", pasos=[robar(1)]))
        g.destruir_varias([x])
        correr(g)
        self.assertEqual(robos(g), [(P1, 1)])

    def test_cp057_se_emite_una_vez_con_el_alcance_de_contenedor(self):
        for modo in MODOS:
            g = preparar(99106, turno_de=P0, modo=modo)
            z = aliado_en_juego(g, P1, salida("fix:z", pasos=[robar(1)]))
            a = aliado_en_juego(g, P0, salida("fix:a", pasos=[
                {"v": "destruir", "params": {"carta": z.uid, "a": "rival"}},
                robar(3)]))
            g.destruir_varias([a])
            correr(g)
            avisos = [e for e in g.state.log.events
                      if e.tipo == "criterio_provisional_aplicado"
                      and "CP-057" in str(e.datos)]
            self.assertEqual(len(avisos), 1, modo)

    def test_las_consultas_siguen_puras_con_salidas_diferidas(self):
        g = preparar(99107, turno_de=P0)
        x = aliado_en_juego(g, P1, salida("fix:x", pasos=[robar(1)]))
        y = aliado_en_juego(g, P1, salida("fix:y", pasos=[robar(2)]))
        t = talisman(g, [
            {"v": "destruir", "params": {"carta": x.uid}},
            {"v": "destruir", "params": {"carta": y.uid}}, robar(1)])
        g.aplicar(Action.jugar(t.uid))
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)


def correr_vistas_un_paso(game):
    """Resuelve UNA elección pendiente y devuelve su tipo."""
    e = game.elecciones[0]
    tipo = e.tipo
    if tipo is TipoEleccion.RESPUESTA:
        no_responder(game)
    elif tipo is TipoEleccion.ORDEN:
        game.aplicar(Action.elegir_orden(
            next(u for u in e.candidatos if u not in e.eleccion_uids)))
    else:
        raise AssertionError(f"elección inesperada: {tipo}")
    return [tipo]


# ----------------------------------------------------------------------
# Q2: las disparadas nacidas del pago se declaran en el paso C
# ----------------------------------------------------------------------
def observadora(game, dueno, clave, programa, zona=Zone.LINEA_DEFENSA):
    carta = O.aliado(game, dueno, zona=zona)
    game.registro.registrar(carta.uid, Disparador(
        evento="descarte", clave=clave, verbos=[],
        params={"programa": programa}))
    return carta


def activada_con_descarte(game, n=1, programa=None):
    f = poner(game, XANADU, P0, Zone.LINEA_APOYO)
    game.habilidades[XANADU.id] = {"activadas": [{
        "clave": "fix:paga", "una_vez_por_turno": True,
        "momentos": ["vigilia_propia"],
        "coste": {"tipo": "accion", "accion": "descartar", "n": n},
        "programa": list(programa or [robar(1)]),
    }]}
    return f


def cp058(game):
    return [e for e in game.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-058" in str(e.datos)]


def mano_para_pagar(game, n):
    return [poner(game, O.def_limpia(game, CardType.ALIADO), P0, Zone.MANO)
            for _ in range(n)]


class Q2PasoCTrasElPago(unittest.TestCase):
    def test_caso5_la_observadora_se_declara_tras_el_pago_completo(self):
        for modo in MODOS:
            g = preparar(99201, turno_de=P0, modo=modo)
            f = activada_con_descarte(g)
            (carta,) = mano_para_pagar(g, 1)
            observadora(g, P1, "fix:obs", [robar(2)])
            g.aplicar(Action.habilidad(f.uid, seleccion=[carta.uid]))
            correr(g)
            # Ningún evento de la observadora queda entre los del pago.
            self.assertLess(indice(g, "habilidad_activada"),
                            indice(g, "descarte_dispara"), modo)
            self.assertLess(indice(g, "coste_accion"),
                            indice(g, "habilidad_activada"), modo)
            # La observadora se usa antes del efecto de la habilidad.
            self.assertEqual([n for _j, n in robos(g)], [2, 1], modo)

    def test_caso6_ambos_jugadores_apnap_y_luego_el_paso_d_de_la_habilidad(self):
        for modo in MODOS:
            g = preparar(99202, turno_de=P0, modo=modo)
            f = activada_con_descarte(g)
            (carta,) = mano_para_pagar(g, 1)
            observadora(g, P1, "fix:rival", [robar(2)])
            observadora(g, P0, "fix:propia", [robar(3)])
            g.aplicar(Action.habilidad(f.uid, seleccion=[carta.uid]))
            correr(g)
            dispara = [e.jugador for e in eventos(g, "descarte_dispara")]
            self.assertEqual(dispara, [P0, P1], modo)       # APNAP
            self.assertLess(indice(g, "habilidad_activada"),
                            indice(g, "descarte_dispara"), modo)
            self.assertEqual([n for _j, n in robos(g)], [3, 2, 1], modo)

    def test_caso7_descarte_de_dos_una_sola_orden_tras_el_pago(self):
        for modo in MODOS:
            g = preparar(99203, turno_de=P0, modo=modo)
            f = activada_con_descarte(g, n=2)
            c1, c2 = mano_para_pagar(g, 2)
            observadora(g, P0, "fix:o1", [robar(2)])
            observadora(g, P0, "fix:o2", [robar(3)])
            g.aplicar(Action.habilidad(f.uid, seleccion=[c1.uid, c2.uid]))
            # La ORDEN llega con el pago completo y la habilidad ya activada.
            e = next((q for q in g.elecciones
                      if q.tipo is TipoEleccion.ORDEN), None)
            self.assertIsNotNone(e, modo)
            self.assertTrue(eventos(g, "habilidad_activada"), modo)
            self.assertEqual(c1.zona, Zone.CEMENTERIO, modo)
            self.assertEqual(c2.zona, Zone.CEMENTERIO, modo)
            # El efecto de la habilidad (robar 1) aún no se ha usado.
            self.assertEqual(robos(g), [], modo)
            vistos = correr_vistas(g)
            self.assertEqual(vistos.count(TipoEleccion.ORDEN), 1, modo)
            self.assertEqual(len(eventos(g, "descarte_dispara")), 2, modo)
            self.assertEqual([n for _j, n in robos(g)][-1], 1, modo)

    def test_el_coste_de_una_disparada_dispara_en_su_paso_c(self):
        from tests.test_paso_d_disparadas import (
            aliado_etb, descartable, etb_con_coste, jugar_aliado)
        for modo in MODOS:
            g = preparar(99204, turno_de=P0, modo=modo)
            observadora(g, P1, "fix:obs", [robar(5)])
            a = aliado_etb(g, P0, etb_con_coste("fix:a", [robar(1)]))
            descartable(g, P0)
            jugar_aliado(g, a)
            correr(g)
            self.assertLess(indice(g, "coste_accion"),
                            indice(g, "descarte_dispara"), modo)
            # El descarte pagado por la disparada no queda en mitad del pago:
            # la observadora se usa antes que el efecto de la disparada.
            self.assertEqual([n for _j, n in robos(g)], [5, 1], modo)

    def test_cp058_una_vez_por_aplicacion_efectiva(self):
        for modo in MODOS:
            g = preparar(99208, turno_de=P0, modo=modo)
            f = activada_con_descarte(g, n=2)
            c1, c2 = mano_para_pagar(g, 2)
            observadora(g, P1, "fix:o1", [robar(2)])
            observadora(g, P0, "fix:o2", [robar(3)])
            g.aplicar(Action.habilidad(f.uid, seleccion=[c1.uid, c2.uid]))
            correr(g)
            self.assertEqual(len(cp058(g)), 1, modo)

    def test_sin_observadoras_o_sin_pago_no_hay_cp058(self):
        g = preparar(99209, turno_de=P0)
        f = activada_con_descarte(g)
        (carta,) = mano_para_pagar(g, 1)
        g.aplicar(Action.habilidad(f.uid, seleccion=[carta.uid]))
        correr(g)
        self.assertEqual(cp058(g), [])
        # Descartar como efecto (no como coste) tampoco lo emite.
        g = preparar(99210, turno_de=P0)
        observadora(g, P1, "fix:obs", [robar(2)])
        mano_para_pagar(g, 1)
        from myl.engine.efectos import descartar
        descartar(g, P0, n=1)
        correr(g)
        self.assertEqual(cp058(g), [])

    def test_las_consultas_no_emiten_cp058(self):
        g = preparar(99211, turno_de=P0)
        activada_con_descarte(g)
        mano_para_pagar(g, 1)
        observadora(g, P1, "fix:obs", [robar(2)])
        for _ in range(3):
            for j in (P0, P1):
                g.acciones_legales(j)
        self.assertEqual(cp058(g), [])

    def test_el_descarte_de_un_efecto_no_cambia_de_momento(self):
        # Descartar como EFECTO (no como coste) sigue despachando al terminar
        # el efecto; Q2 solo concierne al pago.
        g = preparar(99205, turno_de=P0)
        observadora(g, P1, "fix:obs", [robar(2)])
        mano_para_pagar(g, 1)
        from myl.engine.efectos import descartar
        descartar(g, P0, n=1)
        correr(g)
        self.assertEqual(len(eventos(g, "descarte_dispara")), 1)

    def test_pago_rechazado_no_deja_nada_diferido(self):
        g = preparar(99206, turno_de=P0)
        f = activada_con_descarte(g)
        observadora(g, P1, "fix:obs", [robar(2)])
        # Sin cartas en la Mano: el coste es impagable, nada cambia.
        antes = foto(g)
        with self.assertRaises(Exception):
            g.aplicar(Action.habilidad(f.uid, seleccion=[999]))
        self.assertEqual(foto(g), antes)
        self.assertIsNone(g._diferidas_pago)

    def test_consultas_puras_con_el_paso_c_pendiente(self):
        g = preparar(99207, turno_de=P0)
        f = activada_con_descarte(g, n=2)
        c1, c2 = mano_para_pagar(g, 2)
        observadora(g, P0, "fix:o1", [robar(2)])
        observadora(g, P0, "fix:o2", [robar(3)])
        g.aplicar(Action.habilidad(f.uid, seleccion=[c1.uid, c2.uid]))
        self.assertTrue(g.elecciones)
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)


class Q1DescarteDeUnaDisparada(unittest.TestCase):
    def test_caso9_la_observadora_de_descarte_va_antes_de_las_pendientes(self):
        """Remiel ataca: su disparada hace descartar al oponente; la observadora
        de descarte nacida se declara al terminar el efecto entero de Remiel y
        antes que la otra disparada de ataque pendiente."""
        for modo in MODOS:
            g = preparar(99401, turno_de=P0, modo=modo)
            remiel = O.aliado(g, P0)
            otro = O.aliado(g, P0)
            for a in (remiel, otro):
                g.state.mover(a, Zone.LINEA_ATAQUE, razon="atacante",
                              controlador=P0)
            g.registro.registrar(remiel.uid, Disparador(
                evento="ataque", clave="fix:remiel", verbos=[],
                params={"programa": [
                    {"v": "descartar", "params": {"n": 1, "a": "oponente"}},
                    robar(4)]}))
            g.registro.registrar(otro.uid, Disparador(
                evento="ataque", clave="fix:otro", verbos=[],
                params={"programa": [robar(5)]}))
            observadora(g, P1, "fix:obs", [robar(7)])
            poner(g, O.def_limpia(g, CardType.ALIADO), P1, Zone.MANO)
            while len(g.state.jugadores[P1].mano) > 1:
                g.state.jugadores[P1].mano.pop()
            g.atacantes.extend((remiel.uid, otro.uid))
            g.disparar_ataques_lote([remiel, otro])
            guardia = 0
            while g.elecciones and guardia < 40:
                guardia += 1
                e = g.elecciones[0]
                if e.tipo is TipoEleccion.ORDEN:
                    claves = {u: t for u, t in {
                        **e.candidatos_etiquetas, **e.orden_etiquetas}.items()}
                    token = next((u for u, t in claves.items()
                                  if "remiel" in t and u not in e.eleccion_uids),
                                 None)
                    if token is None:
                        token = next(u for u in e.candidatos
                                     if u not in e.eleccion_uids)
                    g.aplicar(Action.elegir_orden(token))
                elif e.tipo is TipoEleccion.RESPUESTA:
                    no_responder(g)
                else:
                    g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.n])))
            self.assertEqual([n for _j, n in robos(g)][-3:], [4, 7, 5], modo)


class Q3DosDisparadasDeUnaCarta(unittest.TestCase):
    def test_caso8_dos_habilidades_de_ataque_forman_bloque_con_orden(self):
        for modo in MODOS:
            g = preparar(99301, turno_de=P0, modo=modo)
            a = O.aliado(g, P0)
            g.state.mover(a, Zone.LINEA_ATAQUE, razon="atacante",
                          controlador=P0)
            for clave, n in (("fix:a1", 1), ("fix:a2", 2)):
                g.registro.registrar(a.uid, Disparador(
                    evento="ataque", clave=clave, verbos=[],
                    params={"programa": [robar(n)]}))
            g.atacantes.append(a.uid)
            g.disparar_ataques_lote([a])
            vistos = correr_vistas(g)
            self.assertIn(TipoEleccion.ORDEN, vistos, modo)
            self.assertEqual(len(eventos(g, "robar")), 2, modo)


if __name__ == "__main__":
    unittest.main()
