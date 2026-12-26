import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from myl.agentes import perfil_modos_laboratorio as M
from myl.engine.actions import Action
from myl.engine.cards import Zone


class TestModoDracu(unittest.TestCase):
    def setUp(self):
        self.c = NS(uid=24, zona=Zone.LINEA_DEFENSA, jugador_de_juego=0)
        self.v = NS(por_uid={24:"ref-publica"})
        self.e = NS(jugador=0, candidatos=(), jugador_programa=0, privada=False, tipo=NS(value="opcion"), parametro="elige",
                    clave="dracu_tipo", opciones=("aliado","oro"),
                    paso_pendiente={"op":"elegir_entre","clave":"dracu_tipo"},
                    contexto_paso_pendiente={"fuente":self.c})
        self.g = NS(elecciones=[self.e], _buscar_instancia=lambda uid:self.c)

    def ficha(self, opcion, j=0):
        with patch.object(M, "impresion", return_value=("dracula","1190")):
            return M.modo_publico(self.g,j,Action.elegir_opcion(opcion),self.v)

    def test_tipo_y_actor(self):
        self.assertEqual(self.ficha("aliado")["modo"],"buscar_otro_aliado")
        self.assertEqual(self.ficha("oro")["modo"],"buscar_oro")
        self.assertIsNone(self.ficha("aliado",j=1))
        self.assertIsNone(self.ficha("inventado"))

    def test_origen_solo_emite_etiqueta_y_referencia_publica(self):
        self.e.parametro="origen"
        self.e.clave="buscar_origen:0"
        self.e.opciones=("castillo_propio","cementerio_propio")
        self.e.paso_pendiente={"v":"buscar","params":{
            "n":1,"destino":"mano","fuente":self.c,"privado":"NO-PROYECTAR"}}
        self.assertEqual(self.ficha("castillo_propio"), {
            "tipo":"elegir_modo","modo":"buscar_en_castillo_propio",
            "descripcion":"Buscar en tu Castillo","carta":"ref-publica"})
        self.assertEqual(self.ficha("cementerio_propio")["modo"],
                         "buscar_en_cementerio_propio")

    def test_fuente_oculta_o_contexto_ausente_cierra(self):
        self.c.zona=Zone.MANO
        self.assertIsNone(self.ficha("oro"))
        self.c.zona=Zone.LINEA_DEFENSA
        self.e.contexto_paso_pendiente={}
        self.assertIsNone(self.ficha("oro"))
