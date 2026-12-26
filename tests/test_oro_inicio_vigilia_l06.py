"""Vigilia inicial y Oro de turno (DAR abril 2026 §5.B.2–3)."""
import unittest
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas
from myl.engine import Action,ActionType as A,TP,Zone as Z,GameError

def resolver(g,anula=None):
    usado=False
    for _ in range(55):
        if not g.elecciones: return usado
        e=g.elecciones[0];menu=g.acciones_legales()
        if e.tipo.value=="respuesta":
            ops=ofertas(g,anula) if anula and not usado else []
            if ops:
                aplicar(g,ops[0]);usado=True
            else: aplicar(g,Action.no_responder())
        elif e.tipo.value=="cartas":
            # DAR Buscar permite fallar voluntariamente. No se ocultan
            # candidatas al dueño en una búsqueda autorizada.
            a=next((x for x in menu if x.tipo is A.ELEGIR_CARTAS and not x.uids),None)
            if a is None:
                a=next((x for x in menu if x.tipo is A.ELEGIR_CARTAS),None)
            assert a is not None
            aplicar(g,a)
        else:
            a=next((x for x in menu if x.tipo is A.ELEGIR_OPCION),None)
            assert a is not None
            aplicar(g,a)
    raise AssertionError("bucle de elecciones")

def caso(j,modo):
    k=1-j;g=escena(j);st=g.state
    g.modo_ventana_respuesta="solo_si_hay_respuesta" if modo=="sin_interrupcion" else "siempre"
    instantanea=poner(g,j,4028 if modo=="supremacia" else 4046,Z.MANO) if modo!="sin_carta" else None
    dragon=poner(g,k,3383,Z.MANO) if modo=="anulada" else None
    if dragon:
        poner(g,k,2018,Z.MANO)
        poner(g,k,2018,Z.MANO)
    for lado in (j,k):
        for _ in range(12): poner(g,lado,2018,Z.CASTILLO)
    oro=poner(g,j,4286,Z.MANO); extra=poner(g,j,4286,Z.MANO)
    for _ in range(3): st.oro_de_prueba(j)
    st.tp=TP.INICIO_DE_VIGILIA  # Inicialización; la ventana se abre por motor.
    g.auto_avanzar(); resolver(g)
    antes={"fase":st.tp.name,"ventana":st.ventana_fase,"actor":g.quien_decide()}
    assert antes["fase"]=="PONER_ORO" and antes["actor"]==j
    anulo=False
    if instantanea:
        assert st.ventana_fase=="vigilia_inicio"
        aplicar(g,next(x for x in ofertas(g,instantanea) if not x.sin_coste))
        anulo=resolver(g,dragon)
        assert anulo==(modo=="anulada")
        if modo=="anulada":
            assert any(e.tipo=="jugada_anulada" and e.datos.get("carta")==instantanea.uid
                       for e in g.log.events)
    if st.ventana_fase is not None:
        aplicar(g,Action(A.CERRAR_VENTANA_FASE))
    resolver(g)
    jugador=st.jugadores[j]
    menu=g.acciones_legales()
    oferta=Action.oro(oro.uid) in menu
    marca=jugador.ha_hecho_accion_en_vigilia
    if oferta:
        aplicar(g,Action.oro(oro.uid));resolver(g)
        segunda_oferta=Action.oro(extra.uid) in g.acciones_legales()
        try:g.aplicar(Action.oro(extra.uid))
        except GameError:segunda_aceptada=False
        else:segunda_aceptada=True
    else:
        segunda_oferta=segunda_aceptada=None
    return {"asiento":j,"modo":modo,"antes":antes,"anulacion":anulo,
            "ofrece_oro":oferta,"marca_cierra_oro":marca,
            "oro_entra":oro.zona is Z.RESERVA_ORO,"segunda_oferta":segunda_oferta,
            "segunda_aceptada":segunda_aceptada,
            "cierres_auto":sum(e.tipo=="ventana_oro_cerrada" and
                 e.jugador==j and str(e.datos.get("por","")).startswith("jugar ") for e in g.log.events),
            "veredicto":"PASS" if oferta and oro.zona is Z.RESERVA_ORO and
                 not segunda_oferta and not segunda_aceptada else "DIFERENCIA"}


class OroInicioVigilia(unittest.TestCase):
    def test_inicio_antes_de_poner_oro_en_ambos_asientos(self):
        for j in (0,1):
            for modo in ("sin_carta","pasos_D_sin_respuesta","sin_interrupcion",
                          "anulada","supremacia"):
                with self.subTest(j=j,modo=modo):
                    self.assertEqual(caso(j,modo)["veredicto"],"PASS")
