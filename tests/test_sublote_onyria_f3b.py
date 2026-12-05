"""Sublote F3-B de Onyria: combate, portadores, armas y restricciones.

Cubre los 12 diseños únicos (17 fichas con variantes):
* 3032 Arpón Ballenero (Arma)
* 3058 Quasimodo (Aliado)
* 3066 Novias de Drácula (Aliado)
* 3090 / 3189 Skarl (Aliado)
* 3099 / 3198 Jonathan Harker (Aliado)
* 3113 / 3212 Lanza Sacra (Arma)
* 3125 / 3224 Lord John Roxton (Aliado)
* 3154 / 3253 Peacemaker (Arma)
* 3178 Ballesta Abismal (Arma)
* 3179 Bastón de la Noche (Arma)
* 3356 Batallón de Ovejas (Aliado)
* 3365 Caballero Espejado (Aliado)
"""
from __future__ import annotations

import os
import sys
import unittest
from dataclasses import replace as _replace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306          # Oro sin habilidad
ALIADO_C1 = 3022        # Sombrerero Loco (Aliado coste 1, F2, Faerie)
ALIADO_C1_B = 3023      # Hook (Aliado coste 1, F4, Guerrero)
ALIADO_C1_C = 3026      # Conde Drácula (Aliado coste 1, F2, Sombra)
ALIADO_C2 = 3005        # Peter Pan (Aliado coste 2, F3, Faerie)
ALIADO_C2_B = 3007      # Alicia (Aliado coste 2, F2, Héroe)
ALIADO_F5 = 3002        # Sherlock Holmes (Aliado coste 3, F5, Caballero)
ALIADO_EXHUMAR = 3009   # Cthulhu (Aliado coste 2, F4, Sombra, Exhumar)
ALIADO_BESTIA = 3018    # Moby Dick (Aliado coste 2, F3, Bestia)
TOTEM_C2 = 3013         # Transilvania (Tótem coste 2)
ARMA_A = 3012           # Estaca (Arma coste 1)
ARMA_B = 3031           # Garfio Pirata (Arma coste 1)
ARMA_C = 3072           # Gatling (Arma coste 1)
ARMA_C2 = 3154          # Peacemaker (Arma coste 2)

FICHAS_F3B = (
    3032, 3058, 3066,
    3090, 3189,
    3099, 3198,
    3113, 3212,
    3125, 3224,
    3154, 3253,
    3178, 3179,
    3356, 3365,
)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)
    g.continuas_declaradas.pop(inst.def_id, None)
    g.restricciones_declaradas.pop(inst.def_id, None)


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


def _portar_arma(g, jugador, def_arma, portador):
    arma = colocar_onyria(g, jugador, def_arma, portador.zona)
    arma.controller = jugador
    if arma.uid not in portador.armas:
        portador.armas.append(arma.uid)
    g.state._armas_version += 1
    return arma


def _decl_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    return decls[idx] if isinstance(idx, int) and 0 <= idx < len(decls) else {}


def _clave_de(g, fuente, acc):
    return _decl_de(g, fuente, acc).get("clave")


def _opcion_de(g, fuente, acc):
    return _decl_de(g, fuente, acc).get("opcion")


def _activar(g, jugador, fuente, clave, *, opcion=None, objetivos=None, seleccion=None):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave
        and (opcion is None or _opcion_de(g, fuente, a) == opcion)
    ]
    if not acts:
        decls = g._activadas_de(fuente)
        motivos = []
        for d in decls:
            ok, mot, _ = g._evaluar_activacion(
                fuente, d.get("clave", ""), d, jugador=jugador)
            motivos.append((d.get("clave"), d.get("opcion"), ok, mot))
        raise AssertionError(
            f"No se encontró activación {clave!r} (opcion={opcion!r}) "
            f"para #{fuente.def_id}; eval={motivos}"
        )
    acc = acts[0]
    if seleccion is not None:
        acc = _replace(acc, uids=tuple(seleccion))
    g.aplicar(acc)
    if objetivos is not None and g.elecciones:
        responder_onyria(g, elegir=list(objetivos))


def _responder_pasos(g, *, opciones=(), elegir=(), aceptar=True, limite=40):
    ops = list(opciones)
    el = list(elegir)
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            op = ops.pop(0) if ops else (e.opciones[0] if e.opciones else "")
            g.aplicar(Action.elegir_opcion(op))
        elif e.tipo.value == "cartas":
            if e.candidatos == (-1,):
                g.aplicar(Action.elegir_cartas([-1] if aceptar else []))
            else:
                elegidas = [u for u in el if u in e.candidatos]
                if elegidas:
                    elegidas = elegidas[: (e.maximo or e.n or len(elegidas))]
                    for u in elegidas:
                        el.remove(u)
                    g.aplicar(Action.elegir_cartas(elegidas))
                else:
                    n = e.minimo if e.minimo else min(e.n or 1, len(e.candidatos))
                    g.aplicar(Action.elegir_cartas(list(e.candidatos[:n])))
        else:
            responder_onyria(g, aceptar=aceptar, limite=1)
    if g.elecciones:
        raise AssertionError(f"Elecciones pendientes sin terminar: {g.elecciones[0].clave}")


