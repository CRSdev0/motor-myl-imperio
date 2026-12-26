"""Regresión legal de Talismán desterrado al declararse y vigencia de Quicaví."""
import unittest
from plantilla_libertadores import (partida_libertadores as partida,
    colocar_libertadores as poner, responder_libertadores as cerrar,
    jugar_libertadores as jugar, activaciones_libertadores as activaciones)
from myl.engine import Action, Zone
from myl.engine.timing import TP
from myl.engine.elecciones import TipoEleccion


class DeclaracionLibertadores(unittest.TestCase):
    def prueba(self, numero, anular):
        g = partida(17)
        for j in (0,1):
            for _ in range(10):
                poner(g,j,2001,Zone.CASTILLO)
        carta=poner(g,0,numero,Zone.MANO)
        dragon=poner(g,1,2246,Zone.MANO)
        for _ in range(7):
            poner(g,1,2001,Zone.MANO)
        cementerio=poner(g,0,2001,Zone.CEMENTERIO)
        jugar(g,carta)
        if numero == 2011 and g.elecciones[0].tipo is TipoEleccion.OPCION:
            # Con un solo modo legal, el motor puede seleccionarlo directamente.
            g.aplicar(Action.elegir_opcion("buscar"))
        self.assertEqual(g.elecciones[0].tipo, TipoEleccion.RESPUESTA)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertTrue(carta.jugandose)
        self.assertIs(g._marco_jugada(carta.uid).origen, Zone.MANO)
        if anular:
            respuesta=next(a for a in g.acciones_legales(1) if a.uid==dragon.uid)
            g.aplicar(respuesta)
            cerrar(g)
            self.assertTrue(any(e.tipo=="jugada_anulada" and e.datos.get("carta")==carta.uid
                                for e in g.state.log.events))
            self.assertEqual(len(g.state.jugadores[0].mano),0)
            self.assertIs(cementerio.zona,Zone.CEMENTERIO)
            if numero != 2011:
                self.assertEqual(g.state.jugadores[0].oro_virtual,1)
        else:
            # Buscar en zona privada admite no elegir. Escoge una ficha real
            # del Castillo para no convertir el control en búsqueda fallida.
            objetivo = (g.state.jugadores[0].castillo[0]
                        if numero == 2011 else cementerio)
            cerrar(g, elegir=[objetivo.uid])
            if numero == 2011:
                self.assertIs(objetivo.zona, Zone.MANO)
            self.assertEqual(len(g.state.jugadores[0].mano),2 if numero==2011 else 3)
            self.assertFalse(any(e.tipo=="jugada_anulada" and e.datos.get("carta")==carta.uid
                                for e in g.state.log.events))
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertFalse(carta.jugandose)
        self.assertEqual(sum(e.tipo=="mover" and e.datos.get("carta")==carta.uid
                             for e in g.state.log.events),1)

    def test_abrazo_y_tempilcahue_destierro_persistente(self):
        for numero in (2030,2177,2011):
            for anular in (False,True):
                with self.subTest(numero=numero,anular=anular):
                    self.prueba(numero,anular)

    def test_quicavi_dura_hasta_comienzo_del_turno_propio(self):
        g=partida(12)
        for j in (0,1):
            for _ in range(10):
                poner(g,j,2001,Zone.CASTILLO)
        quicavi=poner(g,0,2034,Zone.MANO)
        material=poner(g,0,2001,Zone.CEMENTERIO)
        jugar(g,quicavi)
        cerrar(g)
        g.aplicar(activaciones(g,quicavi)[0])
        cerrar(g,elegir=[material.uid])
        self.assertTrue(g.state.dano_suprimido(0,"combate"))
        self.assertFalse(g.state.dano_suprimido(0,"directo"))
        for activo, inmune in ((1,True),(0,False)):
            g.state.tp=TP.FIN_DE_TURNO
            g.auto_avanzar()
            cerrar(g)
            self.assertEqual(g.state.turno_de,activo)
            self.assertEqual(g.state.dano_suprimido(0,"combate"),inmune)


if __name__=="__main__":
    unittest.main()

