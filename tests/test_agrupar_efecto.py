"""F3 etapa 3: Agrupar por efecto y «no puede ser agrupado» (ECL-008 D11).

Mecanismo, con fixtures sobre cartas reales (sin tocar el catalogo):

* ``GameState.puede_agruparse`` / ``agrupar_carta``: Agrupar es mover (Aliado
  de Ataque a Defensa, Oro de Oro Pagado a Reserva); una carta que no cambiaria
  de zona no se agrupa.
* El efecto temporal ``no_agrupable`` (ventana por turno ordinal) bloquea tanto
  la Agrupacion natural como la agrupacion por efecto (DAR glosario 08:3-8,
  defecto latente de ``GameState.agrupar``).
* Verbos ``agrupar`` y ``no_agrupable`` y la condicion ``oro_agrupable``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, Zone, colocar, eventos, partida, relleno, uids,
)
from myl.engine import condiciones as COND  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import EFECTO_NO_AGRUPABLE, EXP_TURNO_ORDINAL  # noqa: E402

ORO = 227          # Vigilantes (Oro sin habilidades)
ALIADO = 124       # Castiel (no se usa su programa)


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def bloquear(g, inst, *, desde=None, hasta=None, alcance="todo"):
    st = g.state
    desde = st.turno if desde is None else desde
    hasta = desde if hasta is None else hasta
    return st.agregar_efecto_temporal(
        inst, EFECTO_NO_AGRUPABLE, fuente=None, expiracion=EXP_TURNO_ORDINAL,
        desde_turno=desde, hasta_turno=hasta, alcance=alcance,
    )


class PuedeAgruparse(unittest.TestCase):
    def test_oro_pagado_si_reserva_no(self):
        g = partida(1)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        reserva = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        self.assertTrue(g.state.puede_agruparse(pagado, por_efecto=True)[0])
        ok, motivo = g.state.puede_agruparse(reserva, por_efecto=True)
        self.assertFalse(ok)
        self.assertTrue(motivo)

    def test_aliado_en_ataque_si_en_defensa_no(self):
        g = partida(2)
        ataque = colocar(g, 0, ALIADO, Zone.LINEA_ATAQUE)
        defensa = colocar(g, 0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.state.puede_agruparse(ataque, por_efecto=True)[0])
        self.assertFalse(g.state.puede_agruparse(defensa, por_efecto=True)[0])

    def test_la_consulta_es_pura(self):
        g = partida(3)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, pagado)
        antes = (len(g.state.log.events), pagado.identidad_copia,
                 list(pagado.efectos_temporales))
        g.state.puede_agruparse(pagado, por_efecto=True)
        g.state.puede_agruparse(pagado, por_efecto=False)
        self.assertEqual(antes, (len(g.state.log.events), pagado.identidad_copia,
                                 list(pagado.efectos_temporales)))

    def test_bloqueo_vigente_impide_natural_y_por_efecto(self):
        g = partida(4)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, pagado)
        self.assertFalse(g.state.puede_agruparse(pagado, por_efecto=True)[0])
        self.assertFalse(g.state.puede_agruparse(pagado, por_efecto=False)[0])

    def test_alcance_solo_efecto_no_bloquea_la_natural(self):
        g = partida(5)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, pagado, alcance="solo_efecto")
        self.assertFalse(g.state.puede_agruparse(pagado, por_efecto=True)[0])
        self.assertTrue(g.state.puede_agruparse(pagado, por_efecto=False)[0])

    def test_ventana_futura_no_bloquea_todavia(self):
        g = partida(6)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, pagado, desde=g.state.turno + 1)
        self.assertTrue(g.state.puede_agruparse(pagado, por_efecto=True)[0])
        g.state.turno += 1
        self.assertFalse(g.state.puede_agruparse(pagado, por_efecto=True)[0])


class AgruparCarta(unittest.TestCase):
    def test_oro_pagado_a_reserva(self):
        g = partida(11)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        identidad = pagado.identidad_copia
        self.assertTrue(g.state.agrupar_carta(pagado, por_efecto=True))
        self.assertIs(pagado.zona, Zone.RESERVA_ORO)
        self.assertIn(pagado, g.state.jugadores[0].reserva_oro)
        self.assertNotIn(pagado, g.state.jugadores[0].oro_pagado)
        self.assertNotEqual(pagado.identidad_copia, identidad)
        ev = eventos(g, "agrupar_carta")
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0].datos["carta"], pagado.uid)
        self.assertEqual(ev[0].datos["destino"], Zone.RESERVA_ORO.value)

    def test_aliado_de_ataque_a_defensa(self):
        g = partida(12)
        ataque = colocar(g, 0, ALIADO, Zone.LINEA_ATAQUE)
        self.assertTrue(g.state.agrupar_carta(ataque, por_efecto=True))
        self.assertIs(ataque.zona, Zone.LINEA_DEFENSA)

    def test_rechazada_no_muta_nada(self):
        g = partida(13)
        reserva = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        n_log = len(g.state.log.events)
        identidad = reserva.identidad_copia
        self.assertFalse(g.state.agrupar_carta(reserva, por_efecto=True))
        self.assertEqual(n_log, len(g.state.log.events))
        self.assertEqual(identidad, reserva.identidad_copia)
        self.assertIs(reserva.zona, Zone.RESERVA_ORO)

    def test_bloqueada_no_se_mueve(self):
        g = partida(14)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, pagado)
        n_log = len(g.state.log.events)
        self.assertFalse(g.state.agrupar_carta(pagado, por_efecto=True))
        self.assertIs(pagado.zona, Zone.ORO_PAGADO)
        self.assertEqual(n_log, len(g.state.log.events))

    def test_el_bloqueo_acompana_a_la_carta_dentro_del_juego(self):
        """ECL-008 P1/A1: pagar el Oro no purga la restriccion; salir del juego si."""
        g = partida(15)
        reserva = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        bloquear(g, reserva)
        g.state.mover(reserva, Zone.ORO_PAGADO, razon="oro_pagado")
        self.assertEqual(len(reserva.efectos_temporales), 1)
        self.assertFalse(g.state.puede_agruparse(reserva, por_efecto=True)[0])
        g.state.mover(reserva, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(reserva.efectos_temporales, [])


class AgrupacionNatural(unittest.TestCase):
    def test_sin_bloqueos_el_evento_no_cambia(self):
        g = partida(21)
        a = colocar(g, 0, ALIADO, Zone.LINEA_ATAQUE)
        o = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        g.state.agrupar(0)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(o.zona, Zone.RESERVA_ORO)
        ev = eventos(g, "agrupar")[0]
        self.assertEqual(ev.datos["aliados_a_defensa"], [a.uid])
        self.assertEqual(ev.datos["oros_a_reserva"], [o.uid])
        self.assertNotIn("bloqueadas", ev.datos)

    def test_la_agrupacion_natural_respeta_no_agrupable(self):
        g = partida(22)
        libre = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloqueado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        aliado_bloqueado = colocar(g, 0, ALIADO, Zone.LINEA_ATAQUE)
        bloquear(g, bloqueado)
        bloquear(g, aliado_bloqueado)
        g.state.agrupar(0)
        self.assertIs(libre.zona, Zone.RESERVA_ORO)
        self.assertIs(bloqueado.zona, Zone.ORO_PAGADO)
        self.assertIs(aliado_bloqueado.zona, Zone.LINEA_ATAQUE)
        ev = eventos(g, "agrupar")[0]
        self.assertEqual(ev.datos["oros_a_reserva"], [libre.uid])
        self.assertEqual(ev.datos["aliados_a_defensa"], [])
        self.assertEqual(sorted(ev.datos["bloqueadas"]),
                         sorted([bloqueado.uid, aliado_bloqueado.uid]))

    def test_cp052_una_vez_y_solo_auditoria_cuando_hay_bloqueadas(self):
        g = partida(24)
        bloqueado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, bloqueado)
        g.state.agrupar(0)
        avisos = cp(g, "CP-052")
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)
        self.assertEqual(
            avisos[0].datos["escenario"],
            "NO-PUEDE-SER-AGRUPADO-BLOQUEA-AGRUPACION-NATURAL")

    def test_cp052_no_se_emite_sin_bloqueos(self):
        g = partida(25)
        colocar(g, 0, ORO, Zone.ORO_PAGADO)
        g.state.agrupar(0)
        self.assertEqual(cp(g, "CP-052"), [])

    def test_flujo_real_ventana_del_turno_siguiente_y_expiracion(self):
        """Magog en mi Vigilia (turno N): bloquea la Agrupacion del rival (N+1)
        y expira al terminar ese turno; en mi Agrupacion (N+2) se agrupa."""
        g = partida(23)
        g.primer_turno = False
        st = g.state
        rival_oro = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        bloquear(g, rival_oro, desde=st.turno + 1)
        # fin del turno N -> turno N+1 del rival: su Agrupacion
        g._fase_final()
        self.assertEqual(st.turno_de, 1)
        g.auto_avanzar()
        self.assertIs(rival_oro.zona, Zone.ORO_PAGADO)
        # el bloqueo sigue vigente durante todo el turno N+1 y expira al final
        self.assertEqual(len(rival_oro.efectos_temporales), 1)
        g._concluir_efectos_de_turno()  # paso c (CP-056 / U2)
        g._fase_final()
        self.assertEqual(rival_oro.efectos_temporales, [])
        # turno N+2 (mio): nada que agrupar del rival, pero el Oro ya no esta bloqueado
        self.assertTrue(st.puede_agruparse(rival_oro, por_efecto=True)[0])


class VerboAgrupar(unittest.TestCase):
    def _agrupar(self, g, **params):
        return E.aplicar_programa(g, [{"v": "agrupar", "params": params}], 0)

    def test_un_unico_candidato_se_agrupa_sin_elegir(self):
        g = partida(31)
        o = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        r = self._agrupar(g, n=1)
        self.assertFalse(g.elecciones)
        self.assertIs(o.zona, Zone.RESERVA_ORO)
        self.assertFalse(r.get("errores"))

    def test_varios_candidatos_piden_eleccion(self):
        g = partida(32)
        o1 = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        o2 = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        self._agrupar(g, n=1)
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(set(g.elecciones[0].candidatos), {o1.uid, o2.uid})
        g.aplicar(Action.elegir_cartas((o2.uid,)))
        self.assertIs(o2.zona, Zone.RESERVA_ORO)
        self.assertIs(o1.zona, Zone.ORO_PAGADO)

    def test_oro_en_reserva_no_es_candidato(self):
        g = partida(33)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        r = self._agrupar(g, n=1)
        self.assertFalse(g.elecciones)
        self.assertFalse(r.get("errores"))
        self.assertEqual(eventos(g, "agrupar_carta"), [])

    def test_agrupa_los_que_pueda_hasta_n(self):
        """#061: «agrupa dos Oros» con un solo Oro Pagado agrupa uno."""
        g = partida(34)
        o = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        self._agrupar(g, n=2)
        self.assertFalse(g.elecciones)
        self.assertIs(o.zona, Zone.RESERVA_ORO)

    def test_no_elige_oros_bloqueados(self):
        g = partida(35)
        libre = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloq = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        bloquear(g, bloq)
        self._agrupar(g, n=1)
        self.assertFalse(g.elecciones)
        self.assertIs(libre.zona, Zone.RESERVA_ORO)
        self.assertIs(bloq.zona, Zone.ORO_PAGADO)

    def test_oro_rival_es_candidato_unico_y_se_agrupa(self):
        """ECL-014 Q1 (usuario): «un Oro» admite un Oro del oponente; va a SU
        Reserva (Mover: dentro de las zonas del controlador, 08:372-374)."""
        g = partida(36)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        self._agrupar(g, n=1)
        self.assertFalse(g.elecciones)
        self.assertIs(ajeno.zona, Zone.RESERVA_ORO)
        self.assertIn(ajeno, g.state.jugadores[1].reserva_oro)

    def test_oro_propio_y_rival_obligan_a_elegir_por_uid(self):
        g = partida(41)
        propio = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        self._agrupar(g, n=1)
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {propio.uid, ajeno.uid})
        g.aplicar(Action.elegir_cartas((ajeno.uid,)))
        self.assertIs(ajeno.zona, Zone.RESERVA_ORO)
        self.assertIs(propio.zona, Zone.ORO_PAGADO)

    def test_oro_rival_inmune_a_efectos_oponentes_no_es_candidato(self):
        from unittest import mock

        g = partida(42)
        propio = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        orig = g.puede_ser_afectado

        def inmune(inst, fuente, **kw):
            if inst.uid == ajeno.uid:
                return False, "inmune"
            return orig(inst, fuente, **kw)

        with mock.patch.object(g, "puede_ser_afectado", side_effect=inmune):
            self._agrupar(g, n=1)
        self.assertFalse(g.elecciones)
        self.assertIs(propio.zona, Zone.RESERVA_ORO)
        self.assertIs(ajeno.zona, Zone.ORO_PAGADO)

    def test_aliados_siguen_siendo_solo_propios(self):
        g = partida(43)
        ajeno = colocar(g, 1, ALIADO, Zone.LINEA_ATAQUE)
        E.aplicar_programa(
            g, [{"v": "agrupar", "params": {"n": 1, "tipo": "aliado"}}], 0)
        self.assertIs(ajeno.zona, Zone.LINEA_ATAQUE)

    def test_revalida_el_objetivo_al_resolver(self):
        g = partida(37)
        o1 = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        o2 = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        self._agrupar(g, n=1)
        bloquear(g, o1)          # la restriccion llega mientras se elige
        g.aplicar(Action.elegir_cartas((o1.uid,)))
        self.assertIs(o1.zona, Zone.ORO_PAGADO)
        self.assertIs(o2.zona, Zone.ORO_PAGADO)

    def test_cp051_solo_cuando_el_criterio_cambia_el_resultado(self):
        g = partida(39)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)          # ya agrupado: se excluye
        self._agrupar(g, n=1)
        avisos = cp(g, "CP-051")
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)
        self.assertEqual(avisos[0].datos["escenario"],
                         "AGRUPAR-SOLO-CARTAS-QUE-CAMBIAN-DE-ZONA")

    def test_cp051_no_se_emite_si_las_candidatas_bastan_ni_desde_consultas(self):
        g = partida(40)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        colocar(g, 0, ORO, Zone.ORO_PAGADO)
        COND.evaluar(g, 0, {"tipo": "oro_agrupable"})
        g.state.puede_agruparse(g.state.jugadores[0].oro_pagado[0])
        self.assertEqual(cp(g, "CP-051"), [])
        self._agrupar(g, n=1)
        self.assertEqual(cp(g, "CP-051"), [])

    def test_n_invalido(self):
        g = partida(38)
        r = self._agrupar(g, n=-1)
        self.assertTrue(r.get("errores"))


