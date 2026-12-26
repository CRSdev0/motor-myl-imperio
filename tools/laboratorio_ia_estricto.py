"""Árbitro de laboratorio estricto. Sin bot ni decisiones por cuenta del host."""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import sys
import time

if __package__ in (None,""):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from myl.agentes.contrato import codificar,decodificar,ContradiccionMotor
from myl.engine import Game,Action,ActionType as A,GameError
from tools import laboratorio_agentes as catalogo
from tools.laboratorio_ia_doble import _escribir,_rpc
from tools.sesion_agente_estricto import SesionEstricta


INVENTARIO=("acciones","objetivos","costes","modos_y_limites","contraste")
CAUSAS=frozenset(("omision","regla_incierta","evidencia_insuficiente","privacidad","otra"))
_ESTADOS_PAUSA=frozenset(("pausada","limite_pasos"))
_FAMILIAS_RESP=frozenset(("consultar","elegir","pausar"))


# Corte firmado del unico duelo estricto ya iniciado con Carcosa antigua.
# No es una opcion de juego: solo conserva el prefijo legado de este replay.
_CORTE_CARCOSA_996123 = "carcosa_publica_a_desde_238_996123"
_CARCOSA_H237 = "6f5d242b4d20e7853e1acaba334a9b7b4d94c56c0165bcefa4da8482f02379ee"
_CARCOSA_H238 = "e42ed24d3c75167732b4336156250db8ef752eec63f4e07c277eaf933f1b73fb"
_CARCOSA_MAZOS = ("fbcec76a006640aa83a69f8075f84e27be1e86fa5d9423aae2e9e83d132ef2a1",
                  "f48da38c3bd1645ff8faca0e7b19a5987edd069e728317ef6642dccc723f6da8")


def huella(g):
    return sha256(codificar([e.to_dict() for e in g.log.events]).encode("utf8")).hexdigest()


def _nuevo(db,mazos,semilla):
    return Game(mazos,db,seed=semilla,nombres=("A","B"),
                partida_id=f"laboratorio-estricto-{semilla}",modo_ventana_respuesta="siempre")


def _auto(g):
    if not(g.pendientes_mul or g.elecciones):
        g.auto_avanzar()


def _legales(g,j):
    return tuple(g.acciones_legales(j))


