"""Daikaiju Renacido KVM-023-140 M. Regresión de efecto de daño real."""
import unittest
from myl.agentes.contrato import SesionAgente
from myl.engine import Action,ActionType as A,TP,Zone as Z
from tests.test_titanes_pulso_mixto import escena,poner,aplicar
from tests.test_disparos_laboratorio_l07 import request

def casos():
    r=[]
    for j in (0,1):
        for modo in ("barajar","buscar","declinar","sin_objetivo"):
            g=escena(j);g.modo_ventana_respuesta="siempre"
            f=poner(g,j,4038,Z.LINEA_DEFENSA)
            candidato=poner(g,j,4071,Z.CASTILLO)
            objetivo=None if modo=="sin_objetivo" else poner(g,1-j,4075,Z.LINEA_DEFENSA)
            for n in (4050,2018,4047,4071,1048,4066,2018):
                poner(g,1-j,n,Z.CASTILLO)
            g.state.tp=TP.DECLARAR_ATAQUE
            aplicar(g,Action.atacar((f.uid,)))
            for _ in range(35):
                if not g.elecciones:g.auto_avanzar()
                if g.elecciones and g.elecciones[0].clave.startswith("dano_combate:declarar_entrada:"):break
                acc=g.acciones_legales()
                a=next((x for x in acc if x.tipo in (A.PASAR_PRIORIDAD,A.NO_RESPONDER)
                        or (x.tipo is A.DECLARAR_BLOQUEO and not x.pares)),None)
                assert a is not None,(g.state.tp,acc)
                aplicar(g,a)
            else:raise AssertionError("No hubo declaracion al hacer dano")
            prev=(len(g.state.jugadores[j].mano),len(g.state.jugadores[1-j].castillo))
            oferta=g.acciones_legales()
            assert len(oferta)==2 and prev[1]==4,prev
            aplicar(g,next(x for x in oferta if bool(x.uids)==(modo!="declinar")))
            detalle=[]
            for _ in range(30):
                if not g.elecciones:break
                p=g.elecciones[0];acc=g.acciones_legales()
                espera=p.clave
                v=SesionAgente(g,g.quien_decide(),sombra=False,laboratorio_doble=True).observar()
                detalle.append((espera,sorted(x.eleccion for x in acc if x.tipo is A.ELEGIR_OPCION),
                                [a.get("modo") for a in v.get("opciones",[]) if a.get("modo")],
                                v.get("responde_a",{}).get("motivo_publico")))
                if p.tipo.value=="respuesta":a=Action.no_responder()
                elif p.clave.startswith("habilidad_modo:"):
                    etiquetado=("barajar_carta_coste_dos" if modo=="barajar" else "buscar_aliado_al_hacer_dano")
                    s=SesionAgente(g,g.quien_decide(),sombra=False,laboratorio_doble=True)
                    vista=s.observar()
                    op=next(o for o in vista["opciones"] if o.get("modo")==etiquetado)
                    assert request(s,vista,id_manual=op["id"])["tipo"]=="aplicada"
                    assert request(s,vista,id_manual=op["id"])["tipo"]=="rechazada"
                    continue
                elif p.clave.startswith("habilidad_objetivo:") and objetivo is not None:
                    a=next(x for x in acc if x.uids==(objetivo.uid,))
                elif p.clave.startswith("buscar:"):
                    a=next(x for x in acc if x.uids==(candidato.uid,))
                else:raise AssertionError((p.clave,acc))
                aplicar(g,a)
            else:raise AssertionError("No termino el efecto al hacer dano")
            r.append(dict(j=j,modo=modo,objetivo_a_castillo=None if objetivo is None else objetivo.zona is Z.CASTILLO,
                          candidato_a_mano=candidato.zona is Z.MANO,ventanas=detalle,
                          diferencia_mano=len(g.state.jugadores[j].mano)-prev[0],
                          cambio_castillo_rival=len(g.state.jugadores[1-j].castillo)-prev[1]))
    
    return r

class DaikaijuRamasCombate(unittest.TestCase):
    def test_dano_desencadena_ambas_ramas_legales_y_prueba_controles(self):
        data=casos()
        self.assertEqual(len(data),8)
        for x in data:
            with self.subTest(j=x["j"],modo=x["modo"]):
                m=x["modo"]
                if m=="barajar":
                    self.assertTrue(x["objetivo_a_castillo"])
                    self.assertFalse(x["candidato_a_mano"])
                    self.assertEqual(x["cambio_castillo_rival"],1)
                elif m in ("buscar","sin_objetivo"):
                    self.assertTrue(x["candidato_a_mano"])
                    self.assertEqual(x["diferencia_mano"],1)
                    self.assertEqual(x["cambio_castillo_rival"],0)
                else:
                    self.assertFalse(x["objetivo_a_castillo"])
                    self.assertFalse(x["candidato_a_mano"])
                    self.assertEqual(x["ventanas"],[])
                if m in ("barajar","buscar"):
                    self.assertIn(["barajar","buscar"],[v[1] for v in x["ventanas"]])
                    self.assertTrue(any(set(v[2])=={"barajar_carta_coste_dos","buscar_aliado_al_hacer_dano"} for v in x["ventanas"]))
