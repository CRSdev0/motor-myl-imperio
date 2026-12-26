"""FAQ Imperio del 26-10-2026: Gurzil destierra el lote mostrado.

https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/
Se montan zonas y se posiciona la fase de ataque. No se simula reparto de
mazos de torneo ni se inyectan programas: las impresiones se leen de sus bases.
"""
from __future__ import annotations

import unittest

import test_ediciones_mixtas as mixtas
from plantilla_dracula import responder_dracula
from myl.engine import Action, CardInst, TP, Zone


class GurzilPan(unittest.TestCase):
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

    def preparar(self, *, castillo_rival, pan, abraham=False):
        t = self.fixture
        g = t.game()
        while g.pendientes_mul:
            self.aplicar(g, g.acciones_legales()[0])
        st = g.state
        self.assertTrue(g.db.es_mixta)
        for jugador in st.jugadores:
            for z in Zone:
                jugador.zona(z).clear()
            jugador.ha_perdido = False
        g.primer_turno = False
        st.turno = 4
        st.turno_de = st.activo = 0
        st.inactivo = 1
        st.tp = TP.VIGILIA_LIBRE
        inicial = self.poner(g, t.vig, 89, 1, Zone.CASTILLO) if abraham else None
        for j, total in ((0, 18), (1, castillo_rival - int(abraham))):
            for _ in range(total):
                self.poner(g, t.drac, 1002, j, Zone.CASTILLO)
        if pan:
            self.poner(g, t.drac, 1212, 1, Zone.RESERVA_ORO)
        return g, inicial

    def jugar_vampiro(self, g):
        t = self.fixture
        vamp = self.poner(g, t.drac, 1218, 0, Zone.MANO)
        for _ in range(g.db.get(vamp.def_id).coste_oro):
            g.state.oro_de_prueba(0)
        self.aplicar(g, Action.jugar(vamp.uid))
        responder_dracula(g)
        self.assertIs(vamp.zona, Zone.CEMENTERIO)

    def cerrar_respuestas(self, g):
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            self.aplicar(g, Action.no_responder())

    def atacar_y_comprobar(self, g, esperado):
        t = self.fixture
        st = g.state
        rival = st.jugadores[1]
        p0 = st.jugadores[0]
        a = self.poner(g, t.lib, 2242, 0, Zone.LINEA_DEFENSA)
        b = self.poner(g, t.lib, 2002, 0, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(a) + g.fuerza_efectiva(b), 9)
        antes = list(rival.castillo)
        destierro_antes = {c.uid for c in rival.destierro}
        consumo_antes = rival.botadas_desterradas_castillo_este_turno
        mano_antes = len(p0.mano)
        st.tp = TP.DECLARAR_ATAQUE
        self.aplicar(g, Action.atacar([a.uid]))
        self.cerrar_respuestas(g)
        self.aplicar(g, Action.elegir_cartas((a.uid,)))
        self.aplicar(g, Action.elegir_cartas((a.uid, b.uid)))
        self.cerrar_respuestas(g)
        self.assertFalse(g.elecciones)

        mostrado, = [e for e in g.log.events if e.tipo == "mostrar_resuelto"
                     and e.datos["motivo"] == "gurzil_mostrar"]
        self.assertEqual(mostrado.datos["reveladas"], [c.uid for c in antes[:9]])
        self.assertEqual(mostrado.datos["movidas"], [c.uid for c in antes[:esperado]])
        self.assertEqual({c.uid for c in rival.destierro} - destierro_antes,
                         {c.uid for c in antes[:esperado]})
        # El DAR manda barajar al terminar Mostrar; solo se fija pertenencia.
        self.assertCountEqual([c.uid for c in rival.castillo],
                              [c.uid for c in antes[esperado:]])
        self.assertEqual(rival.botadas_desterradas_castillo_este_turno,
                         consumo_antes + esperado)
        self.assertEqual(len(p0.mano), mano_antes + 1)
        self.assertFalse(st.terminada)

    def test_cupo_tras_vampiro_eterno_y_control_sin_pan(self):
        for pan, total, usadas, esperado in ((True, 28, 14, 1),
                                            (True, 30, 15, 0),
                                            (False, 28, 14, 9)):
            with self.subTest(pan=pan, total=total):
                g, _ = self.preparar(castillo_rival=total, pan=pan)
                self.jugar_vampiro(g)
                rival = g.state.jugadores[1]
                self.assertEqual(rival.botadas_desterradas_castillo_este_turno, usadas)
                self.assertEqual(len(rival.cementerio), usadas)
                self.atacar_y_comprobar(g, esperado)

    def test_abraham_revelado_no_interrumpe_el_lote(self):
        g, abraham = self.preparar(castillo_rival=18, pan=False, abraham=True)
        self.atacar_y_comprobar(g, 9)
        self.assertIs(abraham.zona, Zone.DESTIERRO)

    def test_duelo_magico_limita_botar_pero_no_desterrar_desde_castillo(self):
        g, _ = self.preparar(castillo_rival=30, pan=False)
        t = self.fixture
        st = g.state
        self.poner(g, t.lib, 2242, 1, Zone.MANO)
        duelo = self.poner(g, t.lib, 2076, 0, Zone.MANO)
        for _ in range(g.db.get(duelo.def_id).coste_oro or 0):
            st.oro_de_prueba(0)
        self.aplicar(g, Action.jugar(duelo.uid))
        responder_dracula(g)
        self.assertIs(duelo.zona, Zone.DESTIERRO)
        self.assertTrue(any(r.get("tipo") == "limite_botar" and r.get("jugador") == 1
                            for r in st.reglas_globales_temporales))
        self.jugar_vampiro(g)
        rival = st.jugadores[1]
        self.assertEqual(len(rival.cementerio), 10)
        self.atacar_y_comprobar(g, 9)


    def test_el_cupo_se_reinicia_en_la_transicion_real_de_turno(self):
        g, _ = self.preparar(castillo_rival=30, pan=True)
        self.jugar_vampiro(g)
        st = g.state
        rival = st.jugadores[1]
        self.assertEqual(rival.botadas_desterradas_castillo_este_turno, 15)
        # Se posiciona el último punto; auto_avanzar ejecuta la transición
        # ordinaria y resetea los contadores, sin escribirlos en el fixture.
        st.tp = TP.FIN_DE_TURNO
        g.auto_avanzar()
        self.assertEqual(st.turno, 5)
        self.assertEqual(st.turno_de, 1)
        self.assertEqual(rival.botadas_desterradas_castillo_este_turno, 0)


if __name__ == "__main__":
    unittest.main()

