"""FAQ Imperio: L\u00edder del Comit\u00e9 #3337 y Terminal P-12 #0262."""
import unittest

from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine import continuas as C, efectos as E
from myl.engine.game import GameError
from plantilla_cartas import colocar
from plantilla_dracula import colocar_dracula as D, responder_dracula
from plantilla_onyria import colocar_onyria as O
from test_cartera_compuestas import escena


def ir_a_oro(g, jugador):
    for _ in range(100):
        if not g.elecciones:
            g.auto_avanzar()
        if g.elecciones:
            responder_dracula(g, aceptar=False)
            continue
        if g.state.turno_de == jugador and g.state.tp is TP.PONER_ORO:
            return
        legales = g.acciones_legales()
        g.aplicar(next((a for a in legales if a.tipo in (
            A.OMITIR_BATALLA, A.PASAR_PRIORIDAD, A.CERRAR_VENTANA_ORO,
            A.CERRAR_VENTANA_FASE, A.CERRAR_FASE_FINAL,
        ) or (a.tipo is A.DECLARAR_BLOQUEO and not a.pares)), legales[0]))
    raise AssertionError((g.state.turno, g.state.tp))


class LiderYTerminal(unittest.TestCase):
    def prepara(self, zona, lado=0, *, mismo_nombre_en_mano=True):
        otro = 1 - lado
        g = escena(turno=lado)
        t = colocar(g, otro, 262, zona) if zona is not None else None
        lider = O(g, lado, 3337, Z.MANO)
        duque = D(g, otro, 1152, Z.LINEA_DEFENSA)
        mano = D(g, otro, 1152 if mismo_nombre_en_mano else 1153, Z.MANO)
        gasto = D(g, lado, 1152, Z.MANO)
        for _ in range(6):
            g.state.oro_de_prueba(lado)
        for _ in range(4):
            g.state.oro_de_prueba(otro)
        g.aplicar(Action.jugar(lider.uid))
        responder_dracula(g, aceptar=False)
        return g, lider, duque, mano, gasto, t

    def nombra(self, g, lider, gasto, elegida):
        elegir = g.state.nombre_de(elegida)
        ac = [a for a in g.acciones_legales()
              if a.tipo is A.ACTIVAR_HABILIDAD and a.uid == lider.uid]
        self.assertTrue(ac)
        g.aplicar(next((a for a in ac if gasto.uid in a.uids), ac[0]))
        responder_dracula(g, elegir=(gasto.uid,), opcion=elegir)
        self.assertIs(gasto.zona, Z.CEMENTERIO)
        self.assertFalse(any(a.uid == lider.uid and a.tipo is A.ACTIVAR_HABILIDAD
                             for a in g.acciones_legales()))

    def test_c3337_solo_turno_siguiente_en_ambos_lados(self):
        for lado in (0, 1):
            with self.subTest(lado=lado):
                g, lider, duque, mano, gasto, terminal = self.prepara(Z.ORO_PAGADO, lado)
                self.nombra(g, lider, gasto, duque)
                self.assertFalse(C.silenciada(g, duque))
                self.assertFalse(g.jugada_prohibida_por_nombre(1 - lado, mano)[0])
                fotos = [e for e in g.eventos_para(lado)
                         if e["tipo"] == "mirar_carta" and e.get("uid") == mano.uid]
                self.assertEqual(len(fotos), 1)
                for vista in (g.eventos_para(1 - lado), g.eventos_publicos()):
                    self.assertFalse(any(e["tipo"] == "mirar_carta" for e in vista))
                g.state.mover(lider, Z.CEMENTERIO, razon="fixture_fuente_sale")
                ir_a_oro(g, 1 - lado)
                self.assertIs(terminal.zona, Z.RESERVA_ORO)
                self.assertTrue(C.silenciada(g, duque))
                self.assertTrue(C.silenciada(g, mano))
                self.assertTrue(g.jugada_prohibida_por_nombre(1 - lado, mano)[0])
                g.aplicar(Action(A.CERRAR_VENTANA_ORO))
                self.assertNotIn(Action.jugar(mano.uid), g.acciones_legales())
                with self.assertRaises(GameError):
                    g.aplicar(Action.jugar(mano.uid))
                ir_a_oro(g, lado)
                self.assertFalse(C.silenciada(g, duque))
                self.assertFalse(g.jugada_prohibida_por_nombre(1 - lado, mano)[0])

    def test_c3337_terminal_nombrada_agrupa_sin_recuperar_habilidad(self):
        g, lider, duque, mano, gasto, terminal = self.prepara(Z.ORO_PAGADO)
        self.nombra(g, lider, gasto, terminal)
        self.assertFalse(C.silenciada(g, terminal))
        ir_a_oro(g, 1)
        self.assertIs(terminal.zona, Z.RESERVA_ORO)
        self.assertTrue(C.silenciada(g, terminal))
        self.assertIsNone(g.prohibicion_mirar(0, 1, "mano"))
        self.assertIsNone(g.prohibicion_mirar(0, 1, "castillo"))
        self.assertFalse(C.silenciada(g, duque))
        ir_a_oro(g, 0)
        self.assertFalse(C.silenciada(g, terminal))
        self.assertIsNotNone(g.prohibicion_mirar(0, 1, "castillo"))

    def test_c3337_terminal_en_reserva_protege_carta_no_regla_del_jugador(self):
        g, lider, duque, mano, gasto, terminal = self.prepara(
            Z.RESERVA_ORO, mismo_nombre_en_mano=False)
        self.nombra(g, lider, gasto, duque)
        # Lectura local: "nombra una carta" no dice "de ahi". La mano no
        # se muestra, y se puede nombrar al Duque aunque no este en la mano.
        self.assertFalse(any(ev["tipo"] == "mirar_carta"
                             for ev in g.eventos_para(0)))
        self.assertTrue(any(ev["tipo"] == "mirar_bloqueado"
                            for ev in g.eventos_para(0)))
        misma = D(g, 1, 1152, Z.MANO)
        ir_a_oro(g, 1)
        self.assertFalse(C.silenciada(g, duque))
        self.assertTrue(g.jugada_prohibida_por_nombre(1, misma)[0])
        self.assertFalse(g.jugada_prohibida_por_nombre(1, mano)[0])

    def test_c262_mirar_castillo_cambia_al_pagar_y_agrupar(self):
        for zona in (Z.ORO_PAGADO, Z.RESERVA_ORO):
            with self.subTest(zona=zona):
                g, lider, duque, mano, gasto, terminal = self.prepara(zona)
                vista = E.mirar(g, 0, zona="castillo", de="rival", n=1)
                self.assertEqual(bool(vista.get("bloqueado")), zona is Z.RESERVA_ORO)
                tomas = [ev for ev in g.eventos_para(0)
                         if ev["tipo"] == "mirar_carta" and ev.get("zona_origen") == Z.CASTILLO.value]
                self.assertEqual(len(tomas), int(zona is Z.ORO_PAGADO))
                self.assertFalse(any(ev["tipo"] == "mirar_carta"
                                     for ev in g.eventos_publicos()))
                ir_a_oro(g, 1)
                self.assertIsNotNone(g.prohibicion_mirar(0, 1, "castillo"))


if __name__ == "__main__":
    unittest.main(verbosity=2)

