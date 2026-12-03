"""F3 etapa 8C-2: cartas de «prevenir» conectadas (``datos/programas/F3_prevenir_8c2.json``).

Un test por cláusula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Catálogo
real; los efectos del oponente que se previenen o anulan son fixtures
inyectados en ``game.habilidades`` sobre definiciones reales.

* #278 / #295 Duelo Espacial: completas (busca y pone en el Oro Pagado como Oro
  sin habilidad; no puede ser prevenido; en el Cementerio no puede ser
  Desterrado y puede Robar en tu Vigilia).
* #136 Fin de Travesía: completa (inmunidad condicional fijada en el Paso A;
  Baraja las convertidas que no sean Oros).
* #228 Serafín: PARCIAL (falta «Cuando entra en juego, nombra una carta…»,
  D.NOMBRAR, oleada 3). Prevenir Anular/cancelar (ECL-009 D8.6, CP-084).
* #192 Amanecer Oscuro: «Elige dos» con escudo diferido (CP-085).
* Registro: ``Documentacion/jugabilidad/F3_etapa_8C2.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, entrada_de, eventos,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, montar, quitar_oro_de_prueba,
)
from myl.engine import efectos as E  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    activar, atacante, cerrar, cp, en_mesa, lanzar, oro_real, prevenidas,
)
from tests.test_prevenir_8c2 import (  # noqa: E402
    COND_ATAQUE, anulador, buscar_a_oro, convertir_perm, ofrecida,
    prevenidor, talisman_fixture,
)

P0, P1 = 0, 1


def origenes_dueloespacial():
    return ["castillo_propio", "castillo_rival", "cementerio_propio",
            "cementerio_rival"]


# ======================================================================
# #278 / #295 Duelo Espacial
# ======================================================================
class Duelo(PlantillaCartas):
    NUM = 278

    def _g(self, seed=21):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def _duelo(self, g, jugador=P0, num=None):
        d = en_mesa(g, jugador, num or self.NUM, Zone.MANO)
        oro_real(g, jugador, 1)
        return d

    def _buscar(self, g, duelo, origen, carta):
        g.aplicar(Action.jugar(duelo.uid))
        g.aplicar(Action.elegir_opcion(origen))
        g.aplicar(Action.elegir_cartas((carta.uid,)))

    def _comprobar_oro(self, carta, jugador=P0):
        g = self.g
        self.assertIs(carta.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(carta), CardType.ORO)
        self.assertEqual(g.state.definicion_efectiva(carta).habilidad.strip(),
                         "")
        self.assertIn(carta, g.state.jugadores[jugador].oro_pagado)
        self.assertEqual(carta.controller, jugador)

    # ---- entrada ---------------------------------------------------------
    def _entrada(self, num):
        e = self.assert_entrada(num, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["inmunidades"], ["prevenir"])
        self.assertEqual(r["programa"][0]["params"]["convertir"],
                         {"a": "oro", "sin_habilidad": True})
        self.assertEqual(r["programa"][0]["params"]["origenes"],
                         origenes_dueloespacial())
        self.assertEqual(e["no_desterrable_en"], ["cementerio"])
        self.assertEqual(e["activadas"][0]["zona"], "cementerio")

    def test_c278_entrada_del_catalogo(self):
        self._entrada(278)

    # ---- clausula 1: busca una carta en un Castillo o Cementerio ----------
    def test_c278_busca_en_tu_castillo_y_la_pone_como_oro_sin_habilidad(self):
        g = self.g = self._g()
        a = aliado(g, P0, 3, Zone.CASTILLO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "castillo_propio", a)
        self._comprobar_oro(a)
        self.assertIs(duelo.zona, Zone.CEMENTERIO)

    def test_c278_busca_en_el_castillo_oponente(self):
        g = self.g = self._g()
        a = aliado(g, P1, 2, Zone.CASTILLO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "castillo_rival", a)
        self._comprobar_oro(a)
        self.assertEqual(a.owner, P1)                   # el dueno se conserva

    def test_c278_busca_en_tu_cementerio(self):
        g = self.g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "cementerio_propio", a)
        self._comprobar_oro(a)

    def test_c278_busca_en_el_cementerio_oponente(self):
        g = self.g = self._g()
        a = aliado(g, P1, 3, Zone.CEMENTERIO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "cementerio_rival", a)
        self._comprobar_oro(a)
        self.assertEqual(a.owner, P1)

    def test_c278_cualquier_tipo_de_carta_sin_etb(self):
        """«Una carta»: sin filtro de tipo; entra sin su ETB (CP-087)."""
        g = self.g = self._g()
        a = aliado(g, P0, 2, Zone.CEMENTERIO)
        g.habilidades[a.def_id] = {"programa": [{
            "evento": "etb", "clave": "etb:fixture", "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(a)
        duelo = self._duelo(g)
        antes = len(g.state.jugadores[P0].mano) - 1
        self._buscar(g, duelo, "cementerio_propio", a)
        self._comprobar_oro(a)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)
        self.assertEqual(len(cp(g, "CP-087")), 1)

    def test_c278_el_oro_pagado_cuenta_como_oro_para_pagar(self):
        g = self.g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "cementerio_propio", a)
        self.assertTrue(any(
            c is a for c in g.state.jugadores[P0].oro_pagado))

    # ---- clausula 2: este efecto no puede ser prevenido -------------------
    def _rivales(self, g):
        colapso = en_mesa(g, P1, 276, Zone.MANO)
        lamec = en_mesa(g, P1, 131, Zone.MANO)
        oro_real(g, P1, 3)
        return colapso, lamec

    def test_c278_no_puede_ser_prevenido(self):
        g = self.g = self._g()
        g.modo_ventana_respuesta = "siempre"
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        colapso, lamec = self._rivales(g)
        duelo = self._duelo(g)
        g.aplicar(Action.jugar(duelo.uid))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertFalse(ofrecida(g, colapso))
        self.assertEqual(activar(g, P1, lamec), [])
        marco = g._marco_jugada(duelo.uid)
        self.assertFalse(g.puede_prevenir_marco(marco)[0])
        cerrar(g)
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self._comprobar_oro(a)

    def test_c278_control_el_mismo_efecto_sin_inmunidad_si_es_prevenible(self):
        g = self.g = self._g()
        g.modo_ventana_respuesta = "siempre"
        aliado(g, P0, 3, Zone.CEMENTERIO)
        colapso, lamec = self._rivales(g)
        x = talisman_fixture(g, P0, buscar_a_oro())
        g.aplicar(Action.jugar(x.uid))
        self.assertTrue(ofrecida(g, colapso))
        self.assertTrue(activar(g, P1, lamec))

    def test_c278_prevenir_otro_efecto_de_la_misma_carta_no_la_afecta(self):
        """La inmunidad es del marco de la jugada, no una proteccion global."""
        g = self.g = self._g()
        g.modo_ventana_respuesta = "siempre"
        duelo = self._duelo(g)
        g.aplicar(Action.jugar(duelo.uid))
        marco = g._marco_jugada(duelo.uid)
        self.assertEqual(marco.inmunidades_fijadas, frozenset({"prevenir"}))

    # ---- clausula 3: en tu Cementerio no puede ser Desterrado ------------
    def test_c278_en_tu_cementerio_no_puede_ser_desterrada(self):
        g = self.g = self._g()
        c = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        self.assertFalse(g.puede_desterrar(c))
        self.assertEqual(g.desterrar_varias([c]), [])
        self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_c278_en_la_mano_si_puede_ser_desterrada(self):
        g = self.g = self._g()
        c = en_mesa(g, P0, self.NUM, Zone.MANO)
        self.assertTrue(g.puede_desterrar(c))

    def test_c278_se_resuelve_y_queda_en_el_cementerio_protegida(self):
        g = self.g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "cementerio_propio", a)
        self.assertIs(duelo.zona, Zone.CEMENTERIO)
        self.assertFalse(g.puede_desterrar(duelo))

    # ---- clausula 4: gana la habilidad de Robar en tu Vigilia -------------
    def test_c278_cementerio_roba_una_carta_en_tu_vigilia(self):
        g = self.g = self._g()
        c = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        antes = len(g.state.jugadores[P0].mano)
        acc = activar(g, P0, c)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)
        self.assertIs(c.zona, Zone.CEMENTERIO)           # no se gasta

    def test_c278_cementerio_solo_una_vez_por_turno(self):
        g = self.g = self._g()
        c = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c)[0])
        cerrar(g)
        self.assertEqual(activar(g, P0, c), [])

    def test_c278_cementerio_las_copias_comparten_el_uso(self):
        """ECL-025 U2 (adaptado de «cada copia tiene su uso»): el límite es
        por jugador y por nombre (08:93-95)."""
        g = self.g = self._g()
        c1 = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        c2 = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c1)[0])
        cerrar(g)
        self.assertEqual(activar(g, P0, c2), [])

    def test_c278_cementerio_no_en_el_turno_del_oponente(self):
        g = self.g = self._g()
        c = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(activar(g, P0, c), [])

    def test_c278_cementerio_no_desde_otras_zonas(self):
        for zona in (Zone.MANO, Zone.DESTIERRO, Zone.CASTILLO):
            g = self.g = self._g()
            c = en_mesa(g, P0, self.NUM, zona)
            self.assertEqual(activar(g, P0, c), [], zona)

    def test_c278_la_habilidad_ganada_no_es_inmune_a_prevenir(self):
        """ECL-009 D10.3: «este efecto» es solo buscar y poner; la habilidad
        del Cementerio es otra y es prevenible."""
        g = self.g = self._g()
        g.modo_ventana_respuesta = "siempre"
        c = en_mesa(g, P0, self.NUM, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c)[0])
        marco = g._marco_habilidad_de(c.uid)
        self.assertIsNotNone(marco)
        self.assertNotIn("prevenir", marco.inmunidades_fijadas)


class Duelo295(Duelo):
    """#295 es reimpresión de #278 (generada por ``generar_reimpresiones.py``)."""
    NUM = 295

    def test_c295_entrada_del_catalogo(self):
        self._entrada(295)
        self.assertEqual(entrada_de(295)["resolucion_talisman"],
                         entrada_de(278)["resolucion_talisman"])

    def test_c295_busca_y_pone_como_oro_sin_habilidad(self):
        g = self.g = self._g()
        a = aliado(g, P1, 2, Zone.CASTILLO)
        duelo = self._duelo(g)
        self._buscar(g, duelo, "castillo_rival", a)
        self._comprobar_oro(a)

    def test_c295_no_puede_ser_prevenido(self):
        g = self.g = self._g()
        g.modo_ventana_respuesta = "siempre"
        aliado(g, P0, 3, Zone.CEMENTERIO)
        colapso, lamec = self._rivales(g)
        duelo = self._duelo(g)
        g.aplicar(Action.jugar(duelo.uid))
        self.assertFalse(ofrecida(g, colapso))
        self.assertEqual(activar(g, P1, lamec), [])

    def test_c295_en_el_cementerio_no_desterrable_y_roba(self):
        g = self.g = self._g()
        c = en_mesa(g, P0, 295, Zone.CEMENTERIO)
        self.assertFalse(g.puede_desterrar(c))
        antes = len(g.state.jugadores[P0].mano)
        g.aplicar(activar(g, P0, c)[0])
        cerrar(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)


