"""Dracu 1190: buscar no equivale a elegir cualquier carta."""
import unittest
from myl.engine import Action, ActionType as A, GameError, Zone as Z
from tests.plantilla_dracula import partida_dracula,colocar_dracula,jugar_dracula

def avanzar_respuestas(g):
    for _ in range(12):
        if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":
            return
        g.aplicar(next(a for a in g.acciones_legales() if a.tipo is A.NO_RESPONDER))
    raise AssertionError("Cadena de respuestas inesperada")

def tomar_modo(g,modo):
    a=next(a for a in g.acciones_legales() if a.tipo is A.ELEGIR_OPCION and a.eleccion==modo)
    g.aplicar(a)
    avanzar_respuestas(g)

class TestDracuFiltro(unittest.TestCase):
    def _caso(self,modo,zona,clave):
        g=partida_dracula(119011)
        g.modo_ventana_respuesta="siempre"
        g.state.oro_de_prueba(0)
        ids=(1190,1149,1155,1129,1082,1211,1164)
        carpetas={z:{n:colocar_dracula(g,0,n,z) for n in ids}
                   for z in (Z.CASTILLO,Z.CEMENTERIO)}
        oro2={z:colocar_dracula(g,0,1129,z) for z in carpetas}
        fuente=colocar_dracula(g,0,1190,Z.MANO)
        jugar_dracula(g,fuente)
        avanzar_respuestas(g)
        tomar_modo(g,modo)
        tomar_modo(g,clave)
        seleccion=g.elecciones[0]
        cartas=carpetas[zona]
        buenos=tuple(cartas[n] for n in (1149,1155)) if modo=="aliado" else (cartas[1129],oro2[zona])
        rivales_tipo=[cartas[n] for n in ((1190,1129,1082,1211,1164) if modo=="aliado" else (1190,1149,1155,1082,1211,1164))]
        uids={c.uid for c in buenos}
        self.assertEqual(set(seleccion.candidatos),uids)
        self.assertEqual({a.uids[0] for a in g.acciones_legales() if a.tipo is A.ELEGIR_CARTAS and a.uids},uids)
        con_tipo_errado=cartas[1129 if modo=="aliado" else 1149]
        p=g.state.jugadores[0]
        antes=tuple((z,tuple(c.uid for c in p.zona(z))) for z in Z)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas([con_tipo_errado.uid]))
        self.assertEqual(tuple((z,tuple(c.uid for c in p.zona(z))) for z in Z),antes)
        self.assertIs(g.elecciones[0],seleccion)
        g.aplicar(next(a for a in g.acciones_legales() if a.tipo is A.ELEGIR_CARTAS and a.uids==(buenos[0].uid,)))
        avanzar_respuestas(g)
        if buenos[0].zona is not Z.MANO:
            cerrar=next((a for a in g.acciones_legales() if a.tipo is A.ELEGIR_CARTAS
                         and a.uids==(buenos[0].uid,)),None)
            if cerrar:
                g.aplicar(cerrar);avanzar_respuestas(g)
        self.assertIs(buenos[0].zona,Z.MANO)
        self.assertTrue(all(c.zona is zona for c in rivales_tipo))
    def test_aliado_castillo(self):self._caso("aliado",Z.CASTILLO,"castillo_propio")
    def test_aliado_cementerio(self):self._caso("aliado",Z.CEMENTERIO,"cementerio_propio")
    def test_oro_castillo(self):self._caso("oro",Z.CASTILLO,"castillo_propio")
    def test_oro_cementerio(self):self._caso("oro",Z.CEMENTERIO,"cementerio_propio")
