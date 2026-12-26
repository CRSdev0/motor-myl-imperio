"""Pruebas de Mostrar y sus integraciones de reglas."""
from __future__ import annotations
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardType, Game, Zone
from myl.engine.cards import CardInst
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion
from myl.engine.efectos import (EFECTOS, aplicar_programa, barajar,
                                buscar_castillo, descartar, desterrar, mostrar)
from myl.engine import filtros as F

DB = CardDb.load()
F.construir_grupos(DB)
TOTAL = 0
FALLOS = []

def chk(desc, ok, extra=""):
    global TOTAL
    TOTAL += 1
    if not ok:
        FALLOS.append(f"{desc} [{extra}]")
        print(f"  [FALLA] {desc} [{extra}]")

def hdr(text): print("\n" + text)
def num(n): return next(c for c in DB.all() if c.numero == str(n).zfill(3))
def nueva(seed=41):
    g=Game([construir_mazo(DB,seed=seed,nombre="A"),construir_mazo(DB,seed=seed+1,nombre="B")],DB,seed=seed*13,nombres=("A","B"))
    while g.pendientes_mul: g.aplicar(g.acciones_legales()[0])
    for p in g.st.jugadores:
        for z in Zone: p.zona(z).clear()
    g.elecciones.clear(); g.st.log.clear()
    return g
def poner(g,j,n,z):
    d=num(n); c=CardInst(uid=g.st.nuevo_uid(),def_id=d.id,owner=j,controller=j if z.en_juego else None,zona=z,texto_flags=d.texto_flags)
    g.st.jugadores[j].zona(z).append(c); return c
def castillo(g,j,ns): return [poner(g,j,n,Zone.CASTILLO) for n in ns]
def ev(g,t): return [e for e in g.st.log.events if e.tipo==t]
def mezclas(g,j=0): return sum(e.jugador==j for e in ev(g,"barajar_castillo"))
def uids_en_log(g):
    """UIDs usados como identidad en eventos, excluye contadores y turnos."""
    campos = ("uid", "carta", "cartas", "elegidas", "movidas", "barajadas", "reveladas")
    encontrados=[]
    for e in g.st.log.events:
        for campo in campos:
            valor=e.datos.get(campo)
            if isinstance(valor,int): encontrados.append(valor)
            elif isinstance(valor,(list,tuple,set)):
                encontrados.extend(x for x in valor if isinstance(x,int))
    return encontrados
def etb(g,n,z):
    c=poner(g,0,n,z); g._registrar_y_disparar_etb(c); return c

hdr("M1  Reveal secuencial, condicion satisfecha y privacidad")
g=nueva(); miss,a1,a2,oculta=castillo(g,0,[277,234,163,56]); rival_castillo=castillo(g,1,[53,56])
r=mostrar(g,0,n=2,filtro="aliado",motivo="test_secuencial")
revs=ev(g,"mostrar_carta")
chk("revela tope y cartas hasta encontrar dos Aliados",[e.datos["uid"] for e in revs]==[miss.uid,a1.uid,a2.uid])
chk("mueve hallazgos a mano y conserva carta no mostrada",a1.zona is Zone.MANO and a2.zona is Zone.MANO and oculta.zona is Zone.CASTILLO)
chk("el Castillo se baraja exactamente una vez",mezclas(g)==1,str(mezclas(g)))
chk("solo se baraja el Castillo intervenido",mezclas(g,1)==0 and list(g.st.jugadores[1].castillo)==rival_castillo)
chk("cada reveal registra UID, nombre, origen, motivo y destinatarios",all({"uid","nombre","zona_origen","motivo","destinatarios","publica"}<=set(e.datos) and e.datos["destinatarios"]==[0,1] for e in revs))
chk("el log no revela la carta del Castillo posterior al objetivo",num(56).nombre not in g.st.log.to_json())
chk("el log tampoco registra el UID de la carta oculta posterior",oculta.uid not in uids_en_log(g))
chk("mostrar esta en EFECTOS",EFECTOS.get("mostrar") is mostrar)

