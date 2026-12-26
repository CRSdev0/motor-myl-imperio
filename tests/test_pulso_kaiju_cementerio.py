"""Regresión por API de la cláusula de Cementerio de Pulso Kaiju #4046."""
from __future__ import annotations

import traceback
import unittest

from myl.engine import Action, ActionType as A, GameError, Zone as Z, TP
from myl.engine import continuas as C
from tests.test_titanes_pulso_mixto import escena, poner, ofertas, aplicar, avanzar
from tests.titanes_reparto_api import elegir_busqueda_repartida


ESPECIE = {"talisman": 4052, "oro": 25, "totem": 1226, "arma": 2248}


def una_opcion(g, uids):
    sel=tuple(sorted(uids))
    a=next((a for a in g.acciones_legales() if a.tipo is A.ELEGIR_CARTAS
            and tuple(sorted(a.uids))==sel),None)
    assert a is not None, (sel,g.elecciones[0].clave,
                           [str(a) for a in g.acciones_legales()][:16])
    aplicar(g,a)


def reparto_1(g,uid,verbo):
    e=g.elecciones[0]
    assert verbo in (e.clave+e.prompt).casefold(),(e.clave,e.prompt,verbo)
    una_opcion(g,(uid,))
    if g.elecciones and g.elecciones[0] is e:
        una_opcion(g,(uid,))


def entrar_a_vigilia_contexto(g,j):
    # Escena de turno posterior, no una prueba de transición de turnos.
    g.state.turno+=1
    g.state.activo=g.state.turno_de=g.state.prioridad=j
    g.state.inactivo=1-j
    g.state.tp=TP.VIGILIA_LIBRE


def activar(g,tr):
    opts=[a for a in g.acciones_legales() if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==tr.uid]
    assert opts,(g.state.tp,g.quien_decide(),tr.uid)
    aplicar(g,opts[0])
    avanzar(g,lambda:bool(g.elecciones) and g.elecciones[0].tipo.value=="cartas")
    assert g.elecciones and "barajar" in g.elecciones[0].clave


def identidad(g,c):
    imp=g.db.get(c.def_id)
    return {"numero":imp.numero,"def_id":c.def_id,"tipo":g.state.tipo_efectivo(c).value,
            "uid":c.uid,"dueno":c.owner,"zona":c.zona.value}


def sonda(j,modo):
    g=escena(j);k=1-j
    p=poner(g,j,4046,Z.MANO)
    assert p.def_id == 60046
    mano,barajar,aliado=[poner(g,j,n,Z.CASTILLO) for n in (4009,4066,4075)]
    for z in (j,k):
        for _ in range(10): poner(g,z,4286,Z.CASTILLO)
    poner(g,j,227,Z.RESERVA_ORO)
    aplicar(g,next(a for a in ofertas(g,p) if not a.sin_coste))
    elegir_busqueda_repartida(g,(mano,barajar,aliado),(mano,))
    avanzar(g)
    assert mano.zona is Z.MANO and barajar.zona is Z.CEMENTERIO and aliado.zona is Z.CEMENTERIO
    assert p.zona is Z.CEMENTERIO
    esperado="Destierro"
    actor=j if modo in ("aliado_fuente_propia","aliado_de_otro_cementerio") else k
    objetivo=aliado
    if modo in ESPECIE:
        objetivo=poner(g,j,ESPECIE[modo],Z.CEMENTERIO)
    elif modo=="su_propio_pulso":
        objetivo=p
    elif modo=="aliado_de_otro_cementerio":
        objetivo=poner(g,k,4075,Z.CEMENTERIO)
    elif modo=="aliado_oponente_protegido":
        esperado="Cementerio"
    elif modo=="rival_baraja_aliado":
        esperado="Castillo"
    fuente=poner(g,actor,2164,Z.RESERVA_ORO)
    entrar_a_vigilia_contexto(g,actor)
    if modo=="aliado_tras_salir_pulso":
        activar(g,fuente)
        reparto_1(g,p.uid,"barajar")
        if g.elecciones:
            una_opcion(g,())
        avanzar(g)
        assert p.zona is Z.CASTILLO
        entrar_a_vigilia_contexto(g,actor)
    antes=identidad(g,objetivo)
    # Diagnóstico puro, no se usa para modificar el estado ni forzar traslados.
    puro=g.puede_desterrar(objetivo,fuente=fuente,controlador=actor)
    r0=[{"clave":r.clave,"fuente":r.fuente_uid,"filtro":r.filtro}
        for r in C.restricciones_sobre(g,objetivo,"ser_desterrado")]
    off=len(g.log.events)
    activar(g,fuente)
    if modo=="rival_baraja_aliado":
        reparto_1(g,objetivo.uid,"barajar")
        if g.elecciones:
            una_opcion(g,())
        oferta=True; aceptado=True
    else:
        reparto_1(g,barajar.uid,"barajar")
        oferta=False;aceptado=False
        if g.elecciones:
            e=g.elecciones[0]
            assert "desterrar" in e.clave
            oferta=any(a.tipo is A.ELEGIR_CARTAS and objetivo.uid in a.uids
                       for a in g.acciones_legales())
            if oferta:
                reparto_1(g,objetivo.uid,"desterrar")
                aceptado=True
            else:
                try:
                    g.aplicar(Action.elegir_cartas((objetivo.uid,)))
                except GameError:
                    pass
                else:
                    aceptado=True
        if g.elecciones:
            avanzar(g)
    ids=[e.to_dict() for e in g.log.events[off:]]
    fin=identidad(g,objetivo)
    # Si está prohibido no prejuzgamos el menú; se debe verificar la zona.
    # En positivos exigimos que la acción aparezca y que se concrete.
    ok=fin["zona"]==esperado and (esperado=="Cementerio" or (oferta and aceptado))
    return {"modo":modo,"asiento_pulso":j,"pulso":identidad(g,p),
            "fuente":identidad(g,fuente),"antes":antes,"despues":fin,
            "destino_esperado":esperado,"oferta":oferta,"peticion_aceptada":aceptado,
            "puede_desterrar":puro,"restricciones_antes":r0,"ok":ok,"eventos":ids}


MODOS=(*ESPECIE,"su_propio_pulso","aliado_de_otro_cementerio",
       "aliado_fuente_propia","aliado_oponente_protegido",
       "rival_baraja_aliado","aliado_tras_salir_pulso")


class PulsoCementerio(unittest.TestCase):
    def test_alcance_real_por_impresion_y_zona(self):
        for j in (0,1):
            for modo in MODOS:
                with self.subTest(asiento=j,modo=modo):
                    r=sonda(j,modo)
                    self.assertTrue(r["ok"],{k:v for k,v in r.items() if k!="eventos"})


if __name__=="__main__":
    try:
        from job_pruebas import O,T,check,json_out
    except ModuleNotFoundError:
        unittest.main()
    else:
        check()
        data=[]
        for j in (0,1):
            for modo in MODOS:
                try:
                    r=sonda(j,modo)
                except Exception:
                    r={"modo":modo,"asiento_pulso":j,"ok":False,
                       "error_de_arnes":traceback.format_exc()}
                data.append(r)
                print(j,modo,r.get("destino_esperado"),r.get("despues"),
                      r.get("ok"),r.get("error_de_arnes",""),flush=True)
        json_out(O/f"{T}.json",data)
        raise SystemExit(0 if all(r["ok"] for r in data) else 1)
