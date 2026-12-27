"""F4 lote A1 (Buscar): clausulas de busqueda en cartas parciales.

Cartas: #236 Dulce Canasta, #239 Don de Belial, #186 Carro Egipcio, #296 La
Serpiente del Eden, #120 Raguel, #204 Tunel de Madriguera, #142 Cadenas del
Abismo, #219 Directorium Inquisitorum y #134 Azrael. Un test por clausula (``test_cNNN_*``).
Registro: ``Documentacion/jugabilidad/F4_lotes_A1_A2_A3.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    entrada_de, eventos, jugar_desde_mano, partida, poner_oro_en_reserva,
    relleno, uids,
)
from myl.engine import GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402

ORO_SIN_PROGRAMA = 190        # Oro sin entrada de catalogo (relleno de tipo Oro)


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    return g


def oro_relleno(g, jugador, zona):
    return relleno(g, jugador, zona, 1, CardType.ORO)[0]


def poner_desde_cementerio(g, inst):
    """Pone ``inst`` desde el Cementerio por la accion real de Oro del turno.

    La clausula «Puedes ponerlo en juego desde tu Cementerio como si estuviera
    en tu mano» (#219/#253) se resuelve por ``Action.oro`` en la ventana
    ``PONER_ORO``, no por una activada.
    """
    p = g.state.jugadores[inst.owner]
    p.oro_puesto_este_turno = False
    p.ha_hecho_accion_en_vigilia = False
    g.state.turno_de = g.state.activo = inst.owner
    g.state.tp = TP.PONER_ORO
    acc = [a for a in g.acciones_legales(inst.owner)
           if a.tipo.name == "PONER_ORO" and a.uid == inst.uid]
    assert len(acc) == 1, acc
    g.aplicar(acc[0])


def resolver(g, objetivo, origen=None):
    """Responde las elecciones pendientes hasta elegir ``objetivo`` (uid)."""
    for _ in range(6):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(origen or e.opciones[0]))
        else:
            assert objetivo in e.candidatos, (objetivo, e.candidatos)
            g.aplicar(Action.elegir_cartas((objetivo,)))
    raise AssertionError("la busqueda no termino")


def activar(g, fuente, indice=0):
    acc = [a for a in g.acciones_legales(fuente.owner)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
           and a.objetivo in (None, indice)]
    assert len(acc) == 1, acc
    g.aplicar(acc[0])


class DulceCanasta236(PlantillaCartas):
    def test_c236_entrada_del_catalogo(self):
        # F4 D.FUERZA: #236 se completa en oleada3_fuerza.json (extension).
        e = self.assert_entrada(236, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        p = e["programa"][0]["pasos"][0]["params"]
        self.assertEqual(p["filtro"], "oro")
        self.assertEqual(p["origenes"], ["castillo_propio", "cementerio_propio"])

    def test_c236_etb_busca_oro_en_castillo(self):
        g = montar(31)
        relleno(g, 0, Zone.CASTILLO, 3)
        oro = oro_relleno(g, 0, Zone.CASTILLO)
        canasta = colocar(g, 0, 236, Zone.MANO)
        poner_oro_en_reserva(g, canasta)
        resolver(g, oro.uid, "castillo_propio")
        p = g.state.jugadores[0]
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(len(p.mano), 1)
        self.assertEqual(eventos(g, "etb_efecto")[0].datos["clave"],
                         "etb:dulce_canasta_buscar_oro")

    def test_c236_etb_busca_oro_en_cementerio(self):
        g = montar(32)
        relleno(g, 0, Zone.CASTILLO, 3)
        oro_c = oro_relleno(g, 0, Zone.CEMENTERIO)
        oro_k = oro_relleno(g, 0, Zone.CASTILLO)
        canasta = colocar(g, 0, 236, Zone.MANO)
        poner_oro_en_reserva(g, canasta)
        resolver(g, oro_c.uid, "cementerio_propio")
        self.assertIs(oro_c.zona, Zone.MANO)
        self.assertIs(oro_k.zona, Zone.CASTILLO)       # un solo origen elegido

    def test_c236_solo_oros(self):
        g = montar(33)
        no_oro = relleno(g, 0, Zone.CASTILLO, 3)
        canasta = colocar(g, 0, 236, Zone.MANO)
        poner_oro_en_reserva(g, canasta)
        for e in g.elecciones:
            self.assertFalse(set(e.candidatos) & set(uids(no_oro)))
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in no_oro))


class DonDeBelial239(PlantillaCartas):
    @staticmethod
    def _activaciones(g, fuente):
        return [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD"
                and a.uid == fuente.uid]

    def _resolver_activada(self, g, fuente, objetivo, oro_mano):
        acc = self._activaciones(g, fuente)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        for _ in range(6):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if ("habilidad_objetivo" in e.clave
                    or e.clave.startswith("subir:")):
                self.assertIn(objetivo.uid, e.candidatos)
                g.aplicar(Action.elegir_cartas((objetivo.uid,)))
            elif e.clave.startswith("poner_en_oro_pagado:"):
                self.assertIn(oro_mano.uid, e.candidatos)
                g.aplicar(Action.elegir_cartas((oro_mano.uid,)))
            else:  # pragma: no cover - diagnostico
                self.fail(f"eleccion inesperada: {e.clave}")
        self.fail("la activada no termino")

    def test_c239_entrada_del_catalogo(self):
        e = self.assert_entrada(239, completo_carta=True)
        self.assertEqual([a["clave"] for a in e["activadas"]],
                         ["activada:don_belial_pagar_subir_oro"])
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "pagar")
        self.assertTrue(e["activadas"][0]["coste"]["fuente"])
        programa = e["activadas"][0]["programa"]
        self.assertEqual(programa[0]["v"], "convertir")
        self.assertEqual(programa[0]["params"]["carta"], "fuente")
        self.assertIs(programa[0]["params"]["sin_habilidad"], True)
        self.assertTrue(any(
            p.get("op") == "si"
            and p.get("condicion", {}).get("tipo") == "resultado_paso"
            and p.get("condicion", {}).get("clave") == "subida"
            for p in programa
        ))

    def test_c239_etb_busca_oro_en_castillo(self):
        g = montar(34)
        otros = relleno(g, 0, Zone.CASTILLO, 3)
        oro = oro_relleno(g, 0, Zone.CASTILLO)
        carta = colocar(g, 0, 239, Zone.MANO)
        poner_oro_en_reserva(g, carta)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {oro.uid})
        resolver(g, oro.uid)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in otros))

    def test_c239_no_busca_en_cementerio(self):
        g = montar(35)
        relleno(g, 0, Zone.CASTILLO, 3)
        oro_c = oro_relleno(g, 0, Zone.CEMENTERIO)
        carta = colocar(g, 0, 239, Zone.MANO)
        poner_oro_en_reserva(g, carta)
        for e in g.elecciones:
            self.assertNotIn(oro_c.uid, e.candidatos)
        self.assertIs(oro_c.zona, Zone.CEMENTERIO)

    def test_c239_activada_paga_la_fuente_sube_otro_oro_y_pone_uno_de_la_mano(self):
        g = montar(2390)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        otro = colocar(g, 0, 190, Zone.RESERVA_ORO)
        oro_mano = colocar(g, 0, 190, Zone.MANO)
        relleno(g, 0, Zone.MANO, 2)
        self._resolver_activada(g, carta, otro, oro_mano)
        self.assertIs(carta.zona, Zone.ORO_PAGADO)       # autocoste `pagar`
        self.assertIs(otro.zona, Zone.MANO)
        self.assertIs(oro_mano.zona, Zone.ORO_PAGADO)
        costes = [e for e in eventos(g, "coste_accion")
                  if e.datos.get("accion") == "pagar"]
        self.assertEqual(len(costes), 1)
        self.assertEqual(costes[0].datos["cartas"], [carta.uid])
        # La fuente pagada se convierte en Oro sin habilidad (C), no solo se
        # silencia (A); sin proteccion se aplican ambas caras.
        self.assertIsNotNone(carta.conversion)
        self.assertEqual(carta.conversion.habilidad, "sin_habilidad")
        self.assertFalse(bool(g.state.definicion_efectiva(carta).habilidad))
        self.assertTrue(C.silenciada(g, carta))

    def test_c239_la_conversion_C_no_la_bloquea_la_proteccion_A(self):
        g = montar(2395)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        otro = colocar(g, 0, 190, Zone.RESERVA_ORO)
        oro_mano = colocar(g, 0, 190, Zone.MANO)
        g.continuas_declaradas[carta.def_id] = [C._Declaracion(
            clave="fixture:don_belial_protegido", texto="fixture",
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente",
            condiciones=[],
        )]
        self._resolver_activada(g, carta, otro, oro_mano)
        self.assertTrue(C.protegida(g, carta))
        self.assertIsNotNone(carta.conversion)
        self.assertEqual(carta.conversion.habilidad, "sin_habilidad")
        self.assertFalse(bool(g.state.definicion_efectiva(carta).habilidad))
        self.assertTrue(C.silenciada(g, carta))        # sin caja propia; A omitida, C aplicada

    def test_c239_si_el_subir_se_previene_no_pone_oro_de_la_mano(self):
        g = montar(2396)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        otro = colocar(g, 0, 190, Zone.RESERVA_ORO)
        oro_mano = colocar(g, 0, 190, Zone.MANO)
        g.restricciones_declaradas[otro.def_id] = [C._Declaracion(
            clave="fixture:otro_no_sale", texto="fixture", objetivo="propia",
            prohibe="salir_del_juego", condiciones=[],
        )]
        self._resolver_activada(g, carta, otro, oro_mano)
        self.assertIs(otro.zona, Zone.RESERVA_ORO)     # Subir prevenido
        self.assertIs(oro_mano.zona, Zone.MANO)        # «si lo haces» no ocurre
        self.assertIs(carta.zona, Zone.ORO_PAGADO)
        self.assertEqual(carta.conversion.habilidad, "sin_habilidad")

    def test_c239_activada_excluye_la_fuente_como_otro_oro(self):
        g = montar(2391)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        otro1 = colocar(g, 0, 190, Zone.RESERVA_ORO)
        otro2 = colocar(g, 0, 190, Zone.ORO_PAGADO)
        oro_mano = colocar(g, 0, 190, Zone.MANO)
        g.aplicar(self._activaciones(g, carta)[0])
        e = g.elecciones[0]
        self.assertIn("habilidad_objetivo", e.clave)
        self.assertEqual(set(e.candidatos), {otro1.uid, otro2.uid})
        self.assertNotIn(carta.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((otro2.uid,)))
        # «Si lo haces» es obligatorio: pide un Oro de la Mano.
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("poner_en_oro_pagado:"))
        self.assertEqual(e.minimo, 1)
        self.assertIn(oro_mano.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((oro_mano.uid,)))
        self.assertIs(otro2.zona, Zone.MANO)
        self.assertIs(oro_mano.zona, Zone.ORO_PAGADO)

    def test_c239_activada_no_se_ofrece_sin_otro_oro_que_controlar(self):
        g = montar(2392)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        colocar(g, 0, 190, Zone.MANO)                    # solo Oro de la Mano
        self.assertEqual(self._activaciones(g, carta), [])

    def test_c239_activada_se_ofrece_sin_un_oro_en_la_mano(self):
        # El Oro subido puede ser el que luego se pone en el Oro Pagado.
        g = montar(2393)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        colocar(g, 0, 190, Zone.RESERVA_ORO)
        self.assertTrue(self._activaciones(g, carta))

    def test_c239_activada_deja_de_ofrecerse_tras_pagarla(self):
        g = montar(2394)
        carta = colocar(g, 0, 239, Zone.RESERVA_ORO)
        otro = colocar(g, 0, 190, Zone.RESERVA_ORO)
        oro_mano = colocar(g, 0, 190, Zone.MANO)
        self._resolver_activada(g, carta, otro, oro_mano)
        self.assertIs(carta.zona, Zone.ORO_PAGADO)
        self.assertEqual(self._activaciones(g, carta), [])


class CarroEgipcio186(PlantillaCartas):
    def test_c186_entrada_del_catalogo(self):
        self.assert_entrada(186, completo_carta=True)

    def test_c186_etb_busca_carta_que_no_sea_talisman(self):
        g = montar(36)
        aliado, = relleno(g, 0, Zone.CASTILLO, 1)
        tal = relleno(g, 0, Zone.CASTILLO, 1, CardType.TALISMAN)[0]
        arma = colocar(g, 0, 186, Zone.MANO)
        portador = relleno(g, 0, Zone.LINEA_DEFENSA, 1)[0]
        jugar_desde_mano(g, arma, portador.uid)
        e = g.elecciones[0]
        self.assertIn(aliado.uid, e.candidatos)
        self.assertNotIn(tal.uid, e.candidatos)
        resolver(g, aliado.uid)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(tal.zona, Zone.CASTILLO)


class SerpienteEden296(PlantillaCartas):
    def test_c296_entrada_del_catalogo(self):
        self.assert_entrada(296, completo_carta=True)   # D.TRIGMOV

    def test_c296_etb_busca_carta_que_no_sea_talisman(self):
        g = montar(37)
        aliado, = relleno(g, 0, Zone.CASTILLO, 1)
        tal = relleno(g, 0, Zone.CASTILLO, 1, CardType.TALISMAN)[0]
        serp = colocar(g, 0, 296, Zone.MANO)
        jugar_desde_mano(g, serp)
        e = g.elecciones[0]
        self.assertNotIn(tal.uid, e.candidatos)
        resolver(g, aliado.uid)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(tal.zona, Zone.CASTILLO)


class Raguel120(PlantillaCartas):
    def test_c120_entrada_del_catalogo(self):
        e = self.assert_entrada(120, completo_carta=True)
        self.assertIs(e["programa"][0]["opcional"], True)

    def _jugar(self, seed):
        g = montar(seed)
        relleno(g, 0, Zone.CASTILLO, 3)
        al_k = relleno(g, 0, Zone.CASTILLO, 1)[0]
        al_c = relleno(g, 0, Zone.CEMENTERIO, 1)[0]
        rag = colocar(g, 0, 120, Zone.MANO)
        jugar_desde_mano(g, rag)
        return g, al_k, al_c

    def test_c120_etb_busca_aliado_en_castillo(self):
        g, al_k, al_c = self._jugar(38)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas((-1,)))
        resolver(g, al_k.uid, "castillo_propio")
        self.assertIs(al_k.zona, Zone.MANO)
        self.assertIs(al_c.zona, Zone.CEMENTERIO)

    def test_c120_etb_busca_aliado_en_cementerio(self):
        g, al_k, al_c = self._jugar(39)
        g.aplicar(Action.elegir_cartas((-1,)))
        resolver(g, al_c.uid, "cementerio_propio")
        self.assertIs(al_c.zona, Zone.MANO)
        self.assertIs(al_k.zona, Zone.CASTILLO)

    def test_c120_etb_es_opcional(self):
        g, al_k, al_c = self._jugar(40)
        g.aplicar(Action.elegir_cartas(()))
        self.assertFalse(g.elecciones)
        self.assertIs(al_k.zona, Zone.CASTILLO)
        self.assertIs(al_c.zona, Zone.CEMENTERIO)
        self.assertFalse(eventos(g, "etb_efecto"))


class TunelMadriguera204(PlantillaCartas):
    def test_c204_entrada_del_catalogo(self):
        # Dictamen 2026-11-06: dos cartas en total entre Aliados y/o Totems,
        # comprobadas al declarar.
        e = self.assert_entrada(204, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def _preparar(self, seed):
        g = montar(seed)
        tun = colocar(g, 0, 204, Zone.LINEA_APOYO)
        arma = colocar(g, 0, 187, Zone.CASTILLO)        # Hacha Danesa (Arma)
        totem = colocar(g, 0, 144, Zone.CASTILLO)       # Magog (Totem)
        al, = relleno(g, 0, Zone.CASTILLO, 1)
        return g, tun, arma, totem, al

    def test_c204_activada_busca_arma_o_totem(self):
        g, tun, arma, totem, al = self._preparar(41)
        activar(g, tun)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {arma.uid, totem.uid})
        resolver(g, totem.uid)
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertIs(al.zona, Zone.CASTILLO)

    def test_c204_una_vez_por_turno(self):
        g, tun, arma, totem, al = self._preparar(42)
        activar(g, tun)
        resolver(g, arma.uid)
        acc = [a for a in g.acciones_legales(0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == tun.uid]
        self.assertFalse(acc)


class CadenasAbismo142(PlantillaCartas):
    def test_c142_entrada_del_catalogo(self):
        # Completa desde F4 oleada 3 (D.CANT): ver test_cartas_oleada3_cant.py.
        e = self.assert_entrada(142, completo_carta=True)
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def test_c142_activada_busca_un_arma(self):
        g = montar(43)
        relleno(g, 0, Zone.LINEA_DEFENSA, 1)
        cad = colocar(g, 0, 142, Zone.LINEA_APOYO)
        arma = colocar(g, 0, 187, Zone.CASTILLO)
        totem = colocar(g, 0, 144, Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 1)
        activar(g, cad)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {arma.uid})
        resolver(g, arma.uid)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CASTILLO)


class Directorium219(PlantillaCartas):
    def test_c219_entrada_del_catalogo(self):
        e = self.assert_entrada(219, completo_carta=True)
        self.assertEqual(len(e["programa"]), 2)
        self.assertTrue(all(p["opcional"] for p in e["programa"]))
        self.assertEqual(e["jugable_desde"], ["cementerio"])

    def test_c219_etb_desde_la_mano_busca_un_oro_en_el_castillo(self):
        g = montar(46)
        relleno(g, 0, Zone.CASTILLO, 3)
        oro = oro_relleno(g, 0, Zone.CASTILLO)
        d = colocar(g, 0, 219, Zone.MANO)
        poner_oro_en_reserva(g, d)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas((-1,)))
        resolver(g, oro.uid)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(eventos(g, "etb_efecto")[0].datos["clave"],
                         "etb:directorium_buscar_oro")

    def test_c219_etb_es_opcional(self):
        g = montar(47)
        relleno(g, 0, Zone.CASTILLO, 3)
        oro = oro_relleno(g, 0, Zone.CASTILLO)
        d = colocar(g, 0, 219, Zone.MANO)
        poner_oro_en_reserva(g, d)
        g.aplicar(Action.elegir_cartas(()))
        self.assertFalse(g.elecciones)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertFalse(eventos(g, "etb_efecto"))

    def test_c219_permiso_pone_el_oro_desde_el_cementerio(self):
        g = montar(460)
        relleno(g, 0, Zone.CASTILLO, 4)
        d = colocar(g, 0, 219, Zone.CEMENTERIO)
        poner_desde_cementerio(g, d)
        self.assertIs(d.zona, Zone.RESERVA_ORO)
        self.assertIs(d.origen_entrada, Zone.CEMENTERIO)
        self.assertTrue(g.state.jugadores[0].oro_puesto_este_turno)

    def test_c219_permiso_es_opcional_y_la_carta_sigue_en_el_cementerio(self):
        g = montar(461)
        d = colocar(g, 0, 219, Zone.CEMENTERIO)
        p = g.state.jugadores[0]
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        g.state.tp = TP.PONER_ORO
        self.assertTrue(any(
            a.tipo.name == "PONER_ORO" and a.uid == d.uid
            for a in g.acciones_legales(0)))
        # No elegirla no mueve la carta ni consume la puesta de Oro.
        self.assertIs(d.zona, Zone.CEMENTERIO)
        self.assertFalse(p.oro_puesto_este_turno)

    def test_c219_etb_si_entro_desde_el_cementerio_roba_dos_en_vez_de_buscar(self):
        g = montar(48)
        relleno(g, 0, Zone.CASTILLO, 4)
        oro = oro_relleno(g, 0, Zone.CASTILLO)
        d = colocar(g, 0, 219, Zone.CEMENTERIO)
        poner_desde_cementerio(g, d)
        self.assertIs(d.zona, Zone.RESERVA_ORO)
        self.assertIs(d.origen_entrada, Zone.CEMENTERIO)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        # Solo la rama «si entro desde el Cementerio» es aplicable.
        self.assertEqual(len(e.candidatos), 1)
        g.aplicar(Action.elegir_cartas(e.candidatos))
        self.assertFalse(g.elecciones)                   # no hay busqueda
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)   # Roba dos
        claves = [x.datos["clave"] for x in eventos(g, "etb_efecto")]
        self.assertIn("etb:directorium_desde_cementerio_roba_dos", claves)
        self.assertNotIn("etb:directorium_buscar_oro", claves)

    def test_c219_permiso_no_se_ofrece_para_un_oro_sin_la_clausula(self):
        g = montar(462)
        d = colocar(g, 0, definicion_libre(g, CardType.ORO).numero,
                    Zone.CEMENTERIO)
        p = g.state.jugadores[0]
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        g.state.tp = TP.PONER_ORO
        self.assertFalse(any(
            a.tipo.name == "PONER_ORO" and a.uid == d.uid
            for a in g.acciones_legales(0)))
        with self.assertRaises(GameError):
            g._poner_oro(0, d.uid)
        self.assertIs(d.zona, Zone.CEMENTERIO)

    def test_c219_permiso_consume_la_puesta_de_oro_del_turno(self):
        g = montar(463)
        relleno(g, 0, Zone.CASTILLO, 2)
        d = colocar(g, 0, 219, Zone.CEMENTERIO)
        poner_desde_cementerio(g, d)
        g.aplicar(Action.elegir_cartas(()))              # rechaza el ETB
        self.assertFalse(any(
            a.tipo.name == "PONER_ORO"
            for a in g.acciones_legales(0)))
        with self.assertRaises(GameError):
            g._poner_oro(0, d.uid)

    def test_c219_permiso_no_se_ofrece_tras_otra_accion_de_la_vigilia(self):
        g = montar(464)
        d = colocar(g, 0, 219, Zone.CEMENTERIO)
        p = g.state.jugadores[0]
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = True
        g.state.tp = TP.PONER_ORO
        self.assertFalse(any(
            a.tipo.name == "PONER_ORO" and a.uid == d.uid
            for a in g.acciones_legales(0)))


class Azrael134(PlantillaCartas):
    def test_c134_entrada_del_catalogo(self):
        # F3 etapas 1-2 reemplaza esta entrada y la deja parcial hasta U1 (silencio y
        # continuas); las dos busquedas se conservan sin cambios.
        e = self.assert_entrada(134, completo_carta=True)
        pasos = [p for p in e["programa"][0]["pasos"] if p.get("v") == "buscar"]
        self.assertEqual([p["params"].get("castillo", "propio") for p in pasos],
                         ["propio", "rival"])

    def test_c134_etb_busca_un_aliado_en_cada_castillo_y_lo_pone_en_el_cementerio(self):
        g = montar(49)
        k0 = relleno(g, 0, Zone.CASTILLO, 3)
        k1 = relleno(g, 1, Zone.CASTILLO, 3)
        tot0 = relleno(g, 0, Zone.CASTILLO, 1, CardType.TOTEM)[0]
        # ECL-019 Q1/Q2: sin Aliado oponente en juego la disparada no se utiliza.
        relleno(g, 1, Zone.LINEA_DEFENSA, 1)
        az = colocar(g, 0, 134, Zone.MANO)
        jugar_desde_mano(g, az)
        e = g.elecciones[0]
        self.assertEqual(e.clave, "buscar:0:castillo_propio")
        self.assertNotIn(tot0.uid, e.candidatos)              # solo Aliados
        g.aplicar(Action.elegir_cartas((k0[0].uid,)))
        e = g.elecciones[0]
        self.assertEqual(e.clave, "buscar:0:castillo_rival")
        self.assertTrue(set(e.candidatos) <= set(uids(k1)))
        g.aplicar(Action.elegir_cartas((k1[1].uid,)))
        self.assertFalse(g.elecciones)
        self.assertIs(k0[0].zona, Zone.CEMENTERIO)
        self.assertIs(k1[1].zona, Zone.CEMENTERIO)
        self.assertIn(k1[1], g.state.jugadores[1].cementerio)  # Cementerio de su dueño
        self.assertEqual(len(g.state.jugadores[0].mano), 0)


if __name__ == "__main__":
    unittest.main()
