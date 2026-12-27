"""F4 D.ELIGERIVAL N1: el rival elige dentro del efecto del controlador.

Un test por cláusula:

* `elegir_entre` con `quien_elige: rival` abre la elección al rival y ejecuta
  la opción elegida a cargo del controlador;
* #154 Abadón: el oponente elige descartar dos o desterrar una al azar;
* `desterrar al_azar` no abre elección y usa RNG una sola vez;
* la respuesta de #154 sube un Tótem y cancela una habilidad.

Interpretación de IA (EDE), no ruling oficial. Ver
`Documentacion/jugabilidad/F4_oleada3_eligerival.md`.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


def montar(seed=970):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    return g


class RivalElige(PlantillaCartas):
    def test_c154_abadon_el_oponente_elige_y_no_el_controlador(self):
        g = montar(971)
        abadon = colocar(g, P0, 154, Zone.LINEA_DEFENSA)
        mano_rival = [colocar(g, P1, 77, Zone.MANO) for _ in range(3)]
        g._registrar_y_disparar_etb(abadon)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        self.assertEqual(g.elecciones[0].jugador, P1)
        self.assertEqual(g.acciones_legales(P0), [])

    def test_c154_abadon_descartar_dos(self):
        g = montar(972)
        abadon = colocar(g, P0, 154, Zone.LINEA_DEFENSA)
        mano = [colocar(g, P1, 77, Zone.MANO) for _ in range(3)]
        g._registrar_y_disparar_etb(abadon)
        g.aplicar(Action.elegir_opcion("descartar"))
        responder(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 2)

    def test_c154_abadon_desterrar_una_al_azar(self):
        g = montar(973)
        abadon = colocar(g, P0, 154, Zone.LINEA_DEFENSA)
        mano = [colocar(g, P1, 77, Zone.MANO) for _ in range(3)]
        g._registrar_y_disparar_etb(abadon)
        g.aplicar(Action.elegir_opcion("desterrar"))
        # No hay elección: el azar elige una.
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)

    def test_desterrar_al_azar_sin_candidatas_no_hace_nada(self):
        g = montar(974)
        r = E.desterrar(g, P0, n=1, zonas=("mano",), a="rival", al_azar=True)
        self.assertEqual(r, [])


class CadaJugadorElige(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        fuente = colocar(g, P0, 154, Zone.LINEA_DEFENSA)
        g.habilidades[fuente.def_id] = {
            "nombre": "fixture", "programa": [
                {"evento": "etb", "clave": "etb:cada", "op": "secuencia",
                 "pasos": [{"op": "elegir_cada_jugador",
                            "por_coste": False}]}],
        }
        g.registrar_habilidades_de(fuente)
        p0 = [colocar(g, P0, 77, Zone.LINEA_DEFENSA) for _ in range(3)]
        p1 = [colocar(g, P1, 77, Zone.LINEA_DEFENSA) for _ in range(2)]
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        return g, fuente, p0, p1

    def test_cada_jugador_empieza_por_el_del_turno(self):
        g, fuente, p0, p1 = self._montar(980)
        g._registrar_y_disparar_etb(fuente)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].jugador, P0)
        self.assertTrue({c.uid for c in p0}
                        <= set(g.elecciones[0].candidatos))

    def test_cada_jugador_baraja_el_resto_del_primero(self):
        g, fuente, p0, p1 = self._montar(981)
        g._registrar_y_disparar_etb(fuente)
        elegido = p0[0]
        g.aplicar(Action.elegir_cartas((elegido.uid,)))
        # Ahora le toca al rival.
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].jugador, P1)
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertIs(p0[1].zona, Zone.CASTILLO)
        self.assertIs(p0[2].zona, Zone.CASTILLO)

    def test_cada_jugador_completa_los_dos_y_baraja_el_resto(self):
        g, fuente, p0, p1 = self._montar(982)
        g._registrar_y_disparar_etb(fuente)
        g.aplicar(Action.elegir_cartas((p0[0].uid,)))
        g.aplicar(Action.elegir_cartas((p1[0].uid,)))
        self.assertFalse(g.elecciones)
        self.assertIs(p0[0].zona, Zone.LINEA_DEFENSA)
        self.assertIs(p1[0].zona, Zone.LINEA_DEFENSA)
        for c in (p0[1], p0[2], p1[1]):
            self.assertIs(c.zona, Zone.CASTILLO)


class VisionDeNoe104(PlantillaCartas):
    def _montar(self, seed, *, baraja_rival=0):
        g = montar(seed)
        t = colocar(g, P0, 104, Zone.MANO)
        # Aliados propios: uno por coste, y dos copias del coste 1 para que
        # haya elección dentro del coste.
        p0 = [colocar(g, P0, 77, Zone.LINEA_DEFENSA)]      # coste 1
        p0 += [colocar(g, P0, 267, Zone.LINEA_DEFENSA)]    # coste 1
        p0 += [colocar(g, P0, 33, Zone.LINEA_DEFENSA)]     # coste 3
        p1 = [colocar(g, P1, 77, Zone.LINEA_DEFENSA)]      # coste 1
        p1 += [colocar(g, P1, 267, Zone.LINEA_DEFENSA)]    # coste 1
        return g, t, p0, p1

    def test_c104_entrada_del_catalogo(self):
        e = self.assert_entrada(104, completo_carta=True)
        prog = e["resolucion_talisman"]["programa"]
        self.assertEqual(prog[0]["op"], "elegir_cada_jugador")
        self.assertTrue(prog[0]["por_coste"])
        conds = [p["condicion"]["t"] for p in prog[1:]]
        self.assertEqual(conds, ["barajadas_cada_jugador",
                                 "barajadas_cada_jugador"])

    def test_c104_cada_jugador_elige_uno_por_coste(self):
        g, t, p0, p1 = self._montar(991)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        # P0 elige del coste 1 (el del coste 3 es unico) y despues P1.
        self.assertIn(g.elecciones[0].jugador, (P0, P1))
        self.assertTrue(g.elecciones[0].parametro == "seleccion")
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(
                (g.elecciones[0].candidatos[0],)))

    def test_c104_si_el_rival_baraja_dos_o_menos_destierra_cinco(self):
        g, t, p0, p1 = self._montar(992)
        antes = len(g.state.jugadores[P1].castillo)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(
                (g.elecciones[0].candidatos[0],)))
        # El rival barajo 1 (de 2 copias de coste 1): +1 al Castillo y <= 2
        # -> cinco al Destierro.
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes + 1 - 5)
        # P0 barajo 1 (de 2 copias de coste 1): < 2 -> no roba.
        self.assertEqual(len(g.state.jugadores[P1].destierro), 5)

    def test_c104_si_tu_barajas_dos_o_mas_robas_tres(self):
        g, t, p0, p1 = self._montar(993)
        # Tres copias de coste 1 propias: se barajan dos.
        colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(
                (g.elecciones[0].candidatos[0],)))
        # Mano: -1 por el Talisman jugado +3 robadas.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1 + 3)


class CaidaDelAlba020(PlantillaCartas):
    def _montar(self, seed, *, con_cush=True):
        g = montar(seed)
        t = colocar(g, P0, 20, Zone.MANO)
        g.state.oro_de_prueba(P0)
        if con_cush:
            colocar(g, P1, 158, Zone.MANO)      # Cush en la mano rival
        return g, t

    def test_c020_entrada_del_catalogo(self):
        e = self.assert_entrada(20, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        prog = e["resolucion_talisman"]["programa"]
        self.assertEqual(prog[1]["op"], "elegir_entre")
        self.assertEqual(prog[1]["quien_elige"], "rival")
        self.assertEqual(prog[1]["opciones"][0]["pasos"][0]["params"]
                         ["nombre_nombrado"], 0)

    def test_c039_es_entrada_independiente(self):
        e = self.assert_entrada(39, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["programa"][0]["v"],
                         "nombrar")

    def test_c020_el_oponente_destierra_su_carta_con_ese_nombre(self):
        g, t = self._montar(1001)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].parametro, "nombre")
        g.aplicar(Action.elegir_opcion("Cush"))
        self.assertEqual(g.elecciones[0].jugador, P1)
        elegida = g.elecciones[0]
        self.assertIn("destierra", elegida.opciones)
        g.aplicar(Action.elegir_opcion("destierra"))
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertFalse(g.elecciones)

    def test_c020_si_no_destierra_busca_dos_de_su_castillo(self):
        g, t = self._montar(1002, con_cush=False)
        relleno(g, P0, Zone.CASTILLO, 5)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_opcion("Cush"))
        g.aplicar(Action.elegir_opcion("no"))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].parametro, "seleccion")
        # «Cuando juegues este Talisman, Destierralo»: ya salio de la Mano.
        self.assertIs(t.zona, Zone.DESTIERRO)
        antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos[:2])))
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos[:1])))
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 2)

    def test_c020_activada_desde_el_cementerio_destierra_coste_2(self):
        g = montar(1003)
        t = colocar(g, P0, 20, Zone.CEMENTERIO)
        g.registrar_habilidades_de(t)
        g.state.oro_de_prueba(P0)
        objetivo = colocar(g, P1, 77, Zone.LINEA_DEFENSA)   # coste 1
        acc = [a for a in g.acciones_legales()
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == t.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g, elegir=[objetivo.uid])
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)


class Moloch077(PlantillaCartas):
    """#077: elegir que jugador cuenta sus Oros y barajar hasta N Cementerios."""

    def _montar(self, seed, *, oros_propios=2, oros_rival=1,
                controlador=P0):
        g = montar(seed)
        moloch = colocar(g, controlador, 77, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(moloch)
        for _ in range(oros_propios):
            colocar(g, P0, 227, Zone.RESERVA_ORO)     # Oro real (Vigilantes)
        for _ in range(oros_rival):
            colocar(g, P1, 227, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.prioridad = P0
        return g, moloch

    def test_c077_entrada_del_catalogo(self):
        e = self.assert_entrada(77, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["momentos"],
                         ["vigilia_propia", "fase_final_propia"])
        self.assertTrue(act["una_vez_por_turno"])
        paso = act["programa"][0]
        self.assertEqual(paso["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in paso["opciones"]],
                         ["propio", "rival"])
        for opcion in paso["opciones"]:
            barajar = opcion["pasos"][0]
            self.assertEqual(barajar["v"], "barajar")
            self.assertEqual(barajar["params"]["objetivo"], "cementerio")
            self.assertEqual(barajar["params"]["de"], "cualquiera")
            self.assertTrue(barajar["params"]["hasta"])

    def test_c077_en_vigilia_elige_que_jugador_cuenta(self):
        g, moloch = self._montar(1100)
        c0 = colocar(g, P0, 33, Zone.CEMENTERIO)
        c1 = colocar(g, P1, 158, Zone.CEMENTERIO)
        acc = [a for a in activaciones(g, moloch) if a.objetivo in (0, None)]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertEqual(g.elecciones[0].parametro, "elige")
        self.assertEqual(g.elecciones[0].opciones, ("propio", "rival"))
        g.aplicar(Action.elegir_opcion("propio"))
        # 2 Oros propios -> hasta 2 cartas de cualquiera de los dos Cementerios.
        self.assertEqual(g.elecciones[0].parametro, "seleccion")
        self.assertEqual(g.elecciones[0].maximo, 2)
        g.aplicar(Action.elegir_cartas((c0.uid, c1.uid)))
        self.assertIs(c0.zona, Zone.CASTILLO)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIn(c0, g.state.jugadores[P0].castillo)
        self.assertIn(c1, g.state.jugadores[P1].castillo)

    def test_c077_elige_al_rival_y_cuenta_sus_oros(self):
        g, moloch = self._montar(1101, oros_propios=3, oros_rival=1)
        colocar(g, P0, 33, Zone.CEMENTERIO)
        acc = [a for a in activaciones(g, moloch) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        g.aplicar(Action.elegir_opcion("rival"))
        self.assertEqual(g.elecciones[0].parametro, "seleccion")
        self.assertEqual(g.elecciones[0].maximo, 1)

    def test_c077_se_activa_en_la_fase_final_propia(self):
        g, moloch = self._montar(1102, oros_propios=2, oros_rival=1)
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        acc = [a for a in activaciones(g, moloch) if a.objetivo in (0, None)]
        self.assertTrue(acc, "Moloch debe ofrecerse en la Fase Final propia")
        g.aplicar(acc[0])
        self.assertEqual(g.elecciones[0].opciones, ("propio", "rival"))

    def test_c077_no_se_activa_en_la_fase_final_del_oponente(self):
        g, moloch = self._montar(1103, controlador=P1)
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        g.state.prioridad = P1          # le toca a P1 en el paso b
        ofrecidas = [a for a in g.acciones_legales(P1)
                     if a.tipo.name == "ACTIVAR_HABILIDAD"]
        self.assertEqual(ofrecidas, [])

    def test_c077_una_vez_por_turno(self):
        g, moloch = self._montar(1104)
        colocar(g, P0, 33, Zone.CEMENTERIO)
        acc = [a for a in activaciones(g, moloch) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        g.aplicar(Action.elegir_opcion("propio"))
        g.aplicar(Action.elegir_cartas(()))
        self.assertFalse(
            [a for a in activaciones(g, moloch) if a.objetivo in (0, None)])


class RespuestaAbadon(PlantillaCartas):
    def test_c154_cancela_subiendo_un_totem(self):
        g = montar(975)
        abadon = colocar(g, P0, 154, Zone.LINEA_DEFENSA)
        totem = relleno(g, P0, Zone.LINEA_APOYO, 1,
                        tipo=E.CardType.TOTEM)[0]
        objetivo = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        # Habilidad del rival que se cancelará con la respuesta de Abadón.
        g.habilidades[objetivo.def_id] = {
            "nombre": "fixture", "programa": [],
            "activadas": [{"clave": "t:act", "programa": [
                {"v": "robar", "params": {"n": 1}}]}],
        }
        g.registrar_habilidades_de(objetivo)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.habilidad(objetivo.uid, 0))
        self.assertTrue(g.elecciones)
        acc = [a for a in g.acciones_legales()
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == abadon.uid]
        self.assertTrue(acc, [a.tipo.name for a in g.acciones_legales()])
        g.aplicar(acc[0])
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIn("habilidad_cancelada",
                      [e.tipo for e in g.state.log.events])
        responder(g, opcion="cancelar")


if __name__ == "__main__":
    unittest.main()
