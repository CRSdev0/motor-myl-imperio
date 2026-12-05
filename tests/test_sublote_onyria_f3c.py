"""Sublote F3-C de Onyria: respuestas, prevenciones, modos mixtos y jugadas desde Cementerio.

Cubre los 12 diseños únicos (14 fichas con variantes):
* 3023 Hook (Aliado)
* 3026 Conde Drácula (Aliado)
* 3059 Jim Hawkins (Aliado)
* 3069 Viaje en Globo (Talismán)
* 3091 / 3190 Gobogeg (Aliado)
* 3138 / 3237 Jane Eyre (Aliado)
* 3342 Trampa Dulce (Arma)
* 3350 Mesa del Té (Tótem)
* 3354 Amor de Dulcinea (Talismán)
* 3367 Visión Heroica (Talismán)
* 3372 Gersemi (Aliado)
* 3377 General Washington (Aliado)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306          # Oro sin habilidad
ALIADO_C1 = 3022        # Sombrerero Loco (Aliado coste 1, F2, Faerie)
ALIADO_C2 = 3005        # Peter Pan (Aliado coste 2, F3, Faerie)
ALIADO_HEROE = 3007     # Alicia (Aliado coste 2, F2, Héroe)
ALIADO_C3 = 3002        # Sherlock Holmes (Aliado coste 3, F5, Caballero)
TOTEM_C2 = 3013         # Transilvania (Tótem coste 2)
ARMA_C1 = 3012          # Estaca (Arma coste 1)
ARMA_C2 = 3154          # Peacemaker (Arma coste 2)
TALISMAN_DESTRUIR = 3111  # Danza del Cuchillo (Talismán coste 2)
TALISMAN_ANULAR = 3384    # Ciempiés SP (Talismán coste 1, anula <= 3)
TALISMAN_SHEUT = 3382     # Sheut (Talismán coste 1, anula <=1 o cancela)
TALISMAN_C3 = 3284        # Escorpión de Seth (Talismán coste 3)

FICHAS_F3C = (
    3023, 3026, 3059, 3069,
    3091, 3190,
    3138, 3237,
    3342, 3350, 3354, 3367, 3372, 3377,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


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


def _activar(g, jugador, fuente, clave, *, opcion=None, seleccion=None):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave
        and (opcion is None or _opcion_de(g, fuente, a) == opcion)
    ]
    if seleccion is not None:
        sel_t = tuple(seleccion)
        acts = [a for a in acts if tuple(a.seleccion or ()) == sel_t]
    assert acts, f"No se encontró activada {clave!r} (opcion={opcion!r}) para {fuente.uid}"
    g.aplicar(acts[0])


def _cerrar_ventanas(g, max_pasos=30):
    for _ in range(max_pasos):
        if not g.elecciones:
            break
        pend = g.elecciones[0]
        if pend.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _elegir_opcion(g, indice_o_texto):
    pend = g.elecciones[0]
    if isinstance(indice_o_texto, int):
        val = pend.opciones[indice_o_texto]
    else:
        val = indice_o_texto
    g.aplicar(Action.elegir_opcion(val))


class TestSubloteOnyriaF3C(unittest.TestCase):
    """Pruebas por cláusula del Sublote F3-C de Onyria."""

    def test_f3c_catalogo_y_metadatos(self):
        for num in FICHAS_F3C:
            ent = entrada_de_onyria(num)
            self.assertTrue(ent.get("completo"), f"#{num} debe tener completo=True")
            self.assertTrue(ent.get("completo_carta"), f"#{num} debe tener completo_carta=True")

    # ------------------------------------------------------------------
    # #3023 Hook (C1)
    # ------------------------------------------------------------------
    def test_c3023_previene_anular_aliado(self):
        g = partida_onyria(seed=30231)
        _vigilia(g, P0)
        hook = _colocar_aliado_listo(g, P0, 3023)
        aliado_mano = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, aliado_mano)
        anulador = colocar_onyria(g, P1, TALISMAN_ANULAR, Zone.MANO)
        _oros(g, P0, 2)
        _oros(g, P1, 2)

        g.aplicar(Action.jugar(aliado_mano.uid))
        # P1 responde anulando el Aliado con Ciempiés SP
        resp_p1 = [a for a in g.acciones_legales()
                   if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador.uid]
        self.assertTrue(resp_p1)
        g.aplicar(resp_p1[0])
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([aliado_mano.uid]))

        # En la ventana de respuesta del anulador, P0 destierra a Hook para prevenir la anulación
        resps_hook = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.ACTIVAR_HABILIDAD
                      and a.uid == hook.uid
                      and _clave_de(g, hook, a) == "activada:hook_previene_anular_aliado"]
        self.assertTrue(resps_hook, "Hook debe ofrecer prevenir que el Aliado sea Anulado")
        g.aplicar(resps_hook[0])
        _cerrar_ventanas(g)

        self.assertIs(hook.zona, Zone.DESTIERRO)
        self.assertTrue(aliado_mano.zona.en_juego, "El Aliado debe entrar en juego al prevenirse la anulación")

    def test_c3023_previene_salida_aliado(self):
        g = partida_onyria(seed=30232)
        _vigilia(g, P1)
        hook = _colocar_aliado_listo(g, P0, 3023)
        victima = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, victima)
        destructor = colocar_onyria(g, P1, TALISMAN_DESTRUIR, Zone.MANO)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(destructor.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([victima.uid]))
        # P1 pasa prioridad si la tiene en Paso D
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())

        resps_hook = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.ACTIVAR_HABILIDAD
                      and a.uid == hook.uid
                      and _clave_de(g, hook, a) == "activada:hook_previene_salida_aliado"]
        self.assertTrue(resps_hook, "Hook debe ofrecer prevenir que el Aliado salga del juego")
        g.aplicar(resps_hook[0])
        _cerrar_ventanas(g)

        self.assertIs(hook.zona, Zone.DESTIERRO)
        self.assertTrue(victima.zona.en_juego, "La víctima no debe salir del juego")

    def test_c3023_mostrado_por_aliado_castillo_mano_y_limite_nombre(self):
        g = partida_onyria(seed=30233)
        _vigilia(g, P0)
        # Colocamos a Jim Hawkins (#3059, Aliado cuyo ETB usa `mostrar`) y dos copias de Hook en el Castillo
        jim = colocar_onyria(g, P0, 3059, Zone.MANO)
        _oros(g, P0, 4)
        oro_tope = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        hook1 = colocar_onyria(g, P0, 3023, Zone.CASTILLO)
        hook2 = colocar_onyria(g, P0, 3023, Zone.CASTILLO)
        # Ponemos hook1 y hook2 arriba del oro para que ambos sean mostrados por Jim
        p0 = g.state.jugadores[P0]
        p0.castillo.remove(oro_tope)
        p0.castillo.remove(hook1)
        p0.castillo.remove(hook2)
        p0.castillo.appendleft(oro_tope)
        p0.castillo.appendleft(hook2)
        p0.castillo.appendleft(hook1)

        sacrificio1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        sacrificio2 = colocar_onyria(g, P0, ALIADO_C2, Zone.MANO)
        _neutralizar(g, sacrificio1)
        _neutralizar(g, sacrificio2)

        g.aplicar(Action.jugar(jim.uid))
        _cerrar_ventanas(g)
        # Al terminar el mostrar de Jim (Aliado), se declara el disparo opcional de Hook
        self.assertTrue(g.elecciones, "Debe abrirse la declaración de carta_mostrada para Hook")
        pend = g.elecciones[0]
        self.assertEqual(pend.parametro, "declaracion_disparadores")
        # Aceptamos el primer disparo de Hook
        g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        # Pagamos el coste de Desterrar 1 carta de la Mano (sacrificio1) y cerramos Paso D
        for _ in range(8):
            if not g.elecciones:
                break
            ep = g.elecciones[0]
            if ep.tipo.name == "RESPUESTA":
                g.aplicar(Action.no_responder())
            elif ep.tipo.name == "CARTAS":
                if sacrificio1.uid in ep.candidatos:
                    g.aplicar(Action.elegir_cartas([sacrificio1.uid]))
                else:
                    g.aplicar(Action.elegir_cartas([ep.candidatos[0]]))
            else:
                break
        _cerrar_ventanas(g)

        self.assertIs(sacrificio1.zona, Zone.DESTIERRO)
        self.assertGreaterEqual(p0.oro_virtual_disponible("Aliados"), 1)
        self.assertGreaterEqual(p0.oro_virtual_disponible("Armas"), 1)
        self.assertEqual(p0.oro_virtual_disponible("Talismanes"), 0)

        # Caso 2: segunda muestra en el mismo turno (desde Mano) NO debe disparar por limite_por_nombre=1
        hook_mano = colocar_onyria(g, P0, 3023, Zone.MANO)
        aliado_fuente = _colocar_aliado_listo(g, P0, ALIADO_C1)
        g.registrar_cartas_mostradas([hook_mano.uid], P0, fuente=aliado_fuente)
        res_lim = g.despachar_mostradas_pendientes()
        self.assertFalse(g.elecciones, "limite_por_nombre: 1 debe impedir un segundo uso en el mismo turno")

        # Caso 3: en un turno nuevo, mostrado desde Mano por un Aliado SÍ dispara; por un Talismán NO dispara
        _vigilia(g, P0, turno=4)
        tal_fuente = colocar_onyria(g, P0, TALISMAN_DESTRUIR, Zone.CEMENTERIO)
        g.registrar_cartas_mostradas([hook_mano.uid], P0, fuente=tal_fuente)
        g.despachar_mostradas_pendientes()
        self.assertFalse(g.elecciones, "Mostrado por un Talismán no debe disparar a Hook")

        g.registrar_cartas_mostradas([hook_mano.uid], P0, fuente=aliado_fuente)
        g.despachar_mostradas_pendientes()
        self.assertTrue(g.elecciones, "En turno nuevo, mostrado desde Mano por Aliado debe disparar")

    # ------------------------------------------------------------------
    # #3026 Conde Drácula
    # ------------------------------------------------------------------
    def test_c3026_etb_mira_cuatro_mano_cementerio_baraja(self):
        g = partida_onyria(seed=30261)
        _vigilia(g, P0)
        dracula = colocar_onyria(g, P0, 3026, Zone.MANO)
        _oros(g, P0, 2)
        for _ in range(6):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        p0 = g.state.jugadores[P0]
        mano_antes = len(p0.mano)
        cem_antes = len(p0.cementerio)
        cast_antes = len(p0.castillo)

        g.aplicar(Action.jugar(dracula.uid))
        _cerrar_ventanas(g)
        # Primera elección: 1 carta a Mano
        self.assertTrue(g.elecciones)
        c_mano = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas([c_mano]))
        # Segunda elección: 1 carta a Cementerio
        self.assertTrue(g.elecciones)
        c_cem = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas([c_cem]))
        _cerrar_ventanas(g)

        self.assertEqual(len(p0.mano), mano_antes)  # -1 dracula +1 mirada
        self.assertEqual(len(p0.cementerio), cem_antes + 1)
        self.assertEqual(len(p0.castillo), cast_antes - 2)

    def test_c3026_desterrar_anula_talisman_o_totem_coste_2(self):
        g = partida_onyria(seed=30262)
        _vigilia(g, P1)
        dracula = _colocar_aliado_listo(g, P0, 3026)
        totem_rival = colocar_onyria(g, P1, TOTEM_C2, Zone.MANO)
        _neutralizar(g, totem_rival)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(totem_rival.uid))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps = [a for a in g.acciones_legales()
                 if a.tipo is ActionType.ACTIVAR_HABILIDAD
                 and a.uid == dracula.uid]
        self.assertTrue(resps, "Conde Drácula debe poder Anular Tótem coste 2")
        g.aplicar(resps[0])
        _cerrar_ventanas(g)

        self.assertIs(dracula.zona, Zone.DESTIERRO)
        self.assertIs(totem_rival.zona, Zone.CEMENTERIO)

        # Caso negativo: Aliado coste 1 NO puede ser anulado por Conde Drácula
        dracula2 = _colocar_aliado_listo(g, P0, 3026)
        aliado_rival = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        _neutralizar(g, aliado_rival)
        _oros(g, P1, 2)
        g.aplicar(Action.jugar(aliado_rival.uid))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps_neg = [a for a in g.acciones_legales()
                     if a.tipo is ActionType.ACTIVAR_HABILIDAD
                     and a.uid == dracula2.uid]
        self.assertFalse(resps_neg, "Conde Drácula no debe poder Anular un Aliado")

    # ------------------------------------------------------------------
    # #3059 Jim Hawkins
    # ------------------------------------------------------------------
    def test_c3059_no_puede_ser_anulado(self):
        g = partida_onyria(seed=30591)
        _vigilia(g, P0)
        jim = colocar_onyria(g, P0, 3059, Zone.MANO)
        anulador = colocar_onyria(g, P1, TALISMAN_ANULAR, Zone.MANO)
        _oros(g, P0, 4)
        _oros(g, P1, 2)

        g.aplicar(Action.jugar(jim.uid))
        resps = [a for a in g.acciones_legales()
                 if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador.uid]
        self.assertFalse(resps, "Jim Hawkins no puede ser Anulado")

    def test_c3059_etb_muestra_hasta_oro_a_mano(self):
        g = partida_onyria(seed=30592)
        _vigilia(g, P0)
        jim = colocar_onyria(g, P0, 3059, Zone.MANO)
        _oros(g, P0, 4)
        p0 = g.state.jugadores[P0]
        oro_obj = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        relleno = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        p0.castillo.remove(oro_obj)
        p0.castillo.remove(relleno)
        p0.castillo.appendleft(oro_obj)
        p0.castillo.appendleft(relleno)

        g.aplicar(Action.jugar(jim.uid))
        _cerrar_ventanas(g)
        self.assertIs(oro_obj.zona, Zone.MANO)
        self.assertIs(relleno.zona, Zone.CASTILLO)

    def test_c3059_recargo_cancelar_heroes_en_tu_turno(self):
        g = partida_onyria(seed=30593)
        _vigilia(g, P0)
        jim = _colocar_aliado_listo(g, P0, 3059)
        alicia = jim
        g.habilidades[jim.def_id] = {
            **g.habilidades[jim.def_id],
            "activadas": [{
                "clave": "test:heroe_roba",
                "programa": [{"v": "robar", "params": {"n": 1}}],
            }],
        }
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        sheut = colocar_onyria(g, P1, TALISMAN_SHEUT, Zone.MANO)
        # Sheut cuesta 1 Oro; con Jim Hawkins en turno propio de P0, cancelar a Alicia (Héroe) cuesta +1 (total 2)
        # Igualamos Oros para que Sheut no reduzca su propio coste
        _oros(g, P0, 1)
        _oros(g, P1, 1)

        # P0 activa habilidad de Alicia (Héroe)
        acts_alicia = activaciones_onyria(g, alicia, P0)
        self.assertTrue(acts_alicia)
        g.aplicar(acts_alicia[0])
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([alicia.uid]))
        if g.elecciones and g.elecciones[0].jugador == P0:
            g.aplicar(Action.no_responder())

        # Con solo 1 Oro, P1 NO puede pagar Sheut (1 + 1 recargo = 2), por lo que Paso D ni ofrece Sheut
        resps_1 = [a for a in g.acciones_legales()
                   if a.tipo is ActionType.JUGAR_CARTA and a.uid == sheut.uid]
        self.assertFalse(resps_1, "Con solo 1 Oro el rival no debe poder cancelar habilidad de Héroe en tu turno")

        # En una partida paralela con 2 Oros en P1 (y 2 en P0), sí puede pagar el recargo (2 Oros) y cancelar
        g2 = partida_onyria(seed=30594)
        _vigilia(g2, P0)
        jim2 = _colocar_aliado_listo(g2, P0, 3059)
        alicia2 = jim2
        g2.habilidades[jim2.def_id] = {
            **g2.habilidades[jim2.def_id],
            "activadas": [{
                "clave": "test:heroe_roba",
                "programa": [{"v": "robar", "params": {"n": 1}}],
            }],
        }
        for _ in range(4):
            colocar_onyria(g2, P0, ORO_SIN, Zone.CASTILLO)
        sheut2 = colocar_onyria(g2, P1, TALISMAN_SHEUT, Zone.MANO)
        _oros(g2, P0, 2)
        _oros(g2, P1, 2)
        acts2 = activaciones_onyria(g2, alicia2, P0)
        g2.aplicar(acts2[0])
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([alicia2.uid]))
        if g2.elecciones and g2.elecciones[0].jugador == P0:
            g2.aplicar(Action.no_responder())
        resps_2 = [a for a in g2.acciones_legales()
                   if a.tipo is ActionType.JUGAR_CARTA and a.uid == sheut2.uid]
        self.assertTrue(resps_2, "Con 2 Oros el rival sí puede pagar el recargo y cancelar")
        oro_antes = len(g2.state.jugadores[P1].reserva_oro)
        g2.aplicar(resps_2[0])
        _cerrar_ventanas(g2)
        self.assertEqual(len(g2.state.jugadores[P1].reserva_oro), oro_antes - 2)

        # En turno del rival, el recargo NO aplica
        _vigilia(g, P1, turno=3)
        self.assertEqual(g.recargo_accion_max(P1, ("cancelar",)), 0)

    # ------------------------------------------------------------------
    # #3069 Viaje en Globo (C4)
    # ------------------------------------------------------------------
    def test_c3069_agrupacion_destierro_prevencion_dano_y_fase_final(self):
        # Escenario A: jugado en Agrupación propia, va al Destierro, previene daño de combate y daño directo
        g = partida_onyria(seed=30691)
        g.state.turno = 2
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.AGRUPACION
        g.primer_turno = False
        globo = colocar_onyria(g, P0, 3069, Zone.MANO)
        _oros(g, P0, 2)
        for _ in range(8):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        g._abrir_ventana_fase("agrupacion_propia")
        descarte_combate = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        descarte_directo = colocar_onyria(g, P0, ALIADO_C2, Zone.MANO)
        _neutralizar(g, descarte_combate)
        _neutralizar(g, descarte_directo)

        jugables = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == globo.uid]
        self.assertTrue(jugables, "Viaje en Globo debe poder jugarse en Agrupación propia")
        g.aplicar(jugables[0])
        _cerrar_ventanas(g)
        self.assertIs(globo.zona, Zone.DESTIERRO, "Viaje en Globo debe ir al Destierro al jugarlo")

        # 1) Daño directo por efecto: 1 descarte previene todo el Botar
        cast_antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=3, a="rival")
        self.assertTrue(g.elecciones, "Debe ofrecer descartar 1 carta para prevenir daño directo")
        g.aplicar(Action.elegir_cartas([descarte_directo.uid]))
        self.assertIs(descarte_directo.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), cast_antes)
        self.assertEqual(g.state.jugadores[P0].descartes_prevencion_dano_este_turno, 1)

        # 2) Daño de combate: 1 descarte previene TODO el daño total del paso (AMB-014)
        atacante = _colocar_aliado_listo(g, P1, ALIADO_C3, Zone.LINEA_ATAQUE)
        _neutralizar(g, atacante)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.atacantes = [atacante.uid]
        g.bloqueos = {}
        g._asignar_dano()
        self.assertTrue(g.elecciones, "Debe ofrecer descartar 1 carta para prevenir el daño de combate")
        g.aplicar(Action.elegir_cartas([descarte_combate.uid]))
        self.assertIs(descarte_combate.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), cast_antes)

        # 3) Fase Final cuando SÍ descartaste: Roba 2, pero NO abre Barajar
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        objetivo_barajar = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, objetivo_barajar)
        mano_antes = len(g.state.jugadores[P0].mano)
        g._disparar_ventana("fase_final")
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        self.assertTrue(objetivo_barajar.zona.en_juego, "Si descartaste, no debes Barajar en Fase Final")

        # Escenario B: NO descartaste por este efecto -> en Fase Final Roba 2 y puedes Barajar carta coste <= 2
        g2 = partida_onyria(seed=30692)
        _vigilia(g2, P0)
        globo2 = colocar_onyria(g2, P0, 3069, Zone.MANO)
        _oros(g2, P0, 2)
        for _ in range(5):
            colocar_onyria(g2, P0, ORO_SIN, Zone.CASTILLO)
        obj2 = _colocar_aliado_listo(g2, P1, ALIADO_C1)
        _neutralizar(g2, obj2)
        g2.aplicar(Action.jugar(globo2.uid))
        _cerrar_ventanas(g2)

        mano2_antes = len(g2.state.jugadores[P0].mano)
        g2._disparar_ventana("fase_final")
        _cerrar_ventanas(g2)
        self.assertTrue(g2.elecciones, "Sin descartes previos, en Fase Final debe ofrecer Barajar coste <= 2")
        g2.aplicar(Action.elegir_cartas([obj2.uid]))
        _cerrar_ventanas(g2)
        self.assertEqual(len(g2.state.jugadores[P0].mano), mano2_antes + 2)
        self.assertIs(obj2.zona, Zone.CASTILLO)

    # ------------------------------------------------------------------
    # #3091 / #3190 Gobogeg
    # ------------------------------------------------------------------
    def _assert_gobogeg_etb(self, num):
        g = partida_onyria(seed=num * 10 + 1)
        _vigilia(g, P0)
        gob = colocar_onyria(g, P0, num, Zone.MANO)
        tot = colocar_onyria(g, P0, TOTEM_C2, Zone.CASTILLO)
        oro = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        _oros(g, P0, 4)

        g.aplicar(Action.jugar(gob.uid))
        _cerrar_ventanas(g)
        # Declarar disparador opcional
        if g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas([g.elecciones[0].candidatos[0]]))
        _cerrar_ventanas(g)
        # Elegir Tótem y luego Oro si abre elección
        for _ in range(4):
            if not g.elecciones:
                break
            p = g.elecciones[0]
            if p.tipo.name == "RESPUESTA":
                g.aplicar(Action.no_responder())
            elif p.tipo.name == "CARTAS":
                if tot.uid in p.candidatos:
                    g.aplicar(Action.elegir_cartas([tot.uid]))
                elif oro.uid in p.candidatos:
                    g.aplicar(Action.elegir_cartas([oro.uid]))
                else:
                    g.aplicar(Action.elegir_cartas([p.candidatos[0]]))
        self.assertIs(tot.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.MANO)

    def _assert_gobogeg_anular(self, num):
        g = partida_onyria(seed=num * 10 + 2)
        _vigilia(g, P1)
        gob = _colocar_aliado_listo(g, P0, num)
        carta_c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.MANO)
        _neutralizar(g, carta_c2)
        _oros(g, P0, 2)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(carta_c2.uid))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps = [a for a in g.acciones_legales()
                 if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == gob.uid]
        self.assertTrue(resps)
        g.aplicar(resps[0])
        _cerrar_ventanas(g)
        self.assertIs(carta_c2.zona, Zone.CEMENTERIO)

        # Una vez por turno: segundo intento en el mismo turno no se ofrece
        carta_c1 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        _neutralizar(g, carta_c1)
        g.aplicar(Action.jugar(carta_c1.uid))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps2 = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == gob.uid]
        self.assertFalse(resps2)

    def test_c3091_etb_busca_totem_y_oro(self):
        self._assert_gobogeg_etb(3091)

    def test_c3091_paga_oro_anula_coste_2(self):
        self._assert_gobogeg_anular(3091)

    def test_c3190_etb_busca_totem_y_oro(self):
        self._assert_gobogeg_etb(3190)

    def test_c3190_paga_oro_anula_coste_2(self):
        self._assert_gobogeg_anular(3190)

    # ------------------------------------------------------------------
    # #3138 / #3237 Jane Eyre
    # ------------------------------------------------------------------
    def _assert_jane_eyre_prevencion(self, num):
        g = partida_onyria(seed=num * 10 + 1)
        _vigilia(g, P1)
        jane = _colocar_aliado_listo(g, P0, num)
        otro = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, otro)
        self.assertTrue(bool(C.keywords_con_auras(g, jane) & (1 << 0)) or "Furia" in def_de_onyria(num).palabras_clave)

        # Si el rival intenta destruir al OTRO Aliado, Jane NO puede prevenirlo (solo_fuente)
        dest1 = colocar_onyria(g, P1, TALISMAN_DESTRUIR, Zone.MANO)
        _oros(g, P1, 5)
        g.aplicar(Action.jugar(dest1.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([otro.uid]))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps_otro = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == jane.uid]
        self.assertFalse(resps_otro, "Jane Eyre solo previene que ELLA misma salga del juego")
        _cerrar_ventanas(g)

        # Ahora el rival intenta destruir a Jane: destruyendo otro Aliado propio la salva
        sacrificio = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, sacrificio)
        dest2 = colocar_onyria(g, P1, TALISMAN_DESTRUIR, Zone.MANO)
        g.aplicar(Action.jugar(dest2.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([jane.uid]))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps_jane = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == jane.uid]
        self.assertTrue(resps_jane, "Jane Eyre debe poder destruir otro Aliado propio para prevenir su salida")
        g.aplicar(resps_jane[0])
        _cerrar_ventanas(g)
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertTrue(jane.zona.en_juego)

    def _assert_jane_eyre_fuerza_permanente(self, num):
        g = partida_onyria(seed=num * 10 + 2)
        _vigilia(g, P1)
        jane = _colocar_aliado_listo(g, P0, num)
        f_base = g.fuerza_efectiva(jane)
        _oros(g, P1, 10)
        # 4 talismanes rivales en el mismo turno: solo los primeros 3 dan +2 (+6 total)
        for _ in range(4):
            t = colocar_onyria(g, P1, TALISMAN_C3, Zone.MANO)
            g.habilidades[t.def_id] = {
                "resolucion_talisman": {
                    "objetivos_declaracion": [],
                    "programa": [{"v": "generar_oro", "params": {"n": 1}}],
                }
            }
            g.aplicar(Action.jugar(t.uid))
            _cerrar_ventanas(g)
        self.assertEqual(g.fuerza_efectiva(jane), f_base + 6)
        # Al cambiar de turno, el +6 es permanente
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(jane), f_base + 6)

    def test_c3138_furia_y_destruir_otro_previene_salida_propia(self):
        self._assert_jane_eyre_prevencion(3138)

    def test_c3138_talisman_rival_mas2_permanente_hasta_3(self):
        self._assert_jane_eyre_fuerza_permanente(3138)

    def test_c3237_furia_y_destruir_otro_previene_salida_propia(self):
        self._assert_jane_eyre_prevencion(3237)

    def test_c3237_talisman_rival_mas2_permanente_hasta_3(self):
        self._assert_jane_eyre_fuerza_permanente(3237)

    # ------------------------------------------------------------------
    # #3342 Trampa Dulce
    # ------------------------------------------------------------------
    def test_c3342_portador_mas2_indestructible_y_cambiar_portador_al_salir(self):
        g = partida_onyria(seed=33421)
        _vigilia(g, P0)
        p1 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        p2 = _colocar_aliado_listo(g, P0, ALIADO_C2)
        _neutralizar(g, p1)
        _neutralizar(g, p2)
        f_base = g.fuerza_efectiva(p1)
        arma = _portar_arma(g, P0, 3342, p1)

        self.assertEqual(g.fuerza_efectiva(p1), f_base + 2)
        self.assertTrue(g.es_indestructible(p1))

        # Si el portador sale del juego (ej. Barajado), ofrece cambiar de portador opcionalmente
        g.state.mover(p1, Zone.CASTILLO, index="fondo", razon="barajada")
        self.assertTrue(g.elecciones, "Trampa Dulce debe ofrecer cambiar de portador al salir p1")
        _elegir_opcion(g, "Cambiar de portador")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([p2.uid]))
        self.assertTrue(arma.zona.en_juego)
        self.assertIn(arma.uid, p2.armas)

        # Si el portador sale y el jugador elige "No cambiar", Trampa Dulce sale con él
        p3 = _colocar_aliado_listo(g, P0, ALIADO_C3)
        _neutralizar(g, p3)
        g.state.mover(p2, Zone.DESTIERRO, razon="desterrada")
        self.assertTrue(g.elecciones)
        _elegir_opcion(g, "No cambiar")
        self.assertIs(arma.zona, Zone.DESTIERRO)

    def test_c3342_paga_oro_anula_talisman_o_totem_hasta_2(self):
        g = partida_onyria(seed=33422)
        _vigilia(g, P1)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        arma = _portar_arma(g, P0, 3342, portador)
        _oros(g, P0, 4)
        _oros(g, P1, 8)

        # Hasta 2 veces por turno: las 2 primeras anulan, la 3.ª ya no se ofrece
        for i in range(3):
            tot = colocar_onyria(g, P1, TOTEM_C2, Zone.MANO)
            _neutralizar(g, tot)
            g.aplicar(Action.jugar(tot.uid))
            if g.elecciones and g.elecciones[0].jugador == P1:
                g.aplicar(Action.no_responder())
            resps = [a for a in g.acciones_legales()
                     if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == arma.uid]
            if i < 2:
                self.assertTrue(resps, f"Intento {i + 1} debe ofrecer anular")
                g.aplicar(resps[0])
                _cerrar_ventanas(g)
                self.assertIs(tot.zona, Zone.CEMENTERIO)
            else:
                self.assertFalse(resps, "El 3.er intento en el mismo turno no debe ofrecerse")
                _cerrar_ventanas(g)
                self.assertTrue(tot.zona.en_juego)

    # ------------------------------------------------------------------
    # #3350 Mesa del Té (C2)
    # ------------------------------------------------------------------
    def test_c3350_exhumar_y_fuerza_aliados(self):
        g = partida_onyria(seed=33501)
        _vigilia(g, P0)
        d = def_de_onyria(3350)
        self.assertIn("Exhumar", d.palabras_clave)
        propio = _colocar_aliado_listo(g, P0, ALIADO_C1)
        rival = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, propio)
        _neutralizar(g, rival)
        f_propio = g.fuerza_efectiva(propio)
        f_rival = g.fuerza_efectiva(rival)

        colocar_onyria(g, P0, 3350, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(propio), f_propio + 1)
        self.assertEqual(g.fuerza_efectiva(rival), f_rival)

    def test_c3350_previene_sube_y_roba_condicional(self):
        g = partida_onyria(seed=33502)
        _vigilia(g, P1)
        mesa = colocar_onyria(g, P0, 3350, Zone.LINEA_APOYO)
        for _ in range(6):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        a1 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        a2 = _colocar_aliado_listo(g, P0, ALIADO_C2)
        a3 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        for a in (a1, a2, a3):
            _neutralizar(g, a)
        _oros(g, P1, 8)

        # Uso 1: Aliado normal -> previene, sube a Mano y Roba 2
        mano_antes = len(g.state.jugadores[P0].mano)
        t1 = colocar_onyria(g, P1, TALISMAN_DESTRUIR, Zone.MANO)
        g.aplicar(Action.jugar(t1.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([a1.uid]))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps1 = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == mesa.uid]
        self.assertTrue(resps1)
        g.aplicar(resps1[0])
        _cerrar_ventanas(g)
        self.assertIs(a1.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 3)  # +1 subido +2 robadas

        # Uso 2: Aliado con `no_sale` -> previene, NO puede subir a Mano, por lo tanto NO Roba 2
        E.conceder_estado(g, P0, carta=a2.uid, estado="no_sale", duracion="turno")
        mano_antes2 = len(g.state.jugadores[P0].mano)
        t2 = colocar_onyria(g, P1, TALISMAN_DESTRUIR, Zone.MANO)
        g.aplicar(Action.jugar(t2.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([a2.uid]))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps2 = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == mesa.uid]
        self.assertTrue(resps2)
        g.aplicar(resps2[0])
        _cerrar_ventanas(g)
        self.assertTrue(a2.zona.en_juego, "Con no_sale el Aliado permanece en juego")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes2,
                         "Si la subida a la Mano no se concreta, NO se debe Robar 2")

        # Uso 3 en el mismo turno: ya alcanzó veces_por_turno=2
        t3 = colocar_onyria(g, P1, TALISMAN_DESTRUIR, Zone.MANO)
        g.aplicar(Action.jugar(t3.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([a3.uid]))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps3 = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == mesa.uid]
        self.assertFalse(resps3, "Mesa del Té no debe ofrecerse más de 2 veces por turno")

    # ------------------------------------------------------------------
    # #3354 Amor de Dulcinea
    # ------------------------------------------------------------------
    def test_c3354_al_ser_anulado_y_modos_prevenir_barajar(self):
        # 1) Si es Anulado, Roba 2 cartas
        g = partida_onyria(seed=33541)
        _vigilia(g, P0)
        amor = colocar_onyria(g, P0, 3354, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        obj = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, obj)
        anulador = colocar_onyria(g, P1, TALISMAN_ANULAR, Zone.MANO)
        _oros(g, P0, 2)
        _oros(g, P1, 2)

        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(amor.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([obj.uid]))
        if g.elecciones and g.elecciones[0].jugador == P0:
            g.aplicar(Action.no_responder())
        resps_p1 = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador.uid]
        self.assertTrue(resps_p1)
        g.aplicar(resps_p1[0])
        _cerrar_ventanas(g)
        self.assertIs(amor.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)

        # 2) Modo respuesta prevenir_y_barajar: previene salida Y baraja carta coste <= 2
        g2 = partida_onyria(seed=33542)
        _vigilia(g2, P1)
        victima = _colocar_aliado_listo(g2, P0, ALIADO_C1)
        barajable = _colocar_aliado_listo(g2, P1, ALIADO_C2)
        _neutralizar(g2, victima)
        _neutralizar(g2, barajable)
        amor2 = colocar_onyria(g2, P0, 3354, Zone.MANO)
        dest = colocar_onyria(g2, P1, TALISMAN_DESTRUIR, Zone.MANO)
        _oros(g2, P0, 2)
        _oros(g2, P1, 3)

        g2.aplicar(Action.jugar(dest.uid))
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([victima.uid]))
        if g2.elecciones and g2.elecciones[0].jugador == P1:
            g2.aplicar(Action.no_responder())
        resps_amor = [a for a in g2.acciones_legales()
                      if a.tipo is ActionType.JUGAR_CARTA and a.uid == amor2.uid]
        self.assertTrue(resps_amor)
        g2.aplicar(resps_amor[0])
        # Elegimos el modo combinado prevenir_y_barajar
        self.assertTrue(g2.elecciones and g2.elecciones[0].tipo.name == "OPCION")
        op_comb = next(op for op in g2.elecciones[0].opciones
                       if "prevenir_y_barajar" in str(op))
        g2.aplicar(Action.elegir_opcion(op_comb))
        while g2.elecciones:
            p = g2.elecciones[0]
            if p.tipo.name == "CARTAS":
                if barajable.uid in p.candidatos:
                    g2.aplicar(Action.elegir_cartas([barajable.uid]))
                else:
                    g2.aplicar(Action.elegir_cartas([p.candidatos[0]]))
            elif p.tipo.name == "RESPUESTA":
                g2.aplicar(Action.no_responder())
            else:
                break
        self.assertTrue(victima.zona.en_juego, "Debe prevenir la salida de la víctima")
        self.assertIs(barajable.zona, Zone.CASTILLO, "Debe barajar la carta de coste <= 2")

    def test_c3354_desterrar_mano_previene_ganar_control_dueno(self):
        g = partida_onyria(seed=33543)
        _vigilia(g, P1)
        amor = colocar_onyria(g, P0, 3354, Zone.MANO)
        # Carta de la que P0 es dueño
        propia = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, propia)
        # Registramos una activada rival sintética que gana control de `propia`
        ladron = _colocar_aliado_listo(g, P1, ALIADO_C2)
        g.habilidades[ladron.def_id] = {
            "activadas": [{
                "clave": "test:roba_control",
                "objetivos_declaracion": [{
                    "clave": "obj", "clase": "carta",
                    "zonas": ["en_juego"], "de": "rival",
                    "filtro": "aliado", "n": 1, "minimo": 1,
                }],
                "programa": [{
                    "v": "ganar_control",
                    "params": {"carta": {"ref": "obj"}},
                }],
            }]
        }
        acts = activaciones_onyria(g, ladron, P1)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([propia.uid]))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())

        resps_amor = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == amor.uid]
        self.assertTrue(resps_amor, "Amor de Dulcinea desde Mano debe prevenir ganar_control de carta propia")
        g.aplicar(resps_amor[0])
        _cerrar_ventanas(g)
        self.assertIs(amor.zona, Zone.DESTIERRO)
        self.assertEqual(propia.controller, P0)

    # ------------------------------------------------------------------
    # #3367 Visión Heroica
    # ------------------------------------------------------------------
    def test_c3367_unica_y_modos_barajar_o_anular_talisman(self):
        d = def_de_onyria(3367)
        self.assertIn("Única", d.palabras_clave)

        # Modo ordinario: Barajar carta coste <= 3
        g = partida_onyria(seed=33671)
        _vigilia(g, P0)
        vision = colocar_onyria(g, P0, 3367, Zone.MANO)
        obj_c3 = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, obj_c3)
        _oros(g, P0, 2)
        g.aplicar(Action.jugar(vision.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([obj_c3.uid]))
        _cerrar_ventanas(g)
        self.assertIs(obj_c3.zona, Zone.CASTILLO)

        # Modo respuesta: Anular Talismán oponente
        g2 = partida_onyria(seed=33672)
        _vigilia(g2, P1)
        vision2 = colocar_onyria(g2, P0, 3367, Zone.MANO)
        tal_rival = colocar_onyria(g2, P1, TALISMAN_C3, Zone.MANO)
        g2.habilidades[tal_rival.def_id] = {
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "generar_oro", "params": {"n": 1}}],
            }
        }
        _oros(g2, P0, 2)
        _oros(g2, P1, 4)

        g2.aplicar(Action.jugar(tal_rival.uid))
        if g2.elecciones and g2.elecciones[0].jugador == P1:
            g2.aplicar(Action.no_responder())
        resps = [a for a in g2.acciones_legales()
                 if a.tipo is ActionType.JUGAR_CARTA and a.uid == vision2.uid]
        self.assertTrue(resps)
        g2.aplicar(resps[0])
        _cerrar_ventanas(g2)
        self.assertIs(tal_rival.zona, Zone.CEMENTERIO)

    def test_c3367_activada_cementerio_sube_y_roba(self):
        g = partida_onyria(seed=33673)
        _vigilia(g, P0)
        vision = colocar_onyria(g, P0, 3367, Zone.CEMENTERIO)
        _oros(g, P0, 2)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].mano)

        _activar(g, P0, vision, "activada:vision_heroica_cementerio_sube_roba")
        _cerrar_ventanas(g)
        self.assertIs(vision.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)  # +1 vision +1 robada
        # Sin límite 1/turno impreso: si vuelve al Cementerio en el mismo turno, puede activarse de nuevo
        g.state.mover(vision, Zone.CEMENTERIO, razon="test")
        _activar(g, P0, vision, "activada:vision_heroica_cementerio_sube_roba")
        _cerrar_ventanas(g)
        self.assertIs(vision.zona, Zone.MANO)

    # ------------------------------------------------------------------
    # #3372 Gersemi
    # ------------------------------------------------------------------
    def test_c3372_indestructible(self):
        g = partida_onyria(seed=33721)
        _vigilia(g, P0)
        gersemi = _colocar_aliado_listo(g, P0, 3372)
        self.assertTrue(g.es_indestructible(gersemi))

    def test_c3372_etb_roba_una(self):
        g = partida_onyria(seed=33722)
        _vigilia(g, P0)
        gersemi = colocar_onyria(g, P0, 3372, Zone.MANO)
        _oros(g, P0, 4)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(gersemi.uid))
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)  # -1 gersemi +1 robada

    def test_c3372_desterrar_anula_o_baraja_oponente_coste_1(self):
        # 1) Barajar carta oponente coste <= 1
        g = partida_onyria(seed=33723)
        _vigilia(g, P0)
        gersemi = _colocar_aliado_listo(g, P0, 3372)
        obj_c1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        obj_c2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, obj_c1)
        _neutralizar(g, obj_c2)
        _activar(g, P0, gersemi, "activada:gersemi_baraja_oponente_coste_1")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertIn(obj_c1.uid, g.elecciones[0].candidatos)
            self.assertNotIn(obj_c2.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([obj_c1.uid]))
        _cerrar_ventanas(g)
        self.assertIs(gersemi.zona, Zone.DESTIERRO)
        self.assertIs(obj_c1.zona, Zone.CASTILLO)

        # 2) Anular carta oponente coste <= 1
        g2 = partida_onyria(seed=33724)
        _vigilia(g2, P1)
        gersemi2 = _colocar_aliado_listo(g2, P0, 3372)
        carta_c1 = colocar_onyria(g2, P1, ALIADO_C1, Zone.MANO)
        _neutralizar(g2, carta_c1)
        _oros(g2, P1, 2)
        g2.aplicar(Action.jugar(carta_c1.uid))
        if g2.elecciones and g2.elecciones[0].jugador == P1:
            g2.aplicar(Action.no_responder())
        resps = [a for a in g2.acciones_legales()
                 if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == gersemi2.uid]
        self.assertTrue(resps)
        g2.aplicar(resps[0])
        _cerrar_ventanas(g2)
        self.assertIs(gersemi2.zona, Zone.DESTIERRO)
        self.assertIs(carta_c1.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # #3377 General Washington (C3)
    # ------------------------------------------------------------------
    def test_c3377_juega_aliado_o_arma_descuento_b2(self):
        # 1) Desde Mano: Aliado coste 1 se juega por 0 Oros (descuento B2), y excluye otro General Washington
        g = partida_onyria(seed=33771)
        _vigilia(g, P0)
        wash = _colocar_aliado_listo(g, P0, 3377)
        self.assertTrue(g.es_indestructible(wash))
        wash_mano = colocar_onyria(g, P0, 3377, Zone.MANO)
        aliado_c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, aliado_c1)
        # 0 Oros en Reserva: aliado_c1 (coste 1) cuesta 0 con oros_menos=1
        _activar(g, P0, wash, "activada:general_washington_juega_aliado_o_arma",
                 opcion="desde_mano")
        _cerrar_ventanas(g)
        self.assertTrue(aliado_c1.zona.en_juego, "Debe poder jugar Aliado coste 1 por 0 Oros")
        self.assertIs(wash_mano.zona, Zone.MANO, "No debe poder jugar otro General Washington")

        # 1/turno compartida: ya no se ofrece desde_cementerio en el mismo turno
        aliado_cem = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        _neutralizar(g, aliado_cem)
        acts_mismo = [a for a in activaciones_onyria(g, wash, P0)
                      if _clave_de(g, wash, a) == "activada:general_washington_juega_aliado_o_arma"]
        self.assertFalse(acts_mismo)

        # 2) Desde Cementerio en turno nuevo: Aliado coste 2 se juega pagando 1 Oro,
        #    PERO su coste B1 sigue siendo 2 (no anulable por Gersemi coste <= 1)
        _vigilia(g, P0, turno=4)
        wash_cem = colocar_onyria(g, P0, 3377, Zone.CEMENTERIO)
        aliado_c2_cem = colocar_onyria(g, P0, ALIADO_C2, Zone.CEMENTERIO)
        _neutralizar(g, aliado_c2_cem)
        gersemi_rival = _colocar_aliado_listo(g, P1, 3372)
        _oros(g, P0, 1)

        _activar(g, P0, wash, "activada:general_washington_juega_aliado_o_arma",
                 opcion="desde_cementerio")
        # En la selección de objetivo de Cementerio, wash_cem NO debe aparecer
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertNotIn(wash_cem.uid, g.elecciones[0].candidatos)
            self.assertIn(aliado_c2_cem.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([aliado_c2_cem.uid]))
        # Pasamos ventana de la activada; luego se abre ventana de la jugada de aliado_c2_cem
        while g.elecciones:
            p = g.elecciones[0]
            if p.tipo.name == "RESPUESTA":
                if p.jugador == P1:
                    # Gersemi rival (anula coste <= 1) NO debe poder anular aliado_c2_cem (coste B1 = 2)
                    resps_g = [a for a in g.acciones_legales()
                               if a.tipo is ActionType.ACTIVAR_HABILIDAD
                               and a.uid == gersemi_rival.uid]
                    self.assertFalse(
                        resps_g,
                        "El descuento B2 (oros_menos=1) NO altera el coste B1 (2) para efectos de anulación",
                    )
                g.aplicar(Action.no_responder())
            else:
                break
        self.assertTrue(aliado_c2_cem.zona.en_juego)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c3377_baraja_mano_anula_coste_2(self):
        g = partida_onyria(seed=33772)
        _vigilia(g, P1)
        wash = _colocar_aliado_listo(g, P0, 3377)
        carta_mano = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, carta_mano)
        rival_c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.MANO)
        _neutralizar(g, rival_c2)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(rival_c2.uid))
        if g.elecciones and g.elecciones[0].jugador == P1:
            g.aplicar(Action.no_responder())
        resps = [a for a in g.acciones_legales()
                 if a.tipo is ActionType.ACTIVAR_HABILIDAD
                 and a.uid == wash.uid
                 and _clave_de(g, wash, a) == "activada:general_washington_baraja_anula"]
        self.assertTrue(resps)
        g.aplicar(resps[0])
        _cerrar_ventanas(g)
        self.assertIs(carta_mano.zona, Zone.CASTILLO)
        self.assertIs(rival_c2.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