class VerboNoAgrupable(unittest.TestCase):
    def _marcar(self, g, **params):
        return E.aplicar_programa(g, [{"v": "no_agrupable", "params": params}], 0)

    def test_marca_el_oro_elegido_para_el_turno_siguiente(self):
        g = partida(41)
        propio = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        self._marcar(g, n=1, ventana="proximo_turno")
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {propio.uid, ajeno.uid})
        g.aplicar(Action.elegir_cartas((ajeno.uid,)))
        efs = ajeno.efectos_temporales
        self.assertEqual(len(efs), 1)
        self.assertEqual(efs[0].clave, EFECTO_NO_AGRUPABLE)
        self.assertEqual(efs[0].datos["desde_turno"], g.state.turno + 1)
        self.assertEqual(efs[0].datos["hasta_turno"], g.state.turno + 1)
        # no bloquea en el turno actual
        self.assertTrue(g.state.puede_agruparse(ajeno, por_efecto=True)[0])
        self.assertEqual(propio.efectos_temporales, [])

    def test_cp053_solo_con_la_ventana_del_proximo_turno(self):
        g = partida(46)
        colocar(g, 1, ORO, Zone.ORO_PAGADO)
        self._marcar(g, n=1, ventana="hasta_proximo_turno_propio")
        self.assertEqual(cp(g, "CP-053"), [])
        g2 = partida(47)
        colocar(g2, 1, ORO, Zone.ORO_PAGADO)
        self._marcar(g2, n=1, ventana="proximo_turno")
        avisos = cp(g2, "CP-053")
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)

    def test_unico_oro_se_marca_sin_preguntar(self):
        g = partida(42)
        unico = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        self._marcar(g, n=1, ventana="proximo_turno")
        self.assertFalse(g.elecciones)
        self.assertEqual(len(unico.efectos_temporales), 1)

    def test_sin_oros_en_juego_no_hace_nada(self):
        g = partida(43)
        colocar(g, 0, ORO, Zone.MANO)
        r = self._marcar(g, n=1, ventana="proximo_turno")
        self.assertFalse(g.elecciones)
        self.assertFalse(r.get("errores"))

    def test_ventana_invalida(self):
        g = partida(44)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        r = self._marcar(g, n=1, ventana="nunca")
        self.assertTrue(r.get("errores"))

    def test_hasta_proximo_turno_propio_usa_expiracion_de_beneficiario(self):
        """#108 Lanza: desde ya hasta el comienzo del proximo turno del controlador."""
        g = partida(45)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        self._marcar(g, n=1, ventana="hasta_proximo_turno_propio")
        self.assertFalse(g.state.puede_agruparse(ajeno, por_efecto=True)[0])
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertTrue(g.state.puede_agruparse(ajeno, por_efecto=True)[0])


