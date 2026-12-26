"""Sublote F3-F de Onyria: 10 diseños únicos (11 fichas con variante Foil).

Cubre:
* 3052 Nodens (Aliado)
* 3134 / 3233 Tweedledum y Tweedledee (Aliado, base + Foil)
* 3279 Cleopatra VII (Aliado)
* 3314 Descubrir Disfraz (Talismán)
* 3328 Julio Verne (Talismán) — F1
* 3341 Jurado Descontento (Talismán)
* 3344 Zapatillas Rojas (Oro)
* 3352 Honor del Quijote (Talismán)
* 3362 Sancho Panza (Aliado) — F3
* 3370 Trofeo de Cazador (Oro) — F2
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ALIADO_C1 = 3022          # Sombrerero Loco (Aliado coste 1)
ALIADO_C2 = 3005          # Peter Pan (Aliado coste 2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado coste 3)
ALIADO_C4 = 3003          # Padre Dagon (Aliado coste 4)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
TALISMAN_C1 = 3384        # Ciempiés SP (Talismán coste 1)

FICHAS_F3F = (
    3052,
    3134, 3233,
    3279,
    3314,
    3328,
    3341,
    3344,
    3352,
    3362,
    3370,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _relleno_castillos(g, n=4):
    for _ in range(n):
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _colocar_aliado_listo(g, jugador, def_id, zona=Zone.LINEA_DEFENSA, turno_entrada=1):
    c = colocar_onyria(g, jugador, def_id, zona)
    c.turno_entrada_juego = turno_entrada
    return c


def _cerrar_ventanas(g, max_pasos=30):
    for _ in range(max_pasos):
        if not g.elecciones:
            break
        pend = g.elecciones[0]
        if pend.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _clave_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    return decls[idx].get("clave") if isinstance(idx, int) and 0 <= idx < len(decls) else None


def _activar(g, jugador, fuente, clave):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave
    ]
    assert acts, f"No se encontró activación {clave!r} para {fuente}"
    g.aplicar(acts[0])


def _buscar_aliado_coste(g, coste: int) -> int:
    for d in g.db.all():
        if d.tipo is CardType.ALIADO and d.coste_oro == coste:
            return int(d.numero)
    raise AssertionError(f"No hay Aliado de coste {coste}")


def _buscar_aliado_fuerza(g, fuerza: int, *, coste_max: int = 5) -> int:
    for d in g.db.all():
        if (d.tipo is CardType.ALIADO and d.fuerza == fuerza
                and d.coste_oro is not None and d.coste_oro <= coste_max):
            return int(d.numero)
    raise AssertionError(f"No hay Aliado de fuerza {fuerza}")


class TestCatalogoF3F(unittest.TestCase):
    def test_fichas_f3f_completas_en_catalogo(self):
        for cid in FICHAS_F3F:
            ent = entrada_de_onyria(cid)
            self.assertTrue(ent.get("completo"), f"#{cid} completo != True")
            self.assertTrue(ent.get("completo_carta"), f"#{cid} completo_carta != True")


class TestNodens(unittest.TestCase):
    """#3052 Nodens (Aliado)."""

    def test_c3052_etb_busca_y_juega_aliado_coste_2_o_mas_con_reduccion_1(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 3)  # 2 para Nodens + 1 para Aliado coste 2 reducido en 1
        nodens = colocar_onyria(g, P0, 3052, Zone.MANO)
        objetivo_c2 = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        _neutralizar(g, objetivo_c2)
        c1_descartado = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        _neutralizar(g, c1_descartado)

        g.aplicar(Action.jugar(nodens.uid))
        _cerrar_ventanas(g)
        if g.elecciones and g.elecciones[0].candidatos == (-1,):
            g.aplicar(Action.elegir_cartas([-1]))
            _cerrar_ventanas(g)
        # Elección de búsqueda: solo Aliado coste >= 2
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn(objetivo_c2.uid, pend.candidatos)
        self.assertNotIn(c1_descartado.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas([objetivo_c2.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(objetivo_c2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c3052_activada_intercambiar_control_mismo_o_menor_coste_1_por_turno(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        nodens = _colocar_aliado_listo(g, P0, 3052)
        propio_c2 = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, propio_c2)
        rival_c1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, rival_c1)
        rival_c2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, rival_c2)
        rival_c4 = _colocar_aliado_listo(g, P1, ALIADO_C4)
        _neutralizar(g, rival_c4)

        _activar(g, P0, nodens, "activada:nodens_intercambiar_control")
        # Paso 1: elegir carta propia (nodens y propio_c2 disponibles)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([propio_c2.uid]))
        # Paso 2: elegir carta oponente del mismo o menor coste (no rival_c4)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn(rival_c2.uid, pend.candidatos)
        self.assertIn(rival_c1.uid, pend.candidatos)
        self.assertNotIn(rival_c4.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas([rival_c2.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(propio_c2.controller, P1)
        self.assertEqual(rival_c2.controller, P0)
        # 1/turno: no puede volver a activarse este turno
        restantes = [
            a for a in activaciones_onyria(g, nodens, P0)
            if _clave_de(g, nodens, a) == "activada:nodens_intercambiar_control"
        ]
        self.assertEqual(restantes, [])


class TestTweedledumYTweedledee(unittest.TestCase):
    """#3134 / #3233 Tweedledum y Tweedledee (Aliado)."""

    def _verificar_etb_y_continua(self, cid: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        tw = colocar_onyria(g, P0, cid, Zone.MANO)
        buscable = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        _neutralizar(g, buscable)

        # Rival controla: 1 Aliado propio coste 3, 1 Aliado coste 0,
        # 1 Aliado ajeno (owner=P0, controller=P1), y 1 Oro sin coste impreso.
        aliado_rival = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, aliado_rival)
        fuerza_base = g.fuerza_efectiva(aliado_rival)

        c0_id = _buscar_aliado_coste(g, 0)
        aliado_c0 = _colocar_aliado_listo(g, P1, c0_id)
        _neutralizar(g, aliado_c0)

        ajeno = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, ajeno)
        g._ganar_control(ajeno, P1)

        oro_rival = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        _neutralizar(g, oro_rival)

        g.aplicar(Action.jugar(tw.uid))
        _cerrar_ventanas(g)
        if g.elecciones and g.elecciones[0].candidatos == (-1,):
            g.aplicar(Action.elegir_cartas([-1]))
            _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([buscable.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(buscable.zona, Zone.MANO)
        # Cuenta unión: aliado_c0 (coste 0) + ajeno (owner!=controller) = 2.
        # Oro sin coste impreso NO cuenta.
        self.assertEqual(g.fuerza_efectiva(aliado_rival), max(0, fuerza_base - 2))

        # Si el mismo aliado coste 0 además es ajeno, no se cuenta doble (es unión).
        ajeno_c0 = _colocar_aliado_listo(g, P0, c0_id)
        _neutralizar(g, ajeno_c0)
        g._ganar_control(ajeno_c0, P1)
        self.assertEqual(g.fuerza_efectiva(aliado_rival), max(0, fuerza_base - 3))

    def _verificar_continua_coste_0_o_ajenas(self, cid: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _colocar_aliado_listo(g, P0, cid)
        aliado_rival = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, aliado_rival)
        fuerza_base = g.fuerza_efectiva(aliado_rival)
        c0_id = _buscar_aliado_coste(g, 0)
        aliado_c0 = _colocar_aliado_listo(g, P1, c0_id)
        _neutralizar(g, aliado_c0)
        ajeno_c0 = _colocar_aliado_listo(g, P0, c0_id)
        _neutralizar(g, ajeno_c0)
        g._ganar_control(ajeno_c0, P1)
        oro_rival = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        _neutralizar(g, oro_rival)
        # Unión: aliado_c0 + ajeno_c0 (no doble) = 2; Oro sin coste no cuenta
        self.assertEqual(g.fuerza_efectiva(aliado_rival), max(0, fuerza_base - 2))

    def test_c3134_etb_busca_aliado_a_mano(self):
        self._verificar_etb_y_continua(3134)

    def test_c3134_continua_penaliza_aliados_oponentes_por_coste_0_o_ajenas(self):
        self._verificar_continua_coste_0_o_ajenas(3134)

    def test_c3233_variante_foil_etb_busca_aliado_a_mano(self):
        self._verificar_etb_y_continua(3233)

    def test_c3233_variante_foil_continua_penaliza_aliados_oponentes(self):
        self._verificar_continua_coste_0_o_ajenas(3233)


class TestCleopatraVII(unittest.TestCase):
    """#3279 Cleopatra VII (Aliado)."""

    def test_c3279_indestructible_y_etb_elegir_raza(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        cleo = colocar_onyria(g, P0, 3279, Zone.MANO)
        g.aplicar(Action.jugar(cleo.uid))
        _cerrar_ventanas(g)

        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn("Faerie", pend.opciones)
        g.aplicar(Action.elegir_opcion("Faerie"))
        _cerrar_ventanas(g)

        self.assertEqual(cleo.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(bool(C.keywords_con_auras(g, cleo) & K.KW_INDESTRUCTIBLE))
        raza, slug = g.raza_efectiva(cleo)
        self.assertEqual(raza, "Faerie")
        self.assertTrue(slug)

    def test_c3279_demas_aliados_inmunes_a_aliados_oponentes(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        cleo = _colocar_aliado_listo(g, P0, 3279)
        otro = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, otro)
        rival_fuente = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, rival_fuente)
        talisman_rival = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)

        self.assertFalse(g.puede_ser_afectado(otro, fuente=rival_fuente)[0])
        self.assertTrue(g.puede_ser_afectado(cleo, fuente=rival_fuente)[0])
        self.assertTrue(g.puede_ser_afectado(otro, fuente=talisman_rival)[0])

    def test_c3279_demas_aliados_no_bloqueables_por_mayor_fuerza(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _colocar_aliado_listo(g, P0, 3279)
        otro = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, otro)
        f_otro = g.fuerza_efectiva(otro)

        bloq_mayor = _colocar_aliado_listo(g, P1, _buscar_aliado_fuerza(g, f_otro + 2))
        _neutralizar(g, bloq_mayor)
        bloq_igual = _colocar_aliado_listo(g, P1, _buscar_aliado_fuerza(g, f_otro))
        _neutralizar(g, bloq_igual)

        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([otro.uid]))
        g.auto_avanzar()
        _cerrar_ventanas(g)
        self.assertEqual(g.state.tp, TP.DECLARAR_BLOQUEO)

        legales = g.acciones_legales(P1)
        pares_legales = {
            a.pares for a in legales if a.tipo is ActionType.DECLARAR_BLOQUEO
        }
        self.assertNotIn(((bloq_mayor.uid, otro.uid),), pares_legales)
        self.assertIn(((bloq_igual.uid, otro.uid),), pares_legales)
        with self.assertRaises(GameError):
            g.aplicar(Action.bloquear((bloq_mayor.uid, otro.uid)))
        g.aplicar(Action.bloquear((bloq_igual.uid, otro.uid)))


class TestDescubrirDisfraz(unittest.TestCase):
    """#3314 Descubrir Disfraz (Talismán)."""

    def test_c3314_busca_copia_en_castillo_juega_bajo_control_reducido_no_anulable_y_destierra(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 3)  # 2 para Descubrir Disfraz + 1 para copia coste 3 reducida en 2
        disfraz = colocar_onyria(g, P0, 3314, Zone.MANO)
        modelo_rival = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, modelo_rival)
        otro_mesa = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, otro_mesa)
        copia_en_castillo_rival = colocar_onyria(g, P1, ALIADO_C3, Zone.CASTILLO)
        _neutralizar(g, copia_en_castillo_rival)
        otro_castillo = colocar_onyria(g, P1, ALIADO_C1, Zone.CASTILLO)
        _neutralizar(g, otro_castillo)

        g.aplicar(Action.jugar(disfraz.uid))
        # El Castillo es declaracion publica A, antes del modelo y de D.
        self.assertTrue(g.elecciones)
        modo=g.elecciones[0]
        self.assertEqual(modo.parametro,"_modo_talisman")
        self.assertFalse(modo.privada)
        self.assertEqual(set(modo.opciones),{"castillo_propio","castillo_rival"})
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        self.assertTrue(g.elecciones)
        self.assertIn(modelo_rival.uid,g.elecciones[0].candidatos)
        self.assertNotIn(copia_en_castillo_rival.uid,g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas([modelo_rival.uid]))
        _cerrar_ventanas(g)
        # Buscar copia privada E solo en el Castillo declarado.
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertTrue(pend.privada)
        self.assertEqual(pend.dueno_castillo,P1)
        self.assertIn(copia_en_castillo_rival.uid, pend.candidatos)
        self.assertNotIn(otro_castillo.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas([copia_en_castillo_rival.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(disfraz.zona, Zone.DESTIERRO)
        self.assertEqual(copia_en_castillo_rival.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(copia_en_castillo_rival.controller, P0)
        self.assertIs(otro_castillo.zona,Zone.CASTILLO)
        self.assertIs(modelo_rival.zona,Zone.LINEA_DEFENSA)
        # Pagó 2 (Talismán) + 1 (copia coste 3 - 2 = 1) = 3 Oros
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c3314_activada_desde_mano_descartar_para_robar(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        disfraz = colocar_onyria(g, P0, 3314, Zone.MANO)
        tope = g.state.jugadores[P0].castillo[0]
        mano_antes = len(g.state.jugadores[P0].mano)

        _activar(g, P0, disfraz, "activada:descubrir_disfraz_descartar_robar")
        _cerrar_ventanas(g)

        self.assertEqual(disfraz.zona, Zone.CEMENTERIO)
        self.assertEqual(tope.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)


class TestJulioVerne(unittest.TestCase):
    """#3328 Julio Verne (Talismán — F1)."""

    def test_c3328_solo_desde_mano_pagando_coste_y_no_anulable(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        jv_cem = colocar_onyria(g, P0, 3328, Zone.CEMENTERIO)
        ok_cem, _ = g.puede_jugar_por_efecto(P0, jv_cem, sin_pagar_coste_impreso=False)
        self.assertFalse(ok_cem)

        jv_mano = colocar_onyria(g, P0, 3328, Zone.MANO)
        ok_gratis, _ = g.puede_jugar_por_efecto(P0, jv_mano, sin_pagar_coste_impreso=True)
        self.assertFalse(ok_gratis)
        ok_normal, _ = g.puede_jugar_carta(P0, jv_mano, sin_coste=False)
        self.assertTrue(ok_normal)
        self.assertIn("anular", entrada_de_onyria(3328).get("inmunidades", []))

    def test_c3328_sube_aliados_y_al_proximo_turno_juega_solo_los_que_sigan_en_mano_con_mas1(self):
        g = partida_onyria()
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 3)

        jv = colocar_onyria(g, P0, 3328, Zone.MANO)
        a1 = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, a1)
        f1_base = g.fuerza_efectiva(a1)
        a2 = _colocar_aliado_listo(g, P0, ALIADO_C3)
        _neutralizar(g, a2)

        g.aplicar(Action.jugar(jv.uid))
        _cerrar_ventanas(g)
        # Sube ambos Aliados a Mano
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([a1.uid, a2.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(a1.zona, Zone.MANO)
        self.assertEqual(a2.zona, Zone.MANO)

        # a2 sale de Mano antes del próximo turno de P0 (descartado)
        g.state.mover(a2, Zone.CEMENTERIO, razon="descarte_prueba")
        self.assertEqual(a2.zona, Zone.CEMENTERIO)

        # Avanzar al próximo turno propio de P0 (turno 4) y disparar comienzo_turno
        g.state.turno = 4
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.AGRUPACION
        g._disparar_ventana("comienzo_turno")
        _cerrar_ventanas(g)

        # a1 entra automáticamente sin pagar coste y con +1 Fuerza permanente
        self.assertEqual(a1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(a1), f1_base + 1)
        # a2 fue descartado silenciosamente (sigue en Cementerio)
        self.assertEqual(a2.zona, Zone.CEMENTERIO)


class TestJuradoDescontento(unittest.TestCase):
    """#3341 Jurado Descontento (Talismán)."""

    def test_c3341_modo1_baraja_ajenos_y_destierra_2x_por_jugador(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 1)
        jurado = colocar_onyria(g, P0, 3341, Zone.MANO)

        # P0 controla 2 ajenos (1 Aliado de P1 + 1 Tótem de P1) -> P0 destierra 4
        ajeno_p0_a = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, ajeno_p0_a)
        g._ganar_control(ajeno_p0_a, P0)
        ajeno_p0_t = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g, ajeno_p0_t)
        g._ganar_control(ajeno_p0_t, P0)

        # P1 controla 1 ajeno (1 Aliado de P0) -> P1 destierra 2
        ajeno_p1_a = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, ajeno_p1_a)
        g._ganar_control(ajeno_p1_a, P1)

        # Propio que NO es ajeno: no se baraja
        propio_p0 = _colocar_aliado_listo(g, P0, ALIADO_C3)
        _neutralizar(g, propio_p0)

        g.aplicar(Action.jugar(jurado.uid))
        # Elegir modo barajar_ajenos
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("barajar_ajenos"))
        _cerrar_ventanas(g)

        self.assertEqual(propio_p0.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 4)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)

    def test_c3341_modo2_desterrar_y_anular_totem_coste_3_o_menos(self):
        # Parte A: Desterrar Tótem coste <= 3 en juego
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 1)
        jurado = colocar_onyria(g, P0, 3341, Zone.MANO)
        totem_ok = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g, totem_ok)

        # No hay cartas ajenas controladas: solo el modo desterrar_totem
        # es legal y el motor puede capturarlo sin selector de modo.
        g.modo_ventana_respuesta = "siempre"
        g.aplicar(Action.jugar(jurado.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertEqual(set(g.elecciones[0].candidatos), {totem_ok.uid})
            g.aplicar(Action.elegir_cartas([totem_ok.uid]))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        m = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(m.uid, jurado.uid)
        self.assertEqual(m.coste_pagado, 1)
        self.assertEqual({(x["ref"], x["uid"]) for x in m.objetivos},
                         {("totem", totem_ok.uid)})
        self.assertEqual(totem_ok.zona, Zone.LINEA_APOYO)
        _cerrar_ventanas(g)
        self.assertEqual(totem_ok.zona, Zone.DESTIERRO)
        self.assertEqual(jurado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)

        # Parte B: Anular Tótem coste <= 3 en Paso D
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2)
        _oros(g2, P0, 2)
        _oros(g2, P1, 1)
        totem_jugado = colocar_onyria(g2, P0, TOTEM_C2, Zone.MANO)
        _neutralizar(g2, totem_jugado)
        jurado_resp = colocar_onyria(g2, P1, 3341, Zone.MANO)

        g2.aplicar(Action.jugar(totem_jugado.uid))
        self.assertTrue(g2.elecciones)
        self.assertEqual(g2.elecciones[0].jugador, P1)
        resp_acts = [
            a for a in g2.acciones_legales(P1)
            if a.tipo is ActionType.JUGAR_CARTA and a.uid == jurado_resp.uid
        ]
        self.assertTrue(resp_acts, "Jurado Descontento debe ofrecerse como respuesta a Tótem coste <= 3")
        g2.aplicar(resp_acts[0])
        _cerrar_ventanas(g2)
        self.assertEqual(totem_jugado.zona, Zone.CEMENTERIO)


class TestZapatillasRojas(unittest.TestCase):
    """#3344 Zapatillas Rojas (Oro)."""

    def test_c3344_etb_no_cancelable_nombra_coste_max_3_y_roba(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        tope = g.state.jugadores[P0].castillo[0]
        zapatillas = colocar_onyria(g, P0, 3344, Zone.MANO)
        nombre_c1 = def_de_onyria(ALIADO_C1).nombre
        nombre_c4 = def_de_onyria(ALIADO_C4).nombre
        nombre_oro = def_de_onyria(ORO_SIN).nombre

        self.assertTrue(entrada_de_onyria(3344)["programa"][0].get("no_cancelable"))
        g.aplicar(Action.oro(zapatillas.uid))
        _cerrar_ventanas(g)

        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn(nombre_c1, pend.opciones)
        self.assertNotIn(nombre_c4, pend.opciones)
        self.assertNotIn(nombre_oro, pend.opciones)
        g.aplicar(Action.elegir_opcion(nombre_c1))
        _cerrar_ventanas(g)
        self.assertEqual(tope.zona, Zone.MANO)

    def test_c3344_continua_tasa_habilidad_en_reserva_ambos_jugadores(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        zapatillas = colocar_onyria(g, P0, 3344, Zone.MANO)
        nombre_c1 = def_de_onyria(ALIADO_C1).nombre

        g.aplicar(Action.oro(zapatillas.uid))
        _cerrar_ventanas(g)
        g.aplicar(Action.elegir_opcion(nombre_c1))
        _cerrar_ventanas(g)

        copia_p0 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        copia_p1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        otra_p1 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        self.assertEqual(g.coste_tasa_habilidad(copia_p0, P0), 1)
        self.assertEqual(g.coste_tasa_habilidad(copia_p1, P1), 1)
        self.assertEqual(g.coste_tasa_habilidad(otra_p1, P1), 0)

        g.state.mover(zapatillas, Zone.ORO_PAGADO, razon="pago_prueba")
        self.assertEqual(g.coste_tasa_habilidad(copia_p0, P0), 0)
        self.assertEqual(g.coste_tasa_habilidad(copia_p1, P1), 0)


class TestHonorDelQuijote(unittest.TestCase):
    """#3352 Honor del Quijote (Talismán)."""

    def test_c3352_reduccion_variable_permite_pagar_y_barajar_o_pagar_0_sin_barajar(self):
        # Caso 1: Rival jugó 2 cartas; P0 elige reducir solo en 1 (paga 1 Oro) -> busca Y baraja
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        g.state.registrar_historial(P1, "jugada")
        g.state.registrar_historial(P1, "jugada")

        honor = colocar_onyria(g, P0, 3352, Zone.MANO)
        buscable = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        _neutralizar(g, buscable)
        objetivo_mesa = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, objetivo_mesa)

        g.aplicar(Action.jugar(honor.uid))
        # Elección de reducción opcional (0, 1 o 2)
        self.assertTrue(g.elecciones)
        self.assertEqual(set(g.elecciones[0].opciones), {"0", "1", "2"})
        g.aplicar(Action.elegir_opcion("1"))  # paga 1 Oro
        _cerrar_ventanas(g)
        # Busca carta coste >= 1
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([buscable.uid]))
        _cerrar_ventanas(g)
        # Como pagó 1 Oro (>= 1), baraja carta en juego coste <= 3
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([objetivo_mesa.uid]))
            _cerrar_ventanas(g)

        self.assertEqual(buscable.zona, Zone.MANO)
        self.assertEqual(objetivo_mesa.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 1)

        # Caso 2: Rival jugó 2 cartas; P0 elige reducir en 2 (paga 0 Oros) -> busca pero NO baraja
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2)
        _oros(g2, P0, 2)
        g2.state.registrar_historial(P1, "jugada")
        g2.state.registrar_historial(P1, "jugada")

        honor2 = colocar_onyria(g2, P0, 3352, Zone.MANO)
        buscable2 = colocar_onyria(g2, P0, ALIADO_C2, Zone.CASTILLO)
        _neutralizar(g2, buscable2)
        objetivo_mesa2 = _colocar_aliado_listo(g2, P1, ALIADO_C2)
        _neutralizar(g2, objetivo_mesa2)

        g2.aplicar(Action.jugar(honor2.uid))
        g2.aplicar(Action.elegir_opcion("2"))  # paga 0 Oros
        _cerrar_ventanas(g2)
        g2.aplicar(Action.elegir_cartas([buscable2.uid]))
        _cerrar_ventanas(g2)

        self.assertEqual(buscable2.zona, Zone.MANO)
        self.assertEqual(objetivo_mesa2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g2.state.jugadores[P0].reserva_oro), 2)


