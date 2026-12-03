"""F3 etapa 8: cartas de «prevenir» conectadas (``datos/programas/F3_prevenir.json``).

Un test por cláusula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Catálogo
real; el efecto del oponente que se previene es un fixture inyectado en
``game.habilidades`` sobre la definición de #193 (Expulsar del Edén).

* #128 Hijo de la bestia y #008/#017/#035 Lucifer: completas.
* #022/#044 El Arca: parcial (solo la activada de prevención).
* #245 Custodios: completa desde 8C-3 (Barajar un Arma de la mano o en juego; ver test_cartas_F3_prevenir_8c3.py).
* F3 etapa 8B: #131 Lamec completa (prevenir un Oro puesto en juego, evento sin
  objeto carta) y #268 Jinete del Hambre parcial (prevenir que un Jinete salga
  del juego; ventana de evento de C4). ``Documentacion/jugabilidad/F3_etapa_8B.md``.
* Pendientes y su diseño: ``Documentacion/jugabilidad/F3_etapa_8.md``.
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
    aliado, arma, montar, quitar_oro_de_prueba,
)
from tests import test_talismanes_objetivos as O  # noqa: E402

P0, P1 = 0, 1


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def en_mesa(g, jugador, numero, zona):
    c = colocar(g, jugador, numero, zona)
    g.registrar_habilidades_de(c)
    return c


def oro_real(g, jugador, n=1):
    """``n`` Oros reales sin habilidad en la Reserva (nunca ``def_id`` < 0).

    Con el catalogo completo ya no queda ningun Oro SIN entrada: se toma una
    definicion inerte con ``definicion_libre`` (que la neutraliza en ESTA
    partida si hace falta), igual que el resto de fixtures.
    """
    d = definicion_libre(g, CardType.ORO)
    return [colocar(g, jugador, d.numero, Zone.RESERVA_ORO) for _ in range(n)]


def atacante(g, dueno=P0, *, verbo="destruir", filtro="aliado",
             programa=None, ranuras=None, **decl):
    """#193 en la Mano como efecto del oponente: «<verbo> una carta»."""
    x = colocar(g, dueno, 193, Zone.MANO)
    g.habilidades[x.def_id] = {"resolucion_talisman": {
        "objetivos_declaracion": ranuras if ranuras is not None
        else [O.ranura(filtro=filtro)],
        "programa": programa or [O.paso(verbo)], **decl}}
    oro_real(g, dueno)
    return x


def lanzar(g, x, *elegidas):
    """Juega el efecto y elige su objetivo."""
    g.aplicar(Action.jugar(x.uid))
    if g.elecciones and g.elecciones[0].tipo.value == "cartas":
        g.aplicar(Action.elegir_cartas(tuple(u.uid for u in elegidas)))


def activar(g, jugador, fuente, *, indice=None):
    acc = [a for a in g.acciones_legales(jugador)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
           and (indice is None or a.objetivo == indice)]
    return acc


def cerrar(g, limite=20):
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())
    raise AssertionError("ventana de respuesta sin cerrar")


def prevenidas(g):
    return [e.datos["objeto"] for e in eventos(g, "accion_prevenida")]


# ======================================================================
# #128 Hijo de la bestia
# ======================================================================
class Hijo128(PlantillaCartas):
    def _montar(self, seed, zona_hijo=Zone.LINEA_DEFENSA):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        hijo = en_mesa(g, P1, 128, zona_hijo)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g, hijo, a

    def test_c128_entrada_del_catalogo(self):
        e = self.assert_entrada(128, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertTrue(all(a["respuesta"] == {"categoria": "prevenir"}
                            for a in e["activadas"]))

    def test_c128_furia_es_palabra_clave_impresa(self):
        from myl.engine.keywords import KW_FURIA
        self.assertTrue(def_de(128).texto_flags & KW_FURIA)

    def test_c128_desterrarlo_en_juego_previene_a_un_aliado(self):
        g, hijo, a = self._montar(11)
        x = atacante(g)
        lanzar(g, x, a)
        acc = activar(g, P1, hijo, indice=0)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)          # no se destruyó
        self.assertIs(hijo.zona, Zone.DESTIERRO)           # su coste
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertEqual(len(cp(g, "CP-078")), 1)

    def test_c128_no_puede_prevenirse_a_si_mismo(self):
        """Su coste lo Destierra: no es candidato de su propia prevención."""
        g, hijo, a = self._montar(12)
        x = atacante(g)
        lanzar(g, x, hijo)                    # el efecto va contra el Hijo
        self.assertEqual(activar(g, P1, hijo, indice=0), [])

    def test_c128_pagar_un_oro_y_desterrarlo_de_la_mano(self):
        g, hijo, a = self._montar(13, Zone.MANO)
        oro_real(g, P1)
        x = atacante(g)
        lanzar(g, x, a)
        antes = g.state.jugadores[P1].n_oro_total("")
        acc = activar(g, P1, hijo, indice=1)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(hijo.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes - 1)

    def test_c128_desde_la_mano_exige_pagar_un_oro(self):
        g, hijo, a = self._montar(14, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, a)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), 0)
        self.assertEqual(activar(g, P1, hijo), [])

    def test_c128_desde_la_mano_no_se_ofrece_la_forma_en_juego(self):
        g, hijo, a = self._montar(15, Zone.MANO)
        oro_real(g, P1)
        x = atacante(g)
        lanzar(g, x, a)
        self.assertEqual(activar(g, P1, hijo, indice=0), [])

    def test_c128_solo_previene_aliados_en_juego(self):
        g, hijo, a = self._montar(16)
        t = en_mesa(g, P1, 202, Zone.LINEA_APOYO)          # un Tótem
        x = atacante(g, filtro="totem")
        lanzar(g, x, t)
        self.assertEqual(activar(g, P1, hijo), [])

    def test_c128_solo_contra_un_efecto_oponente(self):
        g, hijo, a = self._montar(17)
        propio = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        x = atacante(g, P1, ranuras=[O.ranura(de="propio", filtro="aliado")])
        lanzar(g, x, a)
        # El Hijo es del mismo jugador que el efecto: no es «efecto oponente».
        pend = g.elecciones[0] if g.elecciones else None
        while pend is not None and pend.tipo.value == "respuesta":
            if pend.jugador == P1:
                self.assertEqual(activar(g, P1, hijo), [])
            g.aplicar(Action.no_responder())
            pend = g.elecciones[0] if g.elecciones else None

    def test_c128_sin_efecto_sobre_cartas_no_se_ofrece(self):
        g, hijo, a = self._montar(18)
        x = atacante(g, programa=[{"v": "robar", "params": {"n": 1}}],
                     ranuras=[])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(activar(g, P1, hijo), [])

    def test_c128_consulta_pura(self):
        g, hijo, a = self._montar(19)
        x = atacante(g)
        lanzar(g, x, a)
        n = len(g.state.log.events)
        g.acciones_legales(P1)
        g.acciones_legales(P1)
        self.assertEqual(len(g.state.log.events), n)


