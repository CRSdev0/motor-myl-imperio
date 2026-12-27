"""Envidia #4308, A Través del Espejo #3149 y Vínculo de Sangre #1031 con cartas
de varias ediciones en la misma partida."""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardInst, Game, TP, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from tools.simular_torneo_mixto import _cargar_bases  # noqa: E402

DB, _PARTES, INDICE = _cargar_bases()
DEF, CEM, MANO = Zone.LINEA_DEFENSA, Zone.CEMENTERIO, Zone.MANO
AYD, DRA, LIB, ONY, TIT = (
    "ayd_vigilantes", "dracula", "libertadores", "onyria", "titanes")
SANTUARIO = (TIT, 4157)
#: Aliado común de coste bajo: receptor y relleno.
RECEPTOR = (LIB, 2018)


def poner(g, jugador, impresion, zona):
    d = g.db.get(INDICE[(impresion[0], str(impresion[1]))])
    c = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                 controller=jugador if zona.en_juego else None, zona=zona,
                 texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(c)
    if zona.en_juego:
        g.registrar_habilidades_de(c)
    return c


def mesa(turno_de=0):
    g = Game([construir_mazo(DB, seed=x) for x in (71, 72)], DB, seed=4308)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for j, p in enumerate(g.state.jugadores):
        for z in Zone:
            p.zona(z).clear()
        for _ in range(12):
            poner(g, j, RECEPTOR, Zone.CASTILLO)
        for _ in range(4):
            g.state.oro_de_prueba(j)
    g.state.turno = 4
    g.state.turno_de = g.state.activo = g.state.prioridad = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def resolver_hasta(g, condicion, limite=20):
    """Deja pasar respuestas hasta que ``condicion(eleccion)``."""
    for _ in range(limite):
        if g.elecciones and condicion(g.elecciones[0]):
            return g.elecciones[0]
        if not g.elecciones:
            break
        if g.elecciones[0].tipo.value != "respuesta":
            break
        g.aplicar(Action.no_responder())
    raise AssertionError(f"no se abrió la elección: {g.elecciones[:1]}")


class EnvidiaMixta(unittest.TestCase):
    def anular(self, impresion, propios=2):
        """P1 juega ``impresion`` y P0 responde con Envidia."""
        g = mesa(turno_de=1)
        aliados = [poner(g, 0, RECEPTOR, DEF) for _ in range(propios)]
        for _ in range(2):
            poner(g, 1, RECEPTOR, DEF)
        carta = poner(g, 1, impresion, MANO)
        envidia = poner(g, 0, (TIT, 4308), MANO)
        g.aplicar(next(a for a in g.acciones_legales(1)
                       if a.uid == carta.uid))
        while not any(a.uid == envidia.uid for a in g.acciones_legales()):
            e = g.elecciones[0]
            g.aplicar(Action.no_responder() if e.tipo.value == "respuesta"
                      else Action.elegir_cartas(e.candidatos[:e.minimo]))
        g.aplicar(next(a for a in g.acciones_legales()
                       if a.uid == envidia.uid))
        return g, carta, aliados

    def test_arma_elige_portador_quien_anula(self):
        g, arma, (a, b) = self.anular((TIT, 4155))
        e = resolver_hasta(g, lambda e: b.uid in e.candidatos)
        self.assertEqual(e.jugador, 0)
        self.assertIn(a.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((b.uid,)))
        self.assertIn(arma.uid, b.armas)
        self.assertEqual(arma.controller, 0)

    def test_talisman_ya_desterrado_elige_objetivos_nuevos(self):
        """#1031 «Cuando lo juegues, Destiérralo»: está en el Destierro."""
        g, _vinculo, (a, b, c) = self.anular((DRA, 1031), propios=3)
        e = resolver_hasta(g, lambda e: a.uid in e.candidatos)
        self.assertEqual(e.jugador, 0)
        g.aplicar(Action.elegir_cartas((a.uid, c.uid)))
        resolver_hasta(g, lambda e: e.tipo.value != "respuesta")
        (recargo,) = [r for r in g.state.recargos_afectar
                      if r.get("objetivo_uids")]
        self.assertEqual(set(recargo["objetivo_uids"]), {a.uid, c.uid})

    def test_si_no_puede_jugarse_queda_anulada(self):
        """#229 solo puede jugarse pagando su coste impreso."""
        g, carta, _ = self.anular((AYD, 229))
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        self.assertIs(carta.zona, CEM)
        self.assertTrue(any(
            x.tipo == "jugada_no_realizada" and x.datos.get("carta") == carta.uid
            for x in g.state.log.events))


