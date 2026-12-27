"""Puerta de integración: Pulso Kaiju y Colapso real por la API pública."""
from __future__ import annotations
import sys
from pathlib import Path as _Path
sys.path.insert(0,str(_Path(__file__).resolve().parents[1]))

from pathlib import Path
import unittest
R=Path(__file__).resolve().parents[1]

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, ActionType as A, CardDb, CardType, Game, GameError, TP, Zone as Z
from myl.engine.cards import CardInst

DB_FILES = ("myl_vigilantes.sqlite", "myl_dracula.sqlite", "myl_libertadores.sqlite",
            "myl_onyria.sqlite", "myl_titanes.sqlite")
DB = CardDb.combinar(*(CardDb.load(str(R / f)) for f in DB_FILES))
POR_NUM = {int(d.numero): d for d in DB.all() if str(d.numero or "").isdigit()}
assert POR_NUM[4046].id == 60046, "Pulso tiene que ser la impresión original, no un sustituto"
assert POR_NUM[4046].tipo is CardType.TALISMAN

def escena(j):
    g = Game([construir_mazo(DB, seed=s) for s in (81, 82)], DB, seed=956046)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for z in Z:
            p.zona(z).clear()
        p.ha_perdido = p.oro_puesto_este_turno = p.ha_hecho_accion_en_vigilia = False
        p.oro_virtual = 0
    g.elecciones.clear()
    g.state.log.clear()
    g.state.ganador = None
    g.state.turno = 4
    g.state.turno_de = g.state.activo = g.state.prioridad = j
    g.state.inactivo = 1-j
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    g.modo_ventana_respuesta = "solo_si_hay_respuesta"
    return g

def poner(g,j,num,z):
    d=POR_NUM[num]
    c=CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=j,
               controller=j if z.en_juego else None, zona=z, texto_flags=d.texto_flags)
    g.state.jugadores[j].zona(z).append(c)
    if z.en_juego:
        c.turno_entrada_juego=g.state.turno-1
        g.registrar_habilidades_de(c)
    return c

def ofertas(g,c):
    return [a for a in g.acciones_legales() if a.tipo is A.JUGAR_CARTA and a.uid == c.uid]

def aplicar(g,a):
    menu=g.acciones_legales()
    assert a in menu, (g.quien_decide(), str(a), [str(m) for m in menu][:18])
    g.aplicar(a)

def eleccion(g):
    if not g.elecciones:
        return None
    e=g.elecciones[0]
    return {"actor":e.jugador,"tipo":e.tipo.value,"clave":e.clave,
            "candidatas":list(e.candidatos),"opciones":list(e.opciones)}

def avanzar(g,hasta=lambda:False):
    for _ in range(55):
        if hasta(): return True
        if not g.elecciones: return False
        e=g.elecciones[0]
        ac=g.acciones_legales()
        if e.tipo.value == "respuesta":
            aplicar(g,Action.no_responder())
        else:
            assert ac,(eleccion(g),g.state.tp.name)
            aplicar(g,min(ac,key=lambda a: len(a.uids)))
    raise AssertionError("Drenaje excede 55 decisiones")