# ======================================================================
# #022 / #044 El Arca
# ======================================================================
class Arca022(PlantillaCartas):
    def _montar(self, seed, numero=22):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        arca = en_mesa(g, P1, numero, Zone.LINEA_APOYO)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g, arca, a

    def test_c022_entrada_del_catalogo_es_parcial(self):
        e = self.assert_entrada(22, completo_carta=True)
        self.assertEqual([x["clave"] for x in e["activadas"]],
                         ["activada:arca_baraja_para_prevenir"])
        self.assertEqual(entrada_de(44)["activadas"], e["activadas"])

    def test_c022_barajarlo_previene_que_una_carta_sea_afectada(self):
        for numero in (22, 44):
            with self.subTest(numero=numero):
                g, arca, a = self._montar(21, numero)
                x = atacante(g)
                lanzar(g, x, a)
                acc = activar(g, P1, arca)
                self.assertEqual(len(acc), 1)
                g.aplicar(acc[0])
                cerrar(g)
                self.assertIs(a.zona, Zone.LINEA_DEFENSA)
                self.assertIs(arca.zona, Zone.CASTILLO)    # se barajó (coste)
                self.assertEqual(prevenidas(g), [a.uid])

    def test_c022_previene_a_cualquier_carta_no_solo_a_aliados(self):
        g, arca, a = self._montar(22)
        otro = en_mesa(g, P1, 202, Zone.LINEA_APOYO)
        x = atacante(g, filtro="totem")
        lanzar(g, x, otro)
        g.aplicar(activar(g, P1, arca)[0])
        cerrar(g)
        self.assertIs(otro.zona, Zone.LINEA_APOYO)

    def test_c022_no_se_protege_a_si_mismo(self):
        g, arca, a = self._montar(23)
        x = atacante(g, filtro="totem")
        lanzar(g, x, arca)
        self.assertEqual(activar(g, P1, arca), [])

    def test_c022_una_vez_por_turno(self):
        g, arca, a = self._montar(24)
        x = atacante(g)
        lanzar(g, x, a)
        g.aplicar(activar(g, P1, arca)[0])
        cerrar(g)
        self.assertEqual(activar(g, P1, arca), [])


