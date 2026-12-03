"""F4 oleada 3 / D.HIST: historial del turno por jugador.

Contrato (ECL-005 Q9 para las jugadas; DAR 5 para los turnos):

* PlayerState.historial guarda registros del turno en curso y de los dos
  anteriores. Eventos: jugada (desde el final del Paso B, tambien si luego
  se anula; tipo y coste B1), entrada (toda carta que entra en juego bajo
  su control), ataque (un registro por Aliado declarado), dano_hecho y
  dano_recibido (dano de combate al Castillo) y barajo (cartas que el
  jugador Baraja).
* Este turno = el turno global en curso. Turno propio anterior = el turno
  anterior de ese jugador (dos turnos atras en su turno; uno atras en el del
  rival). Se descarta lo anterior a eso al empezar cada turno.
* La condicion historial y la cantidad dinamica historial son PURAS.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, TP, Zone, colocar, elegir_fixture, eventos,
    jugar_desde_mano, partida, poner_oro_en_reserva, relleno,
)
from myl.engine import condiciones as COND  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1


def nueva(seed):
    """Partida de la plantilla sin el historial del reparto inicial (el Oro
    inicial entra en el turno 0)."""
    g = partida(seed)
    for p in g.state.jugadores:
        p.historial.clear()
    return g


def def_sin_programa(g, tipo, coste_min=None, coste_max=None):
    candidatas = []
    for d in DB.all():
        if d.tipo is not tipo:
            continue
        if tipo is not CardType.ORO:
            if d.coste_oro is None:
                continue
            if coste_min is not None and d.coste_oro < coste_min:
                continue
            if coste_max is not None and d.coste_oro > coste_max:
                continue
        candidatas.append(d)
    return elegir_fixture(g, candidatas, motivo="carta de relleno")


def colocar_def(g, d, jugador, zona):
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def jugar_aliado(g, jugador=P0, coste_min=1, coste_max=None):
    d = def_sin_programa(g, CardType.ALIADO, coste_min, coste_max)
    inst = colocar_def(g, d, jugador, Zone.MANO)
    jugar_desde_mano(g, inst)
    return inst, d


def registros(g, jugador, evento=None):
    return [r for r in g.state.jugadores[jugador].historial
            if evento is None or r.evento == evento]


def cond(**kw):
    base = {"tipo": "historial", "turno": "este", "evento": "jugada"}
    base.update(kw)
    return base


def snapshot(g):
    st = g.state
    return (len(st.log.events), g.rng.getstate(), st.rng.getstate(),
            [(len(p.historial), p.jugadas_este_turno) for p in st.jugadores])


def pasar_turno(g):
    """Cierra el turno en curso (como la Fase Final) y empieza el siguiente."""
    g._avanzar_turno()


class Registro(unittest.TestCase):
    def test_jugada_de_aliado_se_registra_con_tipo_y_coste(self):
        g = nueva(11)
        inst, d = jugar_aliado(g, coste_min=1)
        rs = registros(g, P0, "jugada")
        self.assertEqual(len(rs), 1)
        r = rs[0]
        self.assertEqual((r.uid, r.tipo_carta, r.turno),
                         (inst.uid, "aliado", g.state.turno))
        self.assertEqual(r.coste, d.coste_oro)
        self.assertEqual(registros(g, P1), [])

    def test_la_jugada_cuenta_desde_el_final_del_paso_b(self):
        # ECL-005 Q9: cuenta desde el final del Paso B, aunque luego se anule.
        # Se comprueba en el punto de registro: al llegar al Paso D ya consta.
        g = nueva(12)
        d = def_sin_programa(g, CardType.ALIADO, 1)
        inst = colocar_def(g, d, P0, Zone.MANO)
        vistos = []
        orig = g._paso_d_y_e_jugada

        def espia(*a, **k):
            vistos.append(len(registros(g, P0, "jugada")))
            return orig(*a, **k)

        g._paso_d_y_e_jugada = espia
        jugar_desde_mano(g, inst)
        self.assertEqual(vistos[0], 1)

    def test_jugada_de_otro_jugador_se_asigna_a_quien_la_juega(self):
        g = nueva(13)
        g.state.registrar_historial(P1, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(len(registros(g, P1, "jugada")), 1)
        self.assertEqual(registros(g, P0), [])

    def test_oro_puesto_en_la_reserva_registra_entrada_de_oro(self):
        g = nueva(14)
        d = def_sin_programa(g, CardType.ORO)
        oro = colocar_def(g, d, P0, Zone.MANO)
        poner_oro_en_reserva(g, oro)
        rs = registros(g, P0, "entrada")
        self.assertEqual([(r.uid, r.tipo_carta) for r in rs],
                         [(oro.uid, "oro")])

    def test_entrada_por_efecto_se_registra_al_controlador(self):
        g = nueva(15)
        d = def_sin_programa(g, CardType.ORO)
        oro = colocar_def(g, d, P1, Zone.CEMENTERIO)
        g.state.mover(oro, Zone.RESERVA_ORO, controlador=P0, razon="prueba")
        self.assertEqual(len(registros(g, P0, "entrada")), 1)
        self.assertEqual(registros(g, P1, "entrada"), [])

    def test_ataque_registra_un_registro_por_aliado(self):
        g = nueva(16)
        relleno(g, P1, Zone.CASTILLO, 8)
        a = relleno(g, P0, Zone.LINEA_DEFENSA, 2)
        for c in a:
            c.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([c.uid for c in a]))
        rs = registros(g, P0, "ataque")
        self.assertEqual({r.uid for r in rs}, {c.uid for c in a})
        for r in rs:
            self.assertEqual(r.token,
                             g.state.jugadores[P0].find(r.uid).orden_entrada)

    def test_dano_de_combate_se_registra_hecho_y_recibido(self):
        g = nueva(17)
        relleno(g, P1, Zone.CASTILLO, 10)
        a = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        a.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([a.uid]))
        fuerza = g.fuerza_efectiva(a)
        g._asignar_dano()
        hecho = registros(g, P0, "dano_hecho")
        self.assertEqual([(r.uid, r.cantidad) for r in hecho],
                         [(a.uid, fuerza)])
        recibido = registros(g, P1, "dano_recibido")
        self.assertEqual(sum(r.cantidad for r in recibido), fuerza)

    def test_aliado_bloqueado_sin_dano_no_registra_dano(self):
        g = nueva(18)
        relleno(g, P1, Zone.CASTILLO, 10)
        a = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        b = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        a.turno_entrada_juego = b.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([a.uid]))
        g.bloqueos = {b.uid: a.uid}
        # el bloqueador iguala la Fuerza del atacante: nadie hace dano
        b.fuerza_mod = g.fuerza_efectiva(a) - g.db.get(b.def_id).fuerza
        g._asignar_dano()
        self.assertEqual(registros(g, P0, "dano_hecho"), [])
        self.assertEqual(registros(g, P1, "dano_recibido"), [])

    def test_barajar_cartas_registra_al_que_baraja_y_cero_cartas_no(self):
        g = nueva(19)
        relleno(g, P0, Zone.CASTILLO, 6)
        cartas = relleno(g, P0, Zone.CEMENTERIO, 2)
        E.aplicar(g, ["barajar"], P0, n=0, objetivo="cementerio")
        self.assertEqual(registros(g, P0, "barajo"), [])
        g.state.mover(cartas[0], Zone.CASTILLO, index="fondo",
                      razon="barajada")
        self.assertEqual(sum(r.cantidad for r in registros(g, P0, "barajo")),
                         1)

    def test_mulligan_no_cuenta_como_barajar(self):
        g = nueva(20)
        relleno(g, P0, Zone.CASTILLO, 6)
        c = relleno(g, P0, Zone.MANO, 1)[0]
        g.state.mover(c, Zone.CASTILLO, index="fondo",
                      razon="mulligan_devuelta")
        self.assertEqual(registros(g, P0, "barajo"), [])


class TurnoYReinicio(unittest.TestCase):
    def _jugada(self, g, jugador):
        g.state.registrar_historial(jugador, "jugada", tipo_carta="aliado",
                                    coste=1)

    def test_este_turno_se_vacia_al_cambiar_de_turno(self):
        g = nueva(21)
        self._jugada(g, P0)
        self.assertTrue(COND.evaluar(g, P0, cond()))
        pasar_turno(g)
        pasar_turno(g)
        self.assertFalse(COND.evaluar(g, P0, cond()))

    def test_anterior_propio_en_el_turno_propio_mira_dos_turnos_atras(self):
        g = nueva(22)
        g.state.turno_de = g.state.activo = P0
        self._jugada(g, P0)
        pasar_turno(g)
        self._jugada(g, P1)
        pasar_turno(g)
        self.assertEqual(g.state.turno_de, P0)
        self.assertTrue(COND.evaluar(g, P0, cond(turno="anterior_propio")))
        self.assertTrue(COND.evaluar(g, P1, cond(turno="anterior_propio")))
        self.assertEqual(g.state.turno_historial(P0, "anterior_propio"),
                         g.state.turno - 2)

    def test_anterior_propio_en_el_turno_del_rival_mira_el_turno_inmediato(self):
        g = nueva(23)
        g.state.turno_de = g.state.activo = P0
        self._jugada(g, P0)
        pasar_turno(g)
        self.assertEqual(g.state.turno_de, P1)
        self.assertTrue(COND.evaluar(g, P0, cond(turno="anterior_propio")))
        self.assertFalse(COND.evaluar(g, P1, cond(turno="anterior_propio")))
        self.assertEqual(g.state.turno_historial(P0, "anterior_propio"),
                         g.state.turno - 1)

    def test_lo_de_hace_mas_de_un_turno_propio_se_descarta(self):
        g = nueva(24)
        self._jugada(g, P0)
        for _ in range(4):
            pasar_turno(g)
        self.assertEqual(registros(g, P0), [])

    def test_lo_hecho_en_turno_ajeno_no_es_del_turno_propio_anterior(self):
        g = nueva(25)
        g.state.turno_de = g.state.activo = P0
        pasar_turno(g)
        self._jugada(g, P0)
        pasar_turno(g)
        self.assertEqual(g.state.turno_de, P0)
        self.assertFalse(COND.evaluar(g, P0, cond(turno="anterior_propio")))

    def test_los_contadores_antiguos_siguen_su_curso(self):
        g = nueva(26)
        g.state.jugadores[P0].ataco_este_turno = True
        pasar_turno(g)
        pasar_turno(g)
        self.assertTrue(g.state.jugadores[P0].ataco_turno_anterior)


class Condicion(unittest.TestCase):
    def setUp(self):
        self.g = nueva(31)
        self.st = self.g.state

    def reg(self, jugador, **kw):
        kw.setdefault("tipo_carta", "aliado")
        kw.setdefault("coste", 1)
        self.st.registrar_historial(jugador, "jugada", **kw)

    def test_minimo_por_defecto_es_uno(self):
        self.assertFalse(COND.evaluar(self.g, P0, cond()))
        self.reg(P0)
        self.assertTrue(COND.evaluar(self.g, P0, cond()))

    def test_min_y_max(self):
        self.reg(P0)
        self.assertFalse(COND.evaluar(self.g, P0, cond(min=2)))
        self.reg(P0)
        self.assertTrue(COND.evaluar(self.g, P0, cond(min=2)))
        self.assertFalse(COND.evaluar(self.g, P0, cond(max=1)))
        self.assertTrue(COND.evaluar(self.g, P0, cond(max=2)))

    def test_max_cero_es_ninguno(self):
        self.assertTrue(COND.evaluar(self.g, P0, cond(max=0)))
        self.reg(P0)
        self.assertFalse(COND.evaluar(self.g, P0, cond(max=0)))

    def test_filtra_por_tipo_y_lista_de_tipos(self):
        self.reg(P0, tipo_carta="talisman")
        self.assertFalse(COND.evaluar(self.g, P0, cond(tipo_carta="aliado")))
        self.assertTrue(COND.evaluar(self.g, P0, cond(tipo_carta="talisman")))
        self.assertTrue(COND.evaluar(
            self.g, P0, cond(tipo_carta=["aliado", "talisman"])))

    def test_coste_minimo_y_maximo(self):
        self.reg(P0, coste=0)
        self.assertFalse(COND.evaluar(self.g, P0, cond(coste_min=1)))
        self.reg(P0, coste=3)
        self.assertTrue(COND.evaluar(self.g, P0, cond(coste_min=1)))
        self.assertTrue(COND.evaluar(self.g, P0, cond(coste_max=0)))
        self.assertFalse(COND.evaluar(self.g, P0, cond(coste_min=4)))

    def test_jugador_rival(self):
        self.reg(P1)
        self.assertFalse(COND.evaluar(self.g, P0, cond()))
        self.assertTrue(COND.evaluar(self.g, P0, cond(jugador="rival")))

    def test_fuente_solo_cuenta_los_registros_de_esa_copia(self):
        a = relleno(self.g, P0, Zone.LINEA_ATAQUE, 2)
        self.st.registrar_historial(P0, "ataque", inst=a[0])
        c = {"tipo": "historial", "turno": "este", "evento": "ataque",
             "fuente": True}
        self.assertTrue(COND.evaluar(self.g, P0, c, fuente=a[0]))
        self.assertFalse(COND.evaluar(self.g, P0, c, fuente=a[1]))
        self.assertFalse(COND.evaluar(self.g, P0, c))

    def test_fuente_ya_no_es_la_misma_copia_si_salio_y_volvio(self):
        a = relleno(self.g, P0, Zone.LINEA_ATAQUE, 1)[0]
        self.st.registrar_historial(P0, "ataque", inst=a)
        self.st.mover(a, Zone.CEMENTERIO, razon="prueba")
        self.st.mover(a, Zone.LINEA_DEFENSA, razon="prueba")
        c = {"tipo": "historial", "turno": "este", "evento": "ataque",
             "fuente": True}
        self.assertFalse(COND.evaluar(self.g, P0, c, fuente=a))

    def test_filtro_por_nombre_de_filtro(self):
        d = def_sin_programa(self.g, CardType.ALIADO, 1)
        self.st.registrar_historial(
            P0, "jugada", tipo_carta="aliado", coste=1, def_id=d.id)
        self.assertTrue(COND.evaluar(self.g, P0, cond(filtro="aliado")))
        self.assertFalse(COND.evaluar(self.g, P0, cond(filtro="oro")))

    def test_formas_invalidas_no_se_cumplen_y_validar_las_rechaza(self):
        malas = [
            cond(evento="inventado"), cond(turno="ayer"),
            cond(tipo_carta="dragon"), cond(min=-1), cond(coste_min="x"),
            cond(jugador="nadie"), cond(filtro="no_existe"),
            cond(fuente="si"),
        ]
        for m in malas:
            with self.assertRaises(ValueError, msg=repr(m)):
                COND.validar(m)
            self.assertFalse(COND.evaluar(self.g, P0, m), repr(m))

    def test_controlas_tipos_suma_armas_y_totems(self):
        c = {"tipo": "controlas_tipos", "tipos": ["arma", "totem"], "n": 2}
        self.assertFalse(COND.evaluar(self.g, P0, c))
        relleno(self.g, P0, Zone.LINEA_APOYO, 1, CardType.ARMA)
        self.assertFalse(COND.evaluar(self.g, P0, c))
        relleno(self.g, P0, Zone.LINEA_APOYO, 1, CardType.TOTEM)
        self.assertTrue(COND.evaluar(self.g, P0, c))
        self.assertFalse(COND.evaluar(self.g, P1, c))

    def test_evaluar_es_puro(self):
        self.reg(P0)
        a = relleno(self.g, P0, Zone.LINEA_ATAQUE, 1)[0]
        antes = snapshot(self.g)
        for c in (cond(), cond(max=0), cond(turno="anterior_propio"),
                  cond(jugador="rival", coste_min=1),
                  {"tipo": "historial", "turno": "este", "evento": "ataque",
                   "fuente": True},
                  {"tipo": "controlas_tipos", "tipos": ["arma"], "n": 1}):
            COND.evaluar(self.g, P0, c, fuente=a)
        self.assertEqual(snapshot(self.g), antes)


class CantidadDinamica(unittest.TestCase):
    def test_la_cantidad_historial_cuenta_los_registros(self):
        g = nueva(41)
        relleno(g, P0, Zone.CASTILLO, 12)
        for tipo in ("aliado", "talisman", "arma"):
            g.state.registrar_historial(P0, "jugada", tipo_carta=tipo,
                                        coste=1)
        E.aplicar(g, ["robar"], P0, n={
            "tipo": "historial", "turno": "este", "evento": "jugada",
            "tipo_carta": ["aliado", "talisman"]})
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_suma_las_cantidades_del_dano(self):
        g = nueva(42)
        relleno(g, P0, Zone.CASTILLO, 12)
        g.state.registrar_historial(P0, "dano_hecho", cantidad=3)
        g.state.registrar_historial(P0, "dano_hecho", cantidad=2)
        E.aplicar(g, ["robar"], P0, n={
            "tipo": "historial", "turno": "este", "evento": "dano_hecho"})
        self.assertEqual(len(g.state.jugadores[P0].mano), 5)

    def test_formula_invalida_no_roba(self):
        g = nueva(43)
        relleno(g, P0, Zone.CASTILLO, 12)
        E.aplicar(g, ["robar"], P0, n={
            "tipo": "historial", "turno": "ayer", "evento": "jugada"})
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)


class CosteCondicionado(unittest.TestCase):
    def test_coste_propio_con_condicion_de_historial(self):
        from myl.engine import modcoste as M

        g = nueva(51)
        d = def_sin_programa(g, CardType.ALIADO, 2)
        inst = colocar_def(g, d, P0, Zone.MANO)
        g.habilidades[d.id] = {"coste_propio": [{
            "clave": "c", "efecto": "reducir", "n": 1,
            "condicion": cond(tipo_carta="aliado", coste_min=1)}]}
        self.assertEqual(M.ajuste_propio(g, inst, P0).reduccion, 0)
        g.state.registrar_historial(P0, "jugada", tipo_carta="aliado",
                                    coste=1)
        antes = snapshot(g)
        self.assertEqual(M.ajuste_propio(g, inst, P0).reduccion, 1)
        self.assertEqual(snapshot(g), antes)

    def test_recargo_a_quien_juega_segun_su_propio_historial(self):
        from myl.engine import modcoste as M

        g = nueva(52)
        fuente = colocar_def(g, def_sin_programa(g, CardType.ALIADO), P0,
                             Zone.LINEA_DEFENSA)
        tal = def_sin_programa(g, CardType.TALISMAN)
        g.habilidades[fuente.def_id] = {"modificadores_coste": [{
            "clave": "r", "aplica": "jugar", "efecto": "aumentar", "n": 1,
            "objetivo": {"quien": "todas", "tipo": ["talisman"]},
            "condicion": cond(tipo_carta="talisman", jugador="que_juega")}]}
        t0 = colocar_def(g, tal, P0, Zone.MANO)
        t1 = colocar_def(g, tal, P1, Zone.MANO)
        self.assertEqual(M.coste_adicional_continuo(g, t0, P0), 0)
        g.state.registrar_historial(P1, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(M.coste_adicional_continuo(g, t0, P0), 0)
        self.assertEqual(M.coste_adicional_continuo(g, t1, P1), 1)


class ContratoAmpliado(unittest.TestCase):
    """Piezas de motor que D.HIST necesita de paso (ver F4_oleada3_hist.md)."""

    def test_primera_jugada_mal_formada_se_rechaza_al_cargar(self):
        from myl.engine.game import GameError, _declaraciones_restricciones

        base = {"clave": "r", "prohibe": "ser_anulado",
                "objetivo": "jugadas_propias"}
        for mala in ("x", {"tipo_carta": "dragon"}, {"coste_min": -1},
                     {"tipo_carta": ["arma", "x"]}, {"turno": "ayer"}):
            with self.assertRaises(GameError, msg=repr(mala)):
                _declaraciones_restricciones(
                    {"restricciones": [{**base, "primera_jugada": mala}]})
        ok = _declaraciones_restricciones({"restricciones": [
            {**base, "primera_jugada": {"tipo_carta": "arma", "coste_min": 2}}]})
        self.assertEqual(ok[0].primera_jugada["coste_min"], 2)

    def test_mirar_destino_opcional_mal_formado_se_rechaza(self):
        from myl.engine.efectos import ErrorDeEfecto

        g = nueva(61)
        relleno(g, P0, Zone.CASTILLO, 4)
        with self.assertRaises(ErrorDeEfecto):
            E.mirar(g, P0, n=1, zona="castillo", de="propio",
                    destinos=["nada?"])

    def test_mirar_destino_opcional_pone_la_carta_en_el_siguiente_si_no_se_elige(self):
        g = nueva(62)
        relleno(g, P0, Zone.CASTILLO, 4)
        top = g.state.jugadores[P0].castillo[0]
        E.aplicar(g, ["mirar"], P0, n=1, zona="castillo", de="propio",
                  destinos=["mano?", "cementerio"])
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(top.zona, Zone.CEMENTERIO)

    def test_mirar_destino_opcional_elegido_va_a_ese_destino(self):
        g = nueva(63)
        relleno(g, P0, Zone.CASTILLO, 4)
        top = g.state.jugadores[P0].castillo[0]
        E.aplicar(g, ["mirar"], P0, n=1, zona="castillo", de="propio",
                  destinos=["mano?", "cementerio"])
        g.aplicar(Action.elegir_cartas((top.uid,)))
        self.assertIs(top.zona, Zone.MANO)

    def test_las_consultas_de_acciones_legales_no_escriben_el_historial(self):
        g = nueva(64)
        relleno(g, P0, Zone.CASTILLO, 6)
        inf = colocar(g, P0, 285, Zone.MANO)
        g.registrar_habilidades_de(inf)
        g.state.tp = TP.VIGILIA_LIBRE
        antes = snapshot(g)
        g.acciones_legales(P0)
        g.acciones_legales(P0)
        self.assertEqual(snapshot(g), antes)

    def test_registrar_historial_rechaza_eventos_y_tipos_desconocidos(self):
        from myl.engine.state import ErrorDeInvariante

        g = nueva(65)
        with self.assertRaises(ErrorDeInvariante):
            g.state.registrar_historial(P0, "inventado")
        with self.assertRaises(ErrorDeInvariante):
            g.state.registrar_historial(P0, "jugada", tipo_carta="dragon")

    def test_el_historial_no_escribe_en_el_log(self):
        g = nueva(66)
        antes = len(g.state.log.events)
        g.state.registrar_historial(P0, "jugada", tipo_carta="aliado",
                                    coste=1)
        COND.evaluar(g, P0, cond())
        self.assertEqual(len(g.state.log.events), antes)


if __name__ == "__main__":
    unittest.main()

