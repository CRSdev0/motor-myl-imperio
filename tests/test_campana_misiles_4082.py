"""Regresión Misiles #4082: DAR abril p.17 y FAQ Titanes (Talismanes, Embrión)."""
import unittest
from myl.engine import Action, ActionType as A, CardType, Zone as Z
from tests.test_titanes_pulso_mixto import escena, poner, aplicar, avanzar, ofertas

DAR="https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view"
FAQ="https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/"
MODOS=("escoge_rival","trono_etb","falla_voluntaria","embrion","escudo","colapso_pasa","colapso_normal","colapso_alterno")

def event(e): return e.to_dict()

def caso(j,modo):
    k=1-j; g=escena(j); st=g.state
    mis=poner(g,j,4082,Z.MANO)
    d=g.db.get(mis.def_id)
    assert d.coste_oro==2
    rival=poner(g,k,2018,Z.LINEA_DEFENSA)
    costes=[st.oro_de_prueba(j) for _ in range(4)]
    esc=poner(g,k,4053,Z.MANO) if modo=="escudo" else None
    col=poner(g,k,4052,Z.MANO) if modo.startswith("colapso") else None
    moneda=poner(g,k,227,Z.RESERVA_ORO)
    descarte=poner(g,k,3028,Z.MANO)
    if esc:
        inicio=poner(g,j,2018,Z.MANO)
        assert g.db.get(inicio.def_id).coste_oro<=1
        aplicar(g,ofertas(g,inicio)[0])
        if not avanzar(g,lambda:bool(g.elecciones and g.elecciones[0].tipo.value=="respuesta"
                                       and g.quien_decide()==k and ofertas(g,esc))):
            raise AssertionError("no abre respuesta Escudo a carta real costo 1")
        aplicar(g,ofertas(g,esc)[0]); avanzar(g)
        assert esc.zona is Z.CEMENTERIO and g.prohibe_buscar_mirar_mostrar("castillo")
    # Colocar anclas al final del costo de prueba para no pagar con ellas.
    oro_rival=4223 if modo=="embrion" else 25 if modo=="trono_etb" else 4286
    for n in (4286,oro_rival): poner(g,j,n,Z.RESERVA_ORO)
    propia=poner(g,j,4286,Z.CASTILLO); ajena=poner(g,k,oro_rival,Z.CASTILLO)
    for x in (j,k):
        for _ in range(6): poner(g,x,2018,Z.CASTILLO)
    assert all(st.tipo_efectivo(x) is CardType.ORO for x in (propia,ajena))
    assert propia in st.jugadores[j].castillo and ajena in st.jugadores[k].castillo
    antes=[tuple(c.uid for c in st.jugadores[x].castillo) for x in (j,k)]
    if esc: assert g.prohibe_buscar_mirar_mostrar("castillo")
    mano_pre=len(st.jugadores[j].mano); etb_visto=0
    offset=len(g.log.events); snapshots=[]; respondio=False; origen_rival=False; origen_sin_cartas=False
    aplicar(g,next(a for a in ofertas(g,mis) if not a.sin_coste))
    for _ in range(60):
        if not g.elecciones: break
        e=g.elecciones[0]; menu=g.acciones_legales()
        snapshots.append({"actor":e.jugador,"clave":e.clave,"opciones":list(e.opciones),
            "cartas":list(e.candidatos),"respuesta":[(a.sin_coste,list(a.uids)) for a in
                            (ofertas(g,col) if col and e.tipo.value=="respuesta" else [])]})
        if e.tipo.value=="respuesta":
            cs=ofertas(g,col) if col and e.jugador==k and not respondio else []
            a=next((a for a in cs if (modo=="colapso_normal" and not a.sin_coste)
                    or (modo=="colapso_alterno" and a.sin_coste and a.uids==(descarte.uid,))),None)
            if a: aplicar(g,a);respondio=True
            else: aplicar(g,Action.no_responder())
        elif e.tipo.value=="opcion":
            a=next((a for a in menu if a.tipo is A.ELEGIR_OPCION and
                    a.eleccion=="castillo_rival"),None)
            assert a,("opcion no reconocida", snapshots[-1])
            origen_rival=True
            origen_sin_cartas=not bool(set(e.candidatos)&{propia.uid,ajena.uid})
            aplicar(g,a)
        elif modo=="trono_etb" and e.clave.startswith(f"mirar_destino:{j}:"):
            # #0025 Trono del Cielo dispara al entrar bajo el controlador nuevo.
            assert e.jugador==j and e not in g.elecciones_para(k) and menu
            a=next(a for a in menu if a.tipo is A.ELEGIR_CARTAS and len(a.uids)==1)
            if e.clave.endswith(":mano"):etb_visto+=1
            aplicar(g,a)
        elif modo=="trono_etb" and e.tipo.value=="orden":
            assert e.jugador==j and e not in g.elecciones_para(k) and len(menu)==1
            aplicar(g,menu[0])
        elif e.tipo.value=="cartas":
            if rival.uid in e.candidatos:
                pref=(rival.uid,)
            else:
                assert origen_rival and propia.uid not in e.candidatos
                assert e.jugador==j and e not in g.elecciones_para(k)
                pref=() if modo=="falla_voluntaria" else (ajena.uid,)
            a=next((a for a in menu if a.tipo is A.ELEGIR_CARTAS and a.uids==pref),None)
            assert a,("seleccion no reconocida", snapshots[-1])
            aplicar(g,a)
        else: raise AssertionError(snapshots[-1])
    else: raise AssertionError("resolucion >60")
    eventos=[event(e) for e in g.log.events[offset:]]
    oferta_normal=any(not s for f in snapshots for s,_ in f["respuesta"])
    oferta_alterna=any(s and u==[descarte.uid] for f in snapshots for s,u in f["respuesta"])
    robos=sum(e.get("n",0) for e in eventos if e["tipo"]=="robar" and e["jugador"]==k)
    movio=[c.uid for c in (propia,ajena) if c.zona is Z.RESERVA_ORO]
    igual=[tuple(c.uid for c in st.jugadores[x].castillo)==a for x,a in zip((j,k),antes)]
    bloquea=modo in ("escudo","colapso_normal","colapso_alterno")
    criterios={"destierro_independiente":rival.zona is Z.DESTIERRO,
               "cobro_misiles":sum(1 for e in eventos if e["tipo"]=="coste_pagado"
                       and e.get("carta")==mis.uid and e.get("coste")==2)==1}
    if bloquea: criterios["no_busca_ninguno"]=not movio
    mezclas=[e.get("castillo",e.get("jugador")) for e in eventos if e["tipo"]=="barajar_castillo"]
    if modo in ("escoge_rival","falla_voluntaria","embrion","trono_etb"):
        criterios["elige_origen_antes_de_listar"]=origen_rival and origen_sin_cartas
        criterios["mezcla_solo_castillo_elegido_una_vez"]=mezclas==[k]
    if modo in ("falla_voluntaria","embrion"):
        criterios["ninguna_copia_mueve"]=not movio and ajena.zona is Z.CASTILLO and igual[0]
    if modo in ("escoge_rival","trono_etb"):
        criterios["tenedor_control_dueno"]=(ajena.owner==k and ajena.controller==j
            and ajena in st.jugadores[j].reserva_oro and ajena not in st.jugadores[k].reserva_oro)
        criterios["existe_selector_y_respeta_rival"]=origen_rival and movio==[ajena.uid] and (igual[0] or modo=="trono_etb")
    if modo=="trono_etb":
        criterios["entrada_etb_para_buscador_sin_cambiar_dueno"]=etb_visto==1 and len(st.jugadores[j].mano)==mano_pre
    if col:
        criterios["respuesta_normal_ofrecida"]=oferta_normal
        criterios["respuesta_alterna_ofrecida"]=oferta_alterna
        if bloquea:
            criterios["responde_y_roba"]=respondio and robos==1
            criterios["pago_elegido"]=((moneda.zona is Z.ORO_PAGADO and descarte.zona is Z.MANO)
                if modo=="colapso_normal" else (moneda.zona is Z.RESERVA_ORO and descarte.zona is Z.DESTIERRO))
        else: criterios["pasar_no_previene"]=len(movio)==1 and not respondio and robos==0
    return {"asiento":j,"modo":modo,"criterios":criterios,"oferta_normal":oferta_normal,
            "oferta_alterna":oferta_alterna,"buscadas_uid":movio,"castillos_identicos":igual,
            "escudo_vigente":bool(esc),"robos_colapso":robos,"decisiones":snapshots,
            "fuentes":{"DAR p17 Buscar":DAR,"FAQ Titanes Escudo y Colapso":FAQ},
            "eventos":eventos}


