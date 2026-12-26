"""F4 lote 6 / D.TRIGMOV, D.COSTE y D.RESP: #141 Armadura Celestial.

Un test por cláusula:

* el portador gana 1 de Fuerza e Indesterrable (continua de portador);
* cuando esta Arma salga del juego, puedes Descartar una carta para subirla a
  tu mano (opcional; no se ofrece sin carta que descartar);
* como respuesta, puedes Destruir el portador para Anular un Talismán de coste
  2 o menos o cancelar la habilidad de una carta que afecte a un Aliado.

Interpretación de IA (EDE), no ruling oficial. AMB-120.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de, partida,
    relleno,
)
from test_paso_d_disparadas import preparar  # noqa: E402
from test_buscar_jugar_talismanes import (  # noqa: E402
    declarar_resolucion, oros, poner,
)
from test_talismanes_objetivos import def_limpia  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
ARMADURA = 141
DANEL = 70
XANADU = 202


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def con_portador(g, jugador=P0):
    d = def_limpia(g, CardType.ALIADO)
    portador = colocar(g, jugador, d.numero, Zone.LINEA_DEFENSA)
    arma = colocar(g, jugador, ARMADURA, Zone.LINEA_DEFENSA)
    portador.armas.append(arma.uid)
    g.registrar_habilidades_de(arma)
    return portador, arma


def resolver(g, *, elegir=(), declarar=True, limite=40):
    """Cierra ventanas y elecciones; declara o rechaza los opcionales."""
    elegir = list(elegir)
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "orden":
            g.aplicar(Action.elegir_orden(
                [c for c in e.candidatos if c not in e.eleccion_uids][0]))
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos) if declarar else ()))
        else:
            pref = [u for u in elegir if u in e.candidatos][:e.maximo]
            if len(pref) < e.minimo:
                pref += [u for u in e.candidatos if u not in pref][
                    :e.minimo - len(pref)]
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("elección sin terminar")


def acciones_de(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


def talisman_fixture(g, dueno, coste, pasos=None):
    d = def_limpia(g, CardType.TALISMAN, coste=coste)
    t = poner(g, d, dueno, Zone.MANO)
    declarar_resolucion(g, t, pasos or [{"v": "robar", "params": {"n": 1}}])
    oros(g, dueno, int(d.coste_oro or 0))
    return t


def activacion_fixture(g, dueno, numero, programa):
    """Carta en juego con una activada de fixture (sin respuesta)."""
    c = colocar(g, dueno, numero, Zone.LINEA_APOYO)
    g.habilidades[c.def_id] = {"activadas": [{
        "clave": "fix:activada", "una_vez_por_turno": True,
        "momentos": ["vigilia_propia"], "programa": programa,
    }]}
    g.registrar_habilidades_de(c)
    return c


def tipos(g):
    return [e.tipo for e in g.state.log.events]


# ----------------------------------------------------------------------
# Catálogo
# ----------------------------------------------------------------------
class ArmaduraCelestial141(PlantillaCartas):
    def test_c141_entrada_del_catalogo(self):
        e = self.assert_entrada(ARMADURA, completo_carta=True)
        self.assertEqual(e["texto"], def_de(ARMADURA).habilidad)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["requiere_tipo"], "arma")
        efectos = {i["tipo"]: i for i in cont["efectos"]}
        self.assertEqual(efectos["fuerza"]["valor"], 1)
        self.assertEqual(efectos["keyword"]["keyword"], "indesterrable")
        salida = next(p for p in e["programa"] if p["evento"] == "salida")
        self.assertTrue(salida["opcional"])
        self.assertEqual(salida["coste"]["accion"], "descartar")
        self.assertEqual(salida["condiciones"],
                         [{"tipo": "puede_recuperar_fuente_publica"}])
        retorno = salida["pasos"][-1]
        self.assertEqual(retorno["op"], "si")
        self.assertEqual(retorno["condicion"], salida["condiciones"][0])
        self.assertEqual(retorno["entonces"], [
            {"v": "subir", "params": {"fuente_propia": True,
                                       "permitir_destierro": True}},
        ])
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "destruir",
                          "portador": True})
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["anular", "cancelar"])
        self.assertEqual(act["opciones"][0]["respuesta"]["categoria"],
                         "anular")
        self.assertEqual(act["opciones"][0]["respuesta"]["filtro"],
                         "talisman_coste_2_o_menos")
        self.assertEqual(act["opciones"][1]["respuesta"],
                         {"categoria": "cancelar", "afecta": "aliado"})

    # ------------------------------------------------------------------
    # Continua del portador
    # ------------------------------------------------------------------
    def test_c141_continua_portador_mas1_fuerza_e_indesterrable(self):
        g = montar(14101)
        portador, _arma = con_portador(g)
        base = g.db.get(portador.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertTrue(g.es_indesterrable(portador))

    def test_c141_continua_sin_portador_no_altera_a_otros_aliados(self):
        g = montar(14102)
        d = def_limpia(g, CardType.ALIADO)
        otro = colocar(g, P0, d.numero, Zone.LINEA_DEFENSA)
        _arma = colocar(g, P0, ARMADURA, Zone.LINEA_APOYO)
        base = g.db.get(otro.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(otro), base)
        self.assertFalse(g.es_indesterrable(otro))

    # ------------------------------------------------------------------
    # Salida del juego
    # ------------------------------------------------------------------
    def test_c141_salida_descarta_y_vuelve_a_la_mano(self):
        g = montar(14103)
        _portador, arma = con_portador(g)
        descarte = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                           Zone.MANO)
        self.assertEqual(E.destruir(g, P0, carta=arma.uid, a="propio"),
                         [arma.uid])
        resolver(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIn(arma.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c141_barajada_no_ofrece_descartar_ni_rastrea_castillo(self):
        g = montar(14112)
        _portador, arma = con_portador(g)
        descarte = colocar(g, P0, 0, Zone.MANO)
        self.assertEqual(E.barajar(g, P1, carta=arma.uid), [arma.uid])
        self.assertIn("salida_dispara", tipos(g))
        self.assertEqual(g.elecciones, [])
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertIs(descarte.zona, Zone.MANO)
        self.assertNotIn("coste_accion", tipos(g))

    def test_c141_desterrada_publicamente_vuelve_al_pagar(self):
        g = montar(14113)
        _portador, arma = con_portador(g)
        descarte = colocar(g, P0, 0, Zone.MANO)
        self.assertEqual(E.desterrar(g, P1, carta=arma.uid, a="rival"),
                         [arma.uid])
        self.assertIs(arma.zona, Zone.DESTIERRO)
        resolver(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c141_no_cobra_a_controlador_que_no_es_dueno(self):
        g = montar(14114)
        portador = colocar(g, P0, 0, Zone.LINEA_DEFENSA)
        arma = colocar(g, P1, ARMADURA, Zone.LINEA_APOYO, controlador=P0)
        g.state.jugadores[P1].linea_apoyo.remove(arma)
        g.state.jugadores[P0].linea_apoyo.append(arma)
        portador.armas.append(arma.uid)
        g.registrar_habilidades_de(arma)
        descarte = colocar(g, P0, 0, Zone.MANO)
        self.assertEqual(E.destruir(g, P0, carta=arma.uid, a="propio"),
                         [arma.uid])
        self.assertEqual(g.elecciones, [])
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertIs(descarte.zona, Zone.MANO)
        self.assertNotIn("coste_accion", tipos(g))

    def test_c141_no_paga_por_copia_mudada_antes_de_paso_a(self):
        g = montar(14115)
        _portador, arma = con_portador(g)
        descarte = colocar(g, P0, 0, Zone.MANO)
        self.assertEqual(E.destruir(g, P0, carta=arma.uid, a="propio"),
                         [arma.uid])
        self.assertTrue(g.elecciones)
        # Simula un cambio entre captura y el Paso A individual.
        g.state.mover(arma, Zone.DESTIERRO, razon="fixture")
        resolver(g, elegir=[descarte.uid])
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertIs(descarte.zona, Zone.MANO)
        self.assertNotIn("coste_accion", tipos(g))

    def test_c141_salida_sin_carta_en_mano_no_se_ofrece(self):
        g = montar(14104)
        _portador, arma = con_portador(g)
        self.assertEqual(E.destruir(g, P0, carta=arma.uid, a="propio"),
                         [arma.uid])
        self.assertEqual(g.elecciones, [])
        self.assertIs(arma.zona, Zone.CEMENTERIO)

    def test_c141_salida_declinada_no_descarta(self):
        g = montar(14105)
        _portador, arma = con_portador(g)
        descarte = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                           Zone.MANO)
        E.destruir(g, P0, carta=arma.uid, a="propio")
        resolver(g, declarar=False)
        self.assertIs(descarte.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Respuesta: Anular un Talismán de coste 2 o menos
    # ------------------------------------------------------------------
    def test_c141_respuesta_anula_talisman_de_coste_2_o_menos(self):
        g = preparar(14106, turno_de=P1)
        portador, arma = con_portador(g, P0)
        t = talisman_fixture(g, P1, 2)
        g.aplicar(Action.jugar(t.uid))
        acts = acciones_de(g, P0, arma.uid)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        resolver(g, declarar=False)
        self.assertIs(portador.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(tipos(g).count("jugada_anulada"), 1)
        self.assertEqual([e for e in g.state.log.events if e.tipo == "robar"],
                         [])

    # ------------------------------------------------------------------
    # Respuesta: Cancelar una habilidad que afecte a un Aliado
    # ------------------------------------------------------------------
    def test_c141_respuesta_cancela_habilidad_que_afecta_a_un_aliado(self):
        g = preparar(14107, turno_de=P1)
        portador, arma = con_portador(g, P0)
        danel = colocar(g, P1, DANEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(danel)
        g.aplicar(acciones_de(g, P1, danel.uid)[0])
        acts = acciones_de(g, P0, arma.uid)
        self.assertEqual(len(acts), 1)
        self.assertEqual(acts[0].objetivo, 1)       # opción «cancelar»
        g.aplicar(acts[0])
        resolver(g, declarar=False)
        self.assertIs(portador.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(tipos(g).count("habilidad_cancelada"), 1)
        self.assertFalse(keywords_efectivas(portador) & KW_FURIA)

    # ------------------------------------------------------------------
    # Límites de la respuesta
    # ------------------------------------------------------------------
    def test_c141_no_se_ofrece_sin_portador(self):
        g = preparar(14108, turno_de=P1)
        arma = colocar(g, P0, ARMADURA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(arma)
        t = talisman_fixture(g, P1, 2)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.acciones_legales(P0), [Action.no_responder()])

    def test_c141_no_se_ofrece_si_no_hay_objetivo_legal(self):
        # (a) Talismán de coste 3: el modo Anular no es aplicable.
        g = preparar(14109, turno_de=P1)
        _portador, arma = con_portador(g, P0)
        t = talisman_fixture(g, P1, 3)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(acciones_de(g, P0, arma.uid), [])

        # (b) Habilidad que no afecta a un Aliado: tampoco se ofrece Cancelar.
        g = preparar(14110, turno_de=P1)
        _portador, arma = con_portador(g, P0)
        x = activacion_fixture(g, P1, XANADU,
                               [{"v": "robar", "params": {"n": 1}}])
        g.aplicar(acciones_de(g, P1, x.uid)[0])
        self.assertEqual(acciones_de(g, P0, arma.uid), [])

    # ------------------------------------------------------------------
    # Coste antes del efecto y sin devolución
    # ------------------------------------------------------------------
    def test_c141_el_coste_se_paga_antes_y_no_se_devuelve(self):
        g = preparar(14111, turno_de=P1)
        portador, arma = con_portador(g, P0)
        t = talisman_fixture(g, P1, 2)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(acciones_de(g, P0, arma.uid)[0])
        resolver(g, declarar=False)
        eventos = g.state.log.events
        coste = next(i for i, e in enumerate(eventos)
                     if e.tipo == "coste_accion"
                     and e.datos.get("accion") == "destruir"
                     and e.datos.get("cartas") == [portador.uid])
        anulada = next(i for i, e in enumerate(eventos)
                       if e.tipo == "jugada_anulada")
        self.assertLess(coste, anulada)
        # El coste ya estaba pagado y no vuelve: ni el Aliado ni el Arma.
        self.assertIs(portador.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Compatibilidad con la respuesta de un Talismán normal
    # ------------------------------------------------------------------
    def test_c141_no_se_ofrece_fuera_de_la_ventana_de_respuesta(self):
        g = montar(14112)
        _portador, arma = con_portador(g, P0)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(acciones_de(g, P0, arma.uid), [])


if __name__ == "__main__":
    unittest.main()
