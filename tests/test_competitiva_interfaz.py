from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
import json
from myl.agentes.contrato import SesionAgente, codificar
from myl.bot.politica_piloto import elegir_accion_piloto
from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine.marcos import MarcoHabilidad, MarcoJugada
from tools.laboratorio_ia_doble import vista_para_actor, _familia
from tests.test_titanes_pulso_mixto import escena, poner, ofertas, aplicar

def fig(g,c):
    return str(g.db.get(c.def_id).numero).lstrip("0")
def partida(j):
    g=escena(j)
    g.modo_ventana_respuesta="siempre"
    for k in (0,1):
        for num in (1048,227,2018,4009,4142,4273,4286,1232):
            poner(g,k,num,Z.CASTILLO)
        poner(g,k,2018,Z.MANO)
        for _ in range(3): g.state.oro_de_prueba(k)
    return g

def marco(g):
    return g._marco_por_id(g.elecciones[0].marco) if g.elecciones else None

def vista(g):
    j=g.quien_decide()
    s=SesionAgente(g,j,sombra=False,laboratorio_doble=True)
    d=json.loads(s.jsonl(codificar({"v":1,"tipo":"observar"})))
    p=vista_para_actor(d,21,_familia(g,d) or "otra") if d["tipo"]=="decision" else d
    return s,d,p

def responder(s,d,item):
    req={"v":1,"tipo":"elegir","id":item["id"],**{k:d[k] for k in ("partida","asiento","decision","revision")}}
    return json.loads(s.jsonl(codificar(req)))

def elegir(g, pred):
    s,d,p=vista(g)
    q=next((x for x in p.get("opciones",[]) if pred(x)),None)
    assert q is not None,p
    assert responder(s,d,q)["tipo"]=="aplicada"
    return q

def hasta(g, pred):
    for _ in range(12):
        p=g.elecciones[0] if g.elecciones else None
        if pred(p): return p
        assert p is not None and p.tipo.value=="respuesta", (p.clave if p else None, g.state.tp.name)
        aplicar(g,Action.no_responder())
    raise AssertionError("no aparece selector")

def normalizar(p):
    return {**{k:v for k,v in p.items() if k!="partida"},
            "opciones":[{k:v for k,v in q.items() if k!="id"} for q in p.get("opciones",())]}

def sin_fuga(g,p,excluir=()):
    j=g.quien_decide()
    r=g.state.jugadores[1-j]
    a=next(c for c in r.mano if c.uid not in excluir)
    b=next(c for c in r.castillo if c.uid not in excluir)
    i,k=r.mano.index(a),r.castillo.index(b)
    r.mano[i],r.castillo[k]=b,a
    a.zona,b.zona=Z.CASTILLO,Z.MANO
    r.castillo.rotate(3)
    assert normalizar(p)==normalizar(vista(g)[2])
    assert SesionAgente(g,1-j,sombra=False,laboratorio_doble=True).observar()["tipo"]=="espera"

def ref(g,c,p):
    return next(x["ref"] for row in p["jugadores_visibles"]
                for x in (*row["mesa"],*row.get("mano",[]))
                if str(x.get("numero","")).lstrip("0")==fig(g,c) and x["dueno"]==c.owner)

def jugar(g,j,n):
    c=poner(g,j,n,Z.MANO)
    aplicar(g,ofertas(g,c)[0])
    return c

