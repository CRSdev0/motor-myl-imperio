"""Regresiones contractuales LAB Lote 02; escritas sin ejecutar.
Invocación: launcher del Job, pasando este archivo como script y un tag único.
Los tests no modifican repos ni utilizan un duelo existente.
"""
import unittest


def _suite():
    from myl.agentes.contrato import SesionAgente
    from myl.engine import ActionType as A, CardType, TP, Zone as Z
    from myl.engine.vista_jugador import proyectar_asiento
    from tests.test_contrato_agentes import llamada, instantanea
    from tests.plantilla_libertadores import (
        colocar_libertadores as poner, neutralizar_libertadores as neutralizar,
        partida_libertadores, relleno_libertadores,
    )
    from tools.laboratorio_ia_doble import vista_para_actor

    def partida():
        g = partida_libertadores(202)
        g.state.turno = 2
        g.modo_ventana_respuesta = "siempre"
        for j in (0, 1):
            relleno_libertadores(g, j, Z.CASTILLO, 8,
                                excluir=(2001, 2035, 2095, 2210))
        poner(g, 1, 2001, Z.MANO)
        poner(g, 1, 2210, Z.MANO)
        return g

    def inerte(g, j, n, z):
        o = poner(g, j, n, z)
        neutralizar(g, g.db.get(o.def_id))
        return o

    def arpon():
        g = partida()
        ar = poner(g, 0, 2210, Z.RESERVA_ORO)
        p1 = inerte(g, 0, 2001, Z.LINEA_DEFENSA)
        p2 = inerte(g, 0, 2001, Z.LINEA_DEFENSA)
        rival = inerte(g, 1, 2001, Z.LINEA_DEFENSA)
        return g, ar, p1, p2, rival

    def chinivilu(oros=2):
        g = partida()
        ch = poner(g, 0, 2095, Z.LINEA_DEFENSA)
        monedas = tuple(inerte(g, 0, 2035, Z.RESERVA_ORO) for _ in range(oros))
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        return g, ch, monedas

    def ofertas(g, c):
        return [a for a in g.acciones_legales(0)
                if a.tipo is A.ACTIVAR_HABILIDAD and a.uid == c.uid]

    def abrir(g):
        s = SesionAgente(g, 0, sombra=False, laboratorio_doble=True)
        return s, s.observar()

    def mesa_refs(g, j=0):
        return proyectar_asiento(g, j).por_uid

    class ActivacionesLAB(unittest.TestCase):
        def activar(self, s, o, ficha):
            self.assertEqual(llamada(s, "elegir", o, id=ficha["id"])["tipo"], "aplicada")

        def pasar_paso_d(self, g):
            respuestas = 0
            while g.elecciones:
                self.assertLess(respuestas, 12)
                self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
                a = next(a for a in g.acciones_legales() if a.tipo is A.NO_RESPONDER)
                g.aplicar(a)
                respuestas += 1

        def fichas(self, g, o, c):
            ref = mesa_refs(g)[c.uid]
            return [f for f in o["opciones"]
                    if f["tipo"] == "activar_habilidad" and f.get("carta") == ref]

        def revisar_ficha_publica(self, f):
            self.assertIn("id", f)
            self.assertIsInstance(f.get("carta"), str)
            self.assertTrue(set(f).isdisjoint(
                {"uid", "uids", "objetivo", "indice", "eleccion", "clave",
                 "meta", "seleccion_oro_virtual", "action_key"}))

        def test_arpon_motor_oraculo_elige_segundo_portador_no_rival(self):
            g, ar, p1, p2, rival = arpon()
            self.assertEqual(len(ofertas(g, ar)), 1)
            g.aplicar(ofertas(g, ar)[0])
            legal = [a for a in g.acciones_legales(0) if a.tipo is A.ELEGIR_CARTAS]
            self.assertEqual({a.uids for a in legal}, {(p1.uid,), (p2.uid,)})
            self.assertNotIn((rival.uid,), {a.uids for a in legal})
            g.aplicar(next(a for a in legal if a.uids == (p2.uid,)))
            self.pasar_paso_d(g)
            self.assertIs(g.state.tipo_efectivo(ar), CardType.ARMA)
            self.assertIn(ar.uid, p2.armas)
            self.assertNotIn(ar.uid, p1.armas)

        def test_arpon_token_y_seleccion_posterior_dos_portadores(self):
            g, ar, p1, p2, rival = arpon()
            self.assertEqual(len(ofertas(g, ar)), 1)
            s, o = abrir(g)
            fichas = self.fichas(g, o, ar)
            self.assertEqual([f.get("modo") for f in fichas], ["convertir_en_arma"])
            f = fichas[0]
            self.revisar_ficha_publica(f)
            self.assertFalse(f.get("pago_cartas", []))
            self.activar(s, o, f)
            self.assertIs(g.state.tipo_efectivo(ar), CardType.ORO)
            d = s.observar()
            refs = mesa_refs(g)
            espera = {(refs[p1.uid],), (refs[p2.uid],)}
            assert_no_rival = (refs[rival.uid],)
            puestas = [q for q in d["opciones"] if q["tipo"] == "elegir_cartas"]
            self.assertEqual({tuple(q["cartas"]) for q in puestas}, espera)
            self.assertNotIn(assert_no_rival, {tuple(q["cartas"]) for q in puestas})
            antes = instantanea(g)
            respuesta = llamada(s, "elegir", o, id=f["id"])
            self.assertEqual(respuesta["tipo"], "rechazada")
            self.assertEqual(antes, instantanea(g))
            q = next(q for q in puestas if q["cartas"] == [refs[p2.uid]])
            self.activar(s, d, q)
            self.pasar_paso_d(g)
            self.assertIs(ar.zona, Z.LINEA_APOYO)
            self.assertIn(ar.uid, p2.armas)
            self.assertNotIn(ar.uid, p1.armas)

        def test_arpon_no_se_ofrece_sin_aliado_propio(self):
            g = partida()
            ar = poner(g, 0, 2210, Z.RESERVA_ORO)
            inerte(g, 1, 2001, Z.LINEA_DEFENSA)
            self.assertEqual(ofertas(g, ar), [])
            _, o = abrir(g)
            self.assertFalse(self.fichas(g, o, ar))

        def test_chinivilu_motor_oraculo_aplica_ambas_ramas(self):
            # Oráculo del programa; equivalente a los tests nativos del lote 35,
            # pero en Guerra y con la ventana real del LAB.
            for modo, destino in (("pagar", Z.ORO_PAGADO), ("destruir", Z.CEMENTERIO)):
                with self.subTest(modo=modo):
                    g, ch, (oro,) = chinivilu(1)
                    declaradas = g._activadas_de(ch)
                    acciones = [a for a in ofertas(g, ch)
                                if declaradas[0 if a.objetivo is None else a.objetivo]
                                   .get("opcion") == modo]
                    self.assertEqual(len(acciones), 1)
                    g.aplicar(acciones[0])
                    self.pasar_paso_d(g)
                    self.assertIs(oro.zona, destino)
                    self.assertEqual(len(g.state.jugadores[0].mano), 2)

        def test_chinivilu_modos_pagos_y_pasar_en_guerra(self):
            g, ch, (oro_1, oro_2) = chinivilu()
            activaciones = ofertas(g, ch)
            self.assertEqual(sum(not a.uids for a in activaciones), 1)
            self.assertEqual({a.uids for a in activaciones if a.uids},
                             {(oro_1.uid,), (oro_2.uid,)})
            self.assertTrue(any(a.tipo is A.PASAR_PRIORIDAD for a in g.acciones_legales()))
            s, o = abrir(g)
            fichas = self.fichas(g, o, ch)
            refs = mesa_refs(g)
            self.assertEqual({(q.get("modo"), tuple(q.get("pago_cartas", [])))
                              for q in fichas},
                             {("pagar_oro", ()), ("destruir_oro", (refs[oro_1.uid],)),
                              ("destruir_oro", (refs[oro_2.uid],))})
            self.assertEqual(len(fichas), 3)
            for f in fichas:
                self.revisar_ficha_publica(f)
            self.assertIn("pasar_prioridad", {f["tipo"] for f in o["opciones"]})
            self.assertIn("pasar_prioridad", {f["tipo"] for f in
                vista_para_actor(o, 10, "otra")["opciones"]})
            destruccion = next(f for f in fichas
                               if f.get("pago_cartas") == [refs[oro_2.uid]])
            self.activar(s, o, destruccion)
            self.pasar_paso_d(g)
            self.assertIs(oro_1.zona, Z.RESERVA_ORO)
            self.assertIs(oro_2.zona, Z.CEMENTERIO)
            self.assertEqual(len(g.state.jugadores[0].mano), 2)

        def test_chinivilu_un_oro_se_distinguen_modos_sin_inventar_pago_cartas(self):
            for modo_elegido, destino in (("pagar_oro", Z.ORO_PAGADO),
                                         ("destruir_oro", Z.CEMENTERIO)):
                with self.subTest(modo=modo_elegido):
                    g, ch, (oro,) = chinivilu(1)
                    self.assertEqual(len(ofertas(g, ch)), 2)
                    self.assertTrue(all(not a.uids for a in ofertas(g, ch)))
                    s, o = abrir(g)
                    fichas = self.fichas(g, o, ch)
                    self.assertEqual({f["modo"] for f in fichas},
                                     {"pagar_oro", "destruir_oro"})
                    self.assertTrue(all(not f.get("pago_cartas", []) for f in fichas))
                    self.activar(s, o, next(f for f in fichas if f["modo"] == modo_elegido))
                    self.pasar_paso_d(g)
                    self.assertIs(oro.zona, destino)
                    self.assertEqual(len(g.state.jugadores[0].mano), 2)

        def test_chinivilu_sin_oro_conserva_pasar_sin_inventar_modos(self):
            g, ch, _ = chinivilu(0)
            self.assertFalse(ofertas(g, ch))
            s, o = abrir(g)
            self.assertFalse(self.fichas(g, o, ch))
            self.assertIn("pasar_prioridad", {f["tipo"] for f in o["opciones"]})

        def test_permutacion_privada_rival_no_cambia_menu_ni_mesa_visible(self):
            def sin_tokens(p):
                return {**p, "opciones": [
                    {k: v for k, v in f.items() if k != "id"} for f in p["opciones"]]}
            for construir, ids in ((arpon, {2210}), (chinivilu, {2095})):
                with self.subTest(impresiones=ids):
                    g, c, *_ = construir()
                    _, antes = abrir(g)
                    self.assertTrue(self.fichas(g, antes, c))
                    v1 = vista_para_actor(antes, 9, "otra")
                    rival = g.state.jugadores[1]
                    self.assertFalse(g.mano_publica_de(1))
                    mazo, mano = rival.castillo, rival.mano
                    # También intercambia identidades reales entre zonas invisibles,
                    # conservando los conteos, no solo el orden de un mismo conjunto.
                    mazo.reverse()
                    mano.reverse()
                    mazo[0], mano[0] = mano[0], mazo[0]
                    mazo[0].zona, mano[0].zona = Z.CASTILLO, Z.MANO
                    _, despues = abrir(g)
                    v2 = vista_para_actor(despues, 9, "otra")
                    for v in (v1, v2):
                        self.assertNotIn("mano", v["jugadores_visibles"][1])
                        self.assertNotIn("castillo", v["jugadores_visibles"][1])
                    self.assertEqual(sin_tokens(v1), sin_tokens(v2))

    return unittest.defaultTestLoader.loadTestsFromTestCase(ActivacionesLAB)


def load_tests(loader, tests, pattern):
    return _suite()


def main():
    from job_pruebas import O, T, check, json_out
    comprobacion = check()
    with (O/(T+".log")).open("x",encoding="utf8") as salida:
        res = unittest.TextTestRunner(stream=salida, verbosity=2).run(_suite())
    json_out(O / (T + ".json"), dict(job=comprobacion, ejecutadas=res.testsRun,
             fallos=[str(t) for t, _ in res.failures],
             errores=[str(t) for t, _ in res.errors], pasa=res.wasSuccessful()))
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