class BarajarControlador(unittest.TestCase):
    """``barajar(objetivo="en_juego", controlador=...)``: una carta oponente."""

    def test_oponente_excluye_las_cartas_propias(self):
        g = partida(60)
        propia = colocar(g, 0, ALIADO, Zone.LINEA_DEFENSA)
        ajena1 = colocar(g, 1, ALIADO, Zone.LINEA_DEFENSA)
        ajena2 = colocar(g, 1, ALIADO, Zone.LINEA_ATAQUE)
        E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "en_juego", "controlador": "oponente"}}], 0)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {ajena1.uid, ajena2.uid})
        self.assertNotIn(propia.uid, e.candidatos)

    def test_por_defecto_son_las_de_ambos_jugadores(self):
        g = partida(61)
        propia = colocar(g, 0, ALIADO, Zone.LINEA_DEFENSA)
        ajena = colocar(g, 1, ALIADO, Zone.LINEA_DEFENSA)
        E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "en_juego"}}], 0)
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {propia.uid, ajena.uid})

    def test_hasta_permite_no_barajar_ninguna(self):
        g = partida(64)
        ajena = colocar(g, 1, ALIADO, Zone.LINEA_DEFENSA)     # unica candidata
        E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "en_juego", "controlador": "oponente",
            "hasta": True}}], 0)
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(ajena.zona, Zone.LINEA_DEFENSA)
        g.state.log.clear()
        E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "en_juego", "controlador": "oponente",
            "hasta": True}}], 0)
        g.aplicar(Action.elegir_cartas((ajena.uid,)))
        self.assertIs(ajena.zona, Zone.CASTILLO)

    def test_hasta_sin_candidatas_no_abre_eleccion(self):
        g = partida(65)
        E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "en_juego", "controlador": "oponente",
            "hasta": True}}], 0)
        self.assertFalse(g.elecciones)

    def test_controlador_solo_con_en_juego(self):
        g = partida(62)
        r = E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "mano", "controlador": "oponente"}}], 0)
        self.assertTrue(r.get("errores"))

    def test_controlador_desconocido(self):
        g = partida(63)
        r = E.aplicar_programa(g, [{"v": "barajar", "params": {
            "n": 1, "objetivo": "en_juego", "controlador": "nadie"}}], 0)
        self.assertTrue(r.get("errores"))


