"""ECL-023 (conversion avanzada, F3 etapa 7): U1, U2, U3 y comprobaciones 7A/7B.

* U3 / CP-076: «Fuerza igual a su coste» (#143) usa el coste en juego de CP-044
  (impreso + modificadores continuos; sin reducciones B1 ni recargos B2; sin
  coste impreso, 0).
* U1 / CP-077: convertirse al resolver un Talisman es una entrada en juego:
  cuenta para «un X por turno», fija ``turno_entrada_juego`` y las disparadas de
  entrada leen las caracteristicas de origen (Talisman).
* U2: tras un aborto reglamentario el Talisman se convierte igual; anulado o con
  derrota no; con error tecnico, Cementerio.
* 7A: una conversion temporal de una carta cuyo tipo impreso no tiene zona en
  juego propia (Talisman, Arma) se rechaza sin mutar estado.
* 7B: concesiones y conversiones sucesivas, silencio, proteccion y «tu».
"""
from __future__ import annotations

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, Zone, colocar, definicion_libre, eventos, partida,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import EXP_PROXIMO_TURNO  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    EFECTOS, ErrorDeEfecto, _fuerza_de_conversion, convertir,
)
from tests import test_anular as A  # noqa: E402
from tests import test_poner_en_juego_disparadores as PJ  # noqa: E402
from tests.test_cartas_F3_agrupar_exhumar import montar_turno  # noqa: E402
from tests.test_cartas_F3_convertir_concedida import totem_de_coste  # noqa: E402
from tests.test_cartas_F3_silenciar import activar, pasar  # noqa: E402
from tests.test_continuas_ampliadas import aliado  # noqa: E402
from tests.test_convertir_concedida import (  # noqa: E402
    ACTIVADA_ROBAR, h_activada,
)

P0, P1 = 0, 1
A_TOTEM = {"convertir": {"a": "totem", "sin_habilidad": True}}
A_ORO_PAGADO = {"convertir": {"a": "oro", "sin_habilidad": True,
                              "zona": "oro_pagado"}}


def talisman(g, destino, programa=None, **extra):
    return A.talisman_a(g, P0, destino_final=copy.deepcopy(destino),
                        programa=programa, **extra)


def con_verbo(caso, nombre, fn):
    previo = EFECTOS.get(nombre)
    EFECTOS[nombre] = fn
    caso.addCleanup(
        lambda: EFECTOS.pop(nombre, None) if previo is None
        else EFECTOS.__setitem__(nombre, previo))


class U3CosteEnJuego(unittest.TestCase):
    """CP-076 corregido: «su coste» = coste en juego de CP-044."""

    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        g.state.turno = 2
        return g

    def test_asmodeus_suma_su_modificador_continuo_al_coste(self):
        g = self._montar(2301)
        colocar(g, P0, 13, Zone.LINEA_DEFENSA)       # tus cartas +1 coste
        tot = totem_de_coste(g, P0, 2)
        self.assertEqual(g.coste_en_juego(tot), 3)
        self.assertEqual(_fuerza_de_conversion(g, tot, "coste"), 3)

    def test_la_reduccion_de_b1_no_cuenta(self):
        g = self._montar(2302)
        tot = totem_de_coste(g, P0, 2)
        tot.coste_mod = -1                            # B1: solo al jugarla
        self.assertEqual(_fuerza_de_conversion(g, tot, "coste"), 2)

    def test_el_aumento_de_b1_y_el_recargo_b2_no_cuentan(self):
        g = self._montar(2303)
        tot = totem_de_coste(g, P0, 2)
        tot.coste_mod = 1
        self.assertEqual(_fuerza_de_conversion(g, tot, "coste"), 2)

    def test_oro_convertido_en_totem_sin_coste_impreso_da_fuerza_cero(self):
        g = self._montar(2304)
        oro = colocar(g, P0, definicion_libre(g, CardType.ORO).numero,
                      Zone.RESERVA_ORO)
        convertir(g, P0, carta=oro.uid, a="totem")
        self.assertIs(g.state.tipo_efectivo(oro), CardType.TOTEM)
        self.assertEqual(_fuerza_de_conversion(g, oro, "coste"), 0)