# ======================================================================
# #136 Fin de Travesía
# ======================================================================
class Travesia136(PlantillaCartas):
    def _g(self, seed=31):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        g.modo_ventana_respuesta = "siempre"
        return g

    def _x(self, g, jugador=P0):
        x = en_mesa(g, jugador, 136, Zone.MANO)
        oro_real(g, jugador, 2)
        return x

    def test_c136_entrada_del_catalogo(self):
        e = self.assert_entrada(136, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["inmunidades_condicionales"][0]["condicion"],
                         {"tipo": "ataco_turno_anterior"})
        self.assertEqual(r["programa"][0]["v"], "barajar_todas")

    def test_c136_baraja_las_convertidas_que_no_son_oros(self):
        g = self._g()
        a0 = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        b1 = aliado(g, P1, 2, Zone.LINEA_DEFENSA)
        c1 = aliado(g, P1, 3, Zone.LINEA_DEFENSA)
        oro = oro_real(g, P0, 1)[0]
        convertir_perm(g, P0, a0)
        convertir_perm(g, P1, b1, a="totem")
        convertir_perm(g, P0, oro)
        x = self._x(g)
        g.aplicar(Action.jugar(x.uid))
        cerrar(g)
        self.assertIs(a0.zona, Zone.CASTILLO)
        self.assertIs(b1.zona, Zone.CASTILLO)
        self.assertIn(a0, g.state.jugadores[P0].castillo)    # el de su dueno
        self.assertIn(b1, g.state.jugadores[P1].castillo)
        self.assertIs(c1.zona, Zone.LINEA_DEFENSA)           # no convertida
        self.assertTrue(oro.zona.en_juego)                   # Oro, no se baraja
        self.assertIs(x.zona, Zone.CEMENTERIO)

    def test_c136_un_aliado_convertido_en_oro_no_se_baraja(self):
        g = self._g()
        a = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P0, a, a="oro")
        b = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, b)
        x = self._x(g)
        g.aplicar(Action.jugar(x.uid))
        cerrar(g)
        self.assertTrue(a.zona.en_juego)
        self.assertNotEqual(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)

    def test_c136_conversion_temporal_tambien_cuenta(self):
        g = self._g()
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a, duracion="fin_de_turno")
        x = self._x(g)
        g.aplicar(Action.jugar(x.uid))
        cerrar(g)
        self.assertIs(a.zona, Zone.CASTILLO)

    def test_c136_sin_haber_atacado_se_puede_anular_y_prevenir(self):
        g = self._g()
        a0 = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a0)
        x = self._x(g)
        an, pv = anulador(g, P1), prevenidor(g, P1)
        g.state.jugadores[P0].ataco_turno_anterior = False
        g.aplicar(Action.jugar(x.uid))
        self.assertTrue(ofrecida(g, an))
        self.assertTrue(ofrecida(g, pv))
        self.assertEqual(cp(g, "CP-086"), [])

    def test_c136_si_atacaste_en_tu_anterior_turno_no_puede_ser_anulado(self):
        g = self._g()
        a0 = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a0)
        x = self._x(g)
        an, pv = anulador(g, P1), prevenidor(g, P1)
        g.state.jugadores[P0].ataco_turno_anterior = True
        g.aplicar(Action.jugar(x.uid))
        self.assertFalse(ofrecida(g, an))
        self.assertEqual(len(cp(g, "CP-086")), 1)

    def test_c136_si_atacaste_en_tu_anterior_turno_no_puede_ser_prevenido(self):
        g = self._g()
        a0 = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a0)
        x = self._x(g)
        pv = prevenidor(g, P1)
        g.state.jugadores[P0].ataco_turno_anterior = True
        g.aplicar(Action.jugar(x.uid))
        self.assertFalse(ofrecida(g, pv))
        cerrar(g)
        self.assertIs(a0.zona, Zone.CASTILLO)

    def test_c136_la_inmunidad_se_fija_en_a_aunque_pierda_la_habilidad(self):
        """ECL-009 D10.2: no se pierde aunque el Talisman pierda su texto."""
        g = self._g()
        a0 = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a0)
        x = self._x(g)
        an, pv = anulador(g, P1), prevenidor(g, P1)
        g.state.jugadores[P0].ataco_turno_anterior = True
        g.aplicar(Action.jugar(x.uid))
        g.state.jugadores[P0].ataco_turno_anterior = False
        self.assertFalse(ofrecida(g, an))
        self.assertFalse(ofrecida(g, pv))

    def test_c136_sin_convertidas_no_se_puede_jugar_resolveria_0_por_ciento(self):
        g = self._g()
        a = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        x = self._x(g)
        self.assertFalse(ofrecida(g, x, P0))
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(x.uid))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(x.zona, Zone.MANO)

    def test_c136_prevenir_protege_solo_a_la_carta_elegida(self):
        g = self._g()
        a0 = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        b0 = aliado(g, P1, 2, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a0)
        convertir_perm(g, P1, b0)
        x = self._x(g)
        pv = prevenidor(g, P1)
        g.state.jugadores[P0].ataco_turno_anterior = False
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(pv.uid))
        g.aplicar(Action.elegir_cartas((a0.uid,)))
        cerrar(g)
        self.assertIs(a0.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b0.zona, Zone.CASTILLO)
        self.assertEqual(prevenidas(g), [a0.uid])



