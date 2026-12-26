"""Mulligan Imperio, DAR 2026-04 4.3 y aclaracion oficial de abril."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, ActionType, CardDb, CardType, Game, GameError, TP, Zone

QUEDARSE = Action(ActionType.MULLIGAN_QUEDARSE)
NORMAL = Action(ActionType.MULLIGAN_CAMBIAR)
GRATIS = Action(ActionType.MULLIGAN_CAMBIAR_GRATIS)


class MulliganDAR(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = CardDb.load()
        cls.mazos = [construir_mazo(cls.db, seed=i, nombre=f"P{i}")
                     for i in (11, 12)]

    def nuevo(self, seed=0):
        g = Game(self.mazos, self.db, seed=seed)
        return g, g.quien_decide()

    def fijar_oros(self, g, j, cantidad):
        p = g.st.jugadores[j]

        def oro(c):
            return g.st.tipo_efectivo(c) is CardType.ORO

        n = sum(map(oro, p.mano))
        for _ in range(abs(cantidad - n)):
            subir_oro = n < cantidad
            sale = next(c for c in p.mano if oro(c) != subir_oro)
            entra = next(c for c in p.castillo if oro(c) == subir_oro)
            g.st.mover(sale, Zone.CASTILLO, index="fondo", razon="fixture_oros")
            g.st.mover(entra, Zone.MANO, razon="fixture_oros")
        self.assertEqual(sum(map(oro, p.mano)), cantidad)
        g.log.clear()
        return p

    def test_normal_opcional_con_cero_o_un_oro_no_revela_y_permite_gratis_luego(self):
        for oros in (0, 1):
            with self.subTest(oros=oros):
                g, j = self.nuevo()
                p = self.fijar_oros(g, j, oros)
                self.assertEqual(g.acciones_legales(), [QUEDARSE, NORMAL, GRATIS])
                self.assertEqual(g.acciones_legales(g.rival(j)), [])
                g.aplicar(NORMAL)
                self.assertEqual(len(p.mano), 7)
                self.assertFalse(p.mulligan_gratis_usado)
                self.assertEqual(g.quien_decide(), j)
                for e in g.eventos_para(g.rival(j)):
                    self.assertNotIn(e["tipo"], {"mostrar_carta", "mulligan_gratis_verificado"})
                    if e["tipo"] == "robar":
                        self.assertNotIn("cartas", e)
                    if e["tipo"] == "mover" and e.get("razon") == "mulligan_devuelta":
                        self.assertTrue(e["carta_oculta"])
                        self.assertFalse({"uid", "carta", "def_id", "nombre"} & e.keys())
                self.fijar_oros(g, j, oros)
                antes = {c.uid for c in p.mano}
                g.aplicar(GRATIS)
                self.assertEqual(len(p.mano), 7)
                self.assertTrue(p.mulligan_gratis_usado)
                events = g.eventos_para(g.rival(j))
                reveladas = [e for e in events if e["tipo"] == "mostrar_carta"]
                self.assertEqual({e["uid"] for e in reveladas}, antes)
                verifica = next(e for e in events if e["tipo"] == "mulligan_gratis_verificado")
                self.assertLess(max(e["tick"] for e in reveladas), verifica["tick"])
                self.assertEqual(verifica["oros"], oros)
                self.assertEqual(g.quien_decide(), j)

    def test_gratis_en_primera_mano_solo_una_vez_por_jugador(self):
        g, j = self.nuevo()
        p = self.fijar_oros(g, j, 1)
        g.aplicar(GRATIS)
        self.assertEqual(len(p.mano), 8)
        self.fijar_oros(g, j, 0)
        self.assertEqual(g.acciones_legales(), [QUEDARSE, NORMAL])
        with self.assertRaises(GameError):
            g.aplicar(GRATIS)
        self.assertEqual(len(p.mano), 8)
        self.assertEqual(g.eventos_publicos(), [])
        g.aplicar(QUEDARSE)
        otro = g.rival(j)
        self.assertEqual(g.quien_decide(), otro)
        q = self.fijar_oros(g, otro, 1)
        g.aplicar(GRATIS)
        self.assertTrue(q.mulligan_gratis_usado)
        self.assertEqual(len(q.mano), 8)

    def test_dos_oros_no_permiten_gratis_y_un_intento_no_revela(self):
        g, j = self.nuevo()
        p = self.fijar_oros(g, j, 2)
        antes = [c.uid for c in p.mano]
        self.assertEqual(g.acciones_legales(), [QUEDARSE, NORMAL])
        with self.assertRaises(GameError):
            g.aplicar(GRATIS)
        self.assertFalse(p.mulligan_gratis_usado)
        self.assertEqual([c.uid for c in p.mano], antes)
        self.assertEqual(g.eventos_publicos(), [])

    def test_normal_repite_hasta_cero_sin_entregar_la_decision(self):
        g, j = self.nuevo()
        p = g.st.jugadores[j]
        for n in reversed(range(8)):
            self.assertIn(NORMAL, g.acciones_legales())
            g.aplicar(NORMAL)
            self.assertEqual(len(p.mano), n)
            self.assertEqual(g.quien_decide(), j)
        self.assertEqual(p.mulligans_usados, 8)
        self.assertEqual(g.acciones_legales(), [QUEDARSE])
        with self.assertRaises(GameError):
            g.aplicar(NORMAL)
        g.aplicar(QUEDARSE)
        self.assertNotEqual(g.quien_decide(), j)

    def test_primero_quien_comienza_solo_arranca_al_conservar_las_dos_manos(self):
        g, j = self.nuevo(seed=0)
        self.assertEqual(g.st.activo, 1)  # ejercita la rama antes incorrecta
        self.assertEqual(j, g.st.activo)
        tp_setup = g.st.tp
        g.auto_avanzar()
        self.assertIs(g.st.tp, tp_setup)
        with self.assertRaises(GameError):
            g.aplicar(Action(ActionType.OMITIR_BATALLA))
        g.aplicar(QUEDARSE)
        self.assertEqual(g.quien_decide(), g.rival(j))
        self.assertEqual(g.acciones_legales(j), [])
        g.aplicar(QUEDARSE)
        self.assertFalse(g.pendientes_mul)
        self.assertIs(g.st.tp, TP.INICIO_DE_VIGILIA)
        self.assertEqual(g.st.activo, j)
        with self.assertRaises(GameError):
            g.aplicar(NORMAL)


if __name__ == "__main__":
    unittest.main()