def _restaurar(g,ant,identidad):
    """La fuente es un archivo de checkpoint del host, no el buzón del actor."""
    a=json.loads((ant/"host"/"checkpoint.json").read_text(encoding="utf8"))
    if a["estado"] not in _ESTADOS_PAUSA|{"en_curso"} or a["identidad"]!=identidad:
        raise ValueError("no se puede reanudar con otra identidad o desde juego finalizado")
    filas=a["filas"]
    corte=a.get("compatibilidad_host")
    if corte is not None:
        if (corte!=_CORTE_CARCOSA_996123 or identidad["semilla_host"]!=996123
                or tuple(identidad["mazos_sha256"])!=_CARCOSA_MAZOS or len(filas)<239
                or filas[236]["huella_despues"]!=_CARCOSA_H237
                or filas[237]["huella_despues"]!=_CARCOSA_H238
                or filas[238]["asiento"]!=0 or "desterrar_no_oro" not in filas[238]["accion"]):
            raise ValueError("corte de compatibilidad Carcosa no autorizado para este prefijo")
        g._corte_carcosa_996123=corte
    corte_espada=a.get("compatibilidad_espada_host")
    if corte_espada is not None:
        if (corte!=_CORTE_CARCOSA_996123 or corte_espada!="espada_a_desde_417_996123"
                or len(filas)<417 or filas[415]["huella_despues"]!=
                  "ac1ed975da32f0c3f51a8d485eeaf9cf5ba0bd416fd449485014c3bffd358ea6"
                or filas[416]["asiento"]!=1 or filas[416]["accion"][:3]!=["activar_habilidad",87,0]):
            raise ValueError("corte de compatibilidad Espada no autorizado")
        g._corte_espada_996123=corte_espada
    corte_final=a.get("compatibilidad_espada_final_host")
    if corte_final is not None:
        if (corte_espada!="espada_a_desde_417_996123"
                or corte_final!="espada_final_a_despues_440_996123" or len(filas)<440
                or filas[439]["huella_despues"]!=
                  "56abfa386ea58e6e743bf00792e811aefa9f93d2f4fd8e12b65cc880c377f802"):
            raise ValueError("corte de Fase Final Espada no autorizado")
        g._corte_espada_final_996123=corte_final
    corte_eresh=a.get("compatibilidad_eresh_host")
    if corte_eresh is not None:
        if (corte_final!="espada_final_a_despues_440_996123"
                or corte_eresh!="eresh_reparto_a_desde_470_996123" or len(filas)<470
                or filas[468]["huella_despues"]!=
                  "35b2ad7139970af203c0b004a7430d305e285d4ae15c45dc0ec57fe0b8df1206"
                or filas[469]["asiento"]!=0 or filas[469]["accion"][:3]!=["activar_habilidad",20,1]):
            raise ValueError("corte de Ereshkigal no autorizado")
        g._corte_eresh_996123=corte_eresh
    corte_eresh_ext=a.get("compatibilidad_eresh_exterior_host")
    if corte_eresh_ext is not None:
        if (corte_eresh!="eresh_reparto_a_desde_470_996123"
                or corte_eresh_ext!="eresh_exterior_desde_475_996123" or len(filas)<475
                or filas[473]["huella_despues"]!=
                  "e04aad5565e1f22e887c55108d6b1d54b81446c8cd0fa13168bb2738e9442377"
                or filas[474]["asiento"]!=0 or filas[474]["solicitud"]!=496
                or filas[474]["accion"][0]!="no_responder"):
            raise ValueError("corte del disparo exterior de Ereshkigal no autorizado")
        g._corte_eresh_exterior_996123=corte_eresh_ext
    corte_tam=a.get("compatibilidad_tamales_host")
    if corte_tam is not None:
        if (corte_eresh_ext!="eresh_exterior_desde_475_996123"
                or corte_tam!="tamales_a_desde_515_996123" or len(filas)<515
                or filas[513]["huella_despues"]!=
                  "1076d2de7053d2df1fd5434cccc74affe2d1df687a19be13bbfaf5b34a72c235"
                or filas[514]["asiento"]!=0 or filas[514]["solicitud"]!=540
                or filas[514]["accion"][0]!="elegir_cartas" or filas[514]["accion"][3]!=[-1]):
            raise ValueError("corte de Tamales no autorizado")
        g._corte_tamales_996123=corte_tam
    for i,f in enumerate(filas,1):
        if corte_tam is not None:
            g._tamales_objetivos_legado_en_replay=i<515
        if corte_eresh_ext is not None:
            g._eresh_externo_legado_en_replay=i<475
        if corte_eresh is not None:
            g._eresh_reparto_legado_en_replay=i<470
        if corte_final is not None:
            g._espada_final_legado_en_replay=i<=440
        if corte_espada is not None:
            g._espada_barajar_legado_en_replay=i<417
        if corte is not None:
            g._carcosa_publica_legado_en_replay=i<238
        _auto(g)
        j=g.quien_decide()
        if f["asiento"]!=j or f["paso"]!=i or f["origen"] not in (
                "agente","forzada_revisada_por_agente"):
            raise ValueError("prefijo sin decisión verificable del actor")
        if not _inventario_valido(f["inventario"]):
            raise ValueError("inventario de prefijo inválido")
        k=f["accion"]
        x=next((u for u in _legales(g,j) if codificar(u.key())==codificar(k)),None)
        if x is None and k[0] in ("declarar_ataque","declarar_bloqueo"):
            if k[0]=="declarar_ataque":
                x=Action.atacar(k[3])
            else:
                x=Action(A.DECLARAR_BLOQUEO,pares=tuple(tuple(y) for y in k[4]))
            g.validar_declaracion_combate(x,j)
        if x is None:
            raise ValueError("acción del prefijo no reproducible")
        g.aplicar(x)
        if huella(g)!=f["huella_despues"]:
            raise ValueError("diferencia de eventos al reproducir prefijo")
    if a["avanzado"]:
        if corte_final is not None:
            g._espada_final_legado_en_replay=len(filas)<440
        _auto(g)
    if huella(g)!=a["huella"]:
        raise ValueError("checkpoint distinto del árbitro")
    if g.state.terminada:
        raise ValueError("el prefijo ya está terminado")
    return filas,a["ticket"],a["pausas"],a["consultas"]


