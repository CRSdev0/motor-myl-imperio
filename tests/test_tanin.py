"""#121 Tanin: Exhumar, una sola copia y reducción de coste Botando cartas.

La reducción («Reduce su coste en un Oro por cada carta que Botes al jugarlo,
hasta un mínimo de 1») es una decisión del Paso B1: se eligen 0..N cartas del
tope del Castillo y se paga como coste de Botar antes de declarar la carta.
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, eventos, partida,
    relleno,
)


def _partida(seed, oro=0, cartas_castillo=5, zona=Zone.MANO):
    g = partida(seed)
    p0 = g.st.jugadores[0]
    p0.castillo.clear()
    p0.mano.clear()
    p0.cementerio.clear()
    p0.destierro.clear()
    p0.reserva_oro.clear()
    p0.oro_pagado.clear()
    for _ in range(cartas_castillo):
        relleno(g, 0, Zone.CASTILLO, 1, tipo=CardType.ORO)
    t = colocar(g, 0, 121, zona)
    for _ in range(oro):
        g.st.oro_de_prueba(0)
    g.st.turno_de = g.st.activo = 0
    g.st.tp = TP.VIGILIA_LIBRE
    return g, t


def _jugar(g, t, opcion, *, via_exhumar=False):
    g.aplicar(Action.jugar(t.uid, via_exhumar=via_exhumar))
    e = g.elecciones[0] if g.elecciones else None
    assert e is not None and e.clave.startswith("jugar_botar:"), e
    assert opcion in e.opciones, (opcion, e.opciones)
    g.aplicar(Action.elegir_opcion(opcion))


def _cerrar_etb(g):
    """Cierra el ``repartir`` del ETB sin mover cartas."""
    for _ in range(8):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(()))


class Tanin121(PlantillaCartas):
    def test_c121_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(121, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        self.assertEqual(e["reduccion_por_botar"], {"minimo": 1})

    def test_c121_exhumar_desde_cementerio_pagando_su_coste(self):
        g, t = _partida(301, oro=3, zona=Zone.CEMENTERIO)
        self.assertIn(Action.jugar(t.uid, via_exhumar=True),
                      g.acciones_legales(0))
        _jugar(g, t, "0", via_exhumar=True)
        self.assertIs(t.zona, Zone.LINEA_DEFENSA)
        coste = eventos(g, "carta_jugada")[-1].datos["coste"]
        self.assertEqual(coste, 3)
        _cerrar_etb(g)

    def test_c121_reduce_dos_botando_dos(self):
        g, t = _partida(302, oro=1, cartas_castillo=4)
        p0 = g.st.jugadores[0]
        antes = {c.uid for c in p0.castillo}
        self.assertIn(Action.jugar(t.uid), g.acciones_legales(0))
        _jugar(g, t, "2")
        self.assertIs(t.zona, Zone.LINEA_DEFENSA)
        boted = antes - {c.uid for c in p0.castillo}
        self.assertEqual(len(boted), 2)
        self.assertEqual({c.uid for c in p0.cementerio}, boted)
        self.assertEqual(eventos(g, "carta_jugada")[-1].datos["coste"], 1)
        self.assertEqual(len(p0.reserva_oro), 0)
        self.assertEqual(len(p0.oro_pagado), 1)
        _cerrar_etb(g)

    def test_c121_no_baja_del_minimo_1(self):
        g, t = _partida(303, oro=3, cartas_castillo=5)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual(e.clave, e.clave)
        self.assertTrue(e.clave.startswith("jugar_botar:"))
        # Con coste 3 y mínimo 1, el máximo descontable es 2: no existe «3».
        self.assertEqual(e.opciones, ("0", "1", "2"))
        g.aplicar(Action.elegir_opcion("2"))
        self.assertEqual(eventos(g, "carta_jugada")[-1].datos["coste"], 1)
        self.assertEqual(len(g.st.jugadores[0].oro_pagado), 1)
        _cerrar_etb(g)

    def test_c121_sin_botar_paga_el_coste_completo(self):
        g, t = _partida(304, oro=3, cartas_castillo=4)
        p0 = g.st.jugadores[0]
        antes = tuple(c.uid for c in p0.castillo)
        _jugar(g, t, "0")
        self.assertEqual(eventos(g, "carta_jugada")[-1].datos["coste"], 3)
        self.assertEqual(tuple(c.uid for c in p0.castillo), antes)
        self.assertEqual(p0.cementerio, [])
        _cerrar_etb(g)

    def test_c121_sin_cartas_para_botar_no_se_ofrece_con_oro_insuficiente(self):
        g, t = _partida(305, oro=1, cartas_castillo=0)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(0))
        self.assertEqual(Action.jugar(t.uid) in g.acciones_legales(0), False)

    def test_c121_limite_de_copias(self):
        g = partida(306)
        p0 = g.st.jugadores[0]
        colocar(g, 0, 121, Zone.LINEA_DEFENSA)
        otra = colocar(g, 0, 121, Zone.MANO)
        for _ in range(3):
            g.st.oro_de_prueba(0)
        g.st.turno_de = g.st.activo = 0
        g.st.tp = TP.VIGILIA_LIBRE
        self.assertNotIn(Action.jugar(otra.uid), g.acciones_legales(0))

    def test_c121_botar_no_consume_la_carta_que_se_juega_desde_el_castillo(self):
        # Regresión (auditoría 4b7af04, semilla 227): Tanin se juega desde el
        # Castillo con un permiso temporal y su propio coste de Botar lo
        # consume (está en el tope); después la jugada se rechaza porque ya no
        # está en el Castillo. La carta que se juega está protegida (D27) y el
        # coste debe Botar las siguientes cartas legales.
        g, t = _partida(307, oro=3, cartas_castillo=4,
                        zona=Zone.CASTILLO)
        p0 = g.st.jugadores[0]
        p0.castillo.remove(t)
        p0.castillo.appendleft(t)          # Tanin en el tope del Castillo
        t.identidad_copia = t.uid
        g.state.permisos_jugar_castillo.append({
            "jugador": 0, "uid": t.uid, "turno": g.state.turno,
            "owner": t.owner, "identidad": t.identidad_copia,
            "coste_min": 0,
        })
        self.assertIn(Action.jugar(t.uid, via_castillo=True),
                      g.acciones_legales(0))
        g.aplicar(Action.jugar(t.uid, via_castillo=True))
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("jugar_botar:"))
        self.assertEqual(e.opciones, ("0", "1", "2"))
        g.aplicar(Action.elegir_opcion("2"))
        self.assertIs(t.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn(t.uid, {c.uid for c in p0.cementerio})
        self.assertFalse(eventos(g, "jugada_no_realizada"))
        self.assertEqual(eventos(g, "carta_jugada")[-1].datos["coste"], 1)
        _cerrar_etb(g)


if __name__ == "__main__":
    unittest.main()
