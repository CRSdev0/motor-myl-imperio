"""Lote 18 de Libertadores: Aurora de Chile, Voladora, Calfucurá y Calchona."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores18(unittest.TestCase):
    # ------------------------------------------------------------ 2036
    def test_c2036_etb_roba_una(self):
        g = partida_libertadores(1)
        aurora = colocar_libertadores(g, P0, 2036, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, aurora)
        robos = [e for e in eventos_libertadores(g, "robar")
                 if e.datos.get("n") == 1]
        self.assertTrue(robos)

    def test_c2036_salida_busca_dos_oros_uno_pagado_uno_mano(self):
        g = partida_libertadores(1)
        aurora = colocar_libertadores(g, P0, 2036, Zone.RESERVA_ORO)
        oro1 = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        oro2 = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        g.destruir_varias([aurora], razon="destruida")
        responder_libertadores(g, elegir=[oro1.uid])
        responder_libertadores(g, elegir=[oro2.uid])
        self.assertIs(oro1.zona, Zone.ORO_PAGADO)
        self.assertIs(oro2.zona, Zone.MANO)

    def test_c2036_no_busca_otra_aurora(self):
        g = partida_libertadores(1)
        aurora = colocar_libertadores(g, P0, 2036, Zone.RESERVA_ORO)
        otra = colocar_libertadores(g, P0, 2036, Zone.CASTILLO)
        g.destruir_varias([aurora], razon="destruida")
        self.assertIs(otra.zona, Zone.CASTILLO)

    def test_c2036_restriccion_talismanes_oponentes_en_tu_turno(self):
        e = entrada_de_libertadores(2036)
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_afectado")
        self.assertEqual(r["fuentes_bloqueadas"], "talisman_oponente")
        self.assertEqual(r["condiciones"][0]["tipo"], "turno_propio")

    # ------------------------------------------------------------ 2027
    def test_c2027_no_puede_ser_anulado(self):
        self.assertEqual(entrada_de_libertadores(2027)["inmunidades"],
                         ["anular"])

    def test_c2027_busca_no_talisman_y_genera_oro(self):
        g = partida_libertadores(1)
        voladora = colocar_libertadores(g, P0, 2027, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2038, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(voladora.uid))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2027_cementerio_paga_oro_y_busca_dos_tipos(self):
        g = partida_libertadores(1)
        voladora = colocar_libertadores(g, P0, 2027, Zone.CEMENTERIO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        totem = colocar_libertadores(g, P0, 2013, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, voladora)[0])
        responder_libertadores(g, elegir=[aliado.uid, totem.uid])
        self.assertIs(voladora.zona, Zone.DESTIERRO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.MANO)

    # ------------------------------------------------------------ 2062
    def test_c2062_furia_impresa(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, calfucura) & KW_FURIA)

    def test_c2062_etb_busca_dos_aliados_de_distinto_coste(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.MANO)
        barato = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        caro = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        # La partida de la plantilla empieza con ambos Castillos vacios.
        # No agotar el Castillo propio durante una prueba de Buscar dos:
        # el segundo movimiento puede abortar por derrota, no por el filtro.
        relleno = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        reserva_rival = colocar_libertadores(g, P1, 2057, Zone.CASTILLO)
        coste = g.db.get(caro.def_id).coste_oro
        self.assertEqual(coste, g.db.get(relleno.def_id).coste_oro)
        self.assertNotEqual(coste, g.db.get(barato.def_id).coste_oro)
        jugar_libertadores(g, calfucura)
        modo = f"mixto_coste_{coste}"
        # No usar preferencia con fallback a la primera opcion: exige el
        # modo exacto, captura previa a D y ninguna candidata privada en A.
        for _ in range(20):
            self.assertTrue(g.elecciones)
            e = g.elecciones[0]
            if e.tipo.value == "opcion" and modo in e.opciones:
                a = Action.elegir_opcion(modo)
                self.assertIn(a, g.acciones_legales())
                g.aplicar(a)
                break
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.parametro in ("declaracion_disparadores", "declaracion_salida"):
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                self.fail(f"antes de modo mixto: {e.clave} {e.opciones}")
        else:
            self.fail("modo mixto no ofrecido")
        e = g.elecciones[0]
        # Una unica carta publica puede capturarse automaticamente. D
        # tambien puede avanzar sin pausa si el rival no tiene respuestas.
        # En ese caso la bitacora publica sigue obligando la captura exacta
        # antes del selector privado E. Las sondas cruzadas con Huitzilin
        # prueban ademas una ventana D realmente respondible, ambos asientos.
        if e.tipo.value == "cartas" and not e.privada:
            self.assertEqual(set(e.candidatos), {caro.uid})
            a = Action.elegir_cartas((caro.uid,))
            self.assertIn(a, g.acciones_legales())
            g.aplicar(a)
        declaradas = [ev for ev in g.log.events
                      if ev.tipo == "objetivos_declarados"
                      and ev.datos.get("carta") == calfucura.uid]
        self.assertEqual(len(declaradas), 1)
        capturas = declaradas[0].datos["objetivos"]
        self.assertEqual([(x["uid"], x["zona"]) for x in capturas],
                         [(caro.uid, "Cementerio")])
        self.assertIs(caro.zona, Zone.CEMENTERIO)
        self.assertIs(barato.zona, Zone.CASTILLO)
        for _ in range(20):
            self.assertTrue(g.elecciones)
            e = g.elecciones[0]
            if e.tipo.value == "cartas" and e.privada:
                break
            self.assertEqual(e.tipo.value, "respuesta")
            m = g._marco_por_id(e.marco)
            self.assertEqual(m.fuente, calfucura.uid)
            self.assertEqual({x.get("uid") for x in m.objetivos}, {caro.uid})
            g.aplicar(Action.no_responder())
        else:
            self.fail("selector privado no ofrecido")
        self.assertEqual(e.jugador, P0)
        self.assertEqual(e.clave, "buscar:0:castillo_y_cementerio_propio")
        self.assertEqual(set(e.eleccion_uids), {caro.uid})
        self.assertEqual(set(e.candidatos), {caro.uid, barato.uid})
        self.assertNotIn(relleno.uid, e.candidatos)
        a = Action.elegir_cartas((caro.uid, barato.uid))
        self.assertIn(a, g.acciones_legales())
        g.aplicar(a)
        responder_libertadores(g)
        self.assertIs(barato.zona, Zone.MANO)
        self.assertIs(caro.zona, Zone.MANO)
        self.assertIs(relleno.zona, Zone.CASTILLO)
        self.assertIs(reserva_rival.zona, Zone.CASTILLO)
        self.assertFalse(g.state.terminada)
        self.assertEqual(g.busquedas_de_jugador(P0), 2)

    def test_c2062_no_admite_dos_del_mismo_coste(self):
        # DAR: CEM es público; el par inválido se rechaza ANTES de responder,
        # sin consumir selección. Conservamos un par de distinto coste legal.
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2022, Zone.CEMENTERIO)
        distinto = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        c = g.db.get(uno.def_id).coste_oro
        self.assertEqual(c, g.db.get(otro.def_id).coste_oro)
        self.assertNotEqual(c, g.db.get(distinto.def_id).coste_oro)
        jugar_libertadores(g, calfucura)
        for _ in range(20):
            self.assertTrue(g.elecciones)
            e = g.elecciones[0]
            if (e.tipo.value == "cartas" and uno.uid in e.candidatos
                    and e.parametro not in ("declaracion_disparadores", "declaracion_salida")):
                break
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion("cementerio" if "cementerio" in e.opciones else e.opciones[0]))
            elif e.parametro in ("declaracion_disparadores", "declaracion_salida"):
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                self.fail(f"eleccion inesperada: {e.clave}")
        else:
            self.fail("no se abrió selector del Cementerio")
        self.assertIn(Action.elegir_cartas((uno.uid,)), g.acciones_legales())
        g.aplicar(Action.elegir_cartas((uno.uid,)))
        ilegal = Action.elegir_cartas((uno.uid, otro.uid))
        legal = Action.elegir_cartas((uno.uid, distinto.uid))
        self.assertNotIn(ilegal, g.acciones_legales())
        self.assertIn(legal, g.acciones_legales())
        previo=(g.rng.getstate(),len(g.log.events),tuple(e.eleccion_uids),
                tuple(x.zona for x in (uno,otro,distinto)))
        with self.assertRaises(GameError):g.aplicar(ilegal)
        self.assertIs(g.elecciones[0],e)
        self.assertEqual(previo,(g.rng.getstate(),len(g.log.events),tuple(e.eleccion_uids),
                                 tuple(x.zona for x in (uno,otro,distinto))))
        g.aplicar(legal)
        responder_libertadores(g)
        self.assertIs(uno.zona, Zone.MANO)
        self.assertIs(distinto.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        # Una búsqueda privada sí puede fallar parcialmente, aunque haya
        # dos costes distintos disponibles: conserva ese derecho de Buscar.
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        otro = colocar_libertadores(g, P0, 2022, Zone.CASTILLO)
        distinto = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        jugar_libertadores(g, calfucura)
        responder_libertadores(g, opcion="castillo", elegir=[uno.uid])
        self.assertIs(uno.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertIs(distinto.zona, Zone.CASTILLO)
        self.assertEqual(g.busquedas_de_jugador(P0), 1)
        # Conserva el cruce que motivó el test: dos impresiones de igual
        # coste en orígenes diferentes. El CEM fijado sigue válido; la
        # carta privada de igual coste no aparece ni puede sustituirlo.
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        otro = colocar_libertadores(g, P0, 2022, Zone.CEMENTERIO)
        coste = g.db.get(otro.def_id).coste_oro
        self.assertEqual(coste,g.db.get(uno.def_id).coste_oro)
        jugar_libertadores(g, calfucura)
        responder_libertadores(g, opcion=f"mixto_coste_{coste}", elegir=[otro.uid])
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(otro.zona, Zone.MANO)
        self.assertEqual(g.busquedas_de_jugador(P0), 1)

    def test_c2062_genera_oro_para_aliados_o_armas(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, calfucura)[0])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    # ------------------------------------------------------------ 2069
    def test_c2069_etb_destruye_hasta_dos_cuyos_costes_sumen_tres(self):
        g = partida_libertadores(1)
        calchona = colocar_libertadores(g, P0, 2069, Zone.MANO)
        barato = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, calchona)
        responder_libertadores(g, elegir=[barato.uid, caro.uid])
        self.assertIs(barato.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.CEMENTERIO)

    def test_c2069_buscar_en_castillo_oponente_destierra_dos(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2069, Zone.LINEA_DEFENSA)
        voladora = colocar_libertadores(g, P0, 2027, Zone.CEMENTERIO)
        buscada = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        coste = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, voladora)[0])
        responder_libertadores(g, elegir=[buscada.uid, coste.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 1)


if __name__ == "__main__":
    unittest.main()
