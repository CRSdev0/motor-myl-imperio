"""Sondas reales de Fisión diferida vs. Chestnut; sin alterar reglas."""
from __future__ import annotations
import sys, unittest
from pathlib import Path
root=Path.cwd()
sys.path[:0]=[str(root),str(root/"tests")]
from myl.engine import Action, ActionType as A, TP, Zone as Z
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D, responder_dracula
from test_cartera_compuestas import escena


def acciones(g):
    return g.acciones_legales()


def aplicar(g,a):
    assert a in acciones(g),(a,g.state.tp,g.quien_decide(),[(e.clave,e.opciones,e.candidatos) for e in g.elecciones])
    g.aplicar(a)


def avanzar(g, pred):
    for _ in range(115):
        if not g.elecciones: g.auto_avanzar()
        if pred(): return
        if g.elecciones:
            responder_dracula(g, aceptar=False)
        else:
            ops=acciones(g)
            assert ops,(g.state.turno,g.state.tp)
            a=next((a for a in ops if a.tipo in (
                A.PASAR_PRIORIDAD,A.NO_RESPONDER,A.CERRAR_VENTANA_ORO,
                A.CERRAR_VENTANA_FASE,A.OMITIR_BATALLA,A.CERRAR_FASE_FINAL
            ) or (a.tipo is A.DECLARAR_BLOQUEO and not a.pares)),ops[0])
            aplicar(g,a)
    raise AssertionError("no llegó a su Fase Final")


def modo(g,mid):
    return Action.elegir_opcion(mid) in acciones(g) if g.elecciones else False


def preparar(num, con_chestnut=True, doble_fision=False):
    g=escena()
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    a,b=D(g,0,1152,Z.LINEA_DEFENSA),D(g,1,1152,Z.LINEA_DEFENSA)
    chestnuts=[D(g,1,1233,Z.LINEA_APOYO) for _ in range(2)] if con_chestnut else []
    for c in (a,b,*chestnuts): g.registrar_habilidades_de(c)
    f=V(g,0,num,Z.MANO)
    for _ in range(10):g.state.oro_de_prueba(0)
    aplicar(g,Action.jugar(f.uid))
    responder_dracula(g,aceptar=False)
    assert f.zona is Z.DESTIERRO
    assert g.jugador_protegido(0)
    if doble_fision:
        responder_dracula(g,aceptar=False)
        avanzar(g,lambda: not g.elecciones and g.state.turno_de==1 and g.state.tp is TP.PONER_ORO)
        aplicar(g, Action(A.CERRAR_VENTANA_ORO))
        otra=V(g,1,254,Z.MANO)
        for _ in range(8):g.state.oro_de_prueba(1)
        aplicar(g,Action.jugar(otra.uid));responder_dracula(g,aceptar=False)
        assert otra.zona is Z.DESTIERRO
    avanzar(g,lambda:modo(g,"barajar") and modo(g,"robar"))
    assert g.state.turno_de==1 and g.quien_decide()==0 and g.state.tp>=TP.INICIO_FASE_FINAL
    return g,f,a,b,chestnuts


def opciones_prevencion(g):
    if not(g.elecciones and g.elecciones[0].clave.startswith("prevencion_paso_c:")):
        return []
    return [a for a in acciones(g) if a.tipo is A.ELEGIR_OPCION and ": proteger " in a.eleccion]


