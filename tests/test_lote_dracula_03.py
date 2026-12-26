"""Lote 2 de la edicion Dracula: ocho reimpresiones de Oros.

Texto identico a AyD; se copia la declaracion y se prueba cada clausula sobre
la base y el catalogo de Dracula.

* #1129 HUITZILIN — limite de copias; cancelar una habilidad barajandose.
* #1131 HERVIDERO DE SANGRE — ETB opcional: intercambia su control con un Oro
  oponente si entro desde la mano.
* #1135 SALMON DEL SABER — Oro Inicial; roba al comenzar si hay <8 en mano;
  en tu Vigilia roba hasta tener dos; no sale por efectos de Talismanes.
* #1137 YELMO JEPRESH — Descartar para mostrar del mismo tipo; Desterrarlo
  para barajar dos del Cementerio y robar dos.
* #1141 DIRECTORIUM INQUISITORUM — jugable desde el Cementerio; ETB busca un
  Oro (o roba dos si entro desde el Cementerio).
* #1142 GRIMORIO — paga este Oro y baraja una carta de la mano para buscar en
  el Castillo rival una del mismo tipo y desterrar sus copias.
* #1143 WAS — ETB muestra hasta dos cartas que no sean Talisman; en la Fase
  Final, con tres Aliados, destierra dos de los Cementerios.
* #1144 UDJAT — dos Aliados ganan/pierden 1 o baraja una carta para robar; en
  la Fase Final destierra del Cementerio rival.

Interpretacion conservadora (texto literal + reimpresion), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, eventos_dracula, neutralizar_dracula, partida_dracula,
    poner_oro_dracula, relleno_dracula, responder_dracula, uids,
)
from myl.engine import Deck, efectos as E  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
ALIADO2 = 1149         # coste 3 / Fuerza 2 (Caballero)
ORO = 1129             # Huitzilin, Oro
TALISMAN = 1164        # Llamar a la Manada, Talisman de coste 1
RELLENO = 1155         # Draig Ifang, fixture inerte


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Huitzilin1129(PlantillaDracula):
    def test_c1129_entrada_del_catalogo(self):
        e = self.assert_entrada(1129, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias", "n": 1}])
        act = e["activadas"][0]
        self.assertEqual(act["respuesta"], {"categoria": "cancelar"})
        self.assertEqual(act["condiciones"],
                         [{"tipo": "fuente_en_zona", "zonas": ["reserva_oro"]}])
        self.assertTrue(act["programa"][0]["params"]["no_reutilizable"])

    def test_c1129_solo_una_copia(self):
        g = partida_dracula(112901)
        colocar_dracula(g, P0, 1129, Zone.RESERVA_ORO)
        segunda = colocar_dracula(g, P0, 1129, Zone.MANO)
        self.assertFalse(g.puede_entrar_en_juego(segunda, P0)[0])


class HervideroDeSangre1131(PlantillaDracula):
    def test_c1131_entrada_del_catalogo(self):
        e = self.assert_entrada(1131, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["condiciones"][0]["tipo"], "fuente_entro_desde")
        self.assertEqual(etb["pasos"][0]["v"], "intercambiar_control")

    def test_c1131_intercambia_su_control_con_un_oro_oponente(self):
        g = partida_dracula(113101)
        rival_oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        propio = colocar_dracula(g, P0, 1131, Zone.MANO)
        poner_oro_dracula(g, propio)
        responder_dracula(g, elegir=[rival_oro.uid])
        self.assertEqual(propio.controller, P1)
        self.assertEqual(rival_oro.controller, P0)
        self.assertEqual(propio.owner, P0)
        self.assertEqual(rival_oro.owner, P1)
        self.assertIs(propio.zona, Zone.RESERVA_ORO)
        self.assertIs(rival_oro.zona, Zone.RESERVA_ORO)

    def test_c1131_etb_es_opcional(self):
        g = partida_dracula(113102)
        rival_oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        propio = colocar_dracula(g, P0, 1131, Zone.MANO)
        poner_oro_dracula(g, propio)
        responder_dracula(g, aceptar=False)
        self.assertEqual(propio.controller, P0)
        self.assertEqual(rival_oro.controller, P1)

    def test_c1131_no_se_dispara_si_no_entro_desde_la_mano(self):
        g = partida_dracula(113103)
        propio = colocar_dracula(g, P0, 1131, Zone.RESERVA_ORO)
        propio.origen_entrada = Zone.CEMENTERIO
        g._registrar_y_disparar_etb(propio)
        self.assertFalse(g.elecciones)


class SalmonDelSaber1135(PlantillaDracula):
    def test_c1135_entrada_del_catalogo(self):
        e = self.assert_entrada(1135, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["comienzo_juego", "comienzo_vigilia"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "salir_del_juego")
        self.assertEqual(e["restricciones"][0]["fuentes_bloqueadas"],
                         "talisman")

    def test_c1135_es_oro_inicial(self):
        self.assertTrue(def_de_dracula(1135).es_oro_inicial)

    def test_c1135_comienzo_de_juego_roba_si_tiene_menos_de_ocho(self):
        g = partida_dracula(113501)
        salmon = colocar_dracula(g, P0, 1135, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(salmon)
        con_castillo(g, P0, 6, excluir=(1135,))
        for _ in range(7):
            poner(g, P0, RELLENO, Zone.MANO)
        g._disparar_ventana("comienzo_juego")
        self.assertEqual(len(g.state.jugadores[P0].mano), 8)

    def test_c1135_comienzo_de_juego_con_ocho_no_roba(self):
        g = partida_dracula(113502)
        salmon = colocar_dracula(g, P0, 1135, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(salmon)
        for _ in range(8):
            poner(g, P0, RELLENO, Zone.MANO)
        g._disparar_ventana("comienzo_juego")
        self.assertEqual(len(g.state.jugadores[P0].mano), 8)

    def test_c1135_vigilia_roba_hasta_tener_dos(self):
        for inicial in (0, 1, 2, 5):
            with self.subTest(inicial=inicial):
                g = partida_dracula(113510 + inicial)
                salmon = colocar_dracula(g, P0, 1135, Zone.RESERVA_ORO)
                g.registrar_habilidades_de(salmon)
                con_castillo(g, P0, 6, excluir=(1135,))
                for _ in range(inicial):
                    poner(g, P0, RELLENO, Zone.MANO)
                g.state.tp = TP.INICIO_DE_VIGILIA
                g.auto_avanzar()
                self.assertEqual(
                    len(g.state.jugadores[P0].mano),
                    max(2, inicial))

    def test_c1135_un_talisman_no_puede_desterrarla(self):
        g = partida_dracula(113503)
        salmon = colocar_dracula(g, P0, 1135, Zone.RESERVA_ORO)
        talisman = poner(g, P1, TALISMAN, Zone.LINEA_APOYO)
        self.assertEqual(
            E.desterrar(g, P0, carta=salmon.uid, fuente=talisman), [])
        self.assertIs(salmon.zona, Zone.RESERVA_ORO)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.desterrar(g, P0, carta=salmon.uid, fuente=aliado),
            [salmon.uid])
        self.assertIs(salmon.zona, Zone.DESTIERRO)


class YelmoJepresh1137(PlantillaDracula):
    def test_c1137_entrada_del_catalogo(self):
        e = self.assert_entrada(1137, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "descartar")
        self.assertTrue(e["activadas"][0]["coste"]["deja_referencia"])

    def test_c1137_desterrarlo_baraja_dos_del_cementerio_y_roba_dos(self):
        g = partida_dracula(113701)
        con_castillo(g, P0, 6, excluir=(1137,))
        yelmo = colocar_dracula(g, P0, 1137, Zone.RESERVA_ORO)
        cementerio = relleno_dracula(
            g, P0, Zone.CEMENTERIO, 4, excluir=(1137,))
        mano_antes = len(g.state.jugadores[P0].mano)
        activar_dracula(g, yelmo, 1, *uids(cementerio[:2]))
        self.assertIs(yelmo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)


class Directorium1141(PlantillaDracula):
    def test_c1141_entrada_del_catalogo(self):
        e = self.assert_entrada(1141, completo_carta=True)
        self.assertEqual(len(e["programa"]), 2)
        self.assertTrue(all(p["opcional"] for p in e["programa"]))
        self.assertEqual(e["jugable_desde"], ["cementerio"])

    def test_c1141_etb_desde_la_mano_busca_un_oro(self):
        g = partida_dracula(114101)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        con_castillo(g, P0, 3, excluir=(ORO,))
        d = colocar_dracula(g, P0, 1141, Zone.MANO)
        poner_oro_dracula(g, d)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1141_etb_es_opcional(self):
        g = partida_dracula(114102)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        d = colocar_dracula(g, P0, 1141, Zone.MANO)
        poner_oro_dracula(g, d)
        responder_dracula(g, aceptar=False)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertFalse(g.elecciones)


class Grimorio1142(PlantillaDracula):
    def test_c1142_entrada_del_catalogo(self):
        e = self.assert_entrada(1142, completo_carta=True)
        (act,) = e["activadas"]
        self.assertEqual(act["coste"]["accion"], "barajar")
        self.assertTrue(act["coste"]["pagar_fuente"])
        pasos = act["programa"]
        self.assertEqual(pasos[1]["v"], "buscar")
        self.assertEqual(pasos[1]["params"]["destino"], "destierro")
        self.assertEqual(pasos[3]["v"], "desterrar_copias")


class Was1143(PlantillaDracula):
    def test_c1143_entrada_del_catalogo(self):
        e = self.assert_entrada(1143, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertEqual(e["activadas"][0]["momentos"],
                         ["fase_final_propia"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_cancelado")

    def test_c1143_etb_muestra_dos_cartas_que_no_sean_talisman(self):
        g = partida_dracula(114301)
        buenas = [
            poner(g, P0, ALIADO, Zone.CASTILLO),
            poner(g, P0, ORO, Zone.CASTILLO),
        ]
        talismanes = [
            poner(g, P0, TALISMAN, Zone.CASTILLO),
            poner(g, P0, 1165, Zone.CASTILLO),
            poner(g, P0, 1166, Zone.CASTILLO),
        ]
        was = colocar_dracula(g, P0, 1143, Zone.MANO)
        poner_oro_dracula(g, was)
        responder_dracula(g)
        mano = uids(g.state.jugadores[P0].mano)
        self.assertTrue(all(c.uid in mano for c in buenas))
        self.assertFalse(any(c.uid in mano for c in talismanes))
        self.assertEqual(len([u for u in mano if u in uids(buenas)]), 2)

    def test_c1143_la_activada_es_de_fase_final_y_no_cancelable(self):
        e = self.assert_entrada(1143, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["momentos"], ["fase_final_propia"])
        self.assertEqual(act["condiciones"],
                         [{"tipo": "controlas_al_menos", "de": "aliado",
                           "n": 3}])
        (ranura,) = act["objetivos_declaracion"]
        self.assertEqual(ranura, {"clave": "was1143_final_cem",
            "clase": "carta", "zonas": ["cementerio"], "de": "cualquiera",
            "movimiento_cementerio": "desterrar", "n": 2, "minimo": 2})
        self.assertEqual(act["programa"][0]["params"], {"carta": {"ref": ranura["clave"]}})
        self.assertEqual(e["restricciones"][0]["habilidad"],act["clave"])
        self.assertNotIn("coste",act)
        self.assertNotIn("una_vez_por_turno",act)

    def test_c1143_final_tres_aliados_y_dos_objetivos_capturados(self):
        from myl.engine import Action
        from plantilla_dracula import TP, activaciones_dracula
        for j in (P0,P1):
            with self.subTest(j=j):
                g=partida_dracula(114304+j)
                g.state.turno_de=g.state.activo=j
                g.state.inactivo=1-j
                g.modo_ventana_respuesta="siempre"
                was=colocar_dracula(g,j,1143,Zone.RESERVA_ORO)
                g.registrar_habilidades_de(was)
                for _ in range(2):
                    poner(g,j,ALIADO,Zone.LINEA_DEFENSA)
                a=poner(g,j,ALIADO,Zone.CEMENTERIO)
                b=poner(g,1-j,ALIADO,Zone.CEMENTERIO)
                alt=poner(g,1-j,ALIADO2,Zone.CEMENTERIO)
                g.state.tp=TP.FASE_FINAL_LIBRE
                self.assertFalse(activaciones_dracula(g,was,j))
                poner(g,j,ALIADO2,Zone.LINEA_DEFENSA)
                legal=activaciones_dracula(g,was,j)
                self.assertEqual(len(legal),1)
                g.aplicar(legal[0])
                e=g.elecciones[0]
                self.assertEqual((e.tipo.value,e.jugador,e.minimo,e.maximo),("cartas",j,2,2))
                acc=Action.elegir_cartas((a.uid,b.uid))
                g.aplicar(acc)
                if g.elecciones and g.elecciones[0] is e:
                    self.assertEqual(set(e.eleccion_uids),{a.uid,b.uid})
                    g.aplicar(acc)
                self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
                m=g._marco_por_id(g.elecciones[0].marco)
                self.assertEqual(m.controlador,j)
                self.assertEqual({x["uid"] for x in m.objetivos},{a.uid,b.uid})
                g.state.mover(a,Zone.DESTIERRO,razon="fixture_expira_1143")
                g.state.mover(a,Zone.CEMENTERIO,razon="fixture_recopia_1143")
                responder_dracula(g)
                self.assertIs(a.zona,Zone.CEMENTERIO)
                self.assertIs(b.zona,Zone.DESTIERRO)
                self.assertIs(alt.zona,Zone.CEMENTERIO)

    def test_c1143_final_unico_objetivo_minimo_efectivo(self):
        from plantilla_dracula import TP, activaciones_dracula
        for j in (P0,P1):
            with self.subTest(j=j):
                g=partida_dracula(114314+j)
                g.state.turno_de=g.state.activo=j
                g.state.inactivo=1-j
                g.modo_ventana_respuesta="siempre"
                was=colocar_dracula(g,j,1143,Zone.RESERVA_ORO)
                g.registrar_habilidades_de(was)
                for _ in range(3):
                    poner(g,j,ALIADO,Zone.LINEA_DEFENSA)
                c=poner(g,1-j,ALIADO,Zone.CEMENTERIO)
                g.state.tp=TP.FASE_FINAL_LIBRE
                legal=activaciones_dracula(g,was,j)
                self.assertEqual(len(legal),1)
                g.aplicar(legal[0])
                self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
                m=g._marco_por_id(g.elecciones[0].marco)
                self.assertEqual({x["uid"] for x in m.objetivos},{c.uid})
                responder_dracula(g)
                self.assertIs(c.zona,Zone.DESTIERRO)


class Udjat1144(PlantillaDracula):
    def test_c1144_entrada_del_catalogo(self):
        e = self.assert_entrada(1144, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "fase_final")
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["ganan", "pierden", "gana_y_pierde", "barajar_y_robar"])

    def test_c1144_dos_aliados_ganan_1_por_el_turno(self):
        g = partida_dracula(114401)
        udjat = colocar_dracula(g, P0, 1144, Zone.RESERVA_ORO)
        a = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        base_a = g.db.get(a.def_id).fuerza
        base_b = g.db.get(b.def_id).fuerza
        activar_dracula(g, udjat, 0, a.uid, b.uid)
        self.assertEqual(g.fuerza_efectiva(a), base_a + 1)
        self.assertEqual(g.fuerza_efectiva(b), base_b + 1)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(a), base_a)


if __name__ == "__main__":
    unittest.main()