def _inventario_valido(d):
    return (type(d) is dict and set(d)==set(INVENTARIO)
            and all(type(x) is str and x.strip() and len(x)<=420 for x in d.values()))


def _respuesta(p,q):
    if (type(q) is not dict or set(q)!={"solicitud","asiento","ventana","respuesta"}
            or any(type(q[k]) is not type(p[k]) or q[k]!=p[k]
                   for k in ("solicitud","asiento","ventana"))):
        return None
    r=q["respuesta"]
    if type(r) is not dict:
        return None
    op=r.get("operacion")
    if op=="consultar":
        return r if set(r)=={"operacion","intencion"} and type(r["intencion"]) is dict else None
    if op=="elegir":
        return r if (set(r)=={"operacion","id","inventario"} and type(r["id"]) is str
                and len(r["id"])<=72 and _inventario_valido(r["inventario"])) else None
    if op=="pausar":
        return r if ({"operacion","causa","inventario"}<=set(r)<={"operacion","causa","inventario","intencion"}
                and ("intencion" not in r or type(r["intencion"]) is dict)
                and type(r["causa"]) is str and r["causa"] in CAUSAS
                and _inventario_valido(r["inventario"])) else None
    return None


def pedir(sp,pack,timeout):
    ticket=pack["solicitud"]
    _escribir(sp/"solicitud.json",pack)
    ruta=sp/f"respuesta-{ticket}.json"
    fin=time.monotonic()+timeout
    while time.monotonic()<fin:
        if (sp/"detener").exists():
            return None,"pausa_operador"
        if ruta.is_file():
            try:
                if ruta.stat().st_size>16384:
                    return None,"ticket_invalido"
                return decodificar(ruta.read_text(encoding="utf8")),None
            except (OSError,ValueError,UnicodeError):
                return None,"ticket_invalido"
        time.sleep(.10)
    return None,"timeout"


def _vista(s,legales,ind,nonce,resultado,inform,forzada):
    o=s.observar()
    v=o["vista"]
    # No usar el empaquetador híbrido: recorta a 24 opciones. Aquí las
    # descripciones finitas no se cortan; las combinaciones usan preflight.
    for p in v["jugadores"]:
        if p["asiento"]!=s.j and not p["mano_publica"] and "mano" in p:
            raise ValueError("proyección de Mano no autorizada")
    datos={k:o[k] for k in ("eleccion","etapa","responde_a","oro_virtual_propio","costes_propios")
           if k in o}
    return {"v":1,"solicitud":ind,"asiento":s.j,"ventana":nonce,
        "vista":v,"opciones":o["opciones"],"detalle":datos,
        "tipo_ventana":"revisar_unicidad" if forzada else "elegir",
        "auditoria_interfaz":{"familias":inform["familias"],
            "poda_combate":s.es_combate(),"reglas_completas_verificadas":False},
        "resultado_consulta":resultado,"inventario_requerido":list(INVENTARIO)}


def _instantanea_consulta(g):
    e=tuple((p.tipo.value,p.jugador,tuple(p.eleccion_uids)) for p in g.elecciones)
    return g.state.turno,g.state.tp,g.quien_decide(),e,len(g.log.events),g.rng.getstate()


