"""Lote 46 de la edicion Dracula: #1127 CRANEO DE CRISTAL."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
CRANEO = 1127
ALIADO2 = 1152
ORO = 1129


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    craneo = colocar_dracula(g, P0, CRANEO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(craneo)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.FASE_FINAL_LIBRE
    g.primer_turno = False
    return g


def fase_final(g):
    g._disparar_ventana("fase_final")
    responder_dracula(g)


class CraneoDeCristal1127(PlantillaDracula):
    def test_c1127_entrada_del_catalogo(self):
        e = self.assert_entrada(CRANEO, completo_carta=True)
        self.assertTrue(def_de_dracula(CRANEO).es_oro_inicial)
        self.assertEqual([c["clave"] for c in e["continuas"]],
                         ["cont:craneo_aliados_menos1"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "saltar_batalla")
        self.assertEqual(e["programa"][0]["evento"], "fase_final")

    def test_c1127_fase_final_pone_oro_de_la_mano_sin_habilidad(self):
        g = montar(1127001)
        oro = poner(g, P0, ORO, Zone.MANO)
        fase_final(g)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertTrue(oro.efectos_temporales)
        self.assertTrue(C.silenciada(g, oro))

    def test_c1127_fase_final_pone_oro_del_cementerio(self):
        g = montar(1127002)
        oro = poner(g, P0, ORO, Zone.CEMENTERIO)
        fase_final(g)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertTrue(oro.efectos_temporales)

    def test_c1127_elige_la_zona_si_hay_en_ambas(self):
        from plantilla_dracula import Action
        from myl.engine.marcos import MarcoHabilidad

        g = montar(1127003)
        g.modo_ventana_respuesta = "siempre"
        mano = poner(g, P0, ORO, Zone.MANO)
        cem = poner(g, P0, ORO, Zone.CEMENTERIO)
        otro_cem = poner(g, P0, ORO, Zone.CEMENTERIO)
        clave = "fase_final:craneo_pone_oro_sin_habilidad"
        g._disparar_ventana("fase_final")
        # No responder antes de declarar modo; puede ser necesario aceptar
        # la declaracion agrupada (no confundirla con el selector de modo).
        if g.elecciones[0].parametro in ("declaracion_disparadores",
                                         "declaracion_salida"):
            g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
        elec = g.elecciones[0]
        self.assertEqual(elec.tipo.value, "opcion")
        self.assertEqual(elec.jugador, P0)
        self.assertEqual(set(elec.opciones), {"mano", "cementerio"})
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(cem.zona, Zone.CEMENTERIO)
        g.aplicar(Action.elegir_opcion("cementerio"))
        elec = g.elecciones[0]
        self.assertEqual(elec.tipo.value, "cartas")
        self.assertEqual(elec.jugador, P0)
        self.assertFalse(elec.privada)
        self.assertEqual(set(elec.candidatos), {cem.uid, otro_cem.uid})
        self.assertEqual((elec.minimo, elec.maximo), (1, 1))
        # Escoger NO la primera carta: detectar cualquier redireccion o
        # seleccion por defecto despues de D. Ambas deben seguir en CEM.
        elegido = otro_cem if elec.candidatos[0] == cem.uid else cem
        restante = cem if elegido is otro_cem else otro_cem
        g.aplicar(Action.elegir_cartas((elegido.uid,)))
        if g.elecciones and g.elecciones[0] is elec:
            self.assertEqual(set(elec.eleccion_uids), {elegido.uid})
            g.aplicar(Action.elegir_cartas((elegido.uid,)))
        elec = g.elecciones[0]
        self.assertEqual(elec.tipo.value, "respuesta")
        marco = g._marco_por_id(elec.marco)
        self.assertIsInstance(marco, MarcoHabilidad)
        self.assertEqual((marco.clave, marco.controlador), (clave, P0))
        self.assertEqual({o["uid"] for o in marco.objetivos}, {elegido.uid})
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(cem.zona, Zone.CEMENTERIO)
        self.assertIs(otro_cem.zona, Zone.CEMENTERIO)
        # Pasar D sin una segunda seleccion: no permitir que el helper
        # rescate accidentalmente una implementacion tardia.
        for _ in range(8):
            if not g.elecciones:
                break
            self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
            g.aplicar(Action.no_responder())
        self.assertFalse(g.elecciones)
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(restante.zona, Zone.CEMENTERIO)
        self.assertIs(elegido.zona, Zone.RESERVA_ORO)
        self.assertTrue(elegido.efectos_temporales)
        self.assertTrue(C.silenciada(g, elegido))

    def test_c1127_no_actua_si_ya_puso_un_oro(self):
        g = montar(1127004)
        primero = poner(g, P0, ORO, Zone.MANO)
        segundo = poner(g, P0, ORO, Zone.MANO)
        r = E.poner_en_juego(g, P0, n=1, desde="mano", alcance="propio",
                             filtro="oro", seleccion=(primero.uid,))
        self.assertEqual(r["estado"], "puesta")
        fase_final(g)
        self.assertIs(primero.zona, Zone.RESERVA_ORO)
        self.assertIs(segundo.zona, Zone.MANO)
        self.assertEqual(eventos_dracula(g, "fase_final_efecto"), [])

    def test_c1127_sin_oro_no_hace_nada(self):
        g = montar(1127005)
        fase_final(g)
        # La habilidad se resuelve pero no mueve nada: no hay Oro candidato.
        self.assertEqual(
            [c for c in g.state.jugadores[P0].zona(Zone.RESERVA_ORO)
             if c.def_id != def_de_dracula(CRANEO).id], [])

    def test_c1127_oponente_debe_atacar(self):
        g = montar(1127006)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        rival.turno_entrada_juego = 0
        g.state.turno_de = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertFalse(C.obliga_atacar(g, rival))
        self.assertEqual(g.atacantes_obligados(P1), [])
        self.assertTrue(g.debe_iniciar_batalla(P1))

    def test_c1127_aliados_de_ambos_pierden_uno(self):
        g = montar(1127007)
        propio = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio), 1)
        self.assertEqual(g.fuerza_efectiva(rival), 1)


if __name__ == "__main__":
    unittest.main()
