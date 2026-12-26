"""Ahu #2222 vs Abadía #1048, desde la jugada y el menú real."""
import unittest
from myl.engine import Action, ActionType as A, TP, Zone as Z
from tests.plantilla_libertadores import colocar_libertadores as lt
from tests.plantilla_dracula import colocar_dracula as dr

def respuestas(g):
    for _ in range(12):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(next(a for a in g.acciones_legales() if a.tipo is A.NO_RESPONDER))
    raise AssertionError("cadenamiento inesperado")

def accion(g, tipo, **campos):
    return next(a for a in g.acciones_legales()
                if a.tipo is tipo and all(getattr(a,k)==v for k,v in campos.items()))

def escena():
    from tests.test_lote_libertadores_79 import LoteLibertadores79 as Fixture
    g=Fixture()._mixta()
    g.modo_ventana_respuesta="siempre"
    g.state.tp=TP.VIGILIA_LIBRE
    g.state.oro_de_prueba(0)
    ahu=lt(g,0,2222,Z.MANO)
    ab=dr(g,1,1048,Z.LINEA_APOYO)
    otra=lt(g,1,2022,Z.LINEA_DEFENSA)
    lt(g,0,2022,Z.LINEA_DEFENSA)
    g.aplicar(accion(g,A.JUGAR_CARTA,uid=ahu.uid))
    respuestas(g)
    assert g.elecciones[0].clave=="habilidad_modo:0:etb:ahu_tongariki_baraja_o_roba"
    assert g.db.get(ahu.def_id).coste_oro==1 and g.coste_en_juego(ahu)==1
    return g,ahu,ab,otra

def modo(g,clave):
    g.aplicar(accion(g,A.ELEGIR_OPCION,eleccion=clave))
    respuestas(g)

def carta(g,c):
    g.aplicar(accion(g,A.ELEGIR_CARTAS,uids=(c.uid,)))
    respuestas(g)

class TestAhuAbadia(unittest.TestCase):
    def test_no_baraja_protegida_aunque_la_seleccione(self):
        g,ahu,ab,otra=escena()
        b=tuple(c.uid for c in g.state.jugadores[1].castillo)
        n=len(g.log.events)
        modo(g,"barajar")
        carta(g,ab)
        self.assertIs(ab.zona,Z.LINEA_APOYO)
        self.assertIs(otra.zona,Z.LINEA_DEFENSA)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[1].castillo),b)
        self.assertFalse(any(x.tipo=="salida_dispara" and x.datos.get("carta")==ab.uid
                             for x in g.log.events[n:]))

    def test_baraja_otro_objetivo_real_y_no_roba(self):
        g,ahu,ab,otra=escena()
        antes=len(g.state.jugadores[0].mano)
        modo(g,"barajar")
        carta(g,otra)
        self.assertIs(otra.zona,Z.CASTILLO)
        self.assertIs(ab.zona,Z.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[0].mano),antes)

    def test_roba_dos_sin_barajar(self):
        g,ahu,ab,otra=escena()
        p=g.state.jugadores[0]
        antes=len(p.mano)
        n=len(g.log.events)
        modo(g,"robar")
        self.assertEqual(len(p.mano),antes+2)
        self.assertIs(ab.zona,Z.LINEA_APOYO)
        self.assertIs(otra.zona,Z.LINEA_DEFENSA)
        self.assertEqual([e.datos.get("n") for e in g.log.events[n:]
                         if e.tipo=="robar" and e.jugador==0],[2])
