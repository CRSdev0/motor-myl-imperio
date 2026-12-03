"""F4 D.CONTCEM C1: continuas y restricciones con la fuente en el Cementerio.

Una declaración con ``zona: "cementerio"`` rige solo mientras la copia fuente
está en el Cementerio de su dueño. Las declaraciones sin ``zona`` siguen
rigiendo solo en juego (no regresión).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, DB, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_continuas_ampliadas import declarar_aura, declarar_restr  # noqa: E402
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1


def montar(seed=900):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 10)
    relleno(g, P1, Zone.CASTILLO, 10)
    return g


class FuentesEnCementerio(PlantillaCartas):
    def test_continua_desde_cementerio_aplica(self):
        g = montar(901)
        fuente = colocar(g, P0, 158, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 2}],
                      ambito="aliados_propios", zona="cementerio")
        self.assertEqual(g.fuerza_efectiva(aliado), 2 + 2)

    def test_la_continua_deja_de_aplicar_al_salir_del_cementerio(self):
        g = montar(902)
        fuente = colocar(g, P0, 158, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 2}],
                      ambito="aliados_propios", zona="cementerio")
        self.assertEqual(g.fuerza_efectiva(aliado), 4)
        g.state.mover(fuente, Zone.MANO, razon="test_cem")
        self.assertEqual(g.fuerza_efectiva(aliado), 2)

    def test_continua_sin_zona_en_cementerio_no_aplica(self):
        g = montar(903)
        fuente = colocar(g, P0, 158, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 2}],
                      ambito="aliados_propios")
        self.assertEqual(g.fuerza_efectiva(aliado), 2)

    def test_continua_con_zona_cementerio_en_juego_no_aplica(self):
        g = montar(904)
        fuente = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 2}],
                      ambito="aliados_propios", zona="cementerio")
        self.assertEqual(g.fuerza_efectiva(aliado), 2)

    def test_restriccion_desde_cementerio_protege_la_habilidad(self):
        g = montar(905)
        fuente = colocar(g, P0, 158, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        declarar_restr(g, fuente, objetivo="aliado",
                       prohibe="perder_habilidad", alcance="controlador",
                       zona="cementerio")
        self.assertEqual(E.perder_habilidad(g, P1, carta=aliado.uid), [])
        self.assertFalse(C.silenciada(g, aliado))

    def test_restriccion_sin_zona_en_cementerio_no_aplica(self):
        g = montar(906)
        fuente = colocar(g, P0, 158, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        declarar_restr(g, fuente, objetivo="aliado",
                       prohibe="perder_habilidad", alcance="controlador")
        self.assertEqual(E.perder_habilidad(g, P1, carta=aliado.uid),
                         [aliado.uid])
        self.assertTrue(C.silenciada(g, aliado))


class CartasContcem(PlantillaCartas):
    def test_c058_cementerio_da_1_de_fuerza_a_los_aliados_de_coste_3_o_mas(self):
        g = montar(910)
        colocar(g, P0, 58, Zone.CEMENTERIO)
        caro = colocar(g, P0, 33, Zone.LINEA_DEFENSA)    # coste 3
        barato = colocar(g, P0, 77, Zone.LINEA_DEFENSA)  # coste 1
        self.assertEqual(g.fuerza_efectiva(caro), 5 + 1)
        self.assertEqual(g.fuerza_efectiva(barato), 2)
        self.assert_entrada(58, completo_carta=True)

    def test_c058_busca_y_juega_un_aliado_de_coste_3_reducido(self):
        g = montar(914)
        t = colocar(g, P0, 58, Zone.MANO)
        caro = colocar(g, P0, 33, Zone.CASTILLO)      # coste 3, fuerza 5
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        responder(g, elegir=[caro.uid])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(caro.controller, P0)

    def test_c058_no_ofrece_aliados_de_coste_menor_que_3(self):
        g = montar(915)
        t = colocar(g, P0, 58, Zone.MANO)
        barato = colocar(g, P0, 77, Zone.CASTILLO)     # coste 1
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        if g.elecciones:
            self.assertNotIn(barato.uid, g.elecciones[0].candidatos)
        self.assertIs(barato.zona, Zone.CASTILLO)

    def test_c058_el_aliado_jugado_no_puede_ser_cancelado_este_turno(self):
        from myl.engine.cards import estado_temporal

        g = montar(916)
        t = colocar(g, P0, 58, Zone.MANO)
        caro = colocar(g, P0, 33, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        responder(g, elegir=[caro.uid])
        self.assertTrue(estado_temporal(caro, "no_cancelable"))

    def test_c103_cementerio_impide_perder_la_habilidad(self):
        g = montar(911)
        fuente = colocar(g, P0, 103, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        self.assertEqual(E.perder_habilidad(g, P1, carta=aliado.uid), [])
        self.assertFalse(C.silenciada(g, aliado))
        g.state.mover(fuente, Zone.MANO, razon="test_c103")
        self.assertEqual(E.perder_habilidad(g, P1, carta=aliado.uid),
                         [aliado.uid])
        self.assert_entrada(103, completo_carta=True)

    def test_c103_se_juega_al_comienzo_de_cualquier_fase(self):
        e = self.assert_entrada(103, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["momentos"],
                         ["cualquier_fase"])

    def test_c103_baraja_hasta_una_sin_habilidad_no_oro(self):
        g = montar(917)
        t = colocar(g, P0, 103, Zone.MANO)
        silenciado = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        self.assertEqual(E.perder_habilidad(g, P0, carta=silenciado.uid,
                                           duracion="fin_de_turno"),
                         [silenciado.uid])
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="1", elegir=[silenciado.uid])
        self.assertIs(silenciado.zona, Zone.CASTILLO)

    def test_c103_muestra_dos_aliados_del_tope_y_los_pone_en_mano(self):
        g = montar(918)
        t = colocar(g, P0, 103, Zone.MANO)
        relleno(g, P0, Zone.CASTILLO, 10)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="0")
        aliados = [c for c in g.state.jugadores[P0].mano
                   if c.def_id in DB and DB.get(c.def_id).tipo.value == "Aliado"]
        self.assertGreaterEqual(len(aliados), 1)
        self.assertIn("ascenso_de_enoc_dos_aliados",
                      [e.datos.get("motivo") for e in g.state.log.events])


class SegundoSello140(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        t = colocar(g, P0, 140, Zone.MANO)
        sello = colocar(g, P0, 169, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        return g, t, sello

    def test_c140_entrada_del_catalogo(self):
        e = self.assert_entrada(140, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        self.assertEqual([m["id"] for m in res["modos_declaracion"]],
                         ["fuerza_y_destierro", "dano_sello"])
        self.assertEqual(res["modos_declaracion"][0]
                         ["objetivos_declaracion"][0]["n"], 2)

    def test_c140_modo_fuerza_da_2_y_manda_el_dano_al_destierro(self):
        from myl.engine.cards import destino_dano_combate

        g, t, sello = self._montar(930)
        a1 = colocar(g, P0, 77, Zone.LINEA_DEFENSA)    # fuerza 2
        a2 = colocar(g, P1, 158, Zone.LINEA_DEFENSA)   # fuerza 3
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="fuerza_y_destierro",
                  elegir=[a1.uid, a2.uid, sello.uid])
        self.assertEqual(g.fuerza_efectiva(a1), 4)
        self.assertEqual(g.fuerza_efectiva(a2), 5)
        self.assertEqual(destino_dano_combate(a1), "destierro")
        self.assertEqual(destino_dano_combate(a2), "destierro")
        self.assertIs(sello.zona, Zone.MANO)

    def test_c140_modo_fuerza_admite_cero_objetivos(self):
        g, t, sello = self._montar(931)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="fuerza_y_destierro", elegir=[sello.uid])
        self.assertIs(sello.zona, Zone.MANO)

    def test_c140_modo_dano_aumenta_el_dano_directo_de_tus_sello(self):
        g, t, _sello = self._montar(932)
        sello_mesa = colocar(g, P0, 169, Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P1].castillo)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="dano_sello")
        self.assertEqual(g.bonus_dano_fuente(sello_mesa), 1)
        E.botar(g, P0, 1, a="rival", fuente=sello_mesa)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 2)

    def test_c140_el_aumento_dura_solo_el_turno(self):
        g, t, _sello = self._montar(933)
        sello_mesa = colocar(g, P0, 169, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="dano_sello")
        self.assertEqual(g.bonus_dano_fuente(sello_mesa), 1)
        g._concluir_efectos_de_turno()
        self.assertEqual(g.bonus_dano_fuente(sello_mesa), 0)

    def test_c140_el_aumento_no_alcanza_a_otras_fuentes(self):
        g, t, _sello = self._montar(934)
        no_sello = colocar(g, P0, 283, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="dano_sello")
        self.assertEqual(g.bonus_dano_fuente(no_sello), 0)


class SellosCementerio(PlantillaCartas):
    def test_c140_sellos_en_el_cementerio_no_pueden_ser_desterrados(self):
        g = montar(920)
        colocar(g, P0, 140, Zone.CEMENTERIO)
        sello = colocar(g, P0, 169, Zone.CEMENTERIO)
        otro = colocar(g, P0, 158, Zone.CEMENTERIO)
        self.assertEqual(E.desterrar(g, P0, carta=sello.uid, zonas=("cementerio",)), [])
        self.assertIs(sello.zona, Zone.CEMENTERIO)
        self.assertEqual(E.desterrar(g, P0, carta=otro.uid, zonas=("cementerio",)), [otro.uid])
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c140_la_proteccion_termina_al_salir_del_cementerio(self):
        g = montar(921)
        fuente = colocar(g, P0, 140, Zone.CEMENTERIO)
        sello = colocar(g, P0, 169, Zone.CEMENTERIO)
        self.assertEqual(E.desterrar(g, P0, carta=sello.uid, zonas=("cementerio",)), [])
        g.state.mover(fuente, Zone.MANO, razon="test_c140")
        self.assertEqual(E.desterrar(g, P0, carta=sello.uid, zonas=("cementerio",)), [sello.uid])

    def test_c140_no_protege_los_sellos_del_rival(self):
        g = montar(922)
        colocar(g, P0, 140, Zone.CEMENTERIO)
        sello_rival = colocar(g, P1, 169, Zone.CEMENTERIO)
        self.assertEqual(E.desterrar(g, P1, carta=sello_rival.uid, zonas=("cementerio",)),
                         [sello_rival.uid])

    def test_c169_el_dano_de_un_sello_no_consume_el_escudo(self):
        g = montar(923)
        colocar(g, P0, 169, Zone.CEMENTERIO)
        sello = colocar(g, P0, 140, Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P1].castillo)
        g.state.jugadores[P1].escudos_dano.append({"fuente": None, "turno": 1})
        E.botar(g, P0, 1, a="rival", fuente=sello)
        # El escudo NO se consumi?: el da?o del Sello no es reducible.
        self.assertEqual(len(g.state.jugadores[P1].escudos_dano), 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 1)

    def test_c169_el_dano_de_otra_fuente_si_consume_el_escudo(self):
        g = montar(924)
        colocar(g, P0, 169, Zone.CEMENTERIO)
        no_sello = colocar(g, P0, 283, Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P1].castillo)
        g.state.jugadores[P1].escudos_dano.append({"fuente": None, "turno": 1})
        E.botar(g, P0, 1, a="rival", fuente=no_sello)
        self.assertEqual(g.state.jugadores[P1].escudos_dano, [])
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)

    def test_c169_entrada_y_talisman(self):
        e = self.assert_entrada(169, completo_carta=True)
        pasos = e["resolucion_talisman"]["programa"]
        self.assertEqual(pasos[0]["v"], "buscar")
        self.assertEqual(pasos[0]["params"]["filtro"], "nombre_sello")
        self.assertEqual(pasos[1]["params"]["n"]["tipo"], "historial")


if __name__ == "__main__":
    unittest.main()
