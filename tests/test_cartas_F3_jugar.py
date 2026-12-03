"""F3 etapa 5: cartas de «jugar sin pagar su coste» conectadas.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Catalogo
real (``datos/programas/F3_jugar.json``).

* #133 Azazel, #116 Tablas del Juramento, #208 Camino del Inca y #211 Santa
  Diestra: completas.
* #174 Mar de Azufre (completa: sus prohibiciones se prueban en
  ``test_jugar_sin_coste.py`` y la ventana de cualquier Fase y el paraguas en
  ``test_mar_de_azufre.py``) y las demas cartas de la etapa estan descritas en
  ``Documentacion/jugabilidad/F3_etapa_5.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, TP, Zone, colocar, eventos,
    entrada_de, relleno,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, jugar, montar, quitar_oro_de_prueba,
)
from myl.engine.efectos import aplicar_programa  # noqa: E402


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def declarar(g, usar=True):
    assert g.elecciones, "no hay declaracion pendiente"
    e = g.elecciones[0]
    assert e.parametro == "declaracion_disparadores", e.parametro
    g.aplicar(Action.elegir_cartas(tuple(e.candidatos) if usar else ()))


def no_responder_todo(g, limite=10):
    """Cierra las ventanas de respuesta (Paso D) abiertas; se detiene ante
    cualquier otra eleccion (declaracion, carta a jugar...)."""
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())
    raise AssertionError("ventana de respuesta sin cerrar")


def jugar_y_elegir(g, jugador, carta, **params):
    """Aplica el verbo `jugar` y, si pregunta, elige ``carta``."""
    r = jugar(g, jugador, **params)
    if g.elecciones and g.elecciones[0].parametro == "carta_jugar":
        g.aplicar(Action.elegir_cartas((carta.uid,)))
    return r


def en_mesa(g, jugador, numero, zona):
    c = colocar(g, jugador, numero, zona)
    g.registrar_habilidades_de(c)
    return c


# ======================================================================
# #133 Azazel
# ======================================================================
class Azazel133(PlantillaCartas):
    def _mano(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g, colocar(g, 0, 133, Zone.MANO)

    def test_c133_entrada_del_catalogo(self):
        e = self.assert_entrada(133, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(e["limites"], [{"tipo": "jugar_por_turno"}])

    def test_c133_coste_alternativo_botar_dos(self):
        g, az = self._mano(1)
        castillo = list(g.state.jugadores[0].castillo)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertTrue(az.zona.en_juego)
        self.assertTrue(az.jugada_sin_coste_impreso)
        cem = list(g.state.jugadores[0].cementerio)
        self.assertEqual(len(cem), 2)                      # «Botar dos cartas»
        self.assertEqual(len(g.state.jugadores[0].castillo), len(castillo) - 2)
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 1)

    def test_c133_coste_alternativo_se_ofrece_y_no_exige_oro(self):
        g, az = self._mano(2)
        self.assertEqual(g.state.jugadores[0].n_oro_total(""), 0)
        legales = g.acciones_legales()
        self.assertIn(Action.jugar(az.uid, sin_coste=True), legales)
        self.assertNotIn(Action.jugar(az.uid), legales)    # sin Oro no hay pago normal

    def test_c133_por_defecto_paga_el_coste_impreso(self):
        g, az = self._mano(3)
        g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(az.uid))
        no_responder_todo(g)
        self.assertTrue(az.zona.en_juego)
        self.assertFalse(az.jugada_sin_coste_impreso)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)   # no botó

    def test_c133_limite_un_azazel_por_turno(self):
        g, az = self._mano(4)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        segundo = colocar(g, 0, 133, Zone.MANO)
        g.state.oro_de_prueba(0)
        legales = g.acciones_legales()
        self.assertNotIn(Action.jugar(segundo.uid), legales)
        self.assertNotIn(Action.jugar(segundo.uid, sin_coste=True), legales)
        with self.assertRaises(Exception):
            g._jugar_carta(0, segundo.uid, None, sin_coste=True)
        self.assertIs(segundo.zona, Zone.MANO)

    def test_c133_etb_destierra_una_carta_del_fondo_del_castillo_oponente(self):
        g, az = self._mano(5)
        fondo = g.state.jugadores[1].castillo[-1]
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertIs(fondo.zona, Zone.DESTIERRO)

    def test_c133_cuenta_como_jugada_sin_pagar_su_coste_cp066(self):
        g, az = self._mano(6)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertEqual(len(cp(g, "CP-066")), 1)
        g2, az2 = self._mano(7)
        g2.state.oro_de_prueba(0)
        g2.aplicar(Action.jugar(az2.uid))
        no_responder_todo(g2)
        self.assertEqual(cp(g2, "CP-066"), [])

    def test_c133_consulta_pura(self):
        g, az = self._mano(8)
        n = len(g.state.log.events)
        g.acciones_legales()
        g.acciones_legales()
        self.assertEqual(len(g.state.log.events), n)


# ======================================================================
# #116 Tablas del Juramento
# ======================================================================
class Tablas116(PlantillaCartas):
    def _dos_gratis_del_rival(self, g, declaracion=True):
        """P1 juega Azazel por su coste alternativo y luego otra carta gratis."""
        g.state.turno_de = g.state.activo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        az = colocar(g, 1, 133, Zone.MANO)
        a = aliado(g, 1, 2, Zone.CEMENTERIO)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertFalse(g.elecciones)
        jugar_y_elegir(g, 1, a, origen="cementerio", filtro="aliado",
                       sin_coste=True)
        return a

    def test_c116_entrada_del_catalogo(self):
        e = self.assert_entrada(116, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["jugada_sin_coste"])
        self.assertTrue(e["programa"][0]["opcional"])
        self.assertEqual(len(e["restricciones"]), 2)

    def test_c116_segunda_jugada_gratis_del_oponente_pone_el_oro_pagado(self):
        g = montar(10)
        quitar_oro_de_prueba(g)
        tablas = colocar(g, 0, 116, Zone.MANO)
        self._dos_gratis_del_rival(g)
        declarar(g)
        no_responder_todo(g)
        self.assertIs(tablas.zona, Zone.ORO_PAGADO)

    def test_c116_desde_el_cementerio(self):
        g = montar(11)
        quitar_oro_de_prueba(g)
        tablas = colocar(g, 0, 116, Zone.CEMENTERIO)
        self._dos_gratis_del_rival(g)
        declarar(g)
        no_responder_todo(g)
        self.assertIs(tablas.zona, Zone.ORO_PAGADO)

    def test_c116_la_disparada_es_opcional(self):
        g = montar(12)
        quitar_oro_de_prueba(g)
        tablas = colocar(g, 0, 116, Zone.MANO)
        self._dos_gratis_del_rival(g)
        declarar(g, usar=False)
        no_responder_todo(g)
        self.assertIs(tablas.zona, Zone.MANO)           # «puedes»: no se descarta

    def test_c116_no_salta_con_la_primera_jugada_gratis(self):
        g = montar(13)
        quitar_oro_de_prueba(g)
        tablas = colocar(g, 0, 116, Zone.MANO)
        g.state.turno_de = g.state.activo = 1
        az = colocar(g, 1, 133, Zone.MANO)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertFalse(g.elecciones)
        self.assertIs(tablas.zona, Zone.MANO)

    def test_c116_no_cuenta_la_jugada_gratis_propia(self):
        """«Cuando tu oponente juegue…»: las jugadas del propio controlador no."""
        g = montar(14)
        quitar_oro_de_prueba(g)
        tablas = colocar(g, 0, 116, Zone.MANO)
        az = colocar(g, 0, 133, Zone.MANO)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        jugar_y_elegir(g, 0, a, origen="cementerio", filtro="aliado",
                       sin_coste=True)
        no_responder_todo(g)
        self.assertFalse(g.elecciones)
        self.assertIs(tablas.zona, Zone.MANO)
        self.assertTrue(a.zona.en_juego)

    def test_c116_restriccion_una_jugada_gratis_por_turno(self):
        g = montar(15)
        quitar_oro_de_prueba(g)
        en_mesa(g, 1, 116, Zone.RESERVA_ORO)
        az = colocar(g, 0, 133, Zone.MANO)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        r = jugar(g, 0, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertFalse(g.elecciones)                  # sin candidatas: nada
        self.assertIs(a.zona, Zone.CEMENTERIO)          # la segunda es ilegal
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 1)
        # y pagando su coste sigue pudiendo jugarse
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        jugar_y_elegir(g, 0, a, origen="cementerio", filtro="aliado")
        self.assertTrue(a.zona.en_juego)

    def test_c116_restriccion_no_se_puede_reducir_costes(self):
        g = montar(16)
        a = aliado(g, 0, 2, Zone.MANO)
        a.coste_mod = -1
        self.assertEqual(g.coste_efectivo(a, jugador=0), 1)
        en_mesa(g, 1, 116, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(a, jugador=0), 2)

    def test_c116_las_restricciones_solo_viven_en_la_mesa(self):
        g = montar(17)
        a = aliado(g, 0, 2, Zone.MANO)
        a.coste_mod = -1
        colocar(g, 1, 116, Zone.MANO)
        self.assertEqual(g.coste_efectivo(a, jugador=0), 1)
        self.assertEqual(g.limite_jugadas_sin_coste(0)[0], -1)


# ======================================================================
# #208 Camino del Inca
# ======================================================================
class CaminoDelInca208(PlantillaCartas):
    def test_c208_entrada_del_catalogo(self):
        e = self.assert_entrada(208, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        self.assertEqual(len(e["modificadores_coste"]), 1)

    def test_c208_solo_una_copia(self):
        g = montar(20)
        en_mesa(g, 0, 208, Zone.RESERVA_ORO)
        segunda = colocar(g, 0, 208, Zone.MANO)
        self.assertFalse(g.puede_entrar_en_juego(segunda, 0)[0])
        ajena = colocar(g, 1, 208, Zone.MANO)
        self.assertTrue(g.puede_entrar_en_juego(ajena, 1)[0])

    def test_c208_jugar_sin_pagar_cuesta_un_oro_adicional_a_cada_jugador(self):
        g = montar(21)
        en_mesa(g, 1, 208, Zone.RESERVA_ORO)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        self.assertEqual(g.coste_adicional_total(a, 0, sin_pagar_coste=True), 1)
        self.assertEqual(g.coste_adicional_total(a, 1, sin_pagar_coste=True), 1)
        self.assertEqual(g.coste_adicional_total(a, 0), 0)   # jugada normal: no

    def test_c208_solo_mientras_esta_en_la_reserva(self):
        g = montar(22)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        inca = en_mesa(g, 1, 208, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_adicional_total(a, 0, sin_pagar_coste=True), 1)
        g.state.mover(inca, Zone.ORO_PAGADO, razon="prueba")
        self.assertEqual(g.coste_adicional_total(a, 0, sin_pagar_coste=True), 0)

    def test_c208_azazel_alternativo_exige_un_oro_y_no_se_limpia(self):
        g = montar(23)
        quitar_oro_de_prueba(g)
        en_mesa(g, 1, 208, Zone.RESERVA_ORO)
        az = colocar(g, 0, 133, Zone.MANO)
        self.assertNotIn(Action.jugar(az.uid, sin_coste=True),
                         g.acciones_legales())
        g.state.oro_de_prueba(0)
        self.assertIn(Action.jugar(az.uid, sin_coste=True),
                      g.acciones_legales())
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        no_responder_todo(g)
        self.assertTrue(az.zona.en_juego)
        self.assertEqual(g.state.jugadores[0].n_oro_total(""), 0)   # pago el Oro
        self.assertTrue(az.jugada_sin_coste_impreso)         # sigue siendo gratis
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 1)


# ======================================================================
# #211 Santa Diestra
# ======================================================================
class SantaDiestra211(PlantillaCartas):
    def _rival_juega_azazel(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        sd = en_mesa(g, 1, 211, Zone.RESERVA_ORO)
        az = colocar(g, 0, 133, Zone.MANO)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        return g, sd, az

    def test_c211_entrada_del_catalogo(self):
        e = self.assert_entrada(211, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)

    def test_c211_anula_una_carta_jugada_sin_pagar_su_coste(self):
        g, sd, az = self._rival_juega_azazel(30)
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertIn(Action.habilidad(sd.uid), g.acciones_legales(1))
        g.aplicar(Action.habilidad(sd.uid))
        no_responder_todo(g)
        self.assertIs(az.zona, Zone.CEMENTERIO)             # Anulada
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)

    def test_c211_el_coste_es_desterrar_este_oro(self):
        g, sd, az = self._rival_juega_azazel(31)
        g.aplicar(Action.habilidad(sd.uid))
        no_responder_todo(g)
        self.assertIs(sd.zona, Zone.DESTIERRO)

    def test_c211_no_se_ofrece_contra_una_jugada_que_paga_su_coste(self):
        g = montar(32)
        quitar_oro_de_prueba(g)
        sd = en_mesa(g, 1, 211, Zone.RESERVA_ORO)
        a = aliado(g, 0, 1, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(a.uid))
        # Santa Diestra no es una respuesta legal: no se abre ventana.
        self.assertFalse(g.elecciones)
        self.assertTrue(a.zona.en_juego)

    def test_c211_se_ofrece_contra_la_jugada_sin_coste_por_efecto(self):
        g = montar(33)
        quitar_oro_de_prueba(g)
        sd = en_mesa(g, 1, 211, Zone.RESERVA_ORO)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        jugar(g, 0, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertTrue(g.elecciones)
        self.assertIn(Action.habilidad(sd.uid), g.acciones_legales(1))
        g.aplicar(Action.habilidad(sd.uid))
        no_responder_todo(g)
        self.assertIs(a.zona, Zone.CEMENTERIO)


# ======================================================================
# #247 Nefandos
# ======================================================================
class Nefandos247(PlantillaCartas):
    def _jugar(self, g):
        n = colocar(g, 0, 247, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(n.uid))
        no_responder_todo(g)
        quitar_oro_de_prueba(g)
        return n

    def test_c247_entrada_del_catalogo(self):
        e = self.assert_entrada(247, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertTrue(e["programa"][0]["opcional"])

    def test_c247_etb_juega_un_aliado_de_coste_2_o_menos_sin_pagar(self):
        g = montar(40)
        quitar_oro_de_prueba(g)
        m = aliado(g, 0, 2, Zone.MANO)
        c = aliado(g, 0, 1, Zone.CEMENTERIO)
        caro = aliado(g, 0, 3, Zone.CEMENTERIO)
        c2 = aliado(g, 0, 2, Zone.CEMENTERIO)
        self._jugar(g)
        declarar(g)
        # ECL-021: la rama (mano o Cementerio) se declara en el Paso A
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "modo")
        g.aplicar(Action.elegir_opcion("cementerio"))
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")
        self.assertEqual(set(e.candidatos), {c.uid, c2.uid})   # no el de coste 3
        g.aplicar(Action.elegir_cartas((c.uid,)))
        no_responder_todo(g)
        self.assertTrue(c.zona.en_juego)
        self.assertTrue(c.jugada_sin_coste_impreso)
        self.assertIs(m.zona, Zone.MANO)
        self.assertIs(caro.zona, Zone.CEMENTERIO)

    def test_c247_etb_rama_mano_elige_en_el_paso_e(self):
        g = montar(45)
        quitar_oro_de_prueba(g)
        m = aliado(g, 0, 2, Zone.MANO)
        m2 = aliado(g, 0, 1, Zone.MANO)
        c = aliado(g, 0, 1, Zone.CEMENTERIO)
        self._jugar(g)
        declarar(g)
        g.aplicar(Action.elegir_opcion("mano"))
        self.assertEqual(g.elecciones[0].parametro, "carta_jugar")
        g.aplicar(Action.elegir_cartas((m.uid,)))
        no_responder_todo(g)
        self.assertTrue(m.zona.en_juego)
        self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_c247_etb_es_opcional(self):
        g = montar(41)
        quitar_oro_de_prueba(g)
        c = aliado(g, 0, 1, Zone.CEMENTERIO)
        self._jugar(g)
        declarar(g, usar=False)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertFalse(g.elecciones)

    def test_c247_etb_sin_candidatas_no_juega_nada(self):
        g = montar(42)
        quitar_oro_de_prueba(g)
        otro = colocar(g, 0, 247, Zone.CEMENTERIO)       # tiene Exhumar
        # Nefandos coste 3 no cumple coste 2 o menos: no es candidato.
        self._jugar(g)
        declarar(g)
        self.assertFalse(g.elecciones)
        self.assertIs(otro.zona, Zone.CEMENTERIO)


class Custodios245(PlantillaCartas):
    def test_c245_entrada_del_catalogo_tiene_el_etb(self):
        # Completa desde F3 etapa 8C-3 (activada de prevencion con Arma en juego).
        e = self.assert_entrada(245, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])

    def test_c245_etb_juega_un_arma_de_coste_2_o_menos_sin_pagar(self):
        from test_jugar_verbo import arma
        g = montar(43)
        quitar_oro_de_prueba(g)
        w = arma(g, 0, 2, Zone.CEMENTERIO)
        mano = arma(g, 0, 1, Zone.MANO)
        cu = colocar(g, 0, 245, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(cu.uid))
        no_responder_todo(g)
        quitar_oro_de_prueba(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "modo")          # rama en el Paso A
        g.aplicar(Action.elegir_opcion("cementerio"))
        no_responder_todo(g)
        self.assertTrue(w.zona.en_juego)
        self.assertTrue(w.jugada_sin_coste_impreso)
        self.assertIs(mano.zona, Zone.MANO)

    def test_c245_etb_es_opcional(self):
        from test_jugar_verbo import arma
        g = montar(44)
        quitar_oro_de_prueba(g)
        w = arma(g, 0, 1, Zone.CEMENTERIO)
        cu = colocar(g, 0, 245, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(cu.uid))
        no_responder_todo(g)
        declarar(g, usar=False)
        self.assertIs(w.zona, Zone.CEMENTERIO)


# ======================================================================
# #094 Juramento
# ======================================================================
class Juramento094(PlantillaCartas):
    def _jugar(self, g):
        j = colocar(g, 0, 94, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(j.uid))
        return j

    def test_c094_entrada_del_catalogo(self):
        e = self.assert_entrada(94, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertIn("resolucion_talisman", e)

    def test_c094_juega_un_aliado_de_coste_2_o_menos_desde_un_cementerio(self):
        g = montar(50)
        quitar_oro_de_prueba(g)
        propio = aliado(g, 0, 2, Zone.CEMENTERIO)
        ajeno = aliado(g, 1, 1, Zone.CEMENTERIO)
        caro = aliado(g, 0, 3, Zone.CEMENTERIO)
        j = self._jugar(g)
        # (sin ventana de respuesta: nadie puede responder)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")      # ECL-021: Paso A
        self.assertEqual(set(e.candidatos), {propio.uid, ajeno.uid})
        g.aplicar(Action.elegir_cartas((ajeno.uid,)))
        no_responder_todo(g)
        self.assertTrue(ajeno.zona.en_juego)
        self.assertTrue(ajeno.jugada_sin_coste_impreso)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.CEMENTERIO)
        self.assertIs(j.zona, Zone.CEMENTERIO)           # Talisman resuelto

    def test_c094_con_mar_de_azufre_el_aliado_no_se_juega(self):
        g = montar(51)
        quitar_oro_de_prueba(g)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        en_mesa(g, 1, 174, Zone.LINEA_APOYO)
        # 0 %: vetado (D7.5). ECL-021: el Aliado no es candidata del Paso A
        # y el Talisman no se puede jugar (umbral del 0 %).
        j = colocar(g, 0, 94, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        self.assertNotIn(Action.jugar(j.uid), g.acciones_legales())
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(j.zona, Zone.MANO)

    def test_c094_activada_desde_el_cementerio_destierra_y_busca(self):
        g = montar(52)
        quitar_oro_de_prueba(g)
        j = colocar(g, 0, 94, Zone.CEMENTERIO)
        g.state.oro_de_prueba(0)
        rival_antes = list(g.state.jugadores[1].castillo)
        acts = [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == j.uid]
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        self.assertIs(j.zona, Zone.DESTIERRO)             # coste: Desterrarlo
        self.assertEqual(g.state.jugadores[0].n_oro_total(""), 0)   # 1 Oro
        no_responder_todo(g)
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 2)
        # El filtro exige DOS NOMBRES DISTINTOS: las dos primeras candidatas
        # pueden compartir nombre (reimpresiones), asi que se busca un par
        # valido sin cambiar el resto de la comprobacion.
        elegidas = tuple(e.candidatos[:2])
        if (e.validador_eleccion is not None
                and not e.validador_eleccion(elegidas)):
            vistos: set = set()
            elegidas = []
            for uid in e.candidatos:
                inst = g._buscar_instancia(uid)
                nombre = g.state.nombre_de(inst) if inst is not None else uid
                if nombre in vistos:
                    continue
                vistos.add(nombre)
                elegidas.append(uid)
                if len(elegidas) == 2:
                    break
            elegidas = tuple(elegidas)
        g.aplicar(Action.elegir_cartas(elegidas))
        for uid in elegidas:
            carta = next(c for c in rival_antes if c.uid == uid)
            self.assertIs(carta.zona, Zone.DESTIERRO)

    def test_c094_activada_necesita_el_oro(self):
        g = montar(53)
        quitar_oro_de_prueba(g)
        j = colocar(g, 0, 94, Zone.CEMENTERIO)
        self.assertEqual([a for a in g.acciones_legales(0)
                          if a.tipo.name == "ACTIVAR_HABILIDAD"
                          and a.uid == j.uid], [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