class U1EntradaEnJuego(unittest.TestCase):
    """CP-077 reescrito: convertirse al resolver ES una entrada en juego."""

    def _observador(self, g, tipos=None, clave="obs"):
        obs = PJ.poner(g, PJ.definicion_sin_programa(g, CardType.TOTEM),
                       P0, Zone.LINEA_APOYO)
        PJ.declarar(g, obs, [PJ.observa(
            {"v": "generar_oro", "params": {"n": 1}}, clave=f"fixture:{clave}",
            tipos=tipos)])
        return obs

    def test_cuenta_para_un_x_por_turno_y_fija_la_antiguedad(self):
        g = A.preparar(2310, P0, "solo_si_hay_respuesta")
        t = talisman(g, A_TOTEM)
        g.habilidades[t.def_id]["limites"] = [
            {"tipo": "poner_en_juego_por_turno", "n": 1}]
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertEqual(t.turno_entrada_juego, g.state.turno)
        otra = PJ.poner(g, DB.get(t.def_id), P0, Zone.MANO)
        ok, _ = g.puede_entrar_en_juego(otra, P0)
        self.assertFalse(ok)

    def test_observador_que_exige_otro_tipo_no_se_dispara(self):
        """#179/#193/#260: «un Oro», «Aliado o Totem»: leen el Talisman de origen."""
        g = A.preparar(2311, P0, "solo_si_hay_respuesta")
        self._observador(g, tipos=("Aliado", "Tótem"), clave="otro_tipo")
        t = talisman(g, A_TOTEM)
        antes = g.state.jugadores[P0].oro_virtual
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, antes)

    def test_observador_de_oro_no_se_dispara_con_un_oro_pagado_convertido(self):
        g = A.preparar(2312, P0, "solo_si_hay_respuesta")
        self._observador(g, tipos="Oro", clave="oro")
        t = talisman(g, A_ORO_PAGADO)
        antes = g.state.jugadores[P0].oro_virtual
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, antes)

    def test_observador_sin_filtro_de_tipo_si_ve_la_entrada_de_origen_talisman(self):
        g = A.preparar(2313, P0, "solo_si_hay_respuesta")
        self._observador(g, tipos=None, clave="cualquiera")
        t = talisman(g, A_TOTEM)
        antes = g.state.jugadores[P0].oro_virtual
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, antes + 1)

    def test_observador_de_talisman_se_dispara_una_vez(self):
        g = A.preparar(2314, P0, "solo_si_hay_respuesta")
        self._observador(g, tipos=("Talismán",), clave="talisman")
        t = talisman(g, A_TOTEM)
        antes = g.state.jugadores[P0].oro_virtual
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.state.jugadores[P0].oro_virtual, antes + 1)

    def test_el_talisman_no_tiene_etb_propio(self):
        g = A.preparar(2315, P0, "solo_si_hay_respuesta")
        t = talisman(g, A_TOTEM)
        g.habilidades[t.def_id]["programa"] = [{
            "evento": "etb", "clave": "fixture:etb_propio",
            "op": "secuencia", "pasos": [{"v": "robar", "params": {"n": 1}}]}]
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(eventos(g, "etb_efecto"), [])


