"""Interacciones de Vigilantes con las demás ediciones.

Cada caso reproduce un fallo encontrado al cruzar mazos de Vigilantes con
Drácula, Libertadores, Onyria y Titanes. Interpretación de IA (EDE), no ruling
oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_RAIZ, os.path.join(_RAIZ, "tests")]

from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tools.partidas_mixtas_vigilantes import (  # noqa: E402
    _mazos, catalogos, jugar_partida,
)

P0, P1 = 0, 1
_, DB = catalogos()
POR_NUMERO = {int(d.numero): d for d in DB.all()}


def partida(seed=1):
    import random
    mazos, _destacadas, db = _mazos(seed, random.Random(seed))
    g = Game(mazos, db, seed=seed)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for z in Zone:
            p.zona(z).clear()
        p.oro_puesto_este_turno = False
        p.oro_virtual = 0
    g.elecciones.clear()
    g.state.log.clear()
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def poner(g, jugador, numero, zona):
    d = POR_NUMERO[numero]
    c = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                 controller=jugador if zona.en_juego else None, zona=zona,
                 texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(c)
    if zona.en_juego:
        g.registrar_habilidades_de(c)
    return c


def mazo_inerte(g, jugador, n=10, tipo=CardType.TALISMAN):
    """Cartas en el Castillo solo para que nadie pierda por vaciarlo."""
    numeros = [k for k, d in sorted(POR_NUMERO.items()) if d.tipo is tipo]
    return [poner(g, jugador, k, Zone.CASTILLO) for k in numeros[:n]]


def oros(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def contestar(g, elegir=(), limite=40):
    """Elige ``elegir`` cuando se ofrezca; si no, lo mínimo. Nadie responde."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(
                next((o for o in elegir if o in e.opciones), e.opciones[0])))
        else:
            sel = [u for u in elegir if u in e.candidatos][:e.maximo]
            if e.parametro == "declaracion_disparadores":
                sel = list(e.candidatos)
            sel += [u for u in e.candidatos if u not in sel][
                :max(0, e.minimo - len(sel))]
            g.aplicar(Action.elegir_cartas(tuple(sel)))
    raise AssertionError("elección sin terminar")


def errores(g):
    return [e for e in g.state.log.events if e.datos.get("errores")]


class DueloPersonal(unittest.TestCase):
    """#4296: cada jugador busca en el Castillo oponente."""

    def montar(self):
        g = partida()
        mazo_inerte(g, P0)
        mazo_inerte(g, P1)
        return g

    def test_cada_jugador_elige_y_la_carta_queda_en_la_zona_de_quien_controla(self):
        g = self.montar()
        mios = [poner(g, P0, k, Zone.CASTILLO) for k in (158, 9)]
        suyos = [poner(g, P1, k, Zone.CASTILLO) for k in (158, 9)]
        t = poner(g, P0, 4296, Zone.MANO)
        oros(g, P0, 1)
        g.aplicar(Action.jugar(t.uid))
        contestar(g, ("buscar_ambos", suyos[1].uid, mios[1].uid))
        self.assertEqual([], errores(g))
        for carta, controla in ((suyos[1], P0), (mios[1], P1)):
            self.assertIn(
                carta, g.state.jugadores[controla].zona(Zone.LINEA_DEFENSA))
            self.assertEqual(controla, carta.controller)
            self.assertTrue(C.silenciada(g, carta))
        self.assertIs(mios[0].zona, Zone.CASTILLO)
        self.assertIs(suyos[0].zona, Zone.CASTILLO)

    def test_se_puede_no_encontrar(self):
        g = self.montar()
        suyo = poner(g, P1, 158, Zone.CASTILLO)
        t = poner(g, P0, 4296, Zone.MANO)
        oros(g, P0, 1)
        g.aplicar(Action.jugar(t.uid))
        contestar(g, ("buscar_ambos",))
        self.assertIs(suyo.zona, Zone.CASTILLO)


