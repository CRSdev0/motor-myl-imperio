"""Revisión carta a carta de Vigilantes contra el texto impreso.

Cada prueba fija una cláusula que el catálogo resolvía distinto de lo impreso
(o que no resolvía). Las que comparten carta con otra edición comprueban
además que las dos impresiones llevan el mismo programa: en una partida mixta
la misma carta no puede comportarse de dos maneras.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    eventos, partida, poner_oro_en_reserva, relleno,
)
from myl.engine.efectos import barajar  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from test_cartas_oleada3_fuerza import (  # noqa: E402
    a_fase_final, activaciones, activar, montar_turno, responder,
)
from test_combate_eventos import preparar as preparar_combate  # noqa: E402

P0, P1 = 0, 1
ALIADO_1 = 158          # coste 1
ALIADO_2 = 9            # coste 2
TALISMAN = 24
ORO = 212
TOTEM = 64              # coste 2


def montar(seed, turno_de=P0):
    g = partida(seed)
    for j in (P0, P1):
        relleno(g, j, Zone.CASTILLO, 14, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    return g


def oros(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def responder_con(g, inst, jugador):
    """Responde a la jugada en curso con ``inst``."""
    acciones = [a for a in g.respuestas_legales(jugador, g.en_curso[-1])
                if a.uid == inst.uid]
    assert acciones, "la respuesta no se ofrece"
    g.aplicar(acciones[0])


class GranDiluvioAnula(PlantillaCartas):
    def _anular(self, seed, modo):
        g = montar(seed)
        g.modo_ventana_respuesta = "siempre"
        totem = colocar(g, P0, TOTEM, Zone.MANO)
        oros(g, P0, 2)
        diluvio = colocar(g, P1, 21, Zone.MANO)
        extra = colocar(g, P1, TALISMAN, Zone.MANO)
        oros(g, P1, 2)
        topes = {j: [c.uid for c in list(g.state.jugadores[j].castillo)[:3]]
                 for j in (P0, P1)}
        g.aplicar(Action.jugar(totem.uid))
        responder_con(g, diluvio, P1)
        responder(g, opcion=modo, elegir=[extra.uid])
        return g, totem, extra, topes

    def test_anula_la_jugada_y_destierra_tres_del_castillo_rival(self):
        g, totem, extra, topes = self._anular(3001, "anular_castillo_rival")
        self.assertTrue(eventos(g, "jugada_anulada"))
        self.assertIs(totem.zona, Zone.DESTIERRO)
        self.assertIs(extra.zona, Zone.CEMENTERIO)      # coste reducido
        for uid in topes[P0]:
            self.assertIs(g._buscar_instancia(uid).zona, Zone.DESTIERRO)
        for uid in topes[P1]:
            self.assertIs(g._buscar_instancia(uid).zona, Zone.CASTILLO)

    def test_un_castillo_puede_ser_el_propio(self):
        g, totem, _, topes = self._anular(3002, "anular_castillo_propio")
        self.assertIs(totem.zona, Zone.DESTIERRO)
        for uid in topes[P1]:
            self.assertIs(g._buscar_instancia(uid).zona, Zone.DESTIERRO)

    def test_no_anula_un_aliado(self):
        g = montar(3003)
        g.modo_ventana_respuesta = "siempre"
        aliado = colocar(g, P0, ALIADO_1, Zone.MANO)
        oros(g, P0, 1)
        diluvio = colocar(g, P1, 21, Zone.MANO)
        oros(g, P1, 3)
        g.aplicar(Action.jugar(aliado.uid))
        marco = g.en_curso[-1] if g.en_curso else None
        self.assertFalse(marco is not None and any(
            a.uid == diluvio.uid for a in g.respuestas_legales(P1, marco)))

    def test_en_la_vigilia_no_se_ofrece_el_modo_de_anular(self):
        g = montar(3004)
        colocar(g, P1, TOTEM, Zone.LINEA_APOYO)
        diluvio = colocar(g, P0, 21, Zone.MANO)
        oros(g, P0, 3)
        g.aplicar(Action.jugar(diluvio.uid))
        self.assertEqual(set(g.elecciones[0].opciones),
                         {"oponente_descarta_dos",
                          "cada_jugador_elige_un_aliado"})


class QuintoSello(PlantillaCartas):
    def test_juega_un_sello_del_cementerio_pagando_su_coste(self):
        g = montar(3011)
        quinto = colocar(g, P0, 62, Zone.MANO)
        sello = colocar(g, P0, 169, Zone.CEMENTERIO)
        coste = def_de(169).coste_oro
        oros(g, P0, 1 + coste)
        g.aplicar(Action.jugar(quinto.uid))
        while g.elecciones and not g.elecciones[0].clave.startswith("jugar"):
            e = g.elecciones[0]
            g.aplicar(Action.no_responder() if e.tipo.value == "respuesta"
                      else Action.elegir_cartas(e.candidatos[:e.minimo]))
        self.assertIn(sello.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((sello.uid,)))
        responder(g)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)
        jugadas = [e.datos.get("carta") for e in eventos(g, "jugada_declarada")]
        self.assertIn(sello.uid, jugadas)

    def test_sin_oro_para_el_sello_no_se_ofrece(self):
        g = montar(3012)
        quinto = colocar(g, P0, 62, Zone.MANO)
        sello = colocar(g, P0, 169, Zone.CEMENTERIO)
        oros(g, P0, def_de(169).coste_oro)              # falta uno
        g.aplicar(Action.jugar(quinto.uid))
        responder(g, elegir=[])
        self.assertIs(sello.zona, Zone.CEMENTERIO)
        self.assertFalse(g.elecciones)

    def _entradas(self, g, jugador, n):
        for _ in range(n):
            c = colocar(g, jugador, ALIADO_1, Zone.LINEA_DEFENSA)
            g._registrar_entrada_para_limites(c)

    def test_desde_el_cementerio_limita_a_cinco_aliados_por_turno(self):
        for dueno in (P0, P1):
            with self.subTest(dueno=dueno):
                g = montar(3013)
                colocar(g, dueno, 62, Zone.CEMENTERIO)
                self._entradas(g, P0, 4)
                aliado = colocar(g, P0, ALIADO_1, Zone.MANO)
                totem = colocar(g, P0, TOTEM, Zone.MANO)
                self.assertTrue(g.puede_entrar_en_juego(aliado, P0)[0])
                self._entradas(g, P0, 1)
                self.assertFalse(g.puede_entrar_en_juego(aliado, P0)[0])
                self.assertTrue(g.puede_entrar_en_juego(totem, P0)[0])
                rival = colocar(g, P1, ALIADO_1, Zone.MANO)
                self.assertTrue(g.puede_entrar_en_juego(rival, P1)[0])

    def test_fuera_del_cementerio_no_limita(self):
        g = montar(3014)
        colocar(g, P0, 62, Zone.DESTIERRO)
        self._entradas(g, P0, 6)
        aliado = colocar(g, P0, ALIADO_1, Zone.MANO)
        self.assertTrue(g.puede_entrar_en_juego(aliado, P0)[0])


class Valefor(PlantillaCartas):
    def _golpear(self, seed, opcion):
        g = partida(seed)
        valefor = colocar(g, P0, 75, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(valefor)
        preparar_combate(g, valefor)
        tope = [c.uid for c in list(g.state.jugadores[P0].castillo)[:3]]
        g._asignar_dano()
        responder(g, opcion=opcion, elegir=tope)
        return g, valefor, tope

    def test_puede_mirar_tres_en_vez_de_convertirse(self):
        g, valefor, tope = self._golpear(3021, "mirar_tres")
        self.assertIs(g.state.tipo_efectivo(valefor), CardType.ALIADO)
        zonas = [g._buscar_instancia(u).zona for u in tope]
        self.assertEqual(sorted(z.name for z in zonas),
                         ["CASTILLO", "CEMENTERIO", "MANO"])
        resto = tope[zonas.index(Zone.CASTILLO)]
        self.assertEqual(g.state.jugadores[P0].castillo[0].uid, resto)

    def test_convertirse_sigue_disponible(self):
        g, valefor, _ = self._golpear(3022, "convertir_en_azi")
        self.assertIs(valefor.zona, Zone.ORO_PAGADO)


class DestierroAlJugar(PlantillaCartas):
    #: «Cuando lo juegues, Destiérralo»: el destino no depende de resolverse.
    NUMEROS = (20, 39, 138, 192, 254, 259, 260, 280, 292, 302)

    def test_todas_lo_declaran(self):
        for n in self.NUMEROS:
            with self.subTest(numero=n):
                self.assertIs(entrada_de(n)["resolucion_talisman"].get(
                    "destierro_al_declarar"), True)

    def test_anulada_termina_en_el_destierro(self):
        for n in (20, 254):
            with self.subTest(numero=n):
                g = montar(3030 + n)
                g.modo_ventana_respuesta = "siempre"
                t = colocar(g, P0, n, Zone.MANO)
                oros(g, P0, def_de(n).coste_oro)
                diluvio = colocar(g, P1, 21, Zone.MANO)
                g.habilidades[diluvio.def_id] = {
                    "nombre": "Fixture anulador", "texto": "Anula una carta.",
                    "resolucion_talisman": {
                        "objetivos_declaracion": [{
                            "clave": "a", "clase": "jugada_en_curso",
                            "de": "rival", "n": 1, "minimo": 1}],
                        "respuesta": {"categoria": "anular"},
                        "programa": [{"v": "anular", "params": {
                            "carta": {"ref": "a"}}}]}}
                oros(g, P1, 3)
                g.aplicar(Action.jugar(t.uid))
                responder_con(g, diluvio, P1)
                responder(g)
                self.assertTrue(eventos(g, "jugada_anulada"))
                self.assertIs(t.zona, Zone.DESTIERRO)


class Costes(PlantillaCartas):
    def test_reduccion_sin_minimo_impreso_no_baja_de_uno(self):
        for n in (3, 33, 123):
            with self.subTest(numero=n):
                for decl in entrada_de(n)["coste_propio"]:
                    self.assertNotIn("minimo", decl)

    def test_kirin_queda_convertida_en_oro_sin_habilidad(self):
        g = montar(3041)
        kirin = colocar(g, P0, 284, Zone.RESERVA_ORO)
        blanco = colocar(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        acc = activaciones(g, kirin)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g, elegir=[blanco.uid])
        self.assertIs(kirin.zona, Zone.ORO_PAGADO)
        self.assertIsNotNone(kirin.conversion)
        self.assertIsNotNone(blanco.conversion)

    def test_don_de_belial_se_ofrece_sin_oro_en_la_mano(self):
        # El Oro que sube a la mano es el que cumple la segunda parte.
        g = montar(3042)
        don = colocar(g, P0, 239, Zone.RESERVA_ORO)
        otro = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        activar(g, don, 0, otro.uid)
        self.assertIs(otro.zona, Zone.ORO_PAGADO)

    def test_barajarlo_para_es_coste(self):
        for n in (32, 52):
            with self.subTest(numero=n):
                d = next(p for p in entrada_de(n)["programa"]
                         if p["evento"] == "dano_combate")
                self.assertEqual(d["coste"]["accion"], "barajar")


class Limites(PlantillaCartas):
    def test_belial_comparte_el_limite_entre_copias(self):
        g = montar_turno(3051)
        a = colocar(g, P0, 237, Zone.CEMENTERIO)
        b = colocar(g, P0, 237, Zone.CEMENTERIO)
        self.assertTrue(activaciones(g, b))
        activar(g, a)
        self.assertIs(a.zona, Zone.MANO)
        self.assertFalse(activaciones(g, b))

    def test_pecado_original_tres_veces_entre_todas_las_copias(self):
        g = montar(3052)
        for _ in range(2):
            c = colocar(g, P0, 273, Zone.CEMENTERIO)
            g.registrar_habilidades_de(c)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        antes = len(g.state.jugadores[P1].destierro)
        for _ in range(3):
            aliado = colocar(g, P1, ALIADO_1, Zone.MANO)
            oros(g, P1, 1)
            g.aplicar(Action.jugar(aliado.uid))
            responder(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro) - antes, 3)

    def test_nephilim_solo_cuenta_aliados_titan(self):
        n = entrada_de(163)["activadas"][0]["programa"][0]["params"]["n"]
        self.assertEqual(n["filtro"], "aliado_titan")

    def test_brujas_de_belial_debe_atacar_solo_este_turno(self):
        pasos = entrada_de(238)["resolucion_talisman"]["programa"]
        dur = {p["params"].get("estado"): p["params"]["duracion"]
               for p in pasos}
        self.assertEqual(dur["debe_atacar"], "turno")
        self.assertEqual(dur["indestructible"], "proximo_turno")


class Alcances(PlantillaCartas):
    def test_nimrod_pone_cualquier_carta_de_un_cementerio(self):
        g = partida(3061)
        nimrod = colocar(g, P0, 84, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(nimrod)
        preparar_combate(g, nimrod)
        carta = colocar(g, P1, TOTEM, Zone.CEMENTERIO)
        g._asignar_dano()
        responder(g, elegir=[carta.uid])
        self.assertIs(nimrod.zona, Zone.CASTILLO)
        self.assertTrue(carta.zona.en_juego)
        self.assertIs(g.state.tipo_efectivo(carta), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(carta), 3)

    def test_guerrillero_se_puede_jugar_al_comienzo_de_ambas_vigilias(self):
        self.assertEqual(entrada_de(282)["momentos_jugar"],
                         ["vigilia_inicio", "vigilia_oponente"])

    def test_tesoro_de_los_cesares_deja_el_resto_en_el_tope(self):
        g = montar(3062)
        tope = [c.uid for c in list(g.state.jugadores[P0].castillo)[:3]]
        for _ in range(2):
            colocar(g, P0, ORO, Zone.RESERVA_ORO)
        tesoro = colocar(g, P0, 261, Zone.MANO)
        poner_oro_en_reserva(g, tesoro)
        responder(g, elegir=tope[:2])
        self.assertEqual([g._buscar_instancia(u).zona for u in tope],
                         [Zone.MANO, Zone.MANO, Zone.CASTILLO])
        self.assertEqual(g.state.jugadores[P0].castillo[0].uid, tope[2])

    def test_eva_busca_aunque_solo_quede_uno_de_los_dos_tipos(self):
        g = partida(3063)
        eva = colocar(g, P0, 271, Zone.LINEA_DEFENSA)
        g.state.jugadores[P0].castillo.clear()
        tal = colocar(g, P0, TALISMAN, Zone.CASTILLO)
        colocar(g, P0, ORO, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        oros(g, P0, 1)
        activar(g, eva, 0, tal.uid)
        self.assertIs(tal.zona, Zone.MANO)

    def test_camael_el_oponente_elige_que_baraja(self):
        g = montar(3064)
        camael = colocar(g, P0, 71, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(camael)
        colocar(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        x = colocar(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        y = colocar(g, P1, TOTEM, Zone.LINEA_APOYO)
        paso = next(p for p in entrada_de(71)["programa"]
                    if p["evento"] == "jugada")["pasos"][1]
        barajar(g, P0, fuente=camael, **paso["params"])
        self.assertEqual(g.elecciones[0].jugador, P1)
        self.assertEqual(set(g.elecciones[0].candidatos), {x.uid, y.uid})

    def test_danel_no_roba_por_el_arma_que_descarta_el_rival(self):
        g = montar(3065)
        for j in (P0, P1):
            g.state.jugadores[j].mano.clear()
        danel = colocar(g, P0, 70, Zone.MANO)
        colocar(g, P0, TALISMAN, Zone.MANO)
        colocar(g, P1, 43, Zone.MANO)
        oros(g, P0, def_de(70).coste_oro)
        g.aplicar(Action.jugar(danel.uid))
        responder(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_leviathan_baraja_el_oro_en_tu_fase_final_no_en_la_del_rival(self):
        g = montar_turno(3066)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        lev = colocar(g, P0, 11, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(lev)
        colocar(g, P0, ORO, Zone.RESERVA_ORO)
        robado = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        activar(g, lev, 0, robado.uid)
        self.assertEqual(robado.controller, P0)
        a_fase_final(g)
        responder(g)
        self.assertTrue(robado.zona.en_juego)
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        a_fase_final(g)
        responder(g)
        self.assertIs(robado.zona, Zone.CASTILLO)

    def test_arturo_puede_jugar_un_arma_y_guardar_la_otra(self):
        g = montar(3067)
        arturo = colocar(g, P0, 178, Zone.MANO)
        # Con las Armas en el Castillo basta la primera opcion de origen.
        otra = next(d.numero for d in g.db.by_type(CardType.ARMA)
                    if d.numero != "043" and (d.coste_oro or 0) == 1)
        armas = [colocar(g, P0, n, Zone.CASTILLO) for n in (43, otra)]
        oros(g, P0, 8)
        g.aplicar(Action.jugar(arturo.uid))
        responder(g, opcion="jugar_una_y_mano_otra",
                  elegir=[armas[0].uid, armas[1].uid])
        self.assertTrue(armas[0].zona.en_juego)
        self.assertIs(armas[1].zona, Zone.MANO)

    def test_ezequiel_el_descarte_no_depende_de_jugar_el_aliado(self):
        g = montar(3068)
        ez = colocar(g, P0, 81, Zone.LINEA_DEFENSA)
        colocar(g, P0, ALIADO_2, Zone.CASTILLO)
        g.state.jugadores[P1].mano.clear()
        colocar(g, P1, TALISMAN, Zone.MANO)
        activar(g, ez)                                  # sin Oro para pagarlo
        self.assertFalse(g.state.jugadores[P1].mano)


if __name__ == "__main__":
    unittest.main()
