"""Portable exact Onyria x Titanes regression; no external audit dependency.
Real combat and response, exact alternate cost, dual-castle classification,
and rejected selector/response before ordinal. No ruling that requires a
Castillo identity before D: searching entirely in private Castillo is certain.
DAR abril 2026 7.3, 8 Buscar; ORP04 and KVM-037-140 M.
"""
import unittest
from myl.engine import Action,ActionType as A,GameError,Zone as Z,TP
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tools import laboratorio_ia_estricto as E
import test_auditoria_onyria_orp_v1 as H
from test_campana_misiles_4082 import caso as misiles

def estado(g):
    return (E.huella(g),g.rng.getstate(),g.state.rng.getstate(),
            E._contar_estado(g),len(g.log.events),g._criterio_secuencia_accion,
            g._criterio_accion_actual,g._criterio_jugador_accion_actual,
            tuple((i,z.value,tuple((c.uid,c.def_id,c.controller) for c in p.zona(z)))
                 for i,p in enumerate(g.state.jugadores) for z in Z),
            tuple((e.clave,e.jugador,tuple(e.candidatos),tuple(e.eleccion_uids))
                  for e in g.elecciones))

def marco_h(g,c,j):
    m=H.resp(g)
    return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and g.quien_decide()==j

def combate(j,mesa=False):
    r=1-j;g=H.escena(j,oro=6,otro=5)
    h=H.poner(j,3021,Z.LINEA_DEFENSA,H.N)
    w=H.poner(j,3178,Z.MANO,H.N);col=H.poner(r,4052,Z.MANO,H.TT)
    costo=H.poner(r,3306,Z.MANO,H.N)
    v=H.poner(r,3265,Z.LINEA_DEFENSA,H.N);alt=H.poner(r,3265,Z.LINEA_DEFENSA,H.N)
    cs={a:[H.poner(a,3306,Z.CASTILLO,H.N) for _ in range(6)][-3:] for a in (j,r)}
    assert int(g.db.get(w.def_id).numero)==3178
    assert int(g.db.get(col.def_id).numero)==4052
    H.abrir(g,w,obj=h);H.route(g,cap=60)
    assert w.uid in h.armas
    k=len(g.log.events);ok,_=H.select_attack(g,h);assert ok
    mode="desterrar_coste_3" if mesa else "buscar_castillo"
    prefs=(v.uid,) if mesa else ()
    modes=("si","aceptar",mode)
    turno=g.state.turno
    for _ in range(95):
        if marco_h(g,w,r):break
        if g.elecciones:
            H.route(g,prefs=prefs,modes=modes,before=lambda q:marco_h(q,w,r),cap=60)
            continue
        assert not g.state.terminada and g.state.turno==turno
        aa=H.actos(g)
        a=next((a for a in aa if a.tipo is A.DECLARAR_BLOQUEO and not a.pares),None)
        if a is None:a=next((a for a in aa if a.tipo in (A.PASAR_PRIORIDAD,A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO)),None)
        if a is not None:H.elegir(g,a);continue
        E._auto(g)
    assert marco_h(g,w,r),H.pend(g)
    assert H.dano_evento(g,r,k)==4
    return g,w,col,costo,v,alt,cs