class BaronDeGossler(unittest.TestCase):
    """#4069: «puedes pagar un Oro para volver a jugarlo sin pagar su coste»."""

    def montar(self, oro):
        g = partida()
        mazo_inerte(g, P0)
        mazo_inerte(g, P1)
        poner(g, P0, 4069, Zone.LINEA_DEFENSA)
        a = poner(g, P1, 158, Zone.LINEA_DEFENSA)
        b = poner(g, P1, 9, Zone.LINEA_DEFENSA)
        t = poner(g, P0, 1186, Zone.MANO)
        oros(g, P0, oro)
        g.aplicar(Action.jugar(t.uid))
        contestar(g, ("carta_coste_2", a.uid, b.uid))
        return g, a, b, t

    def test_paga_un_oro_y_lo_juega_otra_vez(self):
        g, a, b, t = self.montar(2)
        self.assertEqual([], errores(g))
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual([], list(g.state.jugadores[P0].reserva_oro))

    def test_sin_oro_no_se_repite(self):
        g, a, b, _t = self.montar(1)
        self.assertEqual([], errores(g))
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)


class EscarapelaNacional(unittest.TestCase):
    """#4281 es la misma carta que #2014: solo se pone desde la Mano."""

    def test_en_el_cementerio_no_intenta_entrar(self):
        for numero in (2014, 4281):
            with self.subTest(numero=numero):
                g = partida()
                esc = poner(g, P0, numero, Zone.CEMENTERIO)
                poner(g, P1, 212, Zone.RESERVA_ORO)
                g.state.turno_de = g.state.activo = P1
                g.state.inactivo = P0
                g.state.tp = TP.INICIO_DE_VIGILIA
                g._disparar_ventana("comienzo_vigilia")
                contestar(g)
                self.assertEqual([], errores(g))
                self.assertIs(esc.zona, Zone.CEMENTERIO)
                self.assertFalse(g.prohibe_poner_oro(P0))


class CostesOfrecidos(unittest.TestCase):
    """Lo que ``acciones_legales`` ofrece tiene que poder pagarse."""

    def test_el_cuero_con_descarte_forzoso(self):
        # Sin nada que Destruir, la reducción solo puede venir del Descarte:
        # la elección no puede ofrecer «ninguna carta».
        g = partida()
        cuero = poner(g, P0, 2047, Zone.MANO)
        otra = poner(g, P0, 9, Zone.MANO)
        oros(g, P0, 1)
        ofrecidas = [a for a in g.acciones_legales(P0) if a.uid == cuero.uid]
        self.assertTrue(ofrecidas)
        g.aplicar(ofrecidas[0])
        self.assertTrue(all(a.uids for a in g.acciones_legales()))
        contestar(g, (otra.uid,))
        self.assertIs(cuero.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otra.zona, Zone.CEMENTERIO)

    def test_psicofonia_no_ofrece_un_modo_que_ya_no_cabe(self):
        g = partida()
        poner(g, P1, 158, Zone.LINEA_DEFENSA)
        t = poner(g, P0, 1186, Zone.MANO)
        oros(g, P0, 2)
        c = g._buscar_instancia(t.uid)
        self.assertTrue(g._modo_talisman_pagable(c, P0, "aliado_paga_oro"))
        self.assertFalse(g._modo_talisman_pagable(
            c, P0, "aliado_paga_oro", pago_extra=True))
        self.assertTrue(g._modo_talisman_pagable(
            c, P0, "carta_coste_2", pago_extra=True))

    def test_niebla_cuantica_solo_ofrece_grupos_validos(self):
        g = partida()
        niebla = poner(g, P0, 4151, Zone.CEMENTERIO)
        # Aliado 1, Aliado 2, Talismán 2, Oro: ningún trío comparte tipo ni coste.
        for k in (158, 9, 24, 212):
            poner(g, P0, k, Zone.MANO)

        def activaciones():
            return [a for a in g.acciones_legales(P0) if a.uid == niebla.uid]

        self.assertEqual([], activaciones())
        # Con otro Aliado de coste 1 hay un único trío válido: los Aliados.
        poner(g, P0, 158, Zone.MANO)
        self.assertTrue(activaciones())
        g.aplicar(activaciones()[0])
        while g.elecciones:
            g.aplicar(g.acciones_legales()[-1])
        self.assertEqual([], errores(g))


    def test_peaje_de_enoc_no_gasta_las_cartas_del_coste(self):
        # #45 en Reserva: activar desde el Cementerio exige Barajar una carta
        # de la mano, distinta de las cuatro que Protocolo Totémico muestra.
        g = partida()
        poner(g, P1, 45, Zone.RESERVA_ORO)
        protocolo = poner(g, P0, 4152, Zone.CEMENTERIO)
        mostradas = [poner(g, P0, 158, Zone.MANO) for _ in range(4)]

        def activaciones():
            return [a for a in g.acciones_legales(P0)
                    if a.uid == protocolo.uid]

        self.assertEqual([], activaciones())
        sobrante = poner(g, P0, 24, Zone.MANO)
        self.assertEqual(1, len(activaciones()))
        g.aplicar(activaciones()[0])
        contestar(g)
        self.assertIs(protocolo.zona, Zone.MANO)
        self.assertIs(sobrante.zona, Zone.CASTILLO)
        self.assertEqual([Zone.MANO] * 4, [c.zona for c in mostradas])

    def test_duelo_magico_cuenta_las_dos_cartas_de_matusalen(self):
        # #2076: solo una carta de la mano por turno; #88 Destierra dos.
        from myl.engine.costes import (
            CosteNoPagable, coste_activacion_declarado, validar_pago_accion)

        g = partida()
        matusalen = poner(g, P0, 88, Zone.MANO)
        poner(g, P0, 9, Zone.MANO)
        coste = coste_activacion_declarado(
            g.habilidades[matusalen.def_id]["activadas"][0]["coste"])
        self.assertEqual(
            2, len(validar_pago_accion(g, P0, coste, fuente=matusalen)))
        g.state.reglas_globales_temporales.append(
            {"tipo": "limite_mano", "jugador": P0, "n": 1})
        with self.assertRaises(CosteNoPagable):
            validar_pago_accion(g, P0, coste, fuente=matusalen)

    def test_estrella_de_kirin_no_se_paga_dos_veces(self):
        # Pagarla es parte del coste; un Oro adicional debe salir de otro Oro.
        from myl.engine.costes import (
            Coste, coste_activacion_declarado, puede_pagar_accion)
        from dataclasses import replace

        g = partida()
        kirin = poner(g, P0, 284, Zone.RESERVA_ORO)
        coste = replace(coste_activacion_declarado(
            g.habilidades[kirin.def_id]["activadas"][0]["coste"]), oro=1)
        self.assertFalse(puede_pagar_accion(g, P0, coste, fuente=kirin)[0])
        self.assertTrue(puede_pagar_accion(g, P0, Coste(oro=1))[0])
        poner(g, P0, 212, Zone.RESERVA_ORO)
        self.assertTrue(puede_pagar_accion(g, P0, coste, fuente=kirin)[0])


