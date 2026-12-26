"""Fixture local: juega ambas etapas acumulativas de un Buscar repartido por la API."""
from myl.engine import Action, ActionType, GameError


def elegir_busqueda_repartida(g, buscadas, al_primer_destino, *, prohibida=None,
                             no_candidata=None):
    buscadas = tuple(x.uid for x in buscadas)
    al_primer_destino = tuple(x.uid for x in al_primer_destino)
    for _ in range(8):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            break
        pasar = Action.no_responder()
        assert pasar in g.acciones_legales()
        g.aplicar(pasar)
    e = g.elecciones[0]
    assert e.clave.startswith("buscar:"), e.clave
    assert e in g.elecciones_para(e.jugador)
    assert e not in g.elecciones_para(1-e.jugador)
    assert set(buscadas) <= set(e.candidatos), (buscadas, e.candidatos)
    if no_candidata is not None:
        assert no_candidata.uid not in e.candidatos

    def agregar(ids, ranura, bloqueo=None):
        acum = set()
        for i, uid in enumerate(ids):
            acum.add(uid)
            assert g.elecciones[0] is ranura
            menu = g.acciones_legales()
            a = next((a for a in menu if a.tipo is ActionType.ELEGIR_CARTAS
                      and set(a.uids) == acum), None)
            assert a is not None, (acum, [x.uids for x in menu])
            g.aplicar(a)
            if i==0 and bloqueo is not None:
                invalidas = acum | {bloqueo.uid}
                assert not any(set(x.uids) == invalidas for x in g.acciones_legales())
                try:
                    g.aplicar(Action.elegir_cartas(tuple(sorted(invalidas))))
                except GameError:
                    assert g.elecciones[0] is ranura and set(ranura.eleccion_uids)==acum
                else:
                    raise AssertionError("la API aceptó dos cartas con el mismo nombre")
        if g.elecciones and g.elecciones[0] is ranura:
            confirmar=Action.elegir_cartas(tuple(sorted(acum)))
            assert confirmar in g.acciones_legales()
            g.aplicar(confirmar)

    agregar(buscadas,e,prohibida)
    rep = g.elecciones[0]
    assert rep.clave.startswith("buscar_reparto:"), rep.clave
    assert set(rep.candidatos) == set(buscadas)
    assert rep in g.elecciones_para(rep.jugador)
    assert rep not in g.elecciones_para(1-rep.jugador)
    agregar(al_primer_destino,rep)