class U2Abortos(unittest.TestCase):
    def test_aborto_reglamentario_se_convierte_igual(self):
        def _aborta(game, jugador, **_):
            return {"abortar": True, "motivo": "aborto reglamentario ECL-023"}

        con_verbo(self, "_ecl023_aborta", _aborta)
        g = A.preparar(2320, P0, "solo_si_hay_respuesta")
        t = talisman(g, A_ORO_PAGADO, programa=[{"v": "_ecl023_aborta"}])
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ORO)
        self.assertFalse(t.jugandose)
        self.assertEqual(
            eventos(g, "talisman_resolucion_finalizada")[0].datos["estado"],
            "aborto_de_efecto")

    def test_error_tecnico_va_al_cementerio(self):
        def _falla(game, jugador, **_):
            raise ErrorDeEfecto("fallo sintetico ECL-023")

        con_verbo(self, "_ecl023_falla", _falla)
        g = A.preparar(2321, P0, "solo_si_hay_respuesta")
        t = talisman(g, A_ORO_PAGADO, programa=[{"v": "_ecl023_falla"}])
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.TALISMAN)

    def test_anulado_no_se_convierte(self):
        g = A.preparar(2322, P0, "siempre")
        t = talisman(g, A_ORO_PAGADO)
        a = A.anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_derrota_no_convierte(self):
        def _derrota(game, jugador, **_):
            game.state.ganador = P1
            return {"abortar": True, "motivo": "derrota sintetica ECL-023"}

        con_verbo(self, "_ecl023_derrota", _derrota)
        g = A.preparar(2323, P0, "solo_si_hay_respuesta")
        t = talisman(g, A_ORO_PAGADO, programa=[{"v": "_ecl023_derrota"}])
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(g.state.tipo_efectivo(t), CardType.TALISMAN)
        self.assertIsNot(t.zona, Zone.ORO_PAGADO)


class A7RechazaTiposSinZona(unittest.TestCase):
    def test_conversion_temporal_de_un_arma_se_rechaza_sin_mutar_estado(self):
        g = montar_turno(2330)
        from plantilla_cartas import candidatas_fixture

        arma = colocar(g, P0, candidatas_fixture(
            CardType.ARMA, g=g)[0].numero, Zone.LINEA_APOYO)
        antes = (arma.zona, list(arma.efectos_temporales), len(g.state.log.events))
        for dur in ("fin_de_turno", "proximo_turno"):
            with self.assertRaises(ErrorDeEfecto):
                convertir(g, P0, carta=arma.uid, a="aliado", duracion=dur)
        self.assertEqual(
            antes, (arma.zona, list(arma.efectos_temporales),
                    len(g.state.log.events)))

    def test_el_arma_no_es_candidata_de_una_conversion_temporal_por_filtro(self):
        g = montar_turno(2331)
        from plantilla_cartas import candidatas_fixture

        arma = colocar(g, P0, candidatas_fixture(
            CardType.ARMA, g=g)[0].numero, Zone.LINEA_APOYO)
        self.assertEqual(convertir(g, P0, n=1, filtro="arma", de="propio",
                                   a="aliado", duracion="fin_de_turno"), [])
        self.assertIs(g.state.tipo_efectivo(arma), CardType.ARMA)

    def test_talisman_con_conversion_temporal_se_rechaza(self):
        g = montar_turno(2332)
        t = A.talisman_a(g, P0)
        antes = (t.zona, len(g.state.log.events))
        with self.assertRaises(ErrorDeEfecto):
            from myl.engine.efectos import _convertir_cartas, _params_conversion
            _convertir_cartas(
                g, P0, [t], fuente=None, forzar=True,
                params=_params_conversion({"a": "aliado",
                                           "duracion": "fin_de_turno"}))
        self.assertEqual(antes, (t.zona, len(g.state.log.events)))

    def test_un_arma_con_portador_si_admite_conversion_temporal(self):
        g = montar_turno(2334)
        al = aliado(g, P0)
        from plantilla_cartas import candidatas_fixture

        arma = colocar(g, P0, candidatas_fixture(
            CardType.ARMA, g=g)[0].numero, Zone.LINEA_APOYO)
        al.armas.append(arma.uid)
        convertir(g, P0, carta=arma.uid, a="aliado", duracion="fin_de_turno")
        self.assertIs(g.state.tipo_efectivo(arma), CardType.ALIADO)

    def test_un_aliado_si_admite_conversion_temporal(self):
        g = montar_turno(2333)
        al = aliado(g, P0)
        convertir(g, P0, carta=al.uid, a="totem", duracion="fin_de_turno")
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)


