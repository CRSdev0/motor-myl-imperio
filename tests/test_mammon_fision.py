"""Regresión Mammon/Fisión: solo caja de texto real y actos API públicos."""
from __future__ import annotations
import unittest

from myl.engine import Action, ActionType as A, TP, Zone as Z
from plantilla_cartas import colocar as V
from plantilla_libertadores import colocar_libertadores as L
from plantilla_onyria import colocar_onyria as N
from tests.plantilla_titanes import colocar_titanes as T
import test_meta_siete_reparaciones as U


class MammonFision(unittest.TestCase):
    def preparar(self, fision_num, *, agrega_no_protegida=False, tiene_pago=True):
        g = U.setup(0)
        victimas = [U.carta(T, 0, 4044, Z.LINEA_DEFENSA),
                    U.carta(L, 0, 2018, Z.LINEA_DEFENSA)]
        if fision_num:
            U.oro(0, 3)
            fision = U.carta(T if fision_num == 4269 else V, 0, fision_num, Z.MANO)
            U.abrir(fision)
            U.sim(aceptar=False)
            self.assertIs(fision.zona, Z.DESTIERRO)
            self.assertTrue(g.jugador_protegido(0))
        # Evita convertir el ataque ordinario en un requisito del montaje.
        U.aplicar(next(a for a in U.menu() if a.tipo is A.SALTAR_BATALLA))
        U.roll_until(lambda: g.state.turno_de == 1 and
                                 g.state.tp is TP.VIGILIA_LIBRE and not g.elecciones)
        self.assertTrue(all(c.zona is Z.LINEA_DEFENSA for c in victimas))
        for carta in tuple(g.state.jugadores[1].mano):
            g.state.mover(carta, Z.CASTILLO, razon="fixture_mano_exacta_antes_de_jugar")
        U.oro(1, 7)
        no_protegida = (U.carta(L, 0, 2018, Z.LINEA_DEFENSA)
                        if agrega_no_protegida else None)
        precio = U.carta(L, 1, 2019, Z.MANO) if tiene_pago else None
        return g, victimas, no_protegida, precio

    def jugar_mammon(self, g, numero, victimas, precio, ruta):
        mammon = U.carta(V, 1, numero, Z.MANO)
        desde = len(g.state.log.events)
        U.abrir(mammon)
        U.sim(hasta=lambda: bool(g.elecciones and
                                 g.elecciones[0].clave.startswith("fision_peaje:")))
        self.assertIs(mammon.zona, Z.LINEA_DEFENSA)
        pendientes = bool(g.elecciones and g.elecciones[0].clave.startswith("fision_peaje:"))
        if ruta in ("paga", "declina"):
            self.assertTrue(pendientes, "Ambas víctimas están protegidas: debe ofrecer un peaje")
            e = g.elecciones[0]
            self.assertEqual(e.candidatos, (precio.uid,))
            self.assertEqual(e.jugador, 1)
            self.assertTrue(e.privada)
            self.assertFalse(g.elecciones_para(0))
            self.assertTrue(all(c.zona.en_juego for c in victimas))
            U.aplicar(Action.elegir_cartas((precio.uid,) if ruta == "paga" else ()))
        else:
            self.assertFalse(pendientes, "No se abre elección si carece de carta para el peaje")
        U.sim(aceptar=False)
        actos = [e.to_dict() for e in g.state.log.events[desde:]
                 if e.tipo == "fision_peaje_resuelto"]
        esperados = [ruta == "paga"] if ruta in ("paga", "declina") else []
        self.assertEqual([e["pagado"] for e in actos], esperados)
        self.assertTrue(all(e["fuente"] == mammon.uid for e in actos))
        if precio:
            self.assertIs(precio.zona, Z.DESTIERRO if ruta == "paga" else Z.MANO)
        zonas = [c.zona for c in victimas]
        self.assertEqual(zonas, [Z.CEMENTERIO if ruta in ("paga", "sin_fision")
                                else Z.LINEA_DEFENSA] * 2)

    def test_dos_mammon_tres_fision_pagan_una_vez_ambas_crean_una_sola_oferta(self):
        for imp in (12, 69):
            for fision in (254, 292, 4269):
                with self.subTest(mammon=imp, fision=fision):
                    g, v, _sin_prot, precio = self.preparar(fision)
                    self.jugar_mammon(g, imp, v, precio, "paga")

    def test_declinar_no_destruye_protegidas_y_si_parte_no_protegida(self):
        for imp in (12, 69):
            for fision in (254, 292, 4269):
                with self.subTest(mammon=imp, fision=fision):
                    g, v, sin_prot, precio = self.preparar(fision, agrega_no_protegida=True)
                    self.jugar_mammon(g, imp, v, precio, "declina")
                    self.assertIs(sin_prot.zona, Z.CEMENTERIO)

    def test_sin_carta_pagable_solo_la_parte_no_protegida_sale(self):
        g, v, sin_prot, precio = self.preparar(
            4269, agrega_no_protegida=True, tiene_pago=False)
        self.jugar_mammon(g, 12, v, precio, "sin_mano")
        self.assertIs(sin_prot.zona, Z.CEMENTERIO)

    def test_sin_fision_legado_y_sin_peaje(self):
        g, v, _, precio = self.preparar(None, tiene_pago=False)
        self.jugar_mammon(g, 12, v, precio, "sin_fision")

    def test_control_de_destruccion_unitaria_sigue_pidiendo_un_peaje(self):
        g, v, _, precio = self.preparar(4269)
        atq = U.carta(L, 1, 2018, Z.LINEA_DEFENSA)
        t = U.carta(N, 1, 3111, Z.MANO)
        U.roll_until(lambda: g.state.tp is TP.DECLARAR_ATAQUE)
        U.aplicar(Action.atacar((atq.uid,)))
        U.sim(aceptar=False)
        U.roll_until(lambda: g.state.tp is TP.DECLARAR_BLOQUEO)
        U.aplicar(Action.bloquear([]))
        U.roll_until(lambda: g.state.tp is TP.GUERRA_TALISMANES and
                                 g.quien_decide() == 1 and not g.elecciones)
        desde = len(g.state.log.events)
        U.abrir(t)
        U.sim((v[0].uid,), hasta=lambda: bool(g.elecciones and
                            g.elecciones[0].clave.startswith("fision_peaje:")))
        self.assertTrue(g.elecciones and g.elecciones[0].clave.startswith("fision_peaje:"))
        self.assertEqual(g.elecciones[0].candidatos, (precio.uid,))
        U.aplicar(Action.elegir_cartas((precio.uid,)))
        U.sim(aceptar=False)
        self.assertIs(v[0].zona, Z.CEMENTERIO)
        self.assertIs(v[1].zona, Z.LINEA_DEFENSA)
        ev = [e.to_dict() for e in g.state.log.events[desde:] if e.tipo=="fision_peaje_resuelto"]
        self.assertEqual([(e["fuente"], e["pagado"]) for e in ev], [(t.uid, True)])


if __name__ == "__main__":
    unittest.main()
