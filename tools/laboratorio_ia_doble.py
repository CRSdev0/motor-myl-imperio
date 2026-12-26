"""Árbitro explícito de laboratorio sintético para dos actores por JSONL.

No crea agentes ni abre puertos. Un operador autorizado transmite una vista
por vez, devuelve su JSON textual y mantiene separado el diario del host.
No constituye aislamiento de herramientas ni una modalidad de torneo.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import random
import shutil
import secrets
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from myl.agentes.contrato import ContradiccionMotor, SesionAgente, codificar, decodificar
from myl.engine import Action, ActionType as A, Game
from tools import laboratorio_agentes as S, simular_torneo_mixto as P

from myl.agentes.perfil_modos_laboratorio import familia_modo_auditado
from tools.continuidad_agente_lab import Continuidad

_FAMILIAS = {
    "modo_auditado": 4, "disparo_opcional": 4, "eleccion_compuesta_auditada": 4,
    "mulligan": 1, "oro": 5, "juego": 9, "seleccion": 4, "busqueda": 8,
    "ataque": 7, "bloqueo": 6, "respuesta": 6, "otra": 3, "activacion": 9,
}
CERRAR = frozenset(("cerrar_ventana_oro","cerrar_fase_final","omitir_batalla",
                    "saltar_batalla","cerrar_vigilia","pasar_prioridad","cerrar_ventana_fase"))
MAX_OPCIONES_ACTOR = 24


def _escribir(f, obj, *, unico=False):
    # El llamador solo administra su directorio reservado. Nunca abrir o
    # sobrescribir un archivo de mazo, los originales ni un diario ajeno.
    raw=(codificar(obj)+"\n").encode("utf8")
    if unico:
        with f.open("xb") as q: q.write(raw)
        return
    t=f.with_name(f.name+"."+secrets.token_hex(6)+".tmp")
    with t.open("xb") as q: q.write(raw)
    os.replace(t,f)


def _tipo(a):
    return "seleccion_privada" if a.tipo in (A.ELEGIR_CARTAS,A.ELEGIR_OPCION,A.ELEGIR_ORDEN) else a.tipo.value


def _familia(g,o):
    alcance=o.get("alcance")
    if alcance in ("laboratorio_mostradas_liberona","laboratorio_mostradas_adivina"):
        return "eleccion_compuesta_auditada"
    if alcance=="laboratorio_busqueda_propia":
        return "busqueda"
    if alcance=="laboratorio_disparo_opcional":
        return "disparo_opcional"
    if alcance=="paso_d_impresiones_auditadas":
        return "respuesta"
    if alcance=="combate_sugerencias_no_exhaustivas":
        return "ataque" if o.get("etapa",{}).get("tipo")=="declarar_ataque" else "bloqueo"
    if alcance!="laboratorio_doble_superficie_parcial":
        return None
    if g.pendientes_mul: return "mulligan"
    proyectadas=o.get("opciones",())
    if (proyectadas and g.elecciones and all(x.get("modo") in
            ("alicia_silenciar_nombre","ahu_barajar_carta_coste_dos","ahu_robar_dos")
            for x in proyectadas)):
        return "eleccion_compuesta_auditada"
    if familia_modo_auditado(g,o): return "modo_auditado"
    if g.elecciones: return "respuesta" if g.elecciones[0].tipo.value=="respuesta" else "seleccion"
    if any(x["tipo"]=="activar_habilidad" for x in o["opciones"]):
        return "activacion"
    return {"PONER_ORO":"oro","VIGILIA_LIBRE":"juego","GUERRA_TALISMANES":"otra",
            "FASE_FINAL_LIBRE":"otra","DESCARTE_POR_LIMITE":"seleccion"}.get(g.state.tp.name)



_TEXTOS_OPCION_LAB = {("dracula", "1048"), ("onyria", "3287")}

def _texto_opcion_lab(fila, refs_texto, habitual):
    d = dict(fila)
    texto = d.get("texto_impreso")
    if not isinstance(texto, str):
        return d
    numero = str(d.get("numero", "")).strip().lstrip("0")
    if d.get("ref") in refs_texto and (d.get("edicion"), numero) in _TEXTOS_OPCION_LAB:
        # La proyección de asiento de origen ya tiene tope 680. En la frontera
        # no podemos afirmar si había exactamente 680 o más, sin leer Game.
        d["texto_impreso"] = texto[:680]
        if len(texto) >= 680:
            d["texto_impreso_truncado_o_en_limite"] = True
    else:
        d["texto_impreso"] = texto[:habitual]
    return d

def _refs_texto_opcion_lab(opciones, eleccion, familia):
    # No extender Paso D ni el contexto de respuesta.
    if familia == "respuesta":
        return frozenset()
    refs = {r for q in opciones for r in (q.get("carta"), q.get("fuente"))
            if isinstance(r, str)}
    if isinstance(eleccion, dict):
        for a in eleccion.get("candidatas", ()):
            if isinstance(a, dict) and isinstance(a.get("ref"), str):
                refs.add(a["ref"])
        for r in eleccion.get("seleccionadas", ()):
            if isinstance(r, str):
                refs.add(r)
    return frozenset(refs)


def vista_para_actor(o, correlacion, familia):
    """Minimiza la vista del árbitro antes de pasarla a un actor.

    Nunca se envían identificadores del Game, hash o semillas, tablero crudo,
    opciones del rival ni datos sobre solicitudes pasadas de otro asiento.
    """
    if o.get("tipo")!="decision":
        raise ValueError("no proyectar una selección ajena")
    j=o["asiento"]
    opciones=o["opciones"]
    # No perder el paso/declinar al mostrar un prefijo. El canal de alerta
    # permite a un jugador describir una acción que no debe inferirse ausente.
    modo_busqueda=o["alcance"]=="laboratorio_busqueda_propia"
    if not modo_busqueda and len(opciones)>MAX_OPCIONES_ACTOR:
        inicio=opciones[:MAX_OPCIONES_ACTOR-3]
        cierres=[q for q in opciones if q["tipo"] in (CERRAR|{"no_responder"}) and q not in inicio]
        resto=[q for q in opciones if q not in inicio and q not in cierres]
        if familia in ("activacion","respuesta"):
            ficha_activaciones=[q for q in opciones if q["tipo"]=="activar_habilidad"]
            otras=[q for q in opciones if q not in ficha_activaciones and q not in cierres]
            if any((q.get("modo") or "").startswith("fenix_") for q in ficha_activaciones):
                # Con muchos costes propios, no ocultar una modalidad distinta
                # sólo porque el árbitro enumera primero todas las del otro modo.
                primeras={}
                for q in ficha_activaciones:
                    primeras.setdefault((q.get("carta"),q.get("modo")),q)
                ids={id(x) for x in primeras.values()}
                ficha_activaciones=list(primeras.values())+[q for q in ficha_activaciones if id(q) not in ids]
            opciones=(cierres+ficha_activaciones+otras)[:MAX_OPCIONES_ACTOR]
        else:
            opciones=(inicio+cierres+resto)[:MAX_OPCIONES_ACTOR]
        marcas=(o.get("eleccion") or {}).get("seleccionadas")
        if (familia=="seleccion" and isinstance(marcas,list)
                and all(isinstance(ref,str) for ref in marcas)
                and len(set(marcas))==len(marcas)):
            # Confirmar solo si la misma accion ya existia en el contrato.
            # No se inventa una posibilidad basandose en el minimo.
            esperadas=set(marcas)
            confirmaciones=[q for q in o["opciones"] if q.get("tipo")=="elegir_cartas"
                            and isinstance(q.get("cartas"),list)
                            and len(q["cartas"])==len(marcas) and set(q["cartas"])==esperadas]
            if len(confirmaciones)==1 and confirmaciones[0] not in opciones:
                i=next((i for i in range(len(opciones)-1,-1,-1)
                        if opciones[i]["tipo"] not in (CERRAR|{"no_responder"})),None)
                if i is not None:
                    opciones[i]=confirmaciones[0]
    refs=set()
    for q in opciones:
        refs.update(y for y in (q.get("carta"),q.get("objetivo")) if y is not None)
        refs.update(q.get("cartas",[]))
        refs.update(q.get("pago_cartas",[]))
        refs.update(x for ab in q.get("pares",[]) for x in ab)
    contexto=o.get("responde_a")
    if contexto:
        if contexto.get("fuente"):
            refs.add(contexto["fuente"])
        refs.update(contexto.get("objetivos_publicos",[]))
    if (o.get("eleccion") or {}).get("fuente"):
        refs.add(o["eleccion"]["fuente"])
    etapa=o.get("etapa")
    if etapa:
        for a in ("atacantes","defensores","posibles"):
            refs.update(etapa.get(a,[]))
    refs_texto=_refs_texto_opcion_lab(opciones,o.get("eleccion"),familia)
    vista=o["vista"]
    jugadores=[]
    for p in vista["jugadores"]:
        bas={k:p[k] for k in ("asiento","mano_cantidad","mano_publica","castillo_cantidad")}
        bas["mesa"]=[]
        reservados={"Reserva de Oro":0,"Oro Pagado":0}
        for k in p["mesa_y_zonas"]:
            z=k["zona"]
            if z in reservados:reservados[z]+=1
            if z in ("Cementerio","Destierro") and k["ref"] not in refs:
                continue
            d=_texto_opcion_lab(k,refs_texto,155)
            bas["mesa"].append(d)
        bas["oros_publicos"]=reservados
        if "mano" in p:
            if p["asiento"]!=j and not p["mano_publica"]:
                raise ValueError("se intentó proyectar la Mano no pública de otro asiento")
            bas["mano"]=[_texto_opcion_lab(d,refs_texto if p["asiento"]==j else (),245)
                          for d in p["mano"]]
        jugadores.append(bas)
    pack={
        "v":1,"solicitud":correlacion,"asiento":j,"turno":vista["turno"],
        "jugador_del_turno":vista["jugador_del_turno"],"fase":vista["fase"],
        "familia":familia,"alcance":o["alcance"],"jugadores_visibles":jugadores,
        "combate":vista["combate"],"opciones":opciones,
        "muestra_no_exhaustiva":len(opciones)!=len(o["opciones"]) or o["alcance"] in (
            "combate_sugerencias_no_exhaustivas","laboratorio_doble_superficie_parcial"),
    }
    if "oro_virtual_propio" in o:
        pack["oro_virtual_propio"]=o["oro_virtual_propio"]
    if "eleccion" in o:pack["eleccion"]=o["eleccion"]
    if etapa is not None:pack["etapa"]=etapa
    if "responde_a" in o:pack["responde_a"]=o["responde_a"]
    return pack


def _solicitar(spool, paquete, timeout):
    # El mapeo de correlación/actor queda en el operador; no recibe el journal.
    ticket=paquete["solicitud"]
    ruta=spool/("respuesta-"+str(ticket)+".json")
    _escribir(spool/"solicitud.json",paquete)
    tope=time.monotonic()+timeout
    while time.monotonic()<tope:
        if (spool/"detener").exists():
            raise KeyboardInterrupt
        if ruta.is_file():
            if ruta.stat().st_size>16000:
                return None,"invalida"
            try:
                dat=decodificar(ruta.read_text(encoding="utf8"))
            except (ValueError, UnicodeError, OSError):
                return None,"invalida"
            if (type(dat) is not dict or set(dat)!={"solicitud","asiento","respuesta"}
                    or type(dat["solicitud"]) is not int or dat["solicitud"]!=ticket
                    or type(dat["asiento"]) is not int or dat["asiento"]!=paquete["asiento"]):
                return None,"invalida"
            ans=dat["respuesta"]
            if (type(ans) is not dict or not {"id","motivo","alerta"}<=set(ans)
                    or set(ans)-{"id","motivo","alerta","construir"}
                    or type(ans["id"]) is not str or len(ans["id"])>70
                    or type(ans["motivo"]) is not str or len(ans["motivo"])>200):
                return None,"invalida"
            return ans,None
        time.sleep(.15)
    return None,"timeout"


def _rpc(s,o, t, **resto):
    return json.loads(s.jsonl(codificar({
        "v":1,"tipo":t, **{k:o[k] for k in ("partida","asiento","revision","decision")}, **resto
    })))


def _resolver_eleccion_actor(ses,o,pack,ans,familia):
    alternativa=next((a for a in pack["opciones"] if a["id"]==ans["id"]),None)
    opcion=alternativa
    modo=None
    peticion=ans.get("construir")
    if peticion is not None and familia in ("ataque","bloqueo"):
        clave=_rpc(ses,o,"preparar",intencion=peticion)
        if clave.get("tipo")=="validada_sin_ejecutar":
            opcion=clave["opcion"]
            modo="exacta"
        else:
            modo=clave.get("codigo","no_legal")
    if opcion is None:
        return None,modo,None
    # Ejecutar el ID efectivamente preparado, no el ID alternativo del mensaje.
    return opcion,modo,_rpc(ses,o,"elegir",id=opcion["id"])


def _contadores(g):
    return [{"asiento":i,"castillo":len(p.castillo),"mano":len(p.mano),
             "defensa":len(p.linea_defensa),"ataque":len(p.linea_ataque),
             "reserva":len(p.reserva_oro),"oro_pagado":len(p.oro_pagado)}
             for i,p in enumerate(g.state.jugadores)]


_CONFIRMACION_PARCIAL = "confirmar_parcial_actor"


def _parcial(g, j):
    p = g.elecciones[0] if g.elecciones else None
    if p is not None and p.jugador == j and p.tipo.value == "cartas":
        return p, tuple(p.eleccion_uids)
    return None, ()


def _rastrear_parcial(g, j, previo, origen, marca):
    p, u = _parcial(g, j)
    q, v = previo
    if p is None or p is not q:
        return None
    if origen == "actor_real" and set(v) < set(u):
        return p, j, u
    if marca is not None and marca[0] is p and marca[1:] == (j, u):
        return marca
    return None


def _credito_continuacion_parcial(g,j,marca):
    """Prioriza una eleccion que el actor ya inicio; no amplia el cupo global."""
    p, u = _parcial(g,j)
    return bool(marca is not None and p is marca[0] and marca[1:] == (j,u)
                and u and len(u) < p.n
                and any(a.tipo is A.ELEGIR_CARTAS and set(u)<set(a.uids)
                        for a in g.acciones_legales(j)))


def _confirmar_parcial(g, j, ac, marca):
    p, u = _parcial(g, j)
    if (marca is None or p is not marca[0] or marca[1:] != (j, u)
            or not u or not p.minimo <= len(u) < p.n):
        return None
    return next((a for a in ac if a.tipo is A.ELEGIR_CARTAS
                 and tuple(a.uids) == u), None)


def _reconstruir_pausa(continuidad,g,cuentas,familias,familias_base,pausa):
    j=pausa["asiento"]
    if not continuidad.protege(g,j) or pausa["turno"]!=g.state.turno:
        raise ValueError("la pausa no corresponde a una continuacion del agente")
    cuentas[j]["pausa_continuacion"]+=1
    if pausa["solicitud"] is not None:
        cuentas[j]["solicitudes"]+=1
        familias[j][pausa["familia"]]+=1
        if pausa["reserva_continuacion"]:
            continuidad.consumir(j)
            cuentas[j]["solicitudes_reserva"]+=1
        else:
            familias_base[j][pausa["familia"]]+=1


def _restaurar(g,rng,anterior,spool,semilla):
    """Reanuda solo un laboratorio local interrumpido y con prefijo comprobado."""
    rec=json.loads((anterior/"resumen-host.json").read_text(encoding="utf8"))
    if rec["estado"]!="interrumpida" or rec["semilla_host"]!=semilla:
        raise ValueError("no se permite iniciar desde otro estado, semilla o duelo terminado")
    a=(anterior/"acciones-host.jsonl").read_text(encoding="utf8")
    t=(anterior/"traza-compartible.jsonl").read_text(encoding="utf8")
    pares=[json.loads(l) for l in a.splitlines()]
    if len(pares)!=len(t.splitlines()):
        raise ValueError("diarios de distinto tamaño")
    conteos=[Counter(),Counter()]; familias=[Counter(),Counter()]; familias_base=[Counter(),Counter()]
    marca=None
    continuidad=Continuidad()
    pausa=rec.get("pausa_continuacion")
    pausas_hist=rec.get("pausas_continuacion_reanudadas", [])
    todas_pausas={}
    for umbral in [*pausas_hist,*([pausa] if pausa else [])]:
        todas_pausas.setdefault(umbral["paso"],[]).append(umbral)
    for n,q in enumerate(pares,1):
        continuidad.frontera(g)
        if not (g.pendientes_mul or g.elecciones):
            g.auto_avanzar()
        j=g.quien_decide()
        if j!=q["asiento"] or n!=q["paso"] or g.state.tp.name!=q["fase"]:
            raise ValueError("el prefijo no corresponde al estado reconstruido")
        k=q["accion"]; ac=g.acciones_legales(j)
        for pausada in todas_pausas.get(n,()):
            _reconstruir_pausa(continuidad,g,conteos,familias,familias_base,pausada)
            if pausada.get("motivo")=="reserva_agotada":
                continuidad.rearmar_tras_pausa(j)
        if q.get("reserva_continuacion"):
            continuidad.consumir(j)
        previo=_parcial(g,j)
        politica=q.get("politica_fallback")
        if politica is not None:
            if politica!=_CONFIRMACION_PARCIAL or q["origen"]!="fallback_limite":
                raise ValueError("politica de fallback desconocida o fuera de alcance")
            x=_confirmar_parcial(g,j,ac,marca)
            if x is None or codificar(x.key())!=codificar(k):
                raise ValueError("confirmacion parcial no reproducible")
            conteos[j][politica]+=1
        elif q["origen"].startswith("fallback_"):
            x=P.elegir_accion_piloto(g,ac,rng,heuristica_lanza=q.get("protocolo_continuidad")==2)
            if codificar(x.key())!=codificar(k):
                raise ValueError("no coincide la secuencia de decisiones del bot")
        else:
            x=next((u for u in ac if codificar(u.key())==codificar(k)),None)
            if x is None and q["origen"]=="actor_real":
                if k[0]=="declarar_ataque":
                    x=Action(A.DECLARAR_ATAQUE,uids=tuple(k[3]))
                elif k[0]=="declarar_bloqueo":
                    x=Action(A.DECLARAR_BLOQUEO,pares=tuple(tuple(v) for v in k[4]))
                if x is not None:
                    g.validar_declaracion_combate(x,j)
            if x is None or q["origen"]=="forzada_motor" and len(ac)!=1:
                raise ValueError("acción del prefijo no reproducible")
        anterior_cont=continuidad.previo(g)
        base=len(g.log.events);g.aplicar(x)
        marca=_rastrear_parcial(g,j,previo,q['origen'],marca)
        continuidad.despues(g,j,k[0],q["origen"],anterior_cont)
        if any(e.tipo in P.RECHAZOS for e in g.log.events[base:]):
            raise ValueError("el prefijo produjo un rechazo")
        conteos[j][q["origen"]]+=1
        if q["solicitud"] is not None:
            conteos[j]["solicitudes"]+=1
            familias[j][q["familia"]]+=1
            if q.get("reserva_continuacion"):
                conteos[j]["solicitudes_reserva"]+=1
            else:
                familias_base[j][q["familia"]]+=1
            nombre=f"respuesta-{q['solicitud']}.json"
            origen=anterior/"puente"/nombre
            if origen.is_file():shutil.copyfile(origen,spool/nombre)
    if not (g.pendientes_mul or g.elecciones):
        g.auto_avanzar()
    if P._sha([e.to_dict() for e in g.log.events])!=rec["eventos_sha256"]:
        raise ValueError("el prefijo no coincide con la huella del árbitro pausado")
    if pausa and pausa["paso"]!=len(pares)+1:
        raise ValueError("la pausa no corresponde al final del prefijo")
    for umbral in todas_pausas.get(len(pares)+1,()):
        _reconstruir_pausa(continuidad,g,conteos,familias,familias_base,umbral)
        if umbral["motivo"]=="reserva_agotada":
            continuidad.rearmar_tras_pausa(umbral["asiento"])
    if pausa:
        pausas_hist=[*pausas_hist,pausa]
    ids=[q["solicitud"] for q in (*pares,*pausas_hist) if q["solicitud"] is not None]
    return (a,t,len(pares),max(ids,default=0),conteos,familias,familias_base,
            [Counter(x) for x in rec["tipos_por_asiento"]],rec["alertas_host"],continuidad,pausas_hist)


def partido(db,mazos,semilla,spool,salida_privada,salida_publica,resumen,
            *,max_pasos,timeout,max_por_asiento,obtener=_solicitar,reanudar=None):
    g=Game(mazos,db,seed=semilla,nombres=("A","B"),partida_id=f"lab-ia-doble-{semilla}",
           modo_ventana_respuesta="siempre")
    # Dos canales de asiento, un solo motor y flujo serial. Un único PRNG
    # para los fallbacks; una opción forzada no consume azar de un bot.
    sesiones=[SesionAgente(g,j,sombra=False,laboratorio_doble=True) for j in (0,1)]
    rng=random.Random(semilla*7919+13)
    cuentas=[Counter(),Counter()]; familia_q=[Counter(),Counter()]
    elecciones_tipo=[Counter(),Counter()]
    alertas_host=[]
    continuidad=Continuidad()
    familia_base=[Counter(),Counter()]
    pausa=None
    pausas_hist=[]
    nreq=0
    anteriores,publicas,desde="","",0
    if reanudar is not None:
        (anteriores,publicas,desde,nreq,cuentas,familia_q,familia_base,
         elecciones_tipo,alertas_host,continuidad,pausas_hist)=_restaurar(g,rng,reanudar,spool,semilla)
    comienzo=time.monotonic()
    estado="limite"
    with salida_privada.open("x",encoding="utf8",newline="\n") as nd, \
         salida_publica.open("x",encoding="utf8",newline="\n") as np:
        if desde:
            nd.write(anteriores);np.write(publicas)
            nd.flush();np.flush()
        try:
            for i in range(desde,max_pasos):
                if (spool/"detener").exists():
                    estado="interrumpida"
                    break
                continuidad.frontera(g)
                sesiones[0].avanzar_automatico()
                if g.state.terminada:
                    estado="terminada"
                    break
                j=g.quien_decide()
                ses=sesiones[j]
                ac=g.acciones_legales(j)
                before=_contadores(g)
                tp=g.state.tp.name
                if not ac:
                    estado="sin_acciones"
                    break
                protegida=continuidad.protege(g,j)
                anterior_cont=continuidad.previo(g)
                reserva=False
                bloqueo=None
                politica=None  # Campo v1, conservado en el diario al reanudar.
                origen=None
                modo_preparado=None
                af=None
                ans=None
                familia=None
                id_ronda=None
                if len(ac)==1:
                    origen="forzada_motor"; af=ac[0]
                else:
                    o=ses.observar()
                    familia=_familia(g,o)
                    sin_cupo = (cuentas[j]["solicitudes"]-cuentas[j]["solicitudes_reserva"]>=max_por_asiento
                                or familia_base[j][familia]>=_FAMILIAS.get(familia,0))
                    if (familia is None or not o.get("opciones")) and not o.get("etapa"):
                        origen="fallback_cobertura"
                    elif sin_cupo and (not protegida or continuidad.disponibles(j)<=0):
                        origen="fallback_limite"
                        if protegida:
                            bloqueo="reserva_agotada"
                    elif len(o["opciones"])==1 and not o.get("etapa"):
                        # No fingir una obligación cuando el motor tiene más
                        # acciones que esta proyección. No preguntar una opción única.
                        origen="fallback_equivalente"
                    else:
                        nreq+=1; id_ronda=nreq
                        reserva=sin_cupo and protegida
                        cuentas[j]["solicitudes"]+=1
                        familia_q[j][familia]+=1
                        if reserva:
                            continuidad.consumir(j)
                            cuentas[j]["solicitudes_reserva"]+=1
                        else:
                            familia_base[j][familia]+=1
                        pack=vista_para_actor(o,nreq,familia)
                        if protegida:
                            pack["continuacion"]={"en_curso":True,"reserva":reserva}
                        ans,error=obtener(spool,pack,timeout)
                        if error:
                            origen="fallback_timeout" if error=="timeout" else "fallback_invalida"
                        else:
                            alerta=ans.get("alerta")
                            if alerta is not None and type(alerta) is dict:
                                info={k:alerta.get(k) for k in ("clase","tipo","refs","nota")}
                                if type(info["nota"]) is str and len(info["nota"])<=240:
                                    ae=_rpc(ses,o,"reportar",clase=info["clase"],
                                            intencion={"tipo":info["tipo"],"refs":info["refs"]})
                                    if ae.get("tipo")=="alerta_recibida":
                                        alertas_host.append({"paso":i+1,"solicitud":nreq,"asiento":j,
                                                            "familia":familia,**info})
                            opcion,modo_preparado,recibo=_resolver_eleccion_actor(ses,o,pack,ans,familia)
                            if opcion is None:
                                origen="fallback_invalida"
                            else:
                                if recibo.get("tipo")=="aplicada":
                                    origen="actor_real"
                                    elecciones_tipo[j][opcion["tipo"]]+=1
                                elif recibo.get("codigo")=="sesion_detenida":
                                    estado="contradiccion_motor"
                                    break
                                else:
                                    origen="fallback_invalida"
                if protegida and origen.startswith("fallback_"):
                    # No completar ni confirmar en nombre del actor aunque
                    # exista un subconjunto previamente marcado: sigue siendo
                    # su decisión. El motor no recibe ninguna acción.
                    pausa={"paso":i+1,"asiento":j,"turno":g.state.turno,
                           "motivo":bloqueo or origen.removeprefix("fallback_"),
                           "familia":familia,"solicitud":id_ronda,
                           "reserva_continuacion":reserva}
                    cuentas[j]["pausa_continuacion"]+=1
                    estado="interrumpida"
                    break
                if origen!="actor_real":
                    if af is None:
                        af=P.elegir_accion_piloto(g,ac,rng)
                    ses.aplicar_local(af,origen=origen)
                    elecciones_tipo[j][_tipo(af)]+=1
                registro=ses.registro_privado[-1]
                assert registro["asiento"]==j
                cuentas[j][origen]+=1
                clave=registro["accion"]
                continuidad.despues(g,j,clave[0],origen,anterior_cont)
                nd.write(codificar({"paso":i+1,"asiento":j,"accion":clave,"origen":origen,
                   "fase":tp,"familia":familia,"solicitud":id_ronda,
                   "motivo_actor":ans["motivo"] if origen=="actor_real" else None,
                   "preparacion":modo_preparado,"politica_fallback":politica,
                    "protocolo_continuidad":2,"reserva_continuacion":reserva})+"\n")
                np.write(codificar({"paso":i+1,"asiento":j,"turno_despues":g.state.turno,
                    "tipo":af.tipo.value if af is not None and clave[0] not in
                    ("elegir_cartas","elegir_opcion","elegir_orden") else
                    "seleccion_privada" if clave[0] in ("elegir_cartas","elegir_opcion","elegir_orden") else clave[0],
                    "origen":origen,"fase":tp,"familia":familia,"preparacion":modo_preparado,
                    "politica_fallback":politica,"reserva_continuacion":reserva,
                    "antes":before,"despues":_contadores(g)})+"\n")
                nd.flush();np.flush()
            else:
                if g.elecciones:
                    asiento=g.quien_decide()
                    if continuidad.protege(g,asiento):
                        pausa={"paso":max_pasos+1,"asiento":asiento,"turno":g.state.turno,
                               "motivo":"limite_pasos","familia":None,"solicitud":None,
                               "reserva_continuacion":False}
                        cuentas[asiento]["pausa_continuacion"]+=1
                        estado="interrumpida"
        except KeyboardInterrupt:
            estado="interrumpida"
        except ContradiccionMotor:
            estado="contradiccion_motor"
        if estado=="limite" and g.state.terminada:
            estado="terminada"
    met={"estado":estado,"ganador":g.state.ganador,"nulo":g.state.duelo_nulo,
         "turno":g.state.turno,"segundos":round(time.monotonic()-comienzo,3),
         "controles_asiento":[dict(x) for x in cuentas],"consultas_por_familia":[dict(x) for x in familia_q],
         "tipos_por_asiento":[dict(x) for x in elecciones_tipo],
         "alertas_host":alertas_host,"eventos_sha256":P._sha([e.to_dict() for e in g.log.events]),
         "semilla_host":semilla,"aislamiento_formal":False,"prefijo_reanudado":desde,
         "protocolo_continuidad":2,"pausa_continuacion":pausa,
         "pausas_continuacion_reanudadas":pausas_hist}
    _escribir(resumen,met,unico=True)
    fin={"v":1,"fin":True,"estado":estado}
    if pausa:
        fin["pausa_continuacion"]={k:pausa[k] for k in ("paso","asiento","motivo")}
    _escribir(spool/"solicitud.json",fin)
    return met


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mazo_a",type=Path);ap.add_argument("mazo_b",type=Path)
    ap.add_argument("--modo",required=True,choices=["laboratorio-ia-doble"])
    ap.add_argument("--semilla",type=int,required=True)
    ap.add_argument("--carpeta-privada-nueva",type=Path,required=True)
    ap.add_argument("--reanudar-solo-host",type=Path)
    ap.add_argument("--max-pasos",type=int,default=3400)
    ap.add_argument("--timeout-segundos",type=int,default=105)
    ap.add_argument("--consultas-por-asiento",type=int,default=36)
    a=ap.parse_args(argv)
    if not (1<=a.max_pasos<=5000 and 3<=a.timeout_segundos<=180 and 1<=a.consultas_por_asiento<=40):
        ap.error("fuera de límites de laboratorio")
    db,mazos=S._mazos((a.mazo_a,a.mazo_b))
    d=a.carpeta_privada_nueva
    d.mkdir(exist_ok=False)
    spool=d/"puente";spool.mkdir(exist_ok=False)
    summary=partido(db,mazos,a.semilla,spool,d/"acciones-host.jsonl",d/"traza-compartible.jsonl",
                    d/"resumen-host.json",max_pasos=a.max_pasos,timeout=a.timeout_segundos,
                    max_por_asiento=a.consultas_por_asiento,reanudar=a.reanudar_solo_host)
    print(codificar({"estado":summary["estado"],"turno":summary["turno"],
                     "controles":summary["controles_asiento"],
                     "pausa_continuacion":summary["pausa_continuacion"]}))
    return 0 if summary["estado"]=="terminada" else 2


if __name__=="__main__":
    raise SystemExit(main())
