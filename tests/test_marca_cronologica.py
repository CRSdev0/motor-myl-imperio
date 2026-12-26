"""FAQ Imperio (20-jul-2026): Marca y nuevas ganancias continuas."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_cartas import DB, Action, TP, Zone, colocar, jugar_desde_mano, relleno
from plantilla_libertadores import DB_LIBERTADORES, colocar_libertadores
from plantilla_dracula import DB_DRACULA, colocar_dracula
from test_cartas_oleada3_fuerza import responder
from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, Game


class MarcaCronologica(unittest.TestCase):
    def montar(self, mixta):
        extras = (DB_LIBERTADORES,) if mixta else ()
        db = CardDb.combinar(DB, DB_DRACULA, *extras)
        g = Game([construir_mazo(DB, seed=71), construir_mazo(DB, seed=72)],
                 db, seed=73)
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for j in g.state.jugadores:
            for z in Zone:
                j.zona(z).clear()
            j.ha_perdido = False
        g.primer_turno = False
        g.state.ganador = None
        g.state.turno_de = g.state.activo = g.state.prioridad = 0
        g.state.inactivo = 1
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, 14)
        aliado = colocar_dracula(g, 0, 1002, Zone.LINEA_DEFENSA)
        marca = colocar(g, 0, 57, Zone.MANO)
        return g, aliado, marca

    def caso(self, mixta, primero_marca, arma=43):
        g, aliado, marca = self.montar(mixta)
        base = g.fuerza_efectiva(aliado)

        def jugar_marca():
            jugar_desde_mano(g, marca)
            responder(g)
            self.assertIs(marca.zona, Zone.CEMENTERIO)
            self.assertEqual(g.state.marca_justos_turno, g.state.turno)

        def nueva_fuente():
            if mixta:
                patria = colocar_libertadores(g, 0, 2206, Zone.MANO)
                # Fixture: coloca el punto de decisión de Oro sin afirmar
                # que se alcance mediante la secuencia normal en este turno.
                st = g.state
                st.tp = TP.PONER_ORO
                st.jugadores[0].oro_puesto_este_turno = False
                st.jugadores[0].ha_hecho_accion_en_vigilia = False
                g.aplicar(Action.oro(patria.uid))
                responder(g)
                self.assertIs(patria.zona, Zone.RESERVA_ORO)
            else:
                espada = colocar(g, 0, arma, Zone.MANO)
                jugar_desde_mano(g, espada, aliado.uid)
                responder(g, opcion="castillo_rival")
                self.assertIn(espada.uid, aliado.armas)

        a, b = (jugar_marca, nueva_fuente) if primero_marca else (
            nueva_fuente, jugar_marca)
        a()
        b()
        durante = g.fuerza_efectiva(aliado) - base

        turno = g.state.turno
        g.state.tp = TP.FIN_DE_TURNO
        g.auto_avanzar()
        self.assertGreater(g.state.turno, turno)
        despues = g.fuerza_efectiva(aliado) - base
        return durante, despues

    def test_espada_del_juicio_en_ambos_ordenes(self):
        self.assertEqual(self.caso(False, False), (2, 2))
        self.assertEqual(self.caso(False, True), (4, 2))

    def test_lanza_de_exorcista_verifica_tope_de_cuatro(self):
        self.assertEqual(self.caso(False, False, arma=264), (3, 3))
        self.assertEqual(self.caso(False, True, arma=264), (4, 3))

    def test_patria_vieja_mixta_en_ambos_ordenes(self):
        self.assertEqual(self.caso(True, False), (1, 1))
        self.assertEqual(self.caso(True, True), (2, 1))


if __name__ == "__main__":
    unittest.main()
