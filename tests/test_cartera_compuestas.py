"""Regresiones cruzadas para los costes y las opciones de cartas compuestas."""
from __future__ import annotations

import unittest

from myl.engine import Action, Game, TP, Zone
from myl.engine.game import GameError
from myl.bot.deckbuilder import construir_mazo
from tools.simular_torneo_mixto import _cargar_bases
from plantilla_cartas import colocar
from plantilla_libertadores import colocar_libertadores
from plantilla_onyria import colocar_onyria
from plantilla_dracula import colocar_dracula, responder_dracula


def escena(turno=0):
    db, _, _ = _cargar_bases()
    g = Game([construir_mazo(db, seed=z) for z in (81, 82)], db, seed=932107)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for j, p in enumerate(g.state.jugadores):
        for z in Zone:
            p.zona(z).clear()
        p.oro_puesto_este_turno = p.ha_hecho_accion_en_vigilia = False
        for _ in range(14):
            colocar_libertadores(g, j, 2018, Zone.CASTILLO)
    g.state.log.clear()
    g.state.turno = 4
    g.state.turno_de = g.state.activo = g.state.prioridad = turno
    g.state.inactivo = 1-turno
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


class CarteraCompuestas(unittest.TestCase):
    def activa_pan(self, modo):
        g = escena()
        if modo != "sin_hain":
            h = colocar_libertadores(g, 1, 2209, Zone.CEMENTERIO)
            if modo == "hain_sale":
                g.state.mover(h, Zone.DESTIERRO, razon="fixture")
        p = colocar_dracula(g, 0, 1212, Zone.RESERVA_ORO)
        t = colocar_dracula(g, 0, 1017, Zone.CASTILLO)
        g.state.oro_de_prueba(0)
        return g, p, t

    def test_pan_no_puede_cobrar_si_hain_bloquea_la_busqueda(self):
        g, p, t = self.activa_pan("hain")
        activar = Action.habilidad(p.uid)
        self.assertNotIn(activar, g.acciones_legales())
        with self.assertRaises(GameError):
            g.aplicar(activar)
        self.assertIs(p.zona, Zone.RESERVA_ORO)
        self.assertIs(t.zona, Zone.CASTILLO)

    def test_pan_paga_y_busca_sin_hain_o_cuando_este_ya_salio(self):
        for modo in ("sin_hain", "hain_sale"):
            with self.subTest(modo=modo):
                g, p, t = self.activa_pan(modo)
                activar = Action.habilidad(p.uid)
                self.assertIn(activar, g.acciones_legales())
                g.aplicar(activar)
                responder_dracula(g, elegir=(t.uid,))
                self.assertIs(p.zona, Zone.ORO_PAGADO)
                self.assertIs(t.zona, Zone.LINEA_APOYO)

    def test_escarapela_roba_con_hain_y_no_ofrece_buscar(self):
        for numero in (2014, 2180):
            for bloqueada in (True, False):
                with self.subTest(numero=numero, bloqueada=bloqueada):
                    g = escena()
                    if bloqueada:
                        colocar_libertadores(g, 1, 2209, Zone.CEMENTERIO)
                    oro = colocar_libertadores(g, 0, numero, Zone.MANO)
                    g.state.tp = TP.PONER_ORO
                    g.state.ventana_oro_abierta = True
                    g.aplicar(Action.oro(oro.uid))
                    self.assertEqual(Action.elegir_opcion("buscar") in g.acciones_legales(), not bloqueada)
                    if not bloqueada:
                        g.aplicar(Action.elegir_opcion("robar"))
                    # Con Buscar vetado, Robar es el único modo y se declara solo.
                    responder_dracula(g)
                    self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def carcosa(self, numero, estado):
        g = escena()
        if estado != "desprotegida":
            colocar(g, 1, 262, Zone.RESERVA_ORO)
        if estado.startswith("publica"):
            colocar_dracula(g, 0, 1007, Zone.LINEA_DEFENSA)
        presa = None if estado.endswith("vacia") else colocar_dracula(g, 1, 1230, Zone.MANO)
        rival = colocar_onyria(g, 1, 3002, Zone.LINEA_DEFENSA)
        c = colocar(g, 0, numero, Zone.MANO) if numero == 257 else colocar_libertadores(g, 0, numero, Zone.MANO)
        for _ in range(8):
            g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(c.uid))
        return g, presa, rival

    def test_carcosa_terminal_privada_cierra_mano_pero_no_su_robo(self):
        for numero, modo in ((257,"mirar_mano_y_desterrar_talisman"), (2245,"mano")):
            for estado in ("privada","publica_vacia"):
                with self.subTest(numero=numero, estado=estado):
                    g, presa, rival = self.carcosa(numero, estado)
                    self.assertNotIn(Action.elegir_opcion(modo), g.acciones_legales())
                    g.aplicar(Action.elegir_opcion("desterrar_no_oro"))
                    responder_dracula(g,elegir=(rival.uid,))
                    self.assertIs(rival.zona, Zone.DESTIERRO)
                    self.assertEqual(len(g.state.jugadores[0].mano), 1)
                    if presa is not None:
                        self.assertIs(presa.zona, Zone.MANO)
                        self.assertFalse(any(x.tipo == "mirar_carta" and x.datos.get("uid") == presa.uid
                                             for x in g.state.log.events))

    def test_carcosa_elige_talisman_en_mano_publica_o_mirando_legalmente(self):
        for numero, modo in ((257,"mirar_mano_y_desterrar_talisman"),(2245,"mano")):
            for estado in ("publica","desprotegida"):
                with self.subTest(numero=numero,estado=estado):
                    g, presa, rival = self.carcosa(numero, estado)
                    self.assertIn(Action.elegir_opcion(modo), g.acciones_legales())
                    g.aplicar(Action.elegir_opcion(modo))
                    responder_dracula(g,elegir=(presa.uid,))
                    self.assertIs(presa.zona, Zone.DESTIERRO)
                    self.assertEqual(len(g.state.jugadores[0].mano), 1)
                    if estado=="desprotegida":
                        self.assertTrue(any(x.tipo == "mirar_carta" and x.datos.get("uid")==presa.uid
                                            and x.datos.get("destinatarios")==[0] for x in g.state.log.events))


    def test_activacion_ajena_en_destierro_usa_la_mano_del_activador(self):
        for quiere_pagar in (False, True):
            with self.subTest(quiere_pagar=quiere_pagar):
                g = escena()

                ajena = colocar_dracula(g, 1, 1032, Zone.DESTIERRO)
                colocar_onyria(g, 1, 3002, Zone.MANO)
                t = colocar_dracula(g, 0, 1030, Zone.MANO)
                propia = colocar_onyria(g, 0, 3005, Zone.MANO) if quiere_pagar else None
                for _ in range(8):
                    g.state.oro_de_prueba(0)
                libro=colocar_dracula(g, 0, 1213, Zone.RESERVA_ORO)
                g.aplicar(Action.jugar(t.uid))
                self.assertIs(libro.zona, Zone.RESERVA_ORO)
                responder_dracula(g)
                legales = [a for a in g.acciones_legales() if a.uid == ajena.uid and a.objetivo == 1]
                self.assertEqual(bool(legales), quiere_pagar)
                if quiere_pagar:
                    g.aplicar(legales[0])
                    responder_dracula(g)
                    pagos = [e.datos.get("cartas") for e in g.state.log.events if e.tipo=="peaje_fuera_de_zona"]
                    self.assertEqual(pagos, [[propia.uid]])
                else:
                    with self.assertRaises(GameError):
                        g.aplicar(Action.habilidad(ajena.uid, objetivo=1))
                    self.assertEqual(len(g.state.jugadores[1].mano), 1)
                    self.assertFalse(any(e.tipo=="peaje_fuera_de_zona" for e in g.state.log.events))

    def test_tamales_no_impide_entrar_pero_veta_disparada_si_hay_otra_copia(self):
        for modo in ("sin_tamales", "dos_copias", "copia_fuera"):
            with self.subTest(modo=modo):
                g=escena(1)
                g.state.tp=TP.PONER_ORO
                g.state.ventana_oro_abierta=True
                if modo!="sin_tamales":
                    colocar_dracula(g,0,1229,Zone.RESERVA_ORO)
                viejo=colocar_onyria(g,1,3315,Zone.RESERVA_ORO)
                nuevo=colocar(g,1,236,Zone.MANO)
                h=colocar_libertadores(g,1,2014,Zone.CASTILLO)
                if modo=="copia_fuera":
                    g.state.mover(viejo,Zone.CEMENTERIO,razon="fixture")
                g.aplicar(Action.oro(nuevo.uid))
                responder_dracula(g,elegir=(h.uid,),opcion="castillo_propio")
                self.assertIs(nuevo.zona,Zone.RESERVA_ORO)
                self.assertEqual(h.zona is Zone.MANO,modo!="dos_copias")

    def test_arca_no_cobra_sin_busqueda_legal_y_conserva_robo(self):
        for numero in (22,44):
            for modo in ("con_hain","sin_oro","habilitado"):
                with self.subTest(numero=numero,modo=modo):
                    g=escena()
                    if modo=="con_hain":
                        colocar_libertadores(g,1,2209,Zone.CEMENTERIO)
                    for _ in range(1 if modo=="sin_oro" else 2):
                        g.state.oro_de_prueba(0)
                    a=colocar(g,0,numero,Zone.MANO)
                    oro=colocar_libertadores(g,0,2014,Zone.CASTILLO)
                    g.aplicar(Action.jugar(a.uid))
                    if g.elecciones and g.elecciones[0].parametro=="declaracion_disparadores":
                        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
                    pago=Action.elegir_opcion("pagar_oro_y_buscar")
                    if g.elecciones:
                        self.assertEqual(pago in g.acciones_legales(),modo=="habilitado")
                    else:
                        self.assertNotEqual(modo,"habilitado")
                    responder_dracula(g,opcion="pagar_oro_y_buscar" if modo=="habilitado" else "robar_dos",elegir=(oro.uid,))
                    if modo=="habilitado":
                        self.assertIs(oro.zona,Zone.ORO_PAGADO)
                    else:
                        self.assertEqual(len(g.state.jugadores[0].mano),2)
                        self.assertIs(oro.zona,Zone.CASTILLO)
                        self.assertEqual(len(g.state.jugadores[0].reserva_oro), int(modo=="con_hain"))
