"""F3 etapa 8C-4: aplicación de ECL-025 (prevenir, etapa 8C).

Criterio: ``Documentacion/jugabilidad/F3_adopciones.md`` («Adopciones de
ECL-025») y el dictamen ``ECL-025_prevenir_8c.md``. Un grupo de pruebas por
punto del encargo:

  * P5   #136 en el turno rival: «si atacaste en tu anterior turno» lee el
         último turno PROPIO completo (CP-086).
  * P7   ``poner_en_castillo`` de una carta en juego es salir del juego
         (CP-079); Subir elegido en E y mirar/buscar tras un «Luego» no.
  * P6   U6: una carta no Oro convertida en Oro no tiene coste (CP-044).
  * P1   U1: la carta buscada «como un Oro sin habilidad» entra con sus
         características de ORIGEN para las disparadas de otras cartas; su
         ETB propio no se dispara (CP-087).
  * P2   U2: el límite de la activada de Duelo Espacial es por jugador y por
         nombre (#278/#295).
  * P4   #228: las partes del anulador ligadas a la anulación fallan; la
         prevención de cancelar solo cubre Aliados/Tótems en juego (CP-084).
  * P3   U3: ``afectar_jugador`` (#280 modo 2) cubre mirar/buscar en el
         Castillo y otras acciones obligadas sobre la Mano (CP-083).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, TP, Zone, colocar, definicion_libre, eventos,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, foto, montar, quitar_oro_de_prueba,
)
from myl.engine import condiciones as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from tests.test_buscar_jugar_talismanes import poner  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    activar, cerrar, en_mesa, oro_real,
)
from tests.test_prevenir import (  # noqa: E402
    jugar_y_responder, pasar_ventanas, ventana,
)
from tests.test_prevenir_8c2 import (  # noqa: E402
    anulador, buscar_a_oro, buscar_y_elegir, cancelador,
    convertir_perm, elegir_si_hay, ofrecida, prevenidor, talisman_fixture,
    talisman_libre, totem_con_activada,
)
from tests.test_prevenir_evento import (  # noqa: E402
    efecto_con, jinete, partida, prevenir_dano, prevenir_evento,
)
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests import test_respuestas_modos as RM  # noqa: E402

P0, P1 = 0, 1


def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def turno_del_rival(g, jugador_activo=P1):
    """Pasa el turno en curso a ``jugador_activo`` (Guerra de Talismanes)."""
    g.state.turno_de = g.state.activo = jugador_activo
    g.state.inactivo = 1 - jugador_activo
    g.state.tp = TP.GUERRA_TALISMANES
    g.state.prioridad = 1 - jugador_activo


# ======================================================================
# P5 · #136 «Si atacaste en tu anterior turno» en el turno del rival
# ======================================================================
class P5Ataque136(unittest.TestCase):
    def _g(self, seed=31):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def test_en_tu_turno_lee_el_turno_propio_anterior(self):
        g = self._g()
        j = g.state.jugadores[P0]
        j.ataco_turno_anterior, j.ataco_este_turno = True, False
        self.assertTrue(g.state.ataco_en_turno_propio_anterior(P0))
        j.ataco_turno_anterior, j.ataco_este_turno = False, True
        self.assertFalse(g.state.ataco_en_turno_propio_anterior(P0))

    def test_en_el_turno_del_rival_lee_el_ultimo_turno_propio(self):
        g = self._g()
        j = g.state.jugadores[P0]
        turno_del_rival(g)
        j.ataco_turno_anterior, j.ataco_este_turno = False, True
        self.assertTrue(g.state.ataco_en_turno_propio_anterior(P0))
        j.ataco_turno_anterior, j.ataco_este_turno = True, False
        self.assertFalse(g.state.ataco_en_turno_propio_anterior(P0))

    def test_la_condicion_lee_el_turno_correcto_en_ambos_turnos(self):
        g = self._g()
        cond = {"tipo": "ataco_turno_anterior"}
        j = g.state.jugadores[P0]
        j.ataco_este_turno = True            # atacaste en tu último turno
        # Turno rival: ese ES tu anterior turno.
        turno_del_rival(g)
        self.assertTrue(C.evaluar(g, P0, cond))
        # Empieza tu turno: se desplaza al «anterior».
        g.state.turno_de = g.state.activo = P0
        g.state.registrar_inicio_turno_oro_virtual(P0)
        self.assertTrue(C.evaluar(g, P0, cond))
        j.ataco_este_turno = False           # en este turno no atacas (aún)
        self.assertTrue(C.evaluar(g, P0, cond))
        # Turno rival siguiente: tu último turno propio no atacó.
        turno_del_rival(g)
        self.assertFalse(C.evaluar(g, P0, cond))

    def test_el_rival_no_cuenta_los_ataques_ajenos(self):
        g = self._g()
        g.state.jugadores[P0].ataco_este_turno = True
        turno_del_rival(g)
        self.assertFalse(C.evaluar(g, P1, {"tipo": "ataco_turno_anterior"}))

    def test_consulta_pura(self):
        g = self._g()
        turno_del_rival(g)
        antes = foto(g)
        g.state.ataco_en_turno_propio_anterior(P0)
        C.evaluar(g, P0, {"tipo": "ataco_turno_anterior"})
        self.assertEqual(foto(g), antes)

    def _travesia(self, g, atacaste):
        a0 = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P1, a0)
        x = en_mesa(g, P0, 136, Zone.MANO)
        oro_real(g, P0, 2)
        an, pv = anulador(g, P1), prevenidor(g, P1)
        turno_del_rival(g)
        g.state.jugadores[P0].ataco_este_turno = atacaste
        g.state.jugadores[P0].ataco_turno_anterior = not atacaste
        self.assertIn(Action.jugar(x.uid), g.acciones_legales(P0))
        g.aplicar(Action.jugar(x.uid))
        return x, an, pv

    def test_c136_jugada_en_el_turno_rival_tras_atacar_no_se_anula_ni_previene(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        x, an, pv = self._travesia(g, atacaste=True)
        self.assertFalse(ofrecida(g, an))
        self.assertFalse(ofrecida(g, pv))
        self.assertEqual(len(cp(g, "CP-086")), 1)

    def test_c136_jugada_en_el_turno_rival_sin_haber_atacado_si_se_anula(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        x, an, pv = self._travesia(g, atacaste=False)
        self.assertTrue(ofrecida(g, an))
        self.assertTrue(ofrecida(g, pv))
        self.assertEqual(cp(g, "CP-086"), [])


# ======================================================================
# P7 · poner_en_castillo de una carta en juego es salir del juego (CP-079)
# ======================================================================
class P7PonerEnCastillo(unittest.TestCase):
    def _poner(self, j, posicion="tope"):
        return {"v": "poner_en_castillo",
                "params": {"uid": j.uid, "posicion": posicion}}

    def test_acciones_previstas_preve_salir_del_juego(self):
        game = partida(98501, "siempre")
        j = jinete(game, P1)
        x = efecto_con(game, P0, [self._poner(j)])
        game.aplicar(Action.jugar(x.uid))
        previstas = game.acciones_previstas(game.en_curso[-1])
        self.assertIn(("salir_del_juego", (j.uid,)),
                      [(p["evento"], tuple(o.uid for o in p["objetos"]))
                       for p in previstas])

    def test_salir_del_juego_previene_poner_en_el_castillo(self):
        game = partida(98502)
        j = jinete(game, P1)
        x = efecto_con(game, P0, [self._poner(j)])
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        game.aplicar(Action.jugar(x.uid))
        self.assertIn(Action.jugar(p.uid), game.acciones_legales(P1))
        game.aplicar(Action.jugar(p.uid))
        if game.elecciones and game.elecciones[0].tipo.value == "cartas":
            game.aplicar(Action.elegir_cartas([j.uid]))
        pasar_ventanas(game)
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)
        prev = eventos(game, "accion_prevenida")
        self.assertEqual([e.datos["evento"] for e in prev], ["salir_del_juego"])

    def test_sin_prevencion_la_carta_va_al_castillo(self):
        game = partida(98503)
        j = jinete(game, P1)
        x = efecto_con(game, P0, [self._poner(j, "fondo")])
        jugar_y_responder(game, x, None)
        self.assertIs(j.zona, Zone.CASTILLO)
        self.assertEqual(list(game.state.jugadores[P1].castillo)[-1].uid, j.uid)

    def test_poner_en_castillo_de_una_carta_fuera_del_juego_no_es_salir(self):
        game = partida(98505, "siempre")
        d = O.def_limpia(game, CardType.ALIADO, 1)
        c = poner(game, d, P1, Zone.MANO)
        x = efecto_con(game, P0, [self._poner(c)])
        game.aplicar(Action.jugar(x.uid))
        evs = [p["evento"] for p in game.acciones_previstas(game.en_curso[-1])]
        self.assertNotIn("salir_del_juego", evs)

    def test_subir_elegido_en_el_paso_e_no_se_preve(self):
        """Sin cambio (ECL-025): el objeto elegido en E no es cierto en D."""
        game = partida(98506, "siempre")
        jinete(game, P1)
        x = efecto_con(game, P0, [{"v": "subir", "params": {
            "n": 1, "origen": "linea_defensa", "a": "rival"}}])
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        game.aplicar(Action.jugar(x.uid))
        evs = [q["evento"] for q in game.acciones_previstas(game.en_curso[-1])]
        self.assertNotIn("salir_del_juego", evs)
        self.assertNotIn(Action.jugar(p.uid), game.acciones_legales(P1))

    def test_mirar_tras_un_luego_no_se_preve(self):
        """Sin cambio (DAR 08:347-348): nada posterior a un «Luego»."""
        from tests.test_paso_d_disparadas import (
            aliado_etb, declaracion_etb, jugar_aliado,
        )
        game = partida(98507, "siempre")
        prevenir_evento(game, P1, "mirar_mano")
        a = aliado_etb(game, P0, declaracion_etb([{
            "op": "luego", "verbos_1": ["robar"], "verbos_2": ["mirar"],
            "n": 1, "zona": "mano", "de": "rival", "todas": True}],
            "fix:etb_ecl025"))
        jugar_aliado(game, a)
        self.assertIsNotNone(ventana(game))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])


# ======================================================================
# P6 · U6: una carta no Oro convertida en Oro no tiene coste (CP-044)
# ======================================================================
class P6ConvertidaEnOroSinCoste(unittest.TestCase):
    def _g(self):
        g = montar(61)
        quitar_oro_de_prueba(g)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g, a

    def test_definicion_efectiva_de_la_convertida_en_oro_no_tiene_coste(self):
        g, a = self._g()
        self.assertEqual(g.state.definicion_efectiva(a).coste_oro, 1)
        convertir_perm(g, P1, a, a="oro")
        self.assertIs(g.state.tipo_efectivo(a), CardType.ORO)
        self.assertIsNone(g.state.definicion_efectiva(a).coste_oro)

    def test_los_filtros_de_coste_no_la_cuentan(self):
        g, a = self._g()
        convertir_perm(g, P1, a, a="oro")
        d = g.state.definicion_efectiva(a)
        ctx = F.Contexto(game=g, instancia=a)
        self.assertFalse(F.coste_max(2)(d, ctx))
        self.assertFalse(F.coste_exacto(1)(d, ctx))
        self.assertFalse(F.coste_min(0)(d, ctx))
        self.assertFalse(g.pasa_filtro_coste(
            F.filtro_por_nombre("coste_2_o_menos"), a, F.Contexto()))
        self.assertIsNone(g.coste_en_juego(a))

    def test_sin_convertir_conserva_su_coste(self):
        g, a = self._g()
        d = g.state.definicion_efectiva(a)
        self.assertTrue(F.coste_max(2)(d, F.Contexto(game=g, instancia=a)))
        self.assertEqual(g.coste_en_juego(a), 1)

    def test_convertida_en_tipo_no_oro_conserva_el_coste(self):
        g, a = self._g()
        convertir_perm(g, P1, a, a="totem")
        self.assertEqual(g.state.definicion_efectiva(a).coste_oro, 1)

    def test_formula_coste_de_una_carta_convertida_en_oro_es_cero(self):
        g, a = self._g()
        convertir_perm(g, P1, a, a="oro")
        n = E._resolver_cantidad_dinamica(
            g, P0, {"tipo": "coste_carta", "uid": a.uid}, {})
        self.assertEqual(n, 0)

    def test_la_conversion_se_pierde_al_salir_y_recupera_el_coste(self):
        g, a = self._g()
        convertir_perm(g, P1, a, a="oro")
        g.state.mover(a, Zone.CEMENTERIO)
        self.assertEqual(g.state.definicion_efectiva(a).coste_oro, 1)

    def test_c192_baraja_de_coste_2_o_menos_no_ofrece_la_convertida_en_oro(self):
        """#192 modo barajar: «Baraja una carta de coste 2 o menos»; la carta
        convertida en Oro no tiene coste, así que no es candidata."""
        g, a = self._g()
        convertir_perm(g, P1, a, a="oro")
        otra = aliado(g, P1, 2, Zone.LINEA_DEFENSA)
        pred = F.filtro_por_nombre("coste_2_o_menos")
        cands = [c for c in (a, otra)
                 if g.pasa_filtro_coste(pred, c, F.Contexto())]
        self.assertEqual(cands, [otra])


# ======================================================================
# P1 · U1: entrada convertida con características de origen (CP-087)
# ======================================================================
class P1EntradaConvertida(unittest.TestCase):
    def _g(self, seed=3):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def _observador(self, g, tipo):
        obs = en_mesa(g, P0, 1, Zone.LINEA_DEFENSA)
        g.habilidades[obs.def_id] = {"programa": [{
            "evento": "entrada", "clave": "entrada:ecl025_" + tipo,
            "frecuencia_entrada": "por_carta", "tipos_entrada": [tipo],
            "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(obs)
        return obs

    def _buscar(self, g, a):
        x = talisman_fixture(g, P0, buscar_a_oro())
        antes = len(g.state.jugadores[P0].mano) - 1     # sin el Talismán
        buscar_y_elegir(g, x, "cementerio_propio", a)
        return len(g.state.jugadores[P0].mano) - antes

    def test_el_observador_de_oro_no_la_ve_como_oro(self):
        g = self._g()
        self._observador(g, "Oro")
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        self.assertEqual(self._buscar(g, a), 0)
        self.assertIs(g.state.tipo_efectivo(a), CardType.ORO)

    def test_el_observador_de_aliado_la_ve_con_su_tipo_de_origen(self):
        g = self._g()
        self._observador(g, "Aliado")
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        self.assertEqual(self._buscar(g, a), 1)

    def test_su_propio_etb_no_se_dispara(self):
        g = self._g(2)
        a = aliado(g, P0, 2, Zone.CEMENTERIO)
        g.habilidades[a.def_id] = {"programa": [{
            "evento": "etb", "clave": "etb:ecl025", "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(a)
        self.assertEqual(self._buscar(g, a), 0)
        self.assertEqual(eventos(g, "etb_efecto"), [])

    def test_sin_convertir_el_etb_propio_si_se_dispara(self):
        g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        g.habilidades[a.def_id] = {"programa": [{
            "evento": "etb", "clave": "etb:ecl025b", "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(a)
        x = talisman_fixture(g, P0, buscar_a_oro(convertir=False))
        antes = len(g.state.jugadores[P0].mano) - 1
        buscar_y_elegir(g, x, "cementerio_propio", a)
        self.assertEqual(len(g.state.jugadores[P0].mano) - antes, 1)

    def test_el_tipo_efectivo_en_juego_sigue_siendo_oro_sin_habilidad(self):
        g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        self._buscar(g, a)
        self.assertEqual(g.state.definicion_efectiva(a).habilidad.strip(), "")
        self.assertIn(a, g.state.jugadores[P0].oro_pagado)


# ======================================================================
# P2 · U2: límite de Duelo Espacial por jugador y por nombre
# ======================================================================
class P2LimitePorNombre(unittest.TestCase):
    def _g(self):
        g = montar(21)
        quitar_oro_de_prueba(g)
        return g

    def test_278_y_295_comparten_el_uso(self):
        g = self._g()
        c1 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        c2 = en_mesa(g, P0, 295, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c1)[0])
        cerrar(g)
        self.assertEqual(activar(g, P0, c2), [])
        self.assertEqual(activar(g, P0, c1), [])

    def test_dos_copias_del_mismo_numero_comparten_el_uso(self):
        g = self._g()
        c1 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        c2 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c2)[0])
        cerrar(g)
        self.assertEqual(activar(g, P0, c1), [])

    def test_el_limite_es_por_jugador(self):
        g = self._g()
        c0 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        c1 = en_mesa(g, P1, 278, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c0)[0])
        cerrar(g)
        # Turno de P1: su copia tiene su propio uso.
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.turno += 1
        self.assertTrue(activar(g, P1, c1))

    def test_se_renueva_al_turno_siguiente(self):
        g = self._g()
        c1 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        c2 = en_mesa(g, P0, 295, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c1)[0])
        cerrar(g)
        g.state.turno += 1
        self.assertTrue(activar(g, P0, c2))

    def test_no_se_reinicia_si_una_copia_sale_y_vuelve_al_cementerio(self):
        g = self._g()
        c1 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c1)[0])
        cerrar(g)
        g.state.mover(c1, Zone.MANO)
        g.state.mover(c1, Zone.CEMENTERIO)
        self.assertEqual(activar(g, P0, c1), [])
        nueva = en_mesa(g, P0, 295, Zone.CEMENTERIO)
        self.assertEqual(activar(g, P0, nueva), [])

    def test_otra_carta_con_activada_no_comparte_el_limite(self):
        """Control: solo la declaración con ``limite_por_nombre`` comparte."""
        g = self._g()
        c1 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        t = totem_con_activada(g, P0)
        g.aplicar(activar(g, P0, c1)[0])
        cerrar(g)
        self.assertTrue(activar(g, P0, t))

    def test_la_consulta_es_pura(self):
        g = self._g()
        c1 = en_mesa(g, P0, 278, Zone.CEMENTERIO)
        en_mesa(g, P0, 295, Zone.CEMENTERIO)
        g.aplicar(activar(g, P0, c1)[0])
        cerrar(g)
        antes = foto(g)
        usos = dict(g._usos_por_nombre)
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)
        self.assertEqual(g._usos_por_nombre, usos)


# ======================================================================
# P4 · #228: partes ligadas a la anulación y cancelar solo en juego
# ======================================================================
def anulador_con_partes(g, dueno, partes, coste=1):
    """Anulador (fixture) cuyo programa es ``anular`` más ``partes``."""
    a = talisman_libre(g, dueno, coste)
    g.habilidades[a.def_id] = {"resolucion_talisman": {
        "respuesta": {"categoria": "anular"},
        "objetivos_declaracion": [{
            "clave": "j", "clase": "jugada_en_curso", "de": "cualquiera"}],
        "programa": [{"v": "anular", "params": {"carta": {"ref": "j"}}},
                     *partes]}}
    return a


ROBA_LIGADO = {"v": "robar", "params": {"n": 1}, "ligado_a_anulacion": True}
ROBA_LIGADO_REF = {"v": "robar", "params": {"n": 1},
                   "ligado_a_anulacion": "j"}
ROBA_LIBRE = {"v": "robar", "params": {"n": 1}}


class P4Serafin228(unittest.TestCase):
    def _escena(self, seed, partes, con_serafin):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        x = aliado(g, P0, 1, Zone.MANO)
        oro_real(g, P0, 1)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        an = anulador_con_partes(g, P1, partes)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(an.uid))
        elegir_si_hay(g, x)
        mano1 = len(g.state.jugadores[P1].mano)
        if con_serafin:
            g.aplicar(activar(g, P0, ser)[0])
            elegir_si_hay(g, x)
        cerrar(g)
        return g, x, mano1

    def test_prevenida_la_anulacion_fallan_las_partes_ligadas(self):
        g, x, mano1 = self._escena(71, [ROBA_LIGADO, ROBA_LIBRE], True)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)           # la carta entra
        # Solo la parte independiente roba una carta (1 evento Robar).
        self.assertEqual(len(eventos(g, "robar")), 1)
        self.assertEqual(len(eventos(g, "parte_ligada_omitida")), 1)
        self.assertEqual(eventos(g, "anulacion_fallida")[-1].datos["motivo"],
                         "prevenida")

    def test_sin_prevencion_se_resuelven_ligadas_e_independientes(self):
        g, x, mano1 = self._escena(72, [ROBA_LIGADO, ROBA_LIBRE], False)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "robar")), 2)
        self.assertEqual(eventos(g, "parte_ligada_omitida"), [])

    def test_la_marca_puede_nombrar_el_ref_de_la_anulada(self):
        g, x, mano1 = self._escena(73, [ROBA_LIGADO_REF, ROBA_LIBRE], True)
        self.assertEqual(len(eventos(g, "robar")), 1)
        self.assertEqual(len(eventos(g, "parte_ligada_omitida")), 1)

    def test_una_marca_de_otro_ref_no_se_omite(self):
        otra = {"v": "robar", "params": {"n": 1},
                "ligado_a_anulacion": "otro"}
        g, x, mano1 = self._escena(74, [otra, ROBA_LIBRE], True)
        self.assertEqual(len(eventos(g, "robar")), 2)

    def test_las_partes_no_ligadas_se_resuelven(self):
        g, x, mano1 = self._escena(75, [ROBA_LIBRE, ROBA_LIBRE], True)
        self.assertEqual(len(eventos(g, "robar")), 2)
        self.assertEqual(eventos(g, "parte_ligada_omitida"), [])

    def test_la_marca_no_se_filtra_a_otra_resolucion(self):
        """La marca vive lo que la resolución del anulador."""
        g, x, mano1 = self._escena(76, [ROBA_LIGADO], True)
        self.assertEqual(g._resolucion_objetivos, {})

    # ---- cancelar solo cubre Aliados o Tótems EN JUEGO -------------------
    def _cancelacion(self, seed, zona_fuente):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        d = definicion_libre(g, CardType.TOTEM)
        t = colocar(g, P0, d.numero, zona_fuente)
        g.habilidades[t.def_id] = {"activadas": [{
            "clave": "fix:totem_ecl025", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"],
            **({"zona": zona_fuente.name.lower()} if not zona_fuente.en_juego
               else {}),
            "programa": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(t)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        canc = cancelador(g, P1)
        oro_real(g, P0, 0)
        acc = activar(g, P0, t)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        g.aplicar(Action.jugar(canc.uid))
        elegir_si_hay(g, t)
        return g, t, ser

    def test_se_previene_cancelar_la_habilidad_de_un_totem_en_juego(self):
        g, t, ser = self._cancelacion(81, Zone.LINEA_APOYO)
        self.assertEqual(len(activar(g, P0, ser)), 1)

    def test_se_ofrece_para_la_habilidad_de_un_totem_fuera_del_juego(self):
        # ECL-026 P7 REVISA ECL-025 P7: la lectura amplia cubre la habilidad
        # de un Tótem usada desde el Cementerio (antes: no se ofrecía).
        g, t, ser = self._cancelacion(82, Zone.CEMENTERIO)
        self.assertEqual(len(activar(g, P0, ser)), 1)

    def test_las_previstas_de_cancelar_incluyen_la_fuente_fuera_de_juego(self):
        # ECL-026 P7: antes excluían lo que no estaba en juego.
        g, t, ser = self._cancelacion(83, Zone.CEMENTERIO)
        previstas = g.acciones_previstas(g._marco_ambito_actual())
        self.assertEqual(
            [[o.uid for o in p["objetos"]] for p in previstas
             if p["evento"] == "cancelar"],
            [[t.uid]])


# ======================================================================
# P3 · U3: «afectarte» amplía su alcance (CP-083, #280 modo 2)
# ======================================================================
class P3AfectarJugador(unittest.TestCase):
    def _montar(self, seed, programa):
        game = RM.preparar(seed)
        for _ in range(3):
            poner(game, O.def_limpia(game, CardType.ALIADO, 1), P1, Zone.MANO)
            poner(game, O.def_limpia(game, CardType.ALIADO, 1), P0, Zone.MANO)
        x = RM.efecto(game, P0, programa)
        t = RM.preventor_jugador(game, P1)
        return game, x, t

    def _previstas(self, game):
        return [a["evento"] for a in game.acciones_previstas(game.en_curso[-1])]

    def test_los_pasos_que_ahora_afectan_al_jugador(self):
        paso = RM.paso
        casos = {
            "mirar su castillo": (paso("mirar", zona="castillo", de="rival",
                                       n=1), True),
            "buscar en su castillo": (paso(
                "buscar", n=1, destino="mano", origen="castillo_rival"), True),
            "buscar solo en castillos rivales": (paso(
                "buscar", n=1, destino="mano",
                origenes=["castillo_rival"]), True),
            "desterrar de su mano": (paso(
                "desterrar", n=1, zonas=["mano"], a="rival"), True),
            "poner en su castillo desde su mano": (paso(
                "poner_en_castillo", n=1, origen="mano", a="rival",
                posicion="tope"), True),
            "mostrar su mano": (paso(
                "mostrar", n=1, objetivo="mano", de="rival"), True),
            # Negativos: no afectan al jugador oponente.
            "mirar tu castillo": (paso("mirar", zona="castillo", n=1), False),
            "buscar en tu castillo": (paso(
                "buscar", n=1, destino="mano", origen="castillo_propio"),
                False),
            "buscar en castillo o cementerio (por elegir)": (paso(
                "buscar", n=1, destino="mano",
                origenes=["castillo_rival", "cementerio_rival"]), False),
            "desterrar de tu mano": (paso(
                "desterrar", n=1, zonas=["mano"]), False),
            "desterrar de su linea (en juego)": (paso(
                "desterrar", n=1, a="rival"), False),
            "mostrar tu mano": (paso(
                "mostrar", n=1, objetivo="mano"), False),
            "poner en tu castillo": (paso(
                "poner_en_castillo", n=1, origen="mano", posicion="tope"),
                False),
        }
        for i, (nombre, (p, afecta)) in enumerate(casos.items()):
            with self.subTest(nombre):
                game, x, t = self._montar(500 + i, [p])
                game.aplicar(Action.jugar(x.uid))
                self.assertEqual("afectar_jugador" in self._previstas(game),
                                 afecta)

    def test_el_nucleo_anterior_sigue_afectando(self):
        paso = RM.paso
        for i, p in enumerate([paso("botar", n=1, a="rival"),
                               paso("descartar", n=1, a="rival"),
                               paso("robar", n=1, a="rival"),
                               paso("mirar", zona="mano", de="rival",
                                    todas=True)]):
            with self.subTest(p["v"]):
                game, x, t = self._montar(560 + i, [p])
                game.aplicar(Action.jugar(x.uid))
                self.assertIn("afectar_jugador", self._previstas(game))

    def test_mirar_su_castillo_se_previene(self):
        game, x, t = self._montar(570, [RM.paso(
            "mirar", zona="castillo", de="rival", n=1)])
        game.aplicar(Action.jugar(x.uid))
        self.assertIn(Action.jugar(t.uid), game.acciones_legales(P1))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(list(game.elecciones), [])
        self.assertEqual(len(RM.cp(game, "CP-083")), 1)

    def test_buscar_en_su_castillo_se_previene_y_no_baraja(self):
        game, x, t = self._montar(571, [RM.paso(
            "buscar", n=1, destino="mano", origen="castillo_rival")])
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(list(game.elecciones), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])

    def test_desterrar_de_su_mano_se_previene(self):
        game, x, t = self._montar(572, [RM.paso(
            "desterrar", n=2, zonas=["mano"], a="rival")])
        game.aplicar(Action.jugar(x.uid))
        mano = len(game.state.jugadores[P1].mano)
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        # Solo sale de su Mano la respuesta jugada; nada se destierra.
        self.assertEqual(len(game.state.jugadores[P1].mano), mano - 1)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(list(game.elecciones), [])

    def test_poner_en_su_castillo_desde_su_mano_se_previene(self):
        game, x, t = self._montar(574, [RM.paso(
            "poner_en_castillo", n=1, origen="mano", a="rival",
            posicion="tope")])
        castillo = len(game.state.jugadores[P1].castillo)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(game.state.jugadores[P1].castillo), castillo)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)

    def test_el_resto_del_efecto_se_resuelve(self):
        game, x, t = self._montar(575, [
            RM.paso("mirar", zona="castillo", de="rival", n=1),
            RM.paso("robar", n=1)])
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(t.uid))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(eventos(game, "jugada_anulada"), [])

    def test_restricciones_y_costes_adicionales_no_son_expresables(self):
        """DUDA 1 (ECL-025 U3): el motor no tiene verbos que creen
        restricciones o costes adicionales sobre el jugador; quedan fuera."""
        from myl.engine.game import Game
        for verbo in ("no_agrupable", "entrada_sin_habilidad",
                      "conceder_keyword", "retardar", "nombrar"):
            self.assertEqual(Game._eventos_de_paso(verbo, {"a": "rival"}), ())

    def test_consultas_puras(self):
        game, x, t = self._montar(576, [RM.paso(
            "buscar", n=1, destino="mano", origen="castillo_rival")])
        game.aplicar(Action.jugar(x.uid))
        antes = foto(game)
        game.acciones_previstas(game.en_curso[-1])
        game.acciones_legales(P1)
        game.respuestas_legales(P1, game.en_curso[-1])
        self.assertEqual(foto(game), antes)
        self.assertEqual(RM.cp(game, "CP-083"), [])


if __name__ == "__main__":
    unittest.main()
