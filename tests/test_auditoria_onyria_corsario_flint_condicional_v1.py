"""Same native choices, no bridge; fast conditional windows versus always.
Independent final-state rules plus pair equality, not equivalence alone.
Arpon seeds attack history and enters real automatic final phase (not a full combat test).
Cthulhu only LAB, stable count. No fixture counter in no-response cases.
"""
from test_auditoria_onyria_dhampir_eistibus_v1 import (Caso, escena, poner, actos, elegir, abrir, pend, stage, resp, route, act, E, S, Z, A, Action, TP, V, N, TT, invalida)

from myl.engine.marcos import MarcoHabilidad


def apply(g,a):
    assert a in g.acciones_legales(g.quien_decide()), (a.tipo,g.state.tp)
    g.aplicar(a)


def actions(g,c,t):return [a for a in g.acciones_legales(g.quien_decide()) if a.tipo is t and a.uid==c.uid]


def choose_active(g,c,key,mode=None):
    ds=g._activadas_de(c)
    return [a for a in actions(g,c,A.ACTIVAR_HABILIDAD) if ds[0 if a.objetivo is None else a.objetivo].get('clave')==key
            and (mode is None or ds[0 if a.objetivo is None else a.objetivo].get('opcion')==mode)]


def drive(g,prefs=(),modes=(),by_slot=None,counter=None,source=None):
    """Only pending choices, exact selection preferences per named public slot.
    Track actual non-pass offers separately from empty response windows."""
    hist=[];used=False
    for _ in range(110):
        if not g.elecciones:return hist,used
        e=g.elecciones[0];aa=g.acciones_legales(g.quien_decide());kind=e.tipo.value
        row={'tipo':kind,'clave':e.clave}
        if kind=='respuesta':
            m=g._marco_por_id(e.marco)
            nonpass=[x for x in aa if x.tipo is not A.NO_RESPONDER]
            row['ofertas']=len(nonpass)
            row['fuente']=getattr(m,'clave',None)
            cand=[x for x in nonpass if counter is not None and x.uid==counter.uid]
            if isinstance(m,MarcoHabilidad) and source is not None and m.fuente==source.uid and cand and not used:
                a=cand[0];used=True
            else:a=Action.no_responder()
        elif kind=='opcion':
            opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION]
            a=next((x for k in modes for x in opts if x.eleccion==k),opts[0]);row['modo']=a.eleccion
        elif kind=='orden':a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
        elif kind=='cartas':
            cards=[x for x in aa if x.tipo is A.ELEGIR_CARTAS];assert cards
            wanted=prefs
            if by_slot:
                for frag,v in by_slot.items():
                    if frag in e.clave:wanted=v;break
            rank={u:i for i,u in enumerate(wanted)}
            if e.parametro in ('declaracion_disparadores','declaracion_salida'):a=max(cards,key=lambda x:len(x.uids))
            else:a=max(cards,key=lambda x:(sum(u in rank for u in x.uids),-sum(rank.get(u,100) for u in x.uids),-len(x.uids)))
            row['n']=len(a.uids)
        else:raise AssertionError((kind,e.clave))
        hist.append(row);apply(g,a)
    raise AssertionError('continuaciones excedidas')


def totals(g,j):return len(g.state.jugadores[j].oro_pagado)
def moved(g,c,de,a):return sum(e.tipo=='mover' and e.datos.get('carta')==c.uid and e.datos.get('de')==de.value and e.datos.get('a')==a.value for e in g.log.events)


