"""FAQ Imperio: Chakram, Terminal P-12 y la mano descubierta de Lady Mina."""
import unittest

import test_ediciones_mixtas as mixtas
from plantilla_dracula import responder_dracula, jugar_dracula
from myl.engine import Action, CardInst, TP, Zone


class ChakramPrivacidad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        mixtas.EdicionesMixtas.setUpClass()

    def caso(self, terminal, mina, retira_mina=False):
        m = mixtas.EdicionesMixtas()
        g = m.game()
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for j in g.state.jugadores:
            for z in Zone:
                j.zona(z).clear()
            j.ha_perdido = False
            j.oro_puesto_este_turno = False
            j.ha_hecho_accion_en_vigilia = False
        g.primer_turno = False

        def poner(ed, numero, j, z):
            d = m.defn(ed, numero)
            c = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=j,
                         controller=j if z.en_juego else None, zona=z,
                         texto_flags=d.texto_flags)
            g.state.jugadores[j].zona(z).append(c)
            return c

        for j in (0, 1):
            for _ in range(12):
                poner(m.drac, 1002, j, Zone.CASTILLO)
        objetivo = poner(m.drac, 1152, 1, Zone.MANO)
        if terminal:
            oro = poner(m.vig, 262, 1, Zone.MANO)
            g.state.turno_de = g.state.activo = 1
            g.state.inactivo = 0
            g.state.tp = TP.PONER_ORO
            a = Action.oro(oro.uid)
            self.assertIn(a, g.acciones_legales(1))
            g.aplicar(a)
            responder_dracula(g)
            self.assertIs(oro.zona, Zone.RESERVA_ORO)
        if mina:
            harker = poner(m.drac, 1007, 0, Zone.MANO)
            jugar_dracula(g, harker)
            responder_dracula(g)
            self.assertTrue(g.mano_publica_de(1))
            if retira_mina:
                # Aísla la vigencia de la continua; el resto usa acciones legales.
                g.state.mover(harker, Zone.CEMENTERIO, razon="fixture_sale_mina")
        self.assertEqual(g.mano_publica_de(1), mina and not retira_mina)
        self.assertEqual(g.prohibicion_mirar(0, 1, "mano") is not None, terminal)

        portador = poner(m.drac, 1002, 0, Zone.LINEA_DEFENSA)
        arma = poner(m.lib, 2248, 0, Zone.MANO)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(g.db.get(arma.def_id).coste_oro or 0):
            g.state.oro_de_prueba(0)
        jugada = Action.jugar(arma.uid, portador.uid)
        self.assertIn(jugada, g.acciones_legales(0))
        g.aplicar(jugada)
        responder_dracula(g)
        self.assertIn(arma.uid, portador.armas)
        mano0 = len(g.state.jugadores[0].mano)
        activar = next(a for a in g.acciones_legales(0)
                       if a.uid == arma.uid and a.tipo.name == "ACTIVAR_HABILIDAD")
        g.aplicar(activar)
        menu = bool(g.elecciones and g.elecciones[0].clave.startswith("prohibir_mano_rival:"))
        permitido = not terminal or (mina and not retira_mina)
        self.assertEqual(menu, permitido)
        if permitido:
            self.assertEqual(g.elecciones[0].candidatos, (objetivo.uid,))
            g.aplicar(Action.elegir_cartas([objetivo.uid]))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[0].mano), mano0 + 1)
        self.assertEqual(bool(g.state.prohibiciones_jugar_por_nombre), permitido)
        if permitido:
            self.assertEqual(g.state.prohibiciones_jugar_por_nombre[-1]["nombre"],
                             g.state.nombre_de(objetivo))
        self.assertIs(objetivo.zona, Zone.MANO)

    def test_mano_privada_sin_prohibicion(self):
        self.caso(False, False)

    def test_terminal_privada_no_elige_pero_roba(self):
        self.caso(True, False)

    def test_terminal_no_impide_elegir_de_mano_publica(self):
        self.caso(True, True)

    def test_terminal_vuelve_a_impedir_elegir_al_salir_mina(self):
        self.caso(True, True, True)


if __name__ == "__main__":
    unittest.main()