# ======================================================================
# #228 Serafín (PARCIAL: falta «nombra una carta», D.NOMBRAR)
# ======================================================================
from tests.test_prevenir_8c2 import (  # noqa: E402
    cancelador, elegir_si_hay, totem_con_activada,
)


class Serafin228(PlantillaCartas):
    def _anulacion(self, seed, tipo="aliado"):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        if tipo == "aliado":
            x = aliado(g, P0, 1, Zone.MANO)
        else:
            def _limpia(x) -> bool:
                entrada = g.habilidades.get(x.id)
                if not entrada:
                    return True
                return not (entrada.get("programa") or entrada.get("continuas")
                            or entrada.get("restricciones")
                            or any((a or {}).get("respuesta")
                                   for a in entrada.get("activadas") or ())
                            or entrada.get("modificadores_coste")
                            or entrada.get("coste_propio")
                            or entrada.get("limites"))

            d = definicion_libre(g, CardType.TOTEM, coste=1)
            x = colocar(g, P0, d.numero, Zone.MANO)
        oro_real(g, P0, 1)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        an = anulador(g, P1)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(an.uid))
        elegir_si_hay(g, x)
        return g, x, ser, an

    def test_c228_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(228, completo_carta=True)
        op = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in op], ["anular", "cancelar"])
        for o in op:
            self.assertEqual(o["coste"], {"tipo": "accion",
                                          "accion": "desterrar",
                                          "fuente": True})
            self.assertEqual(o["respuesta"]["categoria"], "prevenir")
            self.assertEqual(o["objetivos_declaracion"][0]["filtro"],
                             "aliado_o_totem")
        self.assertIn("nombra", e["pendiente"])

    def test_c228_el_etb_de_nombrar_recarga_las_habilidades(self):
        e = entrada_de(228)
        etb = next(p for p in e.get("programa") or ()
                   if p.get("evento") == "etb")
        nombre = etb["pasos"][0]
        self.assertEqual(nombre["v"], "nombrar")
        self.assertEqual(nombre["params"]["coste_extra"], 1)
        self.assertEqual(nombre["params"]["coste_extra_ambito"],
                         "habilidades")

    def test_c228_desterrarlo_previene_que_un_aliado_sea_anulado(self):
        g, x, ser, an = self._anulacion(61)
        g.aplicar(activar(g, P0, ser)[0])
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        self.assertIs(ser.zona, Zone.DESTIERRO)
        self.assertIs(an.zona, Zone.CEMENTERIO)
        self.assertEqual(prevenidas(g), [x.uid])

    def test_c228_previene_que_un_totem_sea_anulado(self):
        g, x, ser, an = self._anulacion(62, "totem")
        g.aplicar(activar(g, P0, ser)[0])
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertIs(x.zona, Zone.LINEA_APOYO)

    def test_c228_previene_que_se_cancele_la_habilidad_de_un_aliado_o_totem(self):
        g = montar(63)
        quitar_oro_de_prueba(g)
        t = totem_con_activada(g, P0)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        canc = cancelador(g, P1)
        g.aplicar(activar(g, P0, t)[0])
        g.aplicar(Action.jugar(canc.uid))
        elegir_si_hay(g, t)
        g.aplicar(activar(g, P0, ser)[0])
        elegir_si_hay(g, t)
        cerrar(g)
        self.assertEqual(eventos(g, "habilidad_cancelada"), [])
        self.assertIs(ser.zona, Zone.DESTIERRO)

    def test_c228_solo_se_usa_en_respuesta_no_libremente(self):
        g = montar(64)
        quitar_oro_de_prueba(g)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        self.assertEqual(activar(g, P0, ser), [])

    def test_c228_no_se_ofrece_si_no_hay_nada_que_prevenir(self):
        g, x, ser, an = self._anulacion(65)
        # La anulacion se resolvio sin Serafin en juego: ya no hay opcion.
        cerrar(g)
        self.assertEqual(activar(g, P0, ser), [])



