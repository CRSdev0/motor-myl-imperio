"""F4 Lote 0: #150 Paladin del Fuego Blanco, #227 Vigilantes, #066 (copia de #026).

Un test por clausula (nombres ``test_cNNN_*``, ver ``plantilla_cartas.py``).
#226 Hidromiel (antes hueco de este lote) se conecto con ECL-011 P1: sus tests
estan en ``test_cartas_ecl011.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    eventos, jugar_desde_mano, partida, poner_oro_en_reserva, relleno, uids,
)

CLAVE_PALADIN = "etb:paladin_descartar_oro_o_arma"
ARMA_COSTE_1 = "187"      # Hacha Danesa (sin programa)
ARMA_COSTE_2 = "188"      # Hacha de Seth (sin programa)


def jugar_paladin(g, mano_extra=2):
    """Paladin en mano + ``mano_extra`` cartas de relleno; lo juega.

    Devuelve (paladin, relleno_en_mano). Queda abierta la declaracion opcional.
    """
    pal = colocar(g, 0, 150, Zone.MANO)
    rell = relleno(g, 0, Zone.MANO, mano_extra)
    jugar_desde_mano(g, pal)
    return pal, rell


def declarar(g, usar=True):
    assert g.elecciones
    assert g.elecciones[0].parametro == "declaracion_disparadores"
    g.aplicar(Action.elegir_cartas((-1,) if usar else ()))


def resolver_busqueda(g, carta, origen="castillo_propio", descarte=None):
    """Responde las elecciones pendientes (Descartar, origen, carta) hasta el final.

    El orden entre el pago del coste y la eleccion de origen depende de cuantas
    cartas pueden descartarse, asi que se contestan segun el tipo de eleccion.
    """
    for _ in range(8):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(origen))
        elif carta.uid in e.candidatos:
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        elif descarte is not None and descarte.uid in e.candidatos:
            g.aplicar(Action.elegir_cartas((descarte.uid,)))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
    raise AssertionError("la busqueda no termino")


class Paladin150(PlantillaCartas):
    def test_c150_entrada_del_catalogo(self):
        e = self.assert_entrada(150, completo_carta=True)
        self.assertEqual(len(e["programa"]), 1)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertIs(e["programa"][0]["opcional"], True)
        self.assertEqual(e["programa"][0]["coste"]["accion"], "descartar")

    def test_c150_etb_es_opcional_y_se_puede_omitir(self):
        g = partida(11)
        pal, rell = jugar_paladin(g)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)
        self.assertEqual(uids(g.state.jugadores[0].mano), uids(rell))
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
        self.assertFalse(eventos(g, "etb_efecto"))

    def test_c150_modo_generar_oro_para_armas_descartando(self):
        g = partida(12)
        pal, rell = jugar_paladin(g)
        declarar(g)
        self.assertEqual(g.elecciones[0].opciones,
                         ("generar_oro_armas", "buscar_arma_coste_1"))
        g.aplicar(Action.elegir_opcion("generar_oro_armas"))
        pago = g.elecciones[0]
        self.assertEqual(pago.tipo.value, "cartas")
        self.assertEqual(set(pago.candidatos), set(uids(rell)))
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)  # nada antes del pago
        g.aplicar(Action.elegir_cartas((rell[0].uid,)))
        p = g.state.jugadores[0]
        self.assertFalse(g.elecciones)
        self.assertIs(rell[0].zona, Zone.CEMENTERIO)
        self.assertEqual(uids(p.mano), [rell[1].uid])
        self.assertEqual(p.oro_virtual, 1)
        self.assertEqual(len(p.creditos_oro_virtual), 1)
        self.assertEqual(eventos(g, "etb_efecto")[0].datos["clave"], CLAVE_PALADIN)

    def test_c150_oro_generado_solo_paga_armas(self):
        g = partida(13)
        pal, rell = jugar_paladin(g)
        declarar(g)
        g.aplicar(Action.elegir_opcion("generar_oro_armas"))
        g.aplicar(Action.elegir_cartas((rell[0].uid,)))
        p = g.state.jugadores[0]
        regla = p.creditos_oro_virtual[0].restriccion
        self.assertTrue(regla.compatible("Armas", 1))
        for tipo in ("Aliados", "Tótems", "Talismanes", "Oros"):
            self.assertFalse(regla.compatible(tipo, 1), tipo)
        # Y se gasta de verdad al jugar un Arma de coste 1, sin Reserva.
        arma = colocar(g, 0, ARMA_COSTE_1, Zone.MANO)
        g.aplicar(Action.jugar(arma.uid, pal.uid))
        self.assertEqual(p.oro_virtual, 0)
        self.assertNotEqual(arma.zona, Zone.MANO)

    def test_c150_modo_buscar_arma_coste_1_en_castillo(self):
        g = partida(14)
        relleno(g, 0, Zone.CASTILLO, 4)
        arma = colocar(g, 0, ARMA_COSTE_1, Zone.CASTILLO)
        arma2 = colocar(g, 0, ARMA_COSTE_2, Zone.CASTILLO)
        pal, rell = jugar_paladin(g)
        declarar(g)
        g.aplicar(Action.elegir_opcion("buscar_arma_coste_1"))
        resolver_busqueda(g, arma, "castillo_propio", rell[0])
        p = g.state.jugadores[0]
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(arma2.zona, Zone.CASTILLO)       # coste 2: no es legal
        self.assertIs(rell[0].zona, Zone.CEMENTERIO)
        self.assertEqual(p.oro_virtual, 0)
        self.assertIn(arma.uid, uids(p.mano))

    def test_c150_modo_buscar_arma_coste_1_en_cementerio(self):
        g = partida(15)
        relleno(g, 0, Zone.CASTILLO, 4)
        arma = colocar(g, 0, ARMA_COSTE_1, Zone.CEMENTERIO)
        arma2 = colocar(g, 0, ARMA_COSTE_2, Zone.CEMENTERIO)
        pal, rell = jugar_paladin(g)
        declarar(g)
        g.aplicar(Action.elegir_opcion("buscar_arma_coste_1"))
        resolver_busqueda(g, arma, "cementerio_propio", rell[0])
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(arma2.zona, Zone.CEMENTERIO)
        self.assertIs(rell[0].zona, Zone.CEMENTERIO)

    def test_c150_sin_carta_que_descartar_no_es_declarable(self):
        g = partida(16)
        pal = colocar(g, 0, 150, Zone.MANO)
        jugar_desde_mano(g, pal)       # mano vacia: Descartar impagable
        self.assertFalse(g.elecciones)
        self.assertFalse(eventos(g, "etb_efecto"))
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)

    def test_c150_descartar_se_paga_aunque_la_busqueda_no_halle_arma(self):
        """CP-001: el coste ya pagado no se devuelve si el efecto falla."""
        g = partida(17)
        relleno(g, 0, Zone.CASTILLO, 4)       # sin Armas en Castillo ni Cementerio
        pal, rell = jugar_paladin(g, mano_extra=1)
        declarar(g)
        g.aplicar(Action.elegir_opcion("buscar_arma_coste_1"))
        for _ in range(4):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            g.aplicar(Action.elegir_cartas((rell[0].uid,)) if e.tipo.value == "cartas"
                      else Action.elegir_opcion(e.opciones[0]))
        self.assertFalse(g.elecciones)
        self.assertIs(rell[0].zona, Zone.CEMENTERIO)
        self.assertEqual(list(g.state.jugadores[0].mano), [])


    # --- ECL-011 P5: ramas de la busqueda ---------------------------------
    def test_c150_rama_castillo_elegible_sin_arma_baraja_y_consume_el_uso(self):
        """Sin Arma en ninguna zona: solo se ofrece el Castillo (zona privada)."""
        g = partida(18)
        relleno(g, 0, Zone.CASTILLO, 4)
        pal, rell = jugar_paladin(g, mano_extra=1)
        declarar(g)
        g.aplicar(Action.elegir_opcion("buscar_arma_coste_1"))
        # el Cementerio sin Arma no es un origen declarable: no hay eleccion
        # de origen y la busqueda del Castillo (que fallara) se resuelve.
        for _ in range(3):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            self.assertNotEqual(e.clave, "buscar_origen:0")
            g.aplicar(Action.elegir_cartas((rell[0].uid,)))
        self.assertFalse(g.elecciones)
        self.assertIs(rell[0].zona, Zone.CEMENTERIO)           # Descartar pagado
        self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
        self.assertEqual(list(g.state.jugadores[0].mano), [])
        self.assertEqual(len(eventos(g, "etb_efecto")), 1)

    def test_c150_rama_cementerio_exige_arma_al_declarar(self):
        g = partida(19)
        relleno(g, 0, Zone.CASTILLO, 4)
        pal, rell = jugar_paladin(g, mano_extra=1)
        declarar(g)
        g.aplicar(Action.elegir_opcion("buscar_arma_coste_1"))
        # sin Arma de coste 1 en el Cementerio no hay origen alternativo
        self.assertTrue(
            not g.elecciones or g.elecciones[0].clave != "buscar_origen:0")

    def test_c150_ambas_ramas_se_ofrecen_con_arma_en_el_cementerio(self):
        g = partida(20)
        relleno(g, 0, Zone.CASTILLO, 4)
        colocar(g, 0, ARMA_COSTE_1, Zone.CEMENTERIO)
        pal, rell = jugar_paladin(g, mano_extra=1)
        declarar(g)
        g.aplicar(Action.elegir_opcion("buscar_arma_coste_1"))
        e = g.elecciones[0]
        self.assertEqual(e.clave, "buscar_origen:0")
        self.assertEqual(e.opciones, ("castillo_propio", "cementerio_propio"))

    def test_c150_el_oro_generado_dura_hasta_el_fin_de_turno(self):
        from myl.engine.oro_virtual import DURACION_FIN_TURNO
        g = partida(22)
        pal, rell = jugar_paladin(g)
        declarar(g)
        g.aplicar(Action.elegir_opcion("generar_oro_armas"))
        g.aplicar(Action.elegir_cartas((rell[0].uid,)))
        credito = g.state.jugadores[0].creditos_oro_virtual[0]
        self.assertEqual(credito.duracion, DURACION_FIN_TURNO)


class Vigilantes227(PlantillaCartas):
    def test_c227_oro_sin_texto_sin_clausulas(self):
        e = self.assert_entrada(227, completo_carta=True)
        self.assertEqual((def_de(227).habilidad or "").strip(), "")
        self.assertEqual(e["programa"], [])
        self.assertIs(e["sin_habilidades"], True)

    def test_c227_se_pone_en_la_reserva_sin_efectos(self):
        g = partida(21)
        oro = colocar(g, 0, 227, Zone.MANO)
        poner_oro_en_reserva(g, oro)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertFalse(eventos(g, "etb_dispara"))
        self.assertFalse(g.elecciones)


class Trono066(PlantillaCartas):
    """#066 es reimpresion de #026: su entrada la genera tools/generar_reimpresiones.

    #026/#066 sigue con ``completo_carta: false`` por la duda D7.2 (sin dictamen).
    """

    def test_c066_entrada_identica_a_c026(self):
        e66, e26 = entrada_de(66), entrada_de(26)
        self.assertEqual(e66, e26)
        self.assertIs(e66["completo_carta"], True)

    def test_c066_clausula_etb_baraja_2_y_roba_3(self):
        g = partida(31)
        trono = colocar(g, 0, 66, Zone.MANO)
        relleno(g, 0, Zone.MANO, 3)
        relleno(g, 0, Zone.CASTILLO, 6)
        p = g.state.jugadores[0]
        poner_oro_en_reserva(g, trono)
        while g.elecciones:
            e = g.elecciones[0]
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertEqual(len(eventos(g, "etb_efecto")), 1)
        # 3 en mano -> baraja 2 (al Castillo) -> roba 3  =>  1 + 3 = 4 en mano.
        self.assertEqual(len(p.mano), 4)

    def test_c066_clausula_continua_cargada_como_la_de_c026(self):
        g = partida(32)
        d66, d26 = def_de(66), def_de(26)
        self.assertEqual(
            [c.clave for c in g.continuas_declaradas[d66.id]],
            [c.clave for c in g.continuas_declaradas[d26.id]],
        )


if __name__ == "__main__":
    unittest.main()
