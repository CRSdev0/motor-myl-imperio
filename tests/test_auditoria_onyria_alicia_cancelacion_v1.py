"""Portable C25 cancellation vs source immunity.
DAR April 2026 glossary Cancelar: targets ability, not source. No ruling
claimed for unrelated continuous restrictions; exact ONY prints only.
Danza independently resolves Buscar without retargeting protected Ally.
"""
import unittest
from test_auditoria_onyria_dhampir_eistibus_v1 import (
    escena, poner, actos, elegir, abrir, pend, resp, route, E, Z, A, Action, N, TT, invalida)
from myl.engine.marcos import MarcoJugada, MarcoHabilidad
def sig(g):return E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events)
def f(g,c):return g.fuerza_efectiva(c)
def dj(g,c,j):
    m=resp(g);return isinstance(m,MarcoJugada) and m.uid==c.uid and g.quien_decide()==1-j and not m.en_e
def dh(g,c,j):
    m=resp(g);return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and g.quien_decide()==1-j and not m.en_e
def oro(j,n,z=Z.RESERVA_ORO):return [poner(j,3306,z,N) for _ in range(n)]
def sheut(j,n,less,fuente_n=3200):
    r=1-j;g=escena(r,oro=0,otro=0)
    s=poner(j,n,Z.MANO,N);q=poner(r,fuente_n,Z.LINEA_DEFENSA,N)
    x=poner(r,3018,Z.LINEA_DEFENSA,N)
    own=oro(j,1,Z.ORO_PAGADO);enemy=oro(r,2 if less else 1,Z.ORO_PAGADO)
    a=actos(g,q.uid,A.ACTIVAR_HABILIDAD)[0];elegir(g,a);route(g,prefs=(x.uid,),before=lambda gg:dh(gg,q,r))
    h=sig(g);ans={"D":dh(g,q,r),"coste":g.coste_efectivo(s,jugador=j)}
    if not ans["D"]:return ans
    aa=actos(g,s.uid,A.JUGAR_CARTA);ans.update(oferta=bool(aa),cancelable=g.puede_cancelar_marco(resp(g),s)[0],pura=h==sig(g))
    if not aa:
        ans["rechazo"]=invalida(g,Action.jugar(s.uid));return ans
    elegir(g,aa[0]);route(g,modes=("cancelar",),prefs=(q.uid,))
    ans.update(destierro=s.zona is Z.DESTIERRO,pagos_previos=all(x.zona is Z.ORO_PAGADO for x in own+enemy),
        cancelada=any(e.tipo=="habilidad_cancelada" and e.datos.get("fuente")==q.uid for e in g.log.events))
    return ans
def immune(j,n,mode):
    r=1-j;g=escena(j,oro=7,otro=5)
    assert n in (3020,3022) and mode=="impresa"
    c=poner(j,n,Z.MANO,N);target=poner(r,3018,Z.LINEA_DEFENSA,N);own=poner(j,3018,Z.MANO,N)
    t=poner(r,4009,Z.LINEA_DEFENSA);s=poner(r,4253,Z.MANO);pay=poner(r,3018,Z.MANO,N)
    q=actos(g,c.uid,A.JUGAR_CARTA);assert q
    h=sig(g);elegir(g,q[0]);route(g,before=lambda gg:dj(gg,c,j),cap=85)
    assert dj(g,c,j)
    aa=[a for a in actos(g,t.uid,A.ACTIVAR_HABILIDAD) if g._activadas_de(t)[a.objetivo or 0].get("clave")=="act:tenshi_z_barajar_anular"]
    protected=n in (3020,3022) or mode=="arma_jugada"
    ans={"anulable":g.puede_anular_marco(resp(g),t)[0],"anula_oferta":bool(aa),"D_jugada":True}
    if protected:
        # Actual response source has hand payment and correct timing;
        # its absence is crosschecked with authoritative pure rejection.
        idx=next(i for i,x in enumerate(g._activadas_de(t)) if x.get("clave")=="act:tenshi_z_barajar_anular")
        ans["anula_rechazo"]=invalida(g,Action.habilidad(t.uid,idx,seleccion=(pay.uid,)))
    route(g,prefs=(own.uid,target.uid),modes=("barajar","si","1"),before=lambda gg:dh(gg,c,j),cap=95)
    ans["D_habilidad"]=dh(g,c,j)
    if not ans["D_habilidad"]:return ans
    bb=actos(g,s.uid,A.JUGAR_CARTA);ans.update(cancelable=g.puede_cancelar_marco(resp(g),s)[0],cancelar_oferta=bool(bb))
    if protected:ans["cancelar_rechazo"]=invalida(g,Action.jugar(s.uid))
    elif bb:elegir(g,bb[0])
    route(g,prefs=(own.uid,target.uid),modes=("cancelar","barajar"),cap=95)
    ans["fuente_en_juego"]=c.zona.en_juego
    ans["respuesta_pago_intacto"]=pay.zona is Z.MANO
    ans["sheut_desterrada"]=s.zona is Z.DESTIERRO
    return ans
