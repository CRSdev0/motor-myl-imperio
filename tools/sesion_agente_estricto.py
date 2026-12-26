"""Sesión estricta local: oferta y consulta, nunca política de juego."""
from __future__ import annotations

from myl.agentes.contrato import SesionAgente, ErrorContrato, codificar
from myl.engine import Action, ActionType as A, GameError
from myl.agentes.perfil_estricto import completar_superficie
from tools.auditoria_opciones_estricta import auditar_acciones

_COMBATE={"DECLARAR_ATAQUE":A.DECLARAR_ATAQUE,"DECLARAR_BLOQUEO":A.DECLARAR_BLOQUEO}
_CAMPOS={"tipo","carta","objetivo","cartas","pares","via","modo","pago_cartas",
         "clave_pago","paso_seleccion","agregar","coste_oro","coste_base_oro",
         "creditos_propios","coste","opcion","orden","destino","pago_virtual",
         "disparos","siguiente","oro_virtual","oro_fisico_requerido","pago_alternativo",
         "otros_costes_declarados","coste_declarado","cotizacion_oro_motor","ventana"}


class SesionEstricta(SesionAgente):
    def __init__(self,g,j):
        super().__init__(g,j,sombra=False,laboratorio_doble=True)
        self.g=g
        self.j=j
        self._estricta=None

    def _decision(self):
        d=super()._decision()
        if d is self._estricta:
            return d
        self._estricta=d
        g,j=self.g,self.j
        if not self.es_combate():
            completar_superficie(g,j,d,g.acciones_legales(j))
            if d.menu:
                d.alcance="laboratorio_estricto"
        elif d.alcance=="combate_sugerencias_no_exhaustivas":
            # Forma completa para COMBINAR los participantes a través de una
            # consulta exacta. Las filas sueltas son ejemplos, no el universo.
            et=d.extra["etapa"]
            if g.state.tp.name=="DECLARAR_ATAQUE":
                es=g.atacantes_posibles(j)
                et["minimo"]=1
                et["maximo"]=g.limite_atacantes(j)
                if et["maximo"] is None:
                    et["maximo"]=len(es)
                et["obligatorios"]=[d.vista.por_uid[x.uid] for x in g.atacantes_obligados(j)
                                     if x.uid in d.vista.por_uid]
            else:
                try:
                    g.validar_declaracion_combate(Action(A.DECLARAR_BLOQUEO),j)
                    et["sin_bloqueos"]=True
                except GameError:
                    et["sin_bloqueos"]=False
            et["combinaciones"]="consulta exacta; las filas no son todas las combinaciones"
        return d

    def es_combate(self):
        g=self.g
        return (not(g.elecciones or g.pendientes_mul or g.state.ventana_fase)
                and g.state.tp.name in _COMBATE)

    def medir(self,legales):
        g,j=self.g,self.j
        d=self._decision()
        c=()
        if self.es_combate() and d.alcance=="combate_sugerencias_no_exhaustivas":
            c=(_COMBATE[g.state.tp.name],)
        emitidas=[d.opciones[q["id"]] for q in d.menu]
        informe=auditar_acciones(legales,emitidas,alcance=d.alcance,familias_compuestas=c)
        if c:
            et=d.extra["etapa"]
            if c[0] is A.DECLARAR_ATAQUE:
                vis=all(x.uid in d.vista.por_uid for x in g.atacantes_posibles(j))
                vis=vis and all(x.uid in d.vista.por_uid for x in g.atacantes_obligados(j))
            else:
                vis=all(u in d.vista.por_uid for u in g.atacantes)
                vis=vis and all(x.uid in d.vista.por_uid for x in g.state.jugadores[j].linea_defensa)
            completa=vis and isinstance(et,dict)
        else:
            formas={}
            for q in d.menu:
                f=codificar({k:v for k,v in q.items() if k!="id"})
                formas.setdefault(f,set()).add(q["id"])
            duplicadas=sum(len(x)>1 for x in formas.values())
            informe["formas_distintas_con_la_misma_descripcion"]=duplicadas
            completa=bool(d.menu) and informe["coincide_oferta_enumerada"] and not duplicadas
        return completa,informe

    def _intencion(self,d,i):
        if type(i) is not dict:
            raise ErrorContrato("intencion_no_admitida")
        if self.es_combate():
            # Los pares se construyen con referencias de la vista actual.
            # El motor, no el puente, decide topes y bloqueos obligados.
            if d.alcance!="combate_sugerencias_no_exhaustivas":
                raise ErrorContrato("intencion_no_admitida")
            et=d.extra["etapa"]
            if i.get("tipo")=="declarar_ataque" and et["tipo"]=="declarar_ataque":
                x=i.get("cartas")
                if (set(i)!={"tipo","cartas"} or not self._lista(x) or not x
                    or any(type(r) is not str or r not in et["posibles"] for r in x)
                    or len(set(x))!=len(x)):
                    raise ErrorContrato("intencion_no_admitida")
                return Action.atacar(d.vista.por_ref[r] for r in x)
            if i.get("tipo")=="declarar_bloqueo" and et["tipo"]=="declarar_bloqueo":
                x=i.get("pares")
                if (set(i)!={"tipo","pares"} or not self._lista(x) or
                    any(type(p) is not list or len(p)!=2 or
                        any(type(r) is not str for r in p) or
                        p[0] not in et["defensores"] or p[1] not in et["atacantes"] for p in x)
                    or len({tuple(p) for p in x})!=len(x)):
                    raise ErrorContrato("intencion_no_admitida")
                return Action(A.DECLARAR_BLOQUEO,pares=tuple(sorted(
                    (d.vista.por_ref[b],d.vista.por_ref[a]) for b,a in x)))
            raise ErrorContrato("intencion_no_admitida")
        if not i or set(i)-_CAMPOS or type(i.get("tipo")) is not str:
            raise ErrorContrato("intencion_no_admitida")
        guard=lambda a: tuple(sorted(a)) if type(a) is list and all(type(x) is str for x in a) else codificar(a)
        coincidencias=[o for o in d.menu if all(k in o and guard(o[k])==guard(v) for k,v in i.items())]
        if len(coincidencias)!=1:
            # No afirmar que la regla prohíba algo que el puente no describe.
            raise ErrorContrato("intencion_no_identificada")
        return d.opciones[coincidencias[0]["id"]]

    def _preparar(self,req,d):
        if self.es_combate():
            r=super()._preparar(req,d)
            # La asignación exacta sí prueba esa combinación, no todo el conjunto.
            return r
        if d.validaciones>=20:
            raise ErrorContrato("limite_decision")
        d.validaciones+=1
        a=self._intencion(d,req["intencion"])
        if a not in self.g.acciones_legales(self.j):
            raise ErrorContrato("no_legal")
        f=next(o for o in d.menu if d.opciones[o["id"]]==a)
        return {"v":1,"tipo":"validada_sin_ejecutar","opcion":f,"en_muestra":True}

    def _elegir(self,req,d):
        t=req.get("id")
        if type(t) is not str or t not in d.opciones:
            raise ErrorContrato("referencia_invalida")
        a=d.opciones[t]
        if self.es_combate():
            try:
                self.g.validar_declaracion_combate(a,self.j)
            except GameError:
                raise ErrorContrato("no_legal") from None
        elif a not in self.g.acciones_legales(self.j):
            raise ErrorContrato("no_legal")
        self._aplicar(a,"asiento_estricto")
        return {"v":1,"tipo":"aplicada"}

    def aplicar_local(self,*args,**kwargs):
        raise ErrorContrato("prohibido_elegir_local")
