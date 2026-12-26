"""Sondas nuevas, fixtures dirigidos Titanes. Lanzar solo en Job autorizado."""
from __future__ import annotations

import json

import unittest
from myl.engine import Action, ActionType as A, CardType, GameError, Zone
from myl.engine.timing import TP
from tests.plantilla_titanes import (
    activar_titanes, colocar_titanes, def_de_titanes, partida_titanes,
    relleno_titanes, responder_titanes,
)
from tests.test_sublote_titanes_f1e import _aliado_de_coste_y_raza

FAQ = "https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/"
TOR = "https://tor.myl.cl/carta/kvsm_titanes/furia_de_titan"
DAR = "https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view"
filas = []


def fila(id_, fuente, esperado, observado, *, oraculo="oficial", evidencia=None):
    estado = ("PASS" if esperado == observado else "DIFERENCIA") if oraculo == "oficial" else "EXPLORATORIO"
    filas.append(dict(id=id_, fuente=fuente, esperado=esperado, observado=observado,
                      estado=estado, oraculo=oraculo, evidencia=evidencia))


def vigilia(g, jugador, turno):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE


def caminar(g, condicion, *, turno_objetivo=None, actor_objetivo=None):
    for _ in range(150):
        if condicion(): return
        if g.state.terminada: raise AssertionError("fixture terminó antes del punto")
        if g.elecciones:
            responder_titanes(g)
            continue
        g.auto_avanzar()
        if condicion(): return
        if g.elecciones: continue
        st=g.state
        if turno_objetivo is not None and st.turno>turno_objetivo:
            raise AssertionError(("omitió ventana de ataque",turno_objetivo,actor_objetivo,st.turno,st.tp.name))
        menu=g.acciones_legales()
        entrar=(st.turno==turno_objetivo and st.turno_de==actor_objetivo)
        pasos=(A.CERRAR_VIGILIA,A.SALTAR_BATALLA) if entrar else (A.SALTAR_BATALLA,A.CERRAR_VIGILIA)
        pasos+=(A.CERRAR_VENTANA_ORO,A.CERRAR_VENTANA_FASE,A.CERRAR_FASE_FINAL,
                 A.PASAR_PRIORIDAD,A.DESCARTAR)
        act=next((a for t in pasos for a in menu if a.tipo is t),None)
        if act is None:
            # Si el punto previo ofrece combate y no deja saltarlo, resolver
            # solo el mínimo legal, luego bloqueo vacío o mínimo obligatorio.
            tipos=(A.DECLARAR_ATAQUE,A.DECLARAR_BLOQUEO)
            cands=[a for a in menu if a.tipo in tipos]
            if cands:
                act=min(cands,key=lambda a:(len(a.uids)+len(a.pares),str(a)))
        if act is None:
            raise AssertionError(("sin decisión ofrecida",st.turno,st.tp.name,[str(a) for a in menu]))
        g.aplicar(act)
    raise AssertionError("No se alcanzó el punto por API")


def jugar_oferta(g, carta, *, elegir=()):
    j = carta.owner
    opciones = [a for a in g.acciones_legales(j)
                if a.uid == carta.uid and a.tipo is Action.jugar(carta.uid).tipo]
    if not opciones:
        raise AssertionError(f"No aparece oferta de juego: {carta.uid}")
    a = next((a for a in opciones if a.objetivo in elegir), opciones[0])
    g.aplicar(a)
    responder_titanes(g, elegir=elegir)
    if g.elecciones:
        raise AssertionError("No terminó la resolución")


def mesa_furia(seed):
    g = partida_titanes(seed)
    relleno_titanes(g, 0, Zone.CASTILLO, 16, excluir=(4110, 4284))
    relleno_titanes(g, 1, Zone.CASTILLO, 16, excluir=(4110, 4284))
    ref = _aliado_de_coste_y_raza(g, 0, Zone.LINEA_DEFENSA, 1, min_f=2, max_f=2)
    rival = _aliado_de_coste_y_raza(g, 1, Zone.LINEA_DEFENSA, 2, min_f=3, max_f=3)
    furia = colocar_titanes(g, 0, 4284, Zone.MANO)
    vigilia(g, 0, 1)
    jugar_oferta(g, furia, elegir=(ref.uid,))
    if furia.zona is not Zone.DESTIERRO:
        raise AssertionError("Furia no se resolvió")
    return g, ref, rival