hdr("M2  Agotar Castillo sin encontrar tambien revela y baraja")
g=nueva(43); cartas=castillo(g,0,[277,215,56])
r=mostrar(g,0,n=1,filtro="aliado",motivo="test_agotamiento")
chk("no encuentra ni mueve cartas",not r["movidas"] and all(c.zona is Zone.CASTILLO for c in cartas))
chk("revela secuencialmente todo lo disponible",[e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[c.uid for c in cartas])
chk("baraja una vez aunque agote sin encontrar",mezclas(g)==1)

hdr("M3  #234 exige costes distintos; #281 usa dos condiciones")
g=nueva(47); a,b,c=castillo(g,0,[234,53,163])
r=mostrar(g,0,requisitos=[{"filtro":"aliado","n":2,"distinto":"coste"}],motivo="alicia")
chk("revela el Aliado de coste repetido como carta intermedia",[e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[a.uid,b.uid,c.uid])
chk("toma dos Aliados de costes distintos",r["movidas"]==[a.uid,c.uid] and b.zona is Zone.CASTILLO)
chk("#234 quedo completa al conectar la habilidad de nombre (F3 etapa 2)",g.habilidades[num(234).id]["completo"] is True)

g=nueva(49); oro,tal,arma,ally=castillo(g,0,[227,56,43,234]); etb(g,281,Zone.ORO_PAGADO)
chk("#281 encuentra Aliado y Talisman, no el Oro o Arma intermedios",tal.zona is Zone.MANO and ally.zona is Zone.MANO and oro.zona is Zone.CASTILLO and arma.zona is Zone.CASTILLO)
chk("#281 revela los cuatro y mezcla una vez",[e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[oro.uid,tal.uid,arma.uid,ally.uid] and mezclas(g)==1)
chk("#281 completa tras F4 oleada 1 (ETB + continuas + Escudo)",g.habilidades[num(281).id]["completo"] is True and g.habilidades[num(281).id]["completo_carta"] is True)

hdr("M4  #053, #217, #221 y #284 ejecutan sus ETB impresos")
g=nueva(51); castillo(g,0,[56,227]); poner(g,0,56,Zone.MANO)
mostrar(g,0,n=1,filtro="oro",motivo="marca_bestia_mostrar")
chk("#056 muestra un Oro tras la carta intermedia",len(ev(g,"mostrar_carta"))==2 and num(227).tipo is CardType.ORO and mezclas(g)==1)

g=nueva(52); castillo(g,0,[56,234,163]); poner(g,0,103,Zone.MANO)
mostrar(g,0,n=2,filtro="aliado",motivo="ascenso_mostrar_aliados")
chk("#103 muestra dos Aliados y revela el Talisman intermedio",len([c for c in g.st.jugadores[0].mano if DB.get(c.def_id).tipo is CardType.ALIADO])==2 and len(ev(g,"mostrar_carta"))==3 and mezclas(g)==1)

g=nueva(52); bajo,medio,alto=castillo(g,0,[234,163,153]); poner(g,0,153,Zone.LINEA_DEFENSA)
mostrar(g,0,n=1,filtro={"coste_min":4},barajar_resto=True,motivo="sandalfon_coste_4")
chk("#153 encuentra coste 4 o mas tras revelar intermedias",alto.zona is Zone.MANO and len(ev(g,"mostrar_carta"))==3 and mezclas(g)==1)

g=nueva(54); poner(g,0,215,Zone.ORO_PAGADO); ref=poner(g,0,56,Zone.CEMENTERIO); fuera_tipo,igual_tipo=castillo(g,0,[234,277])
mostrar(g,0,n=1,filtro="tipo_actual",tipo_actual=DB.get(ref.def_id).tipo,motivo="yelmo_mismo_tipo")
chk("#215 busca el mismo tipo sin mover la carta intermedia",igual_tipo.zona is Zone.MANO and fuera_tipo.zona is Zone.CASTILLO and mezclas(g)==1)

g=nueva(53); castillo(g,0,[277,234,163,56]); actor=etb(g,53,Zone.LINEA_DEFENSA)
chk("#053 toma dos Aliados y queda completa (F4 lote I)",sum(DB.get(c.def_id).tipo is CardType.ALIADO for c in g.st.jugadores[0].mano)==2 and g.habilidades[actor.def_id]["completo"] is True and mezclas(g)==1)

g=nueva(59); miss,oro,res=castillo(g,0,[56,227,53]); etb(g,217,Zone.ORO_PAGADO)
chk("#217 revela intermedia y Oro; sube solo el Oro",[e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[miss.uid,oro.uid] and oro.zona is Zone.MANO and res.zona is Zone.CASTILLO)
chk("#217 con Baraja el resto mezcla una sola vez",mezclas(g)==1 and g.habilidades[num(217).id]["completo_carta"] is True)

g=nueva(61); tal,oro,ally=castillo(g,0,[56,227,234]); etb(g,221,Zone.ORO_PAGADO)
chk("#221 toma dos cartas no Talisman y revela la intermedia",tal.zona is Zone.CASTILLO and oro.zona is Zone.MANO and ally.zona is Zone.MANO and [e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[tal.uid,oro.uid,ally.uid] and mezclas(g)==1)

g=nueva(67); miss,oro,arma=castillo(g,0,[56,227,43]); etb(g,284,Zone.ORO_PAGADO)
chk("#284 combina Oro con Arma o Totem",oro.zona is Zone.MANO and arma.zona is Zone.MANO and miss.zona is Zone.CASTILLO and mezclas(g)==1)
chk("#284 completa: ETB y activada de convertir",g.habilidades[num(284).id]["completo"] is True and g.habilidades[num(284).id]["completo_carta"] is True)

hdr("M5  #279 asigna destinos diferentes por requisito")
g=nueva(73); oro,arma=castillo(g,0,[227,43]); no_mostrada=poner(g,0,53,Zone.CASTILLO)
r=mostrar(g,0,requisitos=[{"filtro":"oro","destino":"oro_pagado"},{"filtro":{"tipo":["Arma",CardType.TOTEM]},"destino":"mano"}],motivo="activar_tenshi_z")
chk("el Oro va a Oro Pagado y el Arma a la mano",oro.zona is Zone.ORO_PAGADO and arma.zona is Zone.MANO and r["movidas"]==[oro.uid,arma.uid])
chk("destinos distintos no duplican el barajado",mezclas(g)==1)

hdr("M6  Mostrar mano (Semyazza) es publico y no baraja")
g=nueva(79); poner(g,0,16,Zone.LINEA_DEFENSA); propia=poner(g,0,53,Zone.MANO); r1=poner(g,1,56,Zone.MANO); r2=poner(g,1,163,Zone.MANO)
mostrar(g,0,objetivo="mano_rival",todas=True,motivo="semyazza_muestra_mano")
chk("muestra la mano rival completa",{e.datos["uid"] for e in ev(g,"mostrar_carta")}=={r1.uid,r2.uid})
chk("no muestra mano propia ni baraja ningun Castillo",propia.uid not in {e.datos["uid"] for e in ev(g,"mostrar_carta")} and mezclas(g,0)==0 and mezclas(g,1)==0)
chk("#016 completa tras F4 ECL-012 (activadas conectadas)",g.habilidades.get(num(16).id, {}).get("completo_carta") is True)

hdr("M7  Buscar: filtro muestra; sin filtro no revela; ambos barajan")
g=nueva(83); c,=castillo(g,0,[56]); castillo(g,0,[53]); buscar_castillo(g,0,1,seleccion=(c.uid,))
chk("sin filtro no hay Mostrar y el hallazgo pasa a mano",not ev(g,"mostrar_carta") and c.zona is Zone.MANO)
chk("el movimiento a mano privada no publica nombre ni def_id",all("nombre" not in e.datos and "def_id" not in e.datos for e in ev(g,"mover") if e.datos.get("a")==Zone.MANO.value))
chk("la búsqueda sin filtro no registra el UID del hallazgo privado",c.uid not in uids_en_log(g))
chk("la busqueda sin filtro baraja una vez",mezclas(g)==1)

g=nueva(87); no_elegido,elegido=castillo(g,0,[227,227]); buscar_castillo(g,0,1,filtro="oro")
chk("Buscar filtrado espera la elección sin revelar ni barajar",len(g.elecciones)==1 and not ev(g,"mostrar_carta") and mezclas(g)==0)
g.aplicar(Action.elegir_cartas([elegido.uid]))
show=next(e for e in ev(g,"mostrar_carta")); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="buscada"); shuffle=next(e for e in ev(g,"barajar_castillo"))
chk("la elección filtrada revela solo la carta elegida antes de mover y barajar",[e.datos["uid"] for e in ev(g,"mostrar_carta")]==[elegido.uid] and show.tick<move.tick<shuffle.tick and no_elegido.zona is Zone.CASTILLO and mezclas(g)==1)

g=nueva(89); oro,=castillo(g,0,[227]); castillo(g,0,[53]); buscar_castillo(g,0,1,filtro="oro",seleccion=(oro.uid,))
show=next(e for e in ev(g,"mostrar_carta")); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="buscada"); shuffle=next(e for e in ev(g,"barajar_castillo"))
chk("con filtro muestra antes del movimiento y barajado",show.datos["uid"]==oro.uid and show.tick<move.tick<shuffle.tick and mezclas(g)==1)

g=nueva(97); castillo(g,0,[234]); buscar_castillo(g,0,1,filtro="oro")
chk("la busqueda fallida no muestra carta y baraja una vez",not ev(g,"mostrar_carta") and mezclas(g)==1)

g=nueva(99); oro_rival,=castillo(g,1,[227]); castillo(g,1,[53]); buscar_castillo(g,0,1,destino="cementerio",filtro="oro",castillo="rival",seleccion=(oro_rival.uid,))
chk("buscar en Castillo rival revela la carta filtrada y baraja ese Castillo",oro_rival.zona is Zone.CEMENTERIO and mezclas(g,1)==1 and mezclas(g,0)==0)

hdr("M8  Reciclar Cementerio revela antes de mover y barajar")
g=nueva(101); castillo(g,0,[53]); reciclada=poner(g,0,16,Zone.CEMENTERIO); barajar(g,0,n=1,objetivo="cementerio")
show=next(e for e in ev(g,"mostrar_carta") if e.datos["uid"]==reciclada.uid); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="barajada"); shuffle=next(e for e in ev(g,"barajar_castillo"))
chk("revela la carta del Cementerio antes de ocultarla",show.datos["zona_origen"]==Zone.CEMENTERIO.value and show.tick<move.tick<shuffle.tick and reciclada.zona is Zone.CASTILLO)
chk("reciclar del Cementerio baraja una vez",mezclas(g)==1)

g=nueva(102); no_elegida=poner(g,0,16,Zone.CEMENTERIO); elegida=poner(g,0,56,Zone.CEMENTERIO); barajar(g,0,n=1,objetivo="cementerio")
chk("el reciclaje con elección espera antes de revelar y barajar",len(g.elecciones)==1 and not ev(g,"mostrar_carta") and mezclas(g)==0)
g.aplicar(Action.elegir_cartas([elegida.uid]))
show=next(e for e in ev(g,"mostrar_carta")); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="barajada"); shuffle=next(e for e in ev(g,"barajar_castillo"))
chk("la elegida se revela antes de moverla y mezclar; la otra queda en Cementerio",show.datos["uid"]==elegida.uid and show.tick<move.tick<shuffle.tick and elegida.zona is Zone.CASTILLO and no_elegida.zona is Zone.CEMENTERIO and mezclas(g)==1)

hdr("M9  Coste de mano: mostrar la carta usada y no otras")
g=nueva(103); ally=poner(g,0,163,Zone.MANO); no=poner(g,0,56,Zone.MANO)
pagar_accion(g,0,Coste(accion="barajar",n=1,zona=Zone.MANO,filtro=F.tipo("Aliado")))
show=next(e for e in ev(g,"mostrar_carta")); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="coste_barajar")
chk("la carta usada se muestra antes del movimiento",show.datos["uid"]==ally.uid and show.datos["motivo"]=="demostrar_coste_filtrado" and show.tick<move.tick)
chk("no revela carta de mano fuera del filtro",no.zona is Zone.MANO and num(56).nombre not in g.st.log.to_json())
chk("el coste Barajar solo mezcla una vez",mezclas(g)==1)

