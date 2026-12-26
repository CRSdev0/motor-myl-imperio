"""FAQ Imperio 26-10-2026: White Worm lee el coste en mesa antes de convertir.

https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/
El fixture posiciona una Vigilia de turno 4; las cartas y habilidades vienen
de las bases y el catálogo mixto. No se fuerza la habilidad ni la prevención.
"""
from __future__ import annotations

import unittest

import test_ediciones_mixtas as mixtas
from myl.engine import Action, CardInst, CardType, TP, Zone


class WhiteWormCoste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        mixtas.EdicionesMixtas.setUpClass()
        cls.fixture = mixtas.EdicionesMixtas()

    def aplicar(self, g, accion):
        self.assertIn(accion, g.acciones_legales())
        g.aplicar(accion)

    def poner(self, g, base, numero, jugador, zona):
        d = self.fixture.defn(base, numero)
        c = CardInst(g.state.nuevo_uid(), d.id, jugador,
                     controller=jugador if zona.en_juego else None,
                     zona=zona, texto_flags=d.texto_flags)
        g.state.jugadores[jugador].zona(zona).append(c)
        if zona.en_juego:
            g.registrar_habilidades_de(c)
            c.turno_entrada_juego = 0
        return c

    def preparar(self, numero, aura=None, controlador_aura=1, responder=False):
        t = self.fixture
        g = t.game()
        while g.pendientes_mul:
            self.aplicar(g, g.acciones_legales()[0])
        for j in g.state.jugadores:
            for z in Zone:
                j.zona(z).clear()
            j.ha_perdido = False
        g.primer_turno = False
        g.state.turno = 4
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        for j in (0, 1):
            for _ in range(18):
                self.poner(g, t.drac, 1002, j, Zone.CASTILLO)
        if aura is not None:
            self.poner(g, t.vig, aura, controlador_aura, Zone.LINEA_DEFENSA)
        white = self.poner(g, t.drac, 1037, 0, Zone.LINEA_DEFENSA)
        victima = self.poner(g, t.drac, numero, 1, Zone.LINEA_DEFENSA)
        oro = self.poner(g, t.drac, 1086, 0, Zone.RESERVA_ORO)
        rom = (self.poner(g, t.drac, 1187, 1, Zone.RESERVA_ORO)
               if responder else None)
        return g, white, victima, oro, rom

    def verificar(self, numero, coste_impreso, coste_antes,
                  aura=None, controlador_aura=1, responder=False,
                  barajar_convertida=False):
        g, white, victima, oro, rom = self.preparar(
            numero, aura, controlador_aura, responder)
        self.assertEqual(g.db.get(victima.def_id).coste_oro, coste_impreso)
        self.assertEqual(g.coste_en_juego(victima), coste_antes)
        indice = len(g.log.events)
        activaciones = [a for a in g.acciones_legales(0)
                        if a.uid == white.uid and a.objetivo == 0
                        and a.tipo.name == "ACTIVAR_HABILIDAD"]
        self.assertTrue(activaciones)
        self.aplicar(g, activaciones[0])
        respondio = False
        eligio_objetivo = False
        eligio_oro = False
        for _ in range(25):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                posibles = [a for a in g.acciones_legales()
                             if rom is not None and a.uid == rom.uid]
                if posibles and not respondio:
                    self.aplicar(g, posibles[0])
                    respondio = True
                else:
                    self.aplicar(g, Action.no_responder())
            elif e.tipo.value == "cartas":
                if not eligio_objetivo:
                    self.assertIn(victima.uid, e.candidatos)
                    self.assertNotIn(oro.uid, e.candidatos)
                    self.aplicar(g, Action.elegir_cartas((victima.uid,)))
                    eligio_objetivo = True
                else:
                    # Se declara recién tras convertir; ambos Oros son elegibles.
                    self.assertFalse(responder)
                    self.assertGreaterEqual(coste_antes, 3)
                    self.assertIn(oro.uid, e.candidatos)
                    self.assertIn(victima.uid, e.candidatos)
                    elegido = victima if barajar_convertida else oro
                    self.aplicar(g, Action.elegir_cartas((elegido.uid,)))
                    eligio_oro = True
            elif e.tipo.value == "opcion":
                self.aplicar(g, Action.elegir_opcion(e.opciones[0]))
            else:
                self.fail((e.tipo, e.clave))
        self.assertFalse(g.elecciones)
        self.assertTrue(eligio_objetivo)
        self.assertEqual(respondio, responder)
        eventos = g.log.events[indice:]
        conversiones = [e for e in eventos if e.tipo == "convertir"
                        and e.datos.get("carta") == victima.uid]
        barajados = [e for e in eventos if e.tipo == "barajar_castillo"]
        if responder:
            self.assertFalse(eligio_oro)
            self.assertFalse(barajados)
            self.assertFalse(conversiones)
            self.assertIs(oro.zona, Zone.RESERVA_ORO)
            self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
            self.assertIs(g.state.tipo_efectivo(victima), CardType.ALIADO)
            self.assertEqual(victima.controller, 1)
            return
        self.assertEqual(len(conversiones), 1)
        self.assertEqual(victima.owner, 1)
        esperaba_barajar = coste_antes >= 3
        self.assertEqual(eligio_oro, esperaba_barajar)
        self.assertEqual(len(barajados), int(esperaba_barajar))
        if esperaba_barajar and barajar_convertida:
            self.assertIs(victima.zona, Zone.CASTILLO)
            self.assertIs(oro.zona, Zone.RESERVA_ORO)
        else:
            self.assertIs(oro.zona, Zone.CASTILLO if esperaba_barajar
                          else Zone.RESERVA_ORO)
            self.assertIs(victima.zona, Zone.ORO_PAGADO)
            self.assertIs(g.state.tipo_efectivo(victima), CardType.ORO)
            self.assertEqual(victima.controller, 0)
            self.assertIsNone(g.coste_en_juego(victima))

    def test_umbral_sin_modificadores(self):
        for coste, carta in ((2, 1152), (3, 1156)):
            with self.subTest(coste=coste):
                self.verificar(carta, coste, coste)

    def test_belcebu_sube_costo_dos_a_tres_y_permite_barajar_convertida(self):
        self.verificar(1152, 2, 3, aura=10, barajar_convertida=True)

    def test_samael_reduce_costo_tres_a_dos_y_no_baraja(self):
        self.verificar(1156, 3, 2, aura=92, controlador_aura=0)

    def test_romualdito_impide_conversion_y_no_baraja(self):
        self.verificar(1156, 3, 3, responder=True)


if __name__ == "__main__":
    unittest.main()
