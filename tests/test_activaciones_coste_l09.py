"""Opciones de coste para LAB, sin crear ofertas nuevas del arbitro."""
import unittest
from myl.engine import Action,ActionType as A,TP,Zone as Z
from myl.agentes.perfil_sombra import impresion
from tests.test_titanes_pulso_mixto import escena,poner,aplicar
from tests.test_disparos_laboratorio_l07 import request
from tests.test_destinos_y_disparos_l08 import info,ses,nueva_vista_igual_con_ocultas,drenar,equilibrar

def activar(d,modo):
    return [o for o in d["opciones"] if o.get("modo")==modo]

class ActivacionesCosteL09(unittest.TestCase):
    def test_vudu_puede_conservarse_o_usar_ambos_modos_publicos(self):
        for j in (0,1):
            for barajar in (False,True,None):
                g=escena(j);equilibrar(g)
                f=poner(g,j,1232,Z.CEMENTERIO);r=1-j
                a=poner(g,r,4009,Z.CEMENTERIO)
                s,d,p=info(g,j)
                self.assertEqual(ses(g,r).observar()["tipo"],"espera")
                nueva_vista_igual_con_ocultas(g,j)
                s,d,p=info(g,j)
                real=[x for x in g.acciones_legales(j) if x.tipo is A.ACTIVAR_HABILIDAD and x.uid==f.uid]
                self.assertEqual(len(real),2)
                self.assertEqual({o.get("modo") for o in d["opciones"] if o.get("coste")=="desterrar_esta_carta_de_tu_cementerio"},
                    {"vudu_barajar_de_cementerio","vudu_desterrar_de_cementerio"})
                if barajar is None:
                    o=next(o for o in d["opciones"] if o["tipo"] in ("pasar_prioridad","pasar_a_batalla","pasar_a_fase_final","abrir_batalla","cerrar_vigilia"))
                    self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"aplicada")
                    self.assertEqual(f.zona,Z.CEMENTERIO)
                else:
                    modo="vudu_barajar_de_cementerio" if barajar else "vudu_desterrar_de_cementerio"
                    o=activar(d,modo)[0]
                    self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"aplicada")
                    self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"rechazada")
                    if g.elecciones and g.elecciones[0].parametro=="objetivo":
                        aplicar(g,next(x for x in g.acciones_legales(j) if x.uids==(a.uid,)))
                    destino=Z.CASTILLO if barajar else Z.DESTIERRO
                    drenar(g,lambda:a.zona is destino)
                    self.assertEqual(f.zona,Z.DESTIERRO)
                    self.assertEqual(a.zona,destino)
    def test_arpa_escoge_oro_propio_y_no_ofrece_objetivo_de_coste_alto(self):
        for j in (0,1):
            g=escena(j);equilibrar(g)
            r=1-j; f=poner(g,j,253,Z.RESERVA_ORO)
            moneda=poner(g,j,227,Z.RESERVA_ORO)
            oponente=poner(g,r,227,Z.RESERVA_ORO)
            cara=poner(g,r,4009,Z.LINEA_DEFENSA)
            esperado=poner(g,r,2103,Z.LINEA_DEFENSA)
            otra=poner(g,r,4038,Z.LINEA_DEFENSA)
            s,d,p=info(g,j)
            nueva_vista_igual_con_ocultas(g,j)
            s,d,p=info(g,j)
            candidatas=activar(d,"arpa_barajar_carta_rival")
            self.assertEqual(len(candidatas),2, "uno por cada coste propio legal, nunca el Oro del rival")
            self.assertEqual({x["coste"] for x in candidatas},{"barajar_una_carta_que_controlas"})
            ref=next(c["ref"] for c in p["jugadores_visibles"][j]["mesa"] if str(c["numero"])=="227")
            acc=next(o for o in candidatas if o["pago_cartas"]==[ref])
            self.assertEqual(request(s,d,id_manual=acc["id"])["tipo"],"aplicada")
            s,d,p=info(g,j)
            self.assertEqual(p["eleccion"]["operacion"],"carta_rival_de_coste_uno_o_menos_para_barajar")
            reales={o.uids for o in g.acciones_legales(j)}
            self.assertIn((esperado.uid,),reales)
            self.assertNotIn((cara.uid,),reales)
            aplicar(g,next(a for a in g.acciones_legales(j) if a.uids==(esperado.uid,)))
            drenar(g,lambda:esperado.zona is Z.CASTILLO)
            self.assertEqual((moneda.zona,esperado.zona,cara.zona,f.zona,oponente.zona),
                 (Z.CASTILLO,Z.CASTILLO,Z.LINEA_DEFENSA,Z.RESERVA_ORO,Z.RESERVA_ORO))
    def test_baston_recupera_el_propio_aliado_o_totem_al_pagar_un_oro(self):
        for j in (0,1):
            for pieza in (2103,2222):
                g=escena(j);equilibrar(g)
                f=poner(g,j,1221,Z.RESERVA_ORO)
                propia=poner(g,j,pieza,Z.CEMENTERIO)
                otra=poner(g,j,2103 if pieza==2222 else 2222,Z.CEMENTERIO)
                poner(g,1-j,pieza,Z.CEMENTERIO)
                s,d,p=info(g,j)
                acc=activar(d,"baston_recuperar_aliado_o_totem")
                self.assertEqual(len(acc),1)
                self.assertEqual(acc[0]["coste_oro"],1)
                self.assertEqual(request(s,d,id_manual=acc[0]["id"])["tipo"],"aplicada")
                s,d,p=info(g,j)
                self.assertEqual(p["eleccion"]["operacion"],"aliado_o_totem_a_tu_mano")
                self.assertEqual({a.uids for a in g.acciones_legales(j)},{(propia.uid,),(otra.uid,)})
                aplicar(g,next(a for a in g.acciones_legales(j) if a.uids==(propia.uid,)))
                drenar(g,lambda:propia.zona is Z.MANO)
                self.assertEqual(propia.zona,Z.MANO)
                self.assertEqual(f.zona,Z.ORO_PAGADO)

if __name__=="__main__":unittest.main()
