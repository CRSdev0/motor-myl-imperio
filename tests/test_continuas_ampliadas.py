"""F4 oleada 1 (continuas): D.AURA2 y D.REST2 con fixtures inyectados.

Cada test monta una partida real (``plantilla_cartas.partida``), inyecta
declaraciones en ``game.continuas_declaradas`` / ``game.restricciones_declaradas``
sobre definiciones reales y comprueba el mecanismo, no una carta concreta.

DAR 7.4 (07_habilidades.md): entre continuas que se contradicen prevalece el
efecto en negativo (perder frente a ganar; restriccion frente a accion).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, F, Zone, colocar, neutralizar,
    partida,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

KW_INDESTERRABLE = 1 << 10
KW_INDESTRUCTIBLE = 1 << 2
KW_NO_ATAQUE = 1 << 8
KW_NO_BLOQUEA = 1 << 9
#: keywords que alteran combate/zonas: el Aliado de fixture no debe traerlas
#: salvo que el test las pida expresamente con ``flags``.
PROHIBIDAS = (KW_FURIA | KW_IMBLOQUEABLE | KW_INDESTRUCTIBLE | KW_INDESTERRABLE
              | KW_NO_ATAQUE | KW_NO_BLOQUEA)


def aliado(g, jugador, zona=Zone.LINEA_DEFENSA, *, raza=None, fuerza=None,
           coste=None, flags=0, excluir=()):
    """Aliado real sin programa de catalogo que cumpla el patron.

    Cada llamada usa una definicion distinta (las declaraciones inyectadas se
    indexan por def_id, y dos copias de una misma definicion compartirian la
    fixture). ``flags=0`` exige un Aliado sin keywords impresas.
    """
    usados = g.__dict__.setdefault("_defs_usadas_test", set())
    nombres = g.__dict__.setdefault("_nombres_usadas_test", set())
    # Primero las definiciones sin programa de catalogo; si ya no queda
    # ninguna (al conectar cartas el conjunto se reduce: p. ej. el unico Aliado
    # de coste 4 o con Imbloqueable), se admite una conectada. ``colocar`` no
    # registra sus habilidades, asi que no dispara nada.
    # Tercer criterio: las conectadas "limpias" (sin continuas, restricciones
    # ni interrupciones que alteren la escena) van antes que las que si las
    # tienen. Sin esto, al agotarse el pool libre el fixture elegia a Abraham
    # (#089, "no puede perder su habilidad") para pruebas de silenciar.
    for con_programa, limpia in ((False, False), (True, True), (True, False)):
        for d in DB.by_type(CardType.ALIADO):
            if d.id in excluir or d.id in usados or d.nombre in nombres:
                continue
            if (d.id in g.habilidades) != con_programa:
                continue
            if con_programa and limpia:
                entrada = g.habilidades.get(d.id) or {}
                if (entrada.get("continuas") or entrada.get("restricciones")
                        or entrada.get("interrumpe_movimiento")
                        or entrada.get("activadas")
                        or entrada.get("modificadores_coste")
                        or entrada.get("coste_propio")
                        or entrada.get("limites")):
                    continue
            if raza is not None and raza not in F.razas_de(d):
                continue
            if fuerza is not None and d.fuerza != fuerza:
                continue
            if coste is not None and d.coste_oro != coste:
                continue
            if d.texto_flags & PROHIBIDAS & ~flags:
                continue
            if flags and not (d.texto_flags & flags):
                continue
            usados.add(d.id)
            nombres.add(d.nombre)
            # Una conectada puede traer un ETB (el criterio "limpia" no lo
            # excluye) y, al convertirla o concederle una habilidad, ese ETB se
            # registraria y alteraria la escena del fixture.
            neutralizar(g, d)
            return colocar(g, jugador, d.numero, zona)
    raise AssertionError(f"no hay Aliado raza={raza} fuerza={fuerza} flags={flags}")


def aliado_fuerza_cero(g, jugador, zona=Zone.LINEA_DEFENSA):
    """Aliado cuya Fuerza efectiva es 0 (ninguno lo es por impresion)."""
    c = aliado(g, jugador, zona=zona, fuerza=1)
    c.fuerza_mod = -1
    assert g.fuerza_efectiva(c) == 0
    return c


def declarar_aura(g, fuente, efectos, **kw):
    g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
        clave=kw.pop("clave", "fixture:aura"), texto="fixture",
        efectos=efectos, **kw)]


def declarar_restr(g, fuente, **kw):
    g.restricciones_declaradas[fuente.def_id] = [C._Declaracion(
        clave=kw.pop("clave", "fixture:restr"), texto="fixture", **kw)]


def base(g, inst):
    return DB.get(inst.def_id).fuerza


# ---------------------------------------------------------------------------
# D.AURA2: ambitos, filtros, exclusion de la fuente
# ---------------------------------------------------------------------------
class Auras(unittest.TestCase):
    def test_ambito_aliados_oponentes_resta_solo_al_rival(self):
        g = partida(21)
        fuente = aliado(g, 0, fuerza=3, excluir=())
        propio = aliado(g, 0, fuerza=4)
        rival = aliado(g, 1, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": -2}],
                      ambito="aliados_oponentes")
        self.assertEqual(g.fuerza_efectiva(rival), base(g, rival) - 2)
        self.assertEqual(g.fuerza_efectiva(propio), base(g, propio))
        self.assertEqual(g.fuerza_efectiva(fuente), base(g, fuente))

    def test_aura_del_rival_alcanza_a_mis_aliados(self):
        g = partida(22)
        fuente = aliado(g, 1, fuerza=3)
        mio = aliado(g, 0, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": -1}],
                      ambito="aliados_oponentes")
        self.assertEqual(g.fuerza_efectiva(mio), base(g, mio) - 1)

    def test_ambito_demas_excluye_a_la_fuente(self):
        g = partida(23)
        fuente = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 1}],
                      ambito="aliados_propios", excluye_fuente=True)
        self.assertEqual(g.fuerza_efectiva(otro), base(g, otro) + 1)
        self.assertEqual(g.fuerza_efectiva(fuente), base(g, fuente))

    def test_ambito_portador_sigue_al_arma(self):
        g = partida(24)
        arma = colocar(g, 0, 187, Zone.LINEA_APOYO)
        portador = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        portador.armas.append(arma.uid)
        declarar_aura(g, arma, [{"tipo": "fuerza", "valor": 2}],
                      ambito="portador")
        self.assertEqual(g.fuerza_efectiva(portador), base(g, portador) + 2)
        self.assertEqual(g.fuerza_efectiva(otro), base(g, otro))
        portador.armas.remove(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), base(g, portador))

    def test_filtro_raza_limita_el_ambito(self):
        g = partida(25)
        fuente = aliado(g, 0, fuerza=3)
        guerrero = aliado(g, 0, raza="guerrero", fuerza=3, excluir=())
        otro = aliado(g, 0, raza="sacerdote", fuerza=3)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 1}],
                      ambito="aliados_propios", filtro={"raza": "guerrero"})
        self.assertEqual(g.fuerza_efectiva(guerrero), base(g, guerrero) + 1)
        self.assertEqual(g.fuerza_efectiva(otro), base(g, otro))

    def test_filtro_coste_limita_el_ambito(self):
        g = partida(26)
        fuente = aliado(g, 0, fuerza=3)
        barato = aliado(g, 0, coste=1)
        caro = aliado(g, 0, coste=3)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 1}],
                      ambito="aliados_propios", filtro={"coste_min": 3})
        self.assertEqual(g.fuerza_efectiva(caro), base(g, caro) + 1)
        self.assertEqual(g.fuerza_efectiva(barato), base(g, barato))

    def test_filtro_desconocido_falla_cerrado(self):
        g = partida(27)
        fuente = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 1}],
                      ambito="aliados_propios", filtro={"inventado": 1})
        self.assertEqual(g.fuerza_efectiva(otro), base(g, otro))

    def test_ambito_oros_todos_otorga_keyword_a_los_oros_de_ambos(self):
        g = partida(28)
        fuente = colocar(g, 0, 146, Zone.RESERVA_ORO)
        oro_a = colocar(g, 0, 113, Zone.ORO_PAGADO)
        oro_b = colocar(g, 1, 114, Zone.RESERVA_ORO)
        declarar_aura(g, fuente, [{"tipo": "keyword", "keyword": "indesterrable"}],
                      ambito="oros_todos")
        self.assertTrue(g.es_indesterrable(oro_a))
        self.assertTrue(g.es_indesterrable(oro_b))
        self.assertFalse(g.es_indesterrable(aliado(g, 0)))

    def test_estado_bloqueando_solo_afecta_a_bloqueadores(self):
        g = partida(29)
        fuente = colocar(g, 0, 146, Zone.RESERVA_ORO)
        bloq = aliado(g, 0, fuerza=3)
        libre = aliado(g, 0, fuerza=4)
        atacante = aliado(g, 1, fuerza=3, zona=Zone.LINEA_ATAQUE)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 1}],
                      ambito="aliados_propios", filtro={"estado": "bloqueando"})
        self.assertEqual(g.fuerza_efectiva(bloq), base(g, bloq))
        g.bloqueos[bloq.uid] = atacante.uid
        self.assertEqual(g.fuerza_efectiva(bloq), base(g, bloq) + 1)
        self.assertEqual(g.fuerza_efectiva(libre), base(g, libre))

    def test_contador_oros_en_oro_pagado_propio(self):
        g = partida(30)
        fuente = aliado(g, 0, fuerza=3)
        colocar(g, 0, 113, Zone.ORO_PAGADO)
        colocar(g, 0, 114, Zone.ORO_PAGADO)
        colocar(g, 0, 115, Zone.RESERVA_ORO)
        colocar(g, 1, 145, Zone.ORO_PAGADO)
        declarar_aura(g, fuente, [{
            "tipo": "fuerza_por", "valor": 1,
            "contar": {"tipo": "oros_en_zona", "zonas": ["Oro pagado"]}}],
            ambito="solo_fuente")
        self.assertEqual(g.fuerza_efectiva(fuente), base(g, fuente) + 2)

    def test_contador_aliados_en_juego_con_filtro(self):
        g = partida(31)
        fuente = aliado(g, 0, fuerza=3)
        aliado(g, 0, raza="guerrero")
        aliado(g, 0, raza="guerrero", excluir=())
        aliado(g, 0, raza="sacerdote")
        aliado(g, 1, raza="guerrero")
        declarar_aura(g, fuente, [{
            "tipo": "fuerza_por", "valor": 1,
            "contar": {"tipo": "aliados_en_juego", "filtro": {"raza": "guerrero"}}}],
            ambito="solo_fuente")
        self.assertEqual(g.fuerza_efectiva(fuente), base(g, fuente) + 2)

    def test_la_aura_desaparece_si_la_fuente_sale_de_juego(self):
        g = partida(32)
        fuente = aliado(g, 0, fuerza=3)
        rival = aliado(g, 1, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": -1}],
                      ambito="aliados_oponentes")
        self.assertEqual(g.fuerza_efectiva(rival), base(g, rival) - 1)
        g.state.mover(fuente, Zone.CEMENTERIO, razon="test")
        self.assertEqual(g.fuerza_efectiva(rival), base(g, rival))

    def test_condicion_de_la_fuente_gobierna_el_aura_del_rival(self):
        g = partida(33)
        fuente = aliado(g, 0, fuerza=3)
        rival = aliado(g, 1, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": -1}],
                      ambito="aliados_oponentes",
                      condiciones=[{"tipo": "cartas_en_mano", "n": 2}])
        self.assertEqual(g.fuerza_efectiva(rival), base(g, rival))
        for _ in range(2):
            colocar(g, 0, 187, Zone.MANO)
        self.assertEqual(g.fuerza_efectiva(rival), base(g, rival) - 1)


# ---------------------------------------------------------------------------
# D.AURA2: keywords concedidas y quitadas (DAR 7.4)
# ---------------------------------------------------------------------------
class KeywordsPorAura(unittest.TestCase):
    def test_quitar_imbloqueable_al_rival_y_no_a_los_propios(self):
        g = partida(41)
        fuente = colocar(g, 0, 146, Zone.RESERVA_ORO)
        rival = aliado(g, 1, flags=KW_IMBLOQUEABLE)
        propio = aliado(g, 0, flags=KW_IMBLOQUEABLE)
        self.assertTrue(g.es_imbloqueable(rival))
        declarar_aura(g, fuente, [{"tipo": "quita_keyword", "keyword": "imbloqueable"}],
                      ambito="aliados_oponentes")
        self.assertFalse(g.es_imbloqueable(rival))
        self.assertTrue(g.es_imbloqueable(propio))

    def test_otorgar_imbloqueable_al_portador(self):
        g = partida(42)
        arma = colocar(g, 0, 187, Zone.LINEA_APOYO)
        portador = aliado(g, 0, fuerza=3)
        portador.armas.append(arma.uid)
        self.assertFalse(g.es_imbloqueable(portador))
        declarar_aura(g, arma, [{"tipo": "keyword", "keyword": "imbloqueable"}],
                      ambito="portador")
        self.assertTrue(g.es_imbloqueable(portador))

    def test_dar_7_4_perder_prevalece_sobre_ganar(self):
        g = partida(43)
        otorga = colocar(g, 0, 146, Zone.RESERVA_ORO)
        quita = colocar(g, 1, 145, Zone.RESERVA_ORO)
        objetivo = aliado(g, 0)
        declarar_aura(g, otorga, [{"tipo": "keyword", "keyword": "imbloqueable"}],
                      ambito="aliados_propios")
        self.assertTrue(g.es_imbloqueable(objetivo))
        declarar_aura(g, quita, [{"tipo": "quita_keyword", "keyword": "imbloqueable"}],
                      ambito="aliados_oponentes")
        self.assertFalse(g.es_imbloqueable(objetivo))

    def test_quitar_keyword_impresa_indesterrable(self):
        g = partida(44)
        fuente = colocar(g, 0, 146, Zone.RESERVA_ORO)
        rival = aliado(g, 1, flags=KW_INDESTERRABLE)
        self.assertTrue(g.es_indesterrable(rival))
        declarar_aura(g, fuente, [{"tipo": "quita_keyword", "keyword": "indesterrable"}],
                      ambito="aliados_oponentes")
        self.assertFalse(g.es_indesterrable(rival))

    def test_imbloqueable_por_aura_impide_ofrecer_el_bloqueo(self):
        g = partida(45)
        arma = colocar(g, 0, 187, Zone.LINEA_APOYO)
        atacante = aliado(g, 0, fuerza=3)
        atacante.armas.append(arma.uid)
        defensor = aliado(g, 1, fuerza=3)
        declarar_aura(g, arma, [{"tipo": "keyword", "keyword": "imbloqueable"}],
                      ambito="portador")
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([atacante.uid]))
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_BLOQUEO)
        acciones = g.acciones_legales()
        self.assertFalse(any(a.pares for a in acciones if getattr(a, "pares", None)))

    def test_furia_por_aura_permite_atacar_al_recien_llegado(self):
        g = partida(46)
        fuente = colocar(g, 0, 146, Zone.RESERVA_ORO)
        nuevo = aliado(g, 0, fuerza=3)
        nuevo.turno_entrada_juego = g.state.turno
        self.assertNotIn(nuevo, g.state.jugadores[0].puede_atacar(g.state.turno, game=g))
        declarar_aura(g, fuente, [{"tipo": "keyword", "keyword": "furia"}],
                      ambito="aliados_propios")
        self.assertTrue(g.es_con_furia(nuevo))
        self.assertIn(nuevo, g.state.jugadores[0].puede_atacar(g.state.turno, game=g))

    def test_quitar_furia(self):
        g = partida(47)
        fuente = colocar(g, 1, 146, Zone.RESERVA_ORO)
        furioso = aliado(g, 0, flags=KW_FURIA)
        furioso.turno_entrada_juego = g.state.turno
        self.assertTrue(g.es_con_furia(furioso))
        declarar_aura(g, fuente, [{"tipo": "quita_keyword", "keyword": "furia"}],
                      ambito="aliados_oponentes")
        self.assertFalse(g.es_con_furia(furioso))
        self.assertNotIn(furioso, g.state.jugadores[0].puede_atacar(g.state.turno, game=g))

    def test_consultas_de_aura_son_puras(self):
        g = partida(48)
        fuente = colocar(g, 0, 146, Zone.RESERVA_ORO)
        objetivo = aliado(g, 1)
        declarar_aura(g, fuente, [{"tipo": "quita_keyword", "keyword": "imbloqueable"}],
                      ambito="aliados_oponentes")
        n = len(g.state.log.events)
        estado = g.rng.getstate() if hasattr(g.rng, "getstate") else None
        g.es_imbloqueable(objetivo)
        g.fuerza_efectiva(objetivo)
        g.es_con_furia(objetivo)
        self.assertEqual(len(g.state.log.events), n)
        if estado is not None:
            self.assertEqual(g.rng.getstate(), estado)


# ---------------------------------------------------------------------------
# D.REST2: activar / atacar / bloquear / jugar / inmunidades / limites
# ---------------------------------------------------------------------------
class Restricciones(unittest.TestCase):
    def test_activar_con_filtro_de_fuerza_y_alcance_oponente(self):
        g = partida(51)
        fuente = aliado(g, 0, fuerza=3)
        debil = aliado(g, 1, fuerza=2)
        fuerte = aliado(g, 1, fuerza=4)
        propio_debil = aliado(g, 0, fuerza=2)
        declarar_restr(g, fuente, prohibe="activar", objetivo="aliado",
                       alcance="oponente", filtro={"fuerza_max": 2})
        self.assertFalse(C.puede_activar_habilidades(g, debil)[0])
        self.assertTrue(C.puede_activar_habilidades(g, fuerte)[0])
        self.assertTrue(C.puede_activar_habilidades(g, propio_debil)[0])

    def test_dependencia_entre_aura_y_restriccion_dar_7_4(self):
        """La Fuerza efectiva (con aura) es la que decide la restriccion."""
        g = partida(52)
        fuente = aliado(g, 0, fuerza=3)
        rival = aliado(g, 1, fuerza=2)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": -1}],
                      ambito="aliados_oponentes")
        g.restricciones_declaradas[fuente.def_id] = [C._Declaracion(
            clave="fixture:r", texto="x", prohibe="activar", objetivo="aliado",
            alcance="oponente", filtro={"fuerza_max": 1})]
        self.assertEqual(g.fuerza_efectiva(rival), 1)
        self.assertFalse(C.puede_activar_habilidades(g, rival)[0])
        del g.continuas_declaradas[fuente.def_id]
        self.assertTrue(C.puede_activar_habilidades(g, rival)[0])

    def test_atacar_y_bloquear_prohibidos_a_fuerza_cero(self):
        g = partida(53)
        fuente = aliado(g, 0, fuerza=3)
        g.restricciones_declaradas[fuente.def_id] = [
            C._Declaracion(clave="r:a", texto="x", prohibe="atacar",
                           objetivo="aliado", filtro={"fuerza_max": 0}),
            C._Declaracion(clave="r:b", texto="x", prohibe="bloquear",
                           objetivo="aliado", filtro={"fuerza_max": 0}),
        ]
        cero = aliado_fuerza_cero(g, 1)
        normal = aliado(g, 1, fuerza=3)
        self.assertFalse(g.puede_atacar_aliado(cero)[0])
        self.assertTrue(g.puede_atacar_aliado(normal)[0])
        self.assertFalse(g.puede_bloquear_aliado(cero)[0])
        self.assertTrue(g.puede_bloquear_aliado(normal)[0])
        pl = g.state.jugadores[1]
        self.assertNotIn(cero, pl.puede_atacar(g.state.turno, game=g))
        self.assertIn(normal, pl.puede_atacar(g.state.turno, game=g))

    def test_declarar_ataque_con_aliado_prohibido_es_ilegal(self):
        g = partida(54)
        fuente = aliado(g, 1, fuerza=3)
        g.restricciones_declaradas[fuente.def_id] = [
            C._Declaracion(clave="r:a", texto="x", prohibe="atacar",
                           objetivo="aliado", alcance="oponente",
                           filtro={"fuerza_max": 0})]
        cero = aliado_fuerza_cero(g, 0)
        g.state.tp = TP.DECLARAR_ATAQUE
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([cero.uid]))
        self.assertEqual(cero.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.atacantes, [])
        self.assertNotIn("declarar_ataque",
                         [e.tipo for e in g.state.log.events])

    def test_bloqueo_prohibido_no_se_ofrece_ni_se_acepta(self):
        g = partida(55)
        fuente = aliado(g, 0, fuerza=3)
        g.restricciones_declaradas[fuente.def_id] = [
            C._Declaracion(clave="r:b", texto="x", prohibe="bloquear",
                           objetivo="aliado", alcance="oponente")]
        atacante = aliado(g, 0, fuerza=3)
        defensor = aliado(g, 1, fuerza=3)
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([atacante.uid]))
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_BLOQUEO)
        acciones = g.acciones_legales()
        self.assertFalse(any(getattr(a, "pares", None) for a in acciones))
        with self.assertRaises(GameError):
            g.aplicar(Action.bloquear((defensor.uid, atacante.uid)))

    def test_jugador_no_puede_atacar_con_restriccion_de_jugador(self):
        g = partida(56)
        fuente = aliado(g, 1, fuerza=3)
        aliado(g, 0, fuerza=3)
        declarar_restr(g, fuente, prohibe="atacar", objetivo="jugador",
                       alcance="oponente")
        self.assertFalse(g.puede_declarar_ataque(0)[0])
        self.assertTrue(g.puede_declarar_ataque(1)[0])
        self.assertEqual(g.atacantes_posibles(0), [])
        g.state.tp = TP.VIGILIA_LIBRE
        g._salir_de_vigilia()
        self.assertIs(g.state.tp, TP.INICIO_FASE_FINAL)

    def test_condicion_de_la_restriccion_la_activa_y_desactiva(self):
        g = partida(57)
        fuente = aliado(g, 1, fuerza=3)
        aliado(g, 0, fuerza=3)
        declarar_restr(g, fuente, prohibe="atacar", objetivo="jugador",
                       alcance="oponente",
                       condiciones=[{"tipo": "cartas_en_mano", "n": 2}])
        self.assertTrue(g.puede_declarar_ataque(0)[0])
        colocar(g, 1, 187, Zone.MANO)
        colocar(g, 1, 188, Zone.MANO)
        self.assertFalse(g.puede_declarar_ataque(0)[0])

    def test_limite_de_atacantes(self):
        g = partida(58)
        fuente = aliado(g, 1, fuerza=3)
        a = aliado(g, 0, fuerza=3)
        b = aliado(g, 0, fuerza=3)
        c = aliado(g, 0, fuerza=3)
        declarar_restr(g, fuente, prohibe="limite_atacantes", objetivo="jugador",
                       alcance="oponente", n=2)
        self.assertEqual(g.limite_atacantes(0), 2)
        self.assertIsNone(g.limite_atacantes(1))
        g.state.tp = TP.DECLARAR_ATAQUE
        tamanos = {len(x.uids) for x in g.acciones_legales()}
        self.assertEqual(tamanos, {1, 2})
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([a.uid, b.uid, c.uid]))
        g.aplicar(Action.atacar([a.uid, b.uid]))
        self.assertEqual(len(g.atacantes), 2)

    def test_dos_limites_toma_el_menor(self):
        g = partida(59)
        f1 = aliado(g, 1, fuerza=3)
        f2 = aliado(g, 1, fuerza=2, excluir=(f1.def_id,))
        declarar_restr(g, f1, prohibe="limite_atacantes", objetivo="jugador",
                       alcance="oponente", n=3)
        declarar_restr(g, f2, prohibe="limite_atacantes", objetivo="jugador",
                       alcance="oponente", n=1)
        self.assertEqual(g.limite_atacantes(0), 1)

    def test_prohibido_jugar_cartas_por_filtro(self):
        g = partida(60)
        fuente = aliado(g, 1, fuerza=3)
        declarar_restr(g, fuente, prohibe="jugar", objetivo="jugador",
                       alcance="oponente", filtro={"tipo": "aliado"})
        al = aliado(g, 0, zona=Zone.MANO, coste=1)
        arma = colocar(g, 0, 187, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(0, al)[0])
        self.assertTrue(g.puede_jugar_carta(0, arma)[0])
        for _ in range(4):
            g.state.oro_de_prueba(0)
        ofrecidas = {a.uid for a in g.acciones_legales() if a.uid is not None}
        self.assertNotIn(al.uid, ofrecidas)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(al.uid))

    def test_inmunidad_ser_desterrado_por_filtro_de_coste(self):
        g = partida(61)
        fuente = aliado(g, 0, fuerza=3)
        barato = aliado(g, 1, coste=1)
        caro = aliado(g, 1, coste=3)
        declarar_restr(g, fuente, prohibe="ser_desterrado", objetivo="aliado",
                       filtro={"coste_max": 1})
        self.assertTrue(g.es_indesterrable(barato))
        self.assertFalse(g.es_indesterrable(caro))
        self.assertFalse(g.desterrar(barato))
        self.assertEqual(barato.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.desterrar(caro))

    def test_inmunidad_ser_destruido(self):
        g = partida(62)
        fuente = aliado(g, 0, fuerza=3)
        objetivo = aliado(g, 1, fuerza=3)
        declarar_restr(g, fuente, prohibe="ser_destruido", objetivo="aliado",
                       alcance="oponente")
        self.assertTrue(g.es_indestructible(objetivo))
        self.assertFalse(g.destruir(objetivo))

    def test_consultas_de_restriccion_son_puras(self):
        g = partida(63)
        fuente = aliado(g, 1, fuerza=3)
        declarar_restr(g, fuente, prohibe="atacar", objetivo="jugador",
                       alcance="oponente")
        aliado(g, 0, fuerza=3)
        n = len(g.state.log.events)
        g.puede_declarar_ataque(0)
        g.limite_atacantes(0)
        g.puede_atacar_aliado(g.state.jugadores[0].linea_defensa[0])
        g.acciones_legales()
        self.assertEqual(len(g.state.log.events), n)


if __name__ == "__main__":
    unittest.main(verbosity=1)

