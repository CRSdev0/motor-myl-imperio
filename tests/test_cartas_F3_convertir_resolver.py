"""F3 etapa 7C (conversion al resolver): #289 Los Olvidados.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``):

* «Convierte una carta oponente de coste 2 o menos en un Totem con la habilidad
  “Al comienzo de tu Vigilia, tu oponente Roba una carta”» (conversion con
  habilidad concedida, CP-075).
* «Cuando se resuelva, conviertelo en un Totem sin habilidad y ponlo en tu Linea
  de Apoyo» (``destino_final: {"convertir": ...}``, CP-077).

#275 Aniquilar Titanes (misma formulacion) NO se conecta: su efecto es modal
(«Destruye ... o Baraja ...») y un Talisman aun no admite modos en la resolucion
(D.CTORTAL). #263 Serafurgia tampoco: «muevelo a tu Oro Pagado» cambia el
controlador de una carta oponente, y su efecto es condicional («Si lo haces»).
El mecanismo de #275 se prueba con fixture en ``test_convertir_al_resolver.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, eventos, relleno,
)
from test_cartas_F3_agrupar_exhumar import (  # noqa: E402
    a_fase_final, montar_turno, poner_aliado, responder,
)
from test_cartas_F3_convertir import jugar_con_oro_virtual, sin_habilidad  # noqa: E402

from myl.engine.cards import conversiones_con_habilidad  # noqa: E402


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def aparece_una_vez(g, inst):
    return sum(1 for j in g.state.jugadores for z in Zone
               if inst in j.zona(z)) == 1


class LosOlvidados289(PlantillaCartas):
    def _montar(self, seed):
        g = montar_turno(seed)
        olv = colocar(g, 0, 289, Zone.MANO)
        return g, olv

    def _jugar(self, g, olv, objetivo):
        jugar_con_oro_virtual(g, olv)
        if g.elecciones:      # con un solo candidato el motor lo toma solo
            self.assertEqual(g.elecciones[0].jugador, 0)
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        responder(g)

    def test_c289_entrada_del_catalogo(self):
        e = self.assert_entrada(289, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["destino_final"],
                         {"convertir": {"a": "totem", "sin_habilidad": True}})
        self.assertIn("olvidados", e["concedidas"])

    def test_c289_convierte_una_carta_oponente_de_coste_2_o_menos_en_totem(self):
        g, olv = self._montar(2890)
        rival = poner_aliado(g, 1, 2)
        self._jugar(g, olv, rival)
        self.assertIs(g.state.tipo_efectivo(rival), CardType.TOTEM)
        self.assertIs(rival.zona, Zone.LINEA_APOYO)
        self.assertEqual(rival.controller, 1)
        self.assertIs(DB.get(rival.def_id).tipo, CardType.ALIADO)   # CardDef intacto
        self.assertEqual(eventos(g, "etb_efecto"), [])
        self.assertTrue(cp(g, "CP-071"))

    def test_c289_solo_son_objetivo_cartas_oponentes_de_coste_2_o_menos(self):
        g, olv = self._montar(2891)
        valido = poner_aliado(g, 1, 2)
        barato = poner_aliado(g, 1, 1)
        caro = poner_aliado(g, 1, 3)
        propio = poner_aliado(g, 0, 1)
        oro = relleno(g, 1, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        jugar_con_oro_virtual(g, olv)
        candidatos = set(g.elecciones[0].candidatos)
        self.assertEqual(candidatos, {valido.uid, barato.uid})
        self.assertNotIn(caro.uid, candidatos)
        self.assertNotIn(propio.uid, candidatos)
        self.assertNotIn(oro.uid, candidatos)

    def test_c289_la_carta_convertida_gana_la_habilidad_de_comienzo_de_vigilia(self):
        g, olv = self._montar(2892)
        rival = poner_aliado(g, 1, 2)
        self._jugar(g, olv, rival)
        self.assertEqual(len(conversiones_con_habilidad(rival)), 1)
        self.assertEqual(
            [d.evento for d in g.registro.de(rival.uid)], ["comienzo_vigilia"])
        self.assertEqual(eventos(g, "habilidad_concedida")[0].datos["carta"],
                         rival.uid)
        self.assertTrue(cp(g, "CP-075"))

    def test_c289_al_comienzo_de_la_vigilia_su_controlador_hace_robar_a_su_oponente(self):
        g, olv = self._montar(2893)
        rival = poner_aliado(g, 1, 2)
        self._jugar(g, olv, rival)
        a_fase_final(g)               # termina J0; empieza la Vigilia de J1
        responder(g)
        robos_extra = [e for e in eventos(g, "robar")
                       if e.jugador == 0 and e.datos.get("tp") != "ROBAR_Y_LIMITE"]
        self.assertEqual(len(robos_extra), 1)
        self.assertEqual(g.state.turno_de, 1)

    def test_c289_al_resolverse_se_convierte_en_totem_sin_habilidad_en_mi_linea_de_apoyo(self):
        g, olv = self._montar(2894)
        rival = poner_aliado(g, 1, 2)
        self._jugar(g, olv, rival)
        self.assertIs(olv.zona, Zone.LINEA_APOYO)
        self.assertEqual(olv.controller, 0)
        self.assertIs(g.state.tipo_efectivo(olv), CardType.TOTEM)
        self.assertTrue(sin_habilidad(g, olv))
        self.assertFalse(olv.jugandose)
        self.assertTrue(aparece_una_vez(g, olv))
        self.assertNotIn(olv, g.state.jugadores[0].cementerio)
        self.assertEqual(len(cp(g, "CP-077")), 1)

    def test_c289_sin_duplicar_entradas_pagos_ni_disparadas(self):
        g, olv = self._montar(2895)
        rival = poner_aliado(g, 1, 2)
        self._jugar(g, olv, rival)
        self.assertEqual(len(eventos(g, "carta_jugada")), 1)
        self.assertEqual(len(eventos(g, "talisman_resolucion_finalizada")), 1)
        self.assertEqual(len(eventos(g, "convertir")), 2)   # el objetivo y ella misma
        self.assertEqual(eventos(g, "etb_efecto"), [])
        self.assertEqual(g.state.jugadores[0].jugadas_este_turno, 1)
        self.assertEqual(g.registro.de(olv.uid), [])        # sin habilidad: nada registrado

    def test_c289_el_totem_resultante_no_tiene_la_habilidad_concedida(self):
        g, olv = self._montar(2896)
        rival = poner_aliado(g, 1, 2)
        self._jugar(g, olv, rival)
        self.assertEqual(conversiones_con_habilidad(olv), [])
        self.assertEqual(len(conversiones_con_habilidad(rival)), 1)

    def test_c289_anulada_no_se_resuelve_ni_se_convierte(self):
        from tests import test_anular as A

        g = A.preparar(2897, 0, "siempre")
        olv = colocar(g, 0, 289, Zone.MANO)
        rival = poner_aliado(g, 1, 2)
        g.state.generar_oro_virtual(0, DB.get(olv.def_id).coste_oro or 0)
        anulador = A.anulador(g, 1)
        g.aplicar(Action.jugar(olv.uid))
        if g.elecciones and g.elecciones[0].tipo.value != "respuesta":
            g.aplicar(Action.elegir_cartas((rival.uid,)))
        g.aplicar(Action.jugar(anulador.uid))
        A.pasar_ventanas(g)
        self.assertIs(olv.zona, Zone.CEMENTERIO)
        self.assertIs(g.state.tipo_efectivo(olv), CardType.TALISMAN)
        self.assertIs(g.state.tipo_efectivo(rival), CardType.ALIADO)
        self.assertEqual(cp(g, "CP-077"), [])
        self.assertFalse(olv.jugandose)


if __name__ == "__main__":
    unittest.main()
