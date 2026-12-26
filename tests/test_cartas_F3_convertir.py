"""F3 etapa 6 (convertir en juego): #181, #232, #180 y #090.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Completas:
#181, #180 y #090. #232 se completo en F4 D.CTORTAL (modos + activada; ver
``test_cartas_oleada3_ctortal.py``; aqui solo el primer modo). No se conectan
#143 (conversion temporal con Furia y Fuerza = coste: etapa 7), #097 (el
oponente elige cuantos Aliados convierte y toma de control) ni #067 (entra
«como» Aliado Bestia sin habilidad: etapa 7); #067 y #143 se cubren a nivel de
motor en ``test_convertir.py`` (CP-025). Criterios: ECL-008 D4/D5, CP-071/072.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, elegir_fixture,
    eventos, jugar_desde_mano, partida, relleno,
)
from test_cartas_F3_agrupar_exhumar import (  # noqa: E402
    a_fase_final, declarar, montar_turno, responder, sin_oro_de_prueba,
)
from test_cartas_F3_silenciar import activar, pasar, resolver  # noqa: E402
from test_continuas_ampliadas import aliado  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def oro_con_habilidad(g, jugador, zona=Zone.RESERVA_ORO):
    d = elegir_fixture(g, [d for d in DB.by_type(CardType.ORO)
                           if d.habilidad.strip()],
                       motivo="Oro con habilidad de fixture")
    return colocar(g, jugador, d.numero, zona)


def jugar_con_oro_virtual(g, inst):
    """Juega ``inst`` desde la Mano pagando con Oro VIRTUAL (no deja cartas de
    Oro de prueba en la mesa, que los filtros de objetivo no pueden leer)."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.generar_oro_virtual(j, DB.get(inst.def_id).coste_oro or 0)
    g.aplicar(Action.jugar(inst.uid))


def sin_habilidad(g, inst):
    return F.filtro_por_nombre("sin_habilidad")(
        g.state.definicion_efectiva(inst), F.Contexto())


def aliado_eterno(g, jugador, zona=Zone.LINEA_DEFENSA):
    return aliado(g, jugador, zona, raza="eterno")


def aliado_no_eterno(g, jugador, zona=Zone.LINEA_DEFENSA):
    d = elegir_fixture(
        g, [d for d in DB.by_type(CardType.ALIADO)
            if "eterno" not in F.razas_de(d) and not d.texto_flags],
        motivo="Aliado no Eterno")
    return colocar(g, jugador, d.numero, zona)