class B7Concesiones(unittest.TestCase):
    def test_concesion_permanente_sobrevive_a_conversiones_sucesivas(self):
        """#288 da una habilidad al Totem; #143 lo convierte en Aliado: la
        conserva; al expirar vuelve a Totem con la concesion de #288."""
        g = montar_turno(2340)
        al = aliado(g, P0)
        convertir(g, P0, carta=al.uid, a="totem", duracion="permanente",
                  habilidad={"keywords": ["Indesterrable"],
                             "activadas": [copy.deepcopy(ACTIVADA_ROBAR)]})
        convertir(g, P0, carta=al.uid, a="aliado", duracion="fin_de_turno",
                  habilidad={"keywords": ["Furia"]})
        self.assertTrue(g.es_indesterrable(al))
        self.assertTrue(g.es_con_furia(al))
        self.assertEqual(len(activar(g, al)), 1)
        g.state.expirar_efectos_fin_turno()
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        self.assertTrue(g.es_indesterrable(al))
        self.assertFalse(g.es_con_furia(al))
        self.assertEqual(len(activar(g, al)), 1)

    def test_conversion_sin_habilidad_posterior_suprime_la_concesion_y_expira(self):
        g = montar_turno(2341)
        al = aliado(g, P0)
        convertir(g, P0, carta=al.uid, a="totem", duracion="permanente",
                  habilidad=h_activada())
        self.assertEqual(len(activar(g, al)), 1)
        convertir(g, P0, carta=al.uid, a="aliado", duracion="proximo_turno",
                  sin_habilidad=True)
        self.assertEqual(activar(g, al), [])
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(len(activar(g, al)), 1)

    def test_concesion_sobre_carta_silenciada_queda_suprimida_hasta_que_expire(self):
        g = montar_turno(2342)
        al = aliado(g, P0)
        silencio = g.state.silenciar(al, expiracion=EXP_PROXIMO_TURNO, jugador=P0)
        convertir(g, P0, carta=al.uid, a="totem", duracion="permanente",
                  habilidad=h_activada())
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        self.assertEqual(activar(g, al), [])
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertNotIn(silencio, al.efectos_temporales)
        self.assertEqual(len(activar(g, al)), 1)

    def test_concesion_sobre_carta_protegida_se_conserva(self):
        g = montar_turno(2343)
        al = aliado(g, P0)
        prot = C._Declaracion(
            clave="fixture:protegida", texto="fixture", condiciones=[],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente")
        prot.normalizar()
        g.continuas_declaradas[al.def_id] = [prot]
        g.state.silenciar(al)
        convertir(g, P0, carta=al.uid, a="totem", habilidad=h_activada())
        self.assertTrue(C.protegida(g, al))
        self.assertEqual(len(activar(g, al)), 1)

    def test_tu_en_el_texto_concedido_es_el_controlador_actual(self):
        g = montar_turno(2344)
        rival = aliado(g, P1)
        trig = {"evento": "comienzo_vigilia", "turno": "propio",
                "clave": "comienzo_vigilia:ecl023_roba",
                "op": "secuencia",
                "pasos": [{"v": "robar", "params": {"n": 1, "a": "rival"}}]}
        convertir(g, P0, carta=rival.uid, a="totem",
                  habilidad={"programa": [trig]})
        self.assertEqual(rival.jugador_de_juego, P1)
        # Cambia el controlador: «tu» pasa al nuevo controlador.
        rival.controller = P0
        self.assertEqual(rival.jugador_de_juego, P0)
        self.assertEqual(
            [d.evento for d in g.registro.de(rival.uid)], ["comienzo_vigilia"])
        c = g.entrada_concedida(rival)
        self.assertEqual(len(c["programa"]), 1)


if __name__ == "__main__":
    unittest.main()