def _avanzar_hasta_fase_final(g, max_pasos=40):
    st = g.state
    for _ in range(max_pasos):
        if st.ganador is not None or g.elecciones:
            break
        g._auto_avanzar_bucle(st, 10)
        if st.ganador is not None or g.elecciones:
            break
        if st.tp in (TP.INICIO_FASE_FINAL, TP.FASE_FINAL_LIBRE, TP.FIN_DE_TURNO, TP.ROBAR_Y_LIMITE):
            break
        legales = g.acciones_legales()
        if not legales:
            g._resolver_no_decision(st.tp)
            continue
        paso = next(
            (a for a in legales if a.tipo in (
                ActionType.PASAR_PRIORIDAD, ActionType.CERRAR_VENTANA_FASE,
                ActionType.NO_RESPONDER, ActionType.CERRAR_VENTANA_ORO,
            ) or (a.tipo is ActionType.DECLARAR_BLOQUEO and not a.pares)),
            None,
        )
        if paso is None:
            raise AssertionError(f"Sin acción de avance en tp={st.tp}; legales={legales[:5]}")
        g.aplicar(paso)


def _ejecutar_combate_directo(g, atacante_uid):
    """Declara ataque con atacante_uid y avanza hasta elección o Fase Final."""
    st = g.state
    st.tp = TP.DECLARAR_ATAQUE
    st.activo = st.turno_de
    g.aplicar(Action.atacar([atacante_uid]))
    _avanzar_hasta_fase_final(g)