g=nueva(107); ally=poner(g,0,163,Zone.MANO); no=poner(g,0,56,Zone.MANO)
try: pagar_accion(g,0,Coste(accion="barajar",n=2,zona=Zone.MANO,filtro=F.tipo("Aliado"))); fallo=False
except CosteNoPagable: fallo=True
prueba=next(e for e in ev(g,"coste_insuficiente_verificado"))
chk("fallar demuestra los Aliados elegibles sin mostrar cartas ajenas",fallo and [e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[ally.uid] and no.uid not in prueba.datos["mostradas"] and num(56).nombre not in g.st.log.to_json())
chk("el coste imposible no mueve cartas ni baraja",ally.zona is Zone.MANO and mezclas(g)==0)

hdr("M10  #167 solo reduce por Aliados Titan mostrados")
g=nueva(109); rugido=poner(g,0,167,Zone.MANO); titan=poner(g,0,163,Zone.MANO); oculto=poner(g,0,164,Zone.MANO)
base=g.coste_efectivo(rugido); mostrar(g,0,objetivo="mano",seleccion=(titan.uid,),filtro="nombre_titan",motivo="reduccion_coste_rugido_titan")
reducido=g.coste_efectivo(rugido,cartas_mostradas=[titan.uid,oculto.uid])
chk("solo el Titan mostrado cuenta; el oculto no",base==3 and reducido==2,f"{base}->{reducido}")
poner(g,0,164,Zone.LINEA_DEFENSA)
chk("un Titan controlado reduce tambien hasta el minimo",g.coste_efectivo(rugido,cartas_mostradas=[titan.uid])==1)

hdr("M11  Mulligan gratuito muestra la mano antes de devolverla")
g=nueva(113); p=g.st.jugadores[0]; mano=[poner(g,0,234,Zone.MANO),poner(g,0,56,Zone.MANO)]; castillo(g,0,[53,163,227,215]); p.mulligan_gratis_usado=False; g.pendientes_mul=[0]; g.st.log.clear(); g.aplicar(g.acciones_legales()[-1])
revs=ev(g,"mostrar_carta"); dev=[e for e in ev(g,"mover") if e.datos.get("razon")=="mulligan_devuelta"]
chk("muestra toda la mano antes de devolver cartas",{e.datos["uid"] for e in revs}=={c.uid for c in mano} and max(e.tick for e in revs)<min(e.tick for e in dev))
chk("roba el mismo numero y consume el mulligan gratis",p.mulligan_gratis_usado and len(p.mano)==len(mano) and len(dev)==len(mano))
chk("el mulligan gratuito baraja una vez",len(ev(g,"barajar_castillo"))==1)

hdr("M12  #277/#293 eligen cantidad 0..2 antes de revelar")
paso=[{"op":"mostrar","clave":"acabar_esperanza","prompt":"elige cantidad","params":{"n":2,"elegir_cantidad":{"min":0,"max":2},"filtro":"tipo_actual","tipo_actual":"Aliado","destino":"mano","barajar_resto":True,"motivo":"acabar_esperanza_mostrar"}}]
g=nueva(127); a,b,rest=castillo(g,0,[53,163,56]); aplicar_programa(g,paso,0); pend=g.elecciones[0]
chk("presenta las opciones 0,1,2 antes de revelar",pend.opciones==("0","1","2") and not ev(g,"mostrar_carta") and mezclas(g)==0,str(pend.opciones))
g.aplicar(Action.elegir_opcion("1"))
chk("al elegir uno muestra solo hasta el primer Aliado",[e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[a.uid] and a.zona is Zone.MANO and b.zona is Zone.CASTILLO)
chk("Baraja el resto genera un solo barajado",mezclas(g)==1)
g=nueva(131); rest,=castillo(g,0,[53]); aplicar_programa(g,paso,0); g.aplicar(Action.elegir_opcion("0"))
chk("elegir cero no revela, y el resto se baraja una vez",not ev(g,"mostrar_carta") and mezclas(g)==1 and rest.zona is Zone.CASTILLO)

hdr("M13  Efectos parciales desde mano: mostrar para probar escasez")
g=nueva(137); ally=poner(g,0,163,Zone.MANO); other1=poner(g,0,56,Zone.MANO); other2=poner(g,0,277,Zone.MANO)
mano={c.uid for c in (ally,other1,other2)}
movidas=desterrar(g,0,n=2,zonas=("mano",),filtro=F.tipo("Aliado"))
revs=ev(g,"mostrar_carta"); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="desterrada")
chk("si falta un Aliado, destierra el disponible y resuelve parcialmente",movidas==[ally.uid] and ally.zona is Zone.DESTIERRO and other1.zona is Zone.MANO and other2.zona is Zone.MANO)
chk("la prueba de escasez muestra la mano entera, no solo el Aliado",{e.datos["uid"] for e in revs}==mano)
identidades={(e.datos["uid"],e.datos["nombre"]) for e in revs}
esperadas={(c.uid,g.st.db.get(c.def_id).nombre) for c in (ally,other1,other2)}
chk("el registro publico identifica tambien las cartas que quedan en mano",mano<=set(uids_en_log(g)) and identidades==esperadas and all(e.datos["publica"] and e.datos["destinatarios"]==[0,1] and e.datos["zona_origen"]==Zone.MANO.value for e in revs))
chk("toda la mano se muestra antes del movimiento parcial",max(e.tick for e in revs)<move.tick and all(e.datos["motivo"]=="demostrar_efecto_parcial_desterrar" for e in revs))

g=nueva(139); a1=poner(g,0,234,Zone.MANO); a2=poner(g,0,163,Zone.MANO); oculta=poner(g,0,56,Zone.MANO)
movidas=desterrar(g,0,n=2,zonas=("mano",),filtro=F.tipo("Aliado"))
chk("con dos Aliados para dos, ambos se mueven sin revelar la mano restante",set(movidas)=={a1.uid,a2.uid} and a1.zona is Zone.DESTIERRO and a2.zona is Zone.DESTIERRO and oculta.zona is Zone.MANO and not ev(g,"mostrar_carta") and oculta.uid not in uids_en_log(g))

g=nueva(141); a=poner(g,0,163,Zone.MANO); n1=poner(g,0,56,Zone.MANO); n2=poner(g,0,277,Zone.MANO)
programa_hasta=[{"op":"hasta","n":2,"v":"descartar","params":{"n":2}}]
chk("el caso 'hasta dos' usa la cláusula impresa de #259","Descarta hasta dos cartas" in num(259).habilidad)
aplicar_programa(g,programa_hasta,0)
chk("el texto 'hasta dos' pregunta la cantidad antes de resolver",len(g.elecciones)==1 and g.elecciones[0].opciones==("0","1","2") and not ev(g,"mostrar_carta"))
g.aplicar(Action.elegir_opcion("1"))
chk("elegir uno no afirma que falten cartas y deja que se elija una",len(g.elecciones)==1 and not ev(g,"mostrar_carta"))
g.aplicar(Action.elegir_cartas([a.uid]))
chk("'hasta dos' mueve solo la carta elegida sin revelar la mano completa",a.zona is Zone.CEMENTERIO and n1.zona is Zone.MANO and n2.zona is Zone.MANO and not ev(g,"mostrar_carta") and n1.uid not in uids_en_log(g) and n2.uid not in uids_en_log(g))

g=nueva(143); ally=poner(g,0,163,Zone.MANO); other=poner(g,0,56,Zone.MANO); otro=poner(g,0,277,Zone.MANO)
descartadas=descartar(g,0,n=2,filtro=F.tipo("Aliado"))
revs=ev(g,"mostrar_carta"); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="descartada")
chk("el descarte filtrado resuelve con el Aliado disponible",descartadas==[ally.uid] and ally.zona is Zone.CEMENTERIO and other.zona is Zone.MANO and otro.zona is Zone.MANO)
chk("el descarte filtrado prueba la escasez mostrando toda la mano antes de mover",{e.datos["uid"] for e in revs}=={ally.uid,other.uid,otro.uid} and max(e.tick for e in revs)<move.tick and all(e.datos["motivo"]=="demostrar_efecto_parcial_descartar" for e in revs) and mezclas(g)==0)

