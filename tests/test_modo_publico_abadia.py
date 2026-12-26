import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from myl.agentes import perfil_modos_laboratorio as M
from myl.agentes.perfil_elecciones_laboratorio import _DESTINOS
from myl.engine.actions import Action
from myl.engine.cards import Zone


class TestAbadiaModo(unittest.TestCase):
    def setUp(self):
        self.c=NS(uid=17,zona=Zone.LINEA_APOYO,jugador_de_juego=1)
        self.v=NS(por_uid={17:"publica"})
        self.e=NS(jugador=1,jugador_programa=1,privada=False,tipo=NS(value="opcion"),parametro="elige",
                  clave=M._CLAVE_ABADIA,opciones=("barajar","desterrar"),
                  paso_pendiente={"op":"elegir_entre","clave":M._CLAVE_ABADIA},
                  contexto_paso_pendiente={"fuente_uid":17,"clave_disparador":"etb:abadia_carfax_roba_y_baraja","privado":"no-proyectar"})
        self.g=NS(elecciones=[self.e],quien_decide=lambda:1,
                  _buscar_instancia={17:self.c}.get)

    def ficha(self,op,j=1):
        with patch.object(M,"impresion",return_value=("dracula","1048")):
            return M.modo_publico(self.g,j,Action.elegir_opcion(op),self.v)

    def test_modos_y_familia(self):
        fs=[self.ficha(op) for op in ("barajar","desterrar")]
        self.assertEqual([x["modo"] for x in fs],
                         ["barajar_carta_de_tu_mano","desterrar_carta_de_tu_mano"])
        self.assertTrue(all(set(x)=={"tipo","modo","descripcion","carta"} for x in fs))
        self.assertTrue(M.familia_modo_auditado(self.g,{"opciones":fs}))

    def test_actores_fuera_de_mesa_y_opcion_no_ofrecida(self):
        self.assertIsNone(self.ficha("barajar",j=0))
        self.e.opciones=("barajar",)
        self.assertIsNone(self.ficha("desterrar"))
        self.e.contexto_paso_pendiente["clave_disparador"]="salida:abadia_carfax_roba_y_baraja"
        self.assertIsNone(self.ficha("barajar"))
        self.e.contexto_paso_pendiente["clave_disparador"]="etb:abadia_carfax_roba_y_baraja"
        self.c.zona=Zone.CEMENTERIO
        self.assertIsNone(self.ficha("barajar"))

    def test_alias_reserva(self):
        self.assertEqual(_DESTINOS["reserva"],_DESTINOS["reserva_oro"])
        self.assertEqual(_DESTINOS["reserva"],"Reserva de Oro")
