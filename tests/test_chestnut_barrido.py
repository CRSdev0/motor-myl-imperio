"""Barridos ciertos de Paso C: Chestnut Hill #1233 frente a Sexto Sello #0061."""
from __future__ import annotations

import unittest

from myl.engine import Action, Game, Zone, TP
from myl.bot.deckbuilder import construir_mazo
from tools.simular_torneo_mixto import _cargar_bases
from plantilla_cartas import colocar
from plantilla_onyria import colocar_onyria
from plantilla_dracula import colocar_dracula, responder_dracula
from plantilla_libertadores import colocar_libertadores
from test_lote_dracula_104 import ofertas


class _Dados:
    def __init__(self, real, valores):
        self.real = real
        self.valores = list(valores)

    def __getattr__(self, nombre):
        return getattr(self.real, nombre)

    def randint(self, primero, ultimo):
        return self.valores.pop(0)


class BarridoChestnut(unittest.TestCase):
    def escena(self, dados=(4, 3), *, chestnut=True):
        db, _, _ = _cargar_bases()
        g = Game([construir_mazo(db, seed=x) for x in (71, 72)], db, seed=920731)
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for j, p in enumerate(g.state.jugadores):
            for z in Zone:
                p.zona(z).clear()
            for _ in range(18):
                colocar_libertadores(g, j, 2018, Zone.CASTILLO)
        g.state.log.clear()
        g.state.turno = 4
        g.state.turno_de = g.state.activo = g.state.prioridad = 0
        g.state.inactivo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        g.primer_turno = False
        fuentes = []
        if chestnut:
            fuentes = [colocar_dracula(g, 1, 1233, Zone.LINEA_APOYO)
                       for _ in range(2)]
        salva = colocar_onyria(g, 1, 3002, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, 1, 3005, Zone.LINEA_DEFENSA)
        propio_efecto = colocar_onyria(g, 0, 3005, Zone.LINEA_DEFENSA)
        oro = colocar_dracula(g, 1, 1212, Zone.RESERVA_ORO)
        sello = colocar(g, 0, 61, Zone.MANO)
        for _ in range(7):
            g.state.oro_de_prueba(0)
        g.rng._r = _Dados(g.rng._r, dados)
        accion = next(a for a in g.acciones_legales() if a.uid == sello.uid)
        g.aplicar(accion)
        return g, fuentes, salva, otro, propio_efecto, oro

    def test_declara_ambas_copias_para_una_victima_del_barrido(self):
        g, (c1, c2), salva, otro, propio_efecto, oro = self.escena()
        for c in (c1, c2):
            legales = ofertas(g, c, jugador=1)
            for destino in (salva, otro):
                self.assertTrue(any(f" #{destino.uid} (" in a.eleccion
                                    for a in legales), (c.uid, destino.uid))
            for excluida in (oro, propio_efecto):
                self.assertFalse(any(f" #{excluida.uid} (" in a.eleccion
                                     for a in legales), excluida.uid)
            elegir = next(a for a in legales
                          if f" #{salva.uid} (" in a.eleccion)
            g.aplicar(elegir)
            self.assertEqual(g.rng._r.valores, [4, 3])
        g.aplicar(Action.elegir_opcion("terminar_declaraciones"))
        responder_dracula(g)
        self.assertIs(salva.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        self.assertIs(propio_efecto.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(g.rng._r.valores, [])
        dados = [e.datos["dados"] for e in g.state.log.events
                 if e.tipo == "tirar_dados"]
        self.assertEqual(dados, [[4], [3]])
        self.assertEqual(len(g.state.jugadores[0].destierro), 2)

    def test_declinar_no_gasta_dados_ni_protege_del_barrido(self):
        g, fuentes, salva, otro, _, _ = self.escena()
        self.assertTrue(all(ofertas(g, c, jugador=1) for c in fuentes))
        g.aplicar(Action.elegir_opcion("terminar_declaraciones"))
        responder_dracula(g)
        self.assertIs(salva.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        self.assertEqual(g.rng._r.valores, [4, 3])

    def test_sin_chestnut_el_barrido_no_abre_paso_c(self):
        g, _, salva, otro, _, _ = self.escena(chestnut=False)
        self.assertFalse(any(e.clave.startswith("prevencion_paso_c:")
                             for e in g.elecciones))
        responder_dracula(g)
        self.assertIs(salva.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)

    def tardia(self, dados, copias=1):
        """#020 desde el Cementerio elige al resolver qué carta Destierra."""
        g, *_ = self.escena(chestnut=False)
        for p in g.state.jugadores:
            for z in Zone:
                if z is not Zone.CASTILLO:
                    p.zona(z).clear()
        g.elecciones.clear()
        g.en_curso.clear()
        g.state.tp = TP.VIGILIA_LIBRE
        fuentes = [colocar_dracula(g, 1, 1233, Zone.LINEA_APOYO)
                   for _ in range(copias)]
        victima = colocar_libertadores(g, 1, 2018, Zone.LINEA_DEFENSA)
        caida = colocar(g, 0, 20, Zone.CEMENTERIO)
        colocar_dracula(g, 0, 1212, Zone.RESERVA_ORO)
        g.rng._r = _Dados(g.rng._r, dados)
        g.aplicar(next(a for a in g.acciones_legales(0)
                       if a.uid == caida.uid))
        for _ in range(4):
            if any(victima.uid in e.candidatos for e in g.elecciones):
                break
            g.aplicar(next(a for a in g.acciones_legales()
                           if a.tipo.value in ("pasar_prioridad",
                                               "no_responder")))
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        return g, fuentes, victima

    def test_salida_elegida_al_resolver_tambien_ofrece_el_dado(self):
        for dado, sale in ((4, False), (3, True), (None, True)):
            with self.subTest(dado=dado):
                g, _f, victima = self.tardia([dado] if dado else [])
                self.assertTrue(victima.zona.en_juego)
                antes = len(g.state.jugadores[0].castillo)
                self.assertEqual(g.elecciones[0].jugador, 1)
                self.assertTrue(
                    g.elecciones[0].clave.startswith("salida_tardia:"))
                g.aplicar(Action.elegir_cartas(
                    (victima.uid,) if dado else ()))
                self.assertFalse(g.elecciones)
                self.assertIs(victima.zona is Zone.DESTIERRO, sale)
                self.assertEqual(
                    antes - len(g.state.jugadores[0].castillo),
                    2 if dado == 3 else 0)

    def test_salida_tardia_dos_copias_dan_dos_intentos(self):
        g, _f, victima = self.tardia([3, 4], copias=2)
        for _ in range(2):
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertFalse(g.elecciones)
        self.assertTrue(victima.zona.en_juego)


if __name__ == "__main__":
    unittest.main()