g=nueva(149); ally=poner(g,0,163,Zone.MANO); other=poner(g,0,56,Zone.MANO); otro=poner(g,0,277,Zone.MANO)
barajadas=barajar(g,0,n=2,objetivo="mano",filtro=F.tipo("Aliado"))
revs=ev(g,"mostrar_carta"); move=next(e for e in ev(g,"mover") if e.datos.get("razon")=="barajada")
chk("barajar con filtro mueve solo la carta elegible y conserva las otras",barajadas==[ally.uid] and ally.zona is Zone.CASTILLO and other.zona is Zone.MANO and otro.zona is Zone.MANO)
chk("barajar con filtro revela la mano completa antes de mover y no duplica revelaciones",{e.datos["uid"] for e in revs}=={ally.uid,other.uid,otro.uid} and max(e.tick for e in revs)<move.tick and len(revs)==3 and all(e.datos["motivo"]=="demostrar_efecto_parcial_barajar" for e in revs) and mezclas(g)==1)

g=nueva(151); ally=poner(g,0,163,Zone.MANO); other=poner(g,0,56,Zone.MANO)
try: pagar_accion(g,0,Coste(accion="desterrar",n=2,zona=Zone.MANO,filtro=F.tipo("Aliado"))); fallo=False
except CosteNoPagable: fallo=True
chk("un coste de dos Aliados se rechaza completo si solo hay uno",fallo and ally.zona is Zone.MANO and other.zona is Zone.MANO and not any(e.tipo=="mover" for e in g.st.log.events))
chk("rechazar el coste no lo convierte en efecto parcial ni destierra una carta",[e.datos["uid"] for e in ev(g,"mostrar_carta")] ==[ally.uid] and not ev(g,"carta_descartada") and mezclas(g)==0)

print("\n"+"="*70); print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS: print("  - "+f)
    raise SystemExit(1)
print("OK: Mostrar, Buscar, Barajar, costes y mulligan")
