"""Transformación contra un recargo al rival (FAQ Imperio).

https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/
Escenarios acotados: mesa inicial colocada y ataque/jugadas por la API pública.
No se inyectan programas ni se da por certificada la legalidad de un mazo.
"""
from __future__ import annotations

import unittest

import test_ediciones_mixtas as mixtas
from plantilla_dracula import responder_dracula
from myl.engine import Action, CardInst, TP, Zone


class TransformacionRecargo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        mixtas.EdicionesMixtas.setUpClass()
        cls.f = mixtas.EdicionesMixtas()

    def poner(self, g, base, num, j, zona):
        d = self.f.defn(base, num)
        c = CardInst(g.state.nuevo_uid(), d.id, j,
                     controller=j if zona.en_juego else None,
                     zona=zona, texto_flags=d.texto_flags)
        g.state.jugadores[j].zona(zona).append(c)
        if zona.en_juego:
            c.turno_entrada_juego = 0
            g.registrar_habilidades_de(c)
        return c

    def preparar(self, oro=True, transformacion=True):
        g = self.f.game()
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        st = g.state
        for j in st.jugadores:
            for zona in Zone:
                j.zona(zona).clear()
        g.primer_turno = False
        st.turno = 4
        st.turno_de = st.activo = 0
        st.inactivo = 1
        st.tp = TP.VIGILIA_LIBRE
        for j in (0, 1):
            for _ in range(18):
                self.poner(g, self.f.drac, 1002, j, Zone.CASTILLO)
        tr = (self.poner(g, self.f.vig, 280, 1, Zone.MANO)
              if transformacion else None)
        if tr is not None and oro:
            for _ in range(g.db.get(tr.def_id).coste_oro):
                st.oro_de_prueba(1)
        return g, tr

    def aplicar(self, g, a):
        self.assertIn(a, g.acciones_legales())
        g.aplicar(a)

    def empezar_ataque(self, g):
        a = self.poner(g, self.f.lib, 2007, 0, Zone.LINEA_DEFENSA)
        g.state.tp = TP.DECLARAR_ATAQUE
        self.aplicar(g, Action.atacar([a.uid]))

    def test_previene_el_recargo_de_manuel_pero_manuel_roba(self):
        g, tr = self.preparar()
        p0, p1 = g.state.jugadores
        castillo = len(p1.castillo)
        self.empezar_ataque(g)
        self.assertEqual(len(p0.mano), 0)  # se responde antes del Paso E
        self.assertEqual(g.recargo_afectar_max(1), 0)
        self.aplicar(g, Action.jugar(tr.uid))
        responder_dracula(g, opcion="jugador")
        self.assertIs(tr.zona, Zone.DESTIERRO)
        self.assertEqual(len(p0.mano), 1)  # robo de Manuel no se previene
        self.assertEqual(len(p1.mano), 1)  # búsqueda de Transformación
        self.assertEqual(len(p1.castillo), castillo - 1)
        self.assertEqual(g.recargo_afectar_max(1), 0)
        self.assertTrue(any(e.tipo == "accion_prevenida"
                            and e.datos.get("paso") == "recargo_afectar"
                            for e in g.log.events))

    def test_declinar_o_no_poder_pagar_conserva_recargo_y_robo(self):
        for oro in (True, False):
            with self.subTest(oro=oro):
                g, tr = self.preparar(oro=oro)
                self.empezar_ataque(g)
                if oro:
                    self.assertIn(Action.jugar(tr.uid), g.acciones_legales())
                else:
                    # Sin pago no se abre D y el motor ya dejó el ataque
                    # en la siguiente fase automática.
                    self.assertFalse(g.elecciones)
                responder_dracula(g)
                self.assertIs(tr.zona, Zone.MANO)
                self.assertEqual(len(g.state.jugadores[0].mano), 1)
                self.assertEqual(g.recargo_afectar_max(1), 1)

    def test_sexto_sello_solo_bota_el_castillo_no_protegido(self):
        g, tr = self.preparar()
        p0, p1 = g.state.jugadores
        sello = self.poner(g, self.f.vig, 61, 0, Zone.MANO)
        for _ in range(g.db.get(sello.def_id).coste_oro):
            g.state.oro_de_prueba(0)
        self.aplicar(g, Action.jugar(sello.uid))
        self.aplicar(g, Action.jugar(tr.uid))
        responder_dracula(g, opcion="jugador")
        self.assertEqual((len(p0.cementerio), len(p1.cementerio)), (7, 0))
        self.assertEqual((len(p0.castillo), len(p1.castillo)), (12, 17))
        self.assertEqual(len(p1.mano), 1)
        self.assertIs(tr.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