def alicia_immune(j,n):
    r=1-j;g=escena(r,oro=8,otro=6)
    f=poner(j,n,Z.LINEA_DEFENSA,N);decoy=poner(j,3200,Z.LINEA_DEFENSA,N)
    src=poner(r,3111,Z.MANO,N);gold=poner(r,3306,Z.CASTILLO,N)
    # A legal choice of a protected target is possible because the separate
    # Buscar Oro is still executable (ECL-007 Q2). Verify target capture;
    # after D no retarget to another valid Ally.
    abrir(g,src,obj=f)
    route(g,prefs=(f.uid,),before=lambda gg:isinstance(resp(gg),MarcoJugada) and resp(gg).uid==src.uid,cap=65)
    m=resp(g);assert isinstance(m,MarcoJugada) and m.uid==src.uid
    captured=any(o.get("uid")==f.uid for o in m.objetivos)
    route(g,prefs=(gold.uid,),cap=65)
    return {"captura_protegida":captured,"alicia_intacta":f.zona.en_juego,"decoy_intacto":decoy.zona.en_juego,"oro_buscado":gold.zona is Z.MANO}


class TestAuditoriaOnyriaAliciaCancelacion(unittest.TestCase):
    def _check(self, actual, expected):
        for k,v in expected.items():
            self.assertIn(k,actual)
            self.assertEqual(actual[k],v,k)

    def test_alicia_cancelable_y_costo_exacto_8_subcasos(self):
        for j in (0,1):
            for source in (3007,3167):
                for less in (False,True):
                    with self.subTest(j=j,impresion=source,menos=less):
                        exp={"D":True,"coste":1-int(less),"oferta":less,"cancelable":True,"pura":True}
                        exp.update({"destierro":True,"pagos_previos":True,"cancelada":True} if less else {"rechazo":True})
                        self._check(sheut(j,3382,less,source),exp)

    def test_inmunidad_explicita_4_subcasos(self):
        # Printed No Anular / No Cancelar retains precedence.
        for j in (0,1):
            for n in (3020,3022):
                with self.subTest(j=j,impresion=n):
                    self._check(immune(j,n,"impresa"),{
                        "anulable":False,"anula_oferta":False,"D_jugada":True,
                        "D_habilidad":True,"cancelable":False,"cancelar_oferta":False,
                        "fuente_en_juego":True,"respuesta_pago_intacto":True,
                        "sheut_desterrada":False,"anula_rechazo":True,"cancelar_rechazo":True})

    def test_danza_conserva_proteccion_y_busca_4_subcasos(self):
        for j in (0,1):
            for n in (3007,3167):
                with self.subTest(j=j,impresion=n):
                    self._check(alicia_immune(j,n),{
                        "captura_protegida":True,"alicia_intacta":True,
                        "decoy_intacto":True,"oro_buscado":True})