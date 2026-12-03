"""Lote 86 de la edicion Dracula: #1088 CARRO SZGANY.

Clausulas:
1. Oro Inicial (palabra clave impresa).
2. En tu Fase Final, Destierra hasta dos cartas de un Cementerio.
3. Mira tantas cartas del tope de tu Castillo como Aliados controles y
   ordenalas.
4. Si controlas Caballeros, Guerreros o Heroes, tu Aliado de mayor coste puede
   portar un Arma adicional.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
CARRO = 1088
CABALLERO = 1053        # Husar Cazador: coste 1, Caballero
GUERRERO = 1062         # Los Szgany: coste 1, Guerrero
HEROE = 1011            # Jonathan Harker: coste 2, Caballero/Heroe
ALTO_NO_RAZA = 1215     # Lord Ruthven: coste 2, Bestia/Dragon/Sombra
BARATO_NO_RAZA = 1050   # Lobos de los Carpatos: coste 1, Bestia


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_carro(seed):
    g = partida_dracula(seed)
    carro = colocar_dracula(g, P0, CARRO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(carro)
    return g, carro


def en_fase_final(g):
    g.state.tp = TP.FASE_FINAL_LIBRE
    g._disparar_ventana("fase_final")


class CarroSzgany1088(PlantillaDracula):
    def test_c1088_entrada_del_catalogo(self):
        e = self.assert_entrada(CARRO, completo_carta=True)
        self.assertTrue(def_de_dracula(CARRO).es_oro_inicial)
        (ff,) = e["programa"]
        self.assertEqual(ff["evento"], "fase_final")
        self.assertEqual(ff["turno"], "propio")
        elegir, mirar = ff["pasos"]
        self.assertEqual(elegir["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in elegir["opciones"]],
                         ["propio", "rival"])
        for opcion in elegir["opciones"]:
            (desterrar,) = opcion["pasos"]
            self.assertEqual(desterrar["v"], "desterrar")
            self.assertEqual(desterrar["params"]["n"], 2)
            self.assertTrue(desterrar["params"]["hasta"])
            self.assertEqual(desterrar["params"]["zonas"], ["cementerio"])
            self.assertEqual(desterrar["params"]["a"], opcion["clave"])
        self.assertEqual(mirar["v"], "mirar")
        self.assertEqual(mirar["params"]["n"],
                         {"tipo": "conteo", "filtro": "aliado", "a": "propio"})
        self.assertEqual(mirar["params"]["zona"], "castillo")
        self.assertNotIn("destinos", mirar["params"])
        (aura,) = e["continuas"]
        self.assertEqual(aura["ambito"], "aliados_propios")
        self.assertEqual(aura["filtro"], {"mayor_coste": True})
        self.assertEqual(aura["efectos"],
                         [{"tipo": "capacidad_armas", "n": 2}])
        razas = {c["filtro"]["raza"]
                 for c in aura["condiciones"][0]["condiciones"]}
        self.assertEqual(razas, {"caballero", "guerrero", "heroe"})

    def test_c1088_fase_final_destierra_dos_del_cementerio_propio(self):
        g, carro = con_carro(1088001)
        poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        c1 = poner(g, P0, BARATO_NO_RAZA, Zone.CEMENTERIO)
        c2 = poner(g, P0, CABALLERO, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        en_fase_final(g)
        responder_dracula(g, opcion="propio", elegir=[c1.uid, c2.uid])
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P0].destierro),
                         sorted([c1.uid, c2.uid]))
        self.assertEqual(g.state.jugadores[P1].destierro, [])

    def test_c1088_fase_final_destierra_dos_del_cementerio_rival(self):
        g, carro = con_carro(1088002)
        poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        c1 = poner(g, P1, BARATO_NO_RAZA, Zone.CEMENTERIO)
        c2 = poner(g, P1, CABALLERO, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        en_fase_final(g)
        responder_dracula(g, opcion="rival", elegir=[c1.uid, c2.uid])
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P1].destierro),
                         sorted([c1.uid, c2.uid]))
        self.assertEqual(g.state.jugadores[P0].destierro, [])

    def test_c1088_fase_final_hasta_cero_no_destierra_y_mira(self):
        g, carro = con_carro(1088003)
        poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        poner(g, P0, BARATO_NO_RAZA, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        en_fase_final(g)
        responder_dracula(g, opcion="propio", vaciar=True)
        self.assertEqual(g.state.jugadores[P0].destierro, [])
        mirar = [e.datos for e in g.state.log.events
                 if e.tipo == "mirar_resuelto"]
        self.assertEqual(len(mirar), 1)
        self.assertEqual(mirar[0]["cantidad"], 1)

    def test_c1088_mira_tantas_cartas_como_aliados_controla(self):
        g, carro = con_carro(1088004)
        for _ in range(3):
            poner(g, P0, BARATO_NO_RAZA, Zone.LINEA_DEFENSA)
        poner(g, P0, BARATO_NO_RAZA, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        en_fase_final(g)
        responder_dracula(g, opcion="propio", vaciar=True)
        calculo = [e.datos for e in g.state.log.events
                   if e.tipo == "mirar_calculo"]
        self.assertEqual(calculo[-1]["resultado"], 3)
        resuelto = [e.datos for e in g.state.log.events
                    if e.tipo == "mirar_resuelto"]
        self.assertEqual(resuelto[0]["cantidad"], 3)

    def test_c1088_ordena_las_cartas_miradas_al_tope(self):
        g, carro = con_carro(1088005)
        poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        poner(g, P0, BARATO_NO_RAZA, Zone.LINEA_ATAQUE)
        poner(g, P0, BARATO_NO_RAZA, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        en_fase_final(g)
        g.aplicar(Action.elegir_opcion("propio"))
        g.aplicar(Action.elegir_cartas(()))
        orden = g.elecciones[0]
        self.assertEqual(orden.tipo.value, "orden")
        primera, segunda = orden.candidatos
        g.aplicar(Action.elegir_orden(segunda))
        g.aplicar(Action.elegir_orden(primera))
        responder_dracula(g)
        tope = list(g.state.jugadores[P0].castillo)[:2]
        self.assertEqual([c.uid for c in tope], [segunda, primera])

    def test_c1088_con_caballero_el_mayor_coste_porta_arma_extra(self):
        g, carro = con_carro(1088006)
        caballero = poner(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        alto = poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(alto), 2)
        self.assertEqual(g.capacidad_armas(caballero), 1)

    def test_c1088_con_guerrero_tambien(self):
        g, carro = con_carro(1088007)
        poner(g, P0, GUERRERO, Zone.LINEA_DEFENSA)
        alto = poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(alto), 2)

    def test_c1088_con_heroe_tambien(self):
        g, carro = con_carro(1088008)
        heroe = poner(g, P0, HEROE, Zone.LINEA_DEFENSA)
        poner(g, P0, BARATO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(heroe), 2)

    def test_c1088_sin_esas_razas_no_hay_arma_extra(self):
        g, carro = con_carro(1088009)
        poner(g, P0, BARATO_NO_RAZA, Zone.LINEA_DEFENSA)
        alto = poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(alto), 1)

    def test_c1088_empate_de_coste_permite_a_los_empatados(self):
        g, carro = con_carro(1088010)
        caballero = poner(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, BARATO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(caballero), 2)
        self.assertEqual(g.capacidad_armas(otro), 2)

    def test_c1088_si_sale_la_raza_habilitante_la_capacidad_cae(self):
        g, carro = con_carro(1088011)
        caballero = poner(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        alto = poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(alto), 2)
        g.state.mover(caballero, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(g.capacidad_armas(alto), 1)

    def test_c1088_el_siguiente_mayor_coste_hereda_la_capacidad(self):
        g, carro = con_carro(1088012)
        poner(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        alto = poner(g, P0, ALTO_NO_RAZA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(alto), 2)
        g.state.mover(alto, Zone.CEMENTERIO, razon="prueba")
        caballero = g.state.jugadores[P0].linea_defensa[0]
        self.assertEqual(g.capacidad_armas(caballero), 2)


if __name__ == "__main__":
    unittest.main()
