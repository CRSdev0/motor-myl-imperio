"""Accion de Oro `jugar_o_activar` (#1042): nucleo de credito virtual.

Cubre:
- normalizacion y serializacion de la accion;
- `compatible` por accion (jugar/activar) y por tipo;
- planificacion: un credito `jugar_carta` NO paga activaciones; uno
  `jugar_o_activar` paga ambas; uno libre paga siempre.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine.oro_virtual import (  # noqa: E402
    CreditoOroVirtual, normalizar_restriccion_oro,
    planificar_consumo_oro_virtual, serializar_restriccion_oro,
)

DURACION = "fin_turno"


def credito(restriccion, cantidad=1, identificador=1):
    return CreditoOroVirtual(
        identificador=identificador, cantidad=cantidad,
        restriccion=restriccion, duracion=DURACION,
        turno_generacion=1, jugador_generacion=0,
    )


class AccionOroJugarOActivar(unittest.TestCase):
    def test_normaliza_y_serializa_jugar_o_activar(self):
        r = normalizar_restriccion_oro(restriccion={
            "accion": "jugar_o_activar", "tipos": ["Aliados"]})
        self.assertEqual(r.accion, "jugar_o_activar")
        self.assertEqual(r.tipos, ("Aliados",))
        self.assertEqual(
            serializar_restriccion_oro(r),
            {"accion": "jugar_o_activar", "tipos": ["Aliados"]})

    def test_compatible_por_accion_y_tipo(self):
        r = normalizar_restriccion_oro(restriccion={
            "accion": "jugar_o_activar", "tipos": ["Aliados"]})
        self.assertTrue(r.compatible("Aliados", accion="jugar_carta"))
        self.assertTrue(r.compatible("Aliados", accion="activar"))
        self.assertFalse(r.compatible("Armas", accion="activar"))
        self.assertFalse(r.compatible("Aliados", accion="otra"))

    def test_credito_jugar_carta_no_paga_activacion(self):
        r = normalizar_restriccion_oro(restriccion={
            "accion": "jugar_carta", "tipos": ["Aliados"]})
        plan = planificar_consumo_oro_virtual(
            [credito(r)], 1, tipo_carta="Aliados", accion="activar")
        self.assertEqual(plan.disponible, 0)
        plan_play = planificar_consumo_oro_virtual(
            [credito(r)], 1, tipo_carta="Aliados", accion="jugar_carta")
        self.assertEqual(plan_play.disponible, 1)

    def test_credito_jugar_o_activar_paga_ambas(self):
        r = normalizar_restriccion_oro(restriccion={
            "accion": "jugar_o_activar", "tipos": ["Aliados", "Tótems"]})
        plan_play = planificar_consumo_oro_virtual(
            [credito(r)], 1, tipo_carta="Aliados", accion="jugar_carta")
        plan_act = planificar_consumo_oro_virtual(
            [credito(r)], 1, tipo_carta="Tótems", accion="activar")
        self.assertEqual(plan_play.disponible, 1)
        self.assertEqual(plan_act.disponible, 1)
        plan_arma = planificar_consumo_oro_virtual(
            [credito(r)], 1, tipo_carta="Armas", accion="activar")
        self.assertEqual(plan_arma.disponible, 0)

    def test_credito_libre_paga_ambas(self):
        r = normalizar_restriccion_oro("")
        for accion in ("jugar_carta", "activar"):
            plan = planificar_consumo_oro_virtual(
                [credito(r)], 1, tipo_carta="Armas", accion=accion)
            self.assertEqual(plan.disponible, 1, accion)

    def test_accion_desconocida_se_rechaza(self):
        with self.assertRaises(ValueError):
            normalizar_restriccion_oro(restriccion={
                "accion": "activar", "tipos": ["Aliados"]})


if __name__ == "__main__":
    unittest.main()
