import unittest
from types import SimpleNamespace as NS
from tools.laboratorio_ia_doble import (
    Action, _confirmar_parcial, _parcial, _rastrear_parcial,
)


class ConfirmarParcial(unittest.TestCase):
    def setUp(self):
        self.p = NS(jugador=0, tipo=NS(value="cartas"), minimo=0, n=3,
                    eleccion_uids=(), clave="misma")
        self.g = NS(elecciones=[self.p])
        self.pre = _parcial(self.g, 0)
        self.p.eleccion_uids = (7, 8)
        self.listo = Action.elegir_cartas((7, 8))
        self.ampliar = Action.elegir_cartas((7, 8, 9))

    def marca(self, origen="actor_real"):
        return _rastrear_parcial(self.g, 0, self.pre, origen, None)

    def test_confirma_sin_anadir(self):
        self.assertIs(_confirmar_parcial(self.g, 0, [self.ampliar, self.listo],
                                       self.marca()), self.listo)

    def test_forzada_no_atribuida(self):
        self.assertIsNone(_confirmar_parcial(self.g, 0, [self.listo],
                                            self.marca("forzada_motor")))

    def test_no_hereda_la_misma_clave(self):
        marca = self.marca()
        self.g.elecciones[0] = NS(**vars(self.p))
        self.assertIsNone(_confirmar_parcial(self.g, 0, [self.listo], marca))

    def test_sin_minimo_o_sin_oferta(self):
        marca = self.marca()
        self.assertIsNone(_confirmar_parcial(self.g, 0, [self.ampliar], marca))
        self.p.minimo = 3
        self.assertIsNone(_confirmar_parcial(self.g, 0, [self.listo], marca))
