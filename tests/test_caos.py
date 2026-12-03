"""F4 oleada 3 / D.COSTE + D.CONVERTIR: #074 Caos.

Un test por cláusula:

* entrada del catálogo (coste propio, activada e habilidad concedida);
* reduce su coste en un Oro por cada Oro que controles más que tu oponente;
* la reducción tiene un mínimo de 1 (nunca baja de 1 ni sube el coste);
* una vez en tu turno, un Oro gana la habilidad concedida;
* «Cuando lo pagues»: ese Oro se convierte en un Aliado de Fuerza 3;
* «Cuando haga daño»: vuelve a ser un Oro y queda en tu Oro Pagado.

Interpretación de IA (EDE), no ruling oficial. AMB-113.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, definicion_libre,
    eventos, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import modcoste  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
CAOS = 74


def montar(seed):
    """Partida limpia con el turno de P0 y sin nada en las zonas."""
    g = partida(seed)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def oro_limpio(g, jugador=P0, zona=Zone.RESERVA_ORO):
    """Un Oro real del catálogo sin programa propio (fixture estable)."""
    d = definicion_libre(g, CardType.ORO)
    return colocar(g, jugador, d.numero, zona)


def aliado_de_coste_1(g):
    """Aliado real de coste 1 que no altera la escena al entrar."""
    d = definicion_libre(g, CardType.ALIADO, coste=1)
    return colocar(g, P0, d.numero, Zone.MANO)


def con_caos(g):
    caos = colocar(g, P0, CAOS, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(caos)
    return caos


def activar_caos(g, caos, elegir=None):
    acts = [a for a in g.acciones_legales(P0) if a.uid == caos.uid]
    assert acts, "Caos no ofrece su activada"
    g.aplicar(acts[0])
    if g.elecciones and elegir is not None:
        g.aplicar(Action.elegir_cartas(elegir))
    responder(g)
    return acts[0]


def resolver(g, limite=12):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


def pagar_un_oro_con(g, oro):
    """Paga 1 Oro jugando un Aliado de coste 1: la única Reserva es ``oro``."""
    aliado = aliado_de_coste_1(g)
    g.state.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(aliado.uid))
    resolver(g)
    return aliado


class Caos074(PlantillaCartas):
    # -- cláusula 0: entrada del catálogo -----------------------------
    def test_c074_entrada_del_catalogo(self):
        e = self.assert_entrada(CAOS, completo_carta=True)
        self.assertEqual(e["coste_propio"][0]["por_cada"]["contar"],
                         "oros_mas_que_rival")
        self.assertEqual(e["coste_propio"][0]["minimo"], 1)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["objetivos_declaracion"][0]["filtro"], "oro")
        self.assertEqual(act["objetivos_declaracion"][0]["de"], "propio")
        self.assertEqual(act["programa"][0]["v"], "convertir")
        self.assertEqual(act["programa"][0]["params"]["habilidad"],
                         "caos_oro_pagado")
        concedida = e["concedidas"]["caos_oro_pagado"]
        eventos_concedidos = [p["evento"] for p in concedida["programa"]]
        self.assertEqual(eventos_concedidos, ["pago_oro", "dano_combate"])

    # -- cláusula 1: reducción por diferencia de Oros -----------------
    def test_c074_reduce_su_coste_por_diferencia_de_oros(self):
        g = montar(7401)
        caos = colocar(g, P0, CAOS, Zone.MANO)
        self.assertEqual(g.coste_efectivo(caos), 3)     # 0 contra 0
        oro_limpio(g)
        self.assertEqual(g.coste_efectivo(caos), 2)     # 1 contra 0: -1
        oro_limpio(g)
        oro_limpio(g, P1)
        # 2 propios contra 1 rival = diferencia 1 -> 3 - 1 = 2
        self.assertEqual(g.coste_efectivo(caos), 2)
        self.assertEqual(modcoste.ajuste_propio(g, caos, P0).reduccion, 1)
        # Un segundo Oro de ventaja descuenta otro Oro.
        oro_limpio(g)
        self.assertEqual(g.coste_efectivo(caos), 1)
        self.assertEqual(modcoste.ajuste_propio(g, caos, P0).reduccion, 2)

    def test_c074_no_reduce_si_el_rival_tiene_igual_o_mas_oros(self):
        g = montar(7402)
        caos = colocar(g, P0, CAOS, Zone.MANO)
        oro_limpio(g)
        for _ in range(2):
            oro_limpio(g, P1)
        # 1 propio contra 2 rivales: la diferencia negativa no abarata nada.
        self.assertEqual(g.coste_efectivo(caos), 3)

    # -- cláusula 2: mínimo 1 -----------------------------------------
    def test_c074_reduccion_con_minimo_1(self):
        g = montar(7403)
        caos = colocar(g, P0, CAOS, Zone.MANO)
        for _ in range(5):
            oro_limpio(g)
        oro_limpio(g, P1)
        # 5 contra 1 = diferencia 4; el suelo deja el coste en 1, no en 0.
        self.assertEqual(g.coste_efectivo(caos), 1)
        # Y se paga de verdad con un solo Oro.
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(caos.uid))
        resolver(g)
        self.assertIs(caos.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    # -- cláusula 3: la activada concede la habilidad a un Oro -------
    def test_c074_activada_da_la_habilidad_a_un_oro(self):
        from myl.engine.cards import conversiones_con_habilidad

        g = montar(7404)
        caos = con_caos(g)
        oro = oro_limpio(g)
        activar_caos(g, caos, elegir=[oro.uid])
        concedidas = conversiones_con_habilidad(oro)
        self.assertEqual(len(concedidas), 1)
        self.assertEqual(concedidas[0].datos["concedida"]["texto"][:18],
                         "Cuando lo pagues, ")
        # Las dos disparadas quedan registradas sobre ESE Oro.
        claves = {(d.evento, d.clave) for d in g.registro.de(oro.uid)}
        self.assertIn(("pago_oro", "pago_oro:caos_oro_se_vuelve_aliado"),
                      claves)
        self.assertIn(("dano_combate",
                       "dano_combate:caos_aliado_se_vuelve_oro"), claves)
        # El Oro sigue siendo un Oro: ganar la habilidad no lo convierte.
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c074_la_activada_solo_alcanza_a_tus_oros(self):
        from myl.engine.cards import conversiones_con_habilidad

        g = montar(7405)
        caos = con_caos(g)
        suyo = oro_limpio(g, P1)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == caos.uid], [])
        # Con un Oro propio vuelve a ofrecerse; el del rival no es candidato,
        # asi que con una sola candidata el motor la captura sin eleccion.
        mio = oro_limpio(g)
        activar_caos(g, caos)
        self.assertTrue(conversiones_con_habilidad(mio))
        self.assertFalse(conversiones_con_habilidad(suyo))

    def test_c074_activada_una_vez_por_turno(self):
        g = montar(7406)
        caos = con_caos(g)
        oro = oro_limpio(g)
        segundo = oro_limpio(g)
        activar_caos(g, caos, elegir=[oro.uid])
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == caos.uid], [])
        # En el turno siguiente vuelve a ofrecerse.
        g.state.turno += 1
        self.assertTrue([a for a in g.acciones_legales(P0)
                         if a.uid == caos.uid])
        del segundo

    # -- cláusula 4: «Cuando lo pagues» ------------------------------
    def test_c074_cuando_lo_pagas_se_convierte_en_aliado_de_fuerza_3(self):
        g = montar(7407)
        caos = con_caos(g)
        oro = oro_limpio(g)
        activar_caos(g, caos, elegir=[oro.uid])
        pagar_un_oro_con(g, oro)
        self.assertTrue(eventos(g, "pago_oro_dispara"))
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ALIADO)
        self.assertIs(oro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(oro), 3)

    def test_c074_un_oro_sin_la_habilidad_no_se_convierte(self):
        g = montar(7408)
        con_caos(g)
        oro = oro_limpio(g)          # nunca recibió la habilidad
        pagar_un_oro_con(g, oro)
        self.assertEqual(eventos(g, "pago_oro_dispara"), [])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)

    # -- cláusula 5: «Cuando haga daño» ------------------------------
    def test_c074_cuando_hace_dano_vuelve_a_oro_y_va_al_oro_pagado(self):
        g = montar(7409)
        caos = con_caos(g)
        oro = oro_limpio(g)
        activar_caos(g, caos, elegir=[oro.uid])
        pagar_un_oro_con(g, oro)
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ALIADO)

        relleno(g, P1, Zone.CASTILLO, 10, permitir_conectadas=True)
        relleno(g, P0, Zone.CASTILLO, 10)
        oro.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([oro.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g)

        self.assertTrue(eventos(g, "dano_combate_dispara"))
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIn(oro, g.state.jugadores[P0].oro_pagado)

    def test_c074_sin_hacer_dano_sigue_siendo_aliado(self):
        g = montar(7410)
        caos = con_caos(g)
        oro = oro_limpio(g)
        activar_caos(g, caos, elegir=[oro.uid])
        pagar_un_oro_con(g, oro)
        relleno(g, P1, Zone.CASTILLO, 5, permitir_conectadas=True)
        relleno(g, P0, Zone.CASTILLO, 5)
        # Un daño suprimido del todo no dispara «cuando haga daño».
        g.state.suprimir_dano(P1, via="combate", hasta="fin_turno")
        oro.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([oro.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g)
        self.assertEqual(eventos(g, "dano_combate_dispara"), [])
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ALIADO)


if __name__ == "__main__":
    unittest.main()