# ======================================================================
# #192 Amanecer Oscuro
# ======================================================================
def bota_a_rival(g, dueno, n=3):
    return talisman_fixture(g, dueno, {
        "objetivos_declaracion": [],
        "programa": [{"v": "botar", "params": {"n": n, "a": "rival"}}]})


class Amanecer192(PlantillaCartas):
    def _g(self, seed=101):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def _amanecer(self, g, jugador=P0):
        x = en_mesa(g, jugador, 192, Zone.MANO)
        oro_real(g, jugador, 1)
        return x

    def _jugar(self, g, x, combo, *objetivos):
        g.aplicar(Action.jugar(x.uid))
        if g.elecciones and g.elecciones[0].clave.startswith("talisman_modo"):
            g.aplicar(Action.elegir_opcion(combo))
        for o in objetivos:
            if g.elecciones and g.elecciones[0].tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas((o.uid,)))

    def _jugar_con_busqueda(self, g, x, combo, origen, carta):
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion(combo))
        g.aplicar(Action.elegir_opcion(origen))
        g.aplicar(Action.elegir_cartas((carta.uid,)))

    # ---- entrada y clausula 1: destierro ---------------------------------
    def test_c192_entrada_del_catalogo(self):
        e = self.assert_entrada(192, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 2)
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["dano", "buscar_mano", "buscar_destierro", "barajar"])
        self.assertEqual(e["destino_final"], "destierro")

    def test_c192_cuando_lo_juegues_destierralo(self):
        g = self._g()
        aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = self._amanecer(g)
        self._jugar(g, x, "dano+barajar")
        self.assertIs(x.zona, Zone.DESTIERRO)
        self.assertIn(x, g.state.jugadores[P0].destierro)

    def test_c192_anulado_tambien_va_al_destierro(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        x = self._amanecer(g)
        an = anulador(g, P1)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_mano"))
        g.aplicar(Action.jugar(an.uid))
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertIs(x.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])  # no resolvio

    # ---- clausula 2: elige dos -----------------------------------------
    def test_c192_elige_dos_modos_distintos_en_el_paso_a(self):
        g = self._g()
        aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        pend = g.elecciones[0]
        self.assertEqual(list(pend.opciones), [
            "dano+buscar_mano", "dano+buscar_destierro", "dano+barajar",
            "buscar_mano+barajar", "buscar_destierro+barajar"])
        # nunca los dos destinos de la misma busqueda (un solo modo impreso)
        self.assertNotIn("buscar_mano+buscar_destierro", pend.opciones)

    def test_c192_sin_carta_de_coste_2_o_menos_en_juego_no_ofrece_barajar(self):
        g = self._g()
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(list(g.elecciones[0].opciones),
                         ["dano+buscar_mano", "dano+buscar_destierro"])

    def test_c192_la_eleccion_es_publica_y_antes_del_pago(self):
        g = self._g()
        aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = self._amanecer(g)
        oro = len(g.state.jugadores[P0].reserva_oro)
        g.aplicar(Action.jugar(x.uid))
        self.assertFalse(g.elecciones[0].privada)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), oro)
        self.assertIs(x.zona, Zone.MANO)

    def test_c192_una_combinacion_invalida_se_rechaza(self):
        g = self._g()
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_opcion("buscar_mano+buscar_destierro"))
        self.assertIs(x.zona, Zone.MANO)

    # ---- modo 1: prevenir el proximo dano -------------------------------
    def test_c192_modo_previene_el_proximo_dano_directo(self):
        g = self._g()
        x = self._amanecer(g)
        a = aliado(g, P0, 3, Zone.CASTILLO)
        self._jugar_con_busqueda(g, x, "dano+buscar_destierro",
                                 "castillo_propio", a)
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)
        antes = len(g.state.jugadores[P0].castillo)
        bota = bota_a_rival(g, P1, 3)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(bota.uid))
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes)
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])

    def test_c192_modo_previene_el_proximo_dano_de_combate(self):
        g = self._g()
        aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = self._amanecer(g)
        self._jugar(g, x, "dano+barajar")
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        atq = aliado(g, P1, 3, Zone.LINEA_ATAQUE)
        g.atacantes = [atq.uid]
        g.bloqueos = {}
        antes = len(g.state.jugadores[P0].castillo)
        g._asignar_dano()
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes)

    def test_c192_modo_el_escudo_es_del_jugador_que_lo_juega(self):
        g = self._g()
        x = self._amanecer(g, P1)
        a = aliado(g, P1, 3, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self._jugar_con_busqueda(g, x, "dano+buscar_destierro",
                                 "castillo_propio", a)
        self.assertEqual(len(g.state.jugadores[P1].escudos_dano), 1)
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])

    # ---- modo 2: buscar un Aliado o Totem ---------------------------------
    def test_c192_modo_busca_en_tu_castillo_y_lo_pone_en_tu_mano(self):
        g = self._g()
        a = aliado(g, P0, 2, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_mano"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIn(a, g.state.jugadores[P0].mano)

    def test_c192_modo_busca_en_el_castillo_rival_y_va_a_la_mano_de_su_dueno(self):
        g = self._g()
        a = aliado(g, P1, 2, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_mano"))
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIn(a, g.state.jugadores[P1].mano)
        self.assertNotIn(a, g.state.jugadores[P0].mano)

    def test_c192_modo_busca_un_totem(self):
        g = self._g()
        d = definicion_libre(g, CardType.TOTEM)
        t = colocar(g, P0, d.numero, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_mano"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        g.aplicar(Action.elegir_cartas((t.uid,)))
        self.assertIn(t, g.state.jugadores[P0].mano)

    def test_c192_modo_busca_solo_aliados_o_totems(self):
        g = self._g()
        from plantilla_cartas import candidatas_fixture

        d = candidatas_fixture(CardType.ARMA, g=g)[0]
        arma_ = colocar(g, P0, d.numero, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_mano"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        cand = list(g.elecciones[0].candidatos)
        self.assertNotIn(arma_.uid, cand)

    def test_c192_modo_busca_y_lo_pone_en_el_destierro_de_su_dueno(self):
        g = self._g()
        a = aliado(g, P1, 2, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_destierro"))
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIn(a, g.state.jugadores[P1].destierro)

    def test_c192_modo_busca_en_tu_castillo_y_lo_destierra(self):
        g = self._g()
        a = aliado(g, P0, 2, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+buscar_destierro"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIn(a, g.state.jugadores[P0].destierro)

    # ---- modo 3: barajar una carta de coste 2 o menos --------------------
    def test_c192_modo_baraja_una_carta_de_coste_2_o_menos(self):
        g = self._g()
        propia = aliado(g, P0, 2, Zone.LINEA_DEFENSA)
        rival = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        grande = aliado(g, P1, 3, Zone.LINEA_DEFENSA)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+barajar"))
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        self.assertCountEqual(list(g.elecciones[0].candidatos),
                              [propia.uid, rival.uid])
        self.assertNotIn(grande.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((propia.uid,)))
        self.assertIs(propia.zona, Zone.CASTILLO)
        self.assertIn(propia, g.state.jugadores[P0].castillo)

    def test_c192_modo_baraja_tambien_una_carta_oponente(self):
        g = self._g()
        rival = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("dano+barajar"))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((rival.uid,)))
        self.assertIn(rival, g.state.jugadores[P1].castillo)

    def test_c192_modo_baraja_no_elige_un_oro(self):
        """Un Oro no tiene coste: no es «de coste 2 o menos» (E.COSTE0)."""
        g = self._g()
        oro_real(g, P1, 1)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(list(g.elecciones[0].opciones),
                         ["dano+buscar_mano", "dano+buscar_destierro"])

    def test_c192_dos_modos_con_sus_efectos(self):
        g = self._g()
        propia = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        a = aliado(g, P0, 3, Zone.CASTILLO)
        x = self._amanecer(g)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("buscar_mano+barajar"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIn(a, g.state.jugadores[P0].mano)
        self.assertIs(propia.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])  # sin modo 1


if __name__ == "__main__":
    unittest.main()