# ======================================================================
# #245 Custodios (activada de prevencion)
# ======================================================================
class Custodios245(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        cu = en_mesa(g, P1, 245, Zone.LINEA_DEFENSA)
        propio = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g, cu, propio

    def test_c245_prevencion_baraja_un_arma_de_tu_mano(self):
        g, cu, propio = self._montar(32)
        w = arma(g, P1, 1, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, propio)
        acc = activar(g, P1, cu)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        self.assertIs(w.zona, Zone.CASTILLO)

    def test_c245_exige_un_arma_para_pagar(self):
        g, cu, propio = self._montar(33)
        x = atacante(g)
        lanzar(g, x, propio)
        self.assertEqual(activar(g, P1, cu), [])

    def test_c245_solo_protege_cartas_propias(self):
        g, cu, propio = self._montar(34)
        arma(g, P1, 1, Zone.MANO)
        ajeno = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        x = atacante(g, P1, ranuras=[O.ranura(de="rival", filtro="aliado")])
        lanzar(g, x, ajeno)
        # Los Aliados de P0 no son «una de tus cartas» para P1.
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            if g.elecciones[0].jugador == P1:
                self.assertEqual(activar(g, P1, cu), [])
            g.aplicar(Action.no_responder())

    def test_c245_una_vez_por_turno(self):
        g, cu, propio = self._montar(35)
        arma(g, P1, 1, Zone.MANO)
        arma(g, P1, 1, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, propio)
        g.aplicar(activar(g, P1, cu)[0])
        cerrar(g)
        y = atacante(g)
        lanzar(g, y, propio)
        self.assertEqual(activar(g, P1, cu), [])


# ======================================================================
# #008 / #017 / #035 Lucifer
# ======================================================================
class Lucifer008(PlantillaCartas):
    NUMEROS = (8, 17, 35)

    def _montar(self, seed, numero=8):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        luc = en_mesa(g, P1, numero, Zone.LINEA_DEFENSA)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g, luc, a

    def test_c008_entrada_del_catalogo(self):
        for n in self.NUMEROS:
            e = self.assert_entrada(n, completo_carta=True)
            self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(entrada_de(35)["activadas"],
                         entrada_de(8)["activadas"])

    def test_c008_exhumar_es_palabra_clave_impresa(self):
        from myl.engine.keywords import KW_EXHUMAR
        for n in self.NUMEROS:
            self.assertTrue(def_de(n).texto_flags & KW_EXHUMAR)

    def test_c008_descartar_una_carta_para_prevenir(self):
        for n in self.NUMEROS:
            with self.subTest(numero=n):
                g, luc, a = self._montar(41, n)
                carta = aliado(g, P1, 2, Zone.MANO)
                x = atacante(g)
                lanzar(g, x, a)
                acc = [q for q in activar(g, P1, luc)]
                self.assertEqual(len(acc), 1)       # solo el modo de respuesta
                g.aplicar(acc[0])
                cerrar(g)
                self.assertIs(a.zona, Zone.LINEA_DEFENSA)
                self.assertIs(carta.zona, Zone.CEMENTERIO)   # el descarte
                self.assertEqual(prevenidas(g), [a.uid])

    def test_c008_prevenir_exige_una_carta_que_descartar(self):
        g, luc, a = self._montar(42)
        x = atacante(g)
        lanzar(g, x, a)
        self.assertEqual(activar(g, P1, luc), [])

    def test_c008_prevenir_puede_proteger_a_la_propia_fuente(self):
        g, luc, a = self._montar(43)
        aliado(g, P1, 2, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, luc)
        self.assertEqual(len(activar(g, P1, luc)), 1)

    def test_c008_generar_un_oro_para_aliados(self):
        g, luc, a = self._montar(44)
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        g.state.tp = TP.VIGILIA_LIBRE
        carta = aliado(g, P1, 2, Zone.MANO)
        acc = activar(g, P1, luc)
        self.assertTrue(acc)
        modos = [q for q in acc if q.objetivo == 1]
        self.assertEqual(len(modos), 1)
        g.aplicar(modos[0])
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        gen = eventos(g, "oro_virtual_generado")
        self.assertEqual(len(gen), 1)
        self.assertEqual(gen[0].datos["filtro"], "Aliados")
        # Comparte el limite «una vez por turno» con el modo de prevencion.
        aliado(g, P1, 2, Zone.MANO)
        self.assertEqual([q for q in activar(g, P1, luc)
                          if q.objetivo in (0, 1)], [])

    def test_c008_juega_un_aliado_del_destierro_oponente(self):
        g, luc, a = self._montar(45)
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        g.state.tp = TP.VIGILIA_LIBRE
        victima = aliado(g, P0, 1, Zone.DESTIERRO)
        oro_real(g, P1, 1)
        mano = len(g.state.jugadores[P1].mano)
        castillo_rival = list(g.state.jugadores[P0].castillo)
        acc = [q for q in activar(g, P1, luc) if q.objetivo == 2]
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        cerrar(g)
        self.assertTrue(victima.zona.en_juego)
        self.assertEqual(victima.controller, P1)
        self.assertEqual([c.zona for c in castillo_rival[-2:]],
                         [Zone.DESTIERRO, Zone.DESTIERRO])   # fondo del Castillo
        self.assertEqual(len(g.state.jugadores[P1].mano), mano + 1)  # roba

    def test_c008_hasta_un_aliado_admite_no_jugar_ninguno(self):
        g, luc, a = self._montar(46)
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        g.state.tp = TP.VIGILIA_LIBRE
        mano = len(g.state.jugadores[P1].mano)
        acc = [q for q in activar(g, P1, luc) if q.objetivo == 2]
        self.assertEqual(len(acc), 1)         # sin Aliado en el Destierro
        g.aplicar(acc[0])
        cerrar(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano + 1)

    def test_c008_solo_una_vez_en_tu_turno(self):
        g, luc, a = self._montar(47)
        # Turno del rival (P0 activo): la activada «en tu turno» no se ofrece.
        self.assertEqual([q for q in activar(g, P1, luc)
                          if q.objetivo == 2], [])

    # #017 (texto «una carta») y #035 (reimpresion de #008): mismas clausulas.
    def _descartar(self, numero, seed):
        g, luc, a = self._montar(seed, numero)
        carta = aliado(g, P1, 2, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, a)
        g.aplicar(activar(g, P1, luc)[0])           # prevenir (Paso D)
        cerrar(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        g2, luc2, _ = self._montar(seed + 1, numero)
        g2.state.turno_de = g2.state.activo = P1
        g2.state.activo, g2.state.inactivo = P1, P0
        g2.state.tp = TP.VIGILIA_LIBRE
        aliado(g2, P1, 2, Zone.MANO)
        g2.aplicar([q for q in activar(g2, P1, luc2) if q.objetivo == 1][0])
        self.assertEqual(len(eventos(g2, "oro_virtual_generado")), 1)

    def _destierro(self, numero, seed):
        g3, luc3, _ = self._montar(seed, numero)
        g3.state.turno_de = g3.state.activo = P1
        g3.state.activo, g3.state.inactivo = P1, P0
        g3.state.tp = TP.VIGILIA_LIBRE
        mano = len(g3.state.jugadores[P1].mano)
        g3.aplicar([q for q in activar(g3, P1, luc3) if q.objetivo == 2][0])
        cerrar(g3)
        self.assertEqual(len(g3.state.jugadores[P1].mano), mano + 1)

    def test_c017_descartar_para_prevenir_o_generar_oro(self):
        self._descartar(17, 60)

    def test_c017_una_vez_en_tu_turno_destierra_y_roba(self):
        self._destierro(17, 62)

    def test_c035_descartar_para_prevenir_o_generar_oro(self):
        self._descartar(35, 70)

    def test_c035_una_vez_en_tu_turno_destierra_y_roba(self):
        self._destierro(35, 72)


# ======================================================================
# F3 etapa 8B: #131 Lamec (prevenir que un Oro sea puesto en juego)
# ======================================================================
def efecto_oro(g, dueno=P0, *, extra=()):
    """Efecto del oponente: «pon un Oro de tu mano en tu Oro Pagado» (+ extra)."""
    oro = colocar(g, dueno, definicion_libre(g, CardType.ORO).numero,
                  Zone.MANO)
    x = atacante(g, dueno, ranuras=[], programa=[
        {"v": "poner_en_oro_pagado",
         "params": {"carta": oro.uid, "desde": "mano"}}, *extra])
    return x, oro


class Lamec131Prevenir(PlantillaCartas):
    def _montar(self, seed, zona=Zone.MANO):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        lam = en_mesa(g, P1, 131, zona)
        oro_real(g, P1)
        return g, lam

    def test_c131_activada_en_el_catalogo(self):
        e = self.assert_entrada(131, completo_carta=True)
        (a,) = e["activadas"]
        self.assertEqual(a["zona"], ["mano", "cementerio"])
        self.assertEqual(a["respuesta"],
                         {"categoria": "prevenir",
                          "evento": "oro_puesto_en_juego"})
        self.assertEqual(a["coste"]["oro"], 1)

    def test_c131_pagar_un_oro_y_desterrarlo_de_la_mano_previene_el_oro(self):
        g, lam = self._montar(131)
        x, oro = efecto_oro(g, extra=[{"v": "robar", "params": {"n": 1}}])
        mano = len(g.state.jugadores[P0].mano)
        antes = g.state.jugadores[P1].n_oro_total("")
        lanzar(g, x)
        acc = activar(g, P1, lam)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertIs(oro.zona, Zone.MANO)               # el Oro no entró
        self.assertIs(lam.zona, Zone.DESTIERRO)           # su coste
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes - 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)  # -efecto +robo
        prev = eventos(g, "accion_prevenida")
        self.assertEqual([e.datos["evento"] for e in prev],
                         ["oro_puesto_en_juego"])
        self.assertEqual(len(cp(g, "CP-080")), 1)

    def test_c131_tambien_desde_el_cementerio(self):
        g, lam = self._montar(132, Zone.CEMENTERIO)
        x, oro = efecto_oro(g)
        lanzar(g, x)
        acc = activar(g, P1, lam)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(lam.zona, Zone.DESTIERRO)

    def test_c131_sin_prevencion_el_oro_entra(self):
        g, lam = self._montar(133)
        x, oro = efecto_oro(g)
        lanzar(g, x)
        cerrar(g)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(g, "accion_prevenida"), [])

    def test_c131_exige_pagar_un_oro(self):
        g = montar(134)
        quitar_oro_de_prueba(g)
        lam = en_mesa(g, P1, 131, Zone.MANO)
        x, oro = efecto_oro(g)
        lanzar(g, x)
        self.assertEqual(activar(g, P1, lam), [])

    def test_c131_no_se_ofrece_en_juego(self):
        """El texto solo la da desde la Mano o el Cementerio."""
        g, lam = self._montar(135, Zone.LINEA_DEFENSA)
        x, oro = efecto_oro(g)
        lanzar(g, x)
        self.assertEqual(activar(g, P1, lam), [])

    def test_c131_solo_contra_un_efecto_oponente(self):
        g, lam = self._montar(136)
        # El efecto es del propio dueño de Lamec (P1 activo): no es oponente.
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        x, oro = efecto_oro(g, P1)
        lanzar(g, x)
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            self.assertEqual(activar(g, P1, lam), [])
            g.aplicar(Action.no_responder())

    def test_c131_no_previene_un_efecto_que_no_pone_oro(self):
        g, lam = self._montar(137)
        x = atacante(g, programa=[{"v": "robar", "params": {"n": 1}}],
                     ranuras=[])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(activar(g, P1, lam), [])

    def test_c131_el_oro_de_turno_por_regla_no_se_previene(self):
        g, lam = self._montar(138)
        oro = colocar(g, P0, definicion_libre(g, CardType.ORO).numero,
                      Zone.MANO)
        g.state.tp = TP.PONER_ORO
        g.aplicar(Action.oro(oro.uid))
        self.assertFalse(g.elecciones)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c131_consulta_pura(self):
        g, lam = self._montar(139)
        x, oro = efecto_oro(g)
        lanzar(g, x)
        n = len(g.state.log.events)
        g.acciones_legales(P1)
        g.acciones_legales(P1)
        self.assertEqual(len(g.state.log.events), n)


