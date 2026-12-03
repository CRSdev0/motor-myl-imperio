"""Oleada 1, area de costes: D.AUTOCOSTE y D.COSTEDECL (mecanismos).

Fixtures inyectados en ``g.habilidades[def_id]`` sobre definiciones reales sin
programa; no toca ``datos/programas/``. Un test por contrato:

* D.AUTOCOSTE: el coste consume la PROPIA fuente (``"fuente": true``) segun la
  zona donde este (Destruir, Desterrar, Barajar, Descartar, «pagar»).
* D.COSTEDECL: Descartar/Barajar/Desterrar/Botar/Destruir como coste declarado
  de una activada, con seleccion explicita, atomicidad (validar antes de
  cobrar) y consulta pura.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, Zone, candidatas_fixture, colocar, def_de, eventos,
    jugar_desde_mano, neutralizar, partida, relleno, uids,
)
from myl.engine.costes import (  # noqa: E402
    Coste, CosteNoPagable, coste_activacion_declarado, pagar_accion,
    puede_pagar_accion,
)
from myl.engine.efectos import EFECTOS  # noqa: E402
from myl.engine.game import GameError  # noqa: E402

CLAVE = "fixture:oleada1"
VERBO = "_test_o1_costes_post"
EJECUCIONES: list = []


def _post(game, jugador, **params):
    fuente = params.get("fuente")
    EJECUCIONES.append((jugador, fuente.uid if fuente is not None else None,
                        fuente.zona if fuente is not None else None))
    return {"hecho": True}


def foto(g):
    st = g.state
    zonas = tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
                  for j in st.jugadores for z in Zone)
    oro = tuple((j.indice, j.oro_virtual) for j in st.jugadores)
    log = tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events)
    return zonas, oro, log, tuple(g.elecciones), g.rng.getstate()


def carta_neutra(g, jugador, zona, tipo=CardType.ALIADO):
    """Carta de fixture SIN keywords, neutralizada en ESTA partida.

    El coste «Destruir/Barajar la propia fuente» exige una carta destruible:
    un relleno con Indestructible (o con una continua al entrar) hacia que la
    activada no se ofreciera. El pool «sin entrada» se agota al conectar el
    catalogo, asi que se acepta una conectada y se deja inerte.
    """
    usadas = {c.def_id for j in g.state.jugadores for z in Zone
              for c in j.zona(z)}
    d = next(x for x in candidatas_fixture(tipo, g=g, excluir=usadas)
             if x.texto_flags == 0)
    neutralizar(g, d)
    return colocar(g, jugador, d.numero, zona)


def fuente_en(g, zona, *, jugador=0):
    """Carta real de relleno (sin programa) en ``zona`` con una activada fixture."""
    return carta_neutra(g, jugador, zona)


def set_activada(g, fuente, coste, programa=None):
    g.habilidades[fuente.def_id] = {
        "activadas": [{
            "clave": CLAVE,
            "una_vez_por_turno": True,
            "coste": coste,
            "programa": list(programa or [{"v": VERBO}]),
        }],
    }


class Base(unittest.TestCase):
    def setUp(self):
        EJECUCIONES.clear()
        EFECTOS[VERBO] = _post
        self.addCleanup(EFECTOS.pop, VERBO, None)

    def activar(self, g, fuente, *uids_sel):
        g.aplicar(Action.habilidad(fuente.uid, seleccion=tuple(uids_sel) or None))


class AutoCoste(Base):
    def test_autocoste_destruir_la_fuente_paga_y_ejecuta_el_programa(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        set_activada(g, f, {"tipo": "accion", "accion": "destruir", "fuente": True})
        self.assertIn(Action.habilidad(f.uid), g.acciones_legales(0))
        self.activar(g, f)
        self.assertEqual(f.zona, Zone.CEMENTERIO)
        self.assertIn(f, g.state.jugadores[0].cementerio)
        self.assertEqual(EJECUCIONES, [(0, f.uid, Zone.CEMENTERIO)])
        self.assertEqual(len(eventos(g, "habilidad_activada")), 1)
        self.assertEqual(eventos(g, "coste_accion")[0].datos["cartas"], [f.uid])

    def test_autocoste_desterrar_la_fuente(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_APOYO)
        set_activada(g, f, {"tipo": "accion", "accion": "desterrar", "fuente": True})
        self.activar(g, f)
        self.assertEqual(f.zona, Zone.DESTIERRO)
        self.assertEqual(len(EJECUCIONES), 1)

    def test_autocoste_barajar_la_fuente_en_juego_va_al_castillo_del_dueno(self):
        g = partida(3)
        relleno(g, 0, Zone.CASTILLO, 3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        set_activada(g, f, {"tipo": "accion", "accion": "barajar", "fuente": True})
        antes = len(g.state.jugadores[0].castillo)
        self.activar(g, f)
        self.assertEqual(f.zona, Zone.CASTILLO)
        self.assertIsNone(f.controller)
        self.assertEqual(len(g.state.jugadores[0].castillo), antes + 1)
        self.assertEqual(len(EJECUCIONES), 1)

    def test_autocoste_barajar_la_fuente_desde_la_mano(self):
        g = partida(3)
        relleno(g, 0, Zone.CASTILLO, 2)
        f = fuente_en(g, Zone.MANO)
        c = Coste(accion="barajar", fuente_propia=True)
        puede, motivo = puede_pagar_accion(g, 0, c, fuente=f)
        self.assertTrue(puede, motivo)
        pagar_accion(g, 0, c, fuente=f)
        self.assertEqual(f.zona, Zone.CASTILLO)

    def test_autocoste_pagar_la_fuente_oro_de_reserva_a_oro_pagado(self):
        g = partida(3)
        oro = colocar(g, 0, 227, Zone.RESERVA_ORO)
        set_activada(g, oro, {"tipo": "accion", "accion": "pagar", "fuente": True})
        self.activar(g, oro)
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(EJECUCIONES), 1)
        # Un Oro ya pagado no puede pagarse otra vez.
        puede, _ = puede_pagar_accion(
            g, 0, Coste(accion="pagar", fuente_propia=True), fuente=oro)
        self.assertFalse(puede)

    def test_autocoste_zona_de_la_fuente_decide_las_acciones_legales(self):
        g = partida(3)
        en_cem = fuente_en(g, Zone.CEMENTERIO)
        en_dest = fuente_en(g, Zone.DESTIERRO)
        en_cast = fuente_en(g, Zone.CASTILLO)
        en_mano = fuente_en(g, Zone.MANO)
        def ok(accion, f):
            return puede_pagar_accion(
                g, 0, Coste(accion=accion, fuente_propia=True), fuente=f)[0]
        self.assertFalse(ok("destruir", en_cem))      # solo en juego
        self.assertTrue(ok("desterrar", en_cem))      # «Desterrarlo de tu Cementerio»
        self.assertFalse(ok("desterrar", en_dest))
        self.assertFalse(ok("barajar", en_cast))
        self.assertTrue(ok("barajar", en_cem))
        self.assertTrue(ok("descartar", en_mano))
        self.assertFalse(ok("descartar", en_cem))
        self.assertTrue(ok("desterrar", en_mano))

    def test_autocoste_consulta_pura(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        antes = foto(g)
        for accion in ("destruir", "desterrar", "barajar"):
            puede_pagar_accion(
                g, 0, Coste(accion=accion, fuente_propia=True), fuente=f)
        self.assertEqual(foto(g), antes)

    def test_autocoste_indestructible_no_puede_pagar_destruir(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        f.flags |= 0  # sin cambios: se fuerza via el predicado del motor
        g.puede_destruir = lambda inst, fuente=None: False   # type: ignore
        set_activada(g, f, {"tipo": "accion", "accion": "destruir", "fuente": True})
        self.assertNotIn(Action.habilidad(f.uid), g.acciones_legales(0))
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f)
        self.assertEqual(foto(g), antes)
        self.assertEqual(EJECUCIONES, [])
        self.assertNotIn(CLAVE, f.habilidades_usadas)

    def test_autocoste_fuente_siendo_jugada_no_es_recurso(self):
        g = partida(3)
        f = fuente_en(g, Zone.MANO)
        f.jugandose = True
        puede, _ = puede_pagar_accion(
            g, 0, Coste(accion="desterrar", fuente_propia=True), fuente=f)
        self.assertFalse(puede)

    def test_autocoste_oro_sin_saldo_no_mueve_la_fuente(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        set_activada(g, f, {"tipo": "accion", "accion": "destruir",
                            "fuente": True, "oro": 1})
        self.assertNotIn(Action.habilidad(f.uid), g.acciones_legales(0))
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f)
        self.assertEqual(foto(g), antes)
        self.assertEqual(f.zona, Zone.LINEA_DEFENSA)

    def test_autocoste_oro_y_fuente_se_pagan_juntos(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(0)
        set_activada(g, f, {"tipo": "accion", "accion": "desterrar",
                            "fuente": True, "oro": 1})
        self.activar(g, f)
        self.assertEqual(f.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 1)

    def test_autocoste_seleccion_ajena_a_la_fuente_se_rechaza(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        otra = fuente_en(g, Zone.LINEA_ATAQUE)
        set_activada(g, f, {"tipo": "accion", "accion": "destruir", "fuente": True})
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f, otra.uid)
        self.assertEqual(foto(g), antes)

    def test_autocoste_fuente_de_otro_controlador_no_se_consume(self):
        g = partida(3)
        f = fuente_en(g, Zone.LINEA_DEFENSA, jugador=1)
        puede, _ = puede_pagar_accion(
            g, 0, Coste(accion="destruir", fuente_propia=True), fuente=f)
        self.assertFalse(puede)

    def test_autocoste_declaracion_invalida_se_rechaza(self):
        for d in (
            {"tipo": "accion", "accion": "destruir", "fuente": True, "n": 2},
            {"tipo": "accion", "accion": "destruir", "fuente": True,
             "filtro": "aliado"},
            {"tipo": "accion", "accion": "desterrar", "fuente": True,
             "zona": "Mano"},
            {"tipo": "accion", "accion": "pagar"},
            {"tipo": "accion", "accion": "botar", "fuente": True},
            {"tipo": "accion", "accion": "destruir", "fuente": "si"},
        ):
            with self.assertRaises(CosteNoPagable, msg=str(d)):
                coste_activacion_declarado(d)

    def test_autocoste_declarado_produce_coste_con_fuente_propia(self):
        c = coste_activacion_declarado(
            {"tipo": "accion", "accion": "desterrar", "fuente": True, "oro": 1})
        self.assertTrue(c.fuente_propia)
        self.assertEqual((c.accion, c.n, c.oro), ("desterrar", 1, 1))


class CosteDeclarado(Base):
    def test_descartar_con_alternativas_exige_y_ofrece_selecciones(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        a, b = relleno(g, 0, Zone.MANO, 2)
        set_activada(g, f, {"tipo": "accion", "accion": "descartar", "n": 1})
        legales = [x for x in g.acciones_legales(0)
                   if x.uid == f.uid and x.tipo.name == "ACTIVAR_HABILIDAD"]
        self.assertEqual(sorted(x.uids for x in legales),
                         sorted([(a.uid,), (b.uid,)]))
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f)            # ambigua sin seleccion
        self.assertEqual(foto(g), antes)
        self.activar(g, f, b.uid)
        self.assertEqual(b.zona, Zone.CEMENTERIO)
        self.assertEqual(a.zona, Zone.MANO)
        self.assertEqual(len(EJECUCIONES), 1)

    def test_descartar_con_una_unica_candidata_se_autoselecciona(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        (a,) = relleno(g, 0, Zone.MANO, 1)
        set_activada(g, f, {"tipo": "accion", "accion": "descartar"})
        self.assertIn(Action.habilidad(f.uid), g.acciones_legales(0))
        self.activar(g, f)
        self.assertEqual(a.zona, Zone.CEMENTERIO)

    def test_descartar_sin_cartas_no_se_ofrece_ni_se_acepta(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        set_activada(g, f, {"tipo": "accion", "accion": "descartar"})
        self.assertFalse([x for x in g.acciones_legales(0) if x.uid == f.uid])
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f)
        self.assertEqual(foto(g), antes)

    def test_seleccion_invalida_no_muta_ni_cobra(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        a, b = relleno(g, 0, Zone.MANO, 2)
        g.state.oro_de_prueba(0)
        set_activada(g, f, {"tipo": "accion", "accion": "descartar", "oro": 1})
        antes = foto(g)
        for mala in ((True,), (float(a.uid),), (str(a.uid),), (a.uid, a.uid),
                     (a.uid, b.uid), (9999,), ()):
            with self.assertRaises(GameError, msg=str(mala)):
                g.aplicar(Action.habilidad(f.uid, seleccion=mala))
            self.assertEqual(foto(g), antes, str(mala))
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 1)

    def test_descartar_con_oro_paga_ambos_componentes(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        a, b = relleno(g, 0, Zone.MANO, 2)
        g.state.oro_de_prueba(0)
        set_activada(g, f, {"tipo": "accion", "accion": "descartar", "oro": 1})
        self.activar(g, f, a.uid)
        self.assertEqual(a.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 1)

    def test_barajar_de_mano_como_coste(self):
        g = partida(5)
        relleno(g, 0, Zone.CASTILLO, 3)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        a, b = relleno(g, 0, Zone.MANO, 2)
        set_activada(g, f, {"tipo": "accion", "accion": "barajar", "n": 1})
        self.activar(g, f, a.uid)
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 4)

    def test_desterrar_de_mano_como_coste(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        a, b = relleno(g, 0, Zone.MANO, 2)
        set_activada(g, f, {"tipo": "accion", "accion": "desterrar", "zona": "Mano"})
        self.activar(g, f, b.uid)
        self.assertEqual(b.zona, Zone.DESTIERRO)
        self.assertEqual(a.zona, Zone.MANO)

    def test_destruir_otra_carta_como_coste(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        otro = fuente_en(g, Zone.LINEA_ATAQUE)
        otro2 = fuente_en(g, Zone.LINEA_APOYO)
        set_activada(g, f, {"tipo": "accion", "accion": "destruir", "n": 1,
                            "zona": "Línea de Apoyo"})
        self.assertIn(Action.habilidad(f.uid), g.acciones_legales(0))
        self.activar(g, f)
        self.assertEqual(otro2.zona, Zone.CEMENTERIO)
        self.assertEqual(otro.zona, Zone.LINEA_ATAQUE)

    def test_botar_como_coste_toma_el_tope_en_orden(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        cast = relleno(g, 0, Zone.CASTILLO, 4)
        set_activada(g, f, {"tipo": "accion", "accion": "botar", "n": 2})
        self.activar(g, f)
        self.assertEqual(uids(g.state.jugadores[0].cementerio), uids(cast[:2]))
        self.assertEqual(list(g.state.jugadores[0].castillo), cast[2:])
        self.assertEqual(len(EJECUCIONES), 1)

    def test_botar_sin_cartas_suficientes_es_impagable(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        relleno(g, 0, Zone.CASTILLO, 1)
        set_activada(g, f, {"tipo": "accion", "accion": "botar", "n": 2})
        self.assertFalse([x for x in g.acciones_legales(0) if x.uid == f.uid])
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f)
        self.assertEqual(foto(g), antes)

    def test_botar_hasta_vaciar_el_castillo_pierde_y_no_ejecuta(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        relleno(g, 0, Zone.CASTILLO, 2)
        set_activada(g, f, {"tipo": "accion", "accion": "botar", "n": 2})
        self.activar(g, f)
        self.assertEqual(g.state.ganador, 1)
        self.assertEqual(EJECUCIONES, [])

    def test_carta_jugandose_no_es_candidata_de_descartar(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        (a,) = relleno(g, 0, Zone.MANO, 1)
        a.jugandose = True
        set_activada(g, f, {"tipo": "accion", "accion": "descartar"})
        self.assertFalse([x for x in g.acciones_legales(0) if x.uid == f.uid])

    def test_n_cero_no_mueve_y_rechaza_seleccion_no_vacia(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        (a,) = relleno(g, 0, Zone.MANO, 1)
        set_activada(g, f, {"tipo": "accion", "accion": "descartar", "n": 0})
        antes = foto(g)
        with self.assertRaises(GameError):
            self.activar(g, f, a.uid)
        self.assertEqual(foto(g), antes)
        self.activar(g, f)
        self.assertEqual(a.zona, Zone.MANO)
        self.assertEqual(len(EJECUCIONES), 1)

    def test_filtro_nombrado_limita_las_candidatas(self):
        g = partida(5)
        f = fuente_en(g, Zone.LINEA_DEFENSA)
        aliado = relleno(g, 0, Zone.MANO, 1, CardType.ALIADO)[0]
        talisman = relleno(g, 0, Zone.MANO, 1, CardType.TALISMAN)[0]
        set_activada(g, f, {"tipo": "accion", "accion": "descartar",
                            "filtro": "aliado"})
        self.activar(g, f)       # una unica candidata legal: se autoselecciona
        self.assertEqual(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(talisman.zona, Zone.MANO)

    def test_deja_referencia_conserva_la_definicion_descartada(self):
        g = partida(5)
        (a,) = relleno(g, 0, Zone.MANO, 1)
        c = coste_activacion_declarado({
            "tipo": "accion", "accion": "descartar", "deja_referencia": True})
        pago = pagar_accion(g, 0, c)
        self.assertEqual(pago.referencia.id, a.def_id)

    def test_declaraciones_invalidas(self):
        malas = (
            {"tipo": "accion", "accion": "descartar", "x": 1},
            {"tipo": "accion", "accion": "descartar", "filtro": 3},
            {"tipo": "accion", "accion": "descartar", "filtro": "no_existe"},
            {"tipo": "accion", "accion": "descartar", "zona": "Cementerio"},
            {"tipo": "accion", "accion": "descartar", "zona": "ZonaX"},
            {"tipo": "accion", "accion": "descartar", "n": -1},
            {"tipo": "accion", "accion": "descartar", "oro": True},
            {"tipo": "accion", "accion": "botar", "deja_referencia": True},
            {"tipo": "accion", "accion": "desterrar", "deja_referencia": True},
            {"tipo": "accion", "accion": "invento"},
        )
        for d in malas:
            with self.assertRaises(CosteNoPagable, msg=str(d)):
                coste_activacion_declarado(d)


CLAVE_ETB = "etb:fixture_oleada1"


def set_etb(g, inst, coste):
    g.habilidades[inst.def_id] = {"programa": [{
        "evento": "etb", "clave": CLAVE_ETB, "opcional": True,
        "coste": coste, "op": "secuencia",
        "pasos": [{"op": "pagar_coste_disparador"}, {"v": VERBO}],
    }]}


def entrada_con_coste(g, coste, **kw):
    """Juega un Aliado de relleno cuyo ETB opcional declara ``coste``."""
    aliado = carta_neutra(g, 0, Zone.MANO)
    set_etb(g, aliado, coste)
    jugar_desde_mano(g, aliado)
    return aliado


def declarar(g, usar=True):
    assert g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores"
    g.aplicar(Action.elegir_cartas((-1,) if usar else ()))


class CosteDisparada(Base):
    def test_disparada_barajar_de_mano_pide_seleccion_y_paga(self):
        g = partida(7)
        relleno(g, 0, Zone.CASTILLO, 2)
        a, b = relleno(g, 0, Zone.MANO, 2, excluir_numeros=())
        aliado = entrada_con_coste(
            g, {"tipo": "accion", "accion": "barajar", "n": 1})
        declarar(g)
        e = g.elecciones[0]
        self.assertEqual(sorted(e.candidatos), sorted([a.uid, b.uid]))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.MANO)
        self.assertEqual(len(EJECUCIONES), 1)

    def test_disparada_desterrar_la_propia_fuente(self):
        g = partida(7)
        aliado = entrada_con_coste(
            g, {"tipo": "accion", "accion": "desterrar", "fuente": True})
        declarar(g)
        self.assertEqual(aliado.zona, Zone.DESTIERRO)
        self.assertEqual(len(EJECUCIONES), 1)
        self.assertEqual(EJECUCIONES[0][1], aliado.uid)

    def test_disparada_destruir_la_propia_fuente_opcional_omitida(self):
        g = partida(7)
        aliado = entrada_con_coste(
            g, {"tipo": "accion", "accion": "destruir", "fuente": True})
        declarar(g, usar=False)
        self.assertEqual(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(EJECUCIONES, [])

    def test_disparada_botar_toma_el_tope(self):
        g = partida(7)
        cast = relleno(g, 0, Zone.CASTILLO, 3)
        entrada_con_coste(g, {"tipo": "accion", "accion": "botar", "n": 2})
        declarar(g)
        self.assertEqual(uids(g.state.jugadores[0].cementerio), uids(cast[:2]))
        self.assertEqual(len(EJECUCIONES), 1)

    def test_disparada_destruir_otra_carta_elige_entre_candidatas(self):
        g = partida(7)
        x = fuente_en(g, Zone.LINEA_ATAQUE)
        y = fuente_en(g, Zone.LINEA_APOYO)
        entrada_con_coste(
            g, {"tipo": "accion", "accion": "destruir", "n": 1,
                "zona": "Línea de Apoyo"})
        declarar(g)
        # una sola candidata en Apoyo: se paga sin elegir
        self.assertFalse(g.elecciones)
        self.assertEqual(y.zona, Zone.CEMENTERIO)
        self.assertEqual(x.zona, Zone.LINEA_ATAQUE)

    def test_disparada_con_coste_impagable_no_es_declarable(self):
        g = partida(7)
        (aliado,) = relleno(g, 0, Zone.MANO, 1)
        set_etb(g, aliado, {"tipo": "accion", "accion": "barajar", "n": 1})
        jugar_desde_mano(g, aliado)          # mano vacia: no hay que barajar
        self.assertFalse(g.elecciones)
        self.assertEqual(EJECUCIONES, [])

    def test_disparada_declaracion_de_coste_invalida_falla_al_registrar(self):
        g = partida(7)
        (aliado,) = relleno(g, 0, Zone.MANO, 1)
        set_etb(g, aliado, {"tipo": "accion", "accion": "subir_x"})
        with self.assertRaises(GameError):
            jugar_desde_mano(g, aliado)


if __name__ == "__main__":
    unittest.main()