def sonda(j=0,nombre_caso="seleccion",col=None,pago=None,cupo=None):
    g=escena(j); k=1-j
    fuente=poner(g,j,4050 if nombre_caso=="mostrar" else 4046,Z.MANO)
    poner(g,j,227,Z.RESERVA_ORO)
    respuesta=poner(g,k,col,Z.MANO) if col is not None else None
    moneda=poner(g,k,227,Z.RESERVA_ORO) if pago in ("normal","ambas","pasa","mostrar","bloqueada") else None
    alterna=poner(g,k,2019,Z.MANO) if pago in ("alterna","ambas","pasa","mostrar","bloqueada") else None
    # Dos UIDs del mismo nombre, cuatro familias reales. La última es la elegida para Mano.
    a,a2,b,c,d=[poner(g,j,n,Z.CASTILLO) for n in (4009,4009,4066,4075,4142)]
    tot=poner(g,j,1226,Z.CASTILLO)
    ricos=[poner(g,j,4286,Z.CASTILLO) for _ in range(7)]
    for _ in range(10): poner(g,k,4286,Z.CASTILLO)
    if nombre_caso=="mostrar":
        cas=g.state.jugadores[j].castillo
        for x in (tot,ricos[0]):
            cas.remove(x)
            cas.appendleft(x)
    if cupo in ("terminal","terminal_agotado"):
        poner(g,k,262,Z.RESERVA_ORO)
        if cupo == "terminal_agotado":
            g.registrar_busqueda(j,2)
    elif cupo == "hain":
        poner(g,k,2209,Z.CEMENTERIO)
    antes=tuple(len(g.state.jugadores[x].castillo) for x in (j,k))
    inicio=len(g.log.events)
    inicial=ofertas(g,fuente)
    assert inicial,("fuente no ofrecida al comienzo de Vigilia",eleccion(g),fuente.def_id)
    aplicar(g,next(a for a in inicial if not a.sin_coste))
    ventanas=[]
    elecciones=[]
    tomado=False
    n=len((d,b,c)) if cupo is None else (2 if cupo=="terminal" else 0)
    elegidas=(a,d,c)[:n]
    elegidos={o.uid for o in elegidas}
    es_busqueda=nombre_caso!="mostrar" and cupo not in ("hain","terminal_agotado")
    for _ in range(55):
        if not g.elecciones: break
        e=g.elecciones[0]
        ac=g.acciones_legales()
        if e.tipo.value=="respuesta":
            rs=ofertas(g,respuesta) if respuesta else []
            ventanas.append({"actor":g.quien_decide(),"respuesta":eleccion(g),
                             "ofertas":[{"sin_coste":x.sin_coste,"uids":list(x.uids)} for x in rs]})
            if rs and g.quien_decide()==k and not tomado and pago in ("normal","alterna","ambas"):
                modo=pago!="normal"
                elegibles=[x for x in rs if bool(x.sin_coste)==modo]
                assert elegibles,("no ofrece pago",pago,ventanas)
                if modo:
                    assert alterna is not None
                    elegibles=[x for x in elegibles if alterna.uid in x.uids
                               or alterna.uid in getattr(x,"seleccion_coste",())]
                    assert elegibles,("pago distinto a carta elegida",ventanas)
                aplicar(g,elegibles[0]);tomado=True
            else:
                aplicar(g,Action.no_responder())
            continue
        # El primer menú que contiene tres identidades determinadas corresponde a Buscar;
        # si el adaptador usa claves/roles separados se atiende la selección posterior.
        cs=[x for x in ac if x.tipo is A.ELEGIR_CARTAS]
        if es_busqueda and not tomado and e.jugador==j and cs and (
                d.uid in e.candidatos or elegidos.intersection(e.candidatos)):
            assert e in g.elecciones_para(j) and e not in g.elecciones_para(k)
            assert not g.acciones_legales(k), "el rival no tiene acciones sobre selección privada"
            opciones=[x for x in cs if set(x.uids)<=elegidos]
            if e.clave.startswith("buscar:"):
                if not e.eleccion_uids:
                    assert a.uid in e.candidatos and d.uid in e.candidatos
                    assert any(not x.uids for x in cs), "Buscar privado no permite fallar voluntariamente"
                if a.uid in e.eleccion_uids and a2.uid in e.candidatos:
                    assert not any(a2.uid in x.uids for x in cs), "ofrece repetir nombre"
                    try:
                        g.aplicar(Action.elegir_cartas(tuple(sorted((*e.eleccion_uids,a2.uid)))))
                    except GameError:
                        pass
                    else:
                        raise AssertionError("acepta forzar dos nombres iguales")
                if nombre_caso=="falla_voluntaria":
                    candidata=next(x for x in cs if not x.uids)
                else:
                    siguiente=next((x.uid for x in elegidas if x.uid not in e.eleccion_uids),None)
                    assert siguiente is not None,(eleccion(g),elegidos)
                    candidatas=[x for x in opciones if siguiente in x.uids
                                and len(x.uids)==len(e.eleccion_uids)+1]
                    assert candidatas,(eleccion(g),[x.uids for x in opciones])
                    candidata=candidatas[0]
            else:
                objetivo=[x for x in opciones if x.uids==(d.uid,)]
                assert objetivo,("no permite escoger el destino Mano",eleccion(g),[x.uids for x in opciones][:8])
                candidata=objetivo[0]
            elecciones.append({"privada":True,"menu":eleccion(g),"escogidas":list(candidata.uids)})
            aplicar(g,candidata)
        else:
            assert ac,(eleccion(g),g.state.tp.name)
            aplicar(g,min(ac,key=lambda x:len(x.uids)))
    else:
        raise AssertionError("Ciclo en resolución")
    fin=tuple(len(g.state.jugadores[x].castillo) for x in (j,k))
    ev=[e.to_dict() for e in g.log.events[inicio:]]
    robos=[sum(x.get("n",0) for x in ev if x["tipo"]=="robar" and x["jugador"]==s) for s in (j,k)]
    reveladas={x.get("uid") for x in ev if x["tipo"]=="mostrar_carta"
               and x.get("publica") is True and len(x.get("destinatarios",()))==2}
    buscadas=[x for x in ev if x["tipo"]=="mover" and x.get("razon")=="buscada"]
    hubo_oferta=any(w["ofertas"] for w in ventanas)
    if nombre_caso=="mostrar":
        assert not hubo_oferta,"Colapso se ofrece ante Mostrar"
        assert ricos[0].zona is Z.ORO_PAGADO and tot.zona is Z.MANO
        assert robos==[0,0]
    elif pago in ("normal","alterna","ambas"):
        assert tomado and respuesta.zona is Z.CEMENTERIO,(ventanas,ev[-12:])
        assert not elecciones and not buscadas and not ({o.uid for o in (a,a2,b,c,d)} & reveladas)
        assert robos==[1,1],("se pierden robos independientes",robos)
        assert tuple(x-y for x,y in zip(antes,fin))==(1,1)
        if pago=="normal":
            assert moneda.zona is Z.ORO_PAGADO
            assert alterna is None or alterna.zona is Z.MANO
        elif pago=="alterna":
            assert alterna.zona is Z.DESTIERRO
            assert moneda is None or moneda.zona is Z.RESERVA_ORO
        elif pago=="ambas":
            assert moneda.zona is Z.RESERVA_ORO and alterna.zona is Z.DESTIERRO
            assert any({r["sin_coste"] for r in w["ofertas"]}=={False,True} for w in ventanas)
    else:
        assert hubo_oferta==(pago=="pasa"),ventanas
        assert robos==[1,0],robos
        if nombre_caso=="falla_voluntaria":
            assert elecciones and not buscadas
            assert not ({o.uid for o in (a,a2,b,c,d)} & reveladas)
        elif cupo in ("hain","terminal_agotado"):
            assert not elecciones and not buscadas
        else:
            assert elecciones and d.zona is Z.MANO
            assert all(x.zona is Z.CEMENTERIO for x in elegidas if x is not d)
            assert {x.uid for x in elegidas} <= reveladas,("Buscar filtrado sin mostrar",reveladas,ev[-12:])
            assert sum(o.zona is Z.CEMENTERIO for o in (a,a2,b,c,d))==n-1
    return {"actor":j,"fuente":fuente.def_id,"respuesta":respuesta.def_id if respuesta else None,
            "castillos_antes":antes,"castillos_despues":fin,"robos":robos,"ventanas":ventanas,
            "elecciones":elecciones,"reveladas":sorted(x for x in reveladas if x is not None),
            "eventos":ev}

