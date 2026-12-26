import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from myl.agentes import perfil_activaciones_laboratorio as M
from myl.engine.actions import Action
from myl.engine.cards import Zone


class TestSerpienteActivacion(unittest.TestCase):
    def setUp(self):
        self.c=NS(uid=21,def_id=1,zona=Zone.LINEA_DEFENSA,jugador_de_juego=0)
        self.d={"clave":M._SERPIENTE,
                "coste":{"tipo":"accion","accion":"destruir","fuente":True}}
        self.g=NS(elecciones=[],_buscar_instancia={21:self.c}.get,
                  _activadas_de=lambda c:[self.d],
                  quien_decide=lambda:0,
                  state=NS(turno_de=0,tp=NS(name="VIGILIA_LIBRE")))
        self.v=NS(por_uid={21:"mesa"})

    def ficha(self,uids=()):
        with patch.object(M,"impresion",return_value=("onyria","3087")):
            return M.ficha_activacion_publica(
                self.g,0,Action.habilidad(21,seleccion=uids),self.v)

    def test_fuente_visible_y_coste_explicito(self):
        f=self.ficha()
        self.assertEqual(f["modo"],"destruir_serpiente_para_oro_restringido")
        self.assertEqual(f["coste"],"destruir_esta_carta")
        self.assertIn("solo para jugar un Aliado de coste 3",f["descripcion"])
        self.assertNotIn("pago_cartas",f)

    def test_fuente_ajena_u_oculta(self):
        self.c.jugador_de_juego=1
        self.assertIsNone(self.ficha())
        self.c.jugador_de_juego=0
        self.v.por_uid.clear()
        self.assertIsNone(self.ficha())

    def test_rechaza_otro_pago_o_declaracion(self):
        self.assertIsNone(self.ficha((21,)))
        self.d["coste"]["fuente"]=False
        self.assertIsNone(self.ficha())
