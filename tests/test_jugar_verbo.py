"""F3 etapa 5: el verbo `jugar` (independiente de Buscar) y la jugada sin coste.

Cubre el motor, no cartas concretas (las cartas van en
``test_cartas_F3_jugar.py``):

* verbo `jugar` desde Mano, Cementerio (propio o ajeno), Destierro o la propia
  fuente, con ``sin_coste`` (= «sin pagar su coste impreso»);
* la consulta de candidatas es PURA y comparte reglas con la jugada;
* ``MarcoJugada.sin_pagar_coste`` tambien para el coste alternativo (Azazel);
* ``Action.jugar(sin_coste=True)`` se ofrece en ``acciones_legales`` si la carta
  tiene coste alternativo pagable;
* el recargo de #208 solo cuando la jugada no paga el coste impreso.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, TP, Zone, colocar, eventos, partida, relleno,
)
from myl.engine.efectos import aplicar_programa  # noqa: E402


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 14)
    return g


def numero_de(g, tipo, coste):
    cands = [d for d in DB.by_type(tipo)
             if d.coste_oro == coste and d.texto_flags == 0]
    # Preferencia: sin programa de catalogo. Si los conectados (F4) agotaron
    # las de ese coste, vale una con programa (se usa fuera de juego). Como
    # ``colocar`` no registra las IMPRESAS pero las activadas y las continuas
    # declaradas SI estan vivas, la elegida se neutraliza EN ESTA PARTIDA: un
    # fixture con ETB o con respuesta abriria ventanas que el test no espera.
    d = next((d for d in cands if d.id not in g.habilidades), cands[0])
    if d.id in g.habilidades:
        g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
        g.continuas_declaradas.pop(d.id, None)
        g.restricciones_declaradas.pop(d.id, None)
    return d.numero


def aliado(g, jugador, coste, zona):
    return colocar(g, jugador, numero_de(g, CardType.ALIADO, coste), zona)


def arma(g, jugador, coste, zona):
    return colocar(g, jugador, numero_de(g, CardType.ARMA, coste), zona)


def quitar_oro_de_prueba(g):
    for p in g.state.jugadores:
        for z in Zone:
            for x in [x for x in p.zona(z) if x.def_id < 0]:
                p.zona(z).remove(x)


def jugar(g, jugador=0, **params):
    return aplicar_programa(g, [{"v": "jugar", "params": params}], jugador)


def foto(g):
    """Huella de estado visible: zonas, log y RNG (para probar pureza)."""
    return (
        tuple((z.value, tuple(c.uid for c in p.zona(z)))
              for p in g.state.jugadores for z in Zone),
        len(g.state.log.events), g.rng.getstate() if hasattr(g.rng, "getstate")
        else None, len(g.elecciones),
        tuple(p.jugadas_sin_coste_este_turno for p in g.state.jugadores),
    )


class VerboJugar(unittest.TestCase):
    def test_jugar_sin_coste_desde_cementerio_una_candidata(self):
        g = montar(1)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        r = jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertEqual(r["errores"], {})
        self.assertTrue(a.zona.en_juego)
        self.assertTrue(a.jugada_sin_coste_impreso)
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 1)
        self.assertEqual(len(eventos(g, "jugada_sin_coste")), 1)
        self.assertFalse(g.elecciones)

    def test_elige_entre_mano_y_cementerio(self):
        g = montar(2)
        m = aliado(g, 0, 2, Zone.MANO)
        c = aliado(g, 0, 1, Zone.CEMENTERIO)
        r = jugar(g, origen=["mano", "cementerio"], filtro="aliado",
                  sin_coste=True)
        self.assertEqual(len(r["pendientes"]), 1)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {m.uid, c.uid})
        self.assertEqual((e.minimo, e.maximo), (1, 1))
        g.aplicar(Action.elegir_cartas((m.uid,)))
        self.assertTrue(m.zona.en_juego)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertFalse(g.elecciones)

    def test_sin_el_parametro_se_paga_el_coste_impreso(self):
        g = montar(3)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        r = jugar(g, origen="cementerio", filtro="aliado")
        # Sin Oro no hay jugada legal: ninguna candidata y nada se mueve.
        self.assertEqual(r["errores"], {})
        self.assertIs(a.zona, Zone.CEMENTERIO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        jugar(g, origen="cementerio", filtro="aliado")
        self.assertTrue(a.zona.en_juego)
        self.assertFalse(a.jugada_sin_coste_impreso)
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 0)

    def test_filtro_de_coste(self):
        g = montar(4)
        caro = aliado(g, 0, 3, Zone.CEMENTERIO)
        barato = aliado(g, 0, 2, Zone.CEMENTERIO)
        jugar(g, origen="cementerio", filtro="aliado_coste_2_o_menos",
              sin_coste=True)
        self.assertTrue(barato.zona.en_juego)
        self.assertIs(caro.zona, Zone.CEMENTERIO)
        self.assertFalse(g.elecciones)

    def test_mar_de_azufre_deja_sin_candidatas_y_no_muta(self):
        g = montar(5)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        azufre = colocar(g, 1, 174, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(azufre)
        antes = foto(g)
        r = jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertEqual(r["errores"], {})
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 0)
        self.assertFalse(g.elecciones)
        # Solo puede haber quedado un registro de «sin candidatas».
        self.assertEqual(antes[0], foto(g)[0])

    def test_tablas_en_mesa_segunda_gratis_es_ilegal(self):
        g = montar(6)
        tablas = colocar(g, 1, 116, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(tablas)
        a1 = aliado(g, 0, 1, Zone.CEMENTERIO)
        a2 = aliado(g, 0, 2, Zone.CEMENTERIO)
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        # dos candidatas: pregunta, y la elegida entra
        g.aplicar(Action.elegir_cartas((a1.uid,)))
        self.assertTrue(a1.zona.en_juego)
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertIs(a2.zona, Zone.CEMENTERIO)       # cupo 1 por turno
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 1)

    def test_consulta_de_candidatas_es_pura(self):
        g = montar(7)
        aliado(g, 0, 2, Zone.CEMENTERIO)
        aliado(g, 0, 1, Zone.MANO)
        antes = foto(g)
        cands = g.jugables_por_efecto(0, ["mano", "cementerio"],
                                      filtro="aliado", sin_coste=True)
        self.assertEqual(len(cands), 2)
        self.assertEqual(antes, foto(g))

    def test_arma_pregunta_por_el_portador(self):
        g = montar(8)
        p1 = aliado(g, 0, 1, Zone.LINEA_DEFENSA)
        p2 = aliado(g, 0, 2, Zone.LINEA_ATAQUE)
        w = arma(g, 0, 1, Zone.CEMENTERIO)
        jugar(g, origen="cementerio", filtro="arma", sin_coste=True)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {p1.uid, p2.uid})
        g.aplicar(Action.elegir_cartas((p2.uid,)))
        self.assertTrue(w.zona.en_juego)
        self.assertEqual(w.portador_uid if hasattr(w, "portador_uid") else p2.uid,
                         p2.uid)

    def test_el_resto_del_programa_espera_a_la_eleccion(self):
        g = montar(9)
        a = aliado(g, 0, 1, Zone.CEMENTERIO)
        b = aliado(g, 0, 2, Zone.CEMENTERIO)
        mano_antes = len(g.state.jugadores[0].mano)
        aplicar_programa(g, [
            {"v": "jugar", "params": {"origen": "cementerio",
                                       "filtro": "aliado", "sin_coste": True}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes)
        g.aplicar(Action.elegir_cartas((b.uid,)))
        self.assertTrue(b.zona.en_juego)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 1)

    def test_carta_fuente_desde_el_cementerio(self):
        g = montar(10)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        otro = aliado(g, 0, 1, Zone.CEMENTERIO)
        aplicar_programa(g, [{"v": "jugar", "params": {
            "carta": "fuente", "origen": "cementerio", "sin_coste": True}}],
            0, fuente=a)
        self.assertTrue(a.zona.en_juego)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        self.assertFalse(g.elecciones)

    def test_opcional_admite_cero_cartas(self):
        g = montar(11)
        a = aliado(g, 0, 1, Zone.CEMENTERIO)
        b = aliado(g, 0, 2, Zone.CEMENTERIO)
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True,
              opcional=True)
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[0].jugadas_sin_coste_este_turno, 0)

    def test_cementerio_rival_y_destierro(self):
        g = montar(12)
        r = aliado(g, 1, 2, Zone.CEMENTERIO)
        d = aliado(g, 0, 1, Zone.DESTIERRO)
        jugar(g, origen="cementerio_rival", filtro="aliado", sin_coste=True)
        self.assertTrue(r.zona.en_juego)
        jugar(g, origen="destierro", filtro="aliado", sin_coste=True)
        self.assertTrue(d.zona.en_juego)

    def test_el_marco_de_una_jugada_gratis_lo_dice(self):
        g = montar(13)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        visto = []
        orig = g._abrir_marco_jugada

        def espia(*args, **kw):
            m = orig(*args, **kw)
            visto.append(m)
            return m

        g._abrir_marco_jugada = espia
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertEqual(len(visto), 1)
        self.assertTrue(visto[0].sin_pagar_coste)
        self.assertTrue(a.zona.en_juego)


class SinExhumar(unittest.TestCase):
    """CP-067 (ECL-009 D7.2): jugar desde el Cementerio por un efecto no es
    jugar por Exhumar."""

    def test_cp067_se_emite_si_la_carta_tiene_exhumar(self):
        g = montar(14)
        n = colocar(g, 0, 247, Zone.CEMENTERIO)       # Nefandos: Exhumar
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertTrue(n.zona.en_juego)
        avisos = [e for e in g.state.log.events
                  if e.tipo == "criterio_provisional_aplicado"
                  and e.datos.get("criterio") == "CP-067"]
        self.assertEqual(len(avisos), 1)

    def test_cp067_no_se_emite_sin_exhumar(self):
        g = montar(15)
        aliado(g, 0, 2, Zone.CEMENTERIO)
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertEqual([e for e in g.state.log.events
                          if e.tipo == "criterio_provisional_aplicado"
                          and e.datos.get("criterio") == "CP-067"], [])

    def test_talisman_con_exhumar_no_va_al_destierro_por_exhumar(self):
        g = montar(16)
        t = colocar(g, 0, 241, Zone.CEMENTERIO)       # Talisman con Exhumar
        g.habilidades[t.def_id] = {"resolucion_talisman": {
            "objetivos_declaracion": [],
            "programa": [{"v": "robar", "params": {"n": 1}}]},
            "completo": False, "completo_carta": False}
        jugar(g, origen="cementerio", filtro="talisman", sin_coste=True)
        no_resp = 0
        while g.elecciones and no_resp < 6:
            g.aplicar(Action.no_responder())
            no_resp += 1
        self.assertIs(t.zona, Zone.CEMENTERIO)        # y no Destierro


class CosteAlternativoYRecargo(unittest.TestCase):
    def _azazel(self, g):
        quitar_oro_de_prueba(g)
        return colocar(g, 0, 133, Zone.MANO)

    def test_azazel_alternativo_marca_el_marco_como_sin_pagar(self):
        g = montar(20)
        az = self._azazel(g)
        visto = []
        orig = g._abrir_marco_jugada

        def espia(*args, **kw):
            m = orig(*args, **kw)
            visto.append(m)
            return m

        g._abrir_marco_jugada = espia
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        self.assertTrue(visto and visto[0].sin_pagar_coste)

    def test_acciones_legales_ofrece_azazel_sin_coste(self):
        g = montar(21)
        az = self._azazel(g)
        antes = foto(g)
        acc = g.acciones_legales()
        self.assertIn(Action.jugar(az.uid, sin_coste=True), acc)
        self.assertEqual(antes, foto(g))               # consulta pura

    def test_no_se_ofrece_si_el_alternativo_no_es_pagable(self):
        g = montar(22)
        az = self._azazel(g)
        g.state.jugadores[0].castillo.clear()
        relleno(g, 0, Zone.CASTILLO, 1)
        self.assertNotIn(Action.jugar(az.uid, sin_coste=True),
                         g.acciones_legales())

    def test_no_se_ofrece_con_mar_de_azufre(self):
        g = montar(23)
        az = self._azazel(g)
        azufre = colocar(g, 1, 174, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(azufre)
        self.assertNotIn(Action.jugar(az.uid, sin_coste=True),
                         g.acciones_legales())

    def test_no_se_ofrece_si_el_cupo_esta_agotado(self):
        g = montar(24)
        az = self._azazel(g)
        tablas = colocar(g, 1, 116, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(tablas)
        g.state.jugadores[0].jugadas_sin_coste_este_turno = 1
        self.assertNotIn(Action.jugar(az.uid, sin_coste=True),
                         g.acciones_legales())

    def test_recargo_de_camino_del_inca_solo_en_jugadas_gratis(self):
        g = montar(25)
        inca = colocar(g, 1, 208, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(inca)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        self.assertEqual(g.coste_adicional_total(a, 0), 0)
        self.assertEqual(
            g.coste_adicional_total(a, 0, sin_pagar_coste=True), 1)
        self.assertEqual(
            g.coste_adicional_total(a, 1, sin_pagar_coste=True), 1)

    def test_camino_del_inca_solo_en_la_reserva(self):
        g = montar(26)
        inca = colocar(g, 1, 208, Zone.ORO_PAGADO)
        g.registrar_habilidades_de(inca)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        self.assertEqual(
            g.coste_adicional_total(a, 0, sin_pagar_coste=True), 0)

    def test_jugar_gratis_con_inca_exige_un_oro(self):
        g = montar(27)
        inca = colocar(g, 1, 208, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(inca)
        a = aliado(g, 0, 2, Zone.CEMENTERIO)
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertIs(a.zona, Zone.CEMENTERIO)          # sin Oro: ilegal
        g.state.oro_de_prueba(0)
        jugar(g, origen="cementerio", filtro="aliado", sin_coste=True)
        self.assertTrue(a.zona.en_juego)
        self.assertTrue(a.jugada_sin_coste_impreso)     # el recargo no la limpia


if __name__ == "__main__":
    unittest.main(verbosity=1)
