"""C148/C149 permanent Blajini co-trigger regression, no instrumentation.

DRAC033-109 R. DAR §7.3: one public CEM target before D, not a
target of the independent draw. Literal "Descarta hasta una": 0/1.
The order chosen by the same player must not change either contract.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_dracula import colocar_dracula as D
from tests.test_cruce_titanes_dracula import montar, menu, marco, hacer
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta

ROBO="etb:blajini_desde_cementerio_roba_descarta"
BOTA="etb:blajini_un_jugador_bota_y_sube"

class AuditoriaBlajiniCoDisparo(unittest.TestCase):
    def cli(self,g,a,*,guardas=False):
        j=g.quien_decide()
        ss,ob,wire=menu(g,j)
        self.assertIn(a,wire)
        tok=wire[a]["id"]
        def snap():return (E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events))
        if guardas:
            x=snap()
            self.assertEqual(E._rpc(SesionEstricta(g,1-j),dict(ob,asiento=1-j),"elegir",id=tok)["tipo"],"rechazada")
            self.assertEqual(snap(),x)
        self.assertEqual(E._rpc(ss,ob,"elegir",id=tok)["tipo"],"aplicada")
        E._auto(g)
        if guardas:
            x=snap()
            self.assertEqual(E._rpc(ss,ob,"elegir",id=tok)["tipo"],"rechazada")
            self.assertEqual(snap(),x)

    def cartas(self,g,uid,*,privada):
        q=g.elecciones[0]
        self.assertEqual(q.privada,privada)
        for _ in range(3):
            if not g.elecciones or g.elecciones[0] is not q:return
            aa=E._legales(g,g.quien_decide())
            a=next((x for x in aa if x.tipo is A.ELEGIR_CARTAS and x.uids==(uid,)),None)
            self.assertIsNotNone(a)
            self.cli(g,a)
        self.assertFalse(g.elecciones and g.elecciones[0] is q)

    def test_blajini_exhumar_dos_ordenes_mantienen_objetivo_y_descartar_hasta_uno(self):
        for j in (0,1):
            for prefer in (ROBO,BOTA):
                for cant in (0,1):
                    with self.subTest(j=j,primera=prefer,cantidad=cant):
                        r=1-j
                        g=montar(j,oro=8,otro=8)
                        g.state.turno=6
                        g.primer_turno=False
                        g.state.tp=TP.VIGILIA_LIBRE
                        p=g.state.jugadores[j]
                        fuente=U.carta(D,j,1052,Z.CEMENTERIO)
                        objetivo=U.carta(D,j,1019,Z.CEMENTERIO)
                        alterna=U.carta(D,j,1210,Z.CEMENTERIO)
                        tal=U.carta(D,j,1159,Z.CEMENTERIO)
                        ajena=U.carta(D,r,1089,Z.CEMENTERIO)
                        descarte=U.carta(D,j,1159,Z.MANO)
                        mano_rival=U.carta(D,r,1058,Z.MANO)
                        # Two genuine Talismans are drawn, preserving eligible
                        # public Cemetery candidates regardless of trigger order.
                        draws=[U.carta(D,j,n,Z.CASTILLO) for n in (1169,1170)]
                        for x in reversed(draws):
                            p.castillo.remove(x);p.castillo.appendleft(x)
                        U.carta(D,r,1129,Z.RESERVA_ORO)
                        inicio=len(g.log.events)
                        def acciones(tipo):
                            return [a for a in E._legales(g,g.quien_decide()) if a.tipo is tipo]
                        def bota():
                            return [sum(e.datos.get("botado",0) for e in g.log.events[inicio:]
                                        if e.tipo=="botar_castillo" and e.jugador==k) for k in (j,r)]
                        def robo():
                            return sum(e.datos.get("n",0) for e in g.log.events[inicio:]
                                       if e.tipo=="robar" and e.jugador==j)
                        jugar=next(a for a in acciones(A.JUGAR_CARTA) if a.uid==fuente.uid and a.via_exhumar and not a.sin_coste)
                        self.cli(g,jugar)
                        orden=[];ds=[];vistas_D={};cantidad=False;subir_fijado=False
                        for _ in range(90):
                            if not g.elecciones:break
                            q=g.elecciones[0];tipo=q.tipo.value
                            if tipo=="orden":
                                self.assertEqual(q.jugador,j)
                                self.assertEqual(len(q.candidatos),2)
                                aa=acciones(A.ELEGIR_ORDEN)
                                labels={a:(ROBO if ROBO in q.orden_etiquetas.get(a.uid,"") else
                                          BOTA if BOTA in q.orden_etiquetas.get(a.uid,"") else None) for a in aa}
                                quiero=prefer if not orden else (BOTA if prefer==ROBO else ROBO)
                                self.assertIn(quiero,labels.values())
                                self.assertEqual(set(menu(g,j)[2]),set(aa))
                                self.assertEqual(menu(g,r)[2],{})
                                self.assertNotIn(mano_rival.uid,proyectar_asiento(g,j).por_uid)
                                a=next(a for a,v in labels.items() if v==quiero)
                                self.cli(g,a,guardas=True);orden.append(quiero);continue
                            if tipo=="respuesta":
                                m=marco(g)
                                if isinstance(m,MarcoHabilidad) and m.fuente==fuente.uid and m.clave in (ROBO,BOTA):
                                    self.assertEqual(m.controlador,j)
                                    self.assertFalse(m.en_e)
                                    if not ds or ds[-1]!=m.clave:ds.append(m.clave)
                                    vistas_D.setdefault(m.clave,[]).append(q.jugador)
                                    _,ob,_=menu(g,q.jugador)
                                    ctx=ob.get("responde_a") or {}
                                    if m.clave==ROBO:
                                        self.assertEqual(m.objetivos,())
                                        self.assertFalse(ctx.get("objetivos_publicos",[]))
                                        self.assertEqual(robo(),0)
                                    else:
                                        self.assertEqual(len(m.objetivos),1)
                                        self.assertEqual({x.get("uid") for x in m.objetivos},{objetivo.uid})
                                        self.assertEqual(len(ctx.get("objetivos_publicos",[])),1)
                                        self.assertEqual(bota(),[0,0])
                                        self.assertTrue(subir_fijado)
                                        self.assertIs(objetivo.zona,Z.CEMENTERIO)
                                    self.assertNotIn(mano_rival.uid,proyectar_asiento(g,j).por_uid)
                                hacer(g,Action.no_responder());continue
                            if tipo=="opcion":
                                aa=acciones(A.ELEGIR_OPCION)
                                choices={a.eleccion:a for a in aa}
                                if set(choices)=={"0","1"}:
                                    self.assertIn(ROBO,ds)
                                    self.assertEqual(robo(),2)
                                    self.assertEqual(q.jugador,j)
                                    self.assertEqual(set(menu(g,j)[2]),set(aa))
                                    self.assertEqual(menu(g,r)[2],{})
                                    self.cli(g,choices[str(cant)],guardas=True)
                                    cantidad=True
                                elif set(choices)=={"propio","rival"}:
                                    self.assertNotIn(BOTA,ds)
                                    self.cli(g,choices["rival"])
                                else:self.fail("Modo no previsto en este fixture")
                                continue
                            self.assertEqual(tipo,"cartas")
                            if q.parametro in ("declaracion_disparadores","declaracion_salida"):
                                hacer(g,Action.elegir_cartas(tuple(q.candidatos)))
                            elif q.clave.startswith("descartar:"):
                                self.assertEqual(cant,1)
                                self.assertEqual(robo(),2)
                                self.cartas(g,descarte.uid,privada=True)
                            elif objetivo.uid in q.candidatos and alterna.uid in q.candidatos:
                                self.assertNotIn(BOTA,ds)
                                self.assertEqual(set(q.candidatos),{objetivo.uid,alterna.uid})
                                self.assertEqual((q.minimo,q.maximo,q.jugador),(1,1,j))
                                self.cartas(g,objetivo.uid,privada=False)
                                subir_fijado=True
                            else:self.fail("Selector inesperado")
                        else:self.fail("No cerraron las continuaciones")
                        self.assertEqual(orden,[prefer,BOTA if prefer==ROBO else ROBO])
                        self.assertEqual(ds,orden)
                        self.assertEqual(vistas_D,{ROBO:[r,j],BOTA:[r,j]})
                        self.assertTrue(cantidad and subir_fijado)
                        self.assertEqual(robo(),2)
                        self.assertEqual(bota(),[0,3])
                        self.assertIs(fuente.zona,Z.LINEA_DEFENSA)
                        self.assertIs(objetivo.zona,Z.MANO)
                        self.assertIs(alterna.zona,Z.CEMENTERIO)
                        self.assertIs(tal.zona,Z.CEMENTERIO)
                        self.assertIs(ajena.zona,Z.CEMENTERIO)
                        self.assertIs(descarte.zona,Z.CEMENTERIO if cant else Z.MANO)
                        self.assertTrue(all(x.zona is Z.MANO for x in draws))


if __name__=="__main__":
    unittest.main()