"""Lote 120 de Libertadores: 5 cartas (2082, 2166, 2201, 2049, 2210)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.continuas import destino_dano_combate, silenciada  # noqa: E402
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, partida_libertadores, relleno_libertadores,
)

P0, P1 = 0, 1

_EXCLUIR_RELLENO = (
    2082, 2166, 2201, 2049, 2210,
    2001, 2031, 2032, 2078, 2119, 2142, 2159, 2160, 2246, 2252,
)


def _nuevo_juego(seed: int = 120):
    g = partida_libertadores(seed=seed)
    relleno_libertadores(g, P0, Zone.CASTILLO, 12, excluir=_EXCLUIR_RELLENO)
    relleno_libertadores(g, P1, Zone.CASTILLO, 12, excluir=_EXCLUIR_RELLENO)
    return g


def _dar_oros(g, jugador: int, n: int):
    return [g.state.oro_de_prueba(jugador) for _ in range(n)]


def _cerrar_paso_d(g, max_pasos: int = 12) -> None:
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            break


def _avanzar_hasta_vigilia_de(g, jugador: int, max_pasos: int = 120) -> None:
    for _ in range(max_pasos):
        if g.state.ganador is not None:
            return
        g.auto_avanzar()
        if g.state.ganador is not None:
            return
        if (g.state.turno_de == jugador
                and g.state.tp in (TP.INICIO_DE_VIGILIA, TP.PONER_ORO, TP.VIGILIA_LIBRE)
                and not g.elecciones):
            return
        if g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(list(e.candidatos[:e.minimo])))
            continue
        legales = g.acciones_legales()
        cand_paso = [
            a for a in legales
            if a.tipo.value.startswith("pasar") or a.tipo.value.startswith("omitir")
        ]
        if cand_paso:
            g.aplicar(cand_paso[0])
        else:
            g.aplicar(legales[-1])


def _activar_primera(g, uid: int, *, uids=None):
    acts = [
        a for a in g.acciones_legales()
        if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == uid
    ]
    if uids is not None:
        acts = [a for a in acts if tuple(a.uids or ()) == tuple(uids)]
    if not acts:
        raise AssertionError(
            f"No se encontró ACTIVAR_HABILIDAD para uid={uid} (uids={uids}) "
            f"en {g.acciones_legales()}"
        )
    g.aplicar(acts[0])


class TestLoteLibertadores120(unittest.TestCase):
    """Pruebas por cláusula del Lote 120 (2082, 2166, 2201, 2049, 2210)."""

    # ------------------------------------------------------------------
    # 2082 Monitor Araucano
    # ------------------------------------------------------------------

    def test_c2082_oro_adicional_arma_coste_2_o_mas(self):
        """Monitor Araucano en Reserva cuenta como 2 Oros para Arma de coste B1 >= 2."""
        g = _nuevo_juego(1201)
        monitor = colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma2 = colocar_libertadores(g, P0, 2078, Zone.MANO)  # Corvo Campesino C:2

        g.aplicar(Action.jugar(arma2.uid, objetivo=portador.uid))
        _cerrar_paso_d(g)

        self.assertIs(monitor.zona, Zone.ORO_PAGADO)
        self.assertIs(arma2.zona, Zone.LINEA_APOYO)
        self.assertIn(arma2.uid, portador.armas)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c2082_no_oro_adicional_aliado_ni_arma_coste_1(self):
        """Monitor Araucano solo aporta 1 unidad al pagar un Aliado de coste 2."""
        g = _nuevo_juego(1202)
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        aliado2 = colocar_libertadores(g, P0, 2001, Zone.MANO)  # Mocha Dick C:2

        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(aliado2.uid))
        self.assertIs(aliado2.zona, Zone.MANO)

    def test_c2082_mostrar_arma_poner_tope_como_aliado_f0_sin_habilidad(self):
        """Activada 1/turno: muestra 1 Arma de Mano y pone tope del Castillo como Aliado F:0 sin habilidad."""
        g = _nuevo_juego(1203)
        monitor = colocar_libertadores(g, P0, 2082, Zone.ORO_PAGADO)
        arma_mano = colocar_libertadores(g, P0, 2031, Zone.MANO)
        tope_antes = g.state.jugadores[P0].castillo[0]

        _activar_primera(g, monitor.uid)
        _cerrar_paso_d(g)

        # El Arma mostrada sigue en la Mano (no se descarta ni mueve).
        self.assertIs(arma_mano.zona, Zone.MANO)
        # El tope del Castillo entró en Defensa como Aliado F:0 sin habilidad.
        self.assertIs(tope_antes.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(tope_antes), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(tope_antes), 0)
        self.assertTrue(silenciada(g, tope_antes))
        # Sin Arma en Mano, el coste mostrar no es pagable.
        c_test = Coste(accion="mostrar", n=1, filtro="arma")
        g.state.mover(arma_mano, Zone.CEMENTERIO, razon="test")
        ok, _ = puede_pagar_accion(g, P0, c_test)
        self.assertFalse(ok)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, P0, c_test)

    # ------------------------------------------------------------------
    # 2166 Campana Hundida
    # ------------------------------------------------------------------

    def test_c2166_etb_fondo_castillo_a_mano_no_robar_ni_barajar(self):
        """ETB: pone la carta del fondo del Castillo propio en Mano sin robar ni barajar."""
        g = _nuevo_juego(1204)
        campana = colocar_libertadores(g, P0, 2166, Zone.MANO)
        orden_antes = [c.uid for c in g.state.jugadores[P0].castillo]
        fondo_uid = orden_antes[-1]

        g.aplicar(Action.oro(campana.uid))
        _cerrar_paso_d(g)

        self.assertIn(fondo_uid, [c.uid for c in g.state.jugadores[P0].mano])
        self.assertEqual(
            [c.uid for c in g.state.jugadores[P0].castillo],
            orden_antes[:-1],
        )

    def test_c2166_respuesta_destierro_suprime_etb_no_anulable(self):
        """Paso D: desterrar Campana Hundida contra Aliado oponente no anulable suprime su ETB."""
        g = _nuevo_juego(1205)
        campana = colocar_libertadores(g, P1, 2166, Zone.RESERVA_ORO)
        # P0 usa Fusil Patriota para que el próximo Aliado C>=2 no pueda ser Anulado.
        fusil = colocar_libertadores(g, P0, 2032, Zone.LINEA_APOYO)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        portador.armas.append(fusil.uid)
        _dar_oros(g, P0, 4)
        acts_fusil = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == fusil.uid
        ]
        # La activada que bonifica los próximos 2 Aliados es la de índice 1 (o la que no abre búsqueda).
        g.aplicar(acts_fusil[-1])
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(list(e.candidatos[:e.minimo])))

        # P0 juega Casimiro (C:2 -> B1:1, no anulable por Fusil) cuyo ETB pondría 2 cartas en juego.
        casimiro = colocar_libertadores(g, P0, 2049, Zone.MANO)
        castillo_p0_antes = len(g.state.jugadores[P0].castillo)
        g.aplicar(Action.jugar(casimiro.uid))

        # Ventana Paso D para P1 con Campana Hundida.
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        act_campana = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == campana.uid
        ]
        self.assertTrue(act_campana, f"Se esperaba Campana Hundida en respuestas: {g.acciones_legales()}")
        g.aplicar(act_campana[0])
        _cerrar_paso_d(g)

        self.assertIs(campana.zona, Zone.DESTIERRO)
        self.assertIs(casimiro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_p0_antes)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 2)

    def test_c2166_no_responde_a_carta_anulable_ni_propia(self):
        """Campana Hundida NO se ofrece contra un Aliado oponente anulable."""
        g = _nuevo_juego(1206)
        campana = colocar_libertadores(g, P1, 2166, Zone.RESERVA_ORO)
        _dar_oros(g, P0, 3)
        aliado_anulable = colocar_libertadores(g, P0, 2001, Zone.MANO)

        g.aplicar(Action.jugar(aliado_anulable.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            act_campana = [
                a for a in g.acciones_legales()
                if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == campana.uid
            ]
            self.assertFalse(act_campana)
            _cerrar_paso_d(g)
        self.assertIs(campana.zona, Zone.RESERVA_ORO)

    # ------------------------------------------------------------------
    # 2201 Morro de Arica
    # ------------------------------------------------------------------

    def test_c2201_etb_buscar_arma_coste_2_opcional(self):
        """ETB opcional de Morro de Arica busca Arma de coste 2 exacto y la pone en Mano."""
        g = _nuevo_juego(1207)
        _dar_oros(g, P0, 2)
        morro = colocar_libertadores(g, P0, 2201, Zone.MANO)
        arma2 = colocar_libertadores(g, P0, 2078, Zone.CASTILLO)  # coste 2
        arma1 = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)  # coste 1 (no elegible)

        g.aplicar(Action.jugar(morro.uid))
        _cerrar_paso_d(g)
        # Resolver elección de búsqueda (aceptar opcional si pide (-1,) y luego elegir arma2).
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion("si" if "si" in e.opciones else e.opciones[0]))
            elif tuple(e.candidatos) == (-1,):
                g.aplicar(Action.elegir_cartas([-1]))
            else:
                self.assertIn(arma2.uid, e.candidatos)
                self.assertNotIn(arma1.uid, e.candidatos)
                g.aplicar(Action.elegir_cartas([arma2.uid]))

        self.assertIs(arma2.zona, Zone.MANO)
        self.assertIs(arma1.zona, Zone.CASTILLO)

    def test_c2201_oro_arma_coste_2_o_mas_no_anulable_y_roba(self):
        """Usar el Oro virtual de Morro de Arica en Arma C>=2 la hace no anulable y Roba 1."""
        g = _nuevo_juego(1208)
        morro = colocar_libertadores(g, P0, 2201, Zone.LINEA_APOYO)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma2 = colocar_libertadores(g, P0, 2078, Zone.MANO)
        _dar_oros(g, P0, 1)  # 1 físico + 1 virtual de Morro = 2
        anulador = colocar_libertadores(g, P1, 2246, Zone.MANO)  # Dragón Dorado C:0

        _activar_primera(g, morro.uid)
        _cerrar_paso_d(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(arma2.uid, objetivo=portador.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            anular_acts = [
                a for a in g.acciones_legales()
                if a.uid == anulador.uid
            ]
            self.assertFalse(anular_acts)
            _cerrar_paso_d(g)

        self.assertIs(arma2.zona, Zone.LINEA_APOYO)
        self.assertIn(arma2.uid, portador.armas)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)

    def test_c2201_oro_arma_coste_1_sin_inmunidad_ni_robo(self):
        """Usar el Oro virtual de Morro de Arica en Arma de coste 1 NO da inmunidad ni Roba."""
        g = _nuevo_juego(1209)
        morro = colocar_libertadores(g, P0, 2201, Zone.LINEA_APOYO)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma1 = colocar_libertadores(g, P0, 2031, Zone.MANO)  # coste 1
        anulador = colocar_libertadores(g, P1, 2246, Zone.MANO)

        _activar_primera(g, morro.uid)
        _cerrar_paso_d(g)

        castillo_antes = len(g.state.jugadores[P0].castillo)
        g.aplicar(Action.jugar(arma1.uid, objetivo=portador.uid))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        anular_acts = [
            a for a in g.acciones_legales()
            if a.uid == anulador.uid
        ]
        self.assertTrue(anular_acts)
        _cerrar_paso_d(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_antes)

    # ------------------------------------------------------------------
    # 2049 Casimiro Marco del Pont
    # ------------------------------------------------------------------

    def test_c2049_etb_convierte_dos_cementerio_y_tope_en_aliados_f2(self):
        """ETB de Casimiro: combina 1 del Cementerio + 1 del tope de un Castillo como Aliados F:2 sin habilidad."""
        g = _nuevo_juego(1210)
        _dar_oros(g, P0, 2)
        casimiro = colocar_libertadores(g, P0, 2049, Zone.MANO)
        en_cem = colocar_libertadores(g, P0, 2031, Zone.CEMENTERIO)
        tope_rival = g.state.jugadores[P1].castillo[0]

        g.aplicar(Action.jugar(casimiro.uid))
        _cerrar_paso_d(g)

        self.assertTrue(g.elecciones)
        self.assertIn("cem_propio_tope_rival", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("cem_propio_tope_rival"))

        for inst in (en_cem, tope_rival):
            self.assertIs(inst.zona, Zone.LINEA_DEFENSA)
            self.assertEqual(inst.controller, P0)
            self.assertIs(g.state.tipo_efectivo(inst), CardType.ALIADO)
            self.assertEqual(g.fuerza_efectiva(inst), 2)
            self.assertTrue(silenciada(g, inst))

    def test_c2049_oro_arma_al_usar_baraja_coste_3_o_menos(self):
        """Usar el Oro virtual de Casimiro en un Arma permite Barajar 1 carta en juego de coste <= 3."""
        g = _nuevo_juego(1211)
        casimiro = colocar_libertadores(g, P0, 2049, Zone.LINEA_DEFENSA)
        arma1 = colocar_libertadores(g, P0, 2031, Zone.MANO)
        objetivo_rival = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)  # C:2 <= 3
        oro_rival = colocar_libertadores(g, P1, 2082, Zone.RESERVA_ORO)  # Oro no elegible (CP-044)

        _activar_primera(g, casimiro.uid)
        _cerrar_paso_d(g)

        g.aplicar(Action.jugar(arma1.uid, objetivo=casimiro.uid))
        self.assertTrue(g.elecciones)
        cands = g.elecciones[0].candidatos
        self.assertIn(objetivo_rival.uid, cands)
        self.assertNotIn(oro_rival.uid, cands)
        g.aplicar(Action.elegir_cartas([objetivo_rival.uid]))
        _cerrar_paso_d(g)

        self.assertIs(objetivo_rival.zona, Zone.CASTILLO)
        self.assertIs(arma1.zona, Zone.LINEA_APOYO)
        self.assertIn(arma1.uid, casimiro.armas)

    def test_c2049_oro_arma_sobrevive_si_casimiro_sale(self):
        """El efecto ligado al crédito virtual de Casimiro sobrevive si Casimiro sale del juego."""
        g = _nuevo_juego(1212)
        casimiro = colocar_libertadores(g, P0, 2049, Zone.LINEA_DEFENSA)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma1 = colocar_libertadores(g, P0, 2031, Zone.MANO)
        objetivo_rival = colocar_libertadores(g, P1, 2142, Zone.LINEA_DEFENSA)

        _activar_primera(g, casimiro.uid)
        _cerrar_paso_d(g)
        g.state.mover(casimiro, Zone.CEMENTERIO, razon="test")

        g.aplicar(Action.jugar(arma1.uid, objetivo=portador.uid))
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([objetivo_rival.uid]))
        _cerrar_paso_d(g)

        self.assertIs(objetivo_rival.zona, Zone.CASTILLO)
        self.assertIs(arma1.zona, Zone.LINEA_APOYO)

    # ------------------------------------------------------------------
    # 2210 Arpón Sagrado
    # ------------------------------------------------------------------

    def test_c2210_etb_buscar_oro_o_arma(self):
        """ETB de Arpón Sagrado busca un Oro o un Arma en tu Castillo y lo pone en Mano."""
        g = _nuevo_juego(1213)
        arpon = colocar_libertadores(g, P0, 2210, Zone.MANO)
        arma_cast = colocar_libertadores(g, P0, 2078, Zone.CASTILLO)

        g.aplicar(Action.oro(arpon.uid))
        _cerrar_paso_d(g)
        if g.elecciones:
            self.assertIn(arma_cast.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([arma_cast.uid]))

        self.assertIs(arma_cast.zona, Zone.MANO)

    def test_c2210_convertir_en_arma_y_portar_gana_bonos(self):
        """Activada: convierte Arpón Sagrado en Arma y lo porta (+2 Fuerza, Indestructible, daño al Destierro)."""
        g = _nuevo_juego(1214)
        arpon = colocar_libertadores(g, P0, 2210, Zone.RESERVA_ORO)
        # Sin portador legal, la activada NO se ofrece (>0%).
        acts_sin = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == arpon.uid
        ]
        self.assertFalse(acts_sin)

        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        fuerza_base = g.fuerza_efectiva(portador)
        self.assertFalse(g.es_indestructible(portador))

        _activar_primera(g, arpon.uid)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([portador.uid]))
        _cerrar_paso_d(g)

        self.assertIs(g.state.tipo_efectivo(arpon), CardType.ARMA)
        self.assertIs(arpon.zona, Zone.LINEA_APOYO)
        self.assertIn(arpon.uid, portador.armas)
        self.assertEqual(g.fuerza_efectiva(portador), fuerza_base + 2)
        self.assertTrue(g.es_indestructible(portador))
        self.assertEqual(destino_dano_combate(g, portador), "destierro")

    def test_c2210_expira_proximo_turno_vuelve_a_reserva_oro(self):
        """Al comienzo de tu próximo turno (CP-074), Arpón Sagrado se desadjunta y vuelve a Reserva de Oro."""
        g = _nuevo_juego(1215)
        arpon = colocar_libertadores(g, P0, 2210, Zone.ORO_PAGADO)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        fuerza_base = g.fuerza_efectiva(portador)

        _activar_primera(g, arpon.uid)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([portador.uid]))
        _cerrar_paso_d(g)
        self.assertIn(arpon.uid, portador.armas)

        _avanzar_hasta_vigilia_de(g, P1)
        self.assertIs(g.state.tipo_efectivo(arpon), CardType.ARMA)
        self.assertIn(arpon.uid, portador.armas)

        _avanzar_hasta_vigilia_de(g, P0)
        self.assertIs(g.state.tipo_efectivo(arpon), CardType.ORO)
        self.assertIs(arpon.zona, Zone.RESERVA_ORO)
        self.assertNotIn(arpon.uid, portador.armas)
        self.assertEqual(g.fuerza_efectiva(portador), fuerza_base)
        self.assertFalse(g.es_indestructible(portador))


if __name__ == "__main__":
    unittest.main()
