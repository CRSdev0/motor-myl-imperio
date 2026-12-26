"""
Destrucción Urbana #4121 y #4181: rojo/verde conductual independiente.
No se modifica ningún programa ni se llama directamente al verbo probado.
Entrada de combate preparada por fixture; jugadas/elecciones/daño/vencimiento
recorren Game.acciones_legales / aplicar / auto_avanzar.
"""
from __future__ import annotations
import sys
from pathlib import Path as _Path
sys.path.insert(0,str(_Path(__file__).resolve().parents[1]))
import unittest

from myl.engine import Action, ActionType as A, CardType, Zone as Z
from myl.engine.timing import TP
from tests.plantilla_titanes import (colocar_titanes, def_de_titanes,
                                      neutralizar_titanes, partida_titanes,
                                      relleno_titanes)


IMPRESIONES = (4121, 4181)
MODOS = ("no_dano", "robar_2", "barajar_c2")
ATQ, DEF = 0, 1
DIRECTO, CEM, ATACANTE, MESA = 4117, 4075, 4044, 4142


def aplicar_legal(g, accion):
    legales = g.acciones_legales()
    assert accion in legales, (g.state.tp.name, g.quien_decide(), accion,
                                legales[:10])
    g.aplicar(accion)


def resolver(g, *, cartas=(), modo=None, tope=35):
    seleccionadas = []
    for _ in range(tope):
        if not g.elecciones:
            return seleccionadas
        e = g.elecciones[0]
        t = e.tipo.value
        if t == "respuesta":
            aplicar_legal(g, Action.no_responder())
        elif t == "opcion":
            clave = modo if modo is not None else None
            assert clave in e.opciones, (e.parametro, clave, tuple(e.opciones))
            seleccionadas.append({"opciones": list(e.opciones), "aplicada": clave})
            aplicar_legal(g, Action.elegir_opcion(clave))
            modo = None
        elif t == "orden":
            uid = next(u for u in e.candidatos if u not in e.eleccion_uids)
            aplicar_legal(g, Action.elegir_orden(uid))
        else:
            elegidas = tuple(u for u in cartas if u in e.candidatos)
            if e.parametro in ("declaracion_disparadores", "declaracion_salida"):
                elegidas = ()
            else:
                assert e.minimo <= len(elegidas) <= e.maximo, (
                    e.parametro, e.minimo, e.maximo, e.candidatos, elegidas)
                if elegidas:
                    seleccionadas.append({"parametro": e.parametro, "uids": list(elegidas)})
            # Algunas elecciones legítimas múltiples no se preenumeran.
            assert g.quien_decide() == e.jugador
            g.aplicar(Action.elegir_cartas(elegidas))
    raise AssertionError("no cerró elección en 35 pasos")


def jugar(g, carta, **kw):
    aplicar_legal(g, Action.jugar(carta.uid))
    return resolver(g, **kw)


def fuente(g, jugador, num, zona):
    neutralizar_titanes(g, def_de_titanes(num))
    return colocar_titanes(g, jugador, num, zona)


def fin_real(g, numero_turno):
    for _ in range(45):
        if g.state.turno != numero_turno:
            return
        g.auto_avanzar()
        if g.state.turno != numero_turno:
            return
        if g.elecciones:
            resolver(g)
            continue
        legales = g.acciones_legales()
        opciones = (A.PASAR_PRIORIDAD, A.CERRAR_VENTANA_FASE, A.CERRAR_FASE_FINAL,
                    A.CERRAR_VENTANA_ORO, A.SALTAR_BATALLA)
        a = next((a for t in opciones for a in legales if a.tipo is t), None)
        assert a, (g.state.tp.name, legales[:6])
        g.aplicar(a)
    raise AssertionError("no concluyó el turno por API")


