"""Lote 54 de Libertadores: Primer Escudo."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores54(unittest.TestCase):
    # ------------------------------------------------------------ 2207
    def test_c2207_vigilia_pone_desde_cementerio_en_reserva(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2207, Zone.CEMENTERIO)
        g.aplicar(activaciones_libertadores(g, escudo)[0])
        self.assertIs(escudo.zona, Zone.RESERVA_ORO)

    def test_c2207_no_se_ofrece_si_ya_puso_un_oro(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2207, Zone.CEMENTERIO)
        oro = colocar_libertadores(g, P0, 2035, Zone.MANO)
        poner_oro_libertadores(g, oro)
        self.assertEqual(activaciones_libertadores(g, escudo), [])

    def test_c2207_respuesta_anula_talisman_tras_convertirse(self):
        # Reproduccion del fixture historico que antes hacia skip. El
        # texto dice en TU turno; aqui debe ser un negativo explicito.
        from myl.engine import GameError
        g = partida_libertadores(1)
        g.modo_ventana_respuesta="siempre"
        escudo = colocar_libertadores(g, P0, 2207, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        uno = colocar_libertadores(g, P0, 2057, Zone.MANO)
        dos = colocar_libertadores(g, P0, 2018, Zone.MANO)
        talisman = colocar_libertadores(g, P1, 2072, Zone.MANO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(talisman.uid))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        self.assertEqual(g.quien_decide(),P0)
        acc=activaciones_libertadores(g,escudo,P0)
        self.assertFalse(acc)
        before=(g.rng.getstate(),len(g.log.events),len(g.state.jugadores[P0].oro_pagado),escudo.zona,uno.zona,dos.zona)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(escudo.uid,1,seleccion=(uno.uid,dos.uid)))
        self.assertEqual(before,(g.rng.getstate(),len(g.log.events),len(g.state.jugadores[P0].oro_pagado),escudo.zona,uno.zona,dos.zona))
        self.assertFalse(C.silenciada(g,escudo))


    def test_c2207_configuracion(self):
        from myl.engine.marcos import MarcoJugada,MarcoHabilidad
        import test_meta_siete_reparaciones as U
        # En nuestro turno, jugamos un Talisman; rival responde con
        # Malocchio (real), Primer Escudo responde a ese Talisman.
        e=entrada_de_libertadores(2207)
        self.assertEqual(e["activadas"][0]["zona"],["mano","cementerio"])
        g=U.setup(P0);g.modo_ventana_respuesta="siempre"
        U.oro(P0,7);U.oro(P1,7)
        esc=U.carta(U.L,P0,2207,Zone.RESERVA_ORO)
        a=U.carta(U.L,P0,2057,Zone.MANO)
        b=U.carta(U.L,P0,2018,Zone.MANO)
        no=U.carta(U.L,P0,2035,Zone.MANO)
        root=U.carta(U.L,P0,2072,Zone.MANO)
        mal=U.carta(U.D,P1,1166,Zone.MANO)
        def marco():
            if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":return None
            return g._marco_por_id(g.elecciones[0].marco)
        def raiz(c,j):
            m=marco()
            return isinstance(m,MarcoJugada) and m.uid==c.uid and g.quien_decide()==j
        U.abrir(root)
        U.sim(hasta=lambda:raiz(root,P1))
        self.assertTrue(raiz(root,P1))
        mr=marco()
        U.abrir(mal);U.sim(reserva=(root.uid,),hasta=lambda:raiz(mal,P0))
        self.assertTrue(raiz(mal,P0))
        mm=marco()
        pago=len(g.state.jugadores[P0].oro_pagado)
        aa=activaciones_libertadores(g,esc,P0)
        self.assertTrue(aa)
        act=next((x for x in aa if set(x.uids)=={a.uid,b.uid}),None)
        if act is None:act=next(x for x in aa if not x.uids)
        g.aplicar(act)
        def sub():
            m=marco()
            return isinstance(m,MarcoHabilidad) and m.fuente==esc.uid and g.quien_decide()==P1
        U.sim(reserva=(a.uid,b.uid,mal.uid),hasta=sub)
        self.assertTrue(sub())
        self.assertTrue(C.silenciada(g,esc))
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado)-pago,1)
        ev=g.eventos_publicos()
        shown=[x for x in ev if x.get("tipo")=="mostrar_carta" and x.get("motivo")=="coste_mostrar"]
        self.assertEqual({x.get("uid") for x in shown},{a.uid,b.uid})
        self.assertTrue(all(x.get("publica") is True and x.get("destinatarios")==[0,1] for x in shown))
        self.assertIs(no.zona,Zone.MANO)
        self.assertIs(a.zona,Zone.MANO)
        self.assertIs(b.zona,Zone.MANO)
        U.sim()
        self.assertTrue(mm.anulada)
        self.assertFalse(mr.anulada)
        self.assertTrue(C.silenciada(g,esc))
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado)-pago,1)



if __name__ == "__main__":
    unittest.main()
