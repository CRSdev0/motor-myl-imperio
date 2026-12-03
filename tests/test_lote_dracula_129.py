"""Lote 129 de la edicion Dracula: #1059 VALVE ALBE y #1076 TRIPULACION
MALDITA.

Clausulas de #1059 VALVE ALBE:
1. Reduce su coste en tres Oros por cada uno de tus Totem de coste 1 o mas
   que Destruyas al jugarlo, hasta un minimo de 1.
2. Cuando entra en juego, tu oponente Descarta una carta por cada Totem que
   haya salido de tu Linea de Apoyo este turno, maximo dos.

Clausulas de #1076 TRIPULACION MALDITA:
1. Solo puede ser jugado si hay siete o mas cartas en el Cementerio oponente.
2. Nombra una carta; tu oponente toma una carta al azar de su Cementerio y si
   es esa carta, la juegas reduciendo su coste en dos Oros hasta un minimo de
   0.
3. De lo contrario, Roba dos cartas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula, DB_DRACULA,
)
from myl.engine import Action, CardType  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
VALVA = 1059
TRIPULACION = 1076
ALIADO = 1152          # Duque Godofredo: Aliado de coste 2
ALIADO_1 = 1039        # Rey de los Locolicos: Aliado de coste 1
ALIADO_4 = 1116        # Monjas de Budapest: Aliado de coste 4
TOTEM_1 = 1048         # Abadia de Carfax: Totem de coste 1
TOTEM_2 = 1017         # Cementerio Maldito: Totem de coste 2
ARMA = 1080            # Kukri
TALISMAN = 1171        # Mala Flecha: Talisman de coste 1


def base(seed: int):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona,
                           controlador=controlador)


def viva(g, jugador, numero, zona):
    """Carta con su caja de texto real (la carta bajo prueba)."""
    return colocar_dracula(g, jugador, numero, zona)


def totems(g, n, numero=TOTEM_2):
    return [poner(g, P0, numero, Zone.LINEA_APOYO) for _ in range(n)]


def oro(g, n, jugador=P0):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def cementerio_rival(g, n, numero=ALIADO_1):
    return [poner(g, P1, numero, Zone.CEMENTERIO) for _ in range(n)]


def mano_rival(g, n, numero=ALIADO):
    return [poner(g, P1, numero, Zone.MANO) for _ in range(n)]


def jugar_talisman(g, carta, opcion=None, oro_extra=0):
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    oro(g, 1 + oro_extra)
    g.aplicar(Action.jugar(carta.uid))
    if opcion is not None:
        responder_dracula(g, opcion=opcion)


class ValvaAlbe1059(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1059_entrada_del_catalogo(self):
        e = self.assert_entrada(VALVA, completo_carta=True)
        self.assertEqual(e["reduccion_por_destruir"],
                         {"minimo": 1, "por_carta": 3,
                          "filtro": "totem_coste_1_o_mas"})
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "descartar")
        self.assertEqual(paso["params"]["a"], "rival")
        self.assertEqual(paso["params"]["n"],
                         {"tipo": "totems_salidos_apoyo", "max": 2})

    def test_c1059_sin_totems_paga_el_coste_impreso(self):
        g = base(129001)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        self.assertFalse(g.elecciones)
        self.assertIs(v.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 7)

    def test_c1059_destruye_dos_totems_y_paga_uno(self):
        g = base(129002)
        t1, t2 = totems(g, 2)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        (eleccion,) = g.elecciones
        self.assertEqual(eleccion.opciones, ("0", "1", "2"))
        responder_dracula(g, opcion="2")
        self.assertIs(v.zona, Zone.LINEA_DEFENSA)
        self.assertIs(t1.zona, Zone.CEMENTERIO)
        self.assertIs(t2.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c1059_limite_tres_totems_solo_descuentan_dos(self):
        g = base(129003)
        cartas = totems(g, 3)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        (eleccion,) = g.elecciones
        self.assertEqual(eleccion.opciones, ("0", "1", "2"))
        responder_dracula(g, opcion="2")
        self.assertEqual(
            sum(1 for c in cartas if c.zona is Zone.CEMENTERIO), 2)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c1059_puede_declinar_la_reduccion_si_puede_pagar(self):
        g = base(129004)
        t1, t2 = totems(g, 2)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        responder_dracula(g, opcion="0")
        self.assertIs(t1.zona, Zone.LINEA_APOYO)
        self.assertIs(t2.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 7)

    def test_c1059_solo_ofrece_la_cantidad_que_hace_pagable(self):
        g = base(129005)
        totems(g, 2)
        v = viva(g, P0, VALVA, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        oro(g, 1)
        g.aplicar(Action.jugar(v.uid))
        (eleccion,) = g.elecciones
        # Con un solo Oro, solo dos Totems abaratan el coste hasta 1.
        self.assertEqual(eleccion.opciones, ("2",))

    def test_c1059_totems_fuera_de_juego_no_son_elegibles(self):
        g = base(129006)
        mano = poner(g, P0, TOTEM_2, Zone.MANO)
        cementerio = poner(g, P0, TOTEM_2, Zone.CEMENTERIO)
        castillo = poner(g, P0, TOTEM_2, Zone.CASTILLO)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        self.assertFalse(g.elecciones)
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(cementerio.zona, Zone.CEMENTERIO)
        self.assertIs(castillo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 7)

    def test_c1059_totem_rival_no_abarata(self):
        g = base(129007)
        rival = poner(g, P1, TOTEM_2, Zone.LINEA_APOYO)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        self.assertFalse(g.elecciones)
        self.assertIs(rival.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 7)

    def test_c1059_totem_siendo_jugado_no_es_elegible(self):
        g = base(129008)
        t1, t2 = totems(g, 2)
        # AGENTS 2.4: una carta que se esta jugando no es recurso de coste.
        t2.jugandose = True
        try:
            v = viva(g, P0, VALVA, Zone.MANO)
            jugar_dracula(g, v)
            (eleccion,) = g.elecciones
            self.assertEqual(eleccion.opciones, ("0", "1"))
            responder_dracula(g, opcion="1")
        finally:
            t2.jugandose = False
        self.assertIs(t1.zona, Zone.CEMENTERIO)
        self.assertIs(t2.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 4)

    def test_c1059_filtro_exige_totem_de_coste_uno_o_mas(self):
        filtro = F.filtro_por_nombre("totem_coste_1_o_mas")
        ctx = F.Contexto()
        self.assertTrue(filtro(def_de_dracula(TOTEM_1), ctx))
        self.assertTrue(filtro(def_de_dracula(TOTEM_2), ctx))
        self.assertFalse(filtro(def_de_dracula(ALIADO), ctx))
        self.assertFalse(filtro(def_de_dracula(ARMA), ctx))
        # Ningun Totem impreso de la edicion cuesta 0: el suelo >= 1 se cumple.
        for d in DB_DRACULA.by_type(CardType.TOTEM):
            self.assertTrue(type(d.coste_oro) is int and d.coste_oro >= 1)

    # --- clausula 2: descarte del oponente ----------------------------
    def test_c1059_etb_sin_totems_salidos_no_descarta(self):
        g = base(129010)
        mano_rival(g, 3)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        self.assertEqual(len(g.state.jugadores[P1].mano), 3)
        self.assertFalse(eventos_dracula(g, "carta_descartada"))

    def test_c1059_etb_descarta_por_los_destruidos_como_coste(self):
        g = base(129011)
        totems(g, 2)
        mano_rival(g, 3)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        responder_dracula(g, opcion="2")
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        (evento,) = eventos_dracula(g, "carta_descartada")
        self.assertEqual(evento.datos["n"], 2)

    def test_c1059_etb_limite_dos_aunque_salgan_tres(self):
        g = base(129012)
        for c in totems(g, 3):
            E.subir(g, P0, carta=c.uid)
        mano_rival(g, 4)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)
        (evento,) = eventos_dracula(g, "carta_descartada")
        self.assertEqual(evento.datos["n"], 2)

    def test_c1059_etb_un_solo_totem_descarta_una(self):
        g = base(129013)
        t = poner(g, P0, TOTEM_1, Zone.LINEA_APOYO)
        E.destruir(g, P1, carta=t.uid)
        mano_rival(g, 2)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        (evento,) = eventos_dracula(g, "carta_descartada")
        self.assertEqual(evento.datos["n"], 1)

    def test_c1059_etb_no_cuenta_totems_de_turnos_anteriores(self):
        g = base(129014)
        t = poner(g, P0, TOTEM_1, Zone.LINEA_APOYO)
        E.destruir(g, P1, carta=t.uid)
        g.state.turno += 1
        mano_rival(g, 2)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)
        self.assertFalse(eventos_dracula(g, "carta_descartada"))

    def test_c1059_etb_no_cuenta_totems_del_rival(self):
        g = base(129015)
        rival = poner(g, P1, TOTEM_1, Zone.LINEA_APOYO)
        E.destruir(g, P0, carta=rival.uid)
        mano_rival(g, 2)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)
        self.assertFalse(eventos_dracula(g, "carta_descartada"))

    def test_c1059_etb_descarta_lo_que_haya_si_falta_mano(self):
        g = base(129016)
        totems(g, 2)
        mano_rival(g, 1)
        v = viva(g, P0, VALVA, Zone.MANO)
        jugar_dracula(g, v)
        responder_dracula(g, opcion="2")
        self.assertEqual(g.state.jugadores[P1].mano, [])
        (evento,) = eventos_dracula(g, "carta_descartada")
        self.assertEqual(evento.datos["n"], 1)


class TripulacionMaldita1076(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1076_entrada_del_catalogo(self):
        e = self.assert_entrada(TRIPULACION, completo_carta=True)
        self.assertEqual(e["condicion_jugar"],
                         {"tipo": "carta_en_zona", "zona": "cementerio",
                          "de": "cualquiera", "n": 7, "jugador": "rival"})
        nombrar, revelar, rama = e["resolucion_talisman"]["programa"]
        self.assertEqual(nombrar["v"], "nombrar")
        self.assertEqual(revelar["v"], "revelar_al_azar")
        self.assertEqual(revelar["params"]["de"], "rival")
        self.assertEqual(revelar["params"]["zona"], "cementerio")
        self.assertEqual(rama["op"], "si")
        self.assertEqual(rama["condicion"],
                         {"tipo": "mostradas_cumplen",
                          "filtro": "nombre_nombrado", "n": 1})
        paso = rama["entonces"][0]
        self.assertEqual(paso["v"], "jugar_mostradas")
        self.assertEqual(paso["params"]["origen"], "cementerio_rival")
        self.assertEqual(paso["params"]["reduccion_coste"],
                         {"cantidad": 2, "minimo": 0})
        self.assertEqual(rama["si_no"][0]["v"], "robar")
        self.assertEqual(rama["si_no"][0]["params"]["n"], 2)

    def test_c1076_solo_se_juega_con_siete_en_el_cementerio_rival(self):
        g = base(129100)
        cementerio_rival(g, 6)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        oro(g, 1)
        self.assertFalse(g.puede_jugar_carta(P0, t)[0])
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == t.uid], [])

    def test_c1076_con_siete_si_se_juega(self):
        g = base(129101)
        cementerio_rival(g, 7)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        oro(g, 1)
        self.assertTrue(g.puede_jugar_carta(P0, t)[0])

    def test_c1076_la_condicion_cuenta_cartas_de_cualquier_tipo(self):
        g = base(129102)
        cementerio_rival(g, 4, ALIADO_1)
        poner(g, P1, TOTEM_1, Zone.CEMENTERIO)
        poner(g, P1, ARMA, Zone.CEMENTERIO)
        poner(g, P1, TALISMAN, Zone.CEMENTERIO)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        oro(g, 1)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 7)
        self.assertTrue(g.puede_jugar_carta(P0, t)[0])

    def test_c1076_las_cartas_de_la_mano_rival_no_cuentan(self):
        g = base(129103)
        cementerio_rival(g, 6)
        poner(g, P1, ALIADO, Zone.MANO)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        oro(g, 1)
        self.assertFalse(g.puede_jugar_carta(P0, t)[0])

    # --- clausula 2: acierto ------------------------------------------
    def test_c1076_acierto_juega_la_carta_revelada_con_dos_menos(self):
        g = base(129110)
        cementerio_rival(g, 7, ALIADO)     # coste 2: todas del mismo nombre
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion="DUQUE GODOFREDO")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 6)
        (jugada,) = g.state.jugadores[P0].linea_defensa
        self.assertEqual(g.state.nombre_de(jugada), "DUQUE GODOFREDO")
        self.assertEqual(jugada.owner, P1)
        self.assertEqual(jugada.controller, P0)
        # Solo se pago el Oro del Talisman: el Aliado costo 2 - 2 = 0.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c1076_acierto_reduce_a_cero_una_carta_de_coste_uno(self):
        g = base(129111)
        cementerio_rival(g, 7, ALIADO_1)   # coste 1
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion=def_de_dracula(ALIADO_1).nombre)
        responder_dracula(g)
        (jugada,) = g.state.jugadores[P0].linea_defensa
        self.assertEqual(g.state.nombre_de(jugada),
                         def_de_dracula(ALIADO_1).nombre)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c1076_acierto_coste_cuatro_paga_dos(self):
        g = base(129112)
        cementerio_rival(g, 7, ALIADO_4)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion=def_de_dracula(ALIADO_4).nombre,
                       oro_extra=2)
        responder_dracula(g)
        (jugada,) = g.state.jugadores[P0].linea_defensa
        self.assertEqual(g.state.nombre_de(jugada),
                         def_de_dracula(ALIADO_4).nombre)
        # 1 del Talisman + 2 de la carta jugada desde el Cementerio rival.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 3)

    def test_c1076_la_revelada_no_se_mueve_al_azar(self):
        g = base(129113)
        cartas = cementerio_rival(g, 7, ALIADO_1)
        uids = {c.uid for c in cartas}
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion=def_de_dracula(ALIADO_1).nombre)
        (evento,) = eventos_dracula(g, "carta_revelada")
        self.assertIn(evento.datos["carta"], uids)
        self.assertIs(evento.datos["al_azar"], True)
        self.assertEqual(evento.datos["zona"], "cementerio")

    def test_c1076_revelar_sin_cartas_no_rompe(self):
        g = base(129114)
        self.assertEqual(E.revelar_al_azar(g, P0)["reveladas"], [])
        self.assertTrue(eventos_dracula(g, "revelar_al_azar_sin_cartas"))

    # --- clausula 3: fallo --------------------------------------------
    def test_c1076_fallo_roba_dos_y_no_mueve_el_cementerio(self):
        g = base(129120)
        cementerio_rival(g, 7, ALIADO)
        for _ in range(3):
            poner(g, P0, ALIADO, Zone.CASTILLO)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion="ABADÍA DE CARFAX")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 7)
        self.assertEqual(g.state.jugadores[P0].linea_defensa, [])
        self.assertTrue(eventos_dracula(g, "robar"))

    def test_c1076_fallo_el_nombre_debe_coincidir_no_basta_con_estar_en_el_mazo(
            self):
        g = base(129121)
        for _ in range(7):
            poner(g, P1, ALIADO, Zone.CEMENTERIO)
        for _ in range(3):
            poner(g, P0, ALIADO_1, Zone.CASTILLO)
        # El nombre elegido existe en la partida (en el Castillo), pero no es
        # la carta revelada: la rama es la de robar.
        poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion=def_de_dracula(ALIADO_1).nombre)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(g.state.jugadores[P0].linea_defensa, [])
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 7)

    def test_c1076_el_talisman_termina_en_el_cementerio(self):
        g = base(129122)
        cementerio_rival(g, 7, ALIADO)
        for _ in range(3):
            poner(g, P0, ALIADO, Zone.CASTILLO)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        jugar_talisman(g, t, opcion="ABADÍA DE CARFAX")
        responder_dracula(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c1076_sin_candidatas_jugables_en_el_cementerio_rival(self):
        g = base(129123)
        cementerio_rival(g, 7, ALIADO_4)
        t = viva(g, P0, TRIPULACION, Zone.MANO)
        # Sin Oro para el Aliado de coste 4 (2 tras la reduccion) no se juega.
        jugar_talisman(g, t, opcion=def_de_dracula(ALIADO_4).nombre)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].linea_defensa, [])
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 7)


if __name__ == "__main__":
    unittest.main()