class CampanaMisiles4082(unittest.TestCase):
    def test_rutas_publicas_dos_asientos(self):
        for j in (0,1):
            for modo in MODOS:
                with self.subTest(asiento=j,modo=modo):
                    r=caso(j,modo)
                    self.assertTrue(all(r["criterios"].values()),
                                    {k:v for k,v in r.items() if k!="eventos"})



class MisilesObjetivoObligatorio(unittest.TestCase):
    def test_no_permita_confirmar_vacio_ni_gastar(self):
        from myl.engine import GameError
        for j in (0,1):
            with self.subTest(asiento=j):
                k=1-j
                g=escena(j); st=g.state
                m=poner(g,j,4082,Z.MANO)
                a=poner(g,k,2018,Z.LINEA_DEFENSA)
                b=poner(g,k,2018,Z.LINEA_DEFENSA)
                for _ in range(3): st.oro_de_prueba(j)
                poner(g,j,4286,Z.RESERVA_ORO)
                poner(g,j,4286,Z.CASTILLO)
                for lado in (j,k):
                    for _ in range(5): poner(g,lado,2018,Z.CASTILLO)
                aplicar(g,next(x for x in ofertas(g,m) if not x.sin_coste))
                e=g.elecciones[0]
                self.assertTrue(e.clave.startswith("talisman_objetivo:"))
                self.assertEqual(set(e.candidatos),{a.uid,b.uid})
                vacia=Action.elegir_cartas(())
                def estado():
                    return (m.zona,tuple(c.uid for c in st.jugadores[j].reserva_oro),
                            tuple(c.uid for c in st.jugadores[j].oro_pagado),
                            g.rng.getstate(),st.rng.getstate(),
                            g.elecciones[0].clave,tuple(g.elecciones[0].eleccion_uids))
                antes=estado()
                self.assertNotIn(vacia,g.acciones_legales())
                with self.assertRaises(GameError):
                    g.aplicar(vacia)
                self.assertEqual(antes,estado())
                self.assertIn(Action.elegir_cartas((a.uid,)),g.acciones_legales())

    def test_sin_objetivo_conserva_busqueda(self):
        # Compatibilidad del motor en ausencia total de blanco, no errata.
        for j in (0,1):
            with self.subTest(asiento=j):
                g=escena(j); st=g.state; k=1-j
                m=poner(g,j,4082,Z.MANO)
                for _ in range(3): st.oro_de_prueba(j)
                poner(g,j,4286,Z.RESERVA_ORO)
                copia=poner(g,j,4286,Z.CASTILLO)
                for lado in (j,k):
                    for _ in range(5): poner(g,lado,2018,Z.CASTILLO)
                aplicar(g,next(x for x in ofertas(g,m) if not x.sin_coste))
                for _ in range(30):
                    if not g.elecciones: break
                    e=g.elecciones[0]
                    self.assertFalse(e.clave.startswith("talisman_objetivo:"))
                    if e.tipo.value=="respuesta":
                        aplicar(g,Action.no_responder())
                    elif e.tipo.value=="opcion":
                        aplicar(g,Action.elegir_opcion("castillo_propio"))
                    else:
                        aplicar(g,Action.elegir_cartas((copia.uid,)))
                self.assertIs(copia.zona,Z.RESERVA_ORO)
                self.assertIs(m.zona,Z.CEMENTERIO)


if __name__=="__main__":
    unittest.main()