class TestSanchoPanza(unittest.TestCase):
    """#3362 Sancho Panza (Aliado — F3)."""

    def test_c3362_furia_y_etb_juega_coste_1_desde_mano_o_cementerio_sin_coste(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        sancho = colocar_onyria(g, P0, 3362, Zone.MANO)
        aliado1_cem = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        _neutralizar(g, aliado1_cem)

        g.aplicar(Action.jugar(sancho.uid))
        _cerrar_ventanas(g)
        if g.elecciones and g.elecciones[0].candidatos == (-1,):
            g.aplicar(Action.elegir_cartas([-1]))
            _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([aliado1_cem.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(sancho.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(bool(C.keywords_con_auras(g, sancho) & K.KW_FURIA))
        self.assertEqual(aliado1_cem.zona, Zone.LINEA_DEFENSA)

    def test_c3362_salida_roba_dos_cartas(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        sancho = _colocar_aliado_listo(g, P0, 3362)
        tope_1 = g.state.jugadores[P0].castillo[0]
        tope_2 = g.state.jugadores[P0].castillo[1]

        g.destruir_varias([sancho], razon="destruido_prueba")
        _cerrar_ventanas(g)
        self.assertEqual(tope_1.zona, Zone.MANO)
        self.assertEqual(tope_2.zona, Zone.MANO)

    def test_c3362_controla_bloqueo_oponente_al_atacar(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        sancho = _colocar_aliado_listo(g, P0, 3362)
        bloq_rival = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, bloq_rival)

        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([sancho.uid]))
        g.auto_avanzar()
        _cerrar_ventanas(g)

        self.assertEqual(g.state.tp, TP.DECLARAR_BLOQUEO)
        # P0 (controlador de Sancho Panza) es quien decide el Bloqueo, NO P1
        self.assertEqual(g.quien_decide(), P0)
        self.assertEqual(g.acciones_legales(P1), [])
        legales_p0 = g.acciones_legales(P0)
        pares = {a.pares for a in legales_p0 if a.tipo is ActionType.DECLARAR_BLOQUEO}
        self.assertIn(((bloq_rival.uid, sancho.uid),), pares)
        self.assertIn((), pares)

        # P0 elige forzar el bloqueo de bloq_rival sobre Sancho Panza
        g.aplicar(Action.bloquear((bloq_rival.uid, sancho.uid)))
        self.assertEqual(g.bloqueador_de(sancho.uid), bloq_rival.uid)


class TestTrofeoDeCazador(unittest.TestCase):
    """#3370 Trofeo de Cazador (Oro — F2)."""

    def test_c3370_etb_modal_buscar_oro_o_limitar_talisman_esta_vigilia(self):
        # Modo A: Buscar Oro en Castillo a Mano
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        oro_cast = g.state.jugadores[P0].castillo[0]
        trofeo = colocar_onyria(g, P0, 3370, Zone.MANO)

        g.aplicar(Action.oro(trofeo.uid))
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("buscar_oro"))
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([oro_cast.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(oro_cast.zona, Zone.MANO)

        # Modo B: Mostrar Mano con <= 1 Talismán -> rival limitado a 1 Talismán en esta Vigilia
        g2 = partida_onyria()
        _vigilia(g2, P0, turno=2)
        _relleno_castillos(g2)
        trofeo2 = colocar_onyria(g2, P0, 3370, Zone.MANO)
        colocar_onyria(g2, P0, TALISMAN_C1, Zone.MANO)  # 1 Talismán (<= 1)
        tal_rival = colocar_onyria(g2, P1, TALISMAN_C1, Zone.MANO)

        g2.aplicar(Action.oro(trofeo2.uid))
        g2.aplicar(Action.elegir_opcion("mostrar_mano"))
        _cerrar_ventanas(g2)

        # Rival aún puede jugar 1 Talismán, pero no un 2º en esta Vigilia
        self.assertEqual(
            C.limite_jugadas_por_tipo(g2, jugador=P1, tipo="talisman"), 1)
        self.assertIsNone(
            C.limite_jugadas_por_tipo(g2, jugador=P0, tipo="talisman"))
        self.assertIsNone(
            C.limite_jugadas_por_tipo(g2, jugador=P1, tipo="aliado"))
        g2.state.registrar_historial(P1, "jugada", inst=tal_rival)
        ok_2do, _ = C.puede_jugar_carta(g2, P1, tal_rival)
        self.assertFalse(ok_2do)

        # Al cerrar la Vigilia actual (pasar a Batalla), el límite caduca
        g2.state.tp = TP.GUERRA_TALISMANES
        self.assertIsNone(
            C.limite_jugadas_por_tipo(g2, jugador=P1, tipo="talisman"))

        # Caso negativo: con 2 Talismanes en Mano no se aplica límite
        g3 = partida_onyria()
        _vigilia(g3, P0, turno=2)
        _relleno_castillos(g3)
        trofeo3 = colocar_onyria(g3, P0, 3370, Zone.MANO)
        colocar_onyria(g3, P0, TALISMAN_C1, Zone.MANO)
        colocar_onyria(g3, P0, TALISMAN_C1, Zone.MANO)
        g3.aplicar(Action.oro(trofeo3.uid))
        g3.aplicar(Action.elegir_opcion("mostrar_mano"))
        _cerrar_ventanas(g3)
        self.assertIsNone(
            C.limite_jugadas_por_tipo(g3, jugador=P1, tipo="talisman"))

    def test_c3370_activada_desterrar_convierte_carta_mismo_tipo_sin_habilidad(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g)
        trofeo = colocar_onyria(g, P0, 3370, Zone.RESERVA_ORO)
        objetivo = _colocar_aliado_listo(g, P1, 3052)  # Nodens con habilidad

        _activar(g, P0, trofeo, "activada:trofeo_cazador_desterrar_convertir")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([objetivo.uid]))
        _cerrar_ventanas(g)

        self.assertEqual(trofeo.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.tipo_efectivo(objetivo), CardType.ALIADO)
        self.assertTrue(C.silenciada(g, objetivo))


if __name__ == "__main__":
    unittest.main()