# ===========================================================================
# #181 Sibila Saint Germain
# ===========================================================================
class Sibila181(PlantillaCartas):
    def test_c181_entrada_del_catalogo(self):
        e = self.assert_entrada(181, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(len(e["activadas"]), 1)

    def test_c181_etb_convierte_un_oro_oponente_en_un_oro_sin_habilidad(self):
        g = montar_turno(1810)
        oro = oro_con_habilidad(g, 1)
        otro = oro_con_habilidad(g, 1, Zone.ORO_PAGADO)
        propio = oro_con_habilidad(g, 0)
        sib = colocar(g, 0, 181, Zone.MANO)
        jugar_desde_mano(g, sib)
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertEqual(set(e.candidatos), {oro.uid, otro.uid})  # «oponente»
        g.aplicar(Action.elegir_cartas((oro.uid,)))
        responder(g)
        self.assertFalse(sin_habilidad(g, otro))
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertTrue(sin_habilidad(g, oro))
        self.assertTrue(C.silenciada(g, oro))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertFalse(sin_habilidad(g, propio))
        self.assertIs(DB.get(oro.def_id).tipo, CardType.ORO)
        self.assertTrue(DB.get(oro.def_id).habilidad.strip())   # CardDef intacto
        self.assertEqual(eventos(g, "salida_efecto"), [])
        self.assertTrue(cp(g, "CP-071"))

    def test_c181_etb_sin_oro_oponente_con_habilidad_no_se_utiliza(self):
        """ECL-019 Q2 (CP-060): sin objetivo legal la disparada no se utiliza."""
        g = montar_turno(1811)
        sib = colocar(g, 0, 181, Zone.MANO)
        jugar_desde_mano(g, sib)
        sin_oro_de_prueba(g)
        responder(g)
        self.assertEqual(eventos(g, "convertir"), [])
        self.assertTrue(cp(g, "CP-060"))

    def test_c181_etb_un_oro_silenciado_por_un_tiempo_si_es_objetivo_util(self):
        """Convertir en un Oro sin habilidad es permanente: sobre un silencio
        temporal tiene efecto, asi que supera el umbral del 0 %."""
        g = montar_turno(1812)
        oro = oro_con_habilidad(g, 1)
        g.state.silenciar(oro)
        sib = colocar(g, 0, 181, Zone.MANO)
        jugar_desde_mano(g, sib)
        sin_oro_de_prueba(g)
        responder(g)
        self.assertEqual([e.datos["carta"] for e in eventos(g, "convertir")],
                         [oro.uid])
        self.assertTrue(sin_habilidad(g, oro))

    def _sibila_en_juego(self, seed):
        g = montar_turno(seed)
        sib = colocar(g, 0, 181, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sib)
        return g, sib

    TIPOS = ("aliado", "totem", "oro", "arma", "talisman")

    def _activar_tipo(self, g, sib, tipo):
        """La opcion («elige un tipo») se elige al activar: una accion por tipo."""
        acc = activar(g, sib, self.TIPOS.index(tipo))
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        pasar(g)

    def test_c181_activada_elegir_tipo_las_cartas_de_ese_tipo_pierden_su_habilidad(self):
        g, sib = self._sibila_en_juego(1813)
        a1 = aliado(g, 1)
        a0 = aliado(g, 0)
        t = relleno(g, 1, Zone.LINEA_APOYO, 1, CardType.TOTEM)[0]
        oro = oro_con_habilidad(g, 1)
        self._activar_tipo(g, sib, "aliado")
        for x in (a1, a0, sib):                 # ambos jugadores, y ella misma
            self.assertTrue(C.silenciada(g, x), g.state.nombre_de(x))
        self.assertFalse(C.silenciada(g, t))
        self.assertFalse(C.silenciada(g, oro))

    def test_c181_activada_otro_tipo_afecta_solo_a_ese_tipo(self):
        g, sib = self._sibila_en_juego(1814)
        a1 = aliado(g, 1)
        oro = oro_con_habilidad(g, 1)
        oro_p = oro_con_habilidad(g, 0, Zone.ORO_PAGADO)
        self._activar_tipo(g, sib, "oro")
        self.assertTrue(C.silenciada(g, oro))
        self.assertTrue(C.silenciada(g, oro_p))
        self.assertFalse(C.silenciada(g, a1))
        self.assertFalse(C.silenciada(g, sib))

    def test_c181_activada_dura_hasta_tu_proximo_turno_y_roba_dos(self):
        g, sib = self._sibila_en_juego(1815)
        a1 = aliado(g, 1)
        antes = len(g.state.jugadores[0].mano)
        self._activar_tipo(g, sib, "aliado")
        self.assertEqual(len(g.state.jugadores[0].mano), antes + 2)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertTrue(C.silenciada(g, a1))
        g.state.turno += 2
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(C.silenciada(g, a1))

    def test_c181_activada_una_vez_por_turno(self):
        g, sib = self._sibila_en_juego(1816)
        self._activar_tipo(g, sib, "totem")
        self.assertEqual(activar(g, sib), [])

    def test_c181_activada_tipo_sin_cartas_solo_roba_dos(self):
        g, sib = self._sibila_en_juego(1817)
        antes = len(g.state.jugadores[0].mano)
        self._activar_tipo(g, sib, "talisman")
        self.assertEqual(len(g.state.jugadores[0].mano), antes + 2)
        self.assertFalse(C.silenciada(g, sib))


# ===========================================================================
# #232 Mano de Destruccion (primer modo; completa en F4 D.CTORTAL)
# ===========================================================================
class ManoDeDestruccion232(PlantillaCartas):
    def test_c232_entrada_del_catalogo(self):
        e = self.assert_entrada(232, completo_carta=True)
        self.assertIn("resolucion_talisman", e)

    def test_c232_modo_convierte_un_oro_oponente_en_un_oro_sin_habilidad(self):
        g = montar_turno(2320)
        oro = oro_con_habilidad(g, 1)
        otro = oro_con_habilidad(g, 1, Zone.ORO_PAGADO)
        propio = oro_con_habilidad(g, 0)
        t = colocar(g, 0, 232, Zone.MANO)
        jugar_con_oro_virtual(g, t)
        # Paso A de F4 D.CTORTAL: con un solo modo aplicable no se pregunta
        self.assertEqual(g.elecciones[0].parametro, "objetivo")
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {oro.uid, otro.uid})
        g.aplicar(Action.elegir_cartas((oro.uid,)))
        responder(g)
        self.assertFalse(sin_habilidad(g, otro))
        self.assertTrue(sin_habilidad(g, oro))
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertFalse(sin_habilidad(g, propio))
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c232_sin_oro_oponente_con_habilidad_no_se_puede_jugar(self):
        g = montar_turno(2321)
        colocar(g, 0, 232, Zone.MANO)
        oro_con_habilidad(g, 0)                    # solo propios
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.generar_oro_virtual(0, 1)
        self.assertEqual(
            [a for a in g.acciones_legales(0)
             if a.tipo.name == "JUGAR_CARTA"], [])


