import json
import unittest
from myl.engine import Action, ActionType as A, Zone
from myl.engine.game import GameError
from tests.test_sublote_titanes_f3e import (
    _aliado_inerte, _en_vigilia, _oro_inerte, colocar_titanes,
    def_de_titanes, partida_titanes,
)


def escena(caso, *, verificar=False):
    g=partida_titanes(406701)
    _en_vigilia(g,0)
    # Oros de relleno: evitan derrota por Castillo vacío sin meter otro tipo.
    for _ in range(8):
        _oro_inerte(g,0,Zone.CASTILLO)
        _oro_inerte(g,1,Zone.CASTILLO)
    candidatos=[]
    if caso in ("uno","dos","fallo","declina"):
        candidatos.extend(_aliado_inerte(g,0,Zone.CASTILLO,coste=1) for _ in range(2))
    if caso in ("dos","fallo","declina"):
        candidatos.append(colocar_titanes(g,0,4003,Zone.CASTILLO))
    z=colocar_titanes(g,0,4067,Zone.MANO)
    for _ in range(def_de_titanes(4067).coste_oro or 0):
        _oro_inerte(g,0,Zone.RESERVA_ORO)
    inicio=len(g.state.log.events)
    g.aplicar(Action.jugar(z.uid))
    maximos=[]
    rechazado=None
    for _ in range(35):
        if not g.elecciones:break
        p=g.elecciones[0]
        if p.tipo.value=="respuesta":
            g.aplicar(Action.no_responder())
            continue
        assert p.tipo.value=="cartas",p.tipo
        ac=g.acciones_legales(p.jugador)
        if p.parametro=="declaracion_disparadores":
            esperado=() if caso=="declina" else tuple(p.candidatos)
            g.aplicar(next(x for x in ac if x.tipo is A.ELEGIR_CARTAS and x.uids==esperado))
            continue
        assert p.clave.startswith("buscar:"),p.clave
        if not p.eleccion_uids:maximos.append(p.maximo)
        if verificar and caso=="dos" and len(p.eleccion_uids)==1 and rechazado is None:
            elegido=p.eleccion_uids[0]
            if elegido in {c.uid for c in candidatos[:2]}:
                otro=next(c.uid for c in candidatos[:2] if c.uid!=elegido)
                inventada=Action.elegir_cartas(tuple(sorted((elegido,otro))))
                assert inventada not in ac
                try:g.aplicar(inventada)
                except GameError:rechazado=True
                else:raise AssertionError("Admite dos Aliados")
                ac=g.acciones_legales(p.jugador)
        actual=tuple(p.eleccion_uids)
        validas=[x for x in ac if x.tipo is A.ELEGIR_CARTAS]
        if caso in ("fallo","cero","declina"):
            a=next(x for x in validas if x.uids==actual)
        else:
            deseadas={c.uid for c in ([candidatos[0],candidatos[-1]] if caso=="dos" else candidatos[:1])}
            a=next((x for x in validas if len(x.uids)>len(actual) and set(x.uids)<=deseadas),None)
            if a is None:a=next(x for x in validas if x.uids==actual)
        g.aplicar(a)
    else:
        raise AssertionError("Zeus no terminó")
    ev=g.state.log.events[inicio:]
    return {"caso":caso,"maximos":maximos,"rechazo_doble_aliado":rechazado,
            "resueltos":sum(e.tipo=="buscar_resuelto" for e in ev),
            "mezclas":sum(e.tipo=="barajar_castillo" and e.datos.get("razon")=="buscar" for e in ev),
            "a_mano":sum(c.zona is Zone.MANO for c in candidatos)}


class ZeusBusquedaUnica(unittest.TestCase):
    def test_dos_tipos_una_busqueda(self):
        r=escena("dos",verificar=True)
        self.assertEqual((r["maximos"],r["resueltos"],r["mezclas"],r["a_mano"]),([2],1,1,2))
        self.assertTrue(r["rechazo_doble_aliado"])

    def test_un_tipo_y_fallo_resuelven_una_busqueda(self):
        for caso,cantidad in (("uno",1),("fallo",0)):
            with self.subTest(caso=caso):
                r=escena(caso,verificar=True)
                self.assertEqual((r["mezclas"],r["a_mano"]),(1,cantidad))

    def test_declinar_no_inicia(self):
        r=escena("declina")
        self.assertEqual((r["maximos"],r["resueltos"],r["mezclas"],r["a_mano"]),([],0,0,0))


if __name__=="__main__":
    # Observational intentionally, so the unpatched base is measurable.
    from job_pruebas import O,T,check,json_out
    check()
    data=[escena(c) for c in ("declina","cero","uno","dos","fallo")]
    json_out(O/(T+".json"),data)
    print(json.dumps(data,ensure_ascii=True))
