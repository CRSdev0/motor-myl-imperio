"""Permanent behavior tests from the Onyria audit C13–C16.
Both seats, actual arbiter and JSONL strict tickets; fixtures synthetic.
Only declared card identities and printed effects; no historical hash rebaseline.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, GameError, Zone as Z, CardType
from myl.engine import continuas as C
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
from plantilla_onyria import colocar_onyria as N
from plantilla_libertadores import colocar_libertadores as L
from plantilla_titanes import colocar_titanes as TT
import test_auditoria_onyria_objetivos_copia_v1 as H

def legal_root(g,c,key,mode=None):
    ds=g._activadas_de(c)
    ids={i for i,x in enumerate(ds) if x.get("clave")==key and (mode is None or x.get("opcion")==mode)}
    return [a for a in H.acts(g,c.uid,A.ACTIVAR_HABILIDAD) if (0 if a.objetivo is None else a.objetivo) in ids]

def rpc(g,a):
    s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    ids=[q["id"] for q in o.get("opciones",[]) if d.opciones.get(q["id"])==a]
    assert len(ids)==1,("expected exact ticket",a.tipo)
    r=E._rpc(s,o,"elegir",id=ids[0])
    assert r["tipo"]=="aplicada",r.get("tipo")
    E._auto(g)

def reject_pure(g,a):
    prev=H.purity(g)
    try:g.aplicar(a)
    except (GameError,ValueError):
        assert H.purity(g)==prev
        return
    raise AssertionError("illegal action accepted")

def crown(g,j):
    return list(g.state.jugadores[j].castillo)

class TestAuditoriaOnyriaPagosModos(unittest.TestCase):
    def test_montanas_revealed_allies_mandatory(self):
        for j in (0,1):
            for n in (3037,3076):
                with self.subTest(j=j,n=n):
                    g=H.escena(j,oro=3)
                    anteriores=crown(g,j)
                    src=H.put(j,n,Z.RESERVA_ORO)
                    a=H.put(j,3128,Z.CASTILLO);b=H.put(j,3056,Z.CASTILLO);oro=H.put(j,3016,Z.CASTILLO)
                    # Never empty Castillo through state.mover: that is an actual loss.
                    for c in anteriores:g.state.mover(c,Z.DESTIERRO,razon="fixture_castillo")
                    self.assertFalse(g.state.terminada)
                    self.assertEqual(set(q.uid for q in crown(g,j)),{a.uid,b.uid,oro.uid})
                    aa=legal_root(g,src,"activada:montanas_barajarlo_muestra_cuatro")
                    self.assertTrue(aa)
                    H.apply(g,aa[0])
                    H.route(g,stop=lambda:bool(g.elecciones and g.elecciones[0].clave.startswith("buscar:")))
                    # Whether all are taken automatically or in a mandatory selector,
                    # an empty selection must not skip the two revealed Allies.
                    if g.elecciones:self.assertFalse(any(x.tipo is A.ELEGIR_CARTAS and not x.uids for x in H.acts(g)))
                    reject_pure(g,Action.elegir_cartas(()))
                    H.route(g,prefs=(a.uid,b.uid))
                    self.assertEqual(a.zona,Z.MANO);self.assertEqual(b.zona,Z.MANO)
                    self.assertEqual(oro.zona,Z.CASTILLO);self.assertEqual(src.zona,Z.CASTILLO)

    def test_ithaqua_optional_distinct_public_second_and_stale(self):
        for j in (0,1):
            for n in (3092,3191):
                with self.subTest(j=j,n=n):
                    g=H.escena(j,oro=6);r=1-j
                    f=H.put(j,n,Z.MANO);a=H.put(r,3128,Z.LINEA_DEFENSA);b=H.put(r,3052,Z.LINEA_DEFENSA)
                    w=H.put(r,3128,Z.LINEA_DEFENSA);oro=H.put(r,3016,Z.RESERVA_ORO)
                    H.put(j,3074,Z.LINEA_APOYO)
                    H.start(g,f)
                    second=lambda: bool(g.elecciones and g.elecciones[0].clave.endswith(":segunda"))
                    H.route(g,prefs=(a.uid,),stop=lambda:second() or H.en_h(g,f,"etb:ithaqua_baraja_no_oro"))
                    self.assertTrue(second())
                    reject_pure(g,Action.elegir_cartas((a.uid,)))
                    H.route(g,prefs=(b.uid,),stop=lambda:H.en_h(g,f,"etb:ithaqua_baraja_no_oro"))
                    self.assertTrue(H.en_h(g,f));self.assertTrue(H.public(g,a));self.assertTrue(H.public(g,b))
                    g.state.mover(b,Z.CEMENTERIO,razon="fixture_segundo_caduca")
                    H.route(g,prefs=(w.uid,))
                    self.assertEqual(a.zona,Z.CASTILLO);self.assertEqual(b.zona,Z.CEMENTERIO)
                    self.assertEqual(w.zona,Z.LINEA_DEFENSA);self.assertEqual(oro.zona,Z.RESERVA_ORO)

    def test_monstruo_botar_paga_antes_de_d_y_cancelacion(self):
        for j in (0,1):
            for n in (3001,3161):
                for cancel in (False,True):
                    with self.subTest(j=j,n=n,cancel=cancel):
                        g=H.escena(j,oro=3,otro=4);r=1-j
                        f=H.put(j,n,Z.LINEA_DEFENSA);a=H.put(j,3018,Z.LINEA_DEFENSA);b=H.put(r,3043,Z.LINEA_DEFENSA)
                        top=crown(g,j)[:2];old=(g.fuerza_efectiva(a),g.fuerza_efectiva(b))
                        sheut=H.put(r,4253,Z.MANO,TT) if cancel else None
                        aa=legal_root(g,f,"activada:el_monstruo_botar_furia_fuerza")
                        self.assertTrue(aa);rpc(g,aa[0])
                        H.route(g,prefs=(a.uid,b.uid),stop=lambda:H.en_h(g,f))
                        self.assertTrue(H.en_h(g,f));self.assertTrue(all(x.zona is Z.CEMENTERIO for x in top))
                        self.assertTrue(H.public(g,a));self.assertTrue(H.public(g,b))
                        if cancel:
                            sr=H.acts(g,sheut.uid,A.JUGAR_CARTA);self.assertTrue(sr);H.apply(g,sr[0])
                        H.route(g)
                        delta=0 if cancel else 1
                        self.assertEqual(g.fuerza_efectiva(a),old[0]+delta);self.assertEqual(g.fuerza_efectiva(b),old[1]+delta)
                        self.assertTrue(all(x.zona is Z.CEMENTERIO for x in top))
                        self.assertFalse(legal_root(g,f,"activada:el_monstruo_botar_furia_fuerza"))

    def test_peter_pan_both_strict_modes_and_colapso(self):
        for j in (0,1):
            for n in (3005,3165):
                for cancel in (False,True):
                    with self.subTest(j=j,n=n,cancel=cancel):
                        g=H.escena(j,oro=1,otro=5);r=1-j
                        f=H.put(j,n,Z.LINEA_DEFENSA);a=H.put(j,3123,Z.CASTILLO);w=H.put(j,3306,Z.CASTILLO)
                        own=H.put(j,3043,Z.MANO);col=H.put(r,4052,Z.MANO,TT) if cancel else None
                        allm=legal_root(g,f,"activada:peter_pan_oro_o_buscar_aliado");self.assertEqual(len(allm),2)
                        self.assertTrue(H.visible(g,allm))
                        mode="buscar_aliado"
                        aa=legal_root(g,f,"activada:peter_pan_oro_o_buscar_aliado",mode);rpc(g,aa[0])
                        H.route(g,stop=lambda:H.en_h(g,f))
                        self.assertTrue(H.en_h(g,f))
                        self.assertTrue(all(x.uid not in proyectar_asiento(g,r).por_uid for x in (a,w,own)))
                        if cancel:
                            cr=H.acts(g,col.uid,A.JUGAR_CARTA);self.assertTrue(cr);H.apply(g,cr[0])
                        H.route(g,prefs=(a.uid,))
                        self.assertEqual(a.zona,Z.CASTILLO if cancel else Z.MANO)
                        self.assertEqual(w.zona,Z.CASTILLO)
                        self.assertFalse(legal_root(g,f,"activada:peter_pan_oro_o_buscar_aliado"))

    def test_dagon_prevention_real_chivateo_subset(self):
        for j in (0,1):
            for n in (3003,3163):
                with self.subTest(j=j,n=n):
                    r=1-j;g=H.escena(r,oro=7,otro=7)
                    f=H.put(j,n,Z.LINEA_DEFENSA);a=H.put(j,3018,Z.LINEA_DEFENSA);b=H.put(j,3043,Z.LINEA_DEFENSA)
                    H.put(r,3008,Z.LINEA_DEFENSA);oro=H.put(r,3306,Z.RESERVA_ORO)
                    tal=H.put(r,2154,Z.MANO,L);H.start(g,tal)
                    H.route(g,stop=lambda:H.en_j(g,tal) and g.quien_decide()==j)
                    self.assertTrue(H.en_j(g,tal))
                    self.assertFalse(legal_root(g,f,"activada:padre_dagon_destruir_o_prevenir","destruir_no_oro_rival"))
                    aa=legal_root(g,f,"activada:padre_dagon_destruir_o_prevenir","prevenir_aliados")
                    self.assertTrue(aa);self.assertTrue(H.visible(g,aa));rpc(g,aa[0])
                    H.route(g,prefs=(f.uid,a.uid),stop=lambda:H.en_h(g,f))
                    self.assertTrue(H.public(g,f));self.assertTrue(H.public(g,a))
                    H.route(g)
                    self.assertTrue(f.zona.en_juego);self.assertTrue(a.zona.en_juego)
                    self.assertEqual(b.zona,Z.CEMENTERIO);self.assertEqual(oro.zona,Z.RESERVA_ORO)

    def test_van_helsing_cem_cost_cancellation_keeps_payment(self):
        for j in (0,1):
            for mode in ("mano","cementerio"):
                with self.subTest(j=j,mode=mode):
                    g=H.escena(j,oro=4,otro=4);r=1-j
                    f=H.put(j,3025,Z.CEMENTERIO);c=H.put(j,3123,Z.MANO if mode=="mano" else Z.CEMENTERIO)
                    rv=H.put(r,3123,Z.CEMENTERIO);s=H.put(r,4253,Z.MANO,TT)
                    aa=legal_root(g,f,"activada:van_helsing_sube_del_cementerio",mode)
                    self.assertTrue(aa);self.assertTrue(H.visible(g,aa))
                    select=next((x for x in aa if c.uid in x.uids),aa[0]);rpc(g,select)
                    H.route(g,prefs=(c.uid,),stop=lambda:H.en_h(g,f))
                    self.assertTrue(H.en_h(g,f));self.assertEqual(f.zona,Z.CEMENTERIO);self.assertEqual(c.zona,Z.DESTIERRO)
                    rs=H.acts(g,s.uid,A.JUGAR_CARTA);self.assertTrue(rs);H.apply(g,rs[0]);H.route(g)
                    self.assertEqual(f.zona,Z.CEMENTERIO);self.assertEqual(c.zona,Z.DESTIERRO);self.assertEqual(rv.zona,Z.CEMENTERIO)

if __name__=="__main__":unittest.main()
