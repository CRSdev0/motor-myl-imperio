"""Contratos de bases mixtas y cruce auténtico Samael / Llamada Sombría."""
from __future__ import annotations

import unittest
from pathlib import Path
from dataclasses import replace
from plantilla_dracula import responder_dracula
from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, Game, GameError, Zone, TP
from myl.engine import catalogo


R = Path(__file__).resolve().parents[1]


class EdicionesMixtas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.drac = CardDb.load(str(R / "myl_dracula.sqlite"))
        cls.vig = CardDb.load(str(R / "myl_vigilantes.sqlite"))
        cls.lib = CardDb.load(str(R / "myl_libertadores.sqlite"))
        cls.onyria = CardDb.load(str(R / "myl_onyria.sqlite"))
        cls.db = CardDb.combinar(cls.drac, cls.vig, cls.lib, cls.onyria)

    def defn(self, ed, numero):
        return next(c for c in ed.all() if int(c.numero) == numero)

    def game(self, bd=None, **kw):
        dk1 = construir_mazo(self.drac, 191)
        dk2 = construir_mazo(self.vig, 192)
        return Game([dk1, dk2], self.db if bd is None else bd, seed=200, **kw)

    def test_union_carga_los_cuatro_programas_por_edicion_y_id(self):
        g = self.game()
        for base, numero in [(self.drac, 1078), (self.vig, 92),
                             (self.lib, 2242), (self.onyria, 3379)]:
            d = self.defn(base, numero)
            self.assertIn(d.id, g.habilidades)
            self.assertEqual(g.state.db.get(d.id), d)
        self.assertEqual(len(g.db), 1182)
        self.assertIsNot(
            g.habilidades[self.defn(self.vig, 295).id],
            g.habilidades[self.defn(self.drac, 1195).id])

    def test_mazos_con_varias_ediciones_abren_y_aplican_acciones_legales(self):
        decks = [construir_mazo(self.db, seed) for seed in (191, 192)]
        for deck in decks:
            self.assertGreater(len({self.db.get(i).edicion_id for i in deck.main}), 1)
            self.assertFalse(deck.validar(racial=False))
        g = Game(decks, self.db, seed=200)
        for _ in range(30):
            g.auto_avanzar()
            if g.state.terminada:
                break
            acciones = g.acciones_legales()
            self.assertTrue(acciones)
            g.aplicar(acciones[0])
        self.assertFalse(g.pendientes_mul)
        cartas = [c for j in g.state.jugadores for c in j.todas()]
        self.assertEqual(len({c.uid for c in cartas}), len(cartas))

    def test_veredicto_torneo_no_certifica_automaticamente_un_mazo_mixto(self):
        deck = construir_mazo(self.db, 202, racial=True)
        informe = deck.validar_torneo()
        self.assertTrue(informe.impresiones_no_verificadas)
        self.assertNotEqual(informe.estado, "valido")

    def test_catalogo_cruzado_no_se_acepta(self):
        with self.assertRaisesRegex(GameError, "Edición de catálogo incorrecta"):
            self.game(programas_dir={"dracula": catalogo.directorio_registrado("onyria")})
        with self.assertRaisesRegex(GameError, "ajenas"):
            self.game(programas_dir={"no-existe": "x"})
        with self.assertRaisesRegex(GameError, "Ruta de programas nula"):
            self.game(programas_dir={"dracula": None})
        with self.assertRaisesRegex(GameError, "Ruta de programas vacía"):
            self.game(programas_dir={"dracula": ""})

    def test_no_confunde_mazo_fuera_de_base(self):
        with self.assertRaisesRegex(GameError, "impresión ajena"):
            self.game(self.vig)

    def test_no_remapea_colisiones_ni_repite_edicion(self):
        with self.assertRaisesRegex(ValueError, "Edición repetida"):
            CardDb.combinar(self.vig, self.vig)
        d = self.vig.all()[0]
        e = self.drac.all()[0]
        alterada = CardDb({d.id: replace(e, id=d.id)}, self.drac.edicion)
        with self.assertRaisesRegex(ValueError, "IDs de cartas compartidos"):
            CardDb.combinar(self.vig, alterada)

    def montar(self, con_samael):
        g = self.game()
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for j in g.state.jugadores:
            for z in Zone:
                j.zona(z).clear()
            j.ha_perdido = False
        g.primer_turno = False

        def colocar(ed, num, j, z):
            d = self.defn(ed, num)
            c = CardInst(g.state.nuevo_uid(), d.id, j,
                         controller=j if z.en_juego else None, zona=z)
            g.state.jugadores[j].zona(z).append(c)
            return c

        def jugar(c, obj=None, *, vaciar=False):
            j = c.owner
            g.state.turno_de = g.state.activo = j
            g.state.inactivo = 1 - j
            g.state.tp = TP.VIGILIA_LIBRE
            for _ in range(g.db.get(c.def_id).coste_oro or 0):
                g.state.oro_de_prueba(j)
            a = Action.jugar(c.uid, obj)
            self.assertIn(a, g.acciones_legales(j))
            g.aplicar(a)
            responder_dracula(g, vaciar=vaciar, opcion="propio")

        for j in (0, 1):
            for _ in range(10):
                colocar(self.drac, 1002, j, Zone.CASTILLO)
        if con_samael:
            samael = colocar(self.vig, 92, 1, Zone.MANO)
            # Declina los destierros opcionales, incluido el propio Samael.
            jugar(samael, vaciar=True)
            self.assertTrue(samael.zona.en_juego)
        portador = colocar(self.drac, 1002, 0, Zone.LINEA_DEFENSA)
        objetivo = colocar(self.drac, 1039, 1, Zone.LINEA_DEFENSA)
        arma = colocar(self.drac, 1175, 0, Zone.MANO)
        llamada = colocar(self.drac, 1078, 0, Zone.CEMENTERIO)
        jugar(arma, portador.uid)
        g.state.oro_de_prueba(0)
        self.assertEqual(g.coste_en_juego(arma), 1 if con_samael else 2)
        act = next(a for a in g.acciones_legales(0)
                   if a.tipo.value == "activar_habilidad" and a.uid == arma.uid)
        g.aplicar(act)
        responder_dracula(g, elegir=(objetivo.uid,))
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        return g, llamada

    def test_faq_samael_rebaja_arma_impresa_dos_y_llamada_la_repite(self):
        g, llamada = self.montar(True)
        self.assertIs(llamada.zona, Zone.DESTIERRO)
        self.assertEqual(sum(e.tipo == "habilidad_arma1_repetida"
                             for e in g.log.events), 1)

    def test_llamada_no_repite_arma_que_sigue_costando_dos(self):
        g, llamada = self.montar(False)
        self.assertIs(llamada.zona, Zone.CEMENTERIO)
        self.assertFalse(any(e.tipo == "habilidad_arma1_repetida" for e in g.log.events))


if __name__ == "__main__":
    unittest.main()
