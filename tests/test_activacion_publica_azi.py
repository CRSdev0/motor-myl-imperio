import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from myl.agentes import perfil_activaciones_laboratorio as M
from myl.engine.actions import Action, ActionType
from myl.engine.cards import Zone


class TestAziActivacion(unittest.TestCase):
    def setUp(self):
        self.c=NS(uid=21,def_id=1,zona=Zone.LINEA_DEFENSA,jugador_de_juego=0)
        self.p=NS(uid=42,zona=Zone.MANO)
        self.cost={"tipo":"accion","accion":"descartar","n":1}
        self.g=NS(elecciones=[],_buscar_instancia={21:self.c,42:self.p}.get,
                  _activadas_de=lambda c:[{"clave":M._AZI,"coste":self.cost}],
                  quien_decide=lambda:0,
                  state=NS(turno_de=0,tp=NS(name="VIGILIA_LIBRE"),
                           jugadores=[NS(mano=[self.p]),NS(mano=[])]))
        self.v=NS(por_uid={21:"publica",42:"propia"})

    def ficha(self,uids=(42,)):
        with patch.object(M,"impresion",return_value=("ayd_vigilantes","152")):
            return M.ficha_activacion_publica(self.g,0,
                Action(ActionType.ACTIVAR_HABILIDAD,uid=21,uids=uids),self.v)

    def test_propia_visible(self):
        self.assertEqual(self.ficha(), {"tipo":"activar_habilidad",
                         "carta":"publica","modo":"convertir_en_oro_descartando",
                         "coste":"descartar_de_tu_mano","pago_cartas":["propia"]})

    def test_oculta_o_rival(self):
        self.v.por_uid.pop(42)
        self.assertIsNone(self.ficha())
        self.v.por_uid[42]="visible-de-otro"
        self.g.state.jugadores[0].mano.clear()
        self.g.state.jugadores[1].mano.append(self.p)
        self.assertIsNone(self.ficha())

    def test_otro_coste_o_pagos_indefinidos(self):
        self.assertIsNone(self.ficha(()))
        self.assertIsNone(self.ficha((42,42)))
        self.cost["accion"]="destruir"
        self.assertIsNone(self.ficha())