def sonda_ataque(g, ref, atacante, *, turno, espera, id_, fuente, oraculo="oficial"):
    apoyo=_aliado_de_coste_y_raza(g,1,Zone.LINEA_DEFENSA,1,min_f=1,max_f=1)
    apoyo.turno_entrada_juego=0
    atacante.turno_entrada_juego=0
    caminar(g,lambda:g.state.turno>=turno and g.state.turno_de==1 and g.state.tp is TP.DECLARAR_ATAQUE, turno_objetivo=turno, actor_objetivo=1)
    turno=g.state.turno
    assert Action.atacar((apoyo.uid,)) in g.acciones_legales(), "No hay control positivo de ataque"
    candidato = Action.atacar((atacante.uid,))
    ofrecida = candidato in g.acciones_legales(1)
    evidencia = dict(turno=turno, uid_atacante=atacante.uid, uid_ref=ref.uid,
                     carta_ref=g.state.nombre_de(ref), carta_atacante=g.state.nombre_de(atacante),
                     fuerza_ref=g.fuerza_efectiva(ref), zona_ref=ref.zona.value,
                     identidad_ref=g.state.identidad_copia(ref),
                     fuerza_atacante=g.fuerza_efectiva(atacante))
    try:
        g.aplicar(candidato)
    except GameError as err:
        evidencia["rechazo"] = str(err)
    fila(id_, fuente, {"oferta": espera, "pasa_a_ataque": espera},
         {"oferta": ofrecida, "pasa_a_ataque": atacante.zona is Zone.LINEA_ATAQUE},
         oraculo=oraculo, evidencia=evidencia)


def furia():
    g, ref, a = mesa_furia(84281)
    sonda_ataque(g, ref, a, turno=2, espera=False, id_="4284-control-2v3", fuente=FAQ)
    g, ref, a = mesa_furia(84282)
    kai = colocar_titanes(g, 1, 4110, Zone.LINEA_DEFENSA)
    caminar(g,lambda:g.state.turno>=2 and g.state.turno_de==1 and g.state.tp is TP.VIGILIA_LIBRE)
    activar_titanes(g, kai, 0, ref.uid)
    if g.fuerza_efectiva(ref) != g.fuerza_efectiva(a):
        raise AssertionError("Kai no igualó la Fuerza en el fixture")
    sonda_ataque(g, ref, a, turno=2, espera=True, id_="4284-Kai-igualdad", fuente=FAQ)
    g, ref, a = mesa_furia(84283)
    caminar(g,lambda:g.state.turno>=3 and g.state.turno_de==0 and g.state.tp is TP.PONER_ORO)
    fila("4284-primer-turno-propio",TOR,3,g.state.turno,
         evidencia={"decisor":g.quien_decide(),"fase":g.state.tp.name})
    sonda_ataque(g, ref, a, turno=4, espera=True, id_="4284-no-revivir-T4", fuente=TOR)
    g, ref, a = mesa_furia(84285)
    g.destruir(ref)
    responder_titanes(g)
    if ref.zona is not Zone.CEMENTERIO:
        raise AssertionError("Salida sin retorno no se reprodujo")
    sonda_ataque(g, ref, a, turno=2, espera=True,
                 id_="4284-sale-sin-retorno", fuente=FAQ)

class CampanaFuria4284(unittest.TestCase):
    def test_furia_vida_completa_por_api(self):
        filas.clear()
        furia()
        self.assertEqual(len(filas), 5)
        self.assertTrue(all(f["estado"]=="PASS" for f in filas), filas)

    def test_estado_expiracion_sin_asumir_alternancia(self):
        # Unidad aislada de tiempo, no pretende ejercitar una carta de turno extra.
        g, _, _ = mesa_furia(84301)
        st = g.state
        vieja=dict(uid=998, duracion="proximo_turno", dueno_efecto=0, turno_activacion=8)
        contrario=dict(vieja, uid=997, dueno_efecto=1)
        no_vencida=dict(vieja, uid=996, turno_activacion=9)
        otra_duracion=dict(vieja, uid=995, duracion="turno")
        st.protecciones_linea_ataque[:]=[vieja,contrario,no_vencida,otra_duracion]
        st.turno=9
        st.turno_de=0
        st.expirar_efectos_comienzo_turno(0)
        self.assertEqual(st.protecciones_linea_ataque,[contrario,no_vencida,otra_duracion])
        st.turno=10
        st.turno_de=0
        st.expirar_efectos_comienzo_turno(0)
        self.assertEqual(st.protecciones_linea_ataque,[contrario,otra_duracion])


if __name__=="__main__":
    unittest.main()
