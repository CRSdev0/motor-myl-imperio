"""Permanent Onyria regression for public entry/search caps and playable mode.
The same actual API paths as CONTDv2 and ACT18, not external receipt replay.
Fixture removal from hand and prior public count isolate preconditions.
"""
import unittest
from test_auditoria_onyria_dhampir_eistibus_v1 import (
    escena, poner, actos, elegir, abrir, route, resp, A, Z, N, TT, Action,
    GameError, E, MarcoHabilidad, proyectar_asiento,
)

def dagon_stego(j,n,allowed):
    g=escena(j,oro=10,otro=3)
    poner(1-j,3163,Z.LINEA_DEFENSA,N)
    count=lambda:g.state.entradas_no_oro_por_jugador_turno.get((g.state.turno,j),0)
    cs=[poner(j,k,Z.MANO,N) for k in (3081,3018,3265)]
    extra=poner(j,3081,Z.MANO,N)
    how=2 if allowed else 3
    for c in cs[:how]:
        abrir(g,c); route(g)
    assert count()==how and all(c.zona.en_juego for c in cs[:how])
    x=poner(j,n,Z.CEMENTERIO,N)
    pay=poner(j,3306,Z.MANO,N)
    poner(j,3042,Z.LINEA_DEFENSA,N)
    aa=actos(g,x.uid,A.ACTIVAR_HABILIDAD)
    assert bool(aa) is allowed
    if allowed:
        p=len(g.state.jugadores[j].oro_pagado)
        elegir(g,next((a for a in aa if pay.uid in a.uids),aa[0]))
        route(g,prefs=(pay.uid,))
        assert pay.zona is Z.CEMENTERIO and x.zona.en_juego
        assert len(g.state.jugadores[j].oro_pagado)==p
    else:
        def sig():return E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events),g._criterio_secuencia_accion
        before=sig()
        try:g.aplicar(Action.habilidad(x.uid,0,seleccion=(pay.uid,)))
        except (GameError,ValueError):pass
        else:raise AssertionError("Stegosaurus ofrecido/aceptado con cupo agotado")
        assert sig()==before and pay.zona is Z.MANO and x.zona is Z.CEMENTERIO
    assert count()==3 and not actos(g,extra.uid,A.JUGAR_CARTA)

def root(g,c,key,mode=None):
    ds=g._activadas_de(c);ids=[i for i,d in enumerate(ds) if d.get("clave")==key and (mode is None or d.get("opcion")==mode)]
    return ids,[a for a in actos(g,c.uid,A.ACTIVAR_HABILIDAD) if (a.objetivo or 0) in ids]
def h(g,c):return isinstance(resp(g),MarcoHabilidad) and resp(g).fuente==c.uid
def caps(g,c):return {x["uid"] for x in resp(g).objetivos if "uid" in x} if h(g,c) else set()
def hand(g,j):return len(g.state.jugadores[j].mano)
def gold(g,j):return len(g.state.jugadores[j].reserva_oro)
def start(g,c,key,mode=None,prefs=()):
    i,aa=root(g,c,key,mode)
    if not aa:return False
    a=max(aa,key=lambda x:sum(q in prefs for q in x.uids))
    elegir(g,a);return True
