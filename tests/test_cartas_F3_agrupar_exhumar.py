"""F3 etapas 3-4: cartas de Agrupar y Exhumar conectadas.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Catalogo
real (``datos/programas/F3_agrupar_exhumar.json``).

* #124 Castiel, #144 Magog y #190 Laboratorio Maldito: completas.
* #206 Tumba de la Esperanza (falta «Destruir o Anular») y #096 Expulsar el Mal
  (falta la busqueda en cada Castillo) y #121 Tanin (solo el limite de copias):
  parciales.
* #082 Gog, #061 Sexto Sello, #068 Baphomet, #135, #240, #241, #242, #264 y
  #277/#293 necesitan mecanismos que F3 aun no tiene (Fuerza permanente,
  evento «hace dano», modos «elige hasta dos», convertir, silenciar, sumas de
  costes): se usan en ``test_agrupar_efecto.py`` y ``test_exhumar.py`` como
  fixtures sobre su definicion real.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, TP, Zone, colocar, def_de, eventos,
    jugar_desde_mano, partida, relleno,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from tests import test_anular as A  # noqa: E402
from tests.test_buscar_jugar_talismanes import oros  # noqa: E402

ORO = 227          # Vigilantes (Oro sin habilidades)


def montar_turno(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 14)
    return g


def aliado_de_coste(g, coste):
    # Sin programa de catalogo si queda alguno; si no (al conectar cartas el
    # unico Aliado de coste 4 sin programa dejo de serlo), una conectada:
    # ``colocar`` no registra sus habilidades.
    for con_programa in (False, True):
        d = next((d for d in DB.by_type(CardType.ALIADO)
                  if d.coste_oro == coste
                  and (d.id in g.habilidades) == con_programa
                  and d.texto_flags == 0), None)
        if d is not None:
            return d.numero
    raise StopIteration(f"sin Aliado de coste {coste}")


def poner_aliado(g, jugador, coste, zona=Zone.LINEA_DEFENSA):
    numero = aliado_de_coste(g, coste)
    inst = colocar(g, jugador, numero, zona)
    # ``colocar`` no registra las habilidades IMPRESAS, pero las activadas y las
    # continuas declaradas SI estan vivas en cuanto la carta esta en juego: un
    # Aliado de fixture con respuesta abriria un Paso D que el test no espera
    # (ocurre desde que el catalogo se quedo sin Aliados inertes de ese coste).
    d = def_de(numero)
    g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
    g.continuas_declaradas.pop(d.id, None)
    g.restricciones_declaradas.pop(d.id, None)
    return inst


def sin_oro_de_prueba(g):
    """El Oro de prueba (def_id -1) no tiene definicion legible por los filtros."""
    for p in g.state.jugadores:
        for z in Zone:
            for x in [x for x in p.zona(z) if x.def_id < 0]:
                p.zona(z).remove(x)


def declarar(g, usar=True):
    assert g.elecciones, "no hay declaracion pendiente"
    assert g.elecciones[0].parametro == "declaracion_disparadores"
    g.aplicar(Action.elegir_cartas((-1,) if usar else ()))


def responder(g, elegir=(), limite=12):
    elegir = set(elegir)
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            pref = [u for u in e.candidatos if u in elegir][:e.maximo]
            if len(pref) < e.minimo:
                pref = list(e.candidatos[:e.minimo])
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


def elegir_modo_talisman(g, modo="no_buscar"):
    """Resuelve el Paso A de un Talismán con ``modos_declaracion``."""
    if not g.elecciones:
        return None
    e = g.elecciones[0]
    if e.tipo.value != "opcion" or not e.clave.startswith("talisman_modo"):
        return None
    assert modo in e.opciones, (modo, e.opciones)
    g.aplicar(Action.elegir_opcion(modo))
    return modo


def activar(g, fuente, indice=None):
    return [a for a in g.acciones_legales(0)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
            and (indice is None or a.objetivo == indice)]


def a_fase_final(g):
    g.state.tp = TP.INICIO_FASE_FINAL
    g.auto_avanzar()


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


# ======================================================================
# #124 Castiel
# ======================================================================
class Castiel124(PlantillaCartas):
    def _jugar(self, g):
        c = colocar(g, 0, 124, Zone.MANO)
        jugar_desde_mano(g, c)
        sin_oro_de_prueba(g)
        return c

    def _en_juego(self, g):
        c = colocar(g, 0, 124, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(c)
        return c

    def test_c124_entrada_del_catalogo(self):
        e = self.assert_entrada(124, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida", "fase_final"])

    def test_c124_indestructible(self):
        g = montar_turno(1)
        c = self._en_juego(g)
        self.assertTrue(g.es_indestructible(c))

    def test_c124_etb_baraja_una_carta_oponente_de_coste_3_o_menos(self):
        g = montar_turno(2)
        ok1 = poner_aliado(g, 1, 2)
        ok2 = poner_aliado(g, 1, 3)
        caro = poner_aliado(g, 1, 4)
        propio = poner_aliado(g, 0, 1)
        self._jugar(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {ok1.uid, ok2.uid})
        self.assertNotIn(caro.uid, e.candidatos)
        self.assertNotIn(propio.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((ok2.uid,)))
        self.assertIs(ok2.zona, Zone.CASTILLO)
        self.assertIs(ok1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)

    def test_c124_etb_es_opcional(self):
        g = montar_turno(3)
        ok = poner_aliado(g, 1, 2)
        poner_aliado(g, 1, 3)
        self._jugar(g)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)
        self.assertIs(ok.zona, Zone.LINEA_DEFENSA)

    def test_c124_salida_baraja_una_carta_oponente_de_coste_3_o_menos(self):
        g = montar_turno(4)
        c = self._en_juego(g)
        ok1 = poner_aliado(g, 1, 2)
        ok2 = poner_aliado(g, 1, 3)
        caro = poner_aliado(g, 1, 4)
        propio = poner_aliado(g, 0, 1)
        E.barajar(g, 0, carta=c.uid)          # Indestructible, pero no Inbarajable
        self.assertIs(c.zona, Zone.CASTILLO)
        declarar(g)                            # ECL-014 Q3: declaracion opcional
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {ok1.uid, ok2.uid})
        self.assertNotIn(caro.uid, e.candidatos)
        self.assertNotIn(propio.uid, e.candidatos)
        self.assertEqual((e.minimo, e.maximo), (1, 1))   # «una carta»: exacta
        g.aplicar(Action.elegir_cartas((ok1.uid,)))
        self.assertIs(ok1.zona, Zone.CASTILLO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c124_salida_es_opcional(self):
        """ECL-014 Q3: «puedes» no es «hasta una»: se declara (o se omite) igual
        que el ETB; omitida, no hay eleccion de objetivo ni rastro de uso."""
        g = montar_turno(10)
        c = self._en_juego(g)
        ok = poner_aliado(g, 1, 2)
        E.barajar(g, 0, carta=c.uid)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        declarar(g, usar=False)
        self.assertIs(ok.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)

    def test_c124_salida_declaracion_registra_cp001(self):
        g = montar_turno(13)
        c = self._en_juego(g)
        poner_aliado(g, 1, 2)
        E.barajar(g, 0, carta=c.uid)
        self.assertEqual(cp(g, "CP-001"), [])      # abrir la declaracion no avisa
        declarar(g, usar=False)
        self.assertEqual(len(cp(g, "CP-001")), 1)

    def test_c124_salida_declaracion_la_hace_quien_la_controlaba(self):
        g = montar_turno(14)
        c = self._en_juego(g)
        poner_aliado(g, 1, 2)       # sin objetivo legal no se ofrecería (ECL-019 b)
        E.barajar(g, 0, carta=c.uid)
        self.assertEqual(g.elecciones[0].jugador, 0)

    def test_c124_fase_final_baraja_carta_de_mano_para_agrupar_un_oro(self):
        g = montar_turno(5)
        self._en_juego(g)
        oro = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        mano = relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        declarar(g)
        # El coste (Barajar una carta de la mano) se elige y se paga primero.
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), set(c.uid for c in mano))
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        responder(g)
        self.assertIs(mano[0].zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual([x.datos["carta"] for x in eventos(g, "agrupar_carta")],
                         [oro.uid])

    def test_c124_fase_final_agrupa_un_oro_rival_ecl014_q1(self):
        """ECL-014 Q1 (usuario): «un Oro» admite un Oro del oponente."""
        g = montar_turno(11)
        self._en_juego(g)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        mano = relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        declarar(g)
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        responder(g)
        self.assertIs(ajeno.zona, Zone.RESERVA_ORO)
        self.assertIn(ajeno, g.state.jugadores[1].reserva_oro)

    def test_c124_fase_final_con_oro_propio_y_rival_elige_por_uid(self):
        g = montar_turno(12)
        self._en_juego(g)
        propio = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        mano = relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        declarar(g)
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {propio.uid, ajeno.uid})
        g.aplicar(Action.elegir_cartas((ajeno.uid,)))
        responder(g)
        self.assertIs(ajeno.zona, Zone.RESERVA_ORO)
        self.assertIs(propio.zona, Zone.ORO_PAGADO)

    def test_c124_fase_final_requiere_un_oro_que_cambie_de_zona(self):
        """ECL-008 D11 / caso 18: sin Oro en Oro Pagado la habilidad no se usa
        y no se paga ningun coste."""
        g = montar_turno(6)
        self._en_juego(g)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)     # ya agrupado: no cuenta
        mano = relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        self.assertFalse([e for e in g.elecciones
                          if e.parametro == "declaracion_disparadores"])
        self.assertEqual(eventos(g, "agrupar_carta"), [])
        self.assertTrue(all(c.zona is Zone.MANO for c in mano[:1]))

    def test_c124_fase_final_un_oro_bloqueado_no_es_agrupable(self):
        from myl.engine.cards import EFECTO_NO_AGRUPABLE, EXP_TURNO_ORDINAL

        g = montar_turno(7)
        self._en_juego(g)
        oro = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        g.state.agregar_efecto_temporal(
            oro, EFECTO_NO_AGRUPABLE, expiracion=EXP_TURNO_ORDINAL,
            desde_turno=g.state.turno, hasta_turno=g.state.turno,
            alcance="todo")
        relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        self.assertFalse([e for e in g.elecciones
                          if e.parametro == "declaracion_disparadores"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c124_fase_final_sin_carta_en_la_mano_no_se_puede_pagar(self):
        g = montar_turno(8)
        self._en_juego(g)
        oro = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        g.state.jugadores[0].mano.clear()
        a_fase_final(g)
        self.assertFalse([e for e in g.elecciones
                          if e.parametro == "declaracion_disparadores"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c124_fase_final_solo_en_la_fase_final_propia(self):
        g = montar_turno(9)
        self._en_juego(g)
        oro = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        relleno(g, 0, Zone.MANO, 2)
        g.state.turno_de = g.state.activo = 1
        a_fase_final(g)                       # Fase Final del rival
        self.assertFalse([e for e in g.elecciones
                          if e.parametro == "declaracion_disparadores"])
        self.assertEqual(eventos(g, "agrupar_carta"), [])


# ======================================================================
# #144 Magog
# ======================================================================
class Magog144(PlantillaCartas):
    def _montar(self, seed):
        g = montar_turno(seed)
        magog = colocar(g, 0, 144, Zone.LINEA_APOYO)
        return g, magog

    def test_c144_entrada_del_catalogo(self):
        e = self.assert_entrada(144, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

    def test_c144_elige_un_oro_que_no_podra_agruparse_el_proximo_turno(self):
        g, magog = self._montar(21)
        propio = colocar(g, 0, ORO, Zone.RESERVA_ORO)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        g.aplicar(activar(g, magog, 0)[0])
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {propio.uid, ajeno.uid})
        g.aplicar(Action.elegir_cartas((ajeno.uid,)))
        st = g.state
        # No rige en el turno actual (CP-053)...
        self.assertTrue(st.puede_agruparse(ajeno, por_efecto=True)[0])
        self.assertEqual(len(cp(g, "CP-053")), 1)
        # ...y bloquea la Agrupacion natural del rival en el turno siguiente.
        g._fase_final()
        self.assertEqual(st.turno_de, 1)
        g.auto_avanzar()
        self.assertIs(ajeno.zona, Zone.ORO_PAGADO)
        ev = eventos(g, "agrupar")[-1]
        self.assertIn(ajeno.uid, ev.datos["bloqueadas"])
        self.assertEqual(len(cp(g, "CP-052")), 1)
        # Expira al terminar ese turno: en la siguiente Agrupacion rival se mueve.
        g._concluir_efectos_de_turno()  # paso c (CP-056 / U2)
        g._fase_final()
        self.assertEqual(ajeno.efectos_temporales, [])

    def test_c144_el_oro_elegido_puede_agruparse_por_efecto_el_turno_actual(self):
        g, magog = self._montar(22)
        oro = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        g.aplicar(activar(g, magog, 0)[0])      # unico Oro: se marca solo
        self.assertFalse(g.elecciones)
        self.assertTrue(g.state.agrupar_carta(oro, por_efecto=True))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        # pero la restriccion lo acompana y bloquea el turno siguiente
        g.state.mover(oro, Zone.ORO_PAGADO, razon="oro_pagado")
        g.state.turno += 1
        self.assertFalse(g.state.puede_agruparse(oro, por_efecto=True)[0])

    def test_c144_sin_oros_en_juego_no_se_ofrece(self):
        g, magog = self._montar(23)
        colocar(g, 0, ORO, Zone.MANO)
        self.assertEqual(activar(g, magog, 0), [])

    def test_c144_una_vez_por_turno(self):
        g, magog = self._montar(24)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        g.aplicar(activar(g, magog, 0)[0])
        self.assertEqual(activar(g, magog, 0), [])

    def test_c144_solo_en_tu_vigilia(self):
        g, magog = self._montar(25)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        self.assertEqual(activar(g, magog, 0), [])

    def test_c144_destruye_un_aliado_de_coste_3_o_menos_y_roba(self):
        g, magog = self._montar(26)
        ok = poner_aliado(g, 1, 3)
        otro = poner_aliado(g, 0, 1)
        caro = poner_aliado(g, 1, 4)
        mano = len(g.state.jugadores[0].mano)
        g.aplicar(activar(g, magog, 1)[0])
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {ok.uid, otro.uid})
        self.assertNotIn(caro.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((ok.uid,)))
        self.assertIs(ok.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), mano + 1)

    def test_c144_sin_aliado_legal_no_se_activa_aunque_pueda_robar(self):
        """ECL-019 Q1 (Goetia, 08:642-645): «Destruir un Aliado ... y Robar»
        tiene una parte con objetivo; sin Aliado legal la habilidad no puede
        utilizarse, aunque el robo pudiera resolverse."""
        g, magog = self._montar(27)
        poner_aliado(g, 1, 4)                      # coste 4: no es objetivo
        self.assertEqual(activar(g, magog, 1), [])

    def test_c144_cada_activada_tiene_su_propio_uso_por_turno(self):
        g, magog = self._montar(28)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        poner_aliado(g, 1, 2)
        g.aplicar(activar(g, magog, 0)[0])
        self.assertTrue(activar(g, magog, 1))
        g.aplicar(activar(g, magog, 1)[0])
        responder(g)
        self.assertEqual(activar(g, magog, 1), [])


# ======================================================================
# #190 Laboratorio Maldito
# ======================================================================
class Laboratorio190(PlantillaCartas):
    def _montar(self, seed, zona=Zone.RESERVA_ORO):
        g = montar_turno(seed)
        lab = colocar(g, 0, 190, zona)
        return g, lab

    def test_c190_entrada_del_catalogo(self):
        e = self.assert_entrada(190, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

    def test_c190_pagar_este_oro_busca_un_aliado_en_el_castillo(self):
        g, lab = self._montar(31)
        castillo = g.state.jugadores[0].castillo
        castillo.clear()
        aliado = colocar(g, 0, 124, Zone.CASTILLO)
        otro = colocar(g, 0, ORO, Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 5)
        g.aplicar(activar(g, lab, 0)[0])
        self.assertIs(lab.zona, Zone.ORO_PAGADO)          # coste: pagar este Oro
        responder(g, {aliado.uid})
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertFalse(g.elecciones)

    def test_c190_pagar_exige_el_oro_en_la_reserva(self):
        g, lab = self._montar(32, zona=Zone.ORO_PAGADO)
        self.assertEqual(activar(g, lab, 0), [])

    def test_c190_pagar_solo_en_tu_vigilia(self):
        g, lab = self._montar(33)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        self.assertEqual(activar(g, lab, 0), [])

    def test_c190_un_aliado_del_cementerio_gana_exhumar_por_el_turno(self):
        g, lab = self._montar(34)
        al = colocar(g, 0, 124, Zone.CEMENTERIO)
        self.assertFalse(tiene_exhumar(al))
        g.aplicar(activar(g, lab, 1)[0])
        self.assertFalse(g.elecciones)                   # unico candidato
        self.assertTrue(tiene_exhumar(al))
        self.assertEqual(g.exhumables(0), [al])
        g.state.expirar_efectos_fin_turno()               # Fase Final
        self.assertFalse(tiene_exhumar(al))

    def test_c190_la_exhumar_concedida_permite_jugarlo_desde_el_cementerio(self):
        g, lab = self._montar(35)
        al = colocar(g, 0, 124, Zone.CEMENTERIO)
        g.aplicar(activar(g, lab, 1)[0])
        oros(g, 0, 2)
        self.assertIn(Action.jugar(al.uid, via_exhumar=True), g.acciones_legales(0))
        g.aplicar(Action.jugar(al.uid, via_exhumar=True))
        responder(g)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)

    def test_c190_elige_entre_los_aliados_del_cementerio(self):
        g, lab = self._montar(36)
        a1 = colocar(g, 0, 124, Zone.CEMENTERIO)
        a2 = colocar(g, 0, 68, Zone.CEMENTERIO)           # ya tiene Exhumar
        t = colocar(g, 0, 241, Zone.CEMENTERIO)           # Talisman: no es Aliado
        g.aplicar(activar(g, lab, 1)[0])
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {a1.uid, a2.uid})
        self.assertNotIn(t.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((a1.uid,)))
        self.assertTrue(tiene_exhumar(a1))

    def test_c190_la_concesion_se_pierde_al_salir_del_cementerio(self):
        g, lab = self._montar(37)
        al = colocar(g, 0, 124, Zone.CEMENTERIO)
        g.aplicar(activar(g, lab, 1)[0])
        g.state.mover(al, Zone.MANO, razon="prueba")
        self.assertFalse(tiene_exhumar(al))

    def test_c190_sin_aliado_en_el_cementerio_no_se_ofrece(self):
        g, lab = self._montar(38)
        colocar(g, 0, 241, Zone.CEMENTERIO)
        self.assertEqual(activar(g, lab, 1), [])

    def test_c190_una_vez_por_turno(self):
        g, lab = self._montar(39)
        colocar(g, 0, 124, Zone.CEMENTERIO)
        g.aplicar(activar(g, lab, 1)[0])
        self.assertEqual(activar(g, lab, 1), [])

    def test_c190_se_puede_activar_desde_el_oro_pagado(self):
        g, lab = self._montar(40, zona=Zone.ORO_PAGADO)
        colocar(g, 0, 124, Zone.CEMENTERIO)
        self.assertTrue(activar(g, lab, 1))


# ======================================================================
# #206 Tumba de la Esperanza (parcial)
# ======================================================================
class Tumba206(PlantillaCartas):
    def _montar(self, seed):
        g = montar_turno(seed)
        tumba = colocar(g, 0, 206, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(tumba)
        return g, tumba

    def test_c206_entrada_del_catalogo_parcial(self):
        e = self.assert_entrada(206, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["fase_final"])
        self.assertEqual(len(e["activadas"]), 2)

    def test_c206_descarta_una_carta_para_robar_dos(self):
        g, tumba = self._montar(51)
        mano = relleno(g, 0, Zone.MANO, 2)
        g.aplicar(activar(g, tumba)[0])
        responder(g, {mano[0].uid})
        self.assertIs(mano[0].zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1 + 2)

    def test_c206_descartar_exige_una_carta_en_la_mano(self):
        g, tumba = self._montar(52)
        g.state.jugadores[0].mano.clear()
        self.assertEqual(activar(g, tumba), [])

    def test_c206_robar_dos_una_vez_por_turno(self):
        g, tumba = self._montar(53)
        relleno(g, 0, Zone.MANO, 3)
        g.aplicar(activar(g, tumba)[0])
        responder(g)
        self.assertEqual(activar(g, tumba), [])

    def test_c206_fase_final_destierra_carta_de_mano_para_agrupar_un_oro(self):
        g, tumba = self._montar(54)
        oro = colocar(g, 0, ORO, Zone.ORO_PAGADO)
        mano = relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), set(c.uid for c in mano))
        g.aplicar(Action.elegir_cartas((mano[1].uid,)))
        responder(g)
        self.assertIs(mano[1].zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c206_fase_final_agrupa_un_oro_rival_ecl014_q1(self):
        g, tumba = self._montar(56)
        ajeno = colocar(g, 1, ORO, Zone.ORO_PAGADO)
        mano = relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        declarar(g)
        g.aplicar(Action.elegir_cartas((mano[1].uid,)))
        responder(g)
        self.assertIs(mano[1].zona, Zone.DESTIERRO)
        self.assertIs(ajeno.zona, Zone.RESERVA_ORO)

    def test_c206_fase_final_sin_oro_agrupable_no_se_declara(self):
        g, tumba = self._montar(55)
        relleno(g, 0, Zone.MANO, 2)
        a_fase_final(g)
        self.assertFalse([e for e in g.elecciones
                          if e.parametro == "declaracion_disparadores"])


# ======================================================================
# #096 Expulsar el Mal (parcial)
# ======================================================================
class Expulsar096(PlantillaCartas):
    def _montar(self, seed):
        g = A.preparar(seed, 0, "siempre")
        exp = colocar(g, 1, 96, Zone.MANO)
        oros(g, 1, 1)
        return g, exp

    def test_c096_entrada_del_catalogo(self):
        e = self.assert_entrada(96, completo_carta=True)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["mano", "destierro", "no_buscar"])
        ranura = modos[0]["objetivos_declaracion"][0]
        self.assertIs(ranura["con_exhumar"], True)
        rama = modos[0]["programa"][1]
        self.assertEqual(rama["op"], "si")
        self.assertEqual(rama["condicion"]["filtro"], "coste_2_o_menos")

    def test_c096_anula_una_carta_con_exhumar_jugada_desde_la_mano_y_la_destierra(self):
        g, exp = self._montar(61)
        b = colocar(g, 0, 68, Zone.MANO)               # Baphomet: Exhumar impreso
        oros(g, 0, 2)
        g.aplicar(Action.jugar(b.uid))
        self.assertIn(Action.jugar(exp.uid), g.acciones_legales(1))
        g.aplicar(Action.jugar(exp.uid))
        elegir_modo_talisman(g, "no_buscar")
        A.pasar_ventanas(g)
        self.assertIs(b.zona, Zone.DESTIERRO)
        ev = eventos(g, "jugada_anulada")[0]
        self.assertEqual(ev.datos["destino"], Zone.DESTIERRO.value)
        self.assertEqual(ev.datos["por"], exp.uid)
        self.assertIs(exp.zona, Zone.CEMENTERIO)       # el Talisman se resolvio
        # CP-054: «carta con Exhumar» es una caracteristica, no la via de juego.
        self.assertEqual(len(cp(g, "CP-054")), 1)

    def test_c096_no_se_ofrece_contra_una_carta_sin_exhumar(self):
        g, exp = self._montar(62)
        c = colocar(g, 0, 124, Zone.MANO)
        oros(g, 0, 2)
        g.aplicar(Action.jugar(c.uid))
        self.assertNotIn(Action.jugar(exp.uid), g.acciones_legales(1))

    def test_c096_la_exhumar_concedida_cuenta(self):
        from myl.engine.cards import EFECTO_KEYWORDS, EXP_FIN_TURNO
        from myl.engine.keywords import KW_EXHUMAR

        g, exp = self._montar(63)
        c = colocar(g, 0, 124, Zone.MANO)
        g.state.agregar_efecto_temporal(
            c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO, flags=KW_EXHUMAR)
        oros(g, 0, 2)
        g.aplicar(Action.jugar(c.uid))
        self.assertIn(Action.jugar(exp.uid), g.acciones_legales(1))

    def test_c096_anula_tambien_una_carta_jugada_por_exhumar(self):
        g, exp = self._montar(64)
        b = colocar(g, 0, 68, Zone.CEMENTERIO)
        oros(g, 0, 2)
        g.aplicar(Action.jugar(b.uid, via_exhumar=True))
        g.aplicar(Action.jugar(exp.uid))
        elegir_modo_talisman(g, "no_buscar")
        A.pasar_ventanas(g)
        self.assertIs(b.zona, Zone.DESTIERRO)
        # La carta ya era Exhumar por la via: no es la divergencia de CP-054.
        self.assertEqual(cp(g, "CP-054"), [])

    def test_c096_una_carta_que_pierde_la_habilidad_no_es_objetivo_valido(self):
        """ECL-009 D3 punto 5: se revalida en el Paso E (CP-041)."""
        from myl.engine.cards import EFECTO_KEYWORDS, EXP_FIN_TURNO
        from myl.engine.keywords import KW_EXHUMAR

        g, exp = self._montar(65)
        c = colocar(g, 0, 124, Zone.MANO)
        ef = g.state.agregar_efecto_temporal(
            c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO, flags=KW_EXHUMAR)
        oros(g, 0, 2)
        g.aplicar(Action.jugar(c.uid))
        g.aplicar(Action.jugar(exp.uid))
        c.efectos_temporales.remove(ef)      # pierde la habilidad antes del Paso E
        A.pasar_ventanas(g)
        self.assertIsNot(c.zona, Zone.DESTIERRO)


# ======================================================================
# #121 Tanin (parcial: solo el limite de copias)
# ======================================================================
class Tanin121(PlantillaCartas):
    def test_c121_entrada_del_catalogo(self):
        e = self.assert_entrada(121, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        self.assertEqual(e["reduccion_por_botar"], {"minimo": 1})

    def test_c121_no_puedes_controlar_mas_copias(self):
        g = montar_turno(71)
        colocar(g, 0, 121, Zone.LINEA_DEFENSA)
        otra = colocar(g, 0, 121, Zone.MANO)
        oros(g, 0, 3)
        self.assertFalse(g.puede_entrar_en_juego(otra, 0, via="jugar")[0])
        self.assertNotIn(Action.jugar(otra.uid), g.acciones_legales(0))

    def test_c121_tampoco_exhumada(self):
        g = montar_turno(72)
        colocar(g, 0, 121, Zone.LINEA_DEFENSA)
        otra = colocar(g, 0, 121, Zone.CEMENTERIO)
        oros(g, 0, 3)
        self.assertEqual(g.exhumables(0), [otra])      # tiene Exhumar...
        self.assertNotIn(Action.jugar(otra.uid, via_exhumar=True),
                         g.acciones_legales(0))         # ...pero el limite manda

    def test_c121_exhumado_sin_otra_copia_entra(self):
        g = montar_turno(73)
        t = colocar(g, 0, 121, Zone.CEMENTERIO)
        oros(g, 0, 3)
        self.assertIn(Action.jugar(t.uid, via_exhumar=True), g.acciones_legales(0))


if __name__ == "__main__":
    unittest.main()
