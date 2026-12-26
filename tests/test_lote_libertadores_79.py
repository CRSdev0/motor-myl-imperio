"""Lote 79 de Libertadores: Gran Escape y Macuñ."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    entrada_de_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores79(unittest.TestCase):
    # ------------------------------------------------------------ 2044
    def test_c2044_concede_habilidad_y_destierro(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2044, Zone.MANO)
        bene = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_libertadores(g, talisman, bene.uid)
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertTrue(C.keywords_con_auras(g, bene) & KW_IMBLOQUEABLE)
        self.assertEqual(C.destino_dano_combate(g, bene), "destierro")
        acciones = activaciones_libertadores(g, bene, P0)
        self.assertTrue(acciones)
        activar_libertadores(g, bene, 1, victima.uid)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c2044_configuracion(self):
        e = entrada_de_libertadores(2044)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["resolucion_talisman"]["destino_final"], "destierro")
        hab = e["resolucion_talisman"]["programa"][0]["params"]["habilidad"]
        self.assertIn("imbloqueable", hab["keywords"])
        self.assertEqual(hab["continuas"][0]["efectos"][0]["destino"], "destierro")

    # ------------------------------------------------------------ 2077
    def test_c2077_gana_exhumar_con_aliado_valido(self):
        g = partida_libertadores(1)
        macuñ = colocar_libertadores(g, P0, 2077, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)  # Caballero
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g)
        self.assertTrue(g._tiene_exhumar(macuñ))

    def test_c2077_sin_aliado_valido_no_gana_exhumar(self):
        g = partida_libertadores(1)
        macuñ = colocar_libertadores(g, P0, 2077, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)  # Bestia
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g)
        self.assertFalse(g._tiene_exhumar(macuñ))

    def test_c2077_portador_mas2_y_no_convertible(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 2 + 2)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_convertido"))

    def test_c2077_destierra_de_cementerio(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        mio = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        rival = colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, arma, 1, elegir=[rival.uid])
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(mio.zona, Zone.CEMENTERIO)

    def test_c2077_baraja_de_cementerio(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        mio = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, arma, 0, elegir=[mio.uid])
        self.assertIs(mio.zona, Zone.CASTILLO)

    def test_c2077_configuracion(self):
        e = entrada_de_libertadores(2077)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["desde_zonas"], ["Cementerio"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_convertido")
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["barajar", "desterrar"])


    def test_c2077_sin_objetivo_o_en_turno_rival_no_se_activa(self):
        for caso in ("vacio", "turno_rival"):
            with self.subTest(caso=caso):
                g = partida_libertadores(1)
                arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
                g.state.oro_de_prueba(P0)
                if caso == "turno_rival":
                    colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
                    g.state.turno_de = P1
                    g.state.activo, g.state.inactivo = P1, P0
                    g.state.prioridad = P0
                    g.state.tp = TP.GUERRA_TALISMANES
                    self.assertIn(Action.pasar(), g.acciones_legales(P0))
                self.assertFalse(activaciones_libertadores(g, arma, P0))
                anterior = tuple(g.state.jugadores[P0].reserva_oro)
                for i in (0, 1):
                    with self.assertRaises(GameError):
                        g.aplicar(Action.habilidad(arma.uid, objetivo=i))
                    self.assertFalse(arma.habilidades_usadas)
                    self.assertEqual(tuple(g.state.jugadores[P0].reserva_oro),
                                     anterior)

    def _mixta(self):
        from myl.bot.deckbuilder import construir_mazo
        from myl.engine import Game
        from tools.simular_torneo_mixto import _cargar_bases

        db, _, _ = _cargar_bases()
        g = Game([construir_mazo(db, seed=i) for i in (21, 22)], db, seed=117)
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for p in g.state.jugadores:
            for z in Zone:
                p.zona(z).clear()
        g.elecciones.clear()
        g.state.log.clear()
        g.state.turno, g.state.turno_de, g.state.activo, g.state.inactivo = 4, 0, 0, 1
        g.state.tp = TP.VIGILIA_LIBRE
        g.primer_turno = False
        for j in (P0, P1):
            for _ in range(10):
                colocar_libertadores(g, j, 2018, Zone.CASTILLO)
        return g

    def test_c2077_ofrece_solo_modos_y_objetivos_aplicables(self):
        from plantilla_dracula import colocar_dracula
        from plantilla_onyria import colocar_onyria

        for caso, modos in (
            ("ambos", {0, 1}),
            ("pricolici", {1}),
            ("devil_owl", {0}),
            ("ambas_protecciones", set()),
        ):
            with self.subTest(caso=caso):
                g = self._mixta()
                arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
                protegido = colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
                if caso in ("pricolici", "ambas_protecciones"):
                    colocar_dracula(g, P0, 1051, Zone.LINEA_DEFENSA)
                if caso in ("devil_owl", "ambas_protecciones"):
                    colocar_onyria(g, P1, 3040, Zone.LINEA_DEFENSA)
                oferta = {a.objetivo for a in activaciones_libertadores(g, arma, P0)}
                self.assertEqual(oferta, modos)
                self.assertIs(protegido.zona, Zone.CEMENTERIO)
                for indice in ({0, 1} - modos):
                    with self.assertRaises(GameError):
                        g.aplicar(Action.habilidad(arma.uid, objetivo=indice))

    def test_c2077_baraja_y_destierra_comparten_uso_sin_coste_de_oro(self):
        g = self._mixta()
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        a = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        b = colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
        oro = g.state.oro_de_prueba(P0)
        activar_libertadores(g, arma, 0, elegir=(b.uid,))
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertFalse(activaciones_libertadores(g, arma, P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(arma.uid, objetivo=1))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        g.state.turno += 2
        self.assertEqual(len(activaciones_libertadores(g, arma, P0)), 2)
        activar_libertadores(g, arma, 1, elegir=(a.uid,))
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c2077_objetivo_que_vuelve_al_cementerio_no_se_sustituye(self):
        g = self._mixta()
        g.modo_ventana_respuesta = "siempre"
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        a = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        b = colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
        g.aplicar(Action.habilidad(arma.uid, objetivo=0))
        self.assertEqual(set(g.elecciones[0].candidatos), {a.uid, b.uid})
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        copia = a.identidad_copia
        g.state.mover(a, Zone.DESTIERRO, razon="fixture_cambio_zona")
        g.state.mover(a, Zone.CEMENTERIO, razon="fixture_cambio_zona")
        self.assertNotEqual(a.identidad_copia, copia)
        responder_libertadores(g)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertFalse(activaciones_libertadores(g, arma, P0))
        self.assertTrue(any(e.tipo == "objetivo_no_vigente" for e in g.state.log.events))

    def test_c2077_destierro_con_peaje_se_revalida_y_paga_una_vez(self):
        from plantilla_dracula import colocar_dracula

        g = self._mixta()
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        a = colocar_dracula(g, P1, 1045, Zone.CEMENTERIO)
        self.assertEqual({x.objetivo for x in activaciones_libertadores(g, arma, P0)}, {0})
        pago = colocar_libertadores(g, P0, 2018, Zone.MANO)
        self.assertEqual({x.objetivo for x in activaciones_libertadores(g, arma, P0)}, {0, 1})
        activar_libertadores(g, arma, 1, elegir=(a.uid, pago.uid))
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(pago.zona, Zone.CASTILLO)
        peajes = [e for e in g.state.log.events if e.tipo == "peaje_fuera_de_zona"
                  and e.datos.get("accion") == "barajar"]
        self.assertEqual(len(peajes), 1)
        self.assertEqual(peajes[0].datos.get("cartas"), [pago.uid])

    def test_c2077_respeta_cuota_de_barajar_del_cementerio(self):
        from plantilla_dracula import colocar_dracula

        g = self._mixta()
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        colocar_dracula(g, P1, 1050, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
        self.assertEqual(C.limite_barajadas_cementerio(g, P0), 3)
        g.state.jugadores[P0].barajadas_cementerio_este_turno = 3
        self.assertEqual({x.objetivo for x in activaciones_libertadores(g, arma, P0)}, {1})

    def test_c2077_cueva_se_sube_antes_del_destierro_y_no_hay_sustituto(self):
        from plantilla_onyria import colocar_onyria

        g = self._mixta()
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        cueva = colocar_onyria(g, P1, 3360, Zone.CEMENTERIO)
        colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
        activar_libertadores(g, arma, 1, elegir=(cueva.uid,))
        self.assertIs(cueva.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        self.assertTrue(any(e.tipo == "objetivo_no_vigente" for e in g.state.log.events))

if __name__ == "__main__":
    unittest.main()