class CruceONYTitanes(unittest.TestCase):
    def rechazo(self,g,a):
        before=estado(g)
        self.assertNotIn(a,H.actos(g));self.assertEqual(before,estado(g))
        with self.assertRaises(GameError):g.aplicar(a)
        self.assertEqual(before,estado(g))

    def test_ballesta_colapso_via_alternativa_ambos_asientos(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g,w,col,costo,v,alt,cs=combate(j)
                marco=H.resp(g);prev=g.acciones_previstas(marco)
                self.assertTrue(any(e.get("evento")=="buscar" and e.get("castillo") for e in prev))
                self.assertTrue(all(c.uid not in projecting for c in cs[r]
                                    for projecting in (proyectar_asiento(g,j).por_uid,)))
                aa=H.actos(g,col.uid,A.JUGAR_CARTA)
                normal=[a for a in aa if not a.sin_coste]
                alterna=Action.jugar(col.uid,sin_coste=True,seleccion_coste=(costo.uid,))
                self.assertTrue(normal);self.assertIn(alterna,aa)
                self.assertEqual(H.todos_visibles(g,aa),len(aa))
                oro=len(g.state.jugadores[r].reserva_oro);mark=len(g.log.events)
                self.assertTrue(H.elegir(g,alterna))
                # The exact private card pays, no substitute nor resource leak.
                self.assertIs(costo.zona,Z.DESTIERRO)
                H.route(g,cap=75)
                self.assertIs(col.zona,Z.CEMENTERIO)
                self.assertEqual(len(g.state.jugadores[r].reserva_oro),oro)
                self.assertEqual(sum(e.datos.get("n",0) for e in g.log.events[mark:]
                                     if e.tipo=="robar" and e.jugador==r),1)
                self.assertTrue(all(c.zona is Z.CASTILLO for cards in cs.values() for c in cards))
                self.assertTrue(v.zona.en_juego and alt.zona.en_juego)

    def test_ballesta_pasando_ambos_castillos(self):
        # Positive ordinary search in either Castillo. The late origin choice
        # is legal in this harness; no hidden identities are named at D.
        for j in (0,1):
            for lado in (j,1-j):
                with self.subTest(j=j,lado=lado):
                    g,w,col,costo,v,alt,cs=combate(j)
                    self.assertTrue(any(a.sin_coste for a in H.actos(g,col.uid,A.JUGAR_CARTA)))
                    H.route(g,prefs=tuple(c.uid for c in cs[lado]),
                            modes=("castillo_propio" if lado==j else "castillo_rival",),cap=75)
                    self.assertTrue(all(c.zona is Z.DESTIERRO for c in cs[lado]))
                    self.assertTrue(all(c.zona is Z.CASTILLO for c in cs[1-lado]))
                    self.assertIs(col.zona,Z.MANO);self.assertIs(costo.zona,Z.MANO)

    def test_ballesta_mesa_no_colapso_rechazo_ordinal_puro(self):
        for j in (0,1):
            with self.subTest(j=j):
                g,w,col,costo,v,alt,cs=combate(j,mesa=True)
                self.assertFalse(H.actos(g,col.uid,A.JUGAR_CARTA))
                self.rechazo(g,Action.jugar(col.uid))
                self.rechazo(g,Action.jugar(col.uid,sin_coste=True,seleccion_coste=(costo.uid,)))
                H.route(g,prefs=(v.uid,),cap=65)
                self.assertIs(v.zona,Z.DESTIERRO);self.assertTrue(alt.zona.en_juego)
                self.assertIs(col.zona,Z.MANO);self.assertIs(costo.zona,Z.MANO)

    def test_misiles_control_alterno_y_mezcla_de_zonas(self):
        for j in (0,1):
            with self.subTest(j=j,control="Misiles legal"):
                r=misiles(j,"colapso_alterno")
                self.assertTrue(all(r["criterios"].values()),r["criterios"])
            g=H.escena(j)
            for param,want in (
                ({"origenes":["castillo_propio","castillo_rival"]},True),
                ({"origenes":["castillo_rival","castillo_propio"]},True),
                ({"origenes":["castillo_propio","cementerio_propio"]},False),
                ({"origenes":["castillo_rival","mano_propia"]},False),
                ({"origenes":["castillo_propio","castillo_rival"],"zonas_extra":["cementerio_propio"]},False),
                ({"origenes":["castillo_propio"]},True),
                ({"origen":"cementerio_propio"},False)):
                with self.subTest(j=j,param=param):
                    self.assertIs(g._busca_solo_en_castillo(param),want)

    def test_ithaqua_selector_segundo_duplicado_y_respuesta_ilegal_puros(self):
        for j in (0,1):
            for n in (3092,3191):
                with self.subTest(j=j,n=n):
                    r=1-j;g=H.escena(j,oro=7,otro=5)
                    f=H.poner(j,n,Z.MANO,H.N);a=H.poner(j,3128,Z.LINEA_DEFENSA,H.N)
                    b=H.poner(r,3052,Z.LINEA_DEFENSA,H.N)
                    H.poner(j,3074,Z.LINEA_APOYO,H.N)
                    tr=H.poner(r,4001,Z.MANO,H.TT)
                    H.abrir(g,f)
                    segundo=lambda q:bool(q.elecciones and q.elecciones[0].clave.endswith(":segunda"))
                    H.route(g,prefs=(a.uid,),before=segundo,cap=60)
                    self.assertTrue(segundo(g))
                    self.rechazo(g,Action.elegir_cartas((a.uid,)))
                    # No segundo: legal explicit decline; only own Ally is
                    # captured, therefore rival cannot protect it as own.
                    vacia=Action.elegir_cartas(())
                    self.assertIn(vacia,H.actos(g));self.assertTrue(H.elegir(g,vacia))
                    H.route(g,before=lambda q:marco_h(q,f,r),cap=60)
                    self.assertTrue(marco_h(g,f,r))
                    self.assertFalse(H.actos(g,tr.uid,A.JUGAR_CARTA))
                    self.rechazo(g,Action.jugar(tr.uid))
                    H.route(g,cap=60)
                    self.assertIs(a.zona,Z.CASTILLO);self.assertTrue(b.zona.en_juego)

if __name__=="__main__":unittest.main()