class VinculoDeSangre(unittest.TestCase):
    def test_una_de_las_dos_ya_no_esta(self):
        g = mesa()
        a = poner(g, 0, RECEPTOR, DEF)
        self.assertEqual(E.recargo_afectar_pareja(g, 0, cartas=[a.uid]), [])
        self.assertFalse(g.state.recargos_afectar)


class ValveAlbe(unittest.TestCase):
    def test_no_se_ofrece_si_el_totem_a_destruir_era_el_que_abarata(self):
        for oros in range(1, 8):
            with self.subTest(oros=oros):
                g = mesa()
                g.state.jugadores[0].reserva_oro.clear()
                for _ in range(oros):
                    g.state.oro_de_prueba(0)
                poner(g, 0, SANTUARIO, Zone.LINEA_APOYO)
                valve = poner(g, 0, (DRA, 1059), MANO)
                ofertas = [a for a in g.acciones_legales(0)
                           if a.uid == valve.uid]
                # Coste 7: 6 con el Santuario, 4 si se destruye.
                self.assertEqual(bool(ofertas), oros >= 4)
                if ofertas:
                    g.aplicar(ofertas[0])


class EspejoMixto(unittest.TestCase):
    def copiar(self, impresion):
        g = mesa()
        receptor = poner(g, 0, RECEPTOR, DEF)
        donante = poner(g, 0, impresion, CEM)
        fuente = poner(g, 0, (ONY, 3149), Zone.DESTIERRO)
        E.copiar_habilidad(
            g, 0, carta=receptor.uid, de=donante.uid,
            zonas_origen=["cementerio"], filtro="aliado_coste_2_o_menos",
            duracion="permanente", fuente=fuente)
        return g, receptor

    def test_gana_una_respuesta(self):
        g, receptor = self.copiar((TIT, 4040))
        claves = [d["clave"] for d in g._activadas_de(receptor)]
        self.assertIn("act:nyssara_luthariel_anular_coste_0", claves)

    def test_gana_una_continua_que_silencia(self):
        """#4245: los Aliados oponentes de coste 1 o menos pierden su habilidad."""
        g, _receptor = self.copiar((TIT, 4245))
        barato = poner(g, 1, (AYD, 89), DEF)
        propio = poner(g, 0, (ONY, 3022), DEF)
        ajeno = poner(g, 1, (ONY, 3022), DEF)
        self.assertTrue(C.silenciada(g, ajeno))
        self.assertFalse(C.silenciada(g, propio))
        # Abraham no puede perder su habilidad en ninguna Zona.
        self.assertFalse(C.silenciada(g, barato))

    def test_gana_no_puede_perder_su_habilidad(self):
        g, receptor = self.copiar((AYD, 89))
        self.assertTrue(C.protegida(g, receptor, None))

    def test_la_entrada_no_se_dispara_al_ganarla(self):
        g, _receptor = self.copiar((ONY, 3064))
        self.assertFalse(g.elecciones)
        self.assertFalse(g.state.jugadores[0].mano)

    def test_habilidad_no_cancelable_acompana_a_la_copia(self):
        g, receptor = self.copiar((LIB, 2212))
        for d in g.entrada_concedida(receptor)["activadas"]:
            self.assertIn("cancelar", g._inmunidades_de_habilidad(receptor, d))

    def test_habilidad_que_concede_otra_por_nombre(self):
        """#0151: se convierte en un Oro con la habilidad escrita en su carta."""
        g, receptor = self.copiar((AYD, 151))
        # La última oferta es la habilidad ganada; la primera, la impresa.
        g.aplicar([a for a in g.acciones_legales(0)
                   if a.uid == receptor.uid
                   and a.tipo.value == "activar_habilidad"][-1])
        while g.elecciones:
            g.aplicar(Action.no_responder())
        self.assertIs(receptor.zona, Zone.ORO_PAGADO)
        self.assertIn("fase_final:azi_baraja_o_destierra",
                      [d["clave"] for d in g.entrada_concedida(receptor)["programa"]])


if __name__ == "__main__":
    unittest.main()