# ======================================================================
# F3 etapa 8B: #268 Jinete del Hambre (parcial: prevenir que un Jinete salga)
# ======================================================================
def jinete_aliado(g, jugador, nombre="Jinete de la Guerra",
                  zona=Zone.LINEA_DEFENSA):
    d = next(d for d in DB.all() if d.nombre == nombre)
    return colocar(g, jugador, d.numero, zona)


class JineteHambre268(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        h = en_mesa(g, P1, 268, Zone.LINEA_DEFENSA)
        carta = aliado(g, P1, 2, Zone.MANO)
        j = jinete_aliado(g, P1)
        return g, h, carta, j

    def test_c268_entrada_parcial_con_los_dos_modos(self):
        e = self.assert_entrada(268, completo_carta=True)
        (a,) = e["activadas"]
        prevenir, robar = a["opciones"]
        self.assertEqual(prevenir["id"], "prevenir")
        self.assertEqual(prevenir["respuesta"],
                         {"categoria": "prevenir", "evento": "salir_del_juego"})
        self.assertEqual(prevenir["objetivos_declaracion"][0]["filtro"],
                         "jinete")
        self.assertEqual(robar["id"], "robar")
        self.assertNotIn("respuesta", robar)
        # «además» está en ambos modos (ECL-024, decisión 1 del usuario)
        for modo in (prevenir, robar):
            ultimo = modo["programa"][-1]
            self.assertEqual(ultimo["op"], "si")
            self.assertEqual(ultimo["condicion"]["t"], "controlas_otro")
            self.assertEqual(ultimo["entonces"][0]["params"]["a"], "rival")

    def test_c268_exhumar_e_indestructible_son_palabras_clave_impresas(self):
        from myl.engine.keywords import KW_EXHUMAR, KW_INDESTRUCTIBLE
        flags = def_de(268).texto_flags
        self.assertTrue(flags & KW_EXHUMAR)
        self.assertTrue(flags & KW_INDESTRUCTIBLE)

    def test_c268_desterrar_una_carta_de_la_mano_previene_la_salida_de_un_jinete(self):
        g, h, carta, j = self._montar(268)
        x = atacante(g, filtro="jinete")
        lanzar(g, x, j)
        acc = activar(g, P1, h)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        cerrar(g)
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)           # sigue en juego
        self.assertIs(carta.zona, Zone.DESTIERRO)           # coste
        self.assertEqual(prevenidas(g), [j.uid])
        evs = [e.datos["evento"] for e in eventos(g, "accion_prevenida")]
        self.assertEqual(evs, ["salir_del_juego"])

    def test_c268_no_previene_a_quien_no_es_jinete(self):
        g, h, carta, j = self._montar(269)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = atacante(g)
        lanzar(g, x, a)
        self.assertEqual(activar(g, P1, h), [])

    def test_c268_previene_la_destruccion_de_combate_de_un_jinete(self):
        g, h, carta, j = self._montar(270)
        g.primer_turno = False
        g.state.turno = 2
        at = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        at.turno_entrada_juego = 0
        at.fuerza_mod = 3 - g.db.get(at.def_id).fuerza
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([at.uid]))
        g.auto_avanzar()
        g.aplicar(next(a for a in g.acciones_legales(P1)
                       if a.tipo.name == "DECLARAR_BLOQUEO"
                       and a.pares == ((j.uid, at.uid),)))
        g.auto_avanzar()
        while g.state.tp is TP.GUERRA_TALISMANES:
            g.aplicar(Action.pasar())
            g.auto_avanzar()
        self.assertEqual(g.elecciones[0].jugador, P1)        # defensor primero
        acc = activar(g, P1, h)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        cerrar(g)
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(cp(g, "CP-079")), 1)

    # -- ECL-024: modo Robar y «además tu oponente Descarta una carta» --------
    def _propio_turno(self, g):
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        g.state.tp = TP.VIGILIA_LIBRE

    def _fodder(self, g):
        """La única carta que el oponente puede Descartar."""
        return aliado(g, P0, 1, Zone.MANO)

    def _robar(self, g, h, carta):
        modos = [q for q in activar(g, P1, h) if q.objetivo == 1]
        self.assertEqual(len(modos), 1)
        g.aplicar(modos[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        cerrar(g)

    def test_c268_modo_robar_una_carta(self):
        g, h, carta, j = self._montar(273)
        self._propio_turno(g)
        g.state.jugadores[P1].zona(Zone.LINEA_DEFENSA).remove(j)   # sin otro Jinete
        fodder = self._fodder(g)
        mano = len(g.state.jugadores[P1].mano)
        self._robar(g, h, carta)
        self.assertIs(carta.zona, Zone.DESTIERRO)            # el coste
        self.assertEqual(len(g.state.jugadores[P1].mano), mano - 1 + 1)
        self.assertEqual(len(eventos(g, "robar")), 1)
        self.assertIs(fodder.zona, Zone.MANO)                # sin otro Jinete

    def test_c268_modo_robar_ademas_el_oponente_descarta_con_otro_jinete(self):
        g, h, carta, j = self._montar(274)
        self._propio_turno(g)
        fodder = self._fodder(g)
        self._robar(g, h, carta)
        self.assertEqual(len(eventos(g, "robar")), 1)
        self.assertIs(fodder.zona, Zone.CEMENTERIO)          # P0 descartó

    def test_c268_modo_robar_otro_jinete_excluye_a_la_propia_carta(self):
        """Un único Jinete en juego, el propio #268: no es «otro»."""
        g, h, carta, j = self._montar(275)
        self._propio_turno(g)
        g.state.jugadores[P1].zona(Zone.LINEA_DEFENSA).remove(j)
        fodder = self._fodder(g)
        self._robar(g, h, carta)
        self.assertIs(fodder.zona, Zone.MANO)

    def test_c268_modo_prevenir_ademas_el_oponente_descarta(self):
        g, h, carta, j = self._montar(276)
        fodder = self._fodder(g)
        x = atacante(g, filtro="jinete")
        lanzar(g, x, j)
        g.aplicar(activar(g, P1, h)[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        cerrar(g)
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)            # prevenido
        self.assertIs(fodder.zona, Zone.CEMENTERIO)          # además descarta
        self.assertEqual(prevenidas(g), [j.uid])

    def test_c268_modo_prevenir_sin_otro_jinete_no_descarta(self):
        """El Jinete protegido es el propio #268: no hay «otro»."""
        g, h, carta, j = self._montar(277)
        g.state.jugadores[P1].zona(Zone.LINEA_DEFENSA).remove(j)
        fodder = self._fodder(g)
        x = atacante(g, verbo="desterrar", filtro="jinete")
        lanzar(g, x, h)
        g.aplicar(activar(g, P1, h)[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        cerrar(g)
        self.assertIs(h.zona, Zone.LINEA_DEFENSA)
        self.assertIs(fodder.zona, Zone.MANO)

    def test_c268_prevencion_sin_efecto_el_descarte_se_resuelve_igual(self):
        """No cuenta para el umbral y no depende de la prevención (ECL-024)."""
        g, h, carta, j = self._montar(278)
        g.modo_ventana_respuesta = "siempre"
        k = jinete_aliado(g, P1)                    # un tercer Jinete
        fodder = self._fodder(g)
        x = atacante(g, filtro="jinete")
        lanzar(g, x, j)
        cerrar_hasta_p1 = 0
        while (g.elecciones and g.elecciones[0].tipo.value == "respuesta"
               and g.elecciones[0].jugador != P1 and cerrar_hasta_p1 < 5):
            g.aplicar(Action.no_responder())
            cerrar_hasta_p1 += 1
        g.aplicar(activar(g, P1, h)[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        # El Jinete protegido sale del juego antes del Paso E de #268.
        g.state.mover(j, Zone.CEMENTERIO, razon="fixture")
        cerrar(g)
        self.assertTrue(eventos(g, "prevencion_sin_efecto"))   # sin efecto
        self.assertEqual(prevenidas(g), [])
        self.assertIs(fodder.zona, Zone.CEMENTERIO)          # k sigue en juego

    def test_c268_otro_jinete_se_comprueba_al_resolver(self):
        """Si el otro Jinete ya no está al llegar a la frase, no hay descarte."""
        g, h, carta, j = self._montar(279)
        g.modo_ventana_respuesta = "siempre"
        fodder = self._fodder(g)
        x = atacante(g, filtro="jinete")
        lanzar(g, x, j)
        guardia = 0
        while (g.elecciones and g.elecciones[0].tipo.value == "respuesta"
               and g.elecciones[0].jugador != P1 and guardia < 5):
            g.aplicar(Action.no_responder())
            guardia += 1
        g.aplicar(activar(g, P1, h)[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        g.state.mover(j, Zone.CEMENTERIO, razon="fixture")   # era el único otro
        cerrar(g)
        self.assertIs(fodder.zona, Zone.MANO)

    def test_c268_una_vez_por_turno(self):
        g, h, carta, j = self._montar(271)
        aliado(g, P1, 2, Zone.MANO)
        x = atacante(g, filtro="jinete")
        lanzar(g, x, j)
        g.aplicar(activar(g, P1, h)[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        cerrar(g)
        y = atacante(g, filtro="jinete")
        lanzar(g, y, j)
        self.assertEqual(activar(g, P1, h), [])

    def test_c268_exige_una_carta_en_la_mano(self):
        g, h, carta, j = self._montar(272)
        g.state.jugadores[P1].mano.remove(carta)
        x = atacante(g, filtro="jinete")
        lanzar(g, x, j)
        self.assertEqual(activar(g, P1, h), [])


# ======================================================================
# ECL-024: #276 / #291 Colapso Global
# ======================================================================
def mirar_mano_rival():
    return {"v": "mirar", "params": {"zona": "mano", "de": "rival",
                                     "todas": True}}


def buscar_paso(origen=None, destino="mano"):
    params = {"n": 1, "destino": destino, "castillo": "rival"}
    if origen is not None:
        params["origen"] = origen
    return {"v": "buscar", "params": params}


class Colapso276(PlantillaCartas):
    NUMEROS = (276, 291)

    def _montar(self, seed, numero=276, pasos=None, oro=True, otra_carta=True):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        col = en_mesa(g, P1, numero, Zone.MANO)
        otra = aliado(g, P1, 2, Zone.MANO) if otra_carta else None
        if oro:
            oro_real(g, P1)
        x = atacante(g, programa=pasos or [mirar_mano_rival(),
                                           {"v": "robar", "params": {"n": 1}}],
                     ranuras=[])
        return g, col, otra, x

    def _ofrecidas(self, g, col):
        """Acciones del Paso D de P1 que juegan Colapso."""
        return [a for a in g.acciones_legales(P1)
                if a.tipo.name == "JUGAR_CARTA" and a.uid == col.uid]

    def test_c276_entrada_del_catalogo(self):
        from myl.engine.datos import costes_alternativos as CA
        for n in self.NUMEROS:
            e = self.assert_entrada(n, completo_carta=True)
            r = e["resolucion_talisman"]
            self.assertEqual(r["respuesta"], {
                "categoria": "prevenir", "evento": "mirar_mano_o_buscar"})
            self.assertEqual([p["v"] for p in r["programa"]],
                             ["prevenir", "robar"])
            alt = CA.alternativo_de(def_de(n))
            self.assertEqual(alt["accion"], "desterrar")
            self.assertEqual(alt["zona"], "Mano")
            self.assertEqual(CA.condicion_ventana_de(def_de(n)),
                             ("mirar_mano", "buscar_castillo"))

    def test_c276_segunda_frase_previene_la_mirada_y_roba_una_carta(self):
        for n in self.NUMEROS:
            with self.subTest(numero=n):
                g, col, otra, x = self._montar(280 + n, n)
                mano = len(g.state.jugadores[P1].mano)
                g.aplicar(Action.jugar(x.uid))
                g.aplicar(Action.jugar(col.uid))             # pagando 1 Oro
                cerrar(g)
                prev = eventos(g, "accion_prevenida")
                self.assertEqual([e.datos["evento"] for e in prev],
                                 ["mirar_mano_o_buscar"])
                self.assertEqual(len(cp(g, "CP-080")), 1)
                # -Colapso (jugada) +1 carta robada por Colapso
                self.assertEqual(len(g.state.jugadores[P1].mano), mano)
                self.assertIs(col.zona, Zone.CEMENTERIO)
                self.assertFalse(g.elecciones)

    def test_c276_previene_todas_las_miradas_y_busquedas_del_efecto(self):
        pasos = [mirar_mano_rival(), buscar_paso("castillo_rival"),
                 buscar_paso("cementerio_rival"), mirar_mano_rival()]
        g, col, otra, x = self._montar(290, 276, pasos)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(col.uid))
        cerrar(g)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 4)
        self.assertEqual(eventos(g, "barajar_castillo"), [])
        self.assertFalse(g.elecciones)

    def test_c276_primera_frase_via_gratuita_desterrando_otra_carta(self):
        for n in self.NUMEROS:
            with self.subTest(numero=n):
                g, col, otra, x = self._montar(300 + n, n, oro=False)
                antes = g.state.jugadores[P1].n_oro_total("")
                g.aplicar(Action.jugar(x.uid))
                ofrecidas = self._ofrecidas(g, col)
                self.assertEqual(ofrecidas, [Action.jugar(
                    col.uid, sin_coste=True, seleccion_coste=(otra.uid,))])
                g.aplicar(ofrecidas[0])
                cerrar(g)
                self.assertIs(otra.zona, Zone.DESTIERRO)     # el coste
                self.assertIs(col.zona, Zone.CEMENTERIO)     # resuelto
                self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes)
                self.assertEqual(
                    g.state.jugadores[P1].jugadas_sin_coste_este_turno, 1)
                self.assertEqual(len(cp(g, "CP-066")), 1)
                self.assertEqual(len(eventos(g, "jugada_sin_coste")), 1)
                self.assertEqual(len(eventos(g, "accion_prevenida")), 1)

    def test_c276_via_gratuita_contra_buscar_en_un_castillo(self):
        for origen in (None, "castillo_rival", "castillo_propio"):
            with self.subTest(origen=origen):
                g, col, otra, x = self._montar(
                    320, 276, [buscar_paso(origen)], oro=False)
                g.aplicar(Action.jugar(x.uid))
                self.assertEqual(len(self._ofrecidas(g, col)), 1)

    def test_c276_via_gratuita_no_contra_buscar_en_otra_zona_pero_si_pagando(self):
        g, col, otra, x = self._montar(
            321, 276, [buscar_paso("cementerio_rival")])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [Action.jugar(col.uid)])
        g.aplicar(Action.jugar(col.uid))
        cerrar(g)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 1)
        self.assertIs(otra.zona, Zone.MANO)                  # nada desterrado

    def test_c276_busqueda_con_zonas_alternativas_solo_pagando(self):
        """La zona se elige después (Castillo o Cementerio): sin certeza en el
        Paso D no hay vía gratuita (conservador, ECL-024 / E.COLAPSO)."""
        paso = {"v": "buscar", "params": {
            "n": 1, "destino": "mano", "castillo": "rival",
            "zonas_extra": ["cementerio"]}}
        g, col, otra, x = self._montar(322, 276, [paso])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [Action.jugar(col.uid)])

    def test_c276_sin_otra_carta_en_la_mano_no_hay_via_gratuita(self):
        """La propia Colapso no puede ser la carta desterrada."""
        g, col, otra, x = self._montar(323, 276, oro=False, otra_carta=False)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [])

    def test_c276_con_mar_de_azufre_solo_se_juega_pagando(self):
        g, col, otra, x = self._montar(324, 276)
        en_mesa(g, P0, 174, Zone.LINEA_APOYO)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [Action.jugar(col.uid)])

    def test_c276_la_carta_a_desterrar_se_elige_y_no_se_sustituye(self):
        g, col, otra, x = self._montar(325, 276, oro=False)
        otra2 = aliado(g, P1, 1, Zone.MANO)
        g.aplicar(Action.jugar(x.uid))
        ofrecidas = self._ofrecidas(g, col)
        self.assertEqual(
            sorted(a.uids for a in ofrecidas),
            sorted([(otra.uid,), (otra2.uid,)]))
        antes = (otra.zona, otra2.zona, len(g.state.log.events))
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(col.uid, sin_coste=True))     # sin elegir
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(col.uid, sin_coste=True,
                                   seleccion_coste=(col.uid,)))  # a sí misma
        self.assertEqual((otra.zona, otra2.zona, len(g.state.log.events)),
                         antes)                           # nada cambió
        g.aplicar(Action.jugar(col.uid, sin_coste=True,
                               seleccion_coste=(otra2.uid,)))
        cerrar(g)
        self.assertIs(otra2.zona, Zone.DESTIERRO)
        self.assertIs(otra.zona, Zone.MANO)

    def test_c276_no_se_ofrece_contra_un_efecto_que_no_mira_ni_busca(self):
        g, col, otra, x = self._montar(
            326, 276, [{"v": "robar", "params": {"n": 1}}])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [])

    def test_c276_no_se_ofrece_contra_mirar_un_castillo(self):
        g, col, otra, x = self._montar(327, 276, [
            {"v": "mirar", "params": {"zona": "castillo", "de": "rival"}}])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [])

    def test_c276_no_se_ofrece_contra_un_efecto_que_no_puede_ser_prevenido(self):
        """ECL-009 D10 (#278/#295): ni gratis ni pagando."""
        g, col, otra, x = self._montar(328, 276)
        g.habilidades[x.def_id]["resolucion_talisman"][
            "inmunidades"] = ["prevenir"]
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [])

    def test_c276_no_se_ofrece_contra_un_efecto_propio(self):
        g = montar(329)
        quitar_oro_de_prueba(g)
        col = en_mesa(g, P0, 276, Zone.MANO)
        aliado(g, P0, 2, Zone.MANO)
        oro_real(g, P0)
        x = atacante(g, programa=[mirar_mano_rival()], ranuras=[])
        g.aplicar(Action.jugar(x.uid))
        while (g.elecciones and g.elecciones[0].tipo.value == "respuesta"):
            self.assertEqual(
                [a for a in g.acciones_legales(g.elecciones[0].jugador)
                 if a.uid == col.uid], [])
            g.aplicar(Action.no_responder())

    def test_c276_solo_se_juega_como_respuesta(self):
        g, col, otra, x = self._montar(330, 276)
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        self.assertEqual(self._ofrecidas(g, col), [])

    def test_c276_la_via_gratuita_cuenta_para_el_cupo_de_tablas(self):
        """#116 limita las jugadas sin pagar su coste (cupo del turno)."""
        g, col, otra, x = self._montar(331, 276, oro=False)
        g.state.jugadores[P1].jugadas_sin_coste_este_turno = 1
        en_mesa(g, P0, 116, Zone.LINEA_APOYO)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [])

    # -- #291 es reimpresión de #276: mismas cláusulas, número propio -------
    def test_c291_segunda_frase_previene_y_roba(self):
        g, col, otra, x = self._montar(340, 291)
        mano = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(col.uid))
        cerrar(g)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano)

    def test_c291_primera_frase_via_gratuita(self):
        g, col, otra, x = self._montar(341, 291, oro=False)
        g.aplicar(Action.jugar(x.uid))
        (gratis,) = self._ofrecidas(g, col)
        self.assertTrue(gratis.sin_coste)
        g.aplicar(gratis)
        cerrar(g)
        self.assertIs(otra.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 1)

    def test_c291_no_hay_via_gratuita_contra_una_busqueda_en_otra_zona(self):
        g, col, otra, x = self._montar(
            342, 291, [buscar_paso("cementerio_rival")])
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(self._ofrecidas(g, col), [Action.jugar(col.uid)])

    def test_c276_consulta_pura(self):
        g, col, otra, x = self._montar(332, 276)
        g.aplicar(Action.jugar(x.uid))
        n = len(g.state.log.events)
        rng = g.rng.getstate()
        g.acciones_legales(P1)
        g.acciones_legales(P1)
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(g.rng.getstate(), rng)


if __name__ == "__main__":
    unittest.main()