class FisionYAcabarLaEsperanza(unittest.TestCase):
    """Fisión Nuclear (#254) detiene la conversión de #277 para cobrar; al
    reanudar, «hasta dos cartas de ese tipo» sigue sabiendo el tipo."""

    def test_el_tipo_sobrevive_al_peaje(self):
        g = partida()
        oro = poner(g, P1, 212, Zone.RESERVA_ORO)
        mazo_inerte(g, P1)
        mazo_inerte(g, P0, 4)
        en_castillo = [poner(g, P0, 212, Zone.CASTILLO) for _ in range(2)]
        fision = poner(g, P1, 254, Zone.CEMENTERIO)
        E.proteger_cartas_fision(g, P1, fuente=fision)
        pago = poner(g, P0, 9, Zone.MANO)
        t = poner(g, P0, 277, Zone.MANO)
        oros(g, P0, 1)
        g.aplicar(Action.jugar(t.uid))
        contestar(g, (oro.uid, pago.uid))
        self.assertEqual([], errores(g))
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertEqual([Zone.MANO] * 2, [c.zona for c in en_castillo])


class CapitanDaisuke(unittest.TestCase):
    def test_encarece_las_habilidades_de_oro(self):
        g = partida()
        E.tasa_habilidades_tipo(g, P0, tipo="oro", oro=1, a="rival",
                                duracion="proximo_turno")
        self.assertTrue([e for e in g.state.log.events
                         if e.datos.get("tipo_carta") == "oro"])


class PartidasMixtas(unittest.TestCase):
    """Semillas que rompían el motor antes de esta revisión."""

    SEMILLAS = (34, 61, 86, 120, 128, 164, 198, 220, 261, 406, 601, 853,
                893, 1044, 1135, 1191, 1283, 1350, 1373, 2069)

    def test_terminan_sin_errores(self):
        for seed in self.SEMILLAS:
            with self.subTest(seed=seed):
                r = jugar_partida(seed)
                self.assertEqual("ok", r["resultado"], r)
                self.assertEqual([], r["errores"])


if __name__ == "__main__":
    unittest.main()
