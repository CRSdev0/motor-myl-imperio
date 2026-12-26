"""Sonda Matusalen/Chestnut, con impresiones reales y entrada publica."""
import unittest
from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine import efectos as E
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D, responder_dracula
from test_cartera_compuestas import escena
from test_fision_chestnut_diferida import avanzar, acciones, opciones_prevencion


def caso(ch, modo, protegido=False):
    g=escena()
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    t=V(g,1,77,Z.LINEA_DEFENSA)
    assert g.coste_en_juego(t)<=1
    if protegido:
        E.conceder_estado(g,1,estado="no_sale",carta=t.uid,duracion="permanente")
    fuentes=[D(g,1,1233,Z.LINEA_APOYO) for _ in range(ch)]
    for _ in range(9):g.state.oro_de_prueba(0)
    m=V(g,0,88,Z.MANO)
    g.aplicar(Action.jugar(m.uid))
    g.aplicar(Action.elegir_opcion(modo))
    tardio=None
    if modo!="ahora":
        assert g.retardados and t.zona.en_juego
        tardio=V(g,1,77,Z.LINEA_DEFENSA)
        avanzar(g,lambda:bool(opciones_prevencion(g)) or
                (not g.elecciones and g.state.turno_de==1 and g.state.tp is TP.PONER_ORO))
    return g,t,fuentes,tardio


class MatusalenYChestnut(unittest.TestCase):
    def test_primera_o_diferida_capturan_y_ofrecen_par_antes_de_mover(self):
        for modo in ("ahora","al_comienzo_del_siguiente_turno"):
            for n in (0,1,2):
                with self.subTest(modo=modo,n=n):
                    g,t,fuentes,tardio=caso(n,modo)
                    ops=opciones_prevencion(g)
                    self.assertEqual(len(ops),n,(g.state.turno,t.zona))
                    if n:
                        dados = iter((4,3))
                        usados = []
                        def tirar(*a):
                            v = next(dados)
                            usados.append(v)
                            return v
                        g.rng._r.randint=tirar
                        g.aplicar(ops[0])
                        if n==2:
                            self.assertFalse(usados)
                            g.aplicar(opciones_prevencion(g)[0])
                        if g.elecciones and Action.elegir_opcion("terminar_declaraciones") in acciones(g):
                            g.aplicar(Action.elegir_opcion("terminar_declaraciones"))
                        responder_dracula(g,aceptar=False)
                        self.assertIs(t.zona,Z.LINEA_DEFENSA)
                        self.assertEqual(usados,[4,3] if n==2 else [4])
                    else:
                        self.assertIs(t.zona,Z.CASTILLO)
                    if tardio is not None:
                        self.assertIs(tardio.zona,Z.LINEA_DEFENSA)



    def test_declinar_no_consume_dados(self):
        for clave in ("ahora","al_comienzo_del_siguiente_turno"):
            with self.subTest(modo=clave):
                g,t,fuentes,tardio=caso(2,clave)
                self.assertEqual(len(opciones_prevencion(g)),2)
                def no_azar(*args):
                    self.fail("se tir\u00f3 un dado al declinar")
                g.rng._r.randint=no_azar
                g.aplicar(Action.elegir_opcion("terminar_declaraciones"))
                responder_dracula(g,aceptar=False)
                self.assertIs(t.zona,Z.CASTILLO)
                if tardio is not None:
                    self.assertIs(tardio.zona,Z.LINEA_DEFENSA)



    def test_sin_salida_posible_no_abre_prevencion_espuria(self):
        for clave in ("ahora","al_comienzo_del_siguiente_turno"):
            with self.subTest(modo=clave):
                g,t,fuentes,tardio=caso(2,clave,protegido=True)
                self.assertFalse(opciones_prevencion(g))
                self.assertIs(t.zona,Z.LINEA_DEFENSA)
                if tardio is not None:
                    self.assertIs(tardio.zona,Z.LINEA_DEFENSA)



    def test_un_chestnut_agota_sus_dos_usos_con_tres_cartas(self):
        for clave in ("ahora","al_comienzo_del_siguiente_turno"):
            with self.subTest(modo=clave):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                victimas=[V(g,1,77,Z.LINEA_DEFENSA) for _ in range(3)]
                ch=D(g,1,1233,Z.LINEA_APOYO)
                for _ in range(8): g.state.oro_de_prueba(0)
                m=V(g,0,88,Z.MANO)
                g.aplicar(Action.jugar(m.uid))
                g.rng._r.randint=lambda a,b:4
                g.aplicar(Action.elegir_opcion(clave))
                def avanzar_sin_consumir_prevenciones():
                    # No usar responder_dracula aqui: drenaria el Paso C
                    # que se abre inmediatamente despues de ordenar APNAP.
                    for _ in range(120):
                        if not g.elecciones:
                            g.auto_avanzar()
                        if opciones_prevencion(g):
                            return
                        if (not g.elecciones and g.state.turno_de==1
                                and g.state.tp is TP.PONER_ORO):
                            return
                        acc=g.acciones_legales()
                        g.aplicar(next((a for a in acc if a.tipo in (
                            A.NO_RESPONDER,A.OMITIR_BATALLA,A.CERRAR_VENTANA_ORO,
                            A.CERRAR_VENTANA_FASE,A.PASAR_PRIORIDAD,A.CERRAR_FASE_FINAL
                        )),acc[0]))
                    raise AssertionError((g.state.tp,[(e.clave,e.opciones) for e in g.elecciones]))
                protegidas=[]
                for _ in range(2):
                    if clave!="ahora":
                        avanzar_sin_consumir_prevenciones()
                    ops=opciones_prevencion(g)
                    self.assertTrue(ops,(clave,protegidas))
                    candidata=next(c for c in victimas
                                   if f" #{c.uid} (" in ops[0].eleccion)
                    protegidas.append(candidata.uid)
                    g.aplicar(ops[0])
                self.assertFalse(opciones_prevencion(g),"ofreci\u00f3 un tercer uso")
                if clave!="ahora":
                    avanzar_sin_consumir_prevenciones()
                    self.assertFalse(opciones_prevencion(g),"ofrecio un tercer uso demorado")
                else:
                    responder_dracula(g,aceptar=False)
                self.assertEqual(len(set(protegidas)),2)
                self.assertCountEqual([c.uid for c in victimas if c.zona.en_juego],protegidas)
                self.assertEqual(sum(c.zona is Z.CASTILLO for c in victimas),1)
                self.assertEqual(g._conteo_usos_activadas[(ch.uid,"activada:chestnut_hill_dado_prevenir")],2)


if __name__=="__main__":
    unittest.main(verbosity=2)

