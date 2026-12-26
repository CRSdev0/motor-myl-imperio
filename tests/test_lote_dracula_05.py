"""Lote 4 de la edicion Dracula: respuestas, miradas y auras.

* #1166 MALOCCHIO — Talisman de respuesta que Anula un Talisman oponente y se
  Destierra.
* #1170 CAMINAR EL TABLON — Unica: mira la mano rival y Destierra una carta no
  Oro.
* #1172 NANNA — Unica: se Destierra para Anular un Talisman oponente.
* #1091 EL DRACUL — Furia; ETB opcional que muestra un Oro y un Aliado.
* #1156 CATHACH — ETB opcional que baraja dos del Cementerio; aura -1 a los
  Aliados oponentes mientras solo controles Dragones.
* #1163 GUARDIA GOZOSA — ETB que silencia y Destruye un Aliado oponente;
  activada que se Destruye para barajar una carta del Cementerio.
* #1077 DESTRUIR REFUGIO — Exhumar; al jugarlo se Destierra y destruye todos
  los Totems de coste 2 o menos tras quitarles la habilidad.
* #1097 MOROI — Furia; ETB opcional que busca y juega un Aliado de coste 2 sin
  pagar; tus Aliados ganan 1 y son Imbloqueables.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, eventos_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
DRAGON = 1158          # Drago Conjurador (Dragon, coste 3)
ORO = 1129
TALISMAN = 1164        # coste 1
TOTEM2 = 1211
TOTEM3 = 1126
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def respuesta_activa(g, fuente, jugador):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name in ("ACTIVAR_HABILIDAD", "JUGAR_CARTA")
            and a.uid == fuente.uid]


class Malocchio1166(PlantillaDracula):
    def test_c1166_entrada_del_catalogo(self):
        e = self.assert_entrada(1166, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["destino_final"], "destierro")
        self.assertEqual(res["respuesta"],
                         {"categoria": "anular", "filtro": "talisman"})
        self.assertEqual(res["objetivos_declaracion"][0]["clase"],
                         "jugada_en_curso")

    def test_c1166_anula_un_talisman_oponente_y_se_destierra(self):
        g = partida_dracula(116601)
        objetivo = colocar_dracula(g, P0, TALISMAN, Zone.MANO)
        mal = colocar_dracula(g, P1, 1166, Zone.MANO)
        g.state.oro_de_prueba(P1)
        jugar_dracula(g, objetivo)
        # El Talisman de P0 deja abierta la ventana de respuesta de P1.
        acc = respuesta_activa(g, mal, P1)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_dracula(g)
        self.assertEqual(len(eventos_dracula(g, "jugada_anulada")), 1)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertIs(mal.zona, Zone.DESTIERRO)


class CaminarElTablon1170(PlantillaDracula):
    def test_c1170_entrada_del_catalogo(self):
        e = self.assert_entrada(1170, completo_carta=True)
        pasos = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in pasos], ["mirar", "desterrar"])
        self.assertEqual(pasos[1]["params"]["zonas"], ["mano"])
        self.assertEqual(pasos[1]["params"]["filtro"], "no_oro")

    def test_c1170_mira_y_destierra_una_carta_no_oro_de_la_mano_rival(self):
        g = partida_dracula(117001)
        oro = poner(g, P1, ORO, Zone.MANO)
        victima = poner(g, P1, ALIADO, Zone.MANO)
        t = colocar_dracula(g, P0, 1170, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.MANO)


class Nanna1172(PlantillaDracula):
    def test_c1172_entrada_del_catalogo(self):
        e = self.assert_entrada(1172, completo_carta=True)
        (act,) = e["activadas"]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["respuesta"],
                         {"categoria": "anular", "filtro": "talisman"})

    def test_c1172_se_destierra_para_anular_un_talisman(self):
        g = partida_dracula(117201)
        objetivo = colocar_dracula(g, P0, TALISMAN, Zone.MANO)
        nanna = colocar_dracula(g, P1, 1172, Zone.LINEA_DEFENSA)
        jugar_dracula(g, objetivo)
        acc = respuesta_activa(g, nanna, P1)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_dracula(g)
        self.assertEqual(len(eventos_dracula(g, "jugada_anulada")), 1)
        self.assertIs(nanna.zona, Zone.DESTIERRO)


class ElDracul1091(PlantillaDracula):
    def test_c1091_entrada_del_catalogo(self):
        e = self.assert_entrada(1091, completo_carta=True)
        (etb,) = e["programa"]
        self.assertTrue(etb["opcional"])
        mostrar = etb["pasos"][0]["params"]
        self.assertEqual([r["filtro"] for r in mostrar["requisitos"]],
                         ["oro", "aliado"])
        self.assertTrue(mostrar["barajar_resto"])

    def test_c1091_etb_muestra_un_oro_y_un_aliado(self):
        g = partida_dracula(109101)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        con_castillo(g, P0, 3, excluir=(ORO, ALIADO))
        dracul = colocar_dracula(g, P0, 1091, Zone.MANO)
        jugar_dracula(g, dracul)
        responder_dracula(g)
        mano = uids(g.state.jugadores[P0].mano)
        self.assertIn(oro.uid, mano)
        self.assertIn(aliado.uid, mano)
        self.assertIs(dracul.zona, Zone.LINEA_DEFENSA)

    def test_c1091_etb_es_opcional(self):
        g = partida_dracula(109102)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        dracul = colocar_dracula(g, P0, 1091, Zone.MANO)
        jugar_dracula(g, dracul)
        responder_dracula(g, aceptar=False)
        self.assertIs(oro.zona, Zone.CASTILLO)


class Cathach1156(PlantillaDracula):
    def test_c1156_entrada_del_catalogo(self):
        e = self.assert_entrada(1156, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["objetivos_declaracion"], [{
            "clave": "cathach1156_cem", "clase": "carta",
            "zonas": ["cementerio"], "de": "propio", "n": 2,
            "minimo": 2, "movimiento_cementerio": "barajar"}])
        self.assertEqual(etb["pasos"], [{"v": "barajar", "params": {
            "carta": {"ref": "cathach1156_cem"}}}])
        # No se puede aprobar una estructura equivalente sin comprobar el
        # momento de declaración y el movimiento real. Ambas sillas.
        for j in (P0, P1):
            for n in (0, 1, 3):
                with self.subTest(asiento=j, candidatas=n):
                    g = partida_dracula(115610 + 10*j + n)
                    g.modo_ventana_respuesta = "siempre"
                    con_castillo(g, j, 4)
                    con_castillo(g, 1-j, 4)
                    cem = relleno_dracula(
                        g, j, Zone.CEMENTERIO, n, excluir=(1156,))
                    rival = relleno_dracula(
                        g, 1-j, Zone.CEMENTERIO, 2, excluir=(1156,))
                    cat = colocar_dracula(g, j, 1156, Zone.MANO)
                    wanted = set(uids(cem[:2]))
                    jugar_dracula(g, cat)
                    abierto = False
                    selector = False
                    for _ in range(80):
                        if not g.elecciones:
                            break
                        p = g.elecciones[0]
                        if p.tipo.value == "respuesta":
                            m = g.en_curso[-1] if g.en_curso else None
                            if (getattr(m, "clave", None) == "etb:cathach_barajar_dos"
                                    and getattr(m, "fuente", None) == cat.uid):
                                self.assertEqual(m.controlador, j)
                                self.assertEqual(
                                    {x["uid"] for x in m.objetivos}, wanted)
                                self.assertTrue(all(c.zona is Zone.CEMENTERIO
                                                    for c in cem + rival))
                                self.assertGreater(n, 0)
                                abierto = True
                            g.aplicar(Action.no_responder())
                        elif p.parametro in ("declaracion_disparadores",
                                             "declaracion_salida"):
                            g.aplicar(Action.elegir_cartas(tuple(p.candidatos)))
                        elif p.tipo.value == "cartas":
                            self.assertFalse(abierto, "objetivos tardíos en E")
                            self.assertEqual(p.jugador, j)
                            self.assertFalse(p.privada)
                            self.assertEqual(set(p.candidatos), set(uids(cem)))
                            self.assertEqual((p.minimo, p.maximo),
                                             (min(2, n), min(2, n)))
                            g.aplicar(Action.elegir_cartas(tuple(uids(cem[:2]))))
                            selector = True
                        else:
                            self.fail("ventana Cathach no esperada: " + p.clave)
                    else:
                        self.fail("Cathach no terminó en el límite de acciones")
                    self.assertEqual(abierto, n > 0)
                    if n == 3:
                        self.assertTrue(selector)
                    self.assertEqual(
                        {c.uid for c in cem if c.zona is Zone.CASTILLO}, wanted)
                    self.assertEqual(len(g.state.jugadores[j].cementerio),
                                     n-min(2, n))
                    self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in rival))
                    self.assertIs(cat.zona, Zone.LINEA_DEFENSA)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual(cont["condiciones"],
                         [{"tipo": "solo_controlas_aliados",
                           "raza": "dragon"}])

    def test_c1156_etb_baraja_dos_del_cementerio(self):
        g = partida_dracula(115601)
        con_castillo(g, P0, 4)
        cementerio = relleno_dracula(
            g, P0, Zone.CEMENTERIO, 3, excluir=(1156,))
        cat = colocar_dracula(g, P0, 1156, Zone.MANO)
        jugar_dracula(g, cat)
        responder_dracula(g, elegir=uids(cementerio[:2]))
        castillo = uids(g.state.jugadores[P0].castillo)
        self.assertTrue(all(u in castillo for u in uids(cementerio[:2])))
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)

    def test_c1156_aura_menos1_solo_si_solo_controlas_dragones(self):
        g = partida_dracula(115602)
        colocar_dracula(g, P0, 1156, Zone.LINEA_DEFENSA)
        dragon = poner(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(rival.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(rival), base - 1)
        # Un Aliado no Dragon en el bando propio desactiva el aura.
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), base)
        self.assertIsNotNone(dragon)


class GuardiaGozosa1163(PlantillaDracula):
    def test_c1163_entrada_del_catalogo(self):
        e = self.assert_entrada(1163, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual([p["v"] for p in etb["pasos"]],
                         ["perder_habilidad", "destruir"])
        self.assertEqual(etb["objetivos_declaracion"][0]["de"], "rival")
        (act,) = e["activadas"]
        self.assertEqual(act["coste"]["accion"], "destruir")

    def test_c1163_etb_silencia_y_destruye_un_aliado_oponente(self):
        g = partida_dracula(116301)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        guardia = colocar_dracula(g, P0, 1163, Zone.MANO)
        jugar_dracula(g, guardia)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1163_activada_se_destruye_para_barajar_una(self):
        g = partida_dracula(116302)
        guardia = colocar_dracula(g, P0, 1163, Zone.LINEA_APOYO)
        cementerio = relleno_dracula(
            g, P0, Zone.CEMENTERIO, 2, excluir=(1163,))
        con_castillo(g, P0, 4)
        activar_dracula(g, guardia, 0, cementerio[0].uid)
        self.assertIs(guardia.zona, Zone.CEMENTERIO)
        self.assertIn(cementerio[0].uid,
                      uids(g.state.jugadores[P0].castillo))


class DestruirRefugio1077(PlantillaDracula):
    def test_c1077_entrada_del_catalogo(self):
        e = self.assert_entrada(1077, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["destino_final"], "destierro")
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["perder_habilidad", "destruir"])
        self.assertEqual(res["programa"][0]["params"]["filtro"],
                         "totem_coste_2_o_menos")
        self.assertTrue(res["programa"][1]["params"]["todas"])

    def test_c1077_destruye_los_totems_de_coste_2_o_menos(self):
        g = partida_dracula(107701)
        bajo = poner(g, P1, TOTEM2, Zone.LINEA_APOYO)
        alto = poner(g, P1, TOTEM3, Zone.LINEA_APOYO)
        t = colocar_dracula(g, P0, 1077, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g)
        self.assertIs(bajo.zona, Zone.CEMENTERIO)
        self.assertIs(alto.zona, Zone.LINEA_APOYO)
        self.assertIs(t.zona, Zone.DESTIERRO)


class Moroi1097(PlantillaDracula):
    def test_c1097_entrada_del_catalogo(self):
        e = self.assert_entrada(1097, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        buscar = etb["pasos"][0]["params"]
        self.assertEqual(buscar["destino"], "jugar")
        self.assertTrue(buscar["sin_pagar_coste_impreso"])
        cont = e["continuas"][0]
        self.assertEqual(cont["efectos"][0], {"tipo": "fuerza", "valor": 1})
        self.assertEqual(cont["efectos"][1],
                         {"tipo": "keyword", "keyword": "imbloqueable"})

    def test_c1097_etb_juega_un_aliado_de_coste_2_sin_pagar(self):
        g = partida_dracula(109701)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        moroi = colocar_dracula(g, P0, 1097, Zone.MANO)
        jugar_dracula(g, moroi)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(moroi.zona, Zone.LINEA_DEFENSA)

    def test_c1097_aliados_ganan_1_e_imbloqueable(self):
        g = partida_dracula(109702)
        colocar_dracula(g, P0, 1097, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(otro.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(otro), base + 1)
        self.assertTrue(
            C.keywords_con_auras(g, otro, registrar=False)
            & KW_IMBLOQUEABLE)


if __name__ == "__main__":
    unittest.main()
