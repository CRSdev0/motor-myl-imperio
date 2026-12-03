"""F4 (#083) Canaán: «Furia. Cuando entra en juego, puedes hacer que un Oro
que controles gane las habilidades de un Oro oponente o buscar un Arma en tu
Castillo y ponerla en tu mano.»

Un test por cláusula:

* entrada del catálogo con el texto EXACTO de la base y Furia impresa;
* el ETB es opcional y modal, y cada modo solo se ofrece si tiene candidata
  (Oro oponente para copiar; Arma en el Castillo para buscar);
* copiar: el Oro propio gana activadas, continuas y disparadas no-ETB del Oro
  oponente (no solo una palabra clave), conserva su propia habilidad y la copia
  caduca al terminar el turno;
* la copia es un instantánea: sigue vigente aunque la fuente salga del juego;
* buscar: el Arma pasa del Castillo a la Mano y el Castillo se baraja;
* sin ninguna de las dos candidatas no se ofrece el ETB.

Interpretación de IA (EDE), no ruling oficial. AMB-122.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, eventos, jugar_desde_mano, partida,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.efectos import copiar_habilidad  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
CANAAN = 83

ACTIVADA_ROBAR = {
    "clave": "activada:fixture_oro_robar",
    "texto": "Una vez por turno, puedes Robar una carta.",
    "una_vez_por_turno": True,
    "momentos": ["vigilia_propia"],
    "programa": [{"v": "robar", "params": {"n": 1}}],
}
CONTINUA_FUERZA = {
    "clave": "cont:fixture_oro_aliados_mas1",
    "texto": "Tus Aliados ganan 1 de Fuerza.",
    "ambito": "aliados_propios",
    "efectos": [{"tipo": "fuerza", "valor": 1}],
}
FASE_FINAL_ROBAR = {
    "evento": "fase_final",
    "turno": "propio",
    "clave": "fase_final:fixture_oro_robar",
    "op": "secuencia",
    "pasos": [{"v": "robar", "params": {"n": 1}}],
}
ACTIVADA_PROPIA = {
    "clave": "activada:fixture_oro_propio",
    "texto": "Una vez por turno, puedes Robar una carta.",
    "una_vez_por_turno": True,
    "momentos": ["vigilia_propia"],
    "programa": [{"v": "robar", "params": {"n": 1}}],
}


def montar(seed: int):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    # Primer Oro en orden fisico: el coste de Canaán lo paga ESTE Oro de prueba
    # y no una carta de la escena (los pagos toman los primeros elegibles).
    g.state.oro_de_prueba(P0)
    return g


def oro(g, jugador, zona=Zone.RESERVA_ORO, *, excluir=()):
    d = definicion_libre(g, CardType.ORO, excluir=excluir)
    return colocar(g, jugador, d.numero, zona)


def arma(g, jugador, zona=Zone.CASTILLO, *, excluir=()):
    d = definicion_libre(g, CardType.ARMA, excluir=excluir)
    return colocar(g, jugador, d.numero, zona)


def oro_copiable(g, jugador, *, excluir=()):
    """Oro con una caja de texto copiable (fixture) en ESTA partida."""
    o = oro(g, jugador, excluir=excluir)
    g.habilidades[o.def_id] = {
        "nombre": "Oro copiable fixture",
        "activadas": [dict(ACTIVADA_ROBAR)],
    }
    return o


def aliado(g, jugador=P0, *, excluir=()):
    d = definicion_libre(g, CardType.ALIADO, excluir=excluir)
    return colocar(g, jugador, d.numero, Zone.LINEA_DEFENSA)


def jugar_canaan(g):
    canaan = colocar(g, P0, CANAAN, Zone.MANO)
    jugar_desde_mano(g, canaan)
    return canaan


def aceptar_etb(g):
    """Acepta la habilidad opcional de entrada, si se ofrece."""
    if (g.elecciones
            and g.elecciones[0].parametro == "declaracion_disparadores"):
        g.aplicar(Action.elegir_cartas((-1,)))
        return True
    return False


def elegir_modo(g, modo):
    if g.elecciones and g.elecciones[0].tipo.value == "opcion":
        g.aplicar(Action.elegir_opcion(modo))


def declaracion_copiada(g, carta):
    return g.entrada_concedida(carta)


def modo_ofrecible(g, canaan, modo_id):
    modos = {m["id"]: m
             for m in g._modos_de_disparada(
                 g.habilidades[canaan.def_id]["programa"][0])}
    return g._modo_ofrecible(P0, canaan, modos[modo_id])


class Canaan083(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catálogo y Furia
    # ------------------------------------------------------------------
    def test_c083_entrada_del_catalogo(self):
        e = self.assert_entrada(CANAAN, completo_carta=True)
        self.assertEqual(e["texto"], def_de(CANAAN).habilidad)
        self.assertTrue(e.get("pendiente"))
        self.assertTrue(e["texto"].startswith("Furia."))
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertIs(etb["opcional"], True)
        self.assertEqual({m["id"] for m in etb["modos_declaracion"]},
                         {"copiar_oro", "buscar_arma"})

    def test_c083_furia_impresa(self):
        self.assertNotEqual(def_de(CANAAN).texto_flags & KW_FURIA, 0)
        g = montar(8301)
        canaan = colocar(g, P0, CANAAN, Zone.LINEA_DEFENSA)
        self.assertNotEqual(keywords_efectivas(canaan) & KW_FURIA, 0)
        self.assertNotEqual(C.keywords_con_auras(g, canaan) & KW_FURIA, 0)

    # ------------------------------------------------------------------
    # Oferta modal: cada modo exige su candidata
    # ------------------------------------------------------------------
    def test_c083_modo_copiar_solo_si_hay_oro_oponente(self):
        g = montar(8302)
        canaan = colocar(g, P0, CANAAN, Zone.LINEA_DEFENSA)
        propio = oro(g, P0)
        arma(g, P0)
        ofrecible, motivo = modo_ofrecible(g, canaan, "copiar_oro")
        self.assertFalse(ofrecible)
        self.assertEqual(motivo, "condicion")
        self.assertTrue(modo_ofrecible(g, canaan, "buscar_arma")[0])
        # La fuente oponente (con caja de texto) desbloquea el modo.
        oro_copiable(g, P1, excluir=[propio.def_id])
        self.assertTrue(modo_ofrecible(g, canaan, "copiar_oro")[0])

    def test_c083_modo_buscar_solo_si_hay_arma_en_el_castillo(self):
        g = montar(8303)
        canaan = colocar(g, P0, CANAAN, Zone.LINEA_DEFENSA)
        propio = oro(g, P0)
        oro_copiable(g, P1, excluir=[propio.def_id])
        ofrecible, motivo = modo_ofrecible(g, canaan, "buscar_arma")
        self.assertFalse(ofrecible)
        self.assertEqual(motivo, "condicion")
        self.assertTrue(modo_ofrecible(g, canaan, "copiar_oro")[0])
        arma(g, P0)
        self.assertTrue(modo_ofrecible(g, canaan, "buscar_arma")[0])

    # ------------------------------------------------------------------
    # Modo (a): copiar la caja de texto de un Oro oponente
    # ------------------------------------------------------------------
    def _escena_copia(self, seed):
        g = montar(seed)
        objetivo = oro(g, P0)
        g.habilidades[objetivo.def_id] = {
            "nombre": "Oro propio fixture",
            "activadas": [dict(ACTIVADA_PROPIA)],
        }
        fuente = oro(g, P1, excluir=[objetivo.def_id])
        g.habilidades[fuente.def_id] = {
            "nombre": "Oro oponente fixture",
            "activadas": [dict(ACTIVADA_ROBAR)],
            "continuas": [dict(CONTINUA_FUERZA)],
            "programa": [dict(FASE_FINAL_ROBAR)],
        }
        compañero = aliado(g, P0, excluir=[objetivo.def_id, fuente.def_id])
        return g, objetivo, fuente, compañero

    def test_c083_copiar_oro_copia_activadas_continuas_y_disparadas(self):
        g, objetivo, fuente, compañero = self._escena_copia(8310)
        base = g.fuerza_efectiva(compañero)
        jugar_canaan(g)
        self.assertTrue(aceptar_etb(g))
        # Solo un Oro propio: no hay elección de objetivo; se copia ya.
        self.assertFalse(g.elecciones)

        copiada = declaracion_copiada(g, objetivo)
        self.assertEqual([d["clave"] for d in copiada["activadas"]],
                         [ACTIVADA_ROBAR["clave"]])
        self.assertEqual([d["clave"] for d in copiada["programa"]],
                         [FASE_FINAL_ROBAR["clave"]])
        self.assertEqual(len(C.declaraciones_concedidas(objetivo, "continuas")),
                         1)
        # Continua observable: el Aliado propio gana 1 de Fuerza.
        self.assertEqual(g.fuerza_efectiva(compañero), base + 1)
        # Disparada registrada en la copia.
        self.assertIn(FASE_FINAL_ROBAR["clave"],
                      [d.clave for d in g.registro.de(objetivo.uid)])
        # Activada jugable por la ruta común: la propia y la copiada.
        acts = [a for a in g.acciones_legales(P0) if a.uid == objetivo.uid]
        self.assertEqual(len(acts), 2)
        robos_antes = len([e for e in eventos(g, "robar")
                           if e.jugador == P0])
        g.aplicar(acts[0])
        self.assertEqual(
            len([e for e in eventos(g, "robar") if e.jugador == P0]),
            robos_antes + 1)

    def test_c083_copiar_conserva_la_habilidad_del_oro_copiado(self):
        g, objetivo, fuente, _compañero = self._escena_copia(8311)
        antes = list(g.habilidades[objetivo.def_id]["activadas"])
        jugar_canaan(g)
        aceptar_etb(g)
        claves = [d["clave"] for d in g._activadas_de(objetivo)]
        self.assertIn(ACTIVADA_PROPIA["clave"], claves)
        self.assertIn(ACTIVADA_ROBAR["clave"], claves)
        # La definicion impresa del objetivo no se muta.
        self.assertEqual(g.habilidades[objetivo.def_id]["activadas"], antes)

    def test_c083_copiar_fuente_oponente_con_varios_oros_elige(self):
        g, objetivo, fuente, _compañero = self._escena_copia(8312)
        # Un segundo Oro oponente con la misma caja de texto: hay elección.
        otro = oro(g, P1, excluir=[objetivo.def_id, fuente.def_id])
        g.habilidades[otro.def_id] = {
            "nombre": "Otro Oro oponente fixture",
            "activadas": [dict(ACTIVADA_ROBAR)],
        }
        jugar_canaan(g)
        aceptar_etb(g)
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {fuente.uid, otro.uid})
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        self.assertTrue(declaracion_copiada(g, objetivo)["activadas"])

    def test_c083_copiar_oro_real_legion_de_honor(self):
        """Caja de texto REAL (#216): activada y continua, no solo una keyword."""
        g = montar(8313)
        d = definicion_libre(g, CardType.ORO)
        objetivo = colocar(g, P0, d.numero, Zone.RESERVA_ORO)
        colocar(g, P1, 216, Zone.RESERVA_ORO)          # Legión de Honor
        compañero = aliado(g, P0, excluir=[objetivo.def_id])
        base = g.fuerza_efectiva(compañero)
        jugar_canaan(g)
        self.assertTrue(aceptar_etb(g))
        copiada = declaracion_copiada(g, objetivo)
        self.assertEqual(
            [d["clave"] for d in copiada["activadas"]],
            ["activada:legion_pagar_mover_oro"])
        self.assertEqual(
            [d.clave for d in C.declaraciones_concedidas(objetivo, "continuas")],
            ["cont:legion_honor_reserva_aliados_mas1"])
        self.assertEqual(g.fuerza_efectiva(compañero), base + 1)

    def test_c083_oro_impreso_talisman_no_admite_la_copia_temporal(self):
        """Un Talismán convertido en Oro no admite la concesión temporal.

        Es el caso que destapó el fuzz de regresión: el filtro `oro` ve el tipo
        EFECTIVO, pero `convertir` temporal exige que el tipo IMPRESO tenga
        zona propia. La parte se omite sin romper el efecto (Anexo 2) y el modo
        no se ofrece si es el único objetivo.
        """
        from myl.engine.efectos import convertir

        g = montar(8350)
        talisman = colocar(
            g, P0, definicion_libre(g, CardType.TALISMAN).numero,
            Zone.LINEA_APOYO)
        convertir(g, 0, carta=talisman.uid, a="oro", duracion="permanente",
                  fuente=talisman)
        self.assertIs(g.state.tipo_efectivo(talisman), CardType.ORO)
        fuente = oro_copiable(g, P1)
        self.assertEqual(
            copiar_habilidad(g, 0, carta=talisman.uid, de=fuente.uid), [])
        self.assertEqual(declaracion_copiada(g, talisman), {})
        self.assertTrue([
            e for e in eventos(g, "copiar_habilidad_objetivo_sin_zona_propia")])

    # ------------------------------------------------------------------
    # Modo (b): buscar un Arma en el Castillo y ponerla en la Mano
    # ------------------------------------------------------------------
    def test_c083_buscar_arma_en_castillo_a_la_mano(self):
        g = montar(8320)
        buscada = arma(g, P0)
        descarte = arma(g, P0, excluir=[buscada.def_id])
        no_arma = oro(g, P0, Zone.CASTILLO)
        jugar_canaan(g)
        self.assertTrue(aceptar_etb(g))
        # Sin Oro oponente, el único modo es buscar: no hay elección de modo.
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.tipo.value, "cartas")
        self.assertEqual(set(eleccion.candidatos),
                         {buscada.uid, descarte.uid})
        self.assertNotIn(no_arma.uid, eleccion.candidatos)
        g.aplicar(Action.elegir_cartas((buscada.uid,)))
        self.assertIs(buscada.zona, Zone.MANO)
        self.assertIs(descarte.zona, Zone.CASTILLO)
        self.assertIs(no_arma.zona, Zone.CASTILLO)
        self.assertTrue(eventos(g, "barajar_castillo"))

    # ------------------------------------------------------------------
    # Sin candidatas no se ofrece el ETB
    # ------------------------------------------------------------------
    def test_c083_sin_oro_oponente_ni_arma_no_se_ofrece(self):
        g = montar(8330)
        jugar_canaan(g)
        self.assertEqual(g.elecciones, [])
        self.assertFalse(aceptar_etb(g))
        self.assertTrue(eventos(g, "disparada_no_utilizada"))

    # ------------------------------------------------------------------
    # Duración y dependencia de la fuente
    # ------------------------------------------------------------------
    def test_c083_copia_es_indefinida(self):
        g, objetivo, _fuente, compañero = self._escena_copia(8340)
        base = g.fuerza_efectiva(compañero)
        jugar_canaan(g)
        aceptar_etb(g)
        self.assertEqual(g.fuerza_efectiva(compañero), base + 1)
        g.state.expirar_efectos_fin_turno()
        # DAR 07:79-81: sin duracion es indefinido; la copia sigue.
        self.assertEqual([d["clave"] for d in declaracion_copiada(
            g, objetivo)["activadas"]], [ACTIVADA_ROBAR["clave"]])
        self.assertEqual(g.fuerza_efectiva(compañero), base + 1)

    def test_c083_copia_sigue_si_la_fuente_sale_del_juego(self):
        g, objetivo, fuente, compañero = self._escena_copia(8341)
        base = g.fuerza_efectiva(compañero)
        jugar_canaan(g)
        aceptar_etb(g)
        g.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_fuente_sale")
        self.assertEqual([d["clave"] for d in declaracion_copiada(
            g, objetivo)["activadas"]], [ACTIVADA_ROBAR["clave"]])
        self.assertEqual(g.fuerza_efectiva(compañero), base + 1)


if __name__ == "__main__":
    unittest.main()