def play(j,n,k,siempre):
    r=1-j;g=escena(j,oro=8,otro=5,siempre=siempre);dp={};ctrl=False
    if k in ('flint','flint_signo','flint_mano'):
        if k=='flint_mano':
            m=poner(j,3057,Z.LINEA_DEFENSA,N);f=poner(j,n,Z.MANO,N);a=actions(g,m,A.ACTIVAR_HABILIDAD)[0]
        else:
            m=poner(j,3097,Z.MANO,N);f=poner(j,n,Z.CASTILLO,N);t=poner(j,3057,Z.CASTILLO,N)
            deck=g.state.jugadores[j].castillo
            for c in (t,f):deck.remove(c);deck.appendleft(c)
            a=actions(g,m,A.JUGAR_CARTA)[0]
        own=[poner(j,3040,Z.CEMENTERIO,N) for _ in range(3)];riv=[poner(r,3040,Z.CEMENTERIO,N) for _ in range(3)]
        # Real Signo activation in Flint D; earlier eligible roots deliberately pass.
        counter=poner(r,4057,Z.RESERVA_ORO,TT) if k=='flint_signo' else None
        apply(g,a);h,ctrl=drive(g,prefs=(f.uid,*(x.uid for x in riv[:2])),modes=('rival','si','aceptar'),counter=counter,source=f)
        dp={'resultado':sum(x.zona is Z.DESTIERRO for x in riv[:2]),'excedente':riv[2].zona is Z.CEMENTERIO,
            'otro':all(x.zona is Z.CEMENTERIO for x in own),'fuente':f.zona is Z.MANO,'modo':any(x.get('modo')=='rival' for x in h)}
    elif k=='roxton':
        f=poner(j,n,Z.LINEA_DEFENSA,N);a,b=[poner(j,3012,Z.CEMENTERIO,N) for _ in range(2)]
        wrong=poner(r,3012,Z.CEMENTERIO,N);bad=poner(j,3029,Z.CEMENTERIO,N)
        key='activada:lord_john_roxton_armas'
        apply(g,choose_active(g,f,key,'subir_arma')[0]);h,ctrl=drive(g,prefs=(a.uid,))
        dp={'resultado':a.zona is Z.MANO,'excedente':b.zona is Z.CEMENTERIO,'otro':wrong.zona is Z.CEMENTERIO and bad.zona is Z.CEMENTERIO,
            'no_repite':not choose_active(g,f,key,'subir_arma')}
    elif k=='cheshire_puertas':
        f=poner(j,3054,Z.MANO,N);t=poner(j,3343,Z.CEMENTERIO,N)
        gold=totals(g,j);apply(g,actions(g,f,A.JUGAR_CARTA)[0]);h,ctrl=drive(g,prefs=(t.uid,),modes=('cementerio','si','normal'))
        dp={'resultado':t.zona is Z.DESTIERRO,'fuente':f.zona.en_juego,'escudo':bool(g.state.jugadores[j].escudos_dano),'pago':totals(g,j)-gold}
    elif k=='ithaqua':
        f=poner(j,n,Z.MANO,N);a,b,w=[poner(r,3128,Z.LINEA_DEFENSA,N) for _ in range(3)]
        oro=poner(r,3016,Z.RESERVA_ORO,N);poner(j,3074,Z.LINEA_APOYO,N)
        gold=totals(g,j);apply(g,actions(g,f,A.JUGAR_CARTA)[0]);h,ctrl=drive(g,prefs=(a.uid,),by_slot={':segunda':(b.uid,)})
        dp={'resultado':a.zona is Z.CASTILLO and b.zona is Z.CASTILLO,'excedente':w.zona is Z.LINEA_DEFENSA,
            'oro_intacto':oro.zona is Z.RESERVA_ORO,'pago':totals(g,j)-gold,'coste':g.db.get(f.def_id).coste_oro,
            'segundo':any(x['clave'].endswith(':segunda') for x in h)}
    elif k=='cthulhu':
        f=poner(j,n,Z.LINEA_DEFENSA,N);poner(j,3018,Z.LINEA_DEFENSA,N)
        top=list(g.state.jugadores[r].castillo)[:2];own_top=list(g.state.jugadores[j].castillo)[:2]
        cs=[poner(j,3123,Z.CEMENTERIO,N) for _ in range(5)];others=[poner(r,3123,Z.CEMENTERIO,N) for _ in range(2)]
        key='activada:cthulhu_destierra_y_baraja_por_aliado';mode='castillo_rival__cem_propio'
        aa=choose_active(g,f,key,mode);assert aa,'modo declarado exacto ausente'
        apply(g,aa[0]);h,ctrl=drive(g,prefs=tuple(x.uid for x in cs[:2]),modes=('Castillo oponente','tu_cementerio',mode))
        dp={'resultado':all(x.zona is Z.DESTIERRO for x in top) and all(x.zona is Z.CASTILLO for x in cs[:2]),
            'excedente':all(x.zona is Z.CEMENTERIO for x in cs[2:]),'otro':all(x.zona is Z.CEMENTERIO for x in others) and all(x.zona is Z.CASTILLO for x in own_top),
            'no_repite':not choose_active(g,f,key)}
    elif k=='montanas':
        g.state.jugadores[j].castillo.clear();f=poner(j,n,Z.RESERVA_ORO,N)
        a,b,o=[poner(j,i,Z.CASTILLO,N) for i in (3128,3056,3016)]
        apply(g,actions(g,f,A.ACTIVAR_HABILIDAD)[0]);h,ctrl=drive(g,prefs=(a.uid,b.uid))
        dp={'resultado':a.zona is Z.MANO and b.zona is Z.MANO,'oro_intacto':o.zona is Z.CASTILLO,'fuente':f.zona is Z.CASTILLO}
    elif k=='ritual':
        f=poner(j,n,Z.MANO,N);a=poner(r,3223,Z.CEMENTERIO,N);b=poner(j,3223,Z.CEMENTERIO,N);w=poner(r,3223,Z.CEMENTERIO,N)
        gold=totals(g,j);mark=len(g.log.events);apply(g,actions(g,f,A.JUGAR_CARTA)[0]);h,ctrl=drive(g,by_slot={'ritual_barajar':(a.uid,),'ritual_desterrar':(b.uid,)})
        rr=[x for x in g.log.events[mark:] if x.tipo=='robar' and x.jugador==j]
        dp={'resultado':moved(g,a,Z.CEMENTERIO,Z.CASTILLO)==1 and b.zona is Z.DESTIERRO,'excedente':w.zona is Z.CEMENTERIO,
            'robo':len(rr)==1 and rr[0].datos.get('n')==1,'pago':totals(g,j)-gold,'fuente':f.zona is Z.CEMENTERIO}
    elif k=='arpon':
        f=poner(j,n,Z.LINEA_DEFENSA,N);host=poner(j,3007,Z.LINEA_DEFENSA,N);host.armas.append(f.uid)
        actor=poner(j,3007,Z.LINEA_DEFENSA,N);g.state.registrar_historial(j,'ataque',inst=actor)
        cs=[poner(j if i%2==0 else r,3306,Z.CEMENTERIO,N) for i in range(8)]
        g.state.tp=TP.INICIO_FASE_FINAL;g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        h,ctrl=drive(g,by_slot={'arpon_3032_barajar':tuple(x.uid for x in cs[:2]),'arpon_3032_desterrar':tuple(x.uid for x in cs[2:4])})
        # A normal final-phase continuation may immediately draw a shuffled card;
        # exact public movements, not its final hidden deck location, are invariant.
        dp={'resultado':all(moved(g,c,Z.CEMENTERIO,Z.CASTILLO)==1 for c in cs[:2]) and all(c.zona is Z.DESTIERRO for c in cs[2:4]),
            'excedente':all(c.zona is Z.CEMENTERIO for c in cs[4:])}
    else:raise AssertionError(k)
    if 'coste' in dp:dp['pago_impreso']=dp.pop('pago')==dp.pop('coste')
    return dp,sum(x['tipo']=='respuesta' for x in h),sum(x.get('ofertas',0) for x in h),ctrl,h