class SubloteOnyriaF3B(unittest.TestCase):
    def test_f3b_declara_todas_las_fichas_completas(self):
        for numero in FICHAS_F3B:
            e = entrada_de_onyria(numero)
            self.assertTrue(e["nombre"], numero)
            self.assertTrue(e["texto"], numero)
            self.assertTrue(e["completo_carta"], numero)

    # ============================================================== #3032 Arpón Ballenero
    def test_c3032_portador_fuerza_indestructible(self):
        g = partida_onyria(101)
        _vigilia(g, P0)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # F2
        _neutralizar(g, portador)
        self.assertEqual(g.fuerza_efectiva(portador), 2)
        self.assertFalse(g.es_indestructible(portador))

        arpon = _portar_arma(g, P0, 3032, portador)
        self.assertEqual(g.fuerza_efectiva(portador), 4)
        self.assertTrue(g.es_indestructible(portador))

    def test_c3032_etb_busca_aliado_y_arma(self):
        g = partida_onyria(102)
        _vigilia(g, P0)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        al_deck = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        arma_deck = colocar_onyria(g, P0, ARMA_A, Zone.CASTILLO)
        arpon = colocar_onyria(g, P0, 3032, Zone.MANO)
        g.state.oro_de_prueba(P0)

        jugar_onyria(g, arpon, objetivo=portador.uid)
        responder_onyria(g, elegir=[al_deck.uid, arma_deck.uid])
        self.assertIs(al_deck.zona, Zone.MANO)
        self.assertIs(arma_deck.zona, Zone.MANO)

    def test_c3032_fase_final_si_ataco_o_bloqueo(self):
        # Caso 1: atacó en su turno -> dispara y reparte hasta fuerza(portador)
        g = partida_onyria(103)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # F2 + 2 = F4
        _neutralizar(g, portador)
        arpon = _portar_arma(g, P0, 3032, portador)
        cem0 = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        cem1 = colocar_onyria(g, P1, ORO_SIN, Zone.CEMENTERIO)
        g.state.registrar_historial(P0, "ataque", inst=portador)

        g.state.tp = TP.INICIO_FASE_FINAL
        g.disparar_evento_lote("fase_final", [arpon])
        self.assertTrue(g.elecciones)
        # Responder elecciones de repartir: elegir 2 cartas (1 barajar, 1 desterrar)
        responder_onyria(g, elegir=[cem0.uid, cem1.uid])
        self.assertIn(cem0.zona, (Zone.CASTILLO, Zone.DESTIERRO))
        self.assertIn(cem1.zona, (Zone.CASTILLO, Zone.DESTIERRO))

        # Caso 2: bloqueó en turno rival -> dispara en turno rival (turno: "ambos")
        g2 = partida_onyria(104)
        _vigilia(g2, P1, turno=3)
        portador2 = _colocar_aliado_listo(g2, P0, ALIADO_C1)
        _neutralizar(g2, portador2)
        arpon2 = _portar_arma(g2, P0, 3032, portador2)
        atacante = _colocar_aliado_listo(g2, P1, ALIADO_C2)
        _neutralizar(g2, atacante)
        cem_r = colocar_onyria(g2, P1, ORO_SIN, Zone.CEMENTERIO)
        # game.py registra bloqueo bajo st.turno_de (P1 = rival de P0)
        g2.state.registrar_historial(P1, "bloqueo", inst=portador2, objeto=atacante)

        g2.state.tp = TP.INICIO_FASE_FINAL
        g2.disparar_evento_lote("fase_final", [arpon2])
        self.assertTrue(g2.elecciones)
        responder_onyria(g2, elegir=[cem_r.uid])
        self.assertIn(cem_r.zona, (Zone.CASTILLO, Zone.DESTIERRO))

        # Caso negativo: ni atacó ni bloqueó -> no dispara
        g3 = partida_onyria(105)
        _vigilia(g3, P0, turno=2)
        portador3 = _colocar_aliado_listo(g3, P0, ALIADO_C1)
        _neutralizar(g3, portador3)
        arpon3 = _portar_arma(g3, P0, 3032, portador3)
        colocar_onyria(g3, P1, ORO_SIN, Zone.CEMENTERIO)
        g3.state.tp = TP.INICIO_FASE_FINAL
        g3.disparar_evento_lote("fase_final", [arpon3])
        self.assertFalse(g3.elecciones)

    # ============================================================== #3058 Quasimodo
    def test_c3058_solo_ataca_turno_entrada_y_doble_dano(self):
        g = partida_onyria(201)
        _vigilia(g, P0, turno=2)
        quasi = _colocar_aliado_listo(g, P0, 3058, turno_entrada=2)
        # En el turno que entra puede atacar (tiene Furia)
        ok, _ = g.puede_atacar_aliado(quasi)
        self.assertTrue(ok)
        # Hace el doble de daño de combate (F5 -> 10)
        self.assertIn("doble", C.modos_dano_combate(g, quasi, bloqueado=False))
        for _ in range(12):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        cast_antes = len(g.state.jugadores[P1].castillo)
        _ejecutar_combate_directo(g, quasi.uid)
        self.assertEqual(cast_antes - len(g.state.jugadores[P1].castillo), 10)

        # Al turno siguiente ya NO puede atacar
        _vigilia(g, P0, turno=4)
        g.state.mover(quasi, Zone.LINEA_DEFENSA, razon="agrupacion")
        ok_sig, _ = g.puede_atacar_aliado(quasi)
        self.assertFalse(ok_sig)

    def test_c3058_recargo_coste_1_rival(self):
        g = partida_onyria(202)
        _vigilia(g, P1, turno=3)
        _colocar_aliado_listo(g, P0, 3058, turno_entrada=2)
        c1_primero = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        c1_segundo = colocar_onyria(g, P1, ALIADO_C1_B, Zone.MANO)
        c2_otro = colocar_onyria(g, P1, ALIADO_C2, Zone.MANO)

        # Antes de poner en juego carta de coste 1 este turno: coste 1 normal
        self.assertEqual(g.coste_efectivo(c1_primero), 1)
        # Simular entrada de carta coste 1 del rival este turno
        g.state.registrar_historial(P1, "entrada", inst=c1_primero, coste=1)
        # Ahora cartas de coste 1 cuestan +1 (2), pero coste 2 sigue costando 2
        self.assertEqual(g.coste_efectivo(c1_segundo), 2)
        self.assertEqual(g.coste_efectivo(c2_otro), 2)

    # ============================================================== #3066 Novias de Drácula
    def test_c3066_activada_destierro_rival_ocho(self):
        g = partida_onyria(301)
        _vigilia(g, P0, turno=2)
        novias = _colocar_aliado_listo(g, P0, 3066)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        for _ in range(7):
            colocar_onyria(g, P1, ORO_SIN, Zone.DESTIERRO)
        # Con 7 en Destierro rival no se puede activar
        acts_7 = [a for a in activaciones_onyria(g, novias, P0)
                  if _clave_de(g, novias, a) == "activada:novias_dracula_roba_dos"]
        self.assertEqual(acts_7, [])

        # Con 8 en Destierro rival sí se activa y roba 2
        colocar_onyria(g, P1, ORO_SIN, Zone.DESTIERRO)
        mano_antes = len(g.state.jugadores[P0].mano)
        _activar(g, P0, novias, "activada:novias_dracula_roba_dos")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)

        # Una vez por turno
        acts_seg = [a for a in activaciones_onyria(g, novias, P0)
                    if _clave_de(g, novias, a) == "activada:novias_dracula_roba_dos"]
        self.assertEqual(acts_seg, [])

    def test_c3066_no_destruidos_en_batalla(self):
        g = partida_onyria(302)
        _vigilia(g, P0, turno=2)
        _colocar_aliado_listo(g, P0, 3066)
        exh = _colocar_aliado_listo(g, P0, ALIADO_EXHUMAR)
        normal = _colocar_aliado_listo(g, P0, ALIADO_C1)
        sin_hab = _colocar_aliado_listo(g, P0, ALIADO_C2)
        # Silenciar sin_hab para probar la rama «sin habilidad»
        E.perder_habilidad(g, P0, carta=sin_hab.uid, duracion="turno")

        # En Vigilia SÍ pueden ser destruidos
        self.assertFalse(g.es_indestructible(exh))
        self.assertFalse(g.es_indestructible(sin_hab))
        self.assertFalse(g.es_indestructible(normal))

        # En Batalla Mitológica, los con Exhumar o sin habilidad NO pueden ser destruidos
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertTrue(g.es_indestructible(exh))
        self.assertTrue(g.es_indestructible(sin_hab))
        self.assertFalse(g.es_indestructible(normal))

    def test_c3066_bloqueo_mas_uno(self):
        g = partida_onyria(303)
        _vigilia(g, P1, turno=3)
        novias = _colocar_aliado_listo(g, P0, 3066)          # F2, Exhumar
        normal = _colocar_aliado_listo(g, P0, ALIADO_C1)     # F2, sin Exhumar y con habilidad
        _neutralizar(g, normal)  # ojo: neutralizar NO borra habilidad, solo programas
        atacante = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, atacante)

        # Fuera de bloqueo: fuerza base
        self.assertEqual(g.fuerza_efectiva(novias), 2)
        # Simular declaración de bloqueo: novias bloqueando gana +1
        g.atacantes = [atacante.uid]
        g.bloqueos = {novias.uid: atacante.uid}
        self.assertEqual(g.fuerza_efectiva(novias), 3)
        # Normal bloqueando (con habilidad, sin Exhumar) no gana +1
        g.bloqueos = {normal.uid: atacante.uid}
        self.assertEqual(g.fuerza_efectiva(normal), 2)

    # ============================================================== #3090 / #3189 Skarl
    def _test_skarl_etb(self, numero):
        g = partida_onyria(401)
        _vigilia(g, P0, turno=2)
        c1_deck = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        _neutralizar(g, c1_deck)
        c2_deck = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        skarl = colocar_onyria(g, P0, numero, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)

        jugar_onyria(g, skarl)
        # ETB opcional: aceptar y elegir c1_deck (único Aliado coste 1)
        responder_onyria(g, elegir=[True, c1_deck.uid])
        self.assertIs(c1_deck.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c2_deck.zona, Zone.CASTILLO)
        self.assertTrue(g.es_indestructible(skarl))

    def _test_skarl_restriccion_totem(self, numero):
        g = partida_onyria(402)
        _vigilia(g, P0, turno=2)
        _colocar_aliado_listo(g, P0, numero)
        f5_p0 = _colocar_aliado_listo(g, P0, ALIADO_F5)   # F5
        f4_p0 = _colocar_aliado_listo(g, P0, ALIADO_C1_B) # F4
        f5_p1 = _colocar_aliado_listo(g, P1, ALIADO_F5)   # F5
        _neutralizar(g, f5_p0)
        _neutralizar(g, f4_p0)
        _neutralizar(g, f5_p1)

        # Sin Tótem propio: F5 puede atacar
        self.assertTrue(g.puede_atacar_aliado(f5_p0)[0])
        self.assertTrue(g.puede_atacar_aliado(f5_p1)[0])

        # Con Tótem propio: F5 NO puede atacar (ni propio ni rival), F4 SÍ puede
        totem = colocar_onyria(g, P0, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g, totem)
        self.assertFalse(g.puede_atacar_aliado(f5_p0)[0])
        self.assertTrue(g.puede_atacar_aliado(f4_p0)[0])
        _vigilia(g, P1, turno=3)
        self.assertFalse(g.puede_atacar_aliado(f5_p1)[0])

    def test_c3090_etb_busca_juega_coste_1(self):
        self._test_skarl_etb(3090)

    def test_c3090_restriccion_totem_fuerza_4_o_menos(self):
        self._test_skarl_restriccion_totem(3090)

    def test_c3189_etb_busca_juega_coste_1(self):
        self._test_skarl_etb(3189)

    def test_c3189_restriccion_totem_fuerza_4_o_menos(self):
        self._test_skarl_restriccion_totem(3189)

    # ============================================================== #3099 / #3198 Jonathan Harker
    def _test_harker_debe_atacar_y_doble(self, numero):
        g = partida_onyria(501)
        _vigilia(g, P0, turno=2)
        harker = _colocar_aliado_listo(g, P0, numero, turno_entrada=2)
        self.assertTrue(any(a.debe_atacar for a in C.auras_que_afectan(g, harker)))
        self.assertIn("doble", C.modos_dano_combate(g, harker, bloqueado=False))
        for _ in range(10):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        cast_antes = len(g.state.jugadores[P1].castillo)
        _ejecutar_combate_directo(g, harker.uid)
        self.assertEqual(cast_antes - len(g.state.jugadores[P1].castillo), 8)  # F4 * 2

    def _test_harker_otros_no_atacan(self, numero):
        g = partida_onyria(502)
        _vigilia(g, P0, turno=2)
        harker = _colocar_aliado_listo(g, P0, numero)
        otro_p0 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        otro_p1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, otro_p0)
        _neutralizar(g, otro_p1)

        self.assertTrue(g.puede_atacar_aliado(harker)[0])
        self.assertFalse(g.puede_atacar_aliado(otro_p0)[0])
        # El rival no queda restringido
        _vigilia(g, P1, turno=3)
        self.assertTrue(g.puede_atacar_aliado(otro_p1)[0])

    def test_c3099_debe_atacar_y_doble_dano(self):
        self._test_harker_debe_atacar_y_doble(3099)

    def test_c3099_otros_aliados_no_atacan(self):
        self._test_harker_otros_no_atacan(3099)

    def test_c3198_debe_atacar_y_doble_dano(self):
        self._test_harker_debe_atacar_y_doble(3198)

    def test_c3198_otros_aliados_no_atacan(self):
        self._test_harker_otros_no_atacan(3198)

    # ============================================================== #3113 / #3212 Lanza Sacra
    def _test_lanza_portador(self, numero):
        g = partida_onyria(601)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # F2, sin Furia
        _neutralizar(g, portador)
        self.assertFalse(g.es_con_furia(portador))
        _portar_arma(g, P0, numero, portador)
        self.assertEqual(g.fuerza_efectiva(portador), 3)
        self.assertTrue(g.es_con_furia(portador))

    def _test_lanza_etb_destierro_modos(self, numero):
        # Modo 1: jugar Arma del Destierro reduciendo coste en 1 (mín. 1): coste 2 -> 1
        g = partida_onyria(602)
        _vigilia(g, P0, turno=2)
        portador1 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        portador2 = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, portador1)
        _neutralizar(g, portador2)
        arma_dest = colocar_onyria(g, P0, ARMA_C2, Zone.DESTIERRO)  # Peacemaker coste 2
        _neutralizar(g, arma_dest)
        lanza = colocar_onyria(g, P0, numero, Zone.MANO)
        # 1 Oro para Lanza Sacra + 1 Oro para Peacemaker reducido (2 - 1 = 1)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)

        jugar_onyria(g, lanza, objetivo=portador1.uid)
        # Aceptar ETB -> elegir modo jugar_arma -> elegir arma_dest -> elegir portador2
        responder_onyria(g, opcion="jugar_arma", elegir=[arma_dest.uid, portador2.uid])
        self.assertTrue(arma_dest.zona.en_juego)
        self.assertIn(arma_dest.uid, portador2.armas)

        # Modo 2 (B1): subir Arma de tu Destierro a tu mano
        g2 = partida_onyria(603)
        _vigilia(g2, P0, turno=2)
        portador_b = _colocar_aliado_listo(g2, P0, ALIADO_C1)
        _neutralizar(g2, portador_b)
        arma_dest2 = colocar_onyria(g2, P0, ARMA_A, Zone.DESTIERRO)
        lanza2 = colocar_onyria(g2, P0, numero, Zone.MANO)
        g2.state.oro_de_prueba(P0)

        jugar_onyria(g2, lanza2, objetivo=portador_b.uid)
        responder_onyria(g2, opcion="subir_arma", elegir=[arma_dest2.uid])
        self.assertIs(arma_dest2.zona, Zone.MANO)
        # Regla DAR Buscar: subir desde Destierro NO usa el verbo buscar ni dispara observadores
        self.assertFalse(any(ev.tipo.startswith("buscar") for ev in g.state.log.events))
        self.assertFalse(any(ev.tipo.startswith("buscar") for ev in g2.state.log.events))

    def _test_lanza_barajar_mano_robar(self, numero):
        g = partida_onyria(604)
        _vigilia(g, P0, turno=2)
        lanza = colocar_onyria(g, P0, numero, Zone.MANO)
        top_deck = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)

        _activar(g, P0, lanza, "activada:lanza_sacra_barajar_mano_robar")
        # Barajó la fuente en el Castillo y robó 1 carta (puede robarse a sí misma tras barajar)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)
        self.assertTrue(any(getattr(ev, "tipo", "") == "coste_pagado" or "baraj" in str(ev) for ev in g.state.log.events))

    def test_c3113_portador_mas1_furia(self):
        self._test_lanza_portador(3113)

    def test_c3113_etb_destierro_jugar_o_subir(self):
        self._test_lanza_etb_destierro_modos(3113)

    def test_c3113_barajar_mano_robar(self):
        self._test_lanza_barajar_mano_robar(3113)

    def test_c3212_portador_mas1_furia(self):
        self._test_lanza_portador(3212)

    def test_c3212_etb_destierro_jugar_o_subir(self):
        self._test_lanza_etb_destierro_modos(3212)

    def test_c3212_barajar_mano_robar(self):
        self._test_lanza_barajar_mano_robar(3212)

    # ============================================================== #3125 / #3224 Lord John Roxton
    def _test_roxton_armas(self, numero):
        # Modo 1: cambiar portador de Arma controlada
        g = partida_onyria(701)
        _vigilia(g, P0, turno=2)
        roxton = _colocar_aliado_listo(g, P0, numero)
        otro = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, otro)
        arma = _portar_arma(g, P0, ARMA_A, roxton)
        _neutralizar(g, arma)

        _activar(g, P0, roxton, "activada:lord_john_roxton_armas",
                 opcion="cambiar_portador", objetivos=[arma.uid])
        self.assertNotIn(arma.uid, roxton.armas)
        self.assertIn(arma.uid, otro.armas)

        # Modo 2: subir Arma del Cementerio a la mano
        g2 = partida_onyria(702)
        _vigilia(g2, P0, turno=2)
        roxton2 = _colocar_aliado_listo(g2, P0, numero)
        arma_cem = colocar_onyria(g2, P0, ARMA_B, Zone.CEMENTERIO)
        # Sin otro Aliado, cambiar_portador no se ofrece (AMB-327)
        _portar_arma(g2, P0, ARMA_A, roxton2)
        acts_cp = [a for a in activaciones_onyria(g2, roxton2, P0)
                   if _clave_de(g2, roxton2, a) == "activada:lord_john_roxton_armas"
                   and _opcion_de(g2, roxton2, a) == "cambiar_portador"]
        self.assertEqual(acts_cp, [])

        _activar(g2, P0, roxton2, "activada:lord_john_roxton_armas",
                 opcion="subir_arma")
        responder_onyria(g2, elegir=[arma_cem.uid])
        self.assertIs(arma_cem.zona, Zone.MANO)
        self.assertFalse(any(ev.tipo.startswith("buscar") for ev in g2.state.log.events))

    def _test_roxton_control_armas(self, numero):
        g = partida_onyria(703)
        _vigilia(g, P0, turno=2)
        roxton = _colocar_aliado_listo(g, P0, numero)
        bestia = _colocar_aliado_listo(g, P1, ALIADO_BESTIA)
        _neutralizar(g, bestia)

        # Sin Armas controladas: segunda activada NO disponible
        acts_sin = [a for a in activaciones_onyria(g, roxton, P0)
                    if _clave_de(g, roxton, a) == "activada:lord_john_roxton_control_armas"]
        self.assertEqual(acts_sin, [])

        # Con Arma controlada: destruir Bestia
        arma = _portar_arma(g, P0, ARMA_A, roxton)
        _neutralizar(g, arma)
        _activar(g, P0, roxton, "activada:lord_john_roxton_control_armas",
                 opcion="destruir_bestia", objetivos=[bestia.uid])
        self.assertIs(bestia.zona, Zone.CEMENTERIO)

        # En otra partida: destruir coste <= 1 y robar 2
        g2 = partida_onyria(704)
        _vigilia(g2, P0, turno=2)
        roxton2 = _colocar_aliado_listo(g2, P0, numero)
        _portar_arma(g2, P0, ARMA_A, roxton2)
        c1_rival = _colocar_aliado_listo(g2, P1, ALIADO_C1)
        _neutralizar(g2, c1_rival)
        _activar(g2, P0, roxton2, "activada:lord_john_roxton_control_armas",
                 opcion="destruir_coste_1", objetivos=[c1_rival.uid])
        self.assertIs(c1_rival.zona, Zone.CEMENTERIO)

        g3 = partida_onyria(705)
        _vigilia(g3, P0, turno=2)
        roxton3 = _colocar_aliado_listo(g3, P0, numero)
        _portar_arma(g3, P0, ARMA_A, roxton3)
        for _ in range(3):
            colocar_onyria(g3, P0, ORO_SIN, Zone.CASTILLO)
        mano_antes = len(g3.state.jugadores[P0].mano)
        _activar(g3, P0, roxton3, "activada:lord_john_roxton_control_armas",
                 opcion="robar_dos")
        self.assertEqual(len(g3.state.jugadores[P0].mano), mano_antes + 2)

    def test_c3125_cambiar_portador_o_subir_arma(self):
        self._test_roxton_armas(3125)

    def test_c3125_control_armas_modal(self):
        self._test_roxton_control_armas(3125)

    def test_c3224_cambiar_portador_o_subir_arma(self):
        self._test_roxton_armas(3224)

    def test_c3224_control_armas_modal(self):
        self._test_roxton_control_armas(3224)

    # ============================================================== #3154 / #3253 Peacemaker
    def _test_peacemaker_portador(self, numero):
        g = partida_onyria(801)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # F2
        _neutralizar(g, portador)
        _portar_arma(g, P0, numero, portador)
        self.assertTrue(g.es_con_furia(portador))
        self.assertEqual(g.fuerza_efectiva(portador), 2)
        colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        self.assertEqual(g.fuerza_efectiva(portador), 5)

    def _test_peacemaker_etb_tres_armas(self, numero):
        # B2: elige una sola zona (Castillo o Cementerio) y busca 3 Armas de distinto nombre
        g = partida_onyria(802)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        a1 = colocar_onyria(g, P0, ARMA_A, Zone.CASTILLO)
        a1_dup = colocar_onyria(g, P0, ARMA_A, Zone.CASTILLO)
        a2 = colocar_onyria(g, P0, ARMA_B, Zone.CASTILLO)
        a3 = colocar_onyria(g, P0, ARMA_C, Zone.CASTILLO)
        acem = colocar_onyria(g, P0, ARMA_A, Zone.CEMENTERIO)
        pm = colocar_onyria(g, P0, numero, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)

        jugar_onyria(g, pm, objetivo=portador.uid)
        # Aceptar ETB -> elegir origen castillo_propio -> elegir 3 armas de distinto nombre
        responder_onyria(g, elegir=[True, "castillo_propio", a1.uid, a2.uid, a3.uid])
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)
        self.assertIs(a3.zona, Zone.MANO)
        self.assertIs(a1_dup.zona, Zone.CASTILLO)
        self.assertIs(acem.zona, Zone.CEMENTERIO)

    def test_c3154_portador_fuerza_mano_y_furia(self):
        self._test_peacemaker_portador(3154)

    def test_c3154_etb_busca_tres_armas_distinto_nombre(self):
        self._test_peacemaker_etb_tres_armas(3154)

    def test_c3253_portador_fuerza_mano_y_furia(self):
        self._test_peacemaker_portador(3253)

    def test_c3253_etb_busca_tres_armas_distinto_nombre(self):
        self._test_peacemaker_etb_tres_armas(3253)

    # ============================================================== #3178 Ballesta Abismal
    def test_c3178_exhumar_y_portador_mas1(self):
        g = partida_onyria(901)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # F2
        _neutralizar(g, portador)
        arma = _portar_arma(g, P0, 3178, portador)
        self.assertEqual(g.fuerza_efectiva(portador), 3)
        self.assertIn("Exhumar", def_de_onyria(3178).palabras_clave)
        self.assertTrue(arma.zona.en_juego)

    def test_c3178_dano_combate_misma_raza_modal(self):
        # Modo 1: buscar 3 cartas en un Castillo y Desterrarlas
        g = partida_onyria(902)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # Faerie
        _neutralizar(g, portador)
        _portar_arma(g, P0, 3178, portador)
        d1 = colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        d2 = colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        d3 = colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        for _ in range(5):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        _ejecutar_combate_directo(g, portador.uid)
        self.assertTrue(g.elecciones)
        # Aceptar -> modo buscar_castillo -> elegir castillo rival -> elegir 3 cartas
        dest_antes = len(g.state.jugadores[P1].destierro)
        _responder_pasos(g, opciones=["buscar_castillo", "castillo_rival"])
        self.assertEqual(len(g.state.jugadores[P1].destierro), dest_antes + 3)

        # Modo 2: desterrar 1 carta en juego de coste <= 3
        g2 = partida_onyria(903)
        _vigilia(g2, P0, turno=2)
        portador2 = _colocar_aliado_listo(g2, P0, ALIADO_C1)  # Faerie
        _neutralizar(g2, portador2)
        _portar_arma(g2, P0, 3178, portador2)
        obj_c2 = _colocar_aliado_listo(g2, P1, ALIADO_C2)
        _neutralizar(g2, obj_c2)
        for _ in range(5):
            colocar_onyria(g2, P1, ORO_SIN, Zone.CASTILLO)

        _ejecutar_combate_directo(g2, portador2.uid)
        self.assertTrue(g2.elecciones)
        _responder_pasos(g2, opciones=["desterrar_coste_3"], elegir=[obj_c2.uid])
        self.assertIs(obj_c2.zona, Zone.DESTIERRO)

        # Negativo: dos Aliados de distinta Raza -> NO dispara
        g3 = partida_onyria(904)
        _vigilia(g3, P0, turno=2)
        portador3 = _colocar_aliado_listo(g3, P0, ALIADO_C1)    # Faerie
        otro_raza = _colocar_aliado_listo(g3, P0, ALIADO_C1_B)  # Guerrero
        _neutralizar(g3, portador3)
        _neutralizar(g3, otro_raza)
        _portar_arma(g3, P0, 3178, portador3)
        for _ in range(5):
            colocar_onyria(g3, P1, ORO_SIN, Zone.CASTILLO)
        _ejecutar_combate_directo(g3, portador3.uid)
        self.assertFalse(g3.elecciones)

    # ============================================================== #3179 Bastón de la Noche
    def test_c3179_exhumar_y_portador_mas1(self):
        g = partida_onyria(1001)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # F2
        _neutralizar(g, portador)
        _portar_arma(g, P0, 3179, portador)
        self.assertEqual(g.fuerza_efectiva(portador), 3)
        self.assertIn("Exhumar", def_de_onyria(3179).palabras_clave)

    def test_c3179_dano_combate_misma_raza_modal(self):
        # Modo 1: poner en juego Aliado coste <= 2 del Cementerio propio
        g = partida_onyria(1002)
        _vigilia(g, P0, turno=2)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)  # Faerie
        _neutralizar(g, portador)
        _portar_arma(g, P0, 3179, portador)
        cem_al = colocar_onyria(g, P0, ALIADO_C2, Zone.CEMENTERIO)
        _neutralizar(g, cem_al)
        for _ in range(5):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        _ejecutar_combate_directo(g, portador.uid)
        self.assertTrue(g.elecciones)
        responder_onyria(g, opcion="poner_aliado", elegir=[cem_al.uid])
        self.assertIs(cem_al.zona, Zone.LINEA_DEFENSA)

        # Modo 2: Robar 2 cartas
        g2 = partida_onyria(1003)
        _vigilia(g2, P0, turno=2)
        portador2 = _colocar_aliado_listo(g2, P0, ALIADO_C1)
        _neutralizar(g2, portador2)
        _portar_arma(g2, P0, 3179, portador2)
        for _ in range(4):
            colocar_onyria(g2, P0, ORO_SIN, Zone.CASTILLO)
        for _ in range(5):
            colocar_onyria(g2, P1, ORO_SIN, Zone.CASTILLO)
        mano_antes = len(g2.state.jugadores[P0].mano)

        _ejecutar_combate_directo(g2, portador2.uid)
        self.assertTrue(g2.elecciones)
        responder_onyria(g2, opcion="robar_dos")
        self.assertEqual(len(g2.state.jugadores[P0].mano), mano_antes + 2)

    # ============================================================== #3356 Batallón de Ovejas
    def test_c3356_jugable_desde_destierro_cuatro_o_menos(self):
        g = partida_onyria(1101)
        _vigilia(g, P0, turno=2)
        ovejas = colocar_onyria(g, P0, 3356, Zone.DESTIERRO)
        for _ in range(5):
            colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        # Con 5 cartas en mano NO se puede jugar desde Destierro
        jugables_5 = [a.uid for a in g.acciones_legales()
                      if a.tipo is ActionType.JUGAR_CARTA]
        self.assertNotIn(ovejas.uid, jugables_5)

        # Con 4 cartas en mano SÍ se puede jugar desde Destierro (coste 0)
        g.state.mover(g.state.jugadores[P0].mano[0], Zone.CEMENTERIO, razon="test")
        acts_4 = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.JUGAR_CARTA and a.uid == ovejas.uid]
        self.assertTrue(acts_4)
        g.aplicar(acts_4[0])
        self.assertIs(ovejas.zona, Zone.LINEA_DEFENSA)

    def test_c3356_mover_linea_ataque_no_bloquear_y_destierro_si_ataca(self):
        # B3: mover a Línea de Ataque exige estar en Línea de Defensa y NO dispara destierro en Fase Final
        g = partida_onyria(1102)
        _vigilia(g, P0, turno=2)
        ovejas = _colocar_aliado_listo(g, P0, 3356)
        blq_rival = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, blq_rival)

        _activar(g, P0, ovejas, "activada:batallon_ovejas_mover_y_no_bloquear",
                 objetivos=[blq_rival.uid])
        self.assertIs(ovejas.zona, Zone.LINEA_ATAQUE)
        self.assertTrue(g.es_no_bloqueable(blq_rival))

        # Ya en Línea de Ataque, no puede volver a activarse (ni siquiera en otro turno si siguiera allí)
        acts_ataque = [a for a in activaciones_onyria(g, ovejas, P0)
                       if _clave_de(g, ovejas, a) == "activada:batallon_ovejas_mover_y_no_bloquear"]
        self.assertEqual(acts_ataque, [])

        # Como NO atacó (solo se movió por efecto), en Fase Final NO se destierra
        g.state.tp = TP.INICIO_FASE_FINAL
        g.disparar_evento_lote("fase_final", [ovejas])
        self.assertIs(ovejas.zona, Zone.LINEA_ATAQUE)

        # Si ATACA, en la Fase Final SÍ se destierra
        g2 = partida_onyria(1103)
        _vigilia(g2, P0, turno=2)
        ovejas2 = _colocar_aliado_listo(g2, P0, 3356)
        for _ in range(4):
            colocar_onyria(g2, P1, ORO_SIN, Zone.CASTILLO)
        _ejecutar_combate_directo(g2, ovejas2.uid)
        g2.state.tp = TP.INICIO_FASE_FINAL
        g2.disparar_evento_lote("fase_final", [ovejas2])
        self.assertIs(ovejas2.zona, Zone.DESTIERRO)

    # ============================================================== #3365 Caballero Espejado
    def test_c3365_etb_destruye_coste_2_y_juega_aliado_coste_1(self):
        g = partida_onyria(1201)
        _vigilia(g, P0, turno=2)
        obj_c2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, obj_c2)
        al_mano = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, al_mano)
        cab = colocar_onyria(g, P0, 3365, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)

        jugar_onyria(g, cab)
        # Aceptar ETB -> destruir obj_c2 -> jugar al_mano sin coste (sin usar buscar)
        _responder_pasos(g, elegir=[obj_c2.uid, al_mano.uid])
        self.assertIs(obj_c2.zona, Zone.CEMENTERIO)
        self.assertIs(al_mano.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(any(ev.tipo.startswith("buscar") for ev in g.state.log.events))

    def test_c3365_ataque_destruye_y_juega_desde_cementerio(self):
        g = partida_onyria(1202)
        _vigilia(g, P0, turno=2)
        cab = _colocar_aliado_listo(g, P0, 3365, turno_entrada=2)
        obj_c2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, obj_c2)
        al_cem = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        _neutralizar(g, al_cem)
        for _ in range(6):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        _ejecutar_combate_directo(g, cab.uid)
        self.assertTrue(g.elecciones)
        _responder_pasos(g, elegir=[obj_c2.uid, al_cem.uid])
        self.assertIs(obj_c2.zona, Zone.CEMENTERIO)
        self.assertIs(al_cem.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(any(ev.tipo.startswith("buscar") for ev in g.state.log.events))

    def test_c3365_dano_combate_al_destierro_y_imbloqueable(self):
        g = partida_onyria(1203)
        _vigilia(g, P0, turno=2)
        cab = _colocar_aliado_listo(g, P0, 3365, turno_entrada=2)
        self.assertTrue(g.es_imbloqueable(cab))
        self.assertEqual(C.destino_dano_combate(g, cab), "destierro")
        for _ in range(6):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        dest_antes = len(g.state.jugadores[P1].destierro)
        _ejecutar_combate_directo(g, cab.uid)
        # Rechazar disparador de ataque si aparece y continuar combate
        if g.elecciones:
            responder_onyria(g, aceptar=False)
        _avanzar_hasta_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), dest_antes + 4)


if __name__ == "__main__":
    unittest.main()
