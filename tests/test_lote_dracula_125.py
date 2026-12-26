"""Lote 125 de la edicion Dracula: #1089 PLAGA INMUNDA.

Clausulas (texto impreso):
1. «Cuando entra en juego, puedes poner bajo tu control hasta dos cartas de tu
   Cementerio como Aliados sin habilidad de Fuerza 1.»
2. «Por cada efecto oponente, sólo pueden salir del juego hasta dos Aliados que
   controles.»

(1) es data (`poner_en_juego` + `conversion`). (2) se aplica en los cinco verbos
que producen una salida real (Destruir, Desterrar, Subir, Barajar y poner en el
Castillo), con un contador por fuente/efecto/controlador.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
PLAGA = 1089
ALIADO = 1152       # Duque Godofredo, Aliado 2/2
FUENTE = 1055       # Paladin, Aliado neutralizado como fuente oponente
ORO = 1129


def base(seed, *, con_plaga=True):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    plaga = None
    if con_plaga:
        plaga = colocar_dracula(g, P0, PLAGA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(plaga)
    return g, plaga


def aliados(g, jugador=P0, n=4):
    out = []
    for _ in range(n):
        c = colocar_dracula(g, jugador, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_dracula(g, def_de_dracula(ALIADO))
        out.append(c)
    return out


def fuente_rival(g, zona=Zone.LINEA_DEFENSA):
    f = colocar_dracula(g, P1, FUENTE, zona)
    neutralizar_dracula(g, def_de_dracula(FUENTE))
    return f


def jugar_plaga(g, elegir=()):
    plaga = colocar_dracula(g, P0, PLAGA, Zone.MANO)
    jugar_dracula(g, plaga)
    responder_dracula(g, elegir=elegir)
    return plaga


class PlagaInmunda1089(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1089_entrada_del_catalogo(self):
        e = self.assert_entrada(PLAGA, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertTrue(etb["opcional"])
        paso = etb["pasos"][0]
        self.assertEqual(paso, {"v": "poner_en_juego",
                                "params": {"carta": {"ref": "plaga_inmunda_cem"}}})
        (publico,) = etb["objetivos_declaracion"]
        self.assertEqual(publico, {"clave": "plaga_inmunda_cem", "clase": "carta",
                                   "zonas": ["cementerio"], "de": "propio",
                                   "n": 2, "minimo": 0})
        # F1 sin habilidad sigue exigido en la prueba conductual ETB
        # siguiente, con dos impresiones reales y un tercer control.
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"],
                         "limite_salidas_aliados_por_efecto")
        self.assertEqual(restr["n"], 2)
        self.assertEqual(restr["alcance"], "controlador")

    # --- clausula 1: ETB -------------------------------------------------
    def test_c1089_etb_pone_dos_cartas_como_aliados_1_sin_habilidad(self):
        g, _ = base(1251001, con_plaga=False)
        furia = colocar_dracula(g, P0, 1054, Zone.CEMENTERIO)   # Furia impresa
        aura = colocar_dracula(g, P0, ALIADO, Zone.CEMENTERIO)  # +1 a Caballeros
        tercera = colocar_dracula(g, P0, ORO, Zone.CEMENTERIO)
        plaga = jugar_plaga(g, [furia.uid, aura.uid])
        self.assertIs(plaga.zona, Zone.LINEA_DEFENSA)
        for carta in (furia, aura):
            self.assertTrue(carta.zona.en_juego)
            self.assertEqual(carta.controller, P0)
            self.assertEqual(g.state.tipo_efectivo(carta).name, "ALIADO")
            self.assertEqual(g.fuerza_efectiva(carta), 1)
        self.assertFalse(g.es_con_furia(furia))
        self.assertIs(tercera.zona, Zone.CEMENTERIO)

    def test_c1089_etb_puede_poner_una_sola(self):
        g, _ = base(1251002, con_plaga=False)
        uno = colocar_dracula(g, P0, ALIADO, Zone.CEMENTERIO)
        otro = colocar_dracula(g, P0, ORO, Zone.CEMENTERIO)
        jugar_plaga(g, [uno.uid])
        self.assertTrue(uno.zona.en_juego)
        self.assertIs(otro.zona, Zone.CEMENTERIO)

    def test_c1089_etb_puede_declinarse(self):
        g, _ = base(1251003, con_plaga=False)
        carta = colocar_dracula(g, P0, ALIADO, Zone.CEMENTERIO)
        plaga = colocar_dracula(g, P0, PLAGA, Zone.MANO)
        jugar_dracula(g, plaga)
        responder_dracula(g, aceptar=False)
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        self.assertIs(plaga.zona, Zone.LINEA_DEFENSA)

    def test_c1089_etb_solo_toma_de_tu_cementerio(self):
        g, _ = base(1251004, con_plaga=False)
        propio = colocar_dracula(g, P0, ALIADO, Zone.CEMENTERIO)
        rival = colocar_dracula(g, P1, ALIADO, Zone.CEMENTERIO)
        jugar_plaga(g, [propio.uid])
        self.assertTrue(propio.zona.en_juego)
        self.assertIs(rival.zona, Zone.CEMENTERIO)

    def test_c1089_etb_sin_cartas_en_cementerio_no_rompe(self):
        g, _ = base(1251005, con_plaga=False)
        plaga = jugar_plaga(g)
        self.assertIs(plaga.zona, Zone.LINEA_DEFENSA)

    # --- clausula 2: salidas ---------------------------------------------
    def test_c1089_efecto_oponente_solo_destruye_dos(self):
        g, plaga = base(1252001)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        movidas = g.destruir_varias(tropa, razon="destruida", fuente=fuente)
        self.assertEqual(movidas, [])
        self.assertEqual(sum(c.zona.en_juego for c in tropa), 4)
        self.assertEqual(g.elecciones[0].jugador, P1)
        responder_dracula(g, elegir=[c.uid for c in tropa[2:]])
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA] * 2 + [Zone.CEMENTERIO] * 2)

    def test_c1089_el_tercero_y_siguientes_quedan_bloqueados(self):
        g, plaga = base(1252002)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        g.destruir_varias(tropa[:2], razon="destruida", fuente=fuente)
        movidas = g.destruir_varias(tropa[2:], razon="destruida",
                                    fuente=fuente)
        self.assertEqual(movidas, [])
        self.assertEqual(sum(c.zona.en_juego for c in tropa), 2)

    def test_c1089_cada_accion_tiene_su_cupo(self):
        g, plaga = base(1252003)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        g._criterio_accion_actual = "test:accion:1"
        self.assertEqual(len(g.destruir_varias(
            tropa[:2], razon="destruida", fuente=fuente)), 2)
        g._criterio_accion_actual = "test:accion:2"
        self.assertEqual(len(g.destruir_varias(
            tropa[2:], razon="destruida", fuente=fuente)), 2)

    def test_c1089_cada_fuente_tiene_su_cupo(self):
        g, plaga = base(1252004)
        f1 = fuente_rival(g)
        f2 = fuente_rival(g)
        tropa = aliados(g)
        g._criterio_accion_actual = "test:accion:1"
        self.assertEqual(len(g.destruir_varias(
            tropa[:2], razon="destruida", fuente=f1)), 2)
        self.assertEqual(len(g.destruir_varias(
            tropa[2:], razon="destruida", fuente=f2)), 2)

    def test_c1089_tu_propio_efecto_no_esta_limitado(self):
        g, plaga = base(1252005)
        fuente = colocar_dracula(g, P0, FUENTE, Zone.LINEA_DEFENSA)
        neutralizar_dracula(g, def_de_dracula(FUENTE))
        tropa = aliados(g)
        self.assertEqual(len(g.destruir_varias(
            tropa, razon="destruida", fuente=fuente)), 4)

    def test_c1089_no_protege_aliados_rivales(self):
        g, plaga = base(1252006)
        fuente = fuente_rival(g)
        tropa = aliados(g, P1)
        self.assertEqual(len(g.destruir_varias(
            tropa, razon="destruida", fuente=fuente)), 4)

    def test_c1089_no_protege_oros(self):
        g, plaga = base(1252007)
        fuente = fuente_rival(g)
        oros = [colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
                for _ in range(3)]
        self.assertEqual(len(g.destruir_varias(
            oros, razon="destruida", fuente=fuente)), 3)

    def test_c1089_combate_no_es_efecto_oponente(self):
        g, plaga = base(1252008)
        tropa = aliados(g)
        self.assertEqual(len(g.destruir_varias(
            tropa, razon="destruido_combate")), 4)

    def test_c1089_coste_no_es_efecto_oponente(self):
        g, plaga = base(1252009)
        tropa = aliados(g)
        self.assertEqual(len(g.destruir_varias(
            tropa, razon="coste_destruir")), 4)

    def test_c1089_tope_en_desterrar(self):
        g, plaga = base(1252010)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        movidas = g.desterrar_varias(tropa, razon="desterrada",
                                     fuente=fuente)
        self.assertEqual(movidas, [])
        self.assertEqual(g.elecciones[0].jugador, P1)
        responder_dracula(g, elegir=[c.uid for c in tropa[2:]])
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA] * 2 + [Zone.DESTIERRO] * 2)

    def test_c1089_tope_en_subir(self):
        g, plaga = base(1252011)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        movidas = g.subir_varias(tropa, razon="subida_a_mano",
                                 fuente=fuente)
        self.assertEqual(movidas, [])
        self.assertEqual(g.elecciones[0].jugador, P1)
        responder_dracula(g, elegir=[c.uid for c in tropa[2:]])
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA] * 2 + [Zone.MANO] * 2)

    def test_c1089_tope_en_barajar(self):
        g, plaga = base(1252012)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        res = [E._barajar_una(g, c, "barajada", fuente=fuente)
               for c in tropa]
        self.assertEqual(sum(1 for r in res if r >= 0), 2)
        self.assertEqual(sum(c.zona is Zone.CASTILLO for c in tropa), 2)

    def test_c1089_tope_en_poner_en_castillo(self):
        g, plaga = base(1252013)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        estados = [
            g.resolver_poner_en_castillo(
                c, "fondo", jugador=P0, fuente=fuente,
                razon="poner_en_castillo",
            ).get("estado")
            for c in tropa
        ]
        self.assertEqual(estados.count("resuelto"), 2)
        self.assertEqual(estados.count("bloqueado"), 2)

    def test_c1089_elige_antes_de_barajar_lote(self):
        g, _ = base(1252019)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        self.assertEqual(E._barajar_lote_mesa(
            g, P1, tropa, fuente=fuente, razon="barajada"), [])
        self.assertEqual(g.elecciones[0].jugador, P1)
        self.assertTrue(all(c.zona.en_juego for c in tropa))
        responder_dracula(g, elegir=[c.uid for c in tropa[2:]])
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA] * 2 + [Zone.CASTILLO] * 2)

    def test_c1089_elige_antes_de_ordenar_lote_de_castillo(self):
        g, _ = base(1252020)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        resultado = g.resolver_varios_poner_en_castillo(
            tropa, "fondo", jugador=P1, fuente=fuente)
        self.assertEqual(resultado["estado"], "pendiente_plaga")
        self.assertEqual(g.elecciones[0].jugador, P1)
        self.assertTrue(all(c.zona.en_juego for c in tropa))
        responder_dracula(g, elegir=[c.uid for c in tropa[2:]])
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA] * 2 + [Zone.CASTILLO] * 2)

    def test_c1089_la_plaga_puede_ser_una_de_las_dos_que_salen(self):
        g, plaga = base(1252014)
        fuente = fuente_rival(g)
        tropa = aliados(g, n=3)
        movidas = g.destruir_varias(
            [plaga] + tropa, razon="destruida", fuente=fuente)
        self.assertEqual(movidas, [])
        responder_dracula(g, elegir=[plaga.uid, tropa[-1].uid])
        self.assertIs(plaga.zona, Zone.CEMENTERIO)
        self.assertIs(tropa[-1].zona, Zone.CEMENTERIO)
        self.assertEqual(sum(c.zona.en_juego for c in tropa), 2)

    def test_c1089_efecto_oponente_real_solo_dos(self):
        g, plaga = base(1252018, con_plaga=True)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        tropa = aliados(g, n=3)
        dragon = colocar_dracula(g, P1, 1157, Zone.MANO)  # ETB: destruye <=2
        propio = aliados(g, P1, n=1)[0]
        jugar_dracula(g, dragon)
        self.assertTrue(g.elecciones)
        eleccion = g.elecciones[0]
        self.assertTrue(eleccion.clave.startswith("plaga_salidas:"))
        self.assertEqual(eleccion.jugador, P1)
        self.assertEqual((eleccion.minimo, eleccion.maximo), (2, 2))
        self.assertEqual(set(eleccion.candidatos), {c.uid for c in [plaga, *tropa]})
        self.assertTrue(all(c.zona.en_juego for c in [plaga, propio, *tropa]))
        responder_dracula(g, elegir=[tropa[1].uid, tropa[2].uid])
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertTrue(plaga.zona.en_juego)
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA, Zone.CEMENTERIO, Zone.CEMENTERIO])
        self.assertEqual(sum(c.zona.en_juego for c in [plaga] + tropa), 2)
        self.assertEqual(sum(c.zona is Zone.CEMENTERIO
                             for c in [plaga] + tropa), 2)

    def test_c1089_sin_plaga_no_hay_tope(self):
        g, plaga = base(1252015, con_plaga=False)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        self.assertEqual(len(g.destruir_varias(
            tropa, razon="destruida", fuente=fuente)), 4)

    def test_c1089_plaga_en_cementerio_no_protege(self):
        g, _ = base(1252016, con_plaga=False)
        plaga = colocar_dracula(g, P0, PLAGA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(plaga)
        fuente = fuente_rival(g)
        tropa = aliados(g)
        self.assertEqual(len(g.destruir_varias(
            tropa, razon="destruida", fuente=fuente)), 4)

    def test_c1089_fuente_oponente_fuera_de_juego_tambien_cuenta(self):
        g, plaga = base(1252017)
        fuente = fuente_rival(g, Zone.CEMENTERIO)
        tropa = aliados(g)
        self.assertEqual(g.destruir_varias(
            tropa, razon="destruida", fuente=fuente), [])
        self.assertEqual(g.elecciones[0].jugador, P1)
        responder_dracula(g, elegir=[c.uid for c in tropa[2:]])
        self.assertEqual([c.zona for c in tropa],
                         [Zone.LINEA_DEFENSA] * 2 + [Zone.CEMENTERIO] * 2)


if __name__ == "__main__":
    unittest.main()
