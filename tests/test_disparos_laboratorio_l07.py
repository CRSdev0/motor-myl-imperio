"""Sondas independientes del diario de una partida previa."""
import json
import unittest
from myl.agentes.contrato import SesionAgente,codificar
from myl.engine import Action,ActionType as A,GameError,Zone as Z
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas
from tools.laboratorio_ia_doble import _familia,vista_para_actor


def abrir(j,num):
    g=escena(j);g.modo_ventana_respuesta="siempre"
    propia=poner(g,j,num,Z.MANO)
    for k in (0,1):
        for _ in range(4):g.state.oro_de_prueba(k)
        for n in (2018,4071,4066,4003,4050,4053,4286,1048,1229,4009):
            poner(g,k,n,Z.CASTILLO)
        for n in (1048,2018,4071):
            poner(g,k,n,Z.MANO)
    aplicar(g,ofertas(g,propia)[0])
    for _ in range(30):
        if g.elecciones and g.elecciones[0].parametro=="declaracion_disparadores":
            return g,propia
        assert g.elecciones and g.elecciones[0].tipo.value=="respuesta"
        aplicar(g,Action.no_responder())
    raise AssertionError("declaracion optional ausente")


def sesion(g,j,lab=True):
    return SesionAgente(g,j,sombra=False,laboratorio_doble=lab)


def request(s,d,modo=None,id_manual=None):
    if id_manual is None:
        id_manual=next(v["id"] for v in d["opciones"] if v["modo"]==modo)
    req=dict(v=1,tipo="elegir",id=id_manual,
             **{k:d[k] for k in ("partida","asiento","decision","revision")})
    return json.loads(s.jsonl(codificar(req)))


class DeclararOpcionalLab(unittest.TestCase):
    def test_oferta_y_aceptacion_reales_separadas(self):
        for j,num in [(0,90),(1,4067),(0,4075),(1,131)]:
            with self.subTest(j=j,num=num):
                g,c=abrir(j,num)
                ses=sesion(g,j)
                d=ses.observar()
                self.assertEqual(d["alcance"],"laboratorio_disparo_opcional")
                self.assertEqual(d["eleccion"]["momento"],"antes_de_objetivos_y_costes")
                self.assertEqual({o["modo"] for o in d["opciones"]},{"aceptar","declinar"})
                f=_familia(g,d);self.assertEqual(f,"disparo_opcional")
                v=vista_para_actor(d,11,f)
                self.assertEqual(len(v["opciones"]),2)
                self.assertNotIn("mano",v["jugadores_visibles"][1-j])
                antes=(g.rng.getstate(),len(g.log.events),len(g.state.jugadores[j].mano))
                self.assertEqual(request(sesion(g,1-j),d,"aceptar")["tipo"],"rechazada")
                self.assertEqual(request(ses,d,id_manual="ajena")["tipo"],"rechazada")
                self.assertEqual(antes,(g.rng.getstate(),len(g.log.events),len(g.state.jugadores[j].mano)))
                self.assertEqual(request(ses,d,"aceptar")["tipo"],"aplicada")
                self.assertEqual(request(ses,d,"aceptar")["tipo"],"rechazada")
                self.assertIs(c.zona,Z.LINEA_DEFENSA)

    def test_declinar_no_paga_ni_busca(self):
        for j,num in [(1,90),(0,4067),(1,4075),(0,131)]:
            with self.subTest(j=j,num=num):
                g,c=abrir(j,num);s=sesion(g,j);v=s.observar()
                antes=(g.rng.getstate(),len(g.state.jugadores[j].mano),
                       len(g.state.jugadores[j].castillo),len(g.state.jugadores[j].oro_pagado))
                init=len(g.log.events)
                self.assertEqual(request(s,v,"declinar")["tipo"],"aplicada")
                self.assertEqual(antes,(g.rng.getstate(),len(g.state.jugadores[j].mano),
                      len(g.state.jugadores[j].castillo),len(g.state.jugadores[j].oro_pagado)))
                self.assertFalse(any(e.tipo=="buscar_resuelto" for e in g.log.events[init:]))

    def test_fuente_y_copia_y_ocultas(self):
        g,c=abrir(0,90);p=g.elecciones[0]
        def normaliza(v):
            return {**{k:v[k] for k in ("tipo","alcance","vista","eleccion")},
                    "opciones":[{k:y for k,y in x.items() if k!="id"} for x in v["opciones"]]}
        orig=normaliza(sesion(g,0).observar())
        r=g.state.jugadores[1]
        r.mano.reverse()
        x=r.mano.pop()
        pcast=r.castillo
        y=pcast.pop()
        pcast.append(x);x.zona=Z.CASTILLO
        r.mano.append(y);y.zona=Z.MANO
        pcast.rotate(2)
        self.assertEqual(orig,normaliza(sesion(g,0).observar()))
        self.assertEqual(sesion(g,1).observar()["tipo"],"espera")
        self.assertEqual(sesion(g,0,False).observar()["tipo"],"espera")
        forja=p.declaracion_etb_propio
        self.assertIsNotNone(forja)
        p.declaracion_etb_propio=(*forja[:2],"no es su copia",forja[3])
        self.assertEqual(sesion(g,0).observar()["tipo"],"espera")
        p.declaracion_etb_propio=(*forja[:3],"no es su impresion")
        self.assertEqual(sesion(g,0).observar()["tipo"],"espera")
        p.declaracion_etb_propio=forja
        g.state.mover(c,Z.CEMENTERIO,razon="fixture_sale_antes_de_aceptar")
        self.assertEqual(sesion(g,0).observar()["tipo"],"espera")

if __name__=="__main__":
    unittest.main()
