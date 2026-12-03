"""F4 oleada 1 (continuas): #016, #031, #051, #081, #171, #188, #249 y #281.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Solo #281
esta completa; el resto son conexiones parciales cuyas clausulas pendientes se
documentan en ``Documentacion/jugabilidad/F4_oleada1_continuas.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, definicion_libre,
    eventos, jugar_desde_mano, partida, poner_oro_en_reserva, relleno,
)
from test_continuas_ampliadas import (  # noqa: E402
    KW_IMBLOQUEABLE, aliado, aliado_fuerza_cero,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def fz(g, inst):
    return g.fuerza_efectiva(inst)


def base(inst):
    return DB.get(inst.def_id).fuerza


class Semyazza(PlantillaCartas):
    NUMEROS = (16, 31)

    def _continua(self, n):
        g = partida(100 + n)
        self.assert_entrada(n, completo_carta=True)
        sem = colocar(g, 0, n, Zone.LINEA_DEFENSA)
        propio = aliado(g, 0, fuerza=4)
        rival = aliado(g, 1, fuerza=4)
        self.assertEqual(fz(g, rival), base(rival) - 2)
        self.assertEqual(fz(g, propio), base(propio))
        self.assertEqual(fz(g, sem), base(sem))
        return g

    def test_c016_continua_aliados_oponentes_pierden_2(self):
        self._continua(16)

    def test_c031_continua_aliados_oponentes_pierden_2(self):
        self._continua(31)

    def test_c016_indesterrable_impreso(self):
        g = partida(116)
        sem = colocar(g, 0, 16, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indesterrable(sem))

    def test_c031_indesterrable_impreso(self):
        g = partida(131)
        sem = colocar(g, 0, 31, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indesterrable(sem))

    def test_c016_la_continua_se_va_con_la_carta(self):
        g = self._continua(16)
        sem = next(c for c in g.state.jugadores[0].linea_defensa
                   if c.def_id == next(d.id for d in DB.all()
                                       if d.numero == "016"))
        rival = g.state.jugadores[1].linea_defensa[0]
        g.state.mover(sem, Zone.CEMENTERIO, razon="test")
        self.assertEqual(fz(g, rival), base(rival))


class SemyazzaActivadas(PlantillaCartas):
    """ECL-012 Q1: «Barajar una carta que no sea Oro» sin zona = en juego.

    U1 (ECL-013 Q1): la opción (barajar o buscar) y el objetivo se eligen en el
    Paso A, antes del coste y visibles para el rival. Índices de activación:
    0 = barajar una carta que no sea Oro, 1 = buscar un Aliado, 2 = mano rival.
    """

    def _preparar(self, n, seed):
        g = partida(seed)
        g.primer_turno = False
        sem = colocar(g, 0, n, Zone.LINEA_DEFENSA)
        return g, sem

    def _activar(self, g, sem, indice):
        acc = [a for a in g.acciones_legales(0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == sem.uid
               and a.objetivo == indice]
        self.assertEqual(len(acc), 1, acc)
        g.aplicar(acc[0])

    def _barajar_en_juego(self, n):
        g, sem = self._preparar(n, 200 + n)
        relleno(g, 1, Zone.CASTILLO, 3)
        # Centinela de fixture inerte: una carta Indesterrable no se barajaría.
        rival = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        oro = colocar(g, 1, 190, Zone.RESERVA_ORO)
        self._activar(g, sem, 0)
        # Paso A: el objetivo se elige al declarar y es público (U1).
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertFalse(e.privada)
        self.assertIn(rival.uid, e.candidatos)
        self.assertIn(sem.uid, e.candidatos)         # la fuente es elegible
        self.assertNotIn(oro.uid, e.candidatos)      # «que no sea Oro»
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)   # aún sin aplicar
        self.assertEqual(eventos(g, "habilidad_activada"), [])
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual(rival.owner, 1)
        decl = eventos(g, "objetivos_declarados")
        self.assertEqual(decl[0].datos["objetivos"][0]["uid"], rival.uid)

    def _barajar_alcanza_ambos_jugadores(self, n):
        g, sem = self._preparar(n, 220 + n)
        propio = relleno(g, 0, Zone.LINEA_APOYO, 1)[0]
        rival = relleno(g, 1, Zone.LINEA_DEFENSA, 1)[0]
        self._activar(g, sem, 0)
        self.assertTrue({propio.uid, rival.uid} <= set(g.elecciones[0].candidatos))

    def _buscar_aliado(self, n):
        g, sem = self._preparar(n, 240 + n)
        al = relleno(g, 0, Zone.CASTILLO, 3)
        self._activar(g, sem, 1)
        g.aplicar(Action.elegir_cartas((al[1].uid,)))
        self.assertIs(al[1].zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def _mano_rival(self, n):
        g, sem = self._preparar(n, 260 + n)
        relleno(g, 1, Zone.CASTILLO, 2)
        al, otro = relleno(g, 1, Zone.MANO, 2)
        oro = colocar(g, 1, 190, Zone.MANO)
        self._activar(g, sem, 2)
        # El oponente muestra su mano (evento publico) y se baraja una carta
        # de ahi que no sea Oro.
        self.assertTrue(eventos(g, "mostrar_mano")
                        or eventos(g, "mostrar")
                        or [e for e in g.state.log.events
                            if e.tipo.startswith("mostr")])
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {al.uid, otro.uid})
        self.assertNotIn(oro.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((al.uid,)))
        self.assertIs(al.zona, Zone.CASTILLO)
        self.assertEqual(al.owner, 1)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.MANO)

    def _una_vez_cada_una(self, n):
        g, sem = self._preparar(n, 280 + n)
        relleno(g, 1, Zone.MANO, 2)
        relleno(g, 0, Zone.CASTILLO, 2)
        self._activar(g, sem, 2)
        responder_simple(g)
        acc = sorted(a.objetivo for a in g.acciones_legales(0)
                     if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == sem.uid)
        # La 1a (opciones 0 y 1, contador compartido) sigue disponible.
        self.assertEqual(acc, [0, 1])

    def test_c016_activada_barajar_no_oro_sin_zona_es_en_juego(self):
        self._barajar_en_juego(16)

    def test_c031_activada_barajar_no_oro_sin_zona_es_en_juego(self):
        self._barajar_en_juego(31)

    def test_c016_barajar_sin_zona_alcanza_a_los_dos_jugadores(self):
        self._barajar_alcanza_ambos_jugadores(16)

    def test_c031_barajar_sin_zona_alcanza_a_los_dos_jugadores(self):
        self._barajar_alcanza_ambos_jugadores(31)

    def test_c016_activada_buscar_aliado_en_el_castillo(self):
        self._buscar_aliado(16)

    def test_c031_activada_buscar_aliado_en_el_castillo(self):
        self._buscar_aliado(31)

    def test_c016_activada_mano_rival_baraja_una_que_no_sea_oro(self):
        self._mano_rival(16)

    def test_c031_activada_mano_rival_baraja_una_que_no_sea_oro(self):
        self._mano_rival(31)

    def test_c016_cada_activada_una_vez_por_turno(self):
        self._una_vez_cada_una(16)

    def test_c031_cada_activada_una_vez_por_turno(self):
        self._una_vez_cada_una(31)


def responder_simple(g, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


class Sariel051(PlantillaCartas):
    def _sariel(self, seed=151):
        g = partida(seed)
        self.assert_entrada(51, completo_carta=True)
        return g, colocar(g, 0, 51, Zone.LINEA_DEFENSA)

    def test_c051_activada_genera_oro_para_aliados_hasta_proximo_turno(self):
        g, sar = self._sariel()
        acciones = [a for a in g.acciones_legales()
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == sar.uid]
        self.assertEqual(len(acciones), 1)
        g.aplicar(acciones[0])
        self.assertEqual(g.state.jugadores[0].oro_virtual, 1)
        # una vez por turno
        self.assertFalse([a for a in g.acciones_legales()
                          if a.tipo.name == "ACTIVAR_HABILIDAD"
                          and a.uid == sar.uid])
        # no vence en la Fase Final: dura hasta el comienzo del proximo turno
        decl = entrada_programa(51)["activadas"][0]["programa"][0]["params"]
        self.assertEqual(decl["duracion"], "comienzo_proximo_turno")
        self.assertEqual(decl["filtro"], "Aliados")

    def test_c051_aliados_oponentes_no_pueden_portar_armas(self):
        g, sar = self._sariel(152)
        rival = aliado(g, 1, fuerza=3)
        arma = colocar(g, 1, 187, Zone.MANO)
        with self.assertRaises(GameError):
            g._validar_portador_arma(1, arma, rival.uid)
        propio = aliado(g, 0, fuerza=3)
        arma0 = colocar(g, 0, 188, Zone.MANO)
        self.assertEqual(g._validar_portador_arma(0, arma0, propio.uid), propio)

    def test_c051_continua_aliados_oponentes_pierden_1(self):
        g, sar = self._sariel(153)
        rival = aliado(g, 1, fuerza=4)
        propio = aliado(g, 0, fuerza=4)
        self.assertEqual(fz(g, rival), base(rival) - 1)
        self.assertEqual(fz(g, propio), base(propio))

    def test_c051_aliados_con_fuerza_1_o_menos_no_activan(self):
        g, sar = self._sariel(154)
        r3 = aliado(g, 1, fuerza=3)      # 3 - 1 = 2 -> puede activar
        r2 = aliado(g, 1, fuerza=2)      # 2 - 1 = 1 -> no puede
        propio_debil = aliado_fuerza_cero(g, 0)
        self.assertTrue(C.puede_activar_habilidades(g, r3)[0])
        self.assertFalse(C.puede_activar_habilidades(g, r2)[0])
        self.assertTrue(C.puede_activar_habilidades(g, propio_debil)[0])

    def test_c051_aliados_con_fuerza_1_o_menos_no_disparan(self):
        # ECL-012 Q2: «no pueden utilizar su habilidad» alcanza activadas Y
        # disparadas (7.4: «utilizar»), no continuas ni palabras clave.
        g, sar = self._sariel(155)
        r3 = aliado(g, 1, fuerza=3)
        r2 = aliado(g, 1, fuerza=2)
        propio_debil = aliado_fuerza_cero(g, 0)
        self.assertTrue(C.puede_disparar_habilidades(g, r3)[0])
        self.assertFalse(C.puede_disparar_habilidades(g, r2)[0])
        self.assertTrue(C.puede_disparar_habilidades(g, propio_debil)[0])

    def _etb_rival(self, g, fuerza):
        from plantilla_cartas import candidatas_fixture

        d = candidatas_fixture(CardType.ALIADO, g=g, fuerza=fuerza,
                               coste_min=0)[0]
        g.habilidades[d.id] = {"programa": [{
            "evento": "etb", "clave": "etb:fixture_roba", "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        for _ in range(3):
            colocar(g, 1, 187, Zone.CASTILLO)
        return colocar(g, 1, d.numero, Zone.MANO)

    def test_c051_etb_de_aliado_oponente_de_fuerza_2_no_se_dispara(self):
        g, sar = self._sariel(156)
        a = self._etb_rival(g, 2)
        jugar_desde_mano(g, a)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(fz(g, a), 1)
        self.assertEqual(eventos(g, "etb_efecto"), [])

    def test_c051_etb_de_aliado_oponente_de_fuerza_3_si_se_dispara(self):
        g, sar = self._sariel(157)
        a = self._etb_rival(g, 3)
        jugar_desde_mano(g, a)
        self.assertEqual(len(eventos(g, "etb_efecto")), 1)

    def test_c051_no_afecta_a_palabras_clave_ni_a_continuas(self):
        g, sar = self._sariel(158)
        r = aliado(g, 1, flags=KW_IMBLOQUEABLE)
        r.fuerza_mod = 2 - base(r)
        self.assertEqual(fz(g, r), 1)
        self.assertTrue(g.es_imbloqueable(r))


def entrada_programa(n):
    from plantilla_cartas import entrada_de

    return entrada_de(n)


class Ezequiel081(PlantillaCartas):
    def _mesa(self):
        g = partida(181)
        self.assert_entrada(81, completo_carta=True)
        return g, colocar(g, 0, 81, Zone.LINEA_DEFENSA)

    def test_c081_continua_aliados_oponentes_pierden_1(self):
        g, ez = self._mesa()
        rival = aliado(g, 1, fuerza=4)
        self.assertEqual(fz(g, rival), base(rival) - 1)

    def test_c081_continua_tus_aliados_ganan_1(self):
        g, ez = self._mesa()
        propio = aliado(g, 0, fuerza=4)
        self.assertEqual(fz(g, propio), base(propio) + 1)
        self.assertEqual(fz(g, ez), base(ez) + 1, "Ezequiel es uno de tus Aliados")


class Hacha188(PlantillaCartas):
    def test_c188_continua_portador_gana_2(self):
        g = partida(188)
        self.assert_entrada(188, completo_carta=True)
        arma = colocar(g, 0, 188, Zone.LINEA_APOYO)
        portador = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        portador.armas.append(arma.uid)
        self.assertEqual(fz(g, portador), base(portador) + 2)
        self.assertEqual(fz(g, otro), base(otro))


class Alas171(PlantillaCartas):
    def test_c171_continua_portador_gana_imbloqueable(self):
        g = partida(171)
        self.assert_entrada(171, completo_carta=True)
        arma = colocar(g, 0, 171, Zone.LINEA_APOYO)
        portador = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        portador.armas.append(arma.uid)
        self.assertTrue(g.es_imbloqueable(portador))
        self.assertFalse(g.es_imbloqueable(otro))

    def test_c171_portador_imbloqueable_no_puede_ser_bloqueado(self):
        g = partida(172)
        arma = colocar(g, 0, 171, Zone.LINEA_APOYO)
        atacante = aliado(g, 0, fuerza=3)
        atacante.armas.append(arma.uid)
        aliado(g, 1, fuerza=3)
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([atacante.uid]))
        g.auto_avanzar()
        self.assertFalse(any(a.pares for a in g.acciones_legales()))


class Alas171Angel(PlantillaCartas):
    """ECL-012 Q3: «Angel» = Aliado cuyo nombre contiene «Angel»."""

    def _portar(self, seed, numero):
        g = partida(seed)
        arma = colocar(g, 0, 171, Zone.LINEA_APOYO)
        portador = colocar(g, 0, numero, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        return g, portador

    def test_c171_portador_angel_gana_indestructible_e_indesterrable(self):
        g, p = self._portar(173, 123)       # Angel Raziel
        self.assertTrue(g.es_imbloqueable(p))
        self.assertTrue(g.es_indestructible(p))
        self.assertTrue(g.es_indesterrable(p))

    def test_c171_portador_no_angel_solo_gana_imbloqueable(self):
        g, p = self._portar(174, 72)        # Remiel: «angeles» solo en el texto epico
        self.assertTrue(g.es_imbloqueable(p))
        self.assertFalse(g.es_indestructible(p))
        self.assertFalse(g.es_indesterrable(p))

    def test_c171_sin_arma_el_angel_no_gana_nada(self):
        g = partida(175)
        angel = colocar(g, 0, 123, Zone.LINEA_DEFENSA)
        self.assertFalse(g.es_indestructible(angel))

    def test_c171_controlar_angeles_limita_al_oponente_a_un_atacante(self):
        g = partida(176)
        colocar(g, 0, 171, Zone.LINEA_APOYO)
        colocar(g, 0, 6, Zone.LINEA_DEFENSA)           # Angel Jofiel
        aliado(g, 1, fuerza=3), aliado(g, 1, fuerza=3)
        self.assertEqual(g.limite_atacantes(1), 1)
        self.assertIsNone(g.limite_atacantes(0), "solo alcanza al oponente")

    def test_c171_sin_aliados_angel_no_hay_limite(self):
        g = partida(177)
        colocar(g, 0, 171, Zone.LINEA_APOYO)
        colocar(g, 0, 72, Zone.LINEA_DEFENSA)          # Remiel: no es Angel
        self.assertIsNone(g.limite_atacantes(1))

    def test_c171_etb_roba_dos_cartas(self):
        g = partida(178)
        for _ in range(4):
            colocar(g, 0, 187, Zone.CASTILLO)
        colocar(g, 0, 6, Zone.LINEA_DEFENSA)
        arma = colocar(g, 0, 171, Zone.MANO)
        jugar_desde_mano(g, arma, objetivo=g.state.jugadores[0].linea_defensa[0].uid)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


class Samyaza249(PlantillaCartas):
    def test_c249_con_4_cartas_en_mano_el_oponente_no_puede_atacar(self):
        g = partida(249)
        self.assert_entrada(249, completo_carta=True)
        colocar(g, 0, 249, Zone.LINEA_DEFENSA)
        aliado(g, 1, fuerza=3)
        for _ in range(3):
            colocar(g, 0, 187, Zone.MANO)
        self.assertTrue(g.puede_declarar_ataque(1)[0])
        colocar(g, 0, 187, Zone.MANO)
        self.assertFalse(g.puede_declarar_ataque(1)[0])
        self.assertTrue(g.puede_declarar_ataque(0)[0], "solo alcanza al oponente")
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.DECLARAR_ATAQUE
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([g.state.jugadores[1].linea_defensa[0].uid]))

    def _samyaza_rival(self, seed):
        g = partida(seed)
        g.primer_turno = False
        for _ in range(3):
            g.state.oro_de_prueba(0)
        rival = relleno(g, 1, Zone.LINEA_DEFENSA, 1)[0]
        oro = colocar(g, 1, 190, Zone.RESERVA_ORO)
        return g, rival, oro

    def test_c249_etb_destierra_una_carta_oponente_que_no_sea_oro(self):
        g, rival, oro = self._samyaza_rival(251)
        sam = colocar(g, 0, 249, Zone.MANO)
        jugar_desde_mano(g, sam)
        # Unica candidata (el Oro no cuenta): sin eleccion.
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos[:1])))
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def _hasta_eleccion_de_objetivo(self, g):
        """Cierra las ventanas de respuesta hasta la elección del Paso A."""
        for _ in range(20):
            if not g.elecciones:
                return None
            e = g.elecciones[0]
            if e.clave.startswith("habilidad_objetivo:"):
                return e
            g.aplicar(Action.no_responder())
        raise AssertionError("sin eleccion de objetivo")

    def test_c249_u1_etb_objetivo_en_el_paso_a_visible_en_el_paso_d(self):
        """ECL-013 Q1: el objetivo del ETB se elige al declararlo y el rival
        lo ve antes de poder responder; se revalida al resolver (CP-041)."""
        g, rival, oro = self._samyaza_rival(254)
        g.modo_ventana_respuesta = "siempre"
        otro = relleno(g, 1, Zone.LINEA_APOYO, 1)[0]
        sam = colocar(g, 0, 249, Zone.MANO)
        jugar_desde_mano(g, sam)
        e = self._hasta_eleccion_de_objetivo(g)
        self.assertEqual(set(e.candidatos), {rival.uid, otro.uid})  # sin Oro
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)               # aun no
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        self.assertIn("objetivos_declarados",
                      [x["tipo"] for x in g.eventos_para(1)])
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        while g.elecciones:
            g.aplicar(Action.no_responder())
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.LINEA_APOYO)

    def test_c249_u1_etb_objetivo_no_vigente_no_se_sustituye(self):
        g, rival, oro = self._samyaza_rival(255)
        g.modo_ventana_respuesta = "siempre"
        otro = relleno(g, 1, Zone.LINEA_APOYO, 1)[0]
        sam = colocar(g, 0, 249, Zone.MANO)
        jugar_desde_mano(g, sam)
        self._hasta_eleccion_de_objetivo(g)
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        g.state.mover(rival, Zone.MANO, razon="test")
        g.state.mover(rival, Zone.LINEA_DEFENSA, razon="test")   # copia nueva
        while g.elecciones:
            g.aplicar(Action.no_responder())
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otro.zona, Zone.LINEA_APOYO)               # sin azar
        self.assertEqual(len(eventos(g, "objetivo_no_vigente")), 1)

    def test_c249_u1_salida_objetivo_en_el_paso_a(self):
        g, rival, oro = self._samyaza_rival(256)
        otro = relleno(g, 1, Zone.LINEA_APOYO, 1)[0]
        sam = colocar(g, 0, 249, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sam)
        g.destruir_varias([sam], razon="destruida")
        e = self._hasta_eleccion_de_objetivo(g)
        self.assertEqual(set(e.candidatos), {rival.uid, otro.uid})
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        self.assertIs(otro.zona, Zone.DESTIERRO)
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        decl = eventos(g, "objetivos_declarados")
        self.assertEqual(decl[0].datos["tipo_habilidad"], "disparada")

    def test_c249_etb_solo_alcanza_cartas_en_juego_del_oponente(self):
        g, rival, oro = self._samyaza_rival(252)
        propio = relleno(g, 0, Zone.LINEA_APOYO, 1)[0]
        en_mano = relleno(g, 1, Zone.MANO, 1)[0]
        sam = colocar(g, 0, 249, Zone.MANO)
        jugar_desde_mano(g, sam)
        # El fixture de relleno puede tener una respuesta de Paso D aplicable
        # (p. ej. Lucifer #300, "prevenir que otra carta sea afectada"): se
        # contesta NO_RESPONDER para que el ETB resuelva antes de comprobar.
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
                continue
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:max(e.minimo, 0)])))
        self.assertIs(propio.zona, Zone.LINEA_APOYO)
        self.assertIs(en_mano.zona, Zone.MANO)
        self.assertIs(rival.zona, Zone.DESTIERRO)

    def test_c249_salida_destierra_una_carta_oponente_que_no_sea_oro(self):
        g, rival, oro = self._samyaza_rival(253)
        sam = colocar(g, 0, 249, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sam)
        g.destruir_varias([sam], razon="destruida")
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos[:1])))
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def _anulable(self, seed, cartas_en_mano):
        import test_anular as TA

        g = TA.preparar(seed)
        TA.poner(g, TA.DB.get(next(d.id for d in TA.DB.all()
                                    if d.numero == "249")), TA.P0,
                 Zone.LINEA_DEFENSA)
        for _ in range(cartas_en_mano):
            TA.poner(g, TA.O.def_limpia(g, CardType.ALIADO), TA.P0, Zone.MANO)
        x = TA.talisman_a(g, TA.P0)
        a = TA.anulador(g, TA.P1)
        g.aplicar(Action.jugar(x.uid))
        marco = g.en_curso[-1]
        return g, marco, a

    def test_c249_con_seis_o_mas_cartas_en_mano_tus_cartas_no_pueden_ser_anuladas(self):
        g, marco, a = self._anulable(2490, 7)
        self.assertEqual(g.puede_anular_marco(marco), (False, "inmunidad"))
        self.assertNotIn(Action.jugar(a.uid), g.acciones_legales(1))

    def test_c249_con_menos_de_seis_cartas_en_mano_si_pueden_ser_anuladas(self):
        g, marco, a = self._anulable(2491, 3)
        self.assertEqual(g.puede_anular_marco(marco), (True, ""))
        self.assertIn(Action.jugar(a.uid), g.acciones_legales(1))

    def test_c249_indesterrable_impreso(self):
        g = partida(250)
        sam = colocar(g, 0, 249, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indesterrable(sam))


class Diadema281(PlantillaCartas):
    def test_c281_entrada_del_catalogo(self):
        e = self.assert_entrada(281, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 2)

    def test_c281_etb_muestra_hasta_aliado_y_talisman_y_los_pone_en_mano(self):
        g = partida(281)
        top = aliado(g, 0, zona=Zone.CASTILLO)
        talisman_def = definicion_libre(g, CardType.TALISMAN)
        tal = colocar(g, 0, talisman_def.numero, Zone.CASTILLO)
        diad = colocar(g, 0, 281, Zone.MANO)
        poner_oro_en_reserva(g, diad)
        while g.elecciones:
            e = g.elecciones[0]
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        mano = {c.uid for c in g.state.jugadores[0].mano}
        self.assertIn(top.uid, mano)
        self.assertIn(tal.uid, mano)
        self.assertIs(diad.zona, Zone.RESERVA_ORO)

    def test_c281_continua_aliados_bloqueadores_ganan_1(self):
        g = partida(282)
        colocar(g, 0, 281, Zone.RESERVA_ORO)
        bloq = aliado(g, 0, fuerza=3)
        libre = aliado(g, 0, fuerza=4)
        atac = aliado(g, 1, fuerza=3, zona=Zone.LINEA_ATAQUE)
        rival_bloq = aliado(g, 1, fuerza=2)
        self.assertEqual(fz(g, bloq), base(bloq))
        g.bloqueos[bloq.uid] = atac.uid
        g.bloqueos[rival_bloq.uid] = atac.uid
        self.assertEqual(fz(g, bloq), base(bloq) + 1)
        self.assertEqual(fz(g, libre), base(libre))
        self.assertEqual(fz(g, rival_bloq), base(rival_bloq), "solo TUS Aliados")

    def test_c281_continua_aliados_oponentes_pierden_imbloqueable(self):
        g = partida(283)
        colocar(g, 0, 281, Zone.RESERVA_ORO)
        rival = aliado(g, 1, flags=KW_IMBLOQUEABLE)
        propio = aliado(g, 0, flags=KW_IMBLOQUEABLE)
        self.assertFalse(g.es_imbloqueable(rival))
        self.assertTrue(g.es_imbloqueable(propio))

    def test_c281_escudo_de_dano_al_botarla_por_dano(self):
        g = partida(284)
        diad = colocar(g, 0, 281, Zone.CASTILLO)
        resto = [aliado(g, 0, zona=Zone.CASTILLO) for _ in range(3)]
        g.state.botar_castillo(0, 3, es_dano=True)
        self.assertEqual(eventos(g, "escudo_dano")[-1].datos["carta"], diad.uid)
        self.assertIs(diad.zona, Zone.DESTIERRO)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in resto),
                        "dejas de Botar cartas")


if __name__ == "__main__":
    unittest.main(verbosity=1)
