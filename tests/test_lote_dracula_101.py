"""Lote 101 de la edicion Dracula: #1208 CULTO A LA MUERTE.

Clausulas:
1. «Unica.» (palabra clave impresa): una sola copia en el mazo.
2. «Elige un efecto: - Anula una carta de coste 2 o menos que no sea Aliado y
   Destierra esa carta.» El destino lo aplica el propio `anular`
   (`destino: destierro`), no un `desterrar` posterior.
3. «- Cancela la habilidad de una carta y tu oponente no puede utilizar mas
   habilidades de cartas con ese nombre este turno.» La prohibicion se registra
   SOLO si la cancelacion se aplica y alcanza unicamente al oponente
   (`cancelar(prohibe_activar_nombre=True, prohibe_activar_alcance="rival")`).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, partida_dracula, relleno_dracula,
)
from myl.engine.keywords import KW_UNICA  # noqa: E402

P0, P1 = 0, 1
CULTO = 1208
BOLA = 1159            # Talisman coste 2 que destruye una carta en juego
MORTAJA = 1100         # Talisman coste 3 (fuera del limite)
ALIADO_2 = 1152        # Aliado de coste 2 (fuera del filtro)
TALISMAN_1 = 1164      # Talisman coste 1 (limite inferior)
FIXTURE = 1152         # ficha con activada para el modo 2
OTRO = 1037            # White Worm: otro nombre, con activada de ficha


def dar_oro(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def montar(seed):
    g = partida_dracula(seed)
    relleno_dracula(g, P0, Zone.CASTILLO, 8)
    relleno_dracula(g, P1, Zone.CASTILLO, 8)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def ofrecer_respuesta(g, jugador, carta):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == carta.uid]


def resolver(g, limite=16):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
        else:
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:e.minimo])))


def preparar_fixture(g, numero):
    d = def_de_dracula(numero)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:act", "texto": "prueba",
        "programa": [{"v": "robar", "params": {"n": 1}}],
    }]}
    return d


def instanciar_fixture(g, jugador, numero):
    inst = colocar_dracula(g, jugador, numero, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(inst)
    return inst


def activar(g, inst, jugador=P0):
    acc = [a for a in g.acciones_legales(jugador)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == inst.uid]
    if not acc:
        raise AssertionError((inst.uid, g.acciones_legales(jugador)))
    g.aplicar(acc[0])


class CultoALaMuerte1208(PlantillaDracula):
    def test_c1208_entrada_del_catalogo(self):
        e = self.assert_entrada(CULTO, completo_carta=True)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["anular_y_desterrar", "cancelar_y_prohibir_nombre"])
        anular, cancelar = modos
        self.assertEqual(anular["respuesta"], {"categoria": "anular"})
        self.assertEqual(cancelar["respuesta"], {"categoria": "cancelar"})
        (ranura,) = anular["objetivos_declaracion"]
        self.assertEqual(ranura["clase"], "jugada_en_curso")
        self.assertEqual(ranura["filtro"], "no_aliado_coste_2_o_menos")
        (paso,) = anular["programa"]
        self.assertEqual(paso["v"], "anular")
        self.assertEqual(paso["params"]["destino"], "destierro")
        (ranura2,) = cancelar["objetivos_declaracion"]
        self.assertEqual(ranura2["clase"], "habilidad_en_curso")
        self.assertEqual(ranura2["zonas_fuente"], "cualquiera")
        (paso2,) = cancelar["programa"]
        self.assertEqual(paso2["v"], "cancelar")
        self.assertIs(paso2["params"]["prohibe_activar_nombre"], True)
        self.assertEqual(paso2["params"]["prohibe_activar_alcance"], "rival")

    def test_c1208_es_unica(self):
        d = def_de_dracula(CULTO)
        self.assertTrue(d.texto_flags & KW_UNICA)
        self.assertTrue(d.es_unica)

    def test_c1208_modo1_anula_y_destierra_un_talisman_de_coste_2(self):
        g = montar(1208001)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        bola = colocar_dracula(g, P0, BOLA, Zone.MANO)
        objetivo = colocar_dracula(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        dar_oro(g, P0, 2)
        dar_oro(g, P1)
        g.aplicar(Action.jugar(bola.uid, objetivo.uid))
        ofertas = ofrecer_respuesta(g, P1, culto)
        self.assertEqual(len(ofertas), 1)
        g.aplicar(ofertas[0])
        resolver(g)
        self.assertIs(bola.zona, Zone.DESTIERRO)
        self.assertIs(culto.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        (evento,) = eventos_dracula(g, "jugada_anulada")
        self.assertEqual(evento.datos["destino"], "Destierro")

    def test_c1208_modo1_anula_un_talisman_de_coste_1(self):
        g = montar(1208002)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        talisman = colocar_dracula(g, P0, TALISMAN_1, Zone.MANO)
        dar_oro(g, P0)
        dar_oro(g, P1)
        g.aplicar(Action.jugar(talisman.uid))
        ofertas = ofrecer_respuesta(g, P1, culto)
        self.assertEqual(len(ofertas), 1)
        g.aplicar(ofertas[0])
        resolver(g)
        self.assertIs(talisman.zona, Zone.DESTIERRO)

    def test_c1208_modo1_no_anula_un_aliado_de_coste_2(self):
        g = montar(1208003)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        aliado = colocar_dracula(g, P0, ALIADO_2, Zone.MANO)
        dar_oro(g, P0, 2)
        dar_oro(g, P1)
        g.aplicar(Action.jugar(aliado.uid))
        self.assertEqual(ofrecer_respuesta(g, P1, culto), [])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1208_modo1_no_anula_una_carta_de_coste_3(self):
        g = montar(1208004)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        mortaja = colocar_dracula(g, P0, MORTAJA, Zone.MANO)
        colocar_dracula(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        dar_oro(g, P0, 3)
        dar_oro(g, P1)
        g.aplicar(Action.jugar(mortaja.uid))
        self.assertEqual(ofrecer_respuesta(g, P1, culto), [])
        resolver(g)
        self.assertIsNot(mortaja.zona, Zone.DESTIERRO)

    def test_c1208_no_se_juega_sin_ventana_de_respuesta(self):
        g = montar(1208005)
        culto = colocar_dracula(g, P0, CULTO, Zone.MANO)
        dar_oro(g, P0)
        self.assertEqual(ofrecer_respuesta(g, P0, culto), [])

    def test_c1208_modo2_cancela_y_prohibe_el_nombre_al_oponente(self):
        g = montar(1208006)
        preparar_fixture(g, FIXTURE)
        p0a = instanciar_fixture(g, P0, FIXTURE)
        p0b = instanciar_fixture(g, P0, FIXTURE)
        p1 = instanciar_fixture(g, P1, FIXTURE)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        dar_oro(g, P1)
        mano0 = len(g.state.jugadores[P0].mano)
        activar(g, p0a)
        ofertas = ofrecer_respuesta(g, P1, culto)
        self.assertEqual(len(ofertas), 1)
        g.aplicar(ofertas[0])
        resolver(g)
        self.assertEqual(len(eventos_dracula(g, "habilidad_cancelada")), 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0)
        self.assertIs(culto.zona, Zone.CEMENTERIO)
        self.assertEqual(g.activacion_prohibida_por_nombre(p0b),
                         (True, "DUQUE GODOFREDO"))
        self.assertEqual(g.activacion_prohibida_por_nombre(p1), (False, ""))
        self.assertEqual(
            [a for a in g.acciones_legales(P0)
             if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == p0b.uid], [])

    def test_c1208_modo2_no_prohibe_otro_nombre(self):
        g = montar(1208007)
        preparar_fixture(g, FIXTURE)
        p0a = instanciar_fixture(g, P0, FIXTURE)
        otro = instanciar_fixture(g, P0, OTRO)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        dar_oro(g, P1)
        activar(g, p0a)
        g.aplicar(ofrecer_respuesta(g, P1, culto)[0])
        resolver(g)
        self.assertEqual(g.activacion_prohibida_por_nombre(otro), (False, ""))

    def test_c1208_modo2_caduca_al_final_del_turno(self):
        g = montar(1208008)
        preparar_fixture(g, FIXTURE)
        p0a = instanciar_fixture(g, P0, FIXTURE)
        p0b = instanciar_fixture(g, P0, FIXTURE)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        dar_oro(g, P1)
        activar(g, p0a)
        g.aplicar(ofrecer_respuesta(g, P1, culto)[0])
        resolver(g)
        self.assertTrue(g.activacion_prohibida_por_nombre(p0b)[0])
        g._avanzar_turno()
        self.assertFalse(g.activacion_prohibida_por_nombre(p0b)[0])

    def test_c1208_modo2_la_regla_es_de_alcance_rival(self):
        g = montar(1208009)
        preparar_fixture(g, FIXTURE)
        p0a = instanciar_fixture(g, P0, FIXTURE)
        culto = colocar_dracula(g, P1, CULTO, Zone.MANO)
        dar_oro(g, P1)
        activar(g, p0a)
        g.aplicar(ofrecer_respuesta(g, P1, culto)[0])
        resolver(g)
        (regla,) = g.state.activaciones_prohibidas_por_nombre
        self.assertEqual(regla["alcance"], "rival")
        self.assertEqual(regla["jugador"], P1)
        self.assertEqual(regla["nombre"], "DUQUE GODOFREDO")
        self.assertEqual(regla["hasta_turno"], g.state.turno + 1)


if __name__ == "__main__":
    unittest.main()
