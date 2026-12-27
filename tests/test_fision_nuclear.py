"""Regresiones de Fisión Nuclear, FAQ de Imperio 25-02-2026, con cartas reales."""
from __future__ import annotations

import unittest

from plantilla_cartas import (
    Action, CardType, Zone, colocar, eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine.actions import ActionType


class FisionNuclear(unittest.TestCase):
    def preparar(self, numero=254, *, paga=True):
        g = partida(2540 + numero)
        g.primer_turno = False
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, 18, CardType.ALIADO,
                    excluir_numeros=(61, 254, 292), permitir_conectadas=True)
        victimas = [colocar(g, 0, coste, Zone.LINEA_DEFENSA)
                    for coste in (-1, -2)]
        propia = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        fision = colocar(g, 0, numero, Zone.MANO)
        jugar_desde_mano(g, fision)
        self.assertIs(fision.zona, Zone.DESTIERRO)
        self.assertTrue(g.jugador_protegido(0))
        self.assertFalse(g.jugador_protegido(1))
        sello = colocar(g, 1, 61, Zone.MANO)
        pago = colocar(g, 1, -1, Zone.MANO) if paga else None
        antes = tuple(g.state.jugadores[0].castillo)
        return g, victimas, propia, sello, pago, antes

    def peaje(self, g):
        self.assertTrue(g.elecciones, "falta la elección de peaje")
        p = g.elecciones[0]
        self.assertTrue(p.clave.startswith("fision_peaje:"), p.clave)
        self.assertTrue(p.privada)
        self.assertEqual(p.jugador, 1)
        self.assertFalse(g.elecciones_para(0))
        self.assertEqual(g.acciones_legales(0), [])
        return p

    def test_c254_y_c292_un_pago_para_dos_y_no_vulnera_al_jugador(self):
        for numero in (254, 292):
            with self.subTest(numero=numero):
                g, victimas, propia, sello, pago, antes = self.preparar(numero)
                reserva = colocar(g, 1, -2, Zone.MANO)
                jugar_desde_mano(g, sello)
                p = self.peaje(g)
                self.assertEqual(set(p.candidatos), {pago.uid, reserva.uid})
                self.assertTrue(all(c.zona.en_juego for c in victimas + [propia]))
                accion = Action.elegir_cartas([pago.uid])
                self.assertIn(accion, g.acciones_legales(1))
                g.aplicar(accion)
                self.assertIs(pago.zona, Zone.DESTIERRO)
                self.assertIs(reserva.zona, Zone.MANO)
                self.assertTrue(all(c.zona is Zone.CEMENTERIO
                                    for c in victimas + [propia]))
                self.assertEqual([True], [e.datos["pagado"] for e in
                                          eventos(g, "fision_peaje_resuelto")])
                self.assertEqual(tuple(g.state.jugadores[0].castillo), antes)
                self.assertEqual(len(g.state.jugadores[1].castillo), 12)
                self.assertFalse(g.elecciones)

    def test_c254_rechazar_omite_solo_cartas_protegidas_y_no_paga_otro_objetivo(self):
        g, victimas, propia, sello, pago, antes = self.preparar()
        jugar_desde_mano(g, sello)
        self.peaje(g)
        g.aplicar(Action.elegir_cartas([]))
        self.assertIs(pago.zona, Zone.MANO)
        self.assertTrue(all(c.zona.en_juego for c in victimas))
        self.assertIs(propia.zona, Zone.CEMENTERIO)
        self.assertEqual([False], [e.datos["pagado"] for e in
                                   eventos(g, "fision_peaje_resuelto")])
        self.assertEqual(tuple(g.state.jugadores[0].castillo), antes)
        # Nuevo efecto, aunque provenga de otro ejemplar del mismo Talismán.
        otro = colocar(g, 1, 61, Zone.MANO)
        jugar_desde_mano(g, otro)
        self.assertEqual(self.peaje(g).candidatos, (pago.uid,))
        g.aplicar(Action.elegir_cartas([pago.uid]))
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in victimas))
        self.assertEqual([False, True], [e.datos["pagado"] for e in
                                         eventos(g, "fision_peaje_resuelto")])

    def test_c254_espada_divina_elige_objetivo_y_luego_cobra(self):
        g, victimas, propia, _sello, pago, antes = self.preparar()
        g.state.turno_de = g.state.activo = 1
        espada = colocar(g, 1, 287, Zone.MANO)
        # La caja de texto de la carta es real; sólo se monta su portador.
        for _ in range(4):
            g.state.oro_de_prueba(1)
        jugar = Action.jugar(espada.uid, propia.uid)
        self.assertIn(jugar, g.acciones_legales(1))
        g.aplicar(jugar)
        self.assertIn(Action.elegir_opcion("carta"), g.acciones_legales(1))
        g.aplicar(Action.elegir_opcion("carta"))
        destruir = Action.elegir_cartas([victimas[0].uid])
        self.assertIn(destruir, g.acciones_legales(1))
        g.aplicar(destruir)
        self.peaje(g)
        self.assertTrue(victimas[0].zona.en_juego)
        g.aplicar(Action.elegir_cartas([pago.uid]))
        self.assertIs(victimas[0].zona, Zone.CEMENTERIO)
        self.assertTrue(victimas[1].zona.en_juego)
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertEqual(tuple(g.state.jugadores[0].castillo), antes)
        self.assertFalse(g.elecciones)

    def test_c254_masivos_sin_objetivo_tambien_ofrecen_el_peaje(self):
        """#101 (Fuerza) y #231 (Subir) no pasan por los lotes de salida."""
        for paga in (True, False):
            with self.subTest(paga=paga):
                g, victimas, propia, _sello, pago, _antes = self.preparar()
                juicio = colocar(g, 1, 101, Zone.CEMENTERIO)
                f0 = [g.fuerza_efectiva(c) for c in [*victimas, propia]]
                g.state.turno_de = g.state.activo = 1
                g.state.inactivo = 0
                g.aplicar(next(a for a in g.acciones_legales(1)
                               if a.tipo is ActionType.ACTIVAR_HABILIDAD
                               and a.uid == juicio.uid))
                self.peaje(g)
                g.aplicar(Action.elegir_cartas([pago.uid] if paga else []))
                delta = [a - g.fuerza_efectiva(c)
                         for a, c in zip(f0, [*victimas, propia])]
                self.assertEqual(delta, [int(paga), int(paga), 1])
                self.assertFalse(g.elecciones)
                self.assertIs(pago.zona, Zone.DESTIERRO if paga else Zone.MANO)

    def test_c254_subir_al_resolver_cobra_antes_de_elegir(self):
        g, victimas, propia, _sello, pago, _antes = self.preparar()
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        # Los Oros de prueba no tienen definición que filtrar.
        g.state.jugadores[0].oro_pagado.clear()
        espada = colocar(g, 1, 231, Zone.MANO)
        g.state.oro_de_prueba(1)
        g.aplicar(Action.jugar(espada.uid, propia.uid))
        for _ in range(6):
            if g.elecciones and g.elecciones[0].clave.startswith("fision"):
                break
            opciones = g.acciones_legales()
            g.aplicar(next((a for a in opciones
                            if a.tipo in (ActionType.ELEGIR_OPCION,
                                          ActionType.PASAR_PRIORIDAD)),
                           opciones[0]))
        self.peaje(g)
        g.aplicar(Action.elegir_cartas([pago.uid]))
        g.aplicar(Action.elegir_cartas([victimas[0].uid]))
        self.assertIs(victimas[0].zona, Zone.MANO)

    def test_c254_fin_del_turno_oponente_caduca_ambas_clausulas(self):
        g, victimas, _propia, sello, pago, _antes = self.preparar()
        # Consumir los dos fines de turno reales y elegir Robar en el diferido.
        for _ in range(100):
            g.auto_avanzar()
            if g.state.turno == 3 and g.state.turno_de == 0:
                break
            acciones = g.acciones_legales()
            if not acciones:
                continue
            robar = Action.elegir_opcion("robar")
            if robar in acciones:
                g.aplicar(robar)
            else:
                paso = next((a for a in acciones if a.tipo in (
                    ActionType.PASAR_PRIORIDAD, ActionType.NO_RESPONDER,
                    ActionType.OMITIR_BATALLA, ActionType.CERRAR_VENTANA_ORO,
                    ActionType.CERRAR_VENTANA_FASE,
                    ActionType.CERRAR_FASE_FINAL)), acciones[0])
                g.aplicar(paso)
        self.assertEqual((g.state.turno_de, g.state.turno), (0, 3))
        self.assertFalse(g.jugador_protegido(0))
        jugar_desde_mano(g, sello)
        self.assertFalse(g.elecciones)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in victimas))
        self.assertIs(pago.zona, Zone.MANO)
        self.assertFalse(eventos(g, "fision_peaje_resuelto"))

    def test_c254_sin_mano_no_hay_eleccion_y_prevalece_proteccion(self):
        g, victimas, propia, sello, _pago, antes = self.preparar(paga=False)
        jugar_desde_mano(g, sello)
        self.assertFalse(g.elecciones)
        self.assertTrue(all(c.zona.en_juego for c in victimas))
        self.assertIs(propia.zona, Zone.CEMENTERIO)
        self.assertFalse(eventos(g, "fision_peaje_resuelto"))
        self.assertEqual(tuple(g.state.jugadores[0].castillo), antes)
        self.assertEqual(len(g.state.jugadores[1].castillo), 12)


    def _aliado_impreso(self, g, jugador, coste):
        # Con el objetivo obligatorio de Paso A sólo cuentan cartas reales.
        definiciones = [d for d in g.db.by_type(CardType.ALIADO)
                        if d.coste_oro == coste
                        and not (g.habilidades.get(d.id) or {}).get("coste_propio")]
        self.assertTrue(definiciones, f"sin Aliados reales de coste {coste}")
        return colocar(g, jugador, definiciones[0].numero, Zone.LINEA_DEFENSA)

    def llegar_al_diferido(self, g):
        self._aliado_impreso(g, 0, 1)
        self._aliado_impreso(g, 1, 2)
        for _ in range(100):
            g.auto_avanzar()
            if (g.elecciones and
                    g.elecciones[0].clave.endswith(":fision_nuclear_barajar_o_robar")):
                self.assertEqual((g.state.turno_de, g.state.turno), (1, 2))
                self.assertEqual(g.elecciones[0].jugador, 0)
                return
            acciones = g.acciones_legales()
            self.assertTrue(acciones, "se frenó antes del diferido")
            pausa = next((a for a in acciones if a.tipo in (
                ActionType.PASAR_PRIORIDAD, ActionType.NO_RESPONDER,
                ActionType.OMITIR_BATALLA, ActionType.CERRAR_VENTANA_ORO,
                ActionType.CERRAR_VENTANA_FASE, ActionType.CERRAR_FASE_FINAL)),
                acciones[0])
            g.aplicar(pausa)
        self.fail("no se abrió el menú diferido de Fisión Nuclear")

    def test_c254_y_c292_el_modo_barajar_no_permite_elegir_cero(self):
        # Las impresiones son reales; se aíslan el tablero y los costes del
        # resto del duelo para comprobar el selector, no un dictamen sin carta.
        for numero in (254, 292):
            with self.subTest(numero=numero):
                g, _victimas, _propia, _sello, _pago, _antes = self.preparar(numero)
                self.llegar_al_diferido(g)
                # Aísla los candidatos presentes al resolverse el menú.
                victimas = [self._aliado_impreso(g, 0, n) for n in (1, 2)]
                propia = self._aliado_impreso(g, 1, 1)
                limite = self._aliado_impreso(g, 1, 3)
                accion = Action.elegir_opcion("barajar")
                self.assertIn(accion, g.acciones_legales(0))
                g.aplicar(accion)
                self.assertNotIn(Action.elegir_cartas([]), g.acciones_legales(0))
                for c in (*victimas, propia):
                    self.assertIn(Action.elegir_cartas([c.uid]), g.acciones_legales(0))
                self.assertNotIn(Action.elegir_cartas([victimas[0].uid, propia.uid]),
                                 g.acciones_legales(0))
                self.assertNotIn(Action.elegir_cartas([limite.uid]), g.acciones_legales(0))
                g.aplicar(Action.elegir_cartas([propia.uid]))
                # La declaracion de objetivo abre la respuesta reglamentaria
                # cuando el arnes tiene una carta capaz de responder al efecto.
                while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
                    g.aplicar(Action.no_responder())
                self.assertIs(propia.zona, Zone.CASTILLO, (
                    g.state.nombre_de(propia),
                    [(e.clave, e.tipo.value) for e in g.elecciones],
                    [e.to_dict() for e in g.state.log.events[-12:]],
                ))
                self.assertTrue(all(c.zona.en_juego for c in victimas))
                self.assertFalse(g.elecciones)

    def test_c254_modo_robar_sigue_disponible_y_no_baraja(self):
        g, victimas, propia, _sello, _pago, _antes = self.preparar(254)
        self.llegar_al_diferido(g)
        previo = len(g.state.jugadores[0].mano)
        zonas = [c.zona for c in (*victimas, propia)]
        opcion = Action.elegir_opcion("robar")
        self.assertIn(opcion, g.acciones_legales(0))
        g.aplicar(opcion)
        self.assertEqual(len(g.state.jugadores[0].mano), previo + 2)
        self.assertEqual([c.zona for c in (*victimas, propia)], zonas)


if __name__ == "__main__":
    unittest.main()
