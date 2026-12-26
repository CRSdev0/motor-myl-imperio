"""FAQ Titanes pp. 3/5: regresiones por la API para Fisión y Terminal."""
import unittest
import test_meta_siete_reparaciones as U
from test_terminal_lider import ir_a_oro
from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine import continuas as C
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from plantilla_onyria import colocar_onyria as N


def mesa_fision(numero):
    g = U.setup(0)
    U.oro(0, 10)
    if numero is not None:
        fision = U.carta(V, 0, numero, Z.MANO)
        U.abrir(fision)
        U.sim(aceptar=False)
        assert fision.zona is Z.DESTIERRO
    ir_a_oro(g, 1)
    U.aplicar(Action(A.CERRAR_VENTANA_ORO))
    U.roll_until(lambda: g.state.turno_de == 1 and g.state.tp is TP.VIGILIA_LIBRE)
    U.oro(1, 10)
    assert g.jugador_protegido(0) == (numero is not None)
    return g


def resolver_jeremiel(numero):
    g = mesa_fision(numero)
    cuervo = U.carta(N, 0, 3028, Z.MANO)
    duque = U.carta(D, 0, 1152, Z.MANO)
    jeremiel = U.carta(D, 1, 1004, Z.MANO)
    U.abrir(jeremiel)
    U.sim(hasta=lambda: (g.elecciones and
                         g.elecciones[0].clave.startswith("poner_en_juego:")),
          aceptar=False)
    selector = bool(g.elecciones and
                    g.elecciones[0].clave.startswith("poner_en_juego:"))
    if selector:
        U.sim((cuervo.uid, duque.uid))
    return g, jeremiel, (cuervo, duque), selector


def resolver_chakram(numero, publica):
    g = mesa_fision(numero)
    if publica:
        U.carta(D, 1, 1007, Z.LINEA_DEFENSA)
    assert g.mano_publica_de(0) == publica
    carta = U.carta(N, 0, 3028, Z.MANO)
    r = U.carta(L, 1, 2019, Z.LINEA_DEFENSA)
    chakram = U.carta(L, 1, 2248, Z.MANO)
    U.aplicar(next(a for a in U.por(chakram.uid, A.JUGAR_CARTA)
                   if a.objetivo == r.uid))
    U.sim(aceptar=False)
    antes = len(g.state.jugadores[1].castillo)
    U.aplicar(U.por(chakram.uid, A.ACTIVAR_HABILIDAD)[0])
    U.sim(hasta=lambda: (g.elecciones and
                         g.elecciones[0].clave.startswith("prohibir_mano_rival:")),
          aceptar=False)
    elige = bool(g.elecciones and
                 g.elecciones[0].clave.startswith("prohibir_mano_rival:"))
    U.sim((carta.uid,))
    return (carta.zona, elige, g.jugada_prohibida_por_nombre(0, carta)[0],
            antes - len(g.state.jugadores[1].castillo))


def ronda_terminal(con_wayra=True, *, posterior=True):
    g = U.setup(0)
    t = U.carta(V, 0, 262, Z.MANO)
    cam = U.carta(L, 0, 2018, Z.MANO)
    w = U.carta(L, 1, 2097, Z.MANO)
    U.oro(1, 8)
    ir_a_oro(g, 0)
    U.aplicar(Action.oro(t.uid))
    U.sim(aceptar=False)
    U.aplicar(Action(A.CERRAR_VENTANA_ORO))
    U.abrir(cam)
    U.sim(aceptar=False)
    assert any(t.uid in e.get("oros", ())
               for e in U.events("coste_pagado", ids=(cam.uid,)))
    assert t.zona is Z.ORO_PAGADO
    ir_a_oro(g, 1)
    U.aplicar(Action(A.CERRAR_VENTANA_ORO))
    if con_wayra:
        U.abrir(w)
        U.sim(aceptar=False)
    assert C.silenciada(g, t) == con_wayra
    if posterior:
        ir_a_oro(g, 0)
        assert t.zona is Z.RESERVA_ORO
    return g,t,w


