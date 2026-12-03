"""F4 oleada 3 / D.KWTEMP: estados temporales y palabras clave concedidas o
quitadas por efecto (contrato del motor).

Cubre: ``conceder_keyword`` con carta explicita (propia u oponente) y con
``No puede atacar`` / ``No puede bloquear`` temporales; ``quitar_keyword``
(prevalece sobre lo impreso, lo concedido y las auras: DAR 7.4); los estados
temporales de la copia ``no_sale`` (no puede salir del juego), ``debe_atacar``
e ``inmune_oponentes`` (verbo ``conceder_estado``); la entrada con palabras
clave (``GameState.registrar_keywords_al_entrar``); y la lectura unica
(``keywords_efectivas`` / ``estado_temporal``) como consulta PURA.
Las cartas conectadas estan en ``test_cartas_oleada3_kwtemp.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, TP, Zone, colocar, eventos, jugar_desde_mano,
    partida, relleno,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_ESTADO, estado_temporal, keywords_efectivas,
)
from myl.engine.game import GameError  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_INDESTRUCTIBLE, KW_NO_ATAQUE, KW_NO_BLOQUEA,
)

P0, P1 = 0, 1


def aliado(g, jugador, zona=Zone.LINEA_DEFENSA, *, flags=0):
    """Aliado real SIN programa de catalogo, con las palabras clave pedidas."""
    usados = {c.def_id for j in g.state.jugadores for c in j.todas()}
    for d in DB.all():
        if d.tipo is not CardType.ALIADO:
            continue
        # Al conectar cartas el pool "sin entrada" se agota: sirve cualquier
        # Aliado ya conectado SIN `programa` (entrar no dispara nada).
        if d.id in g.habilidades and "programa" in (g.habilidades.get(d.id) or {}):
            continue
        if d.fuerza is None or d.fuerza < 3 or d.raza == "Héroe":
            continue
        if flags and (d.texto_flags & flags) != flags:
            continue
        if not flags and d.texto_flags != 0:
            continue
        if d.id in usados:
            continue
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags)
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    raise AssertionError("no hay Aliado de relleno con esas condiciones")


def montar(seed=1):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    for j in (P0, P1):
        relleno(g, j, Zone.CASTILLO, 12)
    return g


def conceder(g, jugador, carta, keyword="furia", **kw):
    return E.aplicar(g, ["conceder_keyword"], jugador, carta=carta.uid,
                     keyword=keyword, **kw)


def estado(g, jugador, carta, nombre, **kw):
    return E.aplicar(g, ["conceder_estado"], jugador, carta=carta.uid,
                     estado=nombre, **kw)


class ConcederKeywordACarta(unittest.TestCase):
    def test_a_carta_propia_en_juego_por_uid(self):
        g = montar(1)
        x = aliado(g, P0)
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)
        conceder(g, P0, x)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)
        self.assertTrue(g.es_con_furia(x))
        self.assertEqual(eventos(g, "keyword_concedida")[-1].datos["cartas"],
                         [x.uid])

    def test_a_carta_del_oponente_por_uid(self):
        g = montar(2)
        y = aliado(g, P1)
        conceder(g, P0, y, "indestructible")
        self.assertTrue(keywords_efectivas(y) & KW_INDESTRUCTIBLE)

    def test_por_el_turno_vence_en_la_fase_final(self):
        g = montar(3)
        x = aliado(g, P0)
        conceder(g, P0, x, duracion="turno")
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_hasta_proximo_turno_vence_al_comenzar_el_turno_del_beneficiario(self):
        g = montar(4)
        x = aliado(g, P1)
        conceder(g, P0, x, duracion="proximo_turno")
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P1)      # no es su beneficiario
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_permanente_sobrevive_a_los_turnos_y_se_pierde_al_salir(self):
        g = montar(5)
        x = aliado(g, P0)
        conceder(g, P0, x, duracion="permanente")
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)
        g.state.mover(x, Zone.CEMENTERIO, razon="test")
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)

    def test_carta_fuera_del_juego_ajena_se_omite(self):
        g = montar(6)
        y = aliado(g, P1, Zone.MANO)
        conceder(g, P0, y)
        self.assertFalse(keywords_efectivas(y) & KW_FURIA)

    def test_carta_propia_del_cementerio_por_uid(self):
        g = montar(7)
        x = aliado(g, P0, Zone.CEMENTERIO)
        conceder(g, P0, x, "exhumar")
        self.assertTrue(g._tiene_exhumar(x))

    def test_keyword_desconocida_se_rechaza(self):
        g = montar(8)
        x = aliado(g, P0)
        r = conceder(g, P0, x, "volar")
        self.assertIn("conceder_keyword", r["errores"])

    def test_seleccion_del_oponente_con_de_rival(self):
        g = montar(9)
        aliado(g, P0)
        y = aliado(g, P1)
        E.aplicar(g, ["conceder_keyword"], P0, keyword="furia", n=1,
                  zona="en_juego", de="rival", filtro="aliado",
                  duracion="turno")
        self.assertTrue(keywords_efectivas(y) & KW_FURIA)

    def test_de_propio_sigue_siendo_el_defecto(self):
        g = montar(10)
        x = aliado(g, P0)
        aliado(g, P1)
        E.aplicar(g, ["conceder_keyword"], P0, keyword="furia", n=1,
                  zona="en_juego", filtro="aliado")
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)

    def test_una_carta_inmune_a_efectos_oponentes_no_la_recibe_del_oponente(self):
        g = montar(11)
        y = aliado(g, P1)
        estado(g, P1, y, "inmune_oponentes")
        fuente = colocar(g, P0, 214, Zone.ORO_PAGADO)       # fuente oponente
        E.aplicar(g, ["conceder_keyword"], P0, carta=y.uid, keyword="furia",
                  fuente=fuente)
        self.assertFalse(keywords_efectivas(y) & KW_FURIA)

    def test_una_carta_inmune_a_efectos_oponentes_si_la_recibe_de_su_dueno(self):
        g = montar(12)
        y = aliado(g, P1)
        estado(g, P1, y, "inmune_oponentes")
        fuente = colocar(g, P1, 214, Zone.ORO_PAGADO)
        E.aplicar(g, ["conceder_keyword"], P1, carta=y.uid, keyword="furia",
                  fuente=fuente)
        self.assertTrue(keywords_efectivas(y) & KW_FURIA)


class NoPuedeAtacarNiBloquearTemporales(unittest.TestCase):
    def test_no_puede_atacar_por_el_turno(self):
        g = montar(20)
        x = aliado(g, P0)
        x.turno_entrada_juego = 0
        self.assertIn(x, g.atacantes_posibles(P0))
        conceder(g, P0, x, "No puede atacar")
        self.assertTrue(keywords_efectivas(x) & KW_NO_ATAQUE)
        self.assertTrue(g.es_no_atacable(x))
        self.assertNotIn(x, g.atacantes_posibles(P0))
        g.state.expirar_efectos_fin_turno()
        self.assertIn(x, g.atacantes_posibles(P0))

    def test_no_puede_bloquear_hasta_tu_proximo_turno(self):
        g = montar(21)
        y = aliado(g, P1)
        conceder(g, P0, y, "No puede bloquear", duracion="proximo_turno")
        self.assertTrue(keywords_efectivas(y) & KW_NO_BLOQUEA)
        self.assertTrue(g.es_no_bloqueable(y))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertFalse(g.es_no_bloqueable(y))

    def test_la_furia_no_salta_el_no_puede_atacar_temporal(self):
        g = montar(22)
        x = aliado(g, P0)
        conceder(g, P0, x, "furia", duracion="permanente")
        conceder(g, P0, x, "No puede atacar")
        self.assertNotIn(x, g.atacantes_posibles(P0))


class QuitarKeyword(unittest.TestCase):
    def test_quita_una_keyword_impresa(self):
        g = montar(30)
        x = aliado(g, P0, flags=KW_FURIA)
        self.assertTrue(g.es_con_furia(x))
        E.aplicar(g, ["quitar_keyword"], P0, carta=x.uid, keyword="furia")
        self.assertFalse(g.es_con_furia(x))
        self.assertFalse(keywords_efectivas(x) & KW_FURIA)
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(g.es_con_furia(x))

    def test_prevalece_sobre_lo_concedido_en_cualquier_orden(self):
        g = montar(31)
        x = aliado(g, P0)
        E.aplicar(g, ["quitar_keyword"], P0, carta=x.uid, keyword="furia")
        conceder(g, P0, x, "furia")
        self.assertFalse(g.es_con_furia(x))
        y = aliado(g, P0)
        conceder(g, P0, y, "furia")
        E.aplicar(g, ["quitar_keyword"], P0, carta=y.uid, keyword="furia")
        self.assertFalse(g.es_con_furia(y))

    def test_prevalece_sobre_una_aura(self):
        # Espada del Juicio #043: el portador gana Imbloqueable (continua).
        g = montar(32)
        port = aliado(g, P0)
        espada = colocar(g, P0, 43, Zone.MANO)
        jugar_desde_mano(g, espada, port.uid)
        for _ in range(30):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertTrue(g.es_imbloqueable(port))
        E.aplicar(g, ["quitar_keyword"], P0, carta=port.uid,
                  keyword="imbloqueable")
        self.assertFalse(g.es_imbloqueable(port))
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(g.es_imbloqueable(port))

    def test_no_afecta_a_otra_copia(self):
        g = montar(33)
        x = aliado(g, P0, flags=KW_FURIA)
        z = aliado(g, P0, flags=KW_FURIA)
        E.aplicar(g, ["quitar_keyword"], P0, carta=x.uid, keyword="furia")
        self.assertTrue(g.es_con_furia(z))

    def test_se_pierde_al_salir_del_juego(self):
        g = montar(34)
        x = aliado(g, P0, flags=KW_FURIA)
        E.aplicar(g, ["quitar_keyword"], P0, carta=x.uid, keyword="furia",
                  duracion="permanente")
        g.state.mover(x, Zone.CEMENTERIO, razon="test")
        g.state.mover(x, Zone.MANO, razon="test")
        self.assertTrue(keywords_efectivas(x) & KW_FURIA)

    def test_una_carta_inmune_no_pierde_la_keyword_por_efecto_oponente(self):
        g = montar(35)
        y = aliado(g, P1, flags=KW_FURIA)
        estado(g, P1, y, "inmune_oponentes")
        fuente = colocar(g, P0, 214, Zone.ORO_PAGADO)
        E.aplicar(g, ["quitar_keyword"], P0, carta=y.uid, keyword="furia",
                  fuente=fuente)
        self.assertTrue(g.es_con_furia(y))

    def test_keyword_desconocida_se_rechaza(self):
        g = montar(36)
        x = aliado(g, P0)
        r = E.aplicar(g, ["quitar_keyword"], P0, carta=x.uid, keyword="volar")
        self.assertIn("quitar_keyword", r["errores"])


class EstadoNoPuedeSalirDelJuego(unittest.TestCase):
    def test_no_puede_salir_mientras_dure(self):
        g = montar(40)
        x = aliado(g, P0)
        self.assertTrue(g.state.puede_salir_del_juego(x))
        estado(g, P0, x, "no_sale", duracion="proximo_turno")
        self.assertTrue(estado_temporal(x, "no_sale"))
        self.assertFalse(g.state.puede_salir_del_juego(x))
        self.assertFalse(g.desterrar(x))
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(g.state.puede_salir_del_juego(x))

    def test_a_un_aliado_oponente(self):
        g = montar(41)
        y = aliado(g, P1)
        estado(g, P0, y, "no_sale", duracion="turno")
        self.assertFalse(g.state.puede_salir_del_juego(y))
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(g.state.puede_salir_del_juego(y))

    def test_el_silencio_no_lo_quita(self):
        g = montar(42)
        x = aliado(g, P0)
        estado(g, P0, x, "no_sale", duracion="turno")
        g.state.silenciar(x)
        self.assertFalse(g.state.puede_salir_del_juego(x))

    def test_no_se_puede_barajar_ni_destruir(self):
        g = montar(43)
        x = aliado(g, P0)
        estado(g, P0, x, "no_sale", duracion="turno")
        E.aplicar(g, ["barajar"], P0, carta=x.uid)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.destruir(x))
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)

    def test_fuera_del_juego_no_aplica(self):
        g = montar(45)
        x = aliado(g, P0)
        estado(g, P0, x, "no_sale", duracion="permanente")
        g.state.mover(x, Zone.MANO, razon="test")
        self.assertFalse(estado_temporal(x, "no_sale"))

    def test_dos_origenes_coexisten_y_vence_cada_uno_a_su_hora(self):
        g = montar(46)
        x = aliado(g, P0)
        estado(g, P0, x, "no_sale", duracion="turno")
        estado(g, P0, x, "no_sale", duracion="permanente")
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(g.state.puede_salir_del_juego(x))

    def test_estado_desconocido_o_duracion_invalida_se_rechazan(self):
        g = montar(47)
        x = aliado(g, P0)
        self.assertIn("conceder_estado", estado(g, P0, x, "volar")["errores"])
        self.assertIn("conceder_estado", estado(
            g, P0, x, "no_sale", duracion="siempre")["errores"])
        self.assertFalse(x.efectos_temporales)


class EstadoInmuneAEfectosOponentes(unittest.TestCase):
    def test_un_efecto_oponente_no_puede_afectarla(self):
        g = montar(50)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes")
        fuente_rival = colocar(g, P1, 214, Zone.ORO_PAGADO)
        ok, _ = g.puede_ser_afectado(x, fuente_rival, registrar=False)
        self.assertFalse(ok)

    def test_un_efecto_propio_si(self):
        g = montar(51)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes")
        fuente_propia = colocar(g, P0, 214, Zone.ORO_PAGADO)
        self.assertTrue(g.puede_ser_afectado(x, fuente_propia, registrar=False)[0])

    def test_sin_carta_de_por_medio_combate_o_regla_no_se_bloquea(self):
        g = montar(52)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes")
        self.assertTrue(g.puede_ser_afectado(x, None, registrar=False)[0])

    def test_se_mide_por_el_controlador_del_efecto_no_por_el_dueno(self):
        g = montar(53)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes")
        robada = colocar(g, P0, 214, Zone.ORO_PAGADO, controlador=P1)
        self.assertFalse(g.puede_ser_afectado(x, robada, registrar=False)[0])

    def test_destruir_y_desterrar_oponentes_se_bloquean(self):
        g = montar(54)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes")
        fuente_rival = colocar(g, P1, 214, Zone.ORO_PAGADO)
        self.assertFalse(g.destruir(x, fuente=fuente_rival))
        self.assertFalse(g.desterrar(x, fuente=fuente_rival))
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)

    def test_solo_por_el_turno(self):
        g = montar(55)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes", duracion="turno")
        g.state.expirar_efectos_fin_turno()
        fuente_rival = colocar(g, P1, 214, Zone.ORO_PAGADO)
        self.assertTrue(g.puede_ser_afectado(x, fuente_rival, registrar=False)[0])

    def test_fuera_del_juego_no_hay_proteccion(self):
        g = montar(56)
        x = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes", duracion="permanente")
        g.state.mover(x, Zone.CEMENTERIO, razon="test")
        fuente_rival = colocar(g, P1, 214, Zone.ORO_PAGADO)
        self.assertTrue(g.puede_ser_afectado(x, fuente_rival, registrar=False)[0])

    def test_pertenece_a_la_copia_y_no_a_otra(self):
        g = montar(57)
        x = aliado(g, P0)
        z = aliado(g, P0)
        estado(g, P0, x, "inmune_oponentes")
        fuente_rival = colocar(g, P1, 214, Zone.ORO_PAGADO)
        self.assertTrue(g.puede_ser_afectado(z, fuente_rival, registrar=False)[0])


class EstadoDebeAtacar(unittest.TestCase):
    def _batalla(self, seed, n=2):
        g = montar(seed)
        xs = [aliado(g, P0) for _ in range(n)]
        for x in xs:
            x.turno_entrada_juego = 0
        return g, xs

    def test_atacantes_obligados(self):
        g, (x, y) = self._batalla(60)
        self.assertEqual(g.atacantes_obligados(P0), [])
        estado(g, P0, x, "debe_atacar")
        self.assertEqual([c.uid for c in g.atacantes_obligados(P0)], [x.uid])

    def test_en_la_declaracion_debe_incluirse(self):
        g, (x, y) = self._batalla(61)
        estado(g, P0, x, "debe_atacar")
        g.state.tp = TP.DECLARAR_ATAQUE
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([y.uid]))
        g.aplicar(Action.atacar([x.uid]))
        self.assertEqual(g.atacantes, [x.uid])

    def test_las_acciones_legales_solo_ofrecen_ataques_con_el_obligado(self):
        g, (x, y) = self._batalla(62)
        estado(g, P0, x, "debe_atacar")
        g.state.tp = TP.DECLARAR_ATAQUE
        acciones = g.acciones_legales(P0)
        for a in acciones:
            self.assertIn(x.uid, a.uids)
        self.assertTrue(any(set(a.uids) == {x.uid, y.uid} for a in acciones))

    def test_al_cerrar_la_vigilia_la_batalla_exige_al_obligado(self):
        g, (x, y) = self._batalla(63)
        estado(g, P0, x, "debe_atacar")
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action(next(a.tipo for a in g.acciones_legales(P0)
                              if a.tipo.name == "OMITIR_BATALLA")))
        for _ in range(10):
            if g.state.tp is TP.DECLARAR_ATAQUE:
                break
            g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_ATAQUE)
        for a in g.acciones_legales(P0):
            self.assertIn(x.uid, a.uids)

    def test_si_no_puede_atacar_no_esta_obligado(self):
        g, (x, y) = self._batalla(64)
        estado(g, P0, x, "debe_atacar")
        conceder(g, P0, x, "No puede atacar")
        self.assertEqual(g.atacantes_obligados(P0), [])
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertTrue(g.acciones_legales(P0))
        for a in g.acciones_legales(P0):
            self.assertNotIn(x.uid, a.uids)

    def test_recien_entrado_sin_furia_no_esta_obligado(self):
        g, (x, y) = self._batalla(65)
        x.turno_entrada_juego = g.state.turno
        estado(g, P0, x, "debe_atacar")
        self.assertEqual(g.atacantes_obligados(P0), [])

    def test_vence_con_su_duracion(self):
        g, (x, y) = self._batalla(66)
        estado(g, P0, x, "debe_atacar", duracion="turno")
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.atacantes_obligados(P0), [])

    def test_solo_obliga_en_el_turno_de_su_controlador(self):
        g, (x, y) = self._batalla(67)
        estado(g, P0, x, "debe_atacar", duracion="permanente")
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(g.atacantes_obligados(P1), [])

    def test_con_dos_obligados_hay_que_incluirlos_a_ambos(self):
        g, (x, y, z) = self._batalla(68, 3)
        estado(g, P0, x, "debe_atacar")
        estado(g, P0, y, "debe_atacar")
        g.state.tp = TP.DECLARAR_ATAQUE
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([x.uid]))


class EntradaConKeywords(unittest.TestCase):
    def test_la_carta_entra_en_juego_con_la_keyword(self):
        g = montar(70)
        c = aliado(g, P0, Zone.MANO)
        g.state.registrar_keywords_al_entrar(c.uid, KW_FURIA, fuente=None)
        g.state.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        self.assertTrue(keywords_efectivas(c) & KW_FURIA)
        self.assertTrue(g.es_con_furia(c))

    def test_solo_la_carta_registrada_y_una_vez(self):
        g = montar(71)
        c = aliado(g, P0, Zone.MANO)
        otra = aliado(g, P0, Zone.MANO)
        g.state.registrar_keywords_al_entrar(c.uid, KW_FURIA, fuente=None)
        g.state.mover(otra, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        self.assertFalse(keywords_efectivas(otra) & KW_FURIA)
        g.state.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        self.assertTrue(keywords_efectivas(c) & KW_FURIA)
        g.state.mover(c, Zone.CEMENTERIO, razon="test")
        g.state.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        self.assertFalse(keywords_efectivas(c) & KW_FURIA)

    def test_si_la_carta_no_entra_el_registro_se_descarta(self):
        g = montar(72)
        c = aliado(g, P0, Zone.MANO)
        g.state.registrar_keywords_al_entrar(c.uid, KW_FURIA, fuente=None)
        g.state.mover(c, Zone.CEMENTERIO, razon="anulada")
        g.state.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        self.assertFalse(keywords_efectivas(c) & KW_FURIA)

    def test_es_visible_antes_del_etb(self):
        g = montar(73)
        visto = []
        c = aliado(g, P0, Zone.MANO)
        g.state.registrar_keywords_al_entrar(c.uid, KW_FURIA, fuente=None)
        g.state._callback_entrada_juego = (
            lambda inst: visto.append(bool(keywords_efectivas(inst) & KW_FURIA)))
        g.state.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=P0)
        self.assertEqual(visto, [True])


class LecturaUnicaYPureza(unittest.TestCase):
    def test_estado_temporal_sin_efectos_es_falso(self):
        g = montar(80)
        x = aliado(g, P0)
        for e in ("no_sale", "debe_atacar", "inmune_oponentes"):
            self.assertFalse(estado_temporal(x, e))

    def test_las_consultas_son_puras(self):
        g = montar(81)
        x = aliado(g, P0)
        x.turno_entrada_juego = 0
        estado(g, P0, x, "no_sale")
        estado(g, P0, x, "inmune_oponentes")
        estado(g, P0, x, "debe_atacar")
        fuente = colocar(g, P1, 214, Zone.ORO_PAGADO)
        n = len(g.state.log.events)
        for _ in range(3):
            keywords_efectivas(x)
            estado_temporal(x, "no_sale")
            g.state.puede_salir_del_juego(x)
            g.puede_ser_afectado(x, fuente, registrar=False)
            g.atacantes_obligados(P0)
            g.acciones_legales(P0)
        self.assertEqual(len(g.state.log.events), n)

    def test_el_estado_es_un_efecto_de_instancia_con_clave_propia(self):
        g = montar(82)
        x = aliado(g, P0)
        estado(g, P0, x, "no_sale")
        self.assertEqual([e.clave for e in x.efectos_temporales],
                         [EFECTO_ESTADO])


class ContratoDeDatos(unittest.TestCase):
    """Validaciones de formato (puras) y la condicion ``fuente_en_zona``."""

    def test_validacion_de_los_verbos_con_objetivo_del_paso_a(self):
        from myl.engine.game import Game
        Game._validar_kwtemp("conceder_keyword",
                             {"keyword": "furia", "duracion": "permanente"})
        Game._validar_kwtemp("quitar_keyword", {"keyword": "No puede atacar"})
        Game._validar_kwtemp("conceder_estado", {"estado": "debe_atacar"})
        for verbo, params in (
                ("conceder_keyword", {"keyword": "volar"}),
                ("quitar_keyword", {"keyword": "furia", "duracion": "ya"}),
                ("conceder_estado", {"estado": "volar"}),
                ("conceder_estado", {"estado": "no_sale", "duracion": "ya"})):
            with self.assertRaises(GameError):
                Game._validar_kwtemp(verbo, params)

    def test_buscar_no_anulable_y_con_keywords_exigen_destino_jugar(self):
        g = montar(90)
        r = E.aplicar(g, ["buscar"], P0, n=1, destino="mano",
                      no_anulable=True)
        self.assertIn("buscar", r["errores"])
        r = E.aplicar(g, ["buscar"], P0, n=1, destino="mano",
                      con_keywords=["furia"])
        self.assertIn("buscar", r["errores"])

    def test_condicion_fuente_en_zona(self):
        from myl.engine import condiciones as COND
        g = montar(91)
        oro = colocar(g, P0, 214, Zone.RESERVA_ORO)
        cond = {"tipo": "fuente_en_zona", "zonas": ["reserva_oro"]}
        COND.validar(cond)
        self.assertTrue(COND.evaluar(g, P0, cond, fuente=oro))
        g.state.mover(oro, Zone.ORO_PAGADO, razon="test")
        self.assertFalse(COND.evaluar(g, P0, cond, fuente=oro))
        self.assertTrue(COND.evaluar(
            g, P0, {**cond, "negar": True}, fuente=oro))
        for mala in ({"tipo": "fuente_en_zona"},
                     {"tipo": "fuente_en_zona", "zonas": []},
                     {"tipo": "fuente_en_zona", "zonas": ["luna"]}):
            with self.assertRaises(ValueError):
                COND.validar(mala)


if __name__ == "__main__":
    unittest.main(verbosity=1)
