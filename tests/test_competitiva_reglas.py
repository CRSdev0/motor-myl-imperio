"""Escenas publicas de la auditoria competitiva: API, no estado en crudo compartido."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import unittest
from tests.test_titanes_pulso_mixto import escena, poner
from myl.engine import Action, ActionType as A, TP, Zone as Z, GameError
from myl.engine.cards import conversion_de, HABILIDAD_SIN
from myl.engine.continuas import restricciones_sobre_jugador

def elegir(g, uid):
    a=next((a for a in g.acciones_legales() if a.tipo is A.ELEGIR_CARTAS and a.uids==(uid,)),None)
    assert a is not None,(g.quien_decide(), [str(a) for a in g.acciones_legales()][:20])
    g.aplicar(a)

def jugada(g,c):
    a=next((a for a in g.acciones_legales() if a.tipo is A.JUGAR_CARTA and a.uid==c.uid and not a.sin_coste),None)
    assert a is not None,([str(a) for a in g.acciones_legales()][:20],g.state.tp)
    g.aplicar(a)

def pasar(g, hasta=lambda:False):
    for _ in range(16):
        if hasta() or not g.elecciones or g.elecciones[0].tipo.value!="respuesta":
            return
        g.aplicar(Action.no_responder())
    raise AssertionError("Cascada superior al limite del fixture")

def castillos(g):
    for p in (0,1):
        for _ in range(8):
            poner(g,p,2001,Z.CASTILLO)

def preparar_pocion(j,num,oro=True):
    g=escena(j); g.modo_ventana_respuesta="siempre"
    castillos(g)
    p=poner(g,j,num,Z.MANO)
    victima=poner(g,1-j,1072,Z.LINEA_DEFENSA)
    alterna=poner(g,j,1072,Z.LINEA_DEFENSA)
    conde=poner(g,1-j,3026,Z.LINEA_DEFENSA)
    caro=poner(g,1-j,3001,Z.LINEA_DEFENSA)
    if oro: g.state.oro_de_prueba(j)
    return g,p,victima,alterna,conde,caro

def fuente_lagrima(g,lag):
    return [[r.clave for r in restricciones_sobre_jugador(g,j,"saltar_batalla") if r.fuente_uid==lag.uid] for j in (0,1)]

class CompetitivaReglas(unittest.TestCase):
    def test_pocion_declaracion_pago_perdida_y_anulacion(self):
        for j in (0,1):
            for num in (3030,3174):
                for caso in ("normal","pierde","anula"):
                    with self.subTest(j=j,num=num,caso=caso):
                        g,p,v,a,conde,caro=preparar_pocion(j,num)
                        jugada(g,p)
                        self.assertIs(p.zona,Z.MANO)
                        self.assertFalse(g.state.jugadores[j].oro_pagado)
                        self.assertTrue(g.elecciones)
                        self.assertEqual(g.elecciones[0].jugador,j)
                        self.assertNotEqual(g.elecciones[0].tipo.value,"respuesta")
                        self.assertNotIn(caro.uid,g.elecciones[0].candidatos)
                        elegir(g,v.uid)
                        self.assertIs(p.zona,Z.DESTIERRO)
                        self.assertTrue(p.jugandose)
                        self.assertEqual(len(g.state.jugadores[j].oro_pagado),1)
                        m=g._marco_jugada(p.uid)
                        self.assertIs(m.origen,Z.MANO)
                        pa=[i for i,e in enumerate(g.log.events) if e.tipo=="objetivos_declarados"
                            and e.datos.get("carta")==p.uid]
                        pb=[i for i,e in enumerate(g.log.events) if e.tipo=="coste_pagado"
                            and e.datos.get("carta")==p.uid]
                        self.assertTrue(pa and pb and pa[0]<pb[0])
                        if caso=="pierde":
                            g.state.mover(v,Z.CEMENTERIO,razon="fixture_respuesta_retiro_blanco_ya_declarado")
                        if caso=="anula":
                            self.assertEqual(g.quien_decide(),1-j)
                            can=next(x for x in g.acciones_legales() if x.tipo is A.ACTIVAR_HABILIDAD and x.uid==conde.uid)
                            g.aplicar(can)
                        pasar(g)
                        self.assertFalse(g.elecciones)
                        self.assertIs(p.zona,Z.DESTIERRO)
                        self.assertFalse(p.jugandose)
                        self.assertEqual(len(g.state.jugadores[j].oro_pagado),1)
                        self.assertIs(v.zona,{"normal":Z.CASTILLO,"pierde":Z.CEMENTERIO,
                                              "anula":Z.LINEA_DEFENSA}[caso])
                        self.assertIs(a.zona,Z.LINEA_DEFENSA)
                        self.assertEqual(any(e.tipo=="disparador_temporal_activado" for e in g.log.events),
                                         caso!="anula")
                        self.assertEqual(any(e.tipo=="jugada_anulada" and e.datos.get("carta")==p.uid
                                             for e in g.log.events),caso=="anula")

    def test_pocion_sin_candidata_o_sin_oro_no_muta(self):
        for j in (0,1):
            for n in (3030,3174):
                for variante in ("sin_oro","sin_blanco"):
                    with self.subTest(j=j,n=n,variante=variante):
                        g,p,v,a,conde,caro=preparar_pocion(j,n,oro=variante!="sin_oro")
                        if variante=="sin_blanco":
                            for c in (v,a,conde):
                                g.state.mover(c,Z.CEMENTERIO,razon="fixture")
                        def estado():
                            return (tuple((c.uid,c.zona,c.identidad_copia,c.jugandose)
                                          for pl in g.state.jugadores for c in pl.todas()),
                                    tuple(e.to_dict() for e in g.log.events),
                                    g.rng.getstate(),g.state.tp,tuple(g.elecciones))
                        antes=estado()
                        self.assertFalse(any(a.tipo is A.JUGAR_CARTA and a.uid==p.uid for a in g.acciones_legales()))
                        with self.assertRaises(GameError):
                            g.aplicar(Action.jugar(p.uid))
                        self.assertEqual(antes,estado())

    def test_lagrima_impresa_vs_conversion_mariano_y_acabar(self):
        for j in (0,1):
            for via in ("mariano","acabar","control"):
                with self.subTest(j=j,via=via):
                    g=escena(j);castillos(g)
                    oro=poner(g,1-j,4235,Z.RESERVA_ORO)
                    otro=poner(g,1-j,4097,Z.RESERVA_ORO)
                    for _ in range(5):g.state.oro_de_prueba(j)
                    self.assertTrue(all(fuente_lagrima(g,oro)))
                    c=poner(g,j,4031 if via=="acabar" else 2023,Z.MANO)
                    jugada(g,c)
                    objetivo=otro if via=="control" else oro
                    if via=="acabar":
                        if g.elecciones and g.elecciones[0].tipo.value=="opcion":
                            ap=next(a for a in g.acciones_legales() if a.tipo is A.ELEGIR_OPCION and a.eleccion in ("oro","convertir_oro","convertir"))
                            g.aplicar(ap)
                        elegir(g,objetivo.uid)
                    pasar(g)
                    if via!="acabar":
                        if g.elecciones and g.elecciones[0].tipo.value=="opcion":
                            g.aplicar(next(a for a in g.acciones_legales() if a.tipo is A.ELEGIR_OPCION and ("oro" in a.eleccion or "convertir" in a.eleccion)))
                        elegir(g,objetivo.uid)
                        pasar(g)
                    self.assertEqual(conversion_de(objetivo).habilidad,HABILIDAD_SIN)
                    self.assertEqual([bool(x) for x in fuente_lagrima(g,oro)],[via=="control"]*2)
                    g.state.mover(oro,Z.ORO_PAGADO,razon="fixture_pago")
                    g.state.mover(oro,Z.RESERVA_ORO,razon="fixture_agrupacion")
                    self.assertEqual([bool(x) for x in fuente_lagrima(g,oro)],[via=="control"]*2)

    def test_invunche_ofrenda_fase_castillo_y_asiento(self):
        for j in (0,1):
            for zona in ("guerra","vigilia","vigilia_propia"):
                with self.subTest(j=j,zona=zona):
                    g=escena(j);castillos(g)
                    inv=poner(g,j,2113,Z.LINEA_DEFENSA)
                    if zona=="guerra":
                        g.state.tp=TP.GUERRA_TALISMANES
                    for _ in range(4): g.state.oro_de_prueba(j)
                    f=poner(g,j,1230,Z.MANO)
                    jugada(g,f)
                    pasar(g)
                    target=j if zona=="vigilia_propia" else 1-j
                    a=next(a for a in g.acciones_legales() if a.tipo is A.ELEGIR_OPCION and a.eleccion==("buscar_propio" if target==j else "buscar_rival"))
                    n=len(g.state.jugadores[1-j].castillo)
                    g.aplicar(a);pasar(g)
                    self.assertEqual(len(g.state.jugadores[1-j].castillo),n-(zona=="vigilia"))
                    self.assertEqual(g.elecciones[0].jugador,j)

if __name__=="__main__": unittest.main(verbosity=2)