class ConcederKeyword(unittest.TestCase):
    """``conceder_keyword``: un Aliado de tu Cementerio gana Exhumar por el turno."""

    def _conceder(self, g, **params):
        base = {"keyword": "exhumar", "n": 1, "zona": "cementerio",
                "filtro": "aliado", "duracion": "turno"}
        base.update(params)
        return E.aplicar_programa(
            g, [{"v": "conceder_keyword", "params": base}], 0)

    def test_concede_al_unico_candidato_y_expira_en_la_fase_final(self):
        from myl.engine.cards import tiene_exhumar

        g = partida(70)
        a = colocar(g, 0, ALIADO, Zone.CEMENTERIO)
        self._conceder(g)
        self.assertTrue(tiene_exhumar(a))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(tiene_exhumar(a))

    def test_solo_aliados_propios_del_cementerio(self):
        from myl.engine.cards import tiene_exhumar

        g = partida(71)
        propio = colocar(g, 0, ALIADO, Zone.CEMENTERIO)
        ajeno = colocar(g, 1, ALIADO, Zone.CEMENTERIO)
        talisman = colocar(g, 0, 241, Zone.CEMENTERIO)
        en_mano = colocar(g, 0, ALIADO, Zone.MANO)
        self._conceder(g)
        self.assertTrue(tiene_exhumar(propio))
        for otra in (ajeno, en_mano):
            self.assertFalse(tiene_exhumar(otra))
        self.assertEqual(talisman.efectos_temporales, [])

    def test_con_varios_candidatos_elige_el_jugador(self):
        g = partida(72)
        a1 = colocar(g, 0, ALIADO, Zone.CEMENTERIO)
        a2 = colocar(g, 0, 68, Zone.CEMENTERIO)
        self._conceder(g)
        self.assertEqual(set(g.elecciones[0].candidatos), {a1.uid, a2.uid})
        g.aplicar(Action.elegir_cartas((a1.uid,)))
        self.assertEqual(len(a1.efectos_temporales), 1)

    def test_otra_keyword_y_duracion(self):
        from myl.engine.cards import EXP_PROXIMO_TURNO, keywords_efectivas
        from myl.engine.keywords import KW_FURIA

        g = partida(73)
        a = colocar(g, 0, ALIADO, Zone.LINEA_DEFENSA)
        self._conceder(g, keyword="furia", zona="en_juego",
                       duracion="proximo_turno")
        self.assertTrue(keywords_efectivas(a) & KW_FURIA)
        self.assertEqual(a.efectos_temporales[0].expiracion, EXP_PROXIMO_TURNO)

    def test_keyword_desconocida_y_zona_invalida(self):
        g = partida(74)
        colocar(g, 0, ALIADO, Zone.CEMENTERIO)
        self.assertTrue(self._conceder(g, keyword="volar").get("errores"))
        self.assertTrue(self._conceder(g, zona="mano").get("errores"))

    def test_se_pierde_al_salir_del_cementerio(self):
        from myl.engine.cards import tiene_exhumar

        g = partida(75)
        a = colocar(g, 0, ALIADO, Zone.CEMENTERIO)
        self._conceder(g)
        g.state.mover(a, Zone.MANO, razon="prueba")
        self.assertFalse(tiene_exhumar(a))


