"""Regresión Colapso Global × Chakram por API real de partida.

Usa catálogo integrado; fixtures de zona y recursos, nada inyectado al programa.
Contrasta oferta, pago, selección y efectos que no se previenen.
"""
from __future__ import annotations
import unittest

from myl.engine import Action, ActionType as A, GameError, Zone as Z
import test_meta_siete_reparaciones as U
from tests.plantilla_titanes import colocar_titanes as K

PRINTS = (276, 291, 4052)
MODOS = ("privada_normal", "privada_alterna", "privada_declina",
         "publica", "privada_terminal")


def caso(n, asiento, modo):
    j, k = asiento, 1-asiento
    g = U.setup(j)
    # Para probar aplicar directamente una respuesta prohibida, abrir D de
    # diagnóstico incluso si no hay ofertas. En tres modos privados se usa
    # la política real de partida, sin forzar apertura de la ventana.
    if modo in ("publica","privada_terminal"):
        g.modo_ventana_respuesta = "siempre"
    U.oro(j,6)
    portador = U.carta(U.L,j,2019,Z.LINEA_DEFENSA)
    if modo=="publica":
        U.carta(U.D,j,1007,Z.LINEA_DEFENSA)
    terminal = None
    if modo=="privada_terminal":
        terminal = U.carta(U.V,k,262,Z.RESERVA_ORO)
    arma = U.carta(U.L,j,2248,Z.MANO)
    colapso = U.carta(K if n==4052 else U.V,k,n,Z.MANO)
    objetivo = U.carta(U.L,k,2018,Z.MANO)
    otro_pago = U.carta(U.N,k,3028,Z.MANO)
    oro = U.carta(U.V,k,227,Z.RESERVA_ORO)
    g_publica = g.mano_publica_de(k)
    g_cubierta = g.prohibicion_mirar(j,k,"mano") is not None
    assert g_publica==(modo=="publica"), (n,asiento,modo,g_publica)
    assert g_cubierta==(modo=="privada_terminal"), (n,asiento,modo,g_cubierta)
    U.aplicar(next(a for a in U.por(arma.uid,A.JUGAR_CARTA)
                   if a.objetivo==portador.uid and not a.sin_coste))
    U.sim(aceptar=True)
    assert arma.zona is Z.LINEA_APOYO
    ini = len(g.log.events)
    antes = [len(g.state.jugadores[z].castillo) for z in (j,k)]
    U.aplicar(next(a for a in U.por(arma.uid,A.ACTIVAR_HABILIDAD)))
    ventanas = []
    fue_jugada = False
    rechazo = None
    vio_selector = False
    quitar = None
    for _ in range(60):
        if not g.elecciones:
            break
        e=g.elecciones[0]
        if e.tipo.value=="respuesta":
            acciones=U.por(colapso.uid,A.JUGAR_CARTA) if e.jugador==k else []
            if e.jugador==k:
                ventanas.append({"clave":e.clave,"normal":any(not a.sin_coste for a in acciones),
                                  "alterna":any(a.sin_coste for a in acciones)})
            if e.jugador==k and rechazo is None and modo in ("publica","privada_terminal"):
                try:
                    g.aplicar(Action.jugar(colapso.uid))
                except GameError as exc:
                    rechazo=str(exc)
                else:
                    rechazo="ACEPTADA"
                    fue_jugada=True
                    continue
            if not fue_jugada:
                if modo=="privada_normal":
                    quitar=next((a for a in acciones if not a.sin_coste),None)
                elif modo=="privada_alterna":
                    quitar=next((a for a in acciones if a.sin_coste
                                 and a.uids==(otro_pago.uid,)),None)
                if quitar is not None:
                    U.aplicar(quitar)
                    fue_jugada=True
                    continue
            U.aplicar(Action.no_responder())
        elif e.tipo.value=="cartas" and e.clave.startswith("prohibir_mano_rival:"):
            vio_selector=True
            assert e.jugador==j, U.meta()
            U.aplicar(Action.elegir_cartas((objetivo.uid,)))
        else:
            # Sin activar nada adicional; para este fixture no se esperan
            # más menús que parar / selector Chakram.
            raise AssertionError(("menú inesperado",U.meta()))
    else:
        raise AssertionError("resolución > 60 decisiones")
    evs = [e.to_dict() for e in g.log.events[ini:]]
    despues = [len(g.state.jugadores[z].castillo) for z in (j,k)]
    esperado_respuesta = modo in ("privada_normal","privada_alterna")
    esperado_veto = modo in ("privada_declina","publica")
    esperado_oferta = modo not in ("publica","privada_terminal")
    observada_prevenida = any(e.get("tipo")=="accion_prevenida"
                             and e.get("paso")=="prohibir_jugar_de_mano_rival" for e in evs)
    observado={
        "normal":any(v["normal"] for v in ventanas),
        "alterna":any(v["alterna"] for v in ventanas),
        "resuelta":fue_jugada,
        "prevenida":observada_prevenida,
        "veto":g.jugada_prohibida_por_nombre(k,objetivo)[0],
        "selector_veto":vio_selector,
        "oro_pagado":oro.zona is Z.ORO_PAGADO,
        "destierro_coste":otro_pago.zona is Z.DESTIERRO,
        "colapso_cementerio":colapso.zona is Z.CEMENTERIO,
        "robos":[a-b for a,b in zip(antes,despues)],
    }
    esperado={
        "normal":esperado_oferta, "alterna":esperado_oferta,
        "resuelta":esperado_respuesta, "prevenida":esperado_respuesta,
        "veto":esperado_veto,"selector_veto":esperado_veto,
        "oro_pagado":modo=="privada_normal",
        "destierro_coste":modo=="privada_alterna",
        "colapso_cementerio":esperado_respuesta,
        "robos":[1,int(esperado_respuesta)]
    }
    if modo in ("publica","privada_terminal"):
        observado["API_rechaza"]=bool(rechazo and "no es una respuesta legal" in rechazo)
        esperado["API_rechaza"]=True
    return {"numero":n,"asiento_chakram":asiento,"modo":modo,
            "mano_publica":g_publica,"impide_mirar":g_cubierta,
            "colapso":U.info(colapso),"chakram":U.info(arma),
            "oro":U.info(oro),"coste_alterno":U.info(otro_pago),
            "ventanas":ventanas,"rechazo":rechazo,"observado":observado,
            "esperado":esperado,
            "veredicto":"verde" if observado==esperado else "rojo",
            "eventos":evs}


class TestColapsoChakram(unittest.TestCase):
    def test_mirada_privada_y_veto_publico_son_distintos(self):
        for n in PRINTS:
            for j in (0,1):
                for modo in MODOS:
                    with self.subTest(numero=n,asiento=j,modo=modo):
                        r=caso(n,j,modo)
                        self.assertEqual(r["observado"],r["esperado"])

if __name__=="__main__":
    unittest.main()