def _checkpoint(host,g,identidad,filas,ticket,pausas,consultas,estado,avanzado):
    doc={"identidad":identidad,"filas":filas,"ticket":ticket,"pausas":pausas,
        "consultas":consultas,"estado":estado,"avanzado":avanzado,"huella":huella(g)}
    corte=getattr(g,"_corte_carcosa_996123",None)
    if corte is not None:
        doc["compatibilidad_host"]=corte
    corte_espada=getattr(g,"_corte_espada_996123",None)
    if corte_espada is not None:
        doc["compatibilidad_espada_host"]=corte_espada
    corte_final=getattr(g,"_corte_espada_final_996123",None)
    if corte_final is not None:
        doc["compatibilidad_espada_final_host"]=corte_final
    corte_eresh=getattr(g,"_corte_eresh_996123",None)
    if corte_eresh is not None:
        doc["compatibilidad_eresh_host"]=corte_eresh
    corte_eresh_ext=getattr(g,"_corte_eresh_exterior_996123",None)
    if corte_eresh_ext is not None:
        doc["compatibilidad_eresh_exterior_host"]=corte_eresh_ext
    corte_tam=getattr(g,"_corte_tamales_996123",None)
    if corte_tam is not None:
        doc["compatibilidad_tamales_host"]=corte_tam
    _escribir(host/"checkpoint.json",doc)


def _contar_estado(g):
    return [{"asiento":i,"mano":len(p.mano),"castillo":len(p.castillo),
             "reserva":len(p.reserva_oro),"pagado":len(p.oro_pagado),
             "defensa":len(p.linea_defensa),"ataque":len(p.linea_ataque),
             "apoyo":len(p.linea_apoyo),"cementerio":len(p.cementerio),
             "destierro":len(p.destierro)} for i,p in enumerate(g.state.jugadores)]


def _auditar_ejecucion(g,desde,antes):
    """Solo cantidades públicas. No convertir un presupuesto en pago final."""
    ev=[e for e in g.log.events[desde:] if e.destinatarios_privados is None]
    pagos=[]
    verbos={"pagar","descartar","botar","desterrar","destruir","mostrar",
            "subir","barajar","poner_en_castillo","sacrificar","convertir_oro_sin_habilidad"}
    for e in ev:
        d=e.datos
        if e.tipo=="coste_pagado" and type(d.get("coste")) is int:
            pagos.append({"asiento":e.jugador,"tipo":"oro","importe":d["coste"],
                         "pagos_fisicos":len(d.get("oros") or ()),
                         "unidades_virtuales":int(d.get("virtual") or 0)})
        elif e.tipo=="coste_accion" and d.get("accion") in verbos:
            pagos.append({"asiento":e.jugador,"tipo":"accion","verbo":d["accion"],
                         "cantidad":d.get("n"),"oro_declarado":d.get("oro")})
    return {"antes":antes,"despues":_contar_estado(g),"pagos_registrados":pagos,
            "eventos_publicos":dict(Counter(e.tipo for e in ev)),
            "sin_pago_aun_no_significa_gratis": not pagos}


def _datos_fila(f):
    return {k:f[k] for k in ("paso","asiento","origen","familia","turno","fase","auditoria","ejecucion")}