# ===========================================================================
# #180 Shango
# ===========================================================================
class Shango180(PlantillaCartas):
    def _shango(self, seed):
        g = montar_turno(seed)
        s = colocar(g, 0, 180, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(s)
        return g, s

    @staticmethod
    def _botadas(g):
        return [len(e.datos["cartas"]) for e in eventos(g, "botar_castillo")]

    def test_c180_entrada_del_catalogo(self):
        e = self.assert_entrada(180, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["fase_final"])
        self.assertEqual(len(e["activadas"]), 1)

    def test_c180_indesterrable(self):
        g, s = self._shango(1800)
        self.assertTrue(g.es_indesterrable(s))

    def test_c180_activada_convierte_un_aliado_en_un_totem_sin_habilidad(self):
        g, s = self._shango(1801)
        rival = aliado(g, 1)
        acc = activar(g, s)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertIn(rival.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        pasar(g)
        self.assertIs(g.state.tipo_efectivo(rival), CardType.TOTEM)
        self.assertIs(rival.zona, Zone.LINEA_APOYO)
        self.assertTrue(C.silenciada(g, rival))
        self.assertIs(DB.get(rival.def_id).tipo, CardType.ALIADO)  # CardDef
        self.assertIs(g.state.tipo_efectivo(s), CardType.ALIADO)
        # CP-025 / D5: como Tótem no tiene Fuerza que aplicar.
        self.assertEqual(g.fuerza_efectiva(rival), 0)
        self.assertEqual(eventos(g, "etb_efecto"), [])
        self.assertTrue(cp(g, "CP-071"))

    def test_c180_activada_solo_si_solo_controlas_eternos(self):
        g, s = self._shango(1802)
        aliado(g, 1)
        self.assertTrue(activar(g, s))
        aliado_no_eterno(g, 0)
        self.assertEqual(activar(g, s), [])
        g2, s2 = self._shango(1803)
        aliado(g2, 1)
        aliado_eterno(g2, 0)
        self.assertTrue(activar(g2, s2))

    def test_c180_activada_una_vez_por_turno_y_en_tu_vigilia(self):
        g, s = self._shango(1804)
        aliado(g, 1)
        aliado(g, 1)
        g.aplicar(activar(g, s)[0])
        resolver(g)
        pasar(g)
        self.assertEqual(activar(g, s), [], "una vez por turno")

    def test_c180_activada_puede_convertir_a_un_aliado_propio_o_a_ella_misma(self):
        g, s = self._shango(1805)
        propio = aliado_eterno(g, 0)
        g.aplicar(activar(g, s)[0])
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {s.uid, propio.uid})

    def test_c180_fase_final_el_oponente_bota_dos_cartas_por_cada_totem_en_juego(self):
        g, s = self._shango(1806)
        relleno(g, 0, Zone.LINEA_APOYO, 1, CardType.TOTEM)
        relleno(g, 1, Zone.LINEA_APOYO, 2, CardType.TOTEM)
        a_fase_final(g)
        responder(g)
        self.assertEqual(self._botadas(g), [6])             # 2 x 3 Totems
        self.assertEqual(eventos(g, "botar_castillo")[0].jugador, 1)

    def test_c180_fase_final_cuenta_los_totems_convertidos(self):
        g, s = self._shango(1807)
        rival = aliado(g, 1)
        g.aplicar(activar(g, s)[0])
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        pasar(g)
        a_fase_final(g)
        responder(g)
        self.assertEqual(self._botadas(g), [2])

    def test_c180_fase_final_solo_en_tu_fase_final(self):
        g, s = self._shango(1808)
        relleno(g, 1, Zone.LINEA_APOYO, 1, CardType.TOTEM)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        a_fase_final(g)
        responder(g)
        self.assertEqual(self._botadas(g), [])


# ===========================================================================
# #090 Juan de Patmos
# ===========================================================================
class JuanDePatmos090(PlantillaCartas):
    def _jugar(self, g):
        j = colocar(g, 0, 90, Zone.MANO)
        jugar_con_oro_virtual(g, j)
        return j

    def test_c090_entrada_del_catalogo(self):
        e = self.assert_entrada(90, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_vigilia"])

    def test_c090_etb_desterrar_una_carta_de_la_mano_para_convertir_y_robar(self):
        g = montar_turno(900)
        oro = oro_con_habilidad(g, 1)
        otro = aliado(g, 1, coste=1)
        caro = aliado(g, 1, coste=4)
        mano = relleno(g, 0, Zone.MANO, 2)
        juan = self._jugar(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        # Un Oro o una carta de coste 2 o menos (Juan, de coste 1, tambien).
        self.assertEqual(set(e.candidatos), {oro.uid, otro.uid, juan.uid})
        self.assertNotIn(caro.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        manos0 = len(g.state.jugadores[0].mano)
        responder(g, elegir=(mano[0].uid,))
        self.assertIs(mano[0].zona, Zone.DESTIERRO)                # coste
        self.assertIs(g.state.tipo_efectivo(otro), CardType.ALIADO)  # mismo tipo
        self.assertTrue(C.silenciada(g, otro))
        self.assertTrue(sin_habilidad(g, otro))
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), manos0 - 1 + 1)  # roba una
        self.assertIs(DB.get(otro.def_id).tipo, CardType.ALIADO)

    def test_c090_etb_convierte_un_oro_en_un_oro_sin_habilidad(self):
        g = montar_turno(901)
        oro = oro_con_habilidad(g, 0)
        relleno(g, 0, Zone.MANO, 1)
        self._jugar(g)
        declarar(g)
        g.aplicar(Action.elegir_cartas((oro.uid,)))
        responder(g)
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertTrue(sin_habilidad(g, oro))

    def test_c090_etb_conserva_la_fuerza_cp025(self):
        g = montar_turno(902)
        obj = aliado(g, 1, coste=2)
        base = DB.get(obj.def_id).fuerza
        relleno(g, 0, Zone.MANO, 1)
        self._jugar(g)
        declarar(g)
        g.aplicar(Action.elegir_cartas((obj.uid,)))
        responder(g)
        self.assertEqual(g.fuerza_efectiva(obj), base)
        self.assertEqual(g.state.definicion_efectiva(obj).fuerza, base)

    def test_c090_etb_sin_carta_en_la_mano_no_se_puede_pagar(self):
        g = montar_turno(903)
        aliado(g, 1, coste=1)
        g.state.jugadores[0].mano.clear()
        self._jugar(g)
        responder(g)
        self.assertEqual(eventos(g, "convertir"), [])

    def test_c090_etb_opcional_se_puede_no_utilizar(self):
        g = montar_turno(904)
        obj = aliado(g, 1, coste=1)
        mano = relleno(g, 0, Zone.MANO, 2)
        self._jugar(g)
        declarar(g, usar=False)
        responder(g)
        self.assertEqual(eventos(g, "convertir"), [])
        self.assertIs(mano[0].zona, Zone.MANO)
        self.assertFalse(C.silenciada(g, obj))

    def _en_juego(self, seed):
        g = montar_turno(seed)
        j = colocar(g, 0, 90, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        sin_oro_de_prueba(g)
        return g, j

    def _a_comienzo_de_vigilia(self, g):
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()

    def test_c090_comienzo_de_vigilia_baraja_una_carta_de_un_cementerio(self):
        g, j = self._en_juego(910)
        c0 = relleno(g, 0, Zone.CEMENTERIO, 1)[0]
        c1 = relleno(g, 1, Zone.CEMENTERIO, 1)[0]
        self._a_comienzo_de_vigilia(g)
        e = g.elecciones[0]
        self.assertEqual(set(e.opciones) & {"barajar", "desterrar"},
                         {"barajar", "desterrar"})
        g.aplicar(Action.elegir_opcion("barajar"))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {c0.uid, c1.uid})      # cualquiera
        g.aplicar(Action.elegir_cartas((c1.uid,)))
        responder(g)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c0.zona, Zone.CEMENTERIO)

    def test_c090_comienzo_de_vigilia_destierra_una_carta_de_un_cementerio(self):
        g, j = self._en_juego(911)
        c0, c1 = relleno(g, 0, Zone.CEMENTERIO, 2)
        self._a_comienzo_de_vigilia(g)
        g.aplicar(Action.elegir_opcion("desterrar"))
        g.aplicar(Action.elegir_cartas((c0.uid,)))
        responder(g)
        self.assertIs(c0.zona, Zone.DESTIERRO)
        self.assertIs(c1.zona, Zone.CEMENTERIO)

    def test_c090_comienzo_de_vigilia_solo_en_tu_vigilia(self):
        g, j = self._en_juego(912)
        relleno(g, 0, Zone.CEMENTERIO, 1)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        self._a_comienzo_de_vigilia(g)
        self.assertFalse(
            g.elecciones and g.elecciones[0].parametro
            == "declaracion_disparadores"
            and g.elecciones[0].jugador == 0)


if __name__ == "__main__":
    unittest.main()