class FAQTitanesCorrecciones(unittest.TestCase):
    def _jeremiel_protegido(self, numero):
        g,j,mano,selector = resolver_jeremiel(numero)
        self.assertEqual(j.zona, Z.LINEA_DEFENSA)
        self.assertFalse(selector, "no puede exigir elegir de la Mano protegida")
        self.assertTrue(all(c.zona is Z.MANO and c.controller is None
                            for c in mano))
        self.assertFalse(U.events("convertir", ids=tuple(c.uid for c in mano)))
        self.assertTrue(g.jugador_protegido(0))

    def test_f254_jeremiel_no_toma_mano(self):
        self._jeremiel_protegido(254)

    def test_f292_jeremiel_no_toma_mano(self):
        self._jeremiel_protegido(292)

    def test_control_jeremiel_sin_fision_convierte_y_toma_control(self):
        g,j,mano,selector = resolver_jeremiel(None)
        self.assertTrue(selector)
        self.assertTrue(all(c.zona is Z.LINEA_APOYO and c.controller == 1 and c.owner == 0
                            for c in mano))

    def test_f254_chakram_mano_privada_sin_veto_con_robo(self):
        self.assertEqual(resolver_chakram(254, False), (Z.MANO, False, False, 1))

    def test_f254_chakram_mano_publica_sin_veto_con_robo(self):
        self.assertEqual(resolver_chakram(254, True), (Z.MANO, False, False, 1))

    def test_f292_chakram_mano_privada_sin_veto_con_robo(self):
        self.assertEqual(resolver_chakram(292, False), (Z.MANO, False, False, 1))

    def test_f292_chakram_mano_publica_sin_veto_con_robo(self):
        self.assertEqual(resolver_chakram(292, True), (Z.MANO, False, False, 1))

    def test_control_chakram_sin_fision_con_veto_y_robo(self):
        for publica in (False, True):
            with self.subTest(publica=publica):
                self.assertEqual(resolver_chakram(None, publica),
                                 (Z.MANO, True, True, 1))

    def test_terminal_agrupacion_real_no_reactiva_habilidad(self):
        g,t,w = ronda_terminal()
        self.assertTrue(w.zona.en_juego)
        self.assertTrue(C.silenciada(g,t))
        self.assertIsNone(C.limite_busquedas_turno(g,0))
        self.assertIsNone(g.prohibicion_mirar(1,0,"mano"))
        self.assertIsNone(g.prohibicion_mirar(1,0,"castillo"))

    def test_terminal_sin_continua_se_activa_al_agrupar(self):
        g,t,w = ronda_terminal(False)
        self.assertFalse(C.silenciada(g,t))
        self.assertEqual(C.limite_busquedas_turno(g,0),2)
        self.assertIsNotNone(g.prohibicion_mirar(1,0,"mano"))

    def test_terminal_entrada_inicial_se_antepone_a_wayra(self):
        g = U.setup(1)
        t = U.carta(V,0,262,Z.MANO)
        U.carta(L,1,2097,Z.LINEA_DEFENSA)
        ir_a_oro(g,0)
        U.aplicar(Action.oro(t.uid))
        self.assertIs(t.zona,Z.RESERVA_ORO)
        self.assertFalse(C.silenciada(g,t))
        self.assertEqual(C.limite_busquedas_turno(g,0),2)

    def test_terminal_silencio_heredado_acaba_si_sale_wayra(self):
        g,t,w = ronda_terminal()
        self.assertTrue(C.silenciada(g,t))
        # Aislamiento de la fuente; la agrupación previa sí usó acciones API.
        g.state.mover(w,Z.CEMENTERIO,razon="control_terminal_sale_fuente")
        self.assertFalse(C.silenciada(g,t))
        self.assertEqual(C.limite_busquedas_turno(g,0),2)
        # Ya no es la misma entrada de Wayra: no heredar el silencio previo.
        g.state.mover(w,Z.LINEA_DEFENSA,razon="control_terminal_reingresa_fuente")
        self.assertFalse(C.silenciada(g,t))
