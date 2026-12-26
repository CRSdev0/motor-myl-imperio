"""Lote 100 de la edicion Dracula: #1069 MONJES ORTODOXOS.

Clausulas:
1. «Cuando entra en juego, puedes utilizar la habilidad de un Totem de coste
   2 o menos como si estuviera entrando en juego o generar un Oro para jugar
   Totem por el turno.» Se modela con dos modos: `usar_etb` sobre un Totem
   PROPIO y EN JUEGO con ETB propio reutilizable (V1 conservadora, AMB-208), o
   un Oro `jugar_carta` restringido a Totems.
2. «Una vez por turno, hasta un Totem de tu Cementerio gana Exhumar y Roba dos
   cartas.» Activada con ranura `minimo: 0`: con 0 elegidos roba igual.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, eventos_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
MONJES = 1069
BAYOU = 1188          # Totem coste 1, ETB: roba 2
KARAKORUM = 1177      # Totem coste 1, sin ETB ni keywords
CASTILLO_DRACULA = 1033   # Totem coste 2, ETB con reparto y robo
KARNSTEIN = 1205      # Totem coste 2, observador `entrada` + ETB
CEMENTERIO_MALDITO = 1017  # Totem coste 2 con Exhumar impresa, sin ETB
ALIADO = 1152


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def entrar(g, numero, zona=Zone.LINEA_APOYO, jugador=0, *, controlador=None):
    inst = colocar_dracula(g, jugador, numero, zona, controlador=controlador)
    g.registrar_habilidades_de(inst)
    return inst


def fixture_activada(g, jugador, numero, zona, coste, pasos):
    """Talisman/Totem de prueba con una activada con coste de Oro."""
    d = def_de_dracula(numero)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:act", "texto": "prueba", "coste": coste,
        "programa": pasos,
    }]}
    inst = colocar_dracula(g, jugador, numero, zona)
    g.registrar_habilidades_de(inst)
    return inst


def montar(seed, totem=None):
    g = partida_dracula(seed)
    if totem is not None:
        entrar(g, totem)
    monjes = entrar(g, MONJES, Zone.MANO)
    relleno_dracula(g, P0, Zone.CASTILLO, 8)
    return g, monjes


def creditos(g, jugador=P0):
    return g.state.jugadores[jugador].creditos_oro_virtual


def aceptar_declaraciones(g):
    """Acepta las declaraciones de disparadores opcionales pendientes."""
    while (g.elecciones
           and g.elecciones[0].parametro == "declaracion_disparadores"):
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))


class MonjesOrtodoxos1069(PlantillaDracula):
    def test_c1069_entrada_del_catalogo(self):
        e = self.assert_entrada(MONJES, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertIs(etb["opcional"], True)
        usar, oro = etb["modos_declaracion"]
        self.assertEqual((usar["id"], oro["id"]), ("usar_totem", "oro_totem"))
        (ranura,) = usar["objetivos_declaracion"]
        self.assertEqual(ranura["zonas"], ["en_juego"])
        self.assertEqual(ranura["de"], "propio")
        self.assertEqual(ranura["filtro"], "totem_coste_2_o_menos_con_etb")
        self.assertEqual((ranura["n"], ranura["minimo"]), (1, 1))
        self.assertEqual(usar["pasos"], [
            {"v": "usar_etb", "params": {"carta": {"ref": "totem"}}}])
        (generar,) = oro["pasos"]
        self.assertEqual(generar["v"], "generar_oro")
        self.assertEqual(generar["params"]["restriccion"],
                         {"accion": "jugar_carta", "tipos": ["Tótems"]})
        (act,) = e["activadas"]
        self.assertIs(act["una_vez_por_turno"], True)
        (ranura_cem,) = act["objetivos_declaracion"]
        self.assertEqual(ranura_cem["zonas"], ["cementerio"])
        self.assertEqual(ranura_cem["de"], "propio")
        self.assertEqual((ranura_cem["n"], ranura_cem["minimo"]), (1, 0))
        self.assertEqual(act["programa"], [
            {"v": "conceder_keyword", "params": {
                "keyword": "exhumar",
                "carta": {"ref": "totem_cementerio"},
                "duracion": "turno"}},
            {"v": "robar", "params": {"n": 2}}])

    def test_c1069_etb_usa_el_etb_de_un_totem_sin_moverlo(self):
        g, monjes = montar(1069001, BAYOU)
        bayou = next(c for c in g.state.jugadores[P0].linea_apoyo
                     if c.def_id == def_de_dracula(BAYOU).id)
        mano0 = len(g.state.jugadores[P0].mano)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="usar_totem", elegir=[bayou.uid])
        self.assertIs(bayou.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 - 1 + 2)
        self.assertIn(bayou.uid, [ev.datos.get("carta")
                                  for ev in eventos_dracula(g, "etb_dispara")])

    def test_c1069_etb_de_totem_con_eleccion_propia(self):
        for usar_blanco in (False, True):
            with self.subTest(usar_blanco=usar_blanco):
                g, monjes = montar(1069002, CASTILLO_DRACULA)
                castillo = next(c for c in g.state.jugadores[P0].linea_apoyo
                                if c.def_id == def_de_dracula(CASTILLO_DRACULA).id)
                blanco = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
                mano0 = len(g.state.jugadores[P0].mano)
                jugar_dracula(g, monjes)
                aceptar_declaraciones(g)
                self.assertEqual(g.elecciones[0].tipo.value, "opcion")
                g.aplicar(Action.elegir_opcion("usar_totem"))
                # Las dos ranuras pertenecen al ETB prestado, no a Monjes.
                # Decidir en A antes de resolver, incluso si se elige cero.
                for suf in ("barajar", "desterrar"):
                    self.assertTrue(g.elecciones)
                    p = g.elecciones[0]
                    self.assertEqual(p.parametro, "objetivo")
                    self.assertEqual(p.clave, f"habilidad_objetivo:{P0}:etb:castillo_dracula_reparte_y_roba:castillo_1033_{suf}")
                    self.assertEqual(p.minimo, 0)
                    self.assertIs(castillo.zona, Zone.LINEA_APOYO)
                    self.assertIs(blanco.zona, Zone.LINEA_DEFENSA)
                    uids = (blanco.uid,) if usar_blanco and suf == "desterrar" else ()
                    a = Action.elegir_cartas(uids)
                    self.assertIn(a, g.acciones_legales())
                    g.aplicar(a)
                    if g.elecciones and g.elecciones[0] is p:
                        self.assertEqual(tuple(p.eleccion_uids), uids)
                        self.assertIn(a, g.acciones_legales())
                        g.aplicar(a)
                    self.assertTrue(not g.elecciones or g.elecciones[0] is not p)
                responder_dracula(g)
                self.assertEqual(g.elecciones, [])
                self.assertIs(castillo.zona, Zone.LINEA_APOYO)
                self.assertIs(blanco.zona, Zone.DESTIERRO if usar_blanco else Zone.LINEA_DEFENSA)
                self.assertEqual(len(g.state.jugadores[P0].mano), mano0 - 1 + 2)
                self.assertIn(castillo.uid, [x.datos.get("carta")
                                             for x in eventos_dracula(g, "etb_dispara")])

    def test_c1069_etb_no_dispara_los_observadores_entrada(self):
        g, monjes = montar(1069003, BAYOU)
        karn = entrar(g, KARNSTEIN)
        bayou = next(c for c in g.state.jugadores[P0].linea_apoyo
                     if c.def_id == def_de_dracula(BAYOU).id)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="usar_totem", elegir=[bayou.uid])
        disparadas = [ev.datos.get("carta")
                      for ev in eventos_dracula(g, "etb_dispara")]
        self.assertIn(bayou.uid, disparadas)
        self.assertNotIn(karn.uid, disparadas)
        self.assertIs(karn.zona, Zone.LINEA_APOYO)

    def test_c1069_etb_ya_usado_este_turno_no_se_duplica(self):
        g, monjes = montar(1069004, BAYOU)
        bayou = next(c for c in g.state.jugadores[P0].linea_apoyo
                     if c.def_id == def_de_dracula(BAYOU).id)
        g._registrar_y_disparar_etb(bayou)
        responder_dracula(g)
        mano_tras_etb = len(g.state.jugadores[P0].mano)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="usar_totem", elegir=[bayou.uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_tras_etb - 1)
        self.assertIs(bayou.zona, Zone.LINEA_APOYO)

    def test_c1069_sin_totem_con_etb_solo_se_ofrece_el_oro(self):
        g, monjes = montar(1069005, CEMENTERIO_MALDITO)
        jugar_dracula(g, monjes)
        aceptar_declaraciones(g)
        if g.elecciones:
            self.assertEqual(getattr(g.elecciones[0], "opciones", ()),
                             ("oro_totem",))
        responder_dracula(g)
        self.assertEqual(len(creditos(g)), 1)
        self.assertEqual(creditos(g)[0].restriccion.accion, "jugar_carta")

    def test_c1069_no_se_ofrece_un_totem_del_rival(self):
        g, monjes = montar(1069006)
        entrar(g, BAYOU, jugador=P1)
        jugar_dracula(g, monjes)
        aceptar_declaraciones(g)
        if g.elecciones:
            self.assertNotIn("usar_totem",
                             getattr(g.elecciones[0], "opciones", ()))
        responder_dracula(g)
        self.assertEqual(len(creditos(g)), 1)

    def test_c1069_no_se_ofrece_un_totem_silenciado(self):
        g, monjes = montar(1069007, BAYOU)
        bayou = next(c for c in g.state.jugadores[P0].linea_apoyo
                     if c.def_id == def_de_dracula(BAYOU).id)
        E.perder_habilidad(g, P1, carta=bayou.uid)
        jugar_dracula(g, monjes)
        aceptar_declaraciones(g)
        if g.elecciones:
            self.assertNotIn("usar_totem",
                             getattr(g.elecciones[0], "opciones", ()))
        responder_dracula(g)
        self.assertEqual(len(creditos(g)), 1)

    def test_c1069_el_oro_del_etb_paga_jugar_un_totem(self):
        g, monjes = montar(1069008, BAYOU)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="oro_totem")
        self.assertEqual(len(creditos(g)), 1)
        karak = colocar_dracula(g, P0, KARAKORUM, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(karak.uid))
        self.assertIs(karak.zona, Zone.LINEA_APOYO)
        self.assertEqual(creditos(g), [])

    def test_c1069_el_oro_del_etb_no_paga_la_activacion_de_un_totem(self):
        g, monjes = montar(1069009, BAYOU)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="oro_totem")
        karak = fixture_activada(
            g, P0, KARAKORUM, Zone.LINEA_APOYO,
            {"tipo": "oro", "n": 1},
            [{"v": "robar", "params": {"n": 1}}])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, karak), [])
        g.state.oro_de_prueba(P0)
        self.assertEqual(len(activaciones_dracula(g, karak)), 1)

    def test_c1069_el_oro_del_etb_no_paga_un_aliado(self):
        g, monjes = montar(1069010, BAYOU)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="oro_totem")
        pagable, _motivo = g.estado_pago_oro(
            P0, 1, "Aliados", accion_oro="jugar_carta")
        self.assertFalse(pagable)

    def test_c1069_el_oro_del_etb_es_uno_y_dura_el_turno(self):
        g, monjes = montar(1069011, BAYOU)
        jugar_dracula(g, monjes)
        responder_dracula(g, opcion="oro_totem")
        (credito,) = creditos(g)
        self.assertEqual(credito.cantidad, 1)
        self.assertEqual(credito.duracion, "fin_turno")
        self.assertEqual(credito.restriccion.accion, "jugar_carta")
        self.assertEqual(credito.restriccion.tipos, ("Tótems",))
        g.state.limpiar_oro_virtual()
        self.assertEqual(creditos(g), [])

    def test_c1069_el_etb_es_opcional_y_se_puede_declinar(self):
        g, monjes = montar(1069012, BAYOU)
        jugar_dracula(g, monjes)
        responder_dracula(g, aceptar=False)
        self.assertEqual(creditos(g), [])
        self.assertEqual(g.elecciones, [])

    def test_c1069_activada_exhumar_y_robar_dos(self):
        g = partida_dracula(1069013)
        monjes = entrar(g, MONJES, Zone.LINEA_DEFENSA)
        bayou = poner(g, P0, BAYOU, Zone.CEMENTERIO)
        karak = poner(g, P0, KARAKORUM, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        mano0 = len(g.state.jugadores[P0].mano)
        self.assertEqual(len(activaciones_dracula(g, monjes)), 1)
        activar_dracula(g, monjes, elegir=[karak.uid])
        self.assertTrue(C.keywords_con_auras(g, karak) & KW_EXHUMAR)
        self.assertFalse(C.keywords_con_auras(g, bayou) & KW_EXHUMAR)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        self.assertEqual(activaciones_dracula(g, monjes), [])

    def test_c1069_activada_con_cero_totems_roba_igual(self):
        g = partida_dracula(1069014)
        monjes = entrar(g, MONJES, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        mano0 = len(g.state.jugadores[P0].mano)
        activar_dracula(g, monjes)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        concedidas = [ev.datos.get("cartas")
                      for ev in eventos_dracula(g, "keyword_concedida")]
        self.assertTrue(all(not lista for lista in concedidas))

    def test_c1069_activada_solo_totems_propios_del_cementerio(self):
        g = partida_dracula(1069015)
        monjes = entrar(g, MONJES, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, BAYOU, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        mano0 = len(g.state.jugadores[P0].mano)
        activar_dracula(g, monjes)
        self.assertFalse(C.keywords_con_auras(g, rival) & KW_EXHUMAR)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)

    def test_c1069_activada_una_vez_por_turno(self):
        g = partida_dracula(1069016)
        monjes = entrar(g, MONJES, Zone.LINEA_DEFENSA)
        poner(g, P0, KARAKORUM, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        activar_dracula(g, monjes)
        self.assertEqual(activaciones_dracula(g, monjes), [])

    def test_c1069_activada_no_se_ofrece_en_el_turno_rival(self):
        g = partida_dracula(1069017)
        monjes = entrar(g, MONJES, Zone.LINEA_DEFENSA)
        poner(g, P0, KARAKORUM, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, monjes, P0), [])


if __name__ == "__main__":
    unittest.main()