def arbitrar(g,carpeta,identidad,*,max_pasos,timeout,obtener=pedir,reanudar=None):
    """Serial. Si no consta una elección del mismo asiento, no aplica."""
    carpeta.mkdir(exist_ok=False)
    host=carpeta/"host";host.mkdir()
    sp=carpeta/"buzon";sp.mkdir()
    filas,ticket,pausas,consultas=[],0,[],[]
    if reanudar is not None:
        filas,ticket,pausas,consultas=_restaurar(g,reanudar,identidad)
    sesiones=[SesionEstricta(g,j) for j in (0,1)]
    pausa=None;estado="limite_pasos"
    avanzado=False
    try:
        while len(filas)<max_pasos:
            _auto(g);avanzado=True
            if g.state.terminada:
                estado="terminada"
                break
            j=g.quien_decide()
            s=sesiones[j]
            paso=len(filas)+1
            fase=g.state.tp.name
            turn=g.state.turno
            legales=_legales(g,j)
            if not legales and not s.es_combate():
                pausa={"paso":paso,"asiento":j,"motivo":"sin_oferta_motor"}
                break
            completa,inform=s.medir(legales)
            if not completa:
                # Esto incluye una única acción visible que en realidad es
                # parte de una superficie incompleta: NO la tratamos como forzada.
                pausa={"paso":paso,"asiento":j,"motivo":"cobertura",
                       "diagnostico_host":inform}
                # La cobertura incompleta nunca significa que una jugada sea
                # ilegal. Dejamos una vista de consulta para el mismo asiento,
                # sin token ejecutable; consulta profunda exige otro snapshot.
                d=s._decision()
                _escribir(sp/"diagnostico-visible.json",{"asiento":j,"paso":paso,
                    "modo":"solo_consulta_sin_ejecucion","vista":d.vista.documento,
                    "opciones_visibles":[{k:v for k,v in o.items() if k!="id"} for o in d.menu],
                    "motivo":"representacion_incompleta"})
                break
            forzada=not s.es_combate() and len({a.key() for a in legales})==1
            nonce=secrets.token_hex(16)
            preparadas=set()
            consultada=None
            for n in range(25):
                ticket+=1
                _checkpoint(host,g,identidad,filas,ticket,pausas,consultas,"en_curso",avanzado)
                pack=_vista(s,legales,ticket,nonce,consultada,inform,forzada)
                dato,error=obtener(sp,pack,timeout)
                r=_respuesta(pack,dato)
                if error or r is None:
                    pausa={"paso":paso,"asiento":j,"motivo":error or "ticket_invalido",
                           "solicitud":ticket}
                    break
                op=r["operacion"]
                if op=="pausar":
                    pausa={"paso":paso,"asiento":j,"motivo":r["causa"],
                           "solicitud":ticket,"inventario_host":r["inventario"],
                           "intencion_host":r.get("intencion")}
                    break
                vis=s.observar()
                if op=="consultar":
                    antes=_instantanea_consulta(g)
                    q=_rpc(s,vis,"preparar",intencion=r["intencion"])
                    if antes!=_instantanea_consulta(g):
                        raise ContradiccionMotor("la consulta no fue pura")
                    bien=q["tipo"]=="validada_sin_ejecutar"
                    consultada=q if bien else {"tipo":"no_validada","codigo":q.get("codigo","no_validada")}
                    consultas.append({"paso":paso,"asiento":j,"solicitud":ticket,
                                     "validada":bien,"muto":False})
                    if bien:
                        preparadas.add(q["opcion"]["id"])
                    continue
                of={o["id"] for o in pack["opciones"]}
                if r["id"] not in of|preparadas:
                    pausa={"paso":paso,"asiento":j,"motivo":"opcion_no_identificada",
                           "solicitud":ticket}
                    break
                antes=_contar_estado(g); desde=len(g.log.events)
                rec=_rpc(s,vis,"elegir",id=r["id"])
                if rec["tipo"]!="aplicada":
                    if rec.get("codigo")=="sesion_detenida":
                        raise ContradiccionMotor("el motor no aceptó la decisión validada")
                    pausa={"paso":paso,"asiento":j,"motivo":"rechazo_de_contrato","solicitud":ticket}
                    break
                huella_nueva=huella(g)
                decision=s.registro_privado[-1]
                filas.append({"paso":paso,"asiento":j,"origen":
                    "forzada_revisada_por_agente" if forzada else "agente",
                    "familia":decision["accion"][0],"fase":fase,"turno":turn,
                    "solicitud":ticket,"inventario":r["inventario"],"accion":decision["accion"],
                    "huella_despues":huella_nueva,"auditoria":inform,
                    "ejecucion":_auditar_ejecucion(g,desde,antes)})
                avanzado=False
                _checkpoint(host,g,identidad,filas,ticket,pausas,consultas,"en_curso",avanzado)
                break
            else:
                pausa={"paso":paso,"asiento":j,"motivo":"limite_consultas"}
            if pausa:
                break
        if g.state.terminada:
            estado="terminada"
        elif pausa:
            estado="pausada"
    except KeyboardInterrupt:
        pausa={"paso":len(filas)+1,"asiento":g.quien_decide(),"motivo":"pausa_operador"}
        estado="pausada"
    except ContradiccionMotor:
        pausa={"paso":len(filas)+1,"asiento":g.quien_decide(),"motivo":"contradiccion"}
        estado="contradiccion"
    if pausa:
        pausas.append(pausa)
    _checkpoint(host,g,identidad,filas,ticket,pausas,consultas,estado,avanzado)
    with (carpeta/"traza-redactada.jsonl").open("x",encoding="utf8",newline="\n") as w:
        for f in filas:
            w.write(codificar(_datos_fila(f))+"\n")
    resumen={"estado":estado,"pasos":len(filas),"turno":g.state.turno,"ganador":g.state.ganador,
             "por_asiento":[dict(Counter(f["origen"] for f in filas if f["asiento"]==j))
                           for j in (0,1)],
             "decisiones_piloto":0,"solicitudes":ticket,"consultas":len(consultas),
             "huella_host":huella(g),"aislamiento_formal":False,
             "pausa":{k:pausa[k] for k in ("paso","asiento","motivo")} if pausa else None,
             "reglas_totalmente_certificadas":False}
    _escribir(carpeta/"resumen.json",resumen,unico=True)
    _escribir(sp/"solicitud.json",{"v":1,"fin":True,"estado":estado,"pausa":resumen["pausa"]})
    return resumen


