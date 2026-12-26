"""Diagnostic only; run from an isolated stage inside the authorized Job."""
import unittest
from myl.engine import Action,ActionType as A,GameError,Zone
from tests.plantilla_titanes import (
    colocar_titanes,partida_titanes,relleno_titanes,responder_titanes,
)
from tests.test_sublote_titanes_f1e import _aliado_de_coste_y_raza


def preparar(escena,seed):
    g=partida_titanes(seed)
    g.state.turno=2
    g.modo_ventana_respuesta="siempre"
    for j in (0,1):
        relleno_titanes(g,j,Zone.CASTILLO,12,excluir=(4284,))
    f=colocar_titanes(g,0,4284,Zone.MANO)
    for _ in range(g.db.get(f.def_id).coste_oro or 0):
        g.state.oro_de_prueba(0)
    def aliado(j,z):
        return _aliado_de_coste_y_raza(g,j,z,1,min_f=2,max_f=2)
    elegido=None
    suplente=None
    if escena=="solo_rival":
        aliado(1,Zone.LINEA_DEFENSA)
    elif escena=="defensa":
        elegido=aliado(0,Zone.LINEA_DEFENSA)
    elif escena=="ataque":
        elegido=aliado(0,Zone.LINEA_ATAQUE)
    elif escena=="sale_en_paso_d":
        elegido=aliado(0,Zone.LINEA_DEFENSA)
        suplente=aliado(0,Zone.LINEA_DEFENSA)
    return g,f,elegido,suplente

def instantanea(g):
    return {
        "zonas":tuple(tuple(tuple(c.uid for c in p.zona(z)) for z in Zone)
                      for p in g.state.jugadores),
        "rng":g.rng.getstate(),
        "estado":(g.state.turno,g.state.tp,g.state.activo,g.state.terminada),
        "protecciones":tuple(dict(r) for r in g.state.protecciones_linea_ataque),
    }

def probar(escena,seed):
    g,f,elegido,suplente=preparar(escena,seed)
    antes=instantanea(g)
    menu=[a for a in g.acciones_legales(0) if a.tipo is A.JUGAR_CARTA and a.uid==f.uid]
    tras_consulta=instantanea(g)
    p=g.puede_jugar_carta(0,f)
    a=next((a for a in menu if elegido is not None and
            (a.objetivo==elegido.uid or elegido.uid in a.uids)),None)
    a=a or (menu[0] if menu else Action.jugar(f.uid))
    error=None
    ventana=False
    seleccion_post_pago=False
    pago_antes=len(g.state.jugadores[0].zona(Zone.ORO_PAGADO))
    try:
        g.aplicar(a)
        # Con varias candidatas la oferta externa abre la declaracion en A,
        # antes de que exista la ventana de respuesta D. Elegir la copia real.
        if suplente is not None and g.elecciones and g.elecciones[0].tipo.value=="cartas":
            cand=next(x for x in g.acciones_legales() if x.tipo is A.ELEGIR_CARTAS
                      and x.uids==(elegido.uid,))
            g.aplicar(cand)
        ventana=bool(g.elecciones and g.elecciones[0].tipo.value=="respuesta")
        if suplente is not None and ventana:
            # Mutación controlada durante D (no representa una respuesta impresa).
            g.state.mover(elegido,Zone.CEMENTERIO,razon="fixture_salida_en_d")
        while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
            g.aplicar(Action.no_responder())
        seleccion_post_pago=bool(g.elecciones and g.elecciones[0].tipo.value=="cartas")
        responder_titanes(g,elegir=((elegido.uid,) if elegido else ()))
    except GameError as exc:
        error=type(exc).__name__
    despues=instantanea(g)
    registros=despues["protecciones"]
    return {
        "escena":escena,"ofertas":len(menu),"puede_jugar":bool(p[0]),
        "consulta_pura":antes==tras_consulta,"error_directo":error,
        "ventana_d":ventana,"elige_post_pago":seleccion_post_pago,
        "destino_furia":f.zona.value,
        "oro_pagado_delta":len(g.state.jugadores[0].zona(Zone.ORO_PAGADO))-pago_antes,
        "mutaciones":{k:antes[k]!=despues[k] for k in antes},
        "efecto_en_elegido":bool(elegido and any(r["uid"]==elegido.uid for r in registros)),
        "efecto_en_suplente":bool(suplente and any(r["uid"]==suplente.uid for r in registros)),
    }


class FuriaObjetivoPasoA(unittest.TestCase):
    def test_sin_objetivo_propio_no_ofrece_ni_consume(self):
        for i,n in enumerate(("sin_aliados","solo_rival")):
            with self.subTest(n=n):
                r=probar(n,320001+i)
                self.assertEqual(r["ofertas"],0)
                self.assertEqual(r["error_directo"],"GameError")
                self.assertTrue(r["consulta_pura"])
                self.assertFalse(any(r["mutaciones"].values()))
                self.assertEqual(r["destino_furia"],"Mano")

    def test_elegir_aliado_en_defensa_o_ataque(self):
        for i,n in enumerate(("defensa","ataque")):
            with self.subTest(n=n):
                r=probar(n,320003+i)
                self.assertGreaterEqual(r["ofertas"],1)
                self.assertIsNone(r["error_directo"])
                self.assertTrue(r["efecto_en_elegido"])
                self.assertFalse(r["elige_post_pago"])

    def test_no_sustituye_al_irse_la_copia_durante_d(self):
        r=probar("sale_en_paso_d",320005)
        self.assertGreaterEqual(r["ofertas"],1)
        self.assertIsNone(r["error_directo"])
        self.assertTrue(r["ventana_d"])
        self.assertFalse(r["efecto_en_elegido"])
        self.assertFalse(r["efecto_en_suplente"])
        self.assertEqual(r["destino_furia"],"Destierro")
