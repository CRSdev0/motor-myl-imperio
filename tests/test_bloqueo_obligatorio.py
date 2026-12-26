"""Regresiones por entrada real de El Demeter (DRAC 030-109 M)."""
import unittest

from myl.engine import Action, ActionType as A, GameError, TP, Zone as Z
from myl.engine.cards import estado_temporal
from plantilla_cartas import colocar
from plantilla_dracula import colocar_dracula as D, responder_dracula, activar_dracula
from test_cartera_compuestas import escena
from test_sancho_bloqueo import abrir

DEMETER, DUQUE, ELIJAH, GUSANO, ELIAS, LOS_MARCADOS = 1049, 1152, 1067, 1111, 86, 157


def mesa(ataques, defensas, obligatorias, *, tope=False):
    g = escena()
    g.modo_ventana_respuesta = "solo_si_hay_respuesta"
    atacantes = [D(g, 0, n, Z.LINEA_DEFENSA) for n in ataques]
    bloqueadoras = [D(g, 1, n, Z.LINEA_DEFENSA) if n >= 1000
                    else colocar(g, 1, n, Z.LINEA_DEFENSA) for n in defensas]
    for c in atacantes:
        c.turno_entrada_juego = 1
    for indice in obligatorias:
        oro = D(g, 0, DEMETER, Z.RESERVA_ORO)
        activar_dracula(g, oro, 0, bloqueadoras[indice].uid)
        assert estado_temporal(bloqueadoras[indice], "debe_bloquear")
    if tope:
        marcados = colocar(g, 0, LOS_MARCADOS, Z.CEMENTERIO)
        activar_dracula(g, marcados, 1)
        assert g.limite_bloqueadores(1) == 2
    abrir(g, atacantes)
    return g, tuple(c.uid for c in atacantes), tuple(c.uid for c in bloqueadoras)


class BloqueosObligatorios(unittest.TestCase):
    def test_demeter_impide_eludir_la_obligacion_con_otro_bloqueador(self):
        g, (a,), (obliga, extra) = mesa((DUQUE,), (DUQUE, DUQUE), (0,))
        apro = Action.bloquear((obliga,a))
        ilegal = Action.bloquear((extra,a))
        self.assertEqual(g.acciones_legales(), [apro])
        self.assertEqual(list(g.iterar_bloqueos_legales(1)), [apro])
        for error in (ilegal, Action.bloquear([])):
            with self.assertRaises(GameError):
                g.aplicar(error)
            self.assertEqual(g.pares_de_bloqueo(), [])
        g.aplicar(apro)
        self.assertEqual(g.bloqueador_de(a), obliga)

    def test_dos_demeter_elijah_prioriza_la_unica_asignacion_posible(self):
        g, (a,gusano), (elijah, normal) = mesa((DUQUE, GUSANO),
                                               (ELIJAH, DUQUE), (0,1))
        self.assertTrue(g.es_imbloqueable(g._buscar_instancia(gusano)))
        solo = Action.bloquear((elijah,a))
        legal = Action.bloquear(((normal,a),(elijah,gusano)))
        self.assertEqual(g.acciones_legales(), [legal])
        self.assertEqual(list(g.iterar_bloqueos_legales(1)), [legal])
        with self.assertRaises(GameError):
            g.aplicar(solo)
        g.aplicar(legal)
        self.assertCountEqual(g.pares_de_bloqueo(), legal.pares)

    def test_imposible_no_fuerza_y_control_sin_demeter_preserva_opciones(self):
        g, (a,), (normal,) = mesa((GUSANO,), (DUQUE,), (0,))
        pasar = Action.bloquear([])
        self.assertEqual(g.acciones_legales(), [pasar])
        g.aplicar(pasar)
        g, (a,), (x,y) = mesa((DUQUE,), (DUQUE,DUQUE), ())
        self.assertSetEqual(set(g.acciones_legales()), {
            pasar, Action.bloquear((x,a)), Action.bloquear((y,a))})

    def test_elias_puede_bloquear_doble_sin_omitir_otro_obligado(self):
        g, (a,b), (elias,normal) = mesa((DUQUE,DUQUE), (ELIAS,DUQUE), (0,1))
        doble_de_uno = Action.bloquear(((elias,a),(elias,b)),
                                      max_por_bloqueador={elias:2})
        p, q = Action.bloquear(((elias,a),(normal,b))), Action.bloquear(((elias,b),(normal,a)))
        self.assertSetEqual(set(g.acciones_legales()), {p,q})
        with self.assertRaises(GameError):
            g.aplicar(doble_de_uno)
        g.aplicar(p)
        self.assertCountEqual(g.pares_de_bloqueo(), p.pares)
        # Si solo Elias debe bloquear, puede hacerlo contra ambos.
        g, (a,b), (elias,normal) = mesa((DUQUE,DUQUE), (ELIAS,DUQUE), (0,))
        doble_de_uno = Action.bloquear(((elias,a),(elias,b)),
                                      max_por_bloqueador={elias:2})
        self.assertIn(doble_de_uno,g.acciones_legales())
        g.aplicar(doble_de_uno)
        self.assertCountEqual(g.pares_de_bloqueo(),doble_de_uno.pares)

    def test_los_marcados_limita_tres_obligaciones_sin_paralizar_la_partida(self):
        g, (a,b,c), (x,y,z) = mesa((DUQUE,DUQUE,DUQUE), (DUQUE,DUQUE,DUQUE),
                                  (0,1,2), tope=True)
        leg = g.acciones_legales()
        self.assertEqual(len(leg),18)
        self.assertTrue(all(len(ac.pares)==2 for ac in leg))
        g.aplicar(leg[0])
        self.assertEqual(len(g.pares_de_bloqueo()),2)


if __name__ == "__main__":
    unittest.main(verbosity=2)