def _firma_ejecutor():
    """Identifica motor, catálogo y capa de protocolo sin soltar rutas al actor."""
    fuente=Path(__file__).resolve().parents[1]
    rutas=list((fuente/"myl").rglob("*.py"))+list((fuente/"datos").rglob("*.json"))
    rutas+=list(fuente.glob("myl_*.sqlite"))
    rutas.extend(fuente/"tools"/x for x in (
        "laboratorio_ia_estricto.py","sesion_agente_estricto.py","auditoria_opciones_estricta.py"))
    h=sha256()
    for p in sorted(rutas):
        h.update(str(p.relative_to(fuente)).encode("utf8"))
        hh=sha256()
        with p.open("rb") as rr:
            for chunk in iter(lambda:rr.read(1_048_576),b""):
                hh.update(chunk)
        h.update(hh.digest())
    return h.hexdigest()


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mazo_a",type=Path)
    ap.add_argument("mazo_b",type=Path)
    ap.add_argument("--modo",choices=["laboratorio-ia-estricto"],required=True)
    modos=ap.add_mutually_exclusive_group(required=True)
    modos.add_argument("--solo-preparar",action="store_true")
    modos.add_argument("--ejecutar-duelo-autorizado",action="store_true")
    ap.add_argument("--semilla",type=int)
    ap.add_argument("--pago-fisico-interactivo",action="store_true")
    ap.add_argument("--carpeta-privada-nueva",type=Path)
    ap.add_argument("--reanudar-solo-host",type=Path)
    ap.add_argument("--max-pasos",type=int,default=1400)
    ap.add_argument("--timeout-segundos",type=int,default=105)
    a=ap.parse_args(argv)
    if a.solo_preparar and (a.reanudar_solo_host or a.carpeta_privada_nueva):
        ap.error("preparar no crea un duelo ni un checkpoint")
    if a.ejecutar_duelo_autorizado and (a.semilla is None or a.carpeta_privada_nueva is None):
        ap.error("falta la semilla o carpeta nueva")
    if not (1<=a.max_pasos<=5000 and 3<=a.timeout_segundos<=300):
        ap.error("límite del laboratorio")
    rutas=(a.mazo_a,a.mazo_b)
    db,mazos=catalogo._mazos(rutas)
    identidad={"mazos_sha256":[sha256(p.read_bytes()).hexdigest() for p in rutas],
               "semilla_host":a.semilla}
    if a.solo_preparar:
        print(codificar({"estado":"preparado_no_iniciado","partidas_iniciadas":0,
                "modo":"laboratorio-ia-estricto","mazos_validados":2}))
        return 0
    identidad['ejecutor_host_sha256']=_firma_ejecutor()
    g=_nuevo(db,mazos,a.semilla)
    if a.pago_fisico_interactivo:
        identidad["pago_fisico_interactivo"]=True
        g._pago_fisico_interactivo=True
    s=arbitrar(g,a.carpeta_privada_nueva,identidad,max_pasos=a.max_pasos,
               timeout=a.timeout_segundos,reanudar=a.reanudar_solo_host)
    print(codificar({k:s[k] for k in ("estado","pasos","pausa","decisiones_piloto")}))
    return 0 if s["estado"]=="terminada" else 2


if __name__=="__main__":
    raise SystemExit(main())