class CondicionCartaEnZona(unittest.TestCase):
    def test_cuenta_cartas_propias_del_tipo_en_la_zona(self):
        g = partida(76)
        cond = {"tipo": "carta_en_zona", "zona": "cementerio", "de": "aliado"}
        self.assertFalse(COND.evaluar(g, 0, cond))
        colocar(g, 1, ALIADO, Zone.CEMENTERIO)          # del rival: no cuenta
        colocar(g, 0, 241, Zone.CEMENTERIO)             # Talisman: no cuenta
        self.assertFalse(COND.evaluar(g, 0, cond))
        colocar(g, 0, ALIADO, Zone.CEMENTERIO)
        self.assertTrue(COND.evaluar(g, 0, cond))
        self.assertFalse(COND.evaluar(g, 0, {**cond, "n": 2}))

    def test_forma_invalida_falla_cerrada(self):
        g = partida(77)
        self.assertFalse(COND.evaluar(
            g, 0, {"tipo": "carta_en_zona", "zona": "mazo", "de": "aliado"}))
        self.assertFalse(COND.evaluar(
            g, 0, {"tipo": "carta_en_zona", "zona": "mano", "de": "rareza"}))


class Agrupa061SextoSello(unittest.TestCase):
    """«Si es Anulado agrupa dos Oros» (#061; ECL-008 caso 20).

    El momento de «Si es Anulado» es una disparada de E.ANULADO (ECL-010, otra
    etapa); aqui solo se prueba su efecto, el verbo ``agrupar`` con ``n=2``.
    """

    def test_agrupa_los_oros_que_pueda_hasta_dos(self):
        g = partida(81)
        pagado = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        reserva = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        E.aplicar_programa(g, [{"v": "agrupar", "params": {"n": 2}}], 0)
        self.assertFalse(g.elecciones)
        self.assertIs(pagado.zona, Zone.RESERVA_ORO)
        self.assertIs(reserva.zona, Zone.RESERVA_ORO)
        self.assertEqual([e.datos["carta"] for e in eventos(g, "agrupar_carta")],
                         [pagado.uid])

    def test_con_mas_candidatas_que_dos_elige_el_controlador(self):
        g = partida(82)
        oros = [colocar(g, 0, ORO, Zone.ORO_PAGADO) for _ in range(3)]
        E.aplicar_programa(g, [{"v": "agrupar", "params": {"n": 2}}], 0)
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (2, 2))
        g.aplicar(Action.elegir_cartas((oros[0].uid, oros[2].uid)))
        self.assertIs(oros[1].zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(g, "agrupar_carta")), 2)

    def test_un_oro_de_reserva_no_cuenta_para_completar_dos(self):
        g = partida(83)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        E.aplicar_programa(g, [{"v": "agrupar", "params": {"n": 2}}], 0)
        self.assertEqual(eventos(g, "agrupar_carta"), [])


class CondicionOroAgrupable(unittest.TestCase):
    def test_exige_un_oro_en_oro_pagado_no_bloqueado(self):
        g = partida(51)
        cond = {"tipo": "oro_agrupable"}
        self.assertFalse(COND.evaluar(g, 0, cond))
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        self.assertFalse(COND.evaluar(g, 0, cond))
        o = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        self.assertTrue(COND.evaluar(g, 0, cond))
        bloquear(g, o)
        self.assertFalse(COND.evaluar(g, 0, cond))

    def test_cuenta_un_oro_rival_en_oro_pagado(self):
        """ECL-014 Q1: la condicion consulta ambos lados."""
        g = partida(53)
        cond = {"tipo": "oro_agrupable"}
        o = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        self.assertTrue(COND.evaluar(g, 0, cond))
        bloquear(g, o)
        self.assertFalse(COND.evaluar(g, 0, cond))

    def test_hay_oro_en_juego(self):
        g = partida(52)
        cond = {"tipo": "hay_oro_en_juego"}
        self.assertFalse(COND.evaluar(g, 0, cond))
        colocar(g, 1, ORO, Zone.RESERVA_ORO)
        self.assertTrue(COND.evaluar(g, 0, cond))


if __name__ == "__main__":
    unittest.main()
