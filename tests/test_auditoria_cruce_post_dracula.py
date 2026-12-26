"""Auditoría cruzada pos-C160: costos públicos de Daga y respuesta a Vudú.

DAR abril 2026 §§7.3/8, FAQ Imperio Padre de la Patria (no 0%),
Colapso Global y textos exactos DRAC 042 P, DRAC 055 P, KVM-077-140 R,
KVM-037-140 M, KVM-031-140 M, KVM-SP 02.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine.marcos import MarcoJugada, MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_titanes import colocar_titanes as T
from tests.plantilla_dracula import colocar_dracula as D
from tests.test_cruce_titanes_dracula import montar, opciones, hacer, marco, hasta, menu
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta

VUDU="activada:maldicion_vudu_desterrarse_barajar_o_desterrar"
DAGA="etb:daga_bebedora_destierra_dos_y_juega_copia"

class PostDraculaCruce(unittest.TestCase):
    def snap(self,g):
        return (E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events))

    def cli(self,g,a,*,guardas=False):
        j=g.quien_decide()
        s,o,t=menu(g,j)
        self.assertIn(a,t)
        token=t[a]["id"]
        x=self.snap(g)
        if guardas:
            self.assertEqual(E._rpc(SesionEstricta(g,1-j),dict(o,asiento=1-j),
                                    "elegir",id=token)["tipo"],"rechazada")
            self.assertEqual(x,self.snap(g))
        self.assertEqual(E._rpc(s,o,"elegir",id=token)["tipo"],"aplicada")
        E._auto(g)
        if guardas:
            x=self.snap(g)
            self.assertEqual(E._rpc(s,o,"elegir",id=token)["tipo"],"rechazada")
            self.assertEqual(x,self.snap(g))

    def selector(self,g,cartas):
        e=g.elecciones[0]
        uids=tuple(sorted(x.uid for x in cartas))
        for _ in range(3):
            if not g.elecciones or g.elecciones[0] is not e:return
            a=Action.elegir_cartas(uids)
            self.assertIn(a,opciones(g,A.ELEGIR_CARTAS))
            self.cli(g,a)
        self.fail("No cerró el selector exacto")

    def es_vudu_d(self,g,fuente,r):
        m=marco(g)
        return isinstance(m,MarcoHabilidad) and m.clave==VUDU and m.fuente==fuente.uid and g.quien_decide()==r and not m.en_e

    def preparar_vudu(self,j,num,pulso=True):
        r=1-j;g=montar(j)
        src=U.carta(D,j,1232,Z.CEMENTERIO)
        aliado=U.carta(D,r,1072,Z.CEMENTERIO)
        tal=U.carta(T,r,4031,Z.CEMENTERIO)
        if pulso:U.carta(T,r,4046,Z.CEMENTERIO)
        signo=U.carta(T,r,num,Z.RESERVA_ORO)
        own=U.carta(T,j,4031,Z.CEMENTERIO)
        ocultas=(U.carta(D,j,1058,Z.MANO),U.carta(D,j,1159,Z.CASTILLO))
        return g,src,aliado,tal,signo,own,ocultas

    def test_vudu_signo_muestra_modo_blanco_y_coste_y_cancela_sin_devolverlo(self):
        for j in (0,1):
            for n_signo in (4057,4290,4298):
                for cancelar in (True,False):
                    with self.subTest(j=j,signo=n_signo,cancelar=cancelar):
                        r=1-j
                        g,src,aliado,tal,sg,own,ocultas=self.preparar_vudu(j,n_signo)
                        a=next(a for a in opciones(g,A.ACTIVAR_HABILIDAD,src.uid) if a.objetivo==3)
                        self.cli(g,a)
                        p=g.elecciones[0]
                        self.assertNotIn(aliado.uid,p.candidatos)  # Pulso, no aplica a Talismán
                        self.assertNotIn(own.uid,p.candidatos)
                        self.assertIn(tal.uid,p.candidatos)
                        self.selector(g,(tal,))
                        hasta(g,lambda g:self.es_vudu_d(g,src,r))
                        self.assertIs(src.zona,Z.DESTIERRO)
                        self.assertIs(tal.zona,Z.CEMENTERIO)
                        v=proyectar_asiento(g,r)
                        self.assertTrue(all(x.uid not in v.por_uid for x in ocultas))
                        o=menu(g,r)[1]
                        ctx=o.get("responde_a") or {}
                        self.assertEqual((ctx.get("edicion"),ctx.get("numero"),ctx.get("modo")),
                                         ("dracula","1232","desterrar_rival"))
                        self.assertEqual(ctx.get("fuente"),v.por_uid[src.uid])
                        self.assertEqual(ctx.get("objetivos_publicos"),[v.por_uid[tal.uid]])
                        self.assertEqual(ctx.get("coste_publico"),{"accion":"desterrar_fuente"})
                        self.assertEqual(menu(g,j)[2],{})
                        opt=opciones(g,A.ACTIVAR_HABILIDAD,sg.uid)
                        self.assertEqual(len(opt),1)
                        self.assertIn(opt[0],menu(g,r)[2])
                        if cancelar:self.cli(g,opt[0],guardas=True)
                        else:hacer(g,Action.no_responder())
                        hasta(g)
                        self.assertEqual(bool(sg.conversion),cancelar)
                        self.assertIs(src.zona,Z.DESTIERRO)
                        self.assertIs(aliado.zona,Z.CEMENTERIO)
                        self.assertIs(tal.zona,Z.CEMENTERIO if cancelar else Z.DESTIERRO)

    def test_vudu_barajar_aliado_de_pulso_sigue_legal_y_ticket_viejo_no_funciona(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j
                g,src,aliado,tal,sg,own,ocultas=self.preparar_vudu(j,4057)
                a=next(a for a in opciones(g,A.ACTIVAR_HABILIDAD,src.uid) if a.objetivo==1)
                self.cli(g,a)
                self.assertIn(aliado.uid,g.elecciones[0].candidatos)
                self.selector(g,(aliado,))
                hasta(g, lambda g:self.es_vudu_d(g,src,r))
                s,o,wire=menu(g,r)
                a=opciones(g,A.ACTIVAR_HABILIDAD,sg.uid)[0]
                self.assertIn(a,wire)
                self.assertEqual(o["responde_a"]["modo"], "barajar_rival")
                hacer(g,Action.no_responder())
                hasta(g)
                self.assertIs(aliado.zona,Z.CASTILLO)
                self.assertIs(tal.zona,Z.CEMENTERIO)
                x=self.snap(g)
                self.assertEqual(E._rpc(s,o,"elegir",id=wire[a]["id"])["tipo"],"rechazada")
                self.assertEqual(x,self.snap(g))
                self.assertFalse(bool(sg.conversion))

    def preparar_daga(self,j):
        g=montar(j,oro=9,otro=9)
        uno=U.carta(D,j,1152,Z.LINEA_DEFENSA)
        dos=U.carta(D,j,1152,Z.LINEA_DEFENSA)
        src=U.carta(D,j,1219,Z.MANO)
        clon=U.carta(D,j,1219,Z.CASTILLO)
        top=list(g.state.jugadores[j].castillo)[:2]
        self.assertNotIn(clon,top)
        return g,src,clon,uno,dos,top

    def jugar_daga(self,g,src,uno,r):
        a=next(a for a in opciones(g,A.JUGAR_CARTA,src.uid) if a.objetivo==uno.uid)
        self.cli(g,a)
        hasta(g,lambda g:isinstance(marco(g),MarcoJugada) and marco(g).uid==src.uid and g.quien_decide()==r)

    def test_daga_no_abre_ni_paga_si_terminal_ya_agoto_buscar_en_A(self):
        for j in (0,1):
            for z in (Z.RESERVA_ORO,Z.ORO_PAGADO):
                with self.subTest(j=j,zona=z):
                    r=1-j
                    g,src,clon,uno,dos,top=self.preparar_daga(j)
                    U.carta(T,r,4096,z);g.registrar_busqueda(j,2)
                    self.jugar_daga(g,src,uno,r)
                    # No se reabre D ni se solicita Desterrar por una búsqueda
                    # que antes de declarar ya tiene el cupo público agotado.
                    habilitada=False
                    for _ in range(32):
                        if not g.elecciones:break
                        p=g.elecciones[0]
                        if p.tipo.value=="respuesta":
                            m=marco(g)
                            habilitada|=isinstance(m,MarcoHabilidad) and m.fuente==src.uid and m.clave==DAGA
                            hacer(g,Action.no_responder())
                        elif p.tipo.value=="cartas":
                            habilitada|=p.parametro=="declaracion_disparadores" and bool(p.candidatos)
                            a=min(opciones(g,A.ELEGIR_CARTAS),key=lambda q:len(q.uids))
                            self.cli(g,a)
                        else:
                            self.fail(("Continuación inesperada",p.clave))
                    else:self.fail("No cerró la jugada")
                    self.assertFalse(habilitada)
                    self.assertTrue(all(x.zona is Z.CASTILLO for x in top))
                    self.assertIs(clon.zona,Z.CASTILLO)
                    self.assertIn(src.uid,uno.armas)
                    self.assertEqual(g.busquedas_de_jugador(j),2)

    def test_daga_puede_buscar_la_segunda_y_su_copia_no_paga_si_ya_agoto(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j
                g,src,clon,uno,dos,top=self.preparar_daga(j)
                U.carta(T,r,4096,Z.RESERVA_ORO);g.registrar_busqueda(j,1)
                self.jugar_daga(g,src,uno,r)
                hasta(g,preferidas=(clon.uid,dos.uid,*(x.uid for x in top)))
                self.assertIs(clon.zona,Z.LINEA_APOYO)
                self.assertEqual(len(g.state.jugadores[j].destierro),2)
                self.assertEqual(g.busquedas_de_jugador(j),2)

    def test_daga_colapso_en_D_no_devuelve_coste_y_roba_en_ambos_pagos(self):
        for j in (0,1):
            for alternativo in (False,True):
                with self.subTest(j=j,alternativo=alternativo):
                    r=1-j
                    g,src,clon,uno,dos,top=self.preparar_daga(j)
                    col=U.carta(T,r,4052,Z.MANO)
                    pago=U.carta(T,r,4046,Z.MANO)
                    ini=len(g.log.events)
                    self.jugar_daga(g,src,uno,r)
                    self.assertEqual(opciones(g,A.JUGAR_CARTA,col.uid),[])
                    hasta(g,lambda g:isinstance(marco(g),MarcoHabilidad)
                          and marco(g).fuente==src.uid and marco(g).clave==DAGA and g.quien_decide()==r,
                          preferidas=tuple(x.uid for x in top))
                    self.assertTrue(all(x.zona is Z.DESTIERRO for x in top))
                    self.assertNotIn(clon.uid,proyectar_asiento(g,r).por_uid)
                    opciones_col=opciones(g,A.JUGAR_CARTA,col.uid)
                    self.assertEqual({a.sin_coste for a in opciones_col},{False,True})
                    self.cli(g,next(a for a in opciones_col if a.sin_coste==alternativo))
                    if alternativo and g.elecciones and g.elecciones[0].tipo.value=="cartas":
                        self.selector(g,(pago,))
                    hasta(g)
                    self.assertTrue(all(x.zona is Z.DESTIERRO for x in top))
                    self.assertIs(clon.zona,Z.CASTILLO)
                    self.assertIs(col.zona,Z.CEMENTERIO)
                    self.assertIs(pago.zona,Z.DESTIERRO if alternativo else Z.MANO)
                    self.assertEqual(sum(e.datos.get("n",0) for e in g.log.events[ini:]
                                         if e.tipo=="robar" and e.jugador==r),1)

if __name__=="__main__":
    unittest.main()