def wash(j,kind):
    r=1-j;g=escena(j,oro=2,otro=4);f=poner(j,3377,Z.LINEA_DEFENSA,N)
    same=poner(j,3377,Z.MANO,N);a=poner(j,3128,Z.MANO,N);b=poner(j,3306,Z.MANO,N)
    key="activada:general_washington_juega_aliado_o_arma"
    if kind=="sin_candidato":
        g.state.mover(a,Z.CEMENTERIO,razon="fixture_solo_mismo_nombre_y_oro_en_mano")
        return {"oferta_mano":bool(root(g,f,key,"desde_mano")[1]),"destino_cem_legal":bool(root(g,f,key,"desde_cementerio")[1])}
    if not start(g,f,key,"desde_mano"):return {"oferta":False}
    hst=route(g,before=lambda u:h(u,f));p=gold(g,j)
    d={"oferta":True,"D":h(g,f),"privada_D":not caps(g,f) and a.uid not in proyectar_asiento(g,r).por_uid}
    if kind=="cambia":
        g.state.mover(a,Z.CEMENTERIO,razon="fixture_mano_privada_cambia_D")
        a=poner(j,3128,Z.MANO,N)
    hst+=route(g,prefs=(a.uid,))
    d.update(entra=a.zona.en_juego,oro_final=gold(g,j)==p,mismo_nombre_intacto=same.zona is Z.MANO,oro_intacto=b.zona is Z.MANO,no_repite=not root(g,f,key)[1],pasos=hst)
    return d

def mancha(j,kind):
    r=1-j;g=escena(j);f=poner(j,3366,Z.LINEA_APOYO,N)
    a=poner(r,3018,Z.LINEA_DEFENSA,N);b=poner(r,3023,Z.LINEA_DEFENSA,N);alt=poner(r,3265,Z.LINEA_DEFENSA,N)
    poner(r,4096,Z.RESERVA_ORO,TT);g.registrar_busqueda(j,2 if kind=="agotado" else 1)
    wanted=poner(j,3018,Z.CASTILLO,N);key="activada:la_mancha_baraja_o_busca"
    d={"buscar":bool(root(g,f,key,"buscar_carta")[1]),"barajar":bool(root(g,f,key,"barajar_oponentes_suma_3")[1])}
    if kind=="agotado":
        if not start(g,f,key,"barajar_oponentes_suma_3"):return d
        p=route(g,prefs=(a.uid,b.uid),before=lambda u:h(u,f));d["captura"]=caps(g,f)=={a.uid,b.uid};p+=route(g,prefs=(alt.uid,))
        d.update(barajadas=a.zona is Z.CASTILLO and b.zona is Z.CASTILLO,otra_intacta=alt.zona.en_juego,cupo=g.busquedas_de_jugador(j),pasos=p)
    else:
        if not start(g,f,key,"buscar_carta"):return d
        p=route(g,before=lambda u:h(u,f));d["captura_privada"]=caps(g,f)==set()
        p+=route(g,prefs=(wanted.uid,));d.update(buscada=wanted.zona is Z.MANO,otra_intacta=alt.zona.en_juego,cupo=g.busquedas_de_jugador(j),pasos=p)
    return d


class TestOnyriaOfertasCupo(unittest.TestCase):
    def check_fields(self,got,expected):
        for k,v in expected.items():self.assertEqual(got.get(k),v,k)
    def test_dagon_stegosaurus(self):
        for j in (0,1):
            for n in (3121,3220):
                for allowed in (False,True):
                    with self.subTest(j=j,n=n,allowed=allowed):dagon_stego(j,n,allowed)
    def test_washington_mano(self):
        for j in (0,1):
            for kind in ("normal","cambia","sin_candidato"):
                with self.subTest(j=j,kind=kind):
                    expected=({"oferta_mano":False,"destino_cem_legal":True} if kind=="sin_candidato" else
                              {"oferta":True,"D":True,"privada_D":True,"entra":True,"oro_final":True,
                               "mismo_nombre_intacto":True,"oro_intacto":True,"no_repite":True})
                    self.check_fields(wash(j,kind),expected)
    def test_mancha_terminal(self):
        for j in (0,1):
            for kind in ("agotado","ultimo"):
                with self.subTest(j=j,kind=kind):
                    expected={"buscar":kind=="ultimo","barajar":True,"otra_intacta":True,"cupo":2}
                    expected.update({"captura":True,"barajadas":True} if kind=="agotado" else
                                    {"captura_privada":True,"buscada":True})
                    self.check_fields(mancha(j,kind),expected)