class InterfazCompetitiva(unittest.TestCase):
    def test_eresh_en_dos_asientos(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                c=poner(g,j,4273,Z.LINEA_DEFENSA)
                poner(g,j,1232,Z.CEMENTERIO);poner(g,1-j,4009,Z.CEMENTERIO)
                target=poner(g,1-j,3026,Z.LINEA_DEFENSA)
                self.assertEqual(len([a for a in g.acciones_legales() if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==c.uid]),2)
                _,_,p=vista(g); sin_fuga(g,p)
                r=ref(g,c,p)
                self.assertEqual({q["modo"] for q in p["opciones"] if q.get("carta")==r}, 
                                 {"eresh_desterrar_coste_hasta_uno","eresh_repartir_dos_cementerios"})
                elegir(g,lambda q:q.get("modo")=="eresh_desterrar_coste_hasta_uno")
                if g.elecciones[0].tipo.value=="cartas":
                    p=vista(g)[2];t=ref(g,target,p)
                    elegir(g,lambda q:q.get("cartas")==[t])

    def test_lucy_primero_declinar_y_despues_aceptar(self):
        for j in (0,1):
            for aceptar in (False,True):
                with self.subTest(j=j,aceptar=aceptar):
                    g=partida(j)
                    target=poner(g,1-j,4273,Z.LINEA_DEFENSA)
                    lucy=jugar(g,j,1073)
                    p= hasta(g,lambda p:p and p.parametro=="declaracion_disparadores")
                    self.assertEqual(len(g.acciones_legales()),2)
                    s,d,v=vista(g); sin_fuga(g,v)
                    self.assertEqual({q["modo"] for q in v["opciones"]},{"aceptar","declinar"})
                    elegir(g,lambda q:q.get("modo")==("aceptar" if aceptar else "declinar"))
                    if not aceptar:
                        self.assertIs(target.zona,Z.LINEA_DEFENSA)
                        self.assertEqual(target.controller,1-j)
                        self.assertFalse(any(p.parametro=="objetivo" for p in g.elecciones))
                        continue
                    if g.elecciones[0].tipo.value=="cartas":
                        p=vista(g)[2];r=ref(g,target,p)
                        elegir(g,lambda q:q.get("cartas")==[r])
                    hasta(g,lambda p:isinstance(marco(g),MarcoHabilidad) and marco(g).clave=="etb:lucy_convierte_sombra_y_controla")
                    _,_,p=vista(g); sin_fuga(g,p)
                    self.assertEqual(p["responde_a"]["objetivos_publicos"],[ref(g,target,p)])

    def test_prisionero_publica_objetivo(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                target=poner(g,1-j,4273,Z.LINEA_DEFENSA)
                poner(g,1-j,3026,Z.LINEA_DEFENSA)
                pr=jugar(g,j,1044)
                if g.elecciones[0].tipo.value=="cartas":
                    p=vista(g)[2];r=ref(g,target,p)
                    elegir(g,lambda q:q.get("cartas")==[r])
                hasta(g,lambda p:isinstance(marco(g),MarcoJugada) and marco(g).uid==pr.uid)
                _,_,p=vista(g);sin_fuga(g,p,(pr.uid,))
                self.assertEqual(p["responde_a"]["objetivos_publicos"],[ref(g,target,p)])

    def test_karnstein_manual_y_pasar_fallback(self):
        import random
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                k=poner(g,j,1205,Z.LINEA_APOYO)
                so=jugar(g,j,1042)
                hasta(g,lambda p:p and any(x.tipo is A.ACTIVAR_HABILIDAD and x.uid==k.uid
                                          for x in g.acciones_legales()))
                legal=g.acciones_legales()
                pp=vista(g)[2];sin_fuga(g,pp,(so.uid,))
                self.assertEqual((all(elegir_accion_piloto(g,legal,random.Random(s)).uid!=k.uid
                                      for s in range(32)),
                                  "karnstein_destruir_anular" in {q.get("modo") for q in pp["opciones"]}),
                                 (True,True))
                elegir(g,lambda q:q.get("modo")=="karnstein_destruir_anular")
                self.assertIs(k.zona,Z.CEMENTERIO)

    def test_conde_manual_fuente_y_disparo_eresh(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                cono=poner(g,1-j,3026,Z.LINEA_DEFENSA)
                e=poner(g,j,4273,Z.LINEA_DEFENSA)
                pr=jugar(g,j,1044)
                if g.elecciones[0].tipo.value=="cartas":
                    p=vista(g)[2];r=ref(g,cono,p)
                    elegir(g,lambda q:q.get("cartas")==[r])
                hasta(g,lambda p:p and any(x.tipo is A.ACTIVAR_HABILIDAD and x.uid==cono.uid
                                          for x in g.acciones_legales()))
                pp=vista(g)[2];sin_fuga(g,pp,(pr.uid,))
                self.assertIn("conde_desterrar_anular",{q.get("modo") for q in pp["opciones"]})
                elegir(g,lambda q:q.get("modo")=="conde_desterrar_anular")
                self.assertIs(cono.zona,Z.DESTIERRO)
                hasta(g,lambda p:isinstance(marco(g),MarcoHabilidad) and marco(g).fuente==e.uid)
                p=vista(g)[2];sin_fuga(g,p,(pr.uid,))
                self.assertEqual(p["responde_a"]["fuente"],ref(g,e,p))
                hasta(g,lambda p:isinstance(marco(g),MarcoHabilidad) and marco(g).fuente==cono.uid)
                p=vista(g)[2];sin_fuga(g,p,(pr.uid,))
                self.assertEqual(p["responde_a"]["fuente"],ref(g,cono,p))

    def test_demeter_finalidad(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                de=poner(g,j,1049,Z.RESERVA_ORO)
                poner(g,1-j,4273,Z.LINEA_DEFENSA);poner(g,1-j,3026,Z.LINEA_DEFENSA)
                act=next(a for a in g.acciones_legales() if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==de.uid)
                aplicar(g,act)
                p=vista(g)[2];sin_fuga(g,p)
                self.assertEqual(p["eleccion"]["operacion"],"aliado_que_debe_bloquear_si_puede")

    def test_torre_presupuesto(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                poner(g,1-j,4273,Z.LINEA_DEFENSA);poner(g,1-j,3026,Z.LINEA_DEFENSA)
                poner(g,1-j,4009,Z.LINEA_DEFENSA)
                torre=jugar(g,j,252)
                hasta(g,lambda p:p and p.parametro=="objetivo")
                p=vista(g)[2];sin_fuga(g,p)
                ctx=p["eleccion"]
                self.assertEqual(ctx["presupuesto_coste"]["maximo"],4)
                self.assertEqual(ctx["presupuesto_coste"]["seleccionado"],0)
                q=next(q for q in p["opciones"] if q.get("cartas") and
                       ctx["presupuesto_coste"]["coste_segun_motor"].get(q["cartas"][0],0)>0)
                elegir(g,lambda x:x.get("cartas")==q["cartas"])
                p=vista(g)[2]
                self.assertGreater(p["eleccion"]["presupuesto_coste"]["seleccionado"],0)

    def test_karnstein_rival_sigue_opcional_y_piloto_sigue_elegible(self):
        import random
        from myl.engine import TP
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                k=poner(g,j,1205,Z.LINEA_APOYO)
                poner(g,1-j,1072,Z.LINEA_DEFENSA)
                poner(g,j,1072,Z.LINEA_DEFENSA)
                g.state.tp=TP.GUERRA_TALISMANES
                g.state.prioridad=1-j
                otro=jugar(g,1-j,3030)
                if g.elecciones[0].tipo.value=="cartas":
                    p=vista(g)[2]
                    elegir(g,lambda q:q.get("tipo")=="elegir_cartas" and q.get("cartas"))
                hasta(g,lambda p:p and any(x.tipo is A.ACTIVAR_HABILIDAD and x.uid==k.uid
                                          for x in g.acciones_legales()))
                legal=g.acciones_legales()
                self.assertTrue(any(a.tipo is A.NO_RESPONDER for a in legal))
                self.assertTrue(any(elegir_accion_piloto(g,legal,random.Random(s)).uid==k.uid
                                    for s in range(32)))
                elegir(g,lambda q:q.get("modo")=="karnstein_destruir_anular")
                self.assertIs(k.zona,Z.CEMENTERIO)
    def test_eresh_segundo_modo_y_mismo_limite(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                c=poner(g,j,4273,Z.LINEA_DEFENSA)
                uno=poner(g,j,1232,Z.CEMENTERIO)
                dos=poner(g,1-j,4009,Z.CEMENTERIO)
                poner(g,1-j,3026,Z.LINEA_DEFENSA)
                elegir(g,lambda q:q.get("modo")=="eresh_repartir_dos_cementerios")
                for _ in range(18):
                    if not g.elecciones:
                        break
                    p=g.elecciones[0]
                    acts=g.acciones_legales()
                    if p.tipo.value=="respuesta":
                        aplicar(g,Action.no_responder())
                    elif p.tipo.value=="opcion":
                        elegir(g,lambda q:q.get("modo")=="reparto_ereshkigal"
                               and (q["barajar"],q["desterrar"])==(1,1))
                    else:
                        elegir(g,lambda q:q.get("tipo")=="elegir_cartas" and (
                            q.get("cartas") or not any(a.uids for a in acts)))
                self.assertFalse(g.elecciones)
                self.assertEqual(sum(x.zona is not Z.CEMENTERIO for x in (uno,dos)),2)
                self.assertFalse(any(a.tipo is A.ACTIVAR_HABILIDAD and a.uid==c.uid
                                     for a in g.acciones_legales()))


if __name__=="__main__":
    unittest.main(verbosity=2)