def caso(n, modo):
    g = partida_titanes(seed=n*10+MODOS.index(modo))
    st = g.state
    st.turno = max(st.turno, 4)
    st.activo, st.turno_de, st.inactivo = ATQ, ATQ, DEF
    ex = (*IMPRESIONES, DIRECTO, CEM, ATACANTE, MESA)
    for j in ATQ, DEF:
        relleno_titanes(g, j, Z.CASTILLO, 21, excluir=ex)
    atacante = fuente(g, ATQ, ATACANTE, Z.LINEA_DEFENSA)
    atacante.turno_entrada_juego = 0
    y = fuente(g, DEF, CEM, Z.CEMENTERIO)
    objetivo_barajar = fuente(g, DEF, MESA, Z.LINEA_DEFENSA)
    talisman = colocar_titanes(g, DEF, n, Z.MANO)
    cadenas = colocar_titanes(g, ATQ, DIRECTO, Z.MANO)
    for j, t in ((ATQ,cadenas),(DEF,talisman)):
        for _ in range(g.db.get(t.def_id).coste_oro or 0):
            st.oro_de_prueba(j)
    n_turno = st.turno
    st.tp = TP.DECLARAR_ATAQUE
    aplicar_legal(g, Action.atacar((atacante.uid,)))
    resolver(g)
    g.auto_avanzar()
    aplicar_legal(g, Action.bloquear(()))
    resolver(g)
    g.auto_avanzar()
    assert st.tp is TP.GUERRA_TALISMANES and g.quien_decide() == DEF
    conversion = jugar(g, talisman, cartas=(y.uid,), modo="cementerio_propio")
    assert y.zona is Z.LINEA_APOYO and st.tipo_efectivo(y) is CardType.TOTEM
    assert talisman.zona is Z.CEMENTERIO
    assert g.quien_decide() == ATQ
    aplicar_legal(g, Action.pasar())
    assert g.quien_decide() == DEF
    actos = [a for a in g.acciones_legales()
             if a.tipo is A.ACTIVAR_HABILIDAD and a.uid == y.uid]
    declaraciones = g._activadas_de(y)
    menu_A = {declaraciones[a.objetivo or 0].get("opcion"): a for a in actos}
    assert set(menu_A) == set(MODOS), menu_A
    assert y.zona is Z.LINEA_APOYO
    mano_pre = len(st.jugadores[DEF].mano)
    aplicar_legal(g, menu_A[modo])
    menu = resolver(g, cartas=(objetivo_barajar.uid,))
    assert not any("opciones" in x for x in menu), menu
    assert y.zona is Z.CEMENTERIO, (y.uid, y.zona)
    assert not any(a.tipo is A.ACTIVAR_HABILIDAD and a.uid == y.uid
                   for a in g.acciones_legales(DEF))
    robo = len(st.jugadores[DEF].mano) - mano_pre
    fue_barajada = objetivo_barajar.zona is Z.CASTILLO
    despues_del_coste = {v: st.dano_suprimido(DEF,v) for v in ("directo","combate")}
    rival = {v: st.dano_suprimido(ATQ,v) for v in ("directo","combate")}
    assert st.tp is TP.GUERRA_TALISMANES and g.quien_decide() == ATQ
    pre = len(st.jugadores[DEF].castillo)
    jugar(g, cadenas)
    post = len(st.jugadores[DEF].castillo)
    assert cadenas.zona is Z.CEMENTERIO
    fuerza = g.fuerza_efectiva(atacante)
    assert fuerza > 0, fuerza
    for _ in range(4):
        if st.tp is not TP.GUERRA_TALISMANES:
            break
        aplicar_legal(g, Action.pasar())
        resolver(g)
        g.auto_avanzar()
    assert st.tp is not TP.GUERRA_TALISMANES
    poscombate = len(st.jugadores[DEF].castillo)
    fin_real(g,n_turno)
    tras_fin = {v: st.dano_suprimido(DEF,v) for v in ("directo","combate")}
    observado = {"supresion_propia_en_turno": despues_del_coste,
                 "supresion_rival": rival, "supresion_propia_tras_fin": tras_fin,
                 "robo_en_modo": robo, "baraja_en_modo": fue_barajada,
                 "daño_directo": pre-post, "daño_combate": post-poscombate}
    suprime = modo == "no_dano"
    esperado = {"supresion_propia_en_turno": {"directo":suprime,"combate":suprime},
                "supresion_rival": {"directo":False,"combate":False},
                "supresion_propia_tras_fin": {"directo":False,"combate":False},
                "robo_en_modo": 2 if modo=="robar_2" else 0,
                "baraja_en_modo": modo=="barajar_c2",
                "daño_directo": 0 if suprime else 5,
                "daño_combate": 0 if suprime else fuerza}
    vistos = []
    for e in st.log.events:
        evt = e.to_dict()
        if any(k in e.tipo for k in ("coste", "sup", "eleccion", "botar",
                                     "dano", "mover", "programa", "talisman")):
            vistos.append(evt)
    return {"conversion": conversion, "elecciones": menu, "totem_uid": y.uid,
            "turno": n_turno, "turno_después": st.turno, "uid_talisman": talisman.uid,
            "modo": modo, "impresion": n, "esperado": esperado, "observado": observado,
            "veredicto": "verde" if observado==esperado else "rojo",
            "eventos": vistos}


class DestruccionUrbanaTitanes(unittest.TestCase):
    def test_tres_modos_dos_impresiones_por_api(self):
        for impresion in IMPRESIONES:
            for modo in MODOS:
                with self.subTest(impresion=impresion,modo=modo):
                    r=caso(impresion,modo)
                    self.assertEqual(r["observado"],r["esperado"])


if __name__ == "__main__":
    unittest.main()