def pair(j,n,k):
    a,wa,oa,ca,ha=play(j,n,k,True);b,wb,ob,cb,hb=play(j,n,k,False)
    return {'siempre':a,'rapido':b,'paridad':a==b,'siempre_D':wa>0,'rapido_D':wb>0,
            'sin_oferta':oa==ob==0,'respuesta_real':ca and cb,'hist_siempre':ha,'hist_rapido':hb}


cases=[]
def add(n,k,exp,src):
    for j in (0,1):
        contra=k=='flint_signo'
        expected={'siempre':exp,'rapido':exp,'paridad':True,'siempre_D':True,'rapido_D':contra,'sin_oferta':not contra,'respuesta_real':contra}
        cases.append(Caso(f'ONY-FAST-{n}-{k}-J{j}',n,'paridad D siempre/condicional',src+' DAR 7.3 A/E y 7.3 D solo cuando existe respuesta legal; controles sin contrarios, no omitir efectos.',expected,lambda j=j,n=n,k=k:pair(j,n,k),'regresion','fast path'))
for n in (3098,3197):
    for k in ('flint','flint_signo'):
        # Signo cancels Flint, but earlier windows are passed normally.
        add(n,k,{'resultado':0 if k=='flint_signo' else 2,'excedente':True,'otro':True,'fuente':True,'modo':True},'ONY 098/197 y Guerrero Corsario #3097/Sandokan #3057; DR/TIT #4057 Signo')
import unittest
class TestAuditoriaOnyriaCorsarioFlintCondicional(unittest.TestCase):
    def test_paridad_y_respuesta_real_8_subcasos(self):
        self.assertEqual(len(cases),8)
        for c in cases:
            with self.subTest(case=c.identificador):
                real=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertIn(k,real)
                    self.assertEqual(real[k],v,(c.identificador,k))