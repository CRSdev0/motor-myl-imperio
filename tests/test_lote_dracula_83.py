"""Lote 83 de la edicion Dracula: #1202 LINAJE MALDITO.

Clausulas:
1. Lanza un dado de seis caras (se registra la tirada).
2. Si sale par, no puedes recibir dano de combate hasta tu proximo turno y tu
   oponente Destierra las cuatro primeras cartas de su Castillo.
3. Si sale impar, no recibes dano directo hasta tu proximo turno y hasta dos
   Aliados ganan 2 de Fuerza y Furia por el turno.

La paridad se comprueba contra la tirada registrada: las semillas usadas son
deterministas y su primer dado es conocido (1202001 -> 4, 1202003 -> 1).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
LINAJE = 1202
ALIADO_P0 = 1042
ALIADO_P1 = 1043
SEMILLA_PAR = 1202001     # primer dado: 4
SEMILLA_IMPAR = 1202003   # primer dado: 1


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador):
    return list(g.state.jugadores[jugador].castillo)


def dados(g):
    return [e.datos["dados"] for e in g.state.log.events
            if e.tipo == "tirar_dados"]


def resolver(g, *, elegir=(), vaciar=False):
    tarjeta = colocar_dracula(g, P0, LINAJE, Zone.MANO)
    g.registrar_habilidades_de(tarjeta)
    jugar_dracula(g, tarjeta)
    responder_dracula(g, elegir=elegir, vaciar=vaciar)
    return tarjeta


class LinajeMaldito1202(PlantillaDracula):
    def test_c1202_entrada_del_catalogo(self):
        e = self.assert_entrada(LINAJE, completo_carta=True)
        resolucion = e["resolucion_talisman"]
        self.assertFalse(resolucion.get("objetivos_declaracion"))
        (tirada, rama) = resolucion["programa"]
        self.assertEqual(tirada["v"], "tirar_dados")
        self.assertEqual(tirada["params"]["caras"], 6)
        self.assertEqual(rama["op"], "si")
        self.assertEqual(rama["condicion"],
                         {"tipo": "dados_paridad", "paridad": "par"})
        self.assertEqual([p["params"]["via"] for p in rama["entonces"]
                          if p["v"] == "suprimir_dano"], ["combate"])
        self.assertEqual(rama["entonces"][1]["params"],
                         {"n": 4, "zonas": ["tope_castillo"], "a": "rival"})
        self.assertEqual([p["params"]["via"] for p in rama["si_no"]
                          if p["v"] == "suprimir_dano"], ["directo"])
        self.assertEqual([p["v"] for p in rama["si_no"]],
                         ["suprimir_dano", "linaje_maldito_beneficio"])

    def _partida(self, semilla, *, cartas_rival=10, aliados=True):
        g = partida_dracula(semilla)
        relleno_dracula(g, P0, Zone.CASTILLO, 8)
        relleno_dracula(g, P1, Zone.CASTILLO, cartas_rival)
        elegir = []
        if aliados:
            elegir = [poner(g, P0, ALIADO_P0, Zone.LINEA_DEFENSA).uid,
                      poner(g, P1, ALIADO_P1, Zone.LINEA_DEFENSA).uid]
        return g, elegir


    def test_c1202_declara_aliados_despues_dado_y_no_antes_de_D(self):
        from myl.engine import Action
        from myl.engine.marcos import MarcoJugada
        for semilla, impar in ((SEMILLA_PAR,False),(SEMILLA_IMPAR,True)):
            with self.subTest(impar=impar):
                g, elegir = self._partida(semilla)
                g.modo_ventana_respuesta = "siempre"
                tarjeta = colocar_dracula(g, P0, LINAJE, Zone.MANO)
                jugar_dracula(g, tarjeta)
                p = g.elecciones[0]
                self.assertEqual(p.tipo.value, "respuesta")
                m = g._marco_por_id(p.marco)
                self.assertIsInstance(m, MarcoJugada)
                self.assertEqual(m.objetivos, ())
                self.assertEqual(dados(g), [])
                while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
                    g.aplicar(Action.no_responder())
                if impar:
                    self.assertEqual(dados(g), [[1]])
                    el = g.elecciones[0]
                    self.assertEqual(el.clave, "linaje_maldito:aliados:0")
                    self.assertEqual((el.minimo, el.maximo), (0,2))
                    self.assertEqual(set(el.candidatos), set(elegir))
                    # La misma pareja recibe ambos beneficios: no segundo selector.
                    responder_dracula(g, elegir=elegir)
                    self.assertEqual(len([e for e in g.log.events
                        if e.tipo=="keyword_concedida" and e.datos.get("cartas")]),1)
                else:
                    self.assertEqual(dados(g), [[4]])
                    self.assertFalse(g.elecciones)

    def test_c1202_par_suprime_dano_de_combate(self):
        g, elegir = self._partida(SEMILLA_PAR)
        tarjeta = resolver(g, elegir=elegir)
        self.assertEqual(dados(g), [[4]])
        self.assertIs(tarjeta.zona, Zone.CEMENTERIO)
        self.assertTrue(g.state.dano_suprimido(P0, "combate"))
        self.assertFalse(g.state.dano_suprimido(P0, "directo"))

    def test_c1202_par_destierra_cuatro_del_tope_rival(self):
        g, elegir = self._partida(SEMILLA_PAR, cartas_rival=10)
        resolver(g, elegir=elegir)
        self.assertEqual(len(castillo(g, P1)), 6)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 4)

    def test_c1202_par_con_menos_de_cuatro_destierra_las_que_hay(self):
        g, elegir = self._partida(SEMILLA_PAR, cartas_rival=2)
        resolver(g, elegir=elegir)
        self.assertEqual(len(castillo(g, P1)), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertTrue(g.state.jugadores[P1].ha_perdido)

    def test_c1202_par_no_regala_fuerza_ni_furia(self):
        g, elegir = self._partida(SEMILLA_PAR)
        a1, a2 = [c for c in g.state.jugadores[P0].linea_defensa] + [
            c for c in g.state.jugadores[P1].linea_defensa]
        base1, base2 = g.fuerza_efectiva(a1), g.fuerza_efectiva(a2)
        resolver(g, elegir=elegir)
        self.assertEqual(g.fuerza_efectiva(a1), base1)
        self.assertEqual(g.fuerza_efectiva(a2), base2)
        self.assertFalse(C.keywords_con_auras(g, a1) & KW_FURIA)
        self.assertFalse(C.keywords_con_auras(g, a2) & KW_FURIA)

    def test_c1202_impar_suprime_dano_directo(self):
        g, elegir = self._partida(SEMILLA_IMPAR)
        resolver(g, elegir=elegir)
        self.assertEqual(dados(g), [[1]])
        self.assertTrue(g.state.dano_suprimido(P0, "directo"))
        self.assertFalse(g.state.dano_suprimido(P0, "combate"))

    def test_c1202_impar_no_destierra_del_castillo_rival(self):
        g, elegir = self._partida(SEMILLA_IMPAR, cartas_rival=10)
        resolver(g, elegir=elegir)
        self.assertEqual(len(castillo(g, P1)), 10)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)

    def test_c1202_impar_dos_aliados_ganan_fuerza_y_furia(self):
        g, elegir = self._partida(SEMILLA_IMPAR)
        a1 = next(c for c in g.state.jugadores[P0].linea_defensa)
        a2 = next(c for c in g.state.jugadores[P1].linea_defensa)
        base1, base2 = g.fuerza_efectiva(a1), g.fuerza_efectiva(a2)
        resolver(g, elegir=elegir)
        self.assertEqual(g.fuerza_efectiva(a1), base1 + 2)
        self.assertEqual(g.fuerza_efectiva(a2), base2 + 2)
        self.assertTrue(C.keywords_con_auras(g, a1) & KW_FURIA)
        self.assertTrue(C.keywords_con_auras(g, a2) & KW_FURIA)

    def test_c1202_impar_sin_objetivos_no_modifica_aliados(self):
        g, elegir = self._partida(SEMILLA_IMPAR)
        a1 = next(c for c in g.state.jugadores[P0].linea_defensa)
        base1 = g.fuerza_efectiva(a1)
        resolver(g, vaciar=True)
        self.assertEqual(g.fuerza_efectiva(a1), base1)
        self.assertFalse(C.keywords_con_auras(g, a1) & KW_FURIA)
        self.assertTrue(g.state.dano_suprimido(P0, "directo"))

    def test_c1202_la_furia_concedida_es_indefinida(self):
        g, elegir = self._partida(SEMILLA_IMPAR)
        a1 = next(c for c in g.state.jugadores[P0].linea_defensa)
        base1 = g.fuerza_efectiva(a1)
        resolver(g, elegir=elegir)
        self.assertTrue(C.keywords_con_auras(g, a1) & KW_FURIA)
        self.assertEqual(g.fuerza_efectiva(a1), base1 + 2)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(C.keywords_con_auras(g, a1) & KW_FURIA)
        # La Fuerza, en cambio, sí es «por el turno».
        self.assertEqual(g.fuerza_efectiva(a1), base1)

    def test_c1202_la_supresion_caduca_al_comienzo_del_turno_propio(self):
        g, elegir = self._partida(SEMILLA_PAR)
        resolver(g, elegir=elegir)
        self.assertTrue(g.state.dano_suprimido(P0, "combate"))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertFalse(g.state.dano_suprimido(P0, "combate"))


if __name__ == "__main__":
    unittest.main()
