"""F4 lote L: resoluciones completas de Talismanes parciales.

Cartas: #138 Intervención Divina, #254/#292 Fisión Nuclear, #260 Supremacía
Kaiju, #275 Aniquilar Titanes y #302 Tentaciones Divinas.

Cada cláusula impresa tiene al menos una prueba válida y una de límite o
invalidez. Se usan fixtures inertes (``colocar(..., -N)``), ``definicion_libre``
y ``neutralizar`` para no depender de cartas que otros lotes conecten.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine import GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos  # noqa: E402


def preparar(numero, seed, turno=2, castillo=12):
    """Partida real, Castillo lleno y el Talismán en la Mano de J0 pagado."""
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = turno
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, castillo)
    t = colocar(g, 0, numero, Zone.MANO)
    for _ in range(def_de(numero).coste_oro or 0):
        g.state.oro_de_prueba(0)
    g.state.tp = TP.VIGILIA_LIBRE
    return g, t


def elegir_modo(g, modo=None):
    e = g.elecciones[0]
    assert e.parametro == "_modo_talisman", e.parametro
    g.aplicar(Action.elegir_opcion(modo or e.opciones[0]))


def elegir(g, uids):
    """Confirma una selección parcial de un «hasta N» reenviándola."""
    pend = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(tuple(uids)))
    if g.elecciones and g.elecciones[0] is pend:
        g.aplicar(Action.elegir_cartas(tuple(uids)))


def aliado_coste(g, jugador, coste, zona):
    """Aliado de fixture del coste pedido (sin depender del catálogo)."""
    d = definicion_libre(g, CardType.ALIADO, coste=coste)
    return colocar(g, jugador, d.numero, zona)


def crear_programa(g, definicion, programa):
    """Inyecta un programa en una definición de fixture (sin tocar el catálogo)."""
    g.habilidades[definicion.id] = {"programa": programa}
    return definicion


class IntervencionDivina138(PlantillaCartas):
    def test_c138_entrada_del_catalogo(self):
        e = self.assert_entrada(138, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["momentos"], ["cualquier_fase"])
        self.assertEqual(r["elige"], 1)
        self.assertEqual(r["destino_final"], "destierro")
        ids = {m["id"] for m in r["modos_declaracion"]}
        self.assertEqual(ids, {"perder_habilidad", "desterrar_propio",
                               "desterrar_rival", "mover_aliado"})

    def test_c138_se_ofrece_al_comienzo_de_cualquier_fase(self):
        g = partida(1380)
        t = colocar(g, 0, 138, Zone.MANO)
        for clave in ("agrupacion_propia", "bloqueo", "batalla_inicio",
                      "fase_final_inicio"):
            g.state.ventana_fase = clave
            g.state.ventana_fase_jugador = 0
            self.assertIn(Action.jugar(t.uid), g.acciones_legales(0), clave)

    def test_c138_modo_perder_habilidad_por_el_turno(self):
        g, t = preparar(138, 1381)
        barata = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        propia = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        cara = aliado_coste(g, 1, 4, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        elegir_modo(g, "perder_habilidad")
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")
        self.assertIn(barata.uid, e.candidatos)
        self.assertIn(propia.uid, e.candidatos)
        self.assertNotIn(cara.uid, e.candidatos)     # límite: coste > 2
        elegir(g, (barata.uid,))
        self.assertTrue(C.silenciada(g, barata))
        self.assertFalse(C.silenciada(g, cara))
        self.assertIs(t.zona, Zone.DESTIERRO)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, barata))     # «por el turno»

    def test_c138_modo_desterrar_hasta_tres_de_un_solo_cementerio(self):
        g, t = preparar(138, 1382)
        propios = relleno(g, 0, Zone.CEMENTERIO, 4)
        rivales = relleno(g, 1, Zone.CEMENTERIO, 4)
        g.aplicar(Action.jugar(t.uid))
        elegir_modo(g, "desterrar_rival")
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 3)                 # «hasta tres»
        self.assertEqual(set(e.candidatos), {c.uid for c in rivales})
        elegir(g, (rivales[0].uid, rivales[1].uid, rivales[2].uid))
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)
        self.assertEqual(
            [c.uid for c in g.state.jugadores[0].destierro if c is not t], [])
        self.assertEqual(len(g.state.jugadores[0].cementerio), 4)

    def test_c138_modo_desterrar_cero_no_mueve_nada(self):
        g, t = preparar(138, 1383)
        rivales = relleno(g, 1, Zone.CEMENTERIO, 2)
        g.aplicar(Action.jugar(t.uid))
        elegir_modo(g, "desterrar_rival")
        elegir(g, ())
        self.assertEqual(g.state.jugadores[1].destierro, [])
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)

    def test_c138_modo_mueve_un_aliado_a_la_linea_de_ataque(self):
        g, t = preparar(138, 1384)
        propio = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        ajeno = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        elegir_modo(g, "mover_aliado")
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {propio.uid, ajeno.uid})
        elegir(g, (propio.uid,))
        self.assertIs(propio.zona, Zone.LINEA_ATAQUE)
        self.assertIs(ajeno.zona, Zone.LINEA_DEFENSA)

    def test_c138_mover_no_se_ofrece_si_el_unico_aliado_ya_esta_en_ataque(self):
        g, t = preparar(138, 1385)
        colocar(g, 0, -1, Zone.LINEA_ATAQUE)
        relleno(g, 0, Zone.CEMENTERIO, 1)
        g.aplicar(Action.jugar(t.uid))
        self.assertNotIn("mover_aliado", g.elecciones[0].opciones)


class FisionNuclear254(PlantillaCartas):
    def test_c254_entrada_del_catalogo(self):
        # FAQ 25-02-2026: el verbo agrupa protección personal y peaje
        # por efecto. Quedan puntos de cobro sin cubrir, no es completa.
        e = self.assert_entrada(254, completo_carta=False)
        self.assertTrue(e.get("pendiente"))
        r = e["resolucion_talisman"]
        self.assertEqual(r["destino_final"], "destierro")
        self.assertEqual([p["v"] for p in r["programa"]],
                         ["proteger_cartas_fision", "retardar"])
        ret = r["programa"][1]["params"]
        self.assertEqual((ret["evento"], ret["cuando"]),
                         ("fase_final", "primera_fase_final_oponente"))
        (diferido,) = ret["programa"]
        self.assertEqual(diferido["evento"], "fase_final")
        barajar, robar = diferido["modos_declaracion"]
        self.assertEqual((barajar["id"], robar["id"]), ("barajar", "robar"))
        (ranura,) = barajar["objetivos_declaracion"]
        self.assertEqual(
            (ranura["zonas"], ranura["filtro"], ranura["de"],
             ranura["n"], ranura["minimo"]),
            (["en_juego"], "coste_2_o_menos", "cualquiera", 1, 1))
        self.assertEqual(barajar["pasos"], [{"v": "barajar", "params": {
            "carta": {"ref": ranura["clave"]}}}])
        self.assertEqual(robar["pasos"], [{"v": "robar", "params": {"n": 2}}])

    def test_c254_protege_al_jugador_frente_a_efectos_oponentes(self):
        g, t = preparar(254, 2541)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(g.state.protecciones_jugador), 1)
        colocar(g, 0, -1, Zone.MANO)
        colocar(g, 0, -1, Zone.MANO)
        d = definicion_libre(g, CardType.ALIADO)
        crear_programa(g, d, [{
            "evento": "etb", "clave": "fixture:descarta_y_roba",
            "op": "secuencia", "pasos": [
                {"v": "descartar", "params": {"n": 1, "a": "rival"}},
                {"v": "robar", "params": {"n": 1, "a": "rival"}},
            ],
        }])
        hostil = colocar(g, 1, d.numero, Zone.MANO)
        antes = len(g.state.jugadores[0].mano)
        jugar_desde_mano(g, hostil)
        self.assertEqual(len(g.state.jugadores[0].mano), antes)
        self.assertEqual(g.elecciones, [])
        self.assertTrue(any(e.tipo == "proteccion_jugador_aplicada"
                            for e in g.state.log.events))

    def test_c254_protege_las_cartas_en_juego_frente_al_oponente(self):
        g, t = preparar(254, 2542)
        propia = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        fuente_propia = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        rival = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(efectos.destruir(g, 1, carta=propia.uid, fuente=rival),
                         [])
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(efectos.perder_habilidad(
            g, 1, carta=propia.uid, fuente=rival) == [])
        # Un efecto PROPIO sí puede afectarla.
        self.assertEqual(
            efectos.destruir(g, 0, carta=propia.uid, a="propio",
                              fuente=fuente_propia),
            [propia.uid])
        self.assertIs(propia.zona, Zone.CEMENTERIO)

    def _llegar_a_fase_final_oponente(self, g):
        for _ in range(3):
            g.state.tp = TP.INICIO_FASE_FINAL
            g.auto_avanzar()
            if g.elecciones:
                return g.elecciones[0]
        raise AssertionError("no se abrió el efecto retardado")

    def test_c254_retardo_en_la_proxima_fase_final_oponente_robar_dos(self):
        g, t = preparar(254, 2543)
        colocar(g, 1, -1, Zone.LINEA_DEFENSA)   # hace legal el modo Barajar
        g.aplicar(Action.jugar(t.uid))
        e = self._llegar_a_fase_final_oponente(g)
        self.assertEqual(e.parametro, "modo")
        self.assertEqual(set(e.opciones), {"barajar", "robar"})
        antes = len(g.state.jugadores[0].mano)
        g.aplicar(Action.elegir_opcion("robar"))
        self.assertEqual(len(g.state.jugadores[0].mano), antes + 2)
        self.assertEqual(g.retardados, [])

    def test_c254_retardo_sin_carta_que_barajar_roba_dos_sin_preguntar(self):
        g, t = preparar(254, 2545)
        g.aplicar(Action.jugar(t.uid))
        n = len(g.state.log.events)
        for _ in range(3):
            g.state.tp = TP.INICIO_FASE_FINAL
            g.auto_avanzar()
            if not g.retardados:
                break
        self.assertEqual(g.retardados, [])
        self.assertEqual(g.elecciones, [])
        robos = [e.datos.get("n") for e in g.state.log.events[n:]
                 if e.tipo == "robar" and e.jugador == 0]
        self.assertIn(2, robos)

    def test_c254_retardo_elige_barajar_una_carta_de_coste_2_o_menos(self):
        g, t = preparar(254, 2544)
        barata = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        e = self._llegar_a_fase_final_oponente(g)
        g.aplicar(Action.elegir_opcion("barajar"))
        while g.elecciones:
            elegir(g, (barata.uid,))
        self.assertIs(barata.zona, Zone.CASTILLO)
        self.assertIn(barata, g.state.jugadores[1].castillo)

    def test_c292_reimpresion_identica(self):
        e = self.assert_entrada(292, completo_carta=False)
        diseno = self.assert_entrada(254, completo_carta=False)
        self.assertEqual(e["resolucion_talisman"],
                         diseno["resolucion_talisman"])
        self.assertEqual(e["destino_final"], "destierro")


class SupremaciaKaiju260(PlantillaCartas):
    def test_c260_entrada_del_catalogo(self):
        e = self.assert_entrada(260, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["momentos"], ["cualquier_fase"])
        self.assertEqual(r["destino_final"], "destierro")
        self.assertEqual(r["programa"][0].get("op"), "repartir")
        self.assertEqual([p["v"] for p in r["programa"][1:]],
                         ["buscar", "entrada_sin_habilidad"])
        self.assertEqual(len(r["objetivos_declaracion"]), 2)
        for ranura in r["objetivos_declaracion"]:
            self.assertEqual(ranura["presupuesto"]["max"], 3)
            self.assertEqual(ranura["minimo"], 0)

    def test_c260_reparte_hasta_tres_entre_barajar_y_desterrar(self):
        g, t = preparar(260, 2601)
        relleno(g, 0, Zone.CEMENTERIO, 2)
        relleno(g, 1, Zone.CEMENTERIO, 2)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 3)
        elegir(g, (e.candidatos[0], e.candidatos[1]))   # dos a Barajar
        e2 = g.elecciones[0]
        self.assertEqual(e2.parametro, "objetivo")
        elegir(g, (e2.candidatos[0],))                  # una a Desterrar
        # Resolver la búsqueda del Castillo.
        e3 = g.elecciones[0]
        elegir(g, (e3.candidatos[0],))
        destierro = [c for p in g.state.jugadores for c in p.destierro
                     if c is not t]
        self.assertEqual(len(destierro), 1)
        self.assertEqual(
            len(g.state.jugadores[0].cementerio)
            + len(g.state.jugadores[1].cementerio), 1)

    def test_c260_busca_una_carta_del_castillo_y_la_pone_en_la_mano(self):
        g, t = preparar(260, 2602)
        g.aplicar(Action.jugar(t.uid))
        # Sin cartas en los Cementerios no hay reparto: la primera elección es
        # la búsqueda en el Castillo.
        if g.elecciones and g.elecciones[0].parametro == "objetivo":
            elegir(g, ())
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "seleccion")
        antes = len([c for c in g.state.jugadores[0].mano if c is not t])
        elegir(g, (e.candidatos[0],))
        self.assertEqual(
            len([c for c in g.state.jugadores[0].mano if c is not t]),
            antes + 1)
        self.assertIs(t.zona, Zone.DESTIERRO)

    def _oro_fixture_con_etb(self, g):
        d = definicion_libre(g, CardType.ORO)
        crear_programa(g, d, [{
            "evento": "etb", "clave": "fixture:oro_roba",
            "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}],
        }])
        return colocar(g, 1, d.numero, Zone.MANO)

    def test_c260_el_proximo_oro_oponente_entra_sin_habilidad(self):
        g, t = preparar(260, 2603)
        g.aplicar(Action.jugar(t.uid))
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                elegir(g, ())
        oro = self._oro_fixture_con_etb(g)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[1].oro_puesto_este_turno = False
        g._poner_oro(1, oro.uid)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[1].mano), 0)  # no disparó ETB
        self.assertEqual(eventos(g, "robar"), [])

    def test_c260_sin_registro_el_oro_si_dispara_su_etb(self):
        g = partida(2604)
        g.primer_turno = False
        g.state.turno = 2
        oro = self._oro_fixture_con_etb(g)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[1].oro_puesto_este_turno = False
        g._poner_oro(1, oro.uid)
        self.assertTrue(eventos(g, "robar"))


class AniquilarTitanes275(PlantillaCartas):
    def test_c275_entrada_del_catalogo(self):
        e = self.assert_entrada(275, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 1)
        self.assertEqual(r["destino_final"],
                         {"convertir": {"a": "oro", "sin_habilidad": True,
                                        "zona": "oro_pagado"}})
        self.assertEqual({m["id"] for m in r["modos_declaracion"]},
                         {"destruir", "barajar_sin_habilidad"})

    def _convertido(self, g, t):
        self.assertIs(t.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ORO)
        self.assertEqual(g.state.definicion_efectiva(t).habilidad, "")

    def test_c275_destruye_una_carta_oponente_de_coste_2_o_menos(self):
        g, t = preparar(275, 2751)
        barata = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        cara = aliado_coste(g, 1, 4, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        if g.elecciones and g.elecciones[0].parametro == "_modo_talisman":
            elegir_modo(g, "destruir")
        self.assertIs(barata.zona, Zone.CEMENTERIO)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)
        self._convertido(g, t)

    def test_c275_baraja_una_carta_sin_habilidad_que_no_sea_oro(self):
        g, t = preparar(275, 2752)
        silenciada = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        efectos.perder_habilidad(g, 0, carta=silenciada.uid,
                                 duracion="turno", fuente=t)
        oro = colocar(g, 1, 25, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(t.uid))
        if g.elecciones and g.elecciones[0].parametro == "_modo_talisman":
            elegir_modo(g, "barajar_sin_habilidad")
        self.assertIs(silenciada.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self._convertido(g, t)

    def test_c275_sin_objetivos_legales_no_es_jugable(self):
        g, t = preparar(275, 2753)
        cara = aliado_coste(g, 1, 4, Zone.LINEA_DEFENSA)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)


class TentacionesDivinas302(PlantillaCartas):
    def test_c302_entrada_del_catalogo(self):
        e = self.assert_entrada(302, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["destino_final"], "destierro")
        self.assertEqual(r["elige"], 2)
        self.assertEqual({m["id"] for m in r["modos_declaracion"]},
                         {"fuerza_y_destierro", "robar_descartar",
                          "perder_habilidad"})

    def test_c302_modo_fuerza_y_dano_de_combate_al_destierro(self):
        g, t = preparar(302, 3021)
        uno = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        dos = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        tres = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        objetivo = colocar(g, 1, 25, Zone.RESERVA_ORO)
        for c in (uno, dos, tres):
            self.assertEqual(g.fuerza_efectiva(c), 1)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertTrue(all("+" in op for op in e.opciones))
        elegir_modo(g, "fuerza_y_destierro+perder_habilidad")
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 3)              # «hasta tres Aliados»
        elegir(g, (uno.uid, dos.uid))
        e = g.elecciones[0]
        self.assertIn(objetivo.uid, e.candidatos)
        elegir(g, (objetivo.uid,))
        self.assertEqual(g.fuerza_efectiva(uno), 2)
        self.assertEqual(g.fuerza_efectiva(dos), 2)
        self.assertEqual(g.fuerza_efectiva(tres), 1)
        self.assertTrue(any(
            e.clave == "destino_dano" and e.datos.get("destino") == "destierro"
            for e in uno.efectos_temporales))
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c302_modo_robar_tres_y_descartar_dos(self):
        g, t = preparar(302, 3022)
        objetivo = colocar(g, 1, 25, Zone.RESERVA_ORO)
        for _ in range(2):
            colocar(g, 0, -1, Zone.MANO)
        g.aplicar(Action.jugar(t.uid))
        elegir_modo(g, "robar_descartar+perder_habilidad")
        e = g.elecciones[0]                         # descarte de 2 (tras robar 3)
        self.assertEqual(e.minimo, 2)
        elegir(g, (e.candidatos[0], e.candidatos[1]))
        if g.elecciones:                            # objetivo del modo 3
            e = g.elecciones[0]
            elegir(g, (objetivo.uid,))
        self.assertEqual(
            len([c for c in g.state.jugadores[0].mano if c is not t]), 3)

    def test_c302_modo_oro_o_coste_2_pierde_habilidad_hasta_tu_proximo_turno(self):
        g, t = preparar(302, 3023)
        objetivo = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar(g, 0, -1, Zone.MANO)
        g.aplicar(Action.jugar(t.uid))
        elegir_modo(g, "robar_descartar+perder_habilidad")
        e = g.elecciones[0]                         # descarte de 2
        elegir(g, (e.candidatos[0], e.candidatos[1]))
        if g.elecciones:
            e = g.elecciones[0]
            self.assertIn(objetivo.uid, e.candidatos)
            elegir(g, (objetivo.uid,))
        self.assertTrue(C.silenciada(g, objetivo))
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(C.silenciada(g, objetivo))   # «hasta tu próximo turno»
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(C.silenciada(g, objetivo))

    def test_c302_elige_dos_efectos_distintos_y_no_uno_solo(self):
        g, t = preparar(302, 3024)
        colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertTrue(all(len(op.split("+")) == 2 for op in e.opciones))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_opcion("fuerza_y_destierro"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
