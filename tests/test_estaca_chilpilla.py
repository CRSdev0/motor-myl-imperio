"""Estaca #3012/#3172 + Chilpilla #2008: selección y seguimiento reales."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardInst, Game, TP, Zone  # noqa: E402
from plantilla_onyria import colocar_onyria, relleno_onyria  # noqa: E402


class EstacaChilpilla(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.onyria = CardDb.load(str(R / "myl_onyria.sqlite"))
        cls.libertadores = CardDb.load(str(R / "myl_libertadores.sqlite"))
        cls.db = CardDb.combinar(cls.onyria, cls.libertadores)
        cls.chilpilla = next(d for d in cls.libertadores.all()
                            if int(d.numero) == 2008)

    def escenario(self, impresion, armas_libres):
        g = Game(
            [construir_mazo(self.onyria, 211), construir_mazo(self.libertadores, 212)],
            self.db, seed=341,
        )
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for jugador in g.state.jugadores:
            for zona in Zone:
                jugador.zona(zona).clear()
        g.elecciones.clear()
        g.state.log.clear()
        g.primer_turno = False
        g.state.turno = 2
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        d = self.chilpilla
        chilpilla = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=1, controller=1,
            zona=Zone.LINEA_DEFENSA, texto_flags=d.texto_flags,
        )
        g.state.jugadores[1].linea_defensa.append(chilpilla)
        g.registrar_habilidades_de(chilpilla)
        portador = colocar_onyria(g, 0, 3023, Zone.LINEA_DEFENSA)
        estaca = colocar_onyria(g, 0, impresion, Zone.LINEA_APOYO)
        portador.armas.append(estaca.uid)
        protegido = colocar_onyria(g, 1, 3052, Zone.LINEA_DEFENSA)
        libres = [colocar_onyria(g, 1, 3032, Zone.LINEA_APOYO)
                  for _ in range(armas_libres)]
        for arma, soporte in zip(libres, (protegido, chilpilla)):
            soporte.armas.append(arma.uid)
        mano = [colocar_onyria(g, 0, 3031, Zone.MANO)]
        for j in (0, 1):
            relleno_onyria(g, j, Zone.CASTILLO, 8)
        act = next(a for a in g.acciones_legales(0)
                   if a.tipo.value == "activar_habilidad" and a.uid == estaca.uid)
        g.aplicar(act)
        return g, chilpilla, protegido, libres, mano[0]

    def elegir(self, g, carta):
        a = next(a for a in g.acciones_legales()
                 if a.tipo.value == "elegir_cartas" and a.uids == (carta.uid,))
        g.aplicar(a)

    def test_reimpresiones_protegen_aliados_y_conservan_el_coste_del_arma(self):
        for n in (3012, 3172):
            with self.subTest(impresion=n):
                g, chilpilla, protegido, libres, mano = self.escenario(n, 2)
                seleccion = g.elecciones[0]
                # El objetivo se declara en el Paso A, no al resolver.
                self.assertEqual(
                    seleccion.clave,
                    "habilidad_objetivo:0:activada:"
                    "estaca_roba_baraja_rival_y_mano:estaca_mesa_rival")
                self.assertEqual(set(seleccion.candidatos), {c.uid for c in libres})
                self.elegir(g, libres[0])
                self.assertIs(libres[0].zona, Zone.CASTILLO)
                self.assertIs(libres[1].zona, Zone.LINEA_APOYO)
                self.assertIs(protegido.zona, Zone.LINEA_DEFENSA)
                self.assertIs(chilpilla.zona, Zone.LINEA_DEFENSA)
                self.assertEqual(len(g.state.jugadores[0].mano), 4)
                seleccion = g.elecciones[0]
                self.assertEqual(seleccion.clave, "barajar:0:mano")
                self.assertEqual((seleccion.minimo, seleccion.maximo), (1, 1))
                self.elegir(g, mano)
                self.assertIs(mano.zona, Zone.CASTILLO)
                self.assertEqual(len(g.state.jugadores[0].mano), 3)

    def test_sin_objetivo_libre_conserva_robo_y_no_baraja_mano(self):
        g, chilpilla, protegido, _, mano = self.escenario(3012, 0)
        self.assertFalse(g.elecciones)
        self.assertIs(chilpilla.zona, Zone.LINEA_DEFENSA)
        self.assertIs(protegido.zona, Zone.LINEA_DEFENSA)
        self.assertIs(mano.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].mano), 4)


if __name__ == "__main__":
    unittest.main()
