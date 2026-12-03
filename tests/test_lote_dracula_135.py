"""Lote 135 de la edicion Dracula: #1078 LLAMADA SOMBRIA.

Clausulas de #1078 LLAMADA SOMBRIA:
1. Solo puedes jugarla si controlas tres o mas Oros.
2. Busca un Arma de coste 1 en un Castillo y juegala sin pagar su coste.
3. Cuando la habilidad de un Arma de coste 1 se resuelva, puedes pagar un Oro
   y Desterrar esta carta de tu Cementerio para repetir ese efecto.

La clausula 3 se prueba en sus dos vias de resolucion: una habilidad ACTIVADA
(Espada del Juicio desde el Cementerio, Hacha Danesa) y una DISPARADA (Kukri
al entrar en juego), incluyendo una eleccion pendiente dentro del efecto.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, colocar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
LLAMADA = 1078
HACHA_DANESA = 1174        # Arma de coste 1, activada: Barajar + Robar
HACHA_SETH = 1175          # Arma de coste 2 (control negativo)
ESPADA_JUICIO = 1225       # Arma de coste 1, activada desde el Cementerio
KUKRI = 1080               # Arma de coste 1, ETB disparado con eleccion
ALIADO = 1002              # Aliado para portar / recibir Fuerza
ALIADO_BARATO = 1039       # Aliado de coste 1 (objetivo rival de Hacha)
TEXTO = (
    "Sólo puedes jugarla si controlas tres o más Oros. Busca un Arma de coste "
    "1 en un Castillo y juégala sin pagar su coste. Cuando la habilidad de un "
    "Arma de coste 1 se resuelva, puedes pagar un Oro y Desterrar esta carta "
    "de tu Cementerio para repetir ese efecto."
)


def base(seed: int = 135, *, oro: int = 3) -> object:
    """Partida Dracula vacia con Castillos poblados y Vigilia de P0."""
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    g.elecciones.clear()
    g.state.ganador = None
    relleno_dracula(g, P0, Zone.CASTILLO, 8)
    relleno_dracula(g, P1, Zone.CASTILLO, 8)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return g


def acciones_jugar(g, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "JUGAR_CARTA"]


def resolver(g, *, elegir=(), opcion=None, aceptar=True, limite=60) -> None:
    """Resuelve elecciones; en la declaracion de disparadores acepta/declina."""
    responder_dracula(
        g, elegir=elegir, opcion=opcion, aceptar=aceptar, limite=limite,
    )


def eventos(g, tipo):
    return [e for e in g.state.log.events if e.tipo == tipo]


class LlamadaSombria1078(PlantillaDracula):
    # ------------------------------------------------------------------
    # Catalogo
    # ------------------------------------------------------------------
    def test_c1078_entrada_del_catalogo(self):
        e = self.assert_entrada(LLAMADA, completo_carta=True)
        self.assertEqual(e["texto"], TEXTO)
        self.assertIs(e["completo"], True)
        cond = e["condicion_jugar"]
        self.assertEqual(cond, {"tipo": "controlas_al_menos",
                                "de": "oro", "n": 3})
        buscar = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(buscar["v"], "buscar")
        p = buscar["params"]
        self.assertEqual(p["n"], 1)
        self.assertEqual(p["origenes"],
                         ["castillo_propio", "castillo_rival"])
        self.assertEqual(p["destino"], "jugar")
        self.assertEqual(p["filtro"], "arma_coste_1")
        self.assertTrue(p["autorizar_jugar_desde_origen"])
        self.assertTrue(p["sin_pagar_coste_impreso"])
        (disparador,) = e["programa"]
        self.assertEqual(disparador["evento"], "habilidad_arma1_resuelta")
        self.assertEqual(disparador["desde_zonas"], ["Cementerio"])
        self.assertTrue(disparador["opcional"])
        self.assertEqual(disparador["coste"], {
            "tipo": "accion", "accion": "desterrar",
            "fuente": True, "oro": 1,
        })
        pago, repetir = disparador["pasos"]
        self.assertEqual(pago["op"], "pagar_coste_disparador")
        self.assertEqual(repetir["v"], "repetir_efecto_arma1")

    # ------------------------------------------------------------------
    # Clausula 1: tres o mas Oros
    # ------------------------------------------------------------------
    def test_c1078_clausula1_tres_oros_permite_jugarla(self):
        g = base(oro=3)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, HACHA_DANESA, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        self.assertIn(llamada.uid, [a.uid for a in acciones_jugar(g)])
        g.aplicar(Action.jugar(llamada.uid))
        resolver(g)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c1078_clausula1_dos_oros_no_permite_jugarla(self):
        g = base(oro=2)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, HACHA_DANESA, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        self.assertNotIn(llamada.uid, [a.uid for a in acciones_jugar(g)])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(llamada.uid))
        self.assertIs(llamada.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])
        self.assertEqual(eventos(g, "coste_pagado"), [])

    def test_c1078_clausula1_cuatro_oros_sigue_permitiendo(self):
        g = base(oro=4)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P0, HACHA_DANESA, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        self.assertIn(llamada.uid, [a.uid for a in acciones_jugar(g)])

    # ------------------------------------------------------------------
    # Clausula 2: buscar y jugar un Arma de coste 1
    # ------------------------------------------------------------------
    def _jugar_llamada(self, g, llamada, *, origen="castillo_propio",
                       arma=None):
        g.aplicar(Action.jugar(llamada.uid))
        # Primera eleccion: Castillo de origen.
        resolver(g, opcion=origen, elegir=(arma.uid,) if arma else ())

    def test_c1078_clausula2_busca_y_juega_arma_coste1_gratis(self):
        g = base(oro=3)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, HACHA_DANESA, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        self._jugar_llamada(g, llamada, arma=arma)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(arma.controller, P0)
        # Solo se pago el coste de LLAMADA (1 Oro); el Arma fue gratis.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)
        sin_coste = eventos(g, "jugada_sin_coste")
        self.assertEqual([e.datos["carta"] for e in sin_coste], [arma.uid])

    def test_c1078_clausula2_castillo_rival_tambien_es_elegible(self):
        g = base(oro=3)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P1, HACHA_DANESA, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        self._jugar_llamada(g, llamada, origen="castillo_rival", arma=arma)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(arma.controller, P0)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)

    def test_c1078_clausula2_no_elige_arma_de_coste_2(self):
        g = base(oro=3)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma2 = colocar_dracula(g, P0, HACHA_SETH, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        self._jugar_llamada(g, llamada)
        self.assertIs(arma2.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[P0].linea_apoyo, [])
        self.assertIs(llamada.zona, Zone.CEMENTERIO)

    def test_c1078_clausula2_y_3_el_arma_buscado_dispara_la_repeticion(self):
        # El ETB del Arma jugada por la busqueda se resuelve DESPUES de que
        # LLAMADA termine y vaya al Cementerio: su habilidad de coste 1 ya
        # puede repetirse con la propia carta que la jugo.
        g = base(seed=141, oro=3)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        kukri = colocar_dracula(g, P0, KUKRI, Zone.CASTILLO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.MANO)
        relleno_dracula(g, P1, Zone.MANO, 2)
        g.aplicar(Action.jugar(llamada.uid))
        resolver(g, opcion="castillo_propio", elegir=(kukri.uid,))
        self.assertIs(kukri.zona, Zone.LINEA_APOYO)
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].mano), 0)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    # ------------------------------------------------------------------
    # Clausula 3: repetir la habilidad resuelta de un Arma de coste 1
    # ------------------------------------------------------------------
    def _escenario_espada(self, *, oro=2):
        g = base(seed=136, oro=oro)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        espada = colocar_dracula(g, P0, ESPADA_JUICIO, Zone.CEMENTERIO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        return g, aliado, espada, llamada

    def test_c1078_clausula3_activada_repite_el_efecto(self):
        g, aliado, espada, llamada = self._escenario_espada(oro=2)
        fuerza0 = g.fuerza_efectiva(aliado)
        acc = activaciones_dracula(g, espada, P0)
        g.aplicar(acc[0])
        # Elige el Aliado objetivo y acepta la Llamada Sombria.
        resolver(g, elegir=(aliado.uid,))
        self.assertIs(espada.zona, Zone.DESTIERRO)
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 4)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    def test_c1078_clausula3_sin_oro_no_ofrece_la_repeticion(self):
        g, aliado, espada, llamada = self._escenario_espada(oro=0)
        fuerza0 = g.fuerza_efectiva(aliado)
        acc = activaciones_dracula(g, espada, P0)
        g.aplicar(acc[0])
        resolver(g, elegir=(aliado.uid,))
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 2)
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta_dispara"), [])
        self.assertEqual(eventos(g, "habilidad_arma1_repetida"), [])

    def test_c1078_clausula3_declinar_la_repeticion_no_paga(self):
        g, aliado, espada, llamada = self._escenario_espada(oro=2)
        fuerza0 = g.fuerza_efectiva(aliado)
        acc = activaciones_dracula(g, espada, P0)
        g.aplicar(acc[0])
        resolver(g, elegir=(aliado.uid,), aceptar=False)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza0 + 2)

    def _escenario_hacha(self, *, oro=2, llamada_zona=Zone.CEMENTERIO):
        g = base(seed=137, oro=oro)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        hacha = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
        objetivo = colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
        llamada = colocar_dracula(g, P0, LLAMADA, llamada_zona)
        return g, hacha, objetivo, llamada

    def test_c1078_clausula3_replay_omite_objetivo_ya_movido(self):
        g, hacha, objetivo, llamada = self._escenario_hacha(oro=2)
        mano0 = len(g.state.jugadores[P0].mano)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        resolver(g, elegir=(objetivo.uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        omitidos = [e for e in eventos(g, "objetivo_no_vigente")
                    if e.datos.get("objetivo") == objetivo.uid]
        self.assertTrue(omitidos)
        self.assertEqual(omitidos[0].datos["verbo"], "barajar")

    def test_c1078_clausula3_arma_de_coste_2_no_dispara(self):
        g = base(seed=138, oro=2)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        hacha = colocar_dracula(g, P0, HACHA_SETH, Zone.LINEA_APOYO)
        objetivo = colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        self.assertEqual(g.db.get(hacha.def_id).coste_oro, 2)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        resolver(g, elegir=(objetivo.uid,))
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_c1078_clausula3_llamada_en_mano_no_dispara(self):
        g, hacha, objetivo, llamada = self._escenario_hacha(
            llamada_zona=Zone.MANO)
        g.aplicar(activaciones_dracula(g, hacha, P0)[0])
        resolver(g, elegir=(objetivo.uid,))
        self.assertIs(llamada.zona, Zone.MANO)
        self.assertEqual(eventos(g, "habilidad_arma1_resuelta"), [])

    def test_c1078_clausula3_disparada_etb_tambien_repite(self):
        g = base(seed=139, oro=2)
        kukri = colocar_dracula(g, P0, KUKRI, Zone.LINEA_APOYO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        mano_rival = relleno_dracula(g, P1, Zone.MANO, 3)
        g._registrar_y_disparar_etb(kukri)
        # El rival Baraja una carta; despues la Llamada repite el efecto.
        resolver(g, elegir=(mano_rival[0].uid,))
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertEqual(
            len(eventos(g, "habilidad_arma1_resuelta_dispara")), 1)
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    def test_c1078_clausula3_disparada_modal_repite_el_modo_elegido(self):
        g = base(seed=142, oro=2)
        espada = colocar_dracula(g, P0, ESPADA_JUICIO, Zone.LINEA_APOYO)
        llamada = colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
        mano0 = len(g.state.jugadores[P0].mano)
        dest0 = len(g.state.jugadores[P0].destierro)
        g._registrar_y_disparar_etb(espada)
        # Modo: Castillo propio (Destierra 3 del tope y Roba 1). Se repite el
        # MISMO modo ya elegido, no se vuelve a preguntar por el modo.
        resolver(g, opcion="castillo_propio")
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        self.assertEqual(
            len(g.state.jugadores[P0].destierro), dest0 + 7)  # 3+3+LLAMADA
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)

    def test_c1078_clausula3_no_hay_reentrada(self):
        g, aliado, espada, llamada = self._escenario_espada(oro=2)
        g.aplicar(activaciones_dracula(g, espada, P0)[0])
        resolver(g, elegir=(aliado.uid,))
        self.assertEqual(len(eventos(g, "habilidad_arma1_repetida")), 1)
        self.assertEqual(
            len(eventos(g, "habilidad_arma1_resuelta_dispara")), 1)
        self.assertEqual(g.elecciones, [])


if __name__ == "__main__":
    unittest.main()
