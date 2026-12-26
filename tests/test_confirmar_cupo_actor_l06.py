
import unittest
from tools.laboratorio_ia_doble import vista_para_actor, MAX_OPCIONES_ACTOR

def base(opciones, seleccionadas=None, sin_clave=False):
    o={"tipo":"decision","asiento":0,"alcance":"laboratorio_doble_superficie_parcial",
       "opciones":opciones,"vista":{"jugadores":[{"asiento":0,"mano_cantidad":0,
       "mano_publica":False,"castillo_cantidad":35,"mesa_y_zonas":[]}],
       "combate":{},"turno":1,"jugador_del_turno":0,"fase":"VIGILIA_LIBRE"}}
    if not sin_clave:
        o["eleccion"]={"seleccionadas":seleccionadas}
    return o

def op(i,cartas):
    return {"id":f"id{i}","tipo":"elegir_cartas","cartas":cartas}

class ConfirmarCupoActor(unittest.TestCase):
    def test_confirma_vacio_y_parcial_sin_agregar_ids(self):
        for elegidas in ([],["propia"]):
            with self.subTest(elegidas=elegidas):
                candidatos=[op(i,elegidas+[f"ref{i}"]) for i in range(30)]
                ficha=op(52,elegidas)
                opciones=[*candidatos,ficha]
                capturada=vista_para_actor(base(opciones,elegidas),21,"seleccion")["opciones"]
                self.assertEqual(len(capturada),MAX_OPCIONES_ACTOR)
                self.assertEqual(capturada.count(ficha),1)
                self.assertTrue(all(q in opciones for q in capturada))
    def test_no_presume_seleccion_ni_opcion_ausente(self):
        opciones=[op(i,[f"ref{i}"]) for i in range(30)]
        self.assertEqual(len(vista_para_actor(base(opciones,[]),21,"seleccion")["opciones"]),24)
        con_cerrar=[*opciones,op(52,[])]
        self.assertEqual(vista_para_actor(base(con_cerrar,sin_clave=True),21,"seleccion")["opciones"],opciones[:24])
    def test_deja_muestra_corta_igual(self):
        seleccion=[op(0,["ref0"]),op(1,[])]
        self.assertEqual(vista_para_actor(base(seleccion,[]),21,"seleccion")["opciones"],seleccion)
