"""FAQ Imperio 26-10-2026: Trono no combina un Oro puesto con uno generado."""
import unittest
from myl.engine import Action, ActionType as A, CardType, GameError, TP, Zone as Z
from myl.engine import continuas as C
from myl.engine.cards import CardInst
from plantilla_cartas import colocar, definicion_libre
from plantilla_dracula import colocar_dracula as D, responder_dracula, activar_dracula
from test_cartera_compuestas import escena
from test_terminal_lider import ir_a_oro

CALIZ, SARIEL = 1019, 51


def fixture(imp, entradas, generados):
    g=escena(turno=1)
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    trono=colocar(g,0,imp,Z.RESERVA_ORO)
    # Se elige el Aliado real al final, con su coste EFECTIVO (impreso 2
    # no basta; Raziel, por ejemplo, reduce el suyo en esta mesa).
    fuentes=[colocar(g,1,SARIEL,Z.LINEA_DEFENSA) for _ in range(generados)]
    caliz=D(g,1,CALIZ,Z.MANO)
    segundo=D(g,1,CALIZ,Z.MANO) if entradas==2 else None
    previo=D(g,1,CALIZ,Z.RESERVA_ORO)
    g.state.tp=TP.PONER_ORO
    g.state.ventana_oro_abierta=True
    if entradas:
        g.aplicar(Action.oro(caliz.uid))
        responder_dracula(g)
    else:
        g.aplicar(Action(A.CERRAR_VENTANA_ORO))
    if g.state.tp is TP.PONER_ORO:
        g.aplicar(Action(A.CERRAR_VENTANA_ORO))
    for sar in fuentes:
        activar_dracula(g,sar)
    if entradas==2:
        activar_dracula(g,caliz,0,previo.uid,segundo.uid)
        assert segundo.zona is Z.RESERVA_ORO
    estado=g.state
    assert estado.contar_historial(1,"este","entrada",tipos=("oro",))==entradas
    assert estado.contar_historial(1,"este","genero",tipos=("oro",))==generados
    ir_a_oro(g,0)
    g.aplicar(Action(A.CERRAR_VENTANA_ORO))
    for d in g.db.all():
        if (not d.numero.isdigit() or not 1 <= int(d.numero) < 400
                or d.tipo is not CardType.ALIADO or d.coste_oro != 2
                or g._coste_alternativo_de(d) is not None
                or (g.habilidades.get(d.id) or {}).get("programa")
                or d.palabras_clave):
            continue
        prueba=CardInst(999999,d.id,0,None,zona=Z.MANO)
        if g.coste_efectivo(prueba) != 2:
            continue
        ali=colocar(g,0,d.numero,Z.MANO)
        assert g.coste_efectivo(ali) == 2
        break
    else:
        raise AssertionError("falta aliado de coste efectivo 2")
    return g,trono,ali


class TronoFAQ(unittest.TestCase):
    def test_dos_categorias_independientes_en_ambas_impresiones(self):
        for imp in (25,65):
            for entradas,genera in ((1,1),(0,2),(2,0),(1,0),(0,1),(0,0),(2,1)):
                with self.subTest(imp=imp,entradas=entradas,genera=genera):
                    g,t,c=fixture(imp,entradas,genera)
                    doble=entradas>=2 or genera>=2
                    self.assertEqual(C.unidades_oro(g,t),2 if doble else 1)
                    carta=Action.jugar(c.uid)
                    diag=(g.state.nombre_de(c), g.coste_efectivo(c), repr(g.state.jugadores[0].creditos_oro_virtual), [(x.uid,g.state.nombre_de(x)) for x in g.state.jugadores[0].reserva_oro], g.state.tp.name, repr(g.puede_jugar_carta(0,c)))
                    self.assertEqual(carta in g.acciones_legales(),doble,diag)
                    if doble:
                        g.aplicar(carta)
                        responder_dracula(g)
                        self.assertIs(t.zona,Z.ORO_PAGADO)
                        self.assertIs(c.zona,Z.LINEA_DEFENSA,g.state.nombre_de(c))
                    else:
                        with self.assertRaises(GameError):
                            g.aplicar(carta)
                        self.assertIs(t.zona,Z.RESERVA_ORO)
                        self.assertIs(c.zona,Z.MANO)



    def test_trono_no_da_dos_para_pagar_una_activacion_de_jafet(self):
        for imp in (25,65):
            with self.subTest(imp=imp):
                g,t,_=fixture(imp,0,2)
                objetivo=D(g,0,1152,Z.LINEA_DEFENSA)
                jafet=colocar(g,0,159,Z.MANO)
                self.assertEqual(C.unidades_oro(g,t),2)  # jugar una carta
                sin_otro=[a for a in g.acciones_legales()
                          if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==jafet.uid]
                self.assertEqual(sin_otro,[])
                segundo=D(g,0,CALIZ,Z.RESERVA_ORO)
                opcion=next(a for a in g.acciones_legales()
                            if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==jafet.uid)
                # A\u00fan con una acci\u00f3n previamente v\u00e1lida, sin ambos Oros
                # no se paga ni se destierra a Jafet como coste parcial.
                g.state.mover(segundo,Z.MANO,razon="fixture_retira_segundo_oro")
                with self.assertRaises(GameError):
                    g.aplicar(opcion)
                self.assertIs(jafet.zona,Z.MANO)
                self.assertIs(t.zona,Z.RESERVA_ORO)
                g.state.mover(segundo,Z.RESERVA_ORO,razon="fixture_restaura_segundo_oro")
                g.aplicar(opcion)
                responder_dracula(g,elegir=(objetivo.uid,))
                self.assertIs(jafet.zona,Z.DESTIERRO)
                self.assertEqual({x.uid for x in g.state.jugadores[0].oro_pagado},
                                 {t.uid,segundo.uid})


if __name__ == "__main__":
    unittest.main(verbosity=2)

