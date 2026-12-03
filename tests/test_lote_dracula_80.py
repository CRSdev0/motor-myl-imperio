"""Lote 80 de la edicion Dracula: #1049 EL DEMETER.

Clausulas:
1. Al entrar, muestra del tope hasta un Aliado de coste 2 o menos y lo pone
   en la Mano.
2. Una vez por turno, elige un Aliado para que bloquee este turno si puede.
3. Si esta en tu Reserva, el ataque de tus Aliados no puede ser cancelado.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    poner_oro_dracula, relleno_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402

P0, P1 = 0, 1
DEMETER = 1049
ALIADO_2 = 1042
ALIADO_3 = 1005
ATACANTE = 1043


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


class ElDemeter1049(PlantillaDracula):
    def test_c1049_entrada_del_catalogo(self):
        e = self.assert_entrada(DEMETER, completo_carta=True)
        (etb,) = e["programa"]
        mostrar = etb["pasos"][0]["params"]
        self.assertEqual(mostrar["objetivo"], "castillo")
        self.assertEqual(mostrar["requisitos"],
                         [{"filtro": "aliado_coste_2_o_menos",
                           "destino": "mano"}])
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["programa"][0]["params"]["estado"],
                         "debe_bloquear")
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertEqual(cont["condiciones"],
                         [{"tipo": "en_zona", "zonas": ["reserva_oro"]}])
        self.assertEqual(cont["efectos"],
                         [{"tipo": "no_cancelar_ataque"}])

    def test_c1049_etb_muestra_hasta_aliado_de_coste_2(self):
        g = partida_dracula(1049001)
        demeter = colocar_dracula(g, P0, DEMETER, Zone.MANO)
        g.registrar_habilidades_de(demeter)
        caro = poner(g, P0, ALIADO_3, Zone.CASTILLO)
        valido = poner(g, P0, ALIADO_2, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 2)
        poner_oro_dracula(g, demeter)
        self.assertIs(demeter.zona, Zone.RESERVA_ORO)
        self.assertIs(valido.zona, Zone.MANO)
        self.assertIs(caro.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 3)

    def test_c1049_etb_sin_aliado_coste_2_no_sube_nada(self):
        g = partida_dracula(1049002)
        demeter = colocar_dracula(g, P0, DEMETER, Zone.MANO)
        g.registrar_habilidades_de(demeter)
        for _ in range(3):
            poner(g, P0, ALIADO_3, Zone.CASTILLO)
        poner_oro_dracula(g, demeter)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def _con_activada(self, seed):
        g = partida_dracula(seed)
        demeter = colocar_dracula(g, P0, DEMETER, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(demeter)
        return g, demeter

    def test_c1049_activada_marca_debe_bloquear(self):
        g, demeter = self._con_activada(1049003)
        aliado = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, demeter, 0, aliado.uid)
        self.assertTrue(estado_temporal(aliado, "debe_bloquear"))

    def test_c1049_bloqueo_forzado_si_hay_atacante_legal(self):
        g, demeter = self._con_activada(1049004)
        atacante = poner(g, P0, ATACANTE, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        g.state.turno_de = P0
        g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        activar_dracula(g, demeter, 0, bloqueador.uid)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        ofrecidas = [
            a for a in g.acciones_legales(P1) if a.tipo.name == "DECLARAR_BLOQUEO"]
        self.assertTrue(ofrecidas)
        self.assertTrue(all(
            any(bloq == bloqueador.uid for bloq, _atq in a.pares)
            for a in ofrecidas))
        with self.assertRaises(Exception):
            g._declarar_bloqueo([])
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
        self.assertEqual(g.bloqueos, {bloqueador.uid: atacante.uid})

    def test_c1049_sin_atacante_legal_no_obliga(self):
        g, demeter = self._con_activada(1049005)
        bloqueador = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, demeter, 0, bloqueador.uid)
        g.state.turno_de = P0
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        self.assertEqual(g.bloqueos, {})

    def test_c1049_continua_ataque_no_cancelable_en_reserva(self):
        g, demeter = self._con_activada(1049006)
        aliado = poner(g, P0, ATACANTE, Zone.LINEA_ATAQUE)
        self.assertTrue(C.no_cancelar_ataque(g, aliado))
        g.state.mover(demeter, Zone.ORO_PAGADO, razon="test")
        self.assertFalse(C.no_cancelar_ataque(g, aliado))

    def test_c1049_activada_una_vez_por_turno(self):
        g, demeter = self._con_activada(1049007)
        aliado = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        self.assertEqual(len(activaciones_dracula(g, demeter)), 1)
        activar_dracula(g, demeter, 0, aliado.uid)
        self.assertEqual(activaciones_dracula(g, demeter), [])


if __name__ == "__main__":
    unittest.main()
