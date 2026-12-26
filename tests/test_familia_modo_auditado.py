import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from tools.laboratorio_ia_doble import _familia, _FAMILIAS
from myl.engine.cards import Zone


class TestFamiliaModoAuditado(unittest.TestCase):
    def setUp(self):
        self.c=NS(uid=24,zona=Zone.LINEA_APOYO,jugador_de_juego=0)
        self.e=NS(jugador=0,jugador_programa=0,privada=False,
                  tipo=NS(value="cartas"),parametro="objetivo",
                  clave="habilidad_objetivo:0:etb:altar_juramento_gana_o_pierde:aliados",
                  contexto_paso_pendiente={"fuente":self.c})
        self.g=NS(elecciones=[self.e],pendientes_mul=[],quien_decide=lambda:0,
                  _buscar_instancia=lambda uid:self.c)
        self.o={"alcance":"laboratorio_doble_superficie_parcial",
                "opciones":[{"tipo":"elegir_cartas"}]}

    def test_objetivo_publico_y_fuente_ajena(self):
        with patch("myl.agentes.perfil_modos_laboratorio.impresion",
                   return_value=("ayd_vigilantes","173")):
            self.assertEqual(_familia(self.g,self.o),"modo_auditado")
            self.e.contexto_paso_pendiente={}
            self.assertEqual(_familia(self.g,self.o),"seleccion")

    def test_tarjeta_proyectada_modo_y_capacidad(self):
        self.e.tipo.value="opcion"
        self.e.clave="dracu_tipo"
        self.e.parametro="elige"
        self.o["opciones"]=[{"tipo":"elegir_modo","modo":"buscar_oro"}]
        self.assertEqual(_familia(self.g,self.o),"modo_auditado")
        self.assertEqual(_FAMILIAS["modo_auditado"],4)
        self.assertEqual(_FAMILIAS["seleccion"],4)
        self.e.clave="modo_ajeno"
        self.assertEqual(_familia(self.g,self.o),"seleccion")