casos={
    "Pulso-elige-tres-P0":lambda:sonda(),
    "Pulso-elige-tres-P1":lambda:sonda(1),
    "Pulso-falla-voluntariamente-P0":lambda:sonda(nombre_caso="falla_voluntaria"),
    "Pulso-Hain-prohibe":lambda:sonda(cupo="hain"),
    "Pulso-Hain-impide-ofrecer-Colapso":lambda:sonda(cupo="hain",col=276,pago="bloqueada"),
    "Pulso-Terminal-max-dos":lambda:sonda(cupo="terminal"),
    "Pulso-Terminal-agotado-impide-Colapso":lambda:sonda(cupo="terminal_agotado",col=291,pago="bloqueada"),
    "Tenshi-Mostrar-no-Colapso":lambda:sonda(nombre_caso="mostrar",col=276,pago="mostrar"),
}
for p,n in enumerate((276,291,4052)):
    for via in ("normal","alterna","ambas","pasa","sin_medios"):
        casos[f"Pulso-Colapso-{n}-{via}"] = lambda i=p%2,n=n,v=via:sonda(i,col=n,pago=v)

class PulsoColapsoMixto(unittest.TestCase):
    def test_interacciones_publicas(self):
        for nombre, prueba in casos.items():
            with self.subTest(caso=nombre):
                prueba()

    def test_catalogos_de_cinco_ediciones_sin_colision(self):
        from tools.simular_torneo_mixto import _cargar_bases, _parciales
        db, partes, index = _cargar_bases()
        self.assertEqual(len(partes),5)
        self.assertEqual(len(db), 1490)
        self.assertEqual(len(set(db.ediciones)),5)
        self.assertEqual(index[("titanes","4046")],60046)
        ids={index[(ed,numero)] for ed,numero in (
            ("ayd_vigilantes","254"),("ayd_vigilantes","292"),
            ("titanes","4269"),("titanes","4096"),("titanes","4308"))}
        # Las cinco se completaron el 27-12-2026: el catálogo ya no las marca.
        self.assertEqual(_parciales(partes,ids),set())


if __name__ == "__main__":
    unittest.main()