class FisionChestnutDiferida(unittest.TestCase):
    def test_ambas_copias_y_par_impar_con_objetivo_rival_real(self):
        for numero in (254,292):
            with self.subTest(numero=numero):
                g,f,propio,rival,ch=preparar(numero)
                dados=iter((4,3))
                contador=[]
                def randint(a,b):
                    x=next(dados)
                    contador.append(x)
                    return x
                g.rng._r.randint=randint
                aplicar(g,Action.elegir_opcion("barajar"))
                self.assertEqual(g.quien_decide(),0)
                self.assertNotIn(Action.elegir_cartas(()),acciones(g))
                antes=[c.uid for c in list(g.state.jugadores[0].castillo)[:2]]
                aplicar(g,Action.elegir_cartas((rival.uid,)))
                self.assertTrue(rival.zona.en_juego)
                self.assertEqual(g.quien_decide(),1)
                self.assertEqual(len(opciones_prevencion(g)),2)
                self.assertFalse(contador)
                aplicar(g,next(a for a in opciones_prevencion(g) if f" #{ch[0].uid}: proteger " in a.eleccion))
                self.assertFalse(contador)
                aplicar(g,next(a for a in opciones_prevencion(g) if f" #{ch[1].uid}: proteger " in a.eleccion))
                if modo(g,"terminar_declaraciones"):
                    aplicar(g,Action.elegir_opcion("terminar_declaraciones"))
                responder_dracula(g,aceptar=False)
                self.assertEqual(contador,[4,3])
                self.assertTrue(rival.zona.en_juego)
                self.assertTrue(propio.zona.en_juego)
                self.assertTrue(set(antes)<={c.uid for c in g.state.jugadores[0].destierro})
                self.assertFalse(g.en_curso)

    def test_declinar_no_consume_dados_ni_impide_barajar(self):
        g,f,propio,rival,ch=preparar(254)
        def no_azar(*a):self.fail("se tiró un dado pese a declinar")
        g.rng._r.randint=no_azar
        aplicar(g,Action.elegir_opcion("barajar"))
        aplicar(g,Action.elegir_cartas((rival.uid,)))
        self.assertEqual(len(opciones_prevencion(g)),2)
        aplicar(g,Action.elegir_opcion("terminar_declaraciones"))
        responder_dracula(g,aceptar=False)
        self.assertIs(rival.zona,Z.CASTILLO)

    def test_objetivo_propio_y_robar_no_ofrecen_la_prevencion_oponente(self):
        for mid in ("barajar","robar"):
            with self.subTest(mid=mid):
                g,f,propio,rival,ch=preparar(254)
                mano=len(g.state.jugadores[0].mano)
                aplicar(g,Action.elegir_opcion(mid))
                if mid=="barajar":
                    aplicar(g,Action.elegir_cartas((propio.uid,)))
                self.assertFalse(opciones_prevencion(g))
                responder_dracula(g,aceptar=False)
                self.assertTrue(rival.zona.en_juego)
                self.assertTrue(propio.zona is Z.CASTILLO if mid=="barajar" else propio.zona.en_juego)
                self.assertEqual(len(g.state.jugadores[0].mano),mano+(2 if mid=="robar" else 0))

    def test_peaje_del_otro_fision_despues_de_paso_c_solo_si_corresponde(self):
        for prevenir in (False,True):
            with self.subTest(prevenir=prevenir):
                g,f,propio,rival,ch=preparar(254,doble_fision=True)
                pago=D(g,0,1152,Z.MANO)
                g.rng._r.randint=lambda a,b:4
                aplicar(g,Action.elegir_opcion("barajar"))
                aplicar(g,Action.elegir_cartas((rival.uid,)))
                self.assertEqual(len(opciones_prevencion(g)),2)
                if prevenir:
                    aplicar(g,opciones_prevencion(g)[0])
                aplicar(g,Action.elegir_opcion("terminar_declaraciones"))
                if prevenir:
                    self.assertTrue(rival.zona.en_juego)
                    self.assertIs(pago.zona,Z.MANO)
                    self.assertFalse(g.elecciones)
                else:
                    self.assertTrue(g.elecciones and g.elecciones[0].clave.startswith("fision_peaje:"),[e.clave for e in g.elecciones])
                    self.assertEqual(g.quien_decide(),0)
                    self.assertFalse(g.elecciones_para(1))
                    aplicar(g,Action.elegir_cartas((pago.uid,)))
                    self.assertIs(pago.zona,Z.DESTIERRO)
                    self.assertIs(rival.zona,Z.CASTILLO)

    def test_sin_chestnut_ni_respuestas_no_abre_pasos_artificiales(self):
        g,f,propio,rival,ch=preparar(254,con_chestnut=False)
        aplicar(g,Action.elegir_opcion("barajar"))
        aplicar(g,Action.elegir_cartas((rival.uid,)))
        self.assertIs(rival.zona,Z.CASTILLO)
        self.assertFalse(g.elecciones)
        self.assertFalse(g.en_curso)


if __name__=="__main__": unittest.main()
