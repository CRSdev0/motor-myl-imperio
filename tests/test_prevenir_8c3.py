"""F3 etapa 8C-3: huecos de cobertura de prevenir sobre reglas YA adoptadas (motor).

* Coste Barajar «de tu mano o que controles» (`Coste.o_en_juego`, #245):
  invariantes de AGENTS.md §2 (consulta pura = pago, validar antes de cobrar,
  UIDs `int` estrictos, sin duplicados, sin azar, cartas `jugandose` fuera).
* Subir con objetivo del Paso A (`{"v": "subir", "params": {"carta": {"ref"}}}`),
  con prevención de `afectar_carta` y `salir_del_juego` (CP-079/CP-041).
* Predicción de disparadas con `modos_declaracion` (ECL-019b, #032): el modo y
  sus objetivos se fijan en el Paso A, así que `acciones_previstas` los prevé.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, Zone, colocar, eventos,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, arma, foto, montar, quitar_oro_de_prueba,
)
from myl.engine import GameError  # noqa: E402
from myl.engine.costes import (  # noqa: E402
    Coste, CosteNoPagable, pagar_accion, puede_pagar_accion,
    validar_pago_accion, candidatas_de_coste, _coste_accion_declarado,
)
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    atacante, cerrar, lanzar, oro_real, prevenidas,
)
from tests.test_prevenir_8c2 import (  # noqa: E402
    ofrecida, prevenidor, talisman_fixture,
)

P0, P1 = 0, 1


def coste_arma(**kw):
    base = dict(accion="barajar", n=1, filtro="arma", o_en_juego=True)
    base.update(kw)
    return Coste(**base)


# ======================================================================
# Coste Barajar «de tu mano o que controles»
# ======================================================================
class CosteBarajarEnJuego(unittest.TestCase):
    def _g(self, seed=3):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        self.w_mano = arma(g, P1, 1, Zone.MANO)
        self.w_juego = arma(g, P1, 1, Zone.LINEA_APOYO)
        self.w_ajena = arma(g, P0, 1, Zone.LINEA_APOYO)
        self.w_cem = arma(g, P1, 1, Zone.CEMENTERIO)
        self.al = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g

    def test_sin_o_en_juego_solo_la_mano(self):
        g = self._g()
        c = coste_arma(o_en_juego=False)
        self.assertEqual([x.uid for x in candidatas_de_coste(g, P1, c)],
                         [self.w_mano.uid])

    def test_candidatas_mano_y_en_juego_propias_con_filtro(self):
        g = self._g()
        uids = {x.uid for x in candidatas_de_coste(g, P1, coste_arma())}
        self.assertEqual(uids, {self.w_mano.uid, self.w_juego.uid})

    def test_solo_un_arma_en_juego_basta(self):
        g = self._g()
        p = g.state.jugadores[P1]
        p.mano.remove(self.w_mano)
        p.cementerio.append(self.w_mano)
        self.w_mano.zona = Zone.CEMENTERIO
        ok, motivo = puede_pagar_accion(g, P1, coste_arma())
        self.assertTrue(ok, motivo)
        pagar_accion(g, P1, coste_arma())            # una sola candidata
        self.assertIs(self.w_juego.zona, Zone.CASTILLO)

    def test_consulta_pura_con_dos_alternativas(self):
        g = self._g()
        antes = foto(g)
        ok, _ = puede_pagar_accion(g, P1, coste_arma())
        self.assertTrue(ok)
        candidatas_de_coste(g, P1, coste_arma())
        self.assertEqual(foto(g), antes)

    def test_pago_sin_seleccion_con_alternativas_se_rechaza_sin_mutar(self):
        g = self._g()
        g.state.oro_de_prueba(P1)
        antes = foto(g)
        oro = g.state.jugadores[P1].n_oro_total("")
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, P1, coste_arma(oro=1))
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), oro)
        self.assertEqual(foto(g), antes)

    def test_pago_con_seleccion_de_la_mesa(self):
        g = self._g()
        pagar_accion(g, P1, coste_arma(seleccion=(self.w_juego.uid,)))
        self.assertIs(self.w_juego.zona, Zone.CASTILLO)
        self.assertEqual(self.w_juego.owner, P1)
        self.assertIs(self.w_mano.zona, Zone.MANO)
        self.assertNotIn(self.w_juego, g.state.jugadores[P1].linea_apoyo)

    def test_pago_con_seleccion_de_la_mano(self):
        g = self._g()
        pagar_accion(g, P1, coste_arma(seleccion=(self.w_mano.uid,)))
        self.assertIs(self.w_mano.zona, Zone.CASTILLO)
        self.assertIs(self.w_juego.zona, Zone.LINEA_APOYO)

    def test_seleccion_invalida_rechaza_antes_de_cobrar(self):
        g = self._g()
        g.state.oro_de_prueba(P1)
        malas = [(self.w_ajena.uid,), (self.w_cem.uid,), (self.al.uid,),
                 (True,), (float(self.w_juego.uid),), (str(self.w_juego.uid),),
                 (self.w_juego.uid, self.w_juego.uid), (), (9999,),
                 (self.w_juego.uid, self.w_mano.uid)]
        for sel in malas:
            antes = foto(g)
            oro = g.state.jugadores[P1].n_oro_total("")
            with self.assertRaises(CosteNoPagable, msg=repr(sel)):
                pagar_accion(g, P1, coste_arma(oro=1, seleccion=sel))
            self.assertEqual(foto(g), antes, msg=repr(sel))
            self.assertEqual(g.state.jugadores[P1].n_oro_total(""), oro)

    def test_dos_cartas_mano_y_mesa_sin_duplicados(self):
        g = self._g()
        c = coste_arma(n=2, seleccion=(self.w_mano.uid, self.w_juego.uid))
        usadas = validar_pago_accion(g, P1, c)
        self.assertCountEqual([x.uid for x in usadas],
                              [self.w_mano.uid, self.w_juego.uid])
        pagar_accion(g, P1, c)
        self.assertIs(self.w_mano.zona, Zone.CASTILLO)
        self.assertIs(self.w_juego.zona, Zone.CASTILLO)

    def test_insuficientes_no_es_pagable(self):
        g = self._g()
        ok, _ = puede_pagar_accion(g, P1, coste_arma(n=3))
        self.assertFalse(ok)

    def test_carta_jugandose_no_es_recurso(self):
        g = self._g()
        self.w_juego.jugandose = True
        uids = {x.uid for x in candidatas_de_coste(g, P1, coste_arma())}
        self.assertEqual(uids, {self.w_mano.uid})
        antes = foto(g)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, P1, coste_arma(seleccion=(self.w_juego.uid,)))
        self.assertEqual(foto(g), antes)

    def test_no_usa_azar(self):
        g = self._g()
        estado = g.rng.getstate()
        puede_pagar_accion(g, P1, coste_arma())
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, P1, coste_arma())
        self.assertEqual(g.rng.getstate(), estado)

    def test_n_cero_con_seleccion_se_rechaza(self):
        g = self._g()
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, P1, coste_arma(n=0, seleccion=(self.w_juego.uid,)))

    def test_arma_equipada_se_desanexa_y_baraja_el_castillo(self):
        g = self._g()
        self.al.armas.append(self.w_juego.uid)
        n = len(g.state.jugadores[P1].castillo)
        pagar_accion(g, P1, coste_arma(seleccion=(self.w_juego.uid,)))
        self.assertNotIn(self.w_juego.uid, self.al.armas)
        self.assertEqual(len(g.state.jugadores[P1].castillo), n + 1)
        self.assertIs(self.al.zona, Zone.LINEA_DEFENSA)

    def test_declaracion_de_datos(self):
        c = _coste_accion_declarado({"tipo": "accion", "accion": "barajar",
                                     "n": 1, "filtro": "arma",
                                     "o_en_juego": True})
        self.assertTrue(c.o_en_juego)
        self.assertFalse(_coste_accion_declarado(
            {"tipo": "accion", "accion": "barajar", "filtro": "arma"}
        ).o_en_juego)

    def test_declaracion_invalida(self):
        for malo in (
                {"o_en_juego": 1}, {"o_en_juego": "si"},
                {"accion": "descartar", "o_en_juego": True},
                {"accion": "destruir", "o_en_juego": True},
                {"fuente": True, "o_en_juego": True},
                {"zona": "Cementerio", "o_en_juego": True}):
            d = {"tipo": "accion", "accion": "barajar", "filtro": "arma"}
            d.update(malo)
            with self.assertRaises(CosteNoPagable, msg=repr(malo)):
                _coste_accion_declarado(d)


# ======================================================================
# Subir con objetivo del Paso A (`carta: {"ref": clave}`)
# ======================================================================
from tests import test_prevenir_evento as PE  # noqa: E402
from tests import test_cartas_A2 as A2  # noqa: E402


def elegir_si_pide(g, carta):
    if g.elecciones and g.elecciones[0].tipo.value == "cartas":
        g.aplicar(Action.elegir_cartas((carta.uid,)))


def marco_actual(g):
    return g._marco_ambito_actual()


class SubirConObjetivo(unittest.TestCase):
    def _g(self, seed=21, modo="siempre"):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        g.modo_ventana_respuesta = modo
        self.a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g

    def test_sube_la_carta_elegida_a_la_mano_de_su_dueno(self):
        g = self._g(modo="solo_si_hay_respuesta")
        x = atacante(g, verbo="subir")
        lanzar(g, x, self.a)
        cerrar(g)
        self.assertIs(self.a.zona, Zone.MANO)
        self.assertIn(self.a, g.state.jugadores[P1].mano)

    def test_la_ranura_puede_incluir_el_cementerio(self):
        g = self._g(modo="solo_si_hay_respuesta")
        cem = aliado(g, P1, 2, Zone.CEMENTERIO)
        x = atacante(g, verbo="subir", ranuras=[O.ranura(
            zonas=["en_juego", "cementerio"], filtro="aliado")])
        lanzar(g, x, cem)
        cerrar(g)
        self.assertIs(cem.zona, Zone.MANO)

    def test_la_ranura_no_admite_destierro_ni_castillo(self):
        for zona in ("destierro", "castillo", "mano"):
            g = self._g()
            x = atacante(g, verbo="subir", ranuras=[O.ranura(zonas=[zona])])
            with self.assertRaises(GameError, msg=zona):
                g.aplicar(Action.jugar(x.uid))

    def test_solo_el_ref_como_parametro(self):
        g = self._g()
        x = atacante(g, verbo="subir", programa=[
            {"v": "subir", "params": {"carta": O.ref(), "n": 2}}])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(x.uid))

    def test_acciones_previstas_afectar_y_salir_del_juego(self):
        g = self._g()
        x = atacante(g, verbo="subir")
        pv = prevenidor(g, P1)
        lanzar(g, x, self.a)
        previstas = g.acciones_previstas(marco_actual(g))
        self.assertEqual([p["evento"] for p in previstas],
                         ["afectar_carta", "salir_del_juego"])
        for p in previstas:
            self.assertEqual(p["verbo"], "subir")
            self.assertEqual([c.uid for c in p["objetos"]], [self.a.uid])
        self.assertTrue(ofrecida(g, pv))

    def test_acciones_previstas_es_pura(self):
        g = self._g()
        x = atacante(g, verbo="subir")
        lanzar(g, x, self.a)
        m = marco_actual(g)
        antes = foto(g)
        g.acciones_previstas(m)
        self.assertEqual(foto(g), antes)

    def test_una_carta_del_cementerio_no_se_prevee(self):
        g = self._g()
        cem = aliado(g, P1, 2, Zone.CEMENTERIO)
        x = atacante(g, verbo="subir", ranuras=[O.ranura(
            zonas=["cementerio"], filtro="aliado")])
        pv = prevenidor(g, P1)
        lanzar(g, x, cem)
        self.assertEqual(g.acciones_previstas(marco_actual(g)), [])
        self.assertFalse(ofrecida(g, pv))

    def test_prevenir_afectar_carta_evita_la_subida(self):
        g = self._g()
        x = atacante(g, verbo="subir")
        pv = prevenidor(g, P1)
        lanzar(g, x, self.a)
        g.aplicar(Action.jugar(pv.uid))
        elegir_si_pide(g, self.a)
        cerrar(g)
        self.assertIs(self.a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(prevenidas(g), [self.a.uid])
        self.assertEqual(eventos(g, "accion_prevenida")[0].datos["evento"],
                         "afectar_carta")

    def test_sin_prevencion_la_subida_ocurre_aunque_haya_ventana(self):
        g = self._g()
        x = atacante(g, verbo="subir")
        lanzar(g, x, self.a)
        cerrar(g)
        self.assertIs(self.a.zona, Zone.MANO)

    def test_prevenir_salir_del_juego_protege_a_un_jinete(self):
        g = PE.partida(98601, "siempre")
        j = PE.jinete(g, P1)
        x = atacante(g, verbo="subir", ranuras=[O.ranura(filtro="jinete")])
        p = PE.prevenir_dano(g, P1, evento="salir_del_juego", filtro="jinete")
        lanzar(g, x, j)
        self.assertTrue(ofrecida(g, p))
        g.aplicar(Action.jugar(p.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((j.uid,)))
        cerrar(g)
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)
        self.assertEqual([e.datos["evento"]
                          for e in eventos(g, "accion_prevenida")],
                         ["salir_del_juego"])

    def test_salir_del_juego_no_se_ofrece_contra_subir_a_un_no_jinete(self):
        g = PE.partida(98602, "siempre")
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = atacante(g, verbo="subir")
        p = PE.prevenir_dano(g, P1, evento="salir_del_juego", filtro="jinete")
        lanzar(g, x, a)
        self.assertFalse(ofrecida(g, p))

    def test_objetivo_no_vigente_en_e_se_omite_sin_sustituir(self):
        """CP-041: si entre A y E el objetivo cambia de zona, esa parte no se
        aplica y no se elige otro."""
        g = self._g()
        otro = aliado(g, P1, 1, Zone.LINEA_ATAQUE)
        x = atacante(g, verbo="subir")
        lanzar(g, x, self.a)
        g.state.mover(self.a, Zone.CEMENTERIO)
        cerrar(g)
        self.assertIs(self.a.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.LINEA_ATAQUE)
        self.assertTrue(eventos(g, "objetivo_no_vigente"))

    def test_inmune_a_subir_se_omite_en_e(self):
        """Una carta que ya no puede salir del juego se omite en E (CP-041)."""
        g = self._g()
        x = atacante(g, verbo="subir")
        lanzar(g, x, self.a)
        g.state.puede_salir_del_juego = lambda inst: inst is not self.a
        cerrar(g)
        self.assertIs(self.a.zona, Zone.LINEA_DEFENSA)

    def test_una_activada_puede_referenciar_subir(self):
        g = self._g()
        fuente = {"objetivos_declaracion": [O.ranura()]}
        programa = [{"v": "subir", "params": {"carta": {"ref": "o1"}}}]
        ranuras = g._ranuras_de_habilidad(fuente, programa)
        self.assertEqual([r["clave"] for r in ranuras], ["o1"])


# ======================================================================
# Predicción de disparadas con `modos_declaracion` (#032 Cain)
# ======================================================================
class PrediccionDeModos(unittest.TestCase):
    def _jugar_cain(self, seed, modo_ventana="siempre"):
        g = A2.montar(seed)
        g.modo_ventana_respuesta = modo_ventana
        A2.relleno(g, P0, Zone.CASTILLO, 5)
        self.chica = A2.con_coste(g, P1, Zone.LINEA_DEFENSA, 2)
        self.propia = A2.con_coste(g, P0, Zone.LINEA_APOYO, 2)
        self.pv = prevenidor(g, P1)
        cain = colocar(g, P0, 32, Zone.MANO)
        A2.jugar(g, cain)
        # La jugada de Cain no tiene efecto que prevenir: sin ventana.
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        return g, cain

    def test_modo_barajar_prevee_la_carta_elegida_y_ofrece_la_prevencion(self):
        g, cain = self._jugar_cain(31)
        self.assertEqual(g.elecciones[0].parametro, "modo")
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas((self.chica.uid,)))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        previstas = g.acciones_previstas(marco_actual(g))
        self.assertEqual([p["evento"] for p in previstas],
                         ["afectar_carta", "salir_del_juego"])
        self.assertEqual([c.uid for c in previstas[0]["objetos"]],
                         [self.chica.uid])
        self.assertTrue(ofrecida(g, self.pv))

    def test_la_prevencion_protege_a_la_carta_del_modo(self):
        g, cain = self._jugar_cain(32)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas((self.chica.uid,)))
        g.aplicar(Action.jugar(self.pv.uid))
        elegir_si_pide(g, self.chica)
        cerrar(g)
        self.assertIs(self.chica.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(prevenidas(g), [self.chica.uid])

    def test_sin_prevencion_la_carta_del_modo_se_baraja(self):
        g, cain = self._jugar_cain(33)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas((self.chica.uid,)))
        cerrar(g)
        self.assertIs(self.chica.zona, Zone.CASTILLO)

    def test_modo_robar_no_prevee_acciones_sobre_cartas(self):
        g, cain = self._jugar_cain(34)
        g.aplicar(Action.elegir_opcion("robar_dos"))
        if g.elecciones:
            self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
            self.assertEqual(g.acciones_previstas(marco_actual(g)), [])
            self.assertFalse(ofrecida(g, self.pv))

    def test_hasta_una_sin_elegir_ninguna_no_prevee_nada(self):
        g, cain = self._jugar_cain(35)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas(()))
        if g.elecciones:
            self.assertEqual(g.acciones_previstas(marco_actual(g)), [])
            self.assertFalse(ofrecida(g, self.pv))

    def test_la_carta_propia_elegida_no_se_puede_proteger_por_el_oponente(self):
        g, cain = self._jugar_cain(36)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas((self.propia.uid,)))
        # El prevenidor de P1 solo protege cartas de P1 (`de: propio`).
        self.assertFalse(ofrecida(g, self.pv))

    def test_prediccion_pura(self):
        g, cain = self._jugar_cain(37)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas((self.chica.uid,)))
        m = marco_actual(g)
        antes = foto(g)
        g.acciones_previstas(m)
        g.acciones_legales(P1)
        self.assertEqual(foto(g), antes)

    def test_un_paso_con_eleccion_en_e_sigue_sin_preverse(self):
        """Q16.2: los pasos cuyo objeto se elige en el Paso E no son certeros."""
        g = self._g_eleccion_en_e()
        self.assertEqual(g.acciones_previstas(marco_actual(g)), [])

    def _g_eleccion_en_e(self):
        g = montar(38)
        quitar_oro_de_prueba(g)
        g.modo_ventana_respuesta = "siempre"
        aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = atacante(g, ranuras=[], programa=[
            {"v": "subir", "params": {"n": 1, "a": "rival",
                                      "origen": "en_juego"}}])
        g.aplicar(Action.jugar(x.uid))
        return g


if __name__ == "__main__":
    unittest.main()
