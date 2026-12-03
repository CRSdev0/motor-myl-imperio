"""F3 etapa 8B: ventana de evento para `prevenir` (ECL-009 D8/D9.4, CP-079/CP-080).

Criterio: ECL-009 D8 (ventana de evento adoptada en `F3_adopciones.md`, punto 1)
y ECL-016 (el daño de combate se aplica completo en C4.c; sus disparadas se
declaran en C4.d). Fixtures inyectados en `game.habilidades` sobre definiciones
reales (#041 Visión de Enoc como respuesta de prevención).

Contrato probado:
  - El daño de combate no tiene marco ni Paso D: la ventana de evento se abre
    entre C4.b y C4.c, empieza el defensor y funciona como un Paso D
    (`MarcoEvento`). Si nadie tiene respuesta aplicable no se abre, sin cambio
    de log, RNG ni numeración de marcos (modo `siempre` incluido).
  - `dano_combate`: prevenir el daño de un Aliado le quita su aportación al
    daño total; no impide su destrucción por comparación de Fuerzas (D9.4).
  - `salir_del_juego`: la destrucción de combate de un Aliado prevenido no
    ocurre (#268); también frente a efectos con marco.
  - Eventos sin objeto carta dentro de un marco (D8.1): `oro_puesto_en_juego`
    (#131), `mirar_mano` y `buscar` (#276/#291). Se omite el paso afectado y el
    resto del efecto se resuelve (CP-080).
  - Las consultas son puras.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, ActionType, CardType, Zone  # noqa: E402
from myl.engine.marcos import MarcoEvento  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import DB, oros, poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    aliado_etb, declaracion_etb, jugar_aliado,
)
from tests.test_prevenir import (  # noqa: E402
    ENOC, VOCES, destruidor, eventos, foto, jugar_y_responder, pasar_ventanas,
    preparar, preventor, ranura_prev, ventana,
)

P0, P1 = 0, 1


def cp(game, numero):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == numero]


def fuerza(game, carta, valor):
    """Fija la Fuerza efectiva de ``carta`` (modificador de Fuerza)."""
    carta.fuerza_mod = valor - game.db.get(carta.def_id).fuerza
    return carta


def atacante(game, valor, dueno=P0, coste=1):
    a = O.aliado(game, dueno, coste, Zone.LINEA_DEFENSA)
    a.turno_entrada_juego = 0
    return fuerza(game, a, valor)


def jinete(game, dueno, zona=Zone.LINEA_DEFENSA):
    d = next(d for d in DB.all() if d.nombre == "Jinete de la Guerra")
    return poner(game, d, dueno, zona)


def castillo(game, j=P1):
    return len(game.state.jugadores[j].castillo)


def combate(game, atacantes, bloqueos=()):
    """Declara el ataque, los bloqueos y pasa la Guerra hasta C4 (ASIGNACION)."""
    st = game.state
    st.tp = TP.DECLARAR_ATAQUE
    game.aplicar(Action.atacar([a.uid for a in atacantes]))
    game.auto_avanzar()
    pares = tuple(sorted(bloqueos))
    elegida = next(a for a in game.acciones_legales(P1)
                   if a.tipo is ActionType.DECLARAR_BLOQUEO
                   and tuple(sorted(a.pares)) == pares)
    game.aplicar(elegida)
    game.auto_avanzar()
    for _ in range(4):
        if st.tp is not TP.GUERRA_TALISMANES:
            break
        game.aplicar(Action.pasar())
        game.auto_avanzar()


def prevenir_dano(game, dueno, *, evento="dano_combate", **ranura):
    base = {"de": "cualquiera", "origen": "cualquiera", "evento": evento}
    base.update(ranura)
    return preventor(game, dueno, ranura=ranura_prev(**base),
                     respuesta={"categoria": "prevenir", "evento": evento})


def usar(game, carta, *elegidas):
    game.aplicar(Action.jugar(carta.uid))
    if game.elecciones and game.elecciones[0].tipo.value == "cartas":
        game.aplicar(Action.elegir_cartas(list(u.uid for u in elegidas)))


def partida(seed, modo="solo_si_hay_respuesta"):
    game = preparar(seed, P0)
    game.modo_ventana_respuesta = modo
    game.state.primer_turno = False
    return game


class VentanaDeDano(unittest.TestCase):
    def test_sin_respuesta_no_hay_ventana_ni_cambia_la_numeracion(self):
        """Nadie puede prevenir: el combate sigue como antes de la etapa 8B
        (modo `solo_si_hay_respuesta`; en `siempre` ver ECL-024)."""
        game = partida(98201, "solo_si_hay_respuesta")
        a = atacante(game, 3)
        semilla = game._marco_seq
        combate(game, [a])
        self.assertIsNone(ventana(game))
        self.assertEqual(game._marco_seq, semilla)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(castillo(game), 12 - 3)
        self.assertEqual(len(eventos(game, "plan_dano")), 1)
        self.assertEqual(eventos(game, "accion_prevenida"), [])

    def test_modo_siempre_abre_la_ventana_de_dano_aunque_nadie_pueda_responder(self):
        """ECL-024 (director): en el modo `siempre` la ventana de daño de
        combate se abre siempre, para no revelar si alguien tiene respuesta."""
        game = partida(98221, "siempre")
        a = atacante(game, 3)
        combate(game, [a])
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(v.jugador, P1)                     # empieza el defensor
        self.assertIsInstance(game._marco_por_id(v.marco), MarcoEvento)
        self.assertEqual(castillo(game), 12)                # aún sin daño
        self.assertEqual(pasar_ventanas(game), 2)           # defensor y atacante
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12 - 3)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(eventos(game, "accion_prevenida"), [])

    def test_modo_solo_si_hay_respuesta_no_cambia_en_la_ventana_de_dano(self):
        game = partida(98222, "solo_si_hay_respuesta")
        a = atacante(game, 3)
        combate(game, [a])
        self.assertIsNone(ventana(game))

    def test_la_ventana_se_abre_antes_de_aplicar_el_dano_y_empieza_el_defensor(self):
        game = partida(98202)
        a = atacante(game, 3)
        prevenir_dano(game, P1)
        combate(game, [a])
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(v.jugador, P1)                       # defensor primero
        self.assertIs(game.state.tp, TP.ASIGNACION_DANO)
        self.assertEqual(castillo(game), 12)                  # aún sin daño
        marco = game._marco_por_id(v.marco)
        self.assertIsInstance(marco, MarcoEvento)
        self.assertEqual(marco.evento, "dano_combate")
        self.assertEqual(marco.controlador, P0)

    def test_sin_prevenir_el_dano_se_aplica_al_cerrar_la_ventana(self):
        game = partida(98203)
        a = atacante(game, 3)
        prevenir_dano(game, P1)
        combate(game, [a])
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12 - 3)
        self.assertEqual(len(eventos(game, "plan_dano")), 1)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(eventos(game, "accion_prevenida"), [])

    def test_prevenir_el_dano_de_un_atacante_sin_bloqueo(self):
        game = partida(98204)
        a = atacante(game, 3)
        p = prevenir_dano(game, P1)
        combate(game, [a])
        usar(game, p)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12)
        self.assertIs(a.zona, Zone.LINEA_ATAQUE)
        prev = eventos(game, "accion_prevenida")
        self.assertEqual([e.datos["objeto"] for e in prev], [a.uid])
        self.assertEqual(prev[0].datos["evento"], "dano_combate")
        self.assertEqual(len(cp(game, "CP-079")), 1)
        self.assertEqual(eventos(game, "jugada_anulada"), [])

    def test_prevenir_solo_a_un_aliado_de_dos(self):
        game = partida(98205)
        a, b = atacante(game, 3), atacante(game, 2)
        p = prevenir_dano(game, P1)
        combate(game, [a, b])
        usar(game, p, a)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12 - 2)            # solo el daño de b
        self.assertEqual([e.datos["objeto"]
                          for e in eventos(game, "accion_prevenida")], [a.uid])

    def test_hasta_dos_aliados(self):
        game = partida(98206)
        a, b = atacante(game, 3), atacante(game, 2)
        p = prevenir_dano(game, P1, n=2)
        combate(game, [a, b])
        usar(game, p, a, b)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 2)
        self.assertEqual(len(cp(game, "CP-079")), 2)         # un aviso por objeto

    def test_con_bloqueo_prevenir_el_dano_no_impide_la_destruccion(self):
        """ECL-009 D9.4: solo se elimina la aportación al daño total."""
        game = partida(98207)
        a = atacante(game, 3)
        b = fuerza(game, O.aliado(game, P1, 1), 1)
        p = prevenir_dano(game, P1)
        combate(game, [a], [(b.uid, a.uid)])
        usar(game, p)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertIs(b.zona, Zone.CEMENTERIO)               # 3 > 1: destruido
        self.assertEqual(castillo(game), 12)                 # diferencia 2, prevenida

    def test_un_atacante_bloqueado_sin_diferencia_no_tiene_dano_que_prevenir(self):
        game = partida(98208)
        a = atacante(game, 2)
        b = fuerza(game, O.aliado(game, P1, 1), 2)
        prevenir_dano(game, P1)
        combate(game, [a], [(b.uid, a.uid)])
        self.assertIsNone(ventana(game))                    # nada que prevenir
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_un_atacante_con_fuerza_cero_no_abre_ventana(self):
        game = partida(98209)
        a = atacante(game, 0)
        prevenir_dano(game, P1)
        combate(game, [a])
        self.assertIsNone(ventana(game))

    def test_orden_defensor_y_luego_atacante(self):
        game = partida(98210)
        a = atacante(game, 3)
        prevenir_dano(game, P1)
        mio = preventor(game, P0, d=VOCES, ranura=ranura_prev(
            de="cualquiera", origen="cualquiera", evento="dano_combate"),
            respuesta={"categoria": "prevenir", "evento": "dano_combate"})
        combate(game, [a])
        self.assertEqual(ventana(game).jugador, P1)
        game.aplicar(Action.no_responder())
        self.assertEqual(ventana(game).jugador, P0)
        self.assertIn(Action.jugar(mio.uid), game.acciones_legales(P0))
        game.aplicar(Action.no_responder())
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12 - 3)

    def test_el_atacante_tambien_puede_prevenir_el_dano_de_sus_aliados(self):
        """«Prevenir el daño de hasta dos Aliados» no distingue controlador."""
        game = partida(98211)
        a = atacante(game, 3)
        mio = preventor(game, P0, d=VOCES, ranura=ranura_prev(
            de="cualquiera", origen="cualquiera", evento="dano_combate"),
            respuesta={"categoria": "prevenir", "evento": "dano_combate"})
        combate(game, [a])
        self.assertEqual(ventana(game).jugador, P0)          # P1 no tiene nada
        game.aplicar(Action.jugar(mio.uid))
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12)

    def test_una_respuesta_de_efecto_de_carta_no_aplica_al_dano(self):
        """`afectar_carta` no es el evento «daño de combate»."""
        game = partida(98212)
        a = atacante(game, 3)
        preventor(game, P1)                                    # afectar_carta
        combate(game, [a])
        self.assertIsNone(ventana(game))

    def test_disparadas_del_combate_siguen_en_c4d(self):
        """ECL-016: con la ventana abierta, el daño sigue siendo un solo bloque
        en C4.c y las disparadas se declaran en C4.d (REACT_DANO)."""
        game = partida(98213)
        a = atacante(game, 3)
        b = fuerza(game, O.aliado(game, P1, 1), 1)
        prevenir_dano(game, P1)
        combate(game, [a], [(b.uid, a.uid)])
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertEqual(castillo(game), 12 - 2)
        self.assertEqual(len(eventos(game, "plan_dano")), 1)

    def test_la_salida_de_un_destruido_se_declara_en_c4d_tras_la_ventana(self):
        from tests.test_paso_d_disparadas import correr
        from tests.test_salida_apnap import aliado_en_juego, robos, salida

        game = partida(98217)
        a = atacante(game, 3)
        b = fuerza(game, aliado_en_juego(game, P1, salida("fix:s")), 1)
        prevenir_dano(game, P1)
        combate(game, [a], [(b.uid, a.uid)])
        self.assertEqual(robos(game), 0)                    # nada antes de C4.c
        self.assertEqual(ventana(game).jugador, P1)
        game.aplicar(Action.no_responder())                 # el atacante no tiene
        self.assertIs(b.zona, Zone.CEMENTERIO)               # C4.c aplicado
        correr(game)
        self.assertEqual(robos(game), 1)                    # C4.d: su salida

    def test_consultas_puras_durante_la_ventana(self):
        game = partida(98214)
        a = atacante(game, 3)
        p = prevenir_dano(game, P1)
        combate(game, [a])
        marco = game._marco_por_id(ventana(game).marco)
        antes = foto(game)
        self.assertIn(Action.jugar(p.uid), game.acciones_legales(P1))
        game.respuestas_legales(P1, marco)
        game.acciones_previstas(marco)
        game.puede_prevenir_marco(marco)
        self.assertEqual(foto(game), antes)

    def test_la_prevencion_no_se_arrastra_al_combate_siguiente(self):
        game = partida(98215)
        a = atacante(game, 3)
        p = prevenir_dano(game, P1)
        combate(game, [a])
        usar(game, p)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertEqual(castillo(game), 12)
        self.assertEqual(game.en_curso, [])
        self.assertTrue(all(not getattr(m, "prevenciones", ())
                            for m in game.en_curso))

    def test_ganador_por_dano_sin_ventana_no_deja_marcos(self):
        game = partida(98216)
        a = atacante(game, 3)
        game.state.jugadores[P1].castillo.clear()
        combate(game, [a])
        self.assertEqual(game.en_curso, [])


class SalirDelJuegoEnCombate(unittest.TestCase):
    def _escena(self, seed):
        game = partida(seed)
        a = atacante(game, 3)
        j = fuerza(game, jinete(game, P1), 1)
        p = prevenir_dano(game, P1, evento="salir_del_juego", de="cualquiera",
                          filtro="jinete")
        return game, a, j, p

    def test_sin_prevencion_el_jinete_bloqueador_es_destruido(self):
        game, a, j, p = self._escena(98301)
        combate(game, [a], [(j.uid, a.uid)])
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertIs(j.zona, Zone.CEMENTERIO)

    def test_prevenir_que_un_jinete_salga_del_juego_en_combate(self):
        game, a, j, p = self._escena(98302)
        combate(game, [a], [(j.uid, a.uid)])
        self.assertEqual(ventana(game).jugador, P1)
        usar(game, p)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)           # sigue en juego
        self.assertEqual(castillo(game), 12 - 2)            # el daño sí ocurre
        prev = eventos(game, "accion_prevenida")
        self.assertEqual([e.datos["objeto"] for e in prev], [j.uid])
        self.assertEqual(prev[0].datos["evento"], "salir_del_juego")
        self.assertEqual(len(cp(game, "CP-079")), 1)

    def test_no_se_ofrece_si_el_destruido_no_es_jinete(self):
        game = partida(98303)
        a = atacante(game, 3)
        b = fuerza(game, O.aliado(game, P1, 1), 1)
        prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        combate(game, [a], [(b.uid, a.uid)])
        self.assertIsNone(ventana(game))

    def test_un_jinete_indestructible_no_es_candidato(self):
        """No saldría del juego por destrucción: no hay acción que prevenir."""
        game = partida(98304)
        a = atacante(game, 3)
        d = next(d for d in DB.all() if d.nombre == "Jinete del Hambre")
        j = fuerza(game, poner(game, d, P1, Zone.LINEA_DEFENSA), 1)
        prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        combate(game, [a], [(j.uid, a.uid)])
        self.assertIsNone(ventana(game))
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)

    def test_salir_del_juego_tambien_frente_a_un_efecto_con_marco(self):
        game = partida(98305)
        j = jinete(game, P1)
        x = destruidor(game, P0, ranuras=[O.ranura(filtro="jinete")])
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.elegir_cartas([j.uid])) if (
            game.elecciones and game.elecciones[0].tipo.value == "cartas") else None
        game.aplicar(Action.jugar(p.uid))
        pasar_ventanas(game)
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(eventos(game, "accion_prevenida")[0].datos["evento"],
                         "salir_del_juego")

    def test_salir_del_juego_no_cubre_un_efecto_que_no_lo_saca(self):
        """Perder la habilidad no saca a la carta del juego."""
        game = partida(98306)
        j = jinete(game, P1)
        x = destruidor(game, P0, programa=[O.paso("perder_habilidad")],
                       ranuras=[O.ranura(filtro="jinete")])
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        game.aplicar(Action.jugar(x.uid))
        if game.elecciones and game.elecciones[0].tipo.value == "cartas":
            game.aplicar(Action.elegir_cartas([j.uid]))
        self.assertNotIn(Action.jugar(p.uid), game.acciones_legales(P1))

    def test_salir_del_juego_cubre_destruir_desterrar_y_barajar(self):
        for verbo, zona in (("destruir", Zone.CEMENTERIO),
                            ("desterrar", Zone.DESTIERRO),
                            ("barajar", Zone.CASTILLO)):
            with self.subTest(verbo=verbo):
                game = partida(98307)
                j = jinete(game, P1)
                x = destruidor(game, P0, programa=[O.paso(verbo)],
                               ranuras=[O.ranura(filtro="jinete")])
                jugar_y_responder(game, x, None)
                self.assertIs(j.zona, zona)
                game = partida(98307)
                j = jinete(game, P1)
                x = destruidor(game, P0, programa=[O.paso(verbo)],
                               ranuras=[O.ranura(filtro="jinete")])
                p = prevenir_dano(game, P1, evento="salir_del_juego",
                                  filtro="jinete")
                game.aplicar(Action.jugar(x.uid))
                if game.elecciones and game.elecciones[0].tipo.value == "cartas":
                    game.aplicar(Action.elegir_cartas([j.uid]))
                game.aplicar(Action.jugar(p.uid))
                pasar_ventanas(game)
                self.assertIs(j.zona, Zone.LINEA_DEFENSA)

    def test_salir_del_juego_en_un_efecto_global_solo_salva_al_prevenido(self):
        from tests.test_paso_d_disparadas import (
            aliado_etb, declaracion_etb, jugar_aliado, marco_de_habilidad,
        )
        game = partida(98308)
        j1 = jinete(game, P1)
        j2 = jinete(game, P1)
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        decl = declaracion_etb([{"op": "destruir_en",
                                 "params": {"a": "rival", "filtro": "jinete"}}],
                               "fix:etb_global_jinetes")
        fuente = aliado_etb(game, P0, decl)
        jugar_aliado(game, fuente)
        previstas = game.acciones_previstas(marco_de_habilidad(game))
        self.assertEqual(
            sorted(q["evento"] for q in previstas),
            ["afectar_carta", "salir_del_juego"])
        game.aplicar(Action.jugar(p.uid))
        game.aplicar(Action.elegir_cartas([j1.uid]))
        pasar_ventanas(game)
        self.assertIs(j1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(j2.zona, Zone.CEMENTERIO)


    def test_bloqueador_protegido_el_atacante_hace_el_dano_completo(self):
        """ECL-024 (revisión de CP-079): prevenir que el bloqueador salga del
        juego no quita el daño de C4.1 (la diferencia de Fuerzas va al
        Castillo oponente, 05_fases.md:103-106)."""
        game = partida(98309)
        a = atacante(game, 4)
        j = fuerza(game, jinete(game, P1), 2)
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        combate(game, [a], [(j.uid, a.uid)])
        usar(game, p)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)            # sigue en juego
        self.assertEqual(castillo(game), 12 - 2)             # 4 - 2 de daño
        self.assertIs(a.zona, Zone.LINEA_ATAQUE)             # el atacante gana

    def test_fuerzas_iguales_prevenir_uno_no_salva_al_otro(self):
        game = partida(98310)
        a = atacante(game, 2)
        j = fuerza(game, jinete(game, P1), 2)
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        combate(game, [a], [(j.uid, a.uid)])
        usar(game, p)
        pasar_ventanas(game)
        game.auto_avanzar()
        self.assertIs(j.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(castillo(game), 12)

    def test_salir_del_juego_cubre_subir_a_la_mano(self):
        """ECL-024 (revisión de CP-079): subir a la Mano también es salir del
        juego (08_glosario.md:494)."""
        game = partida(98311)
        j = jinete(game, P1)
        x = efecto_con(game, P0, [
            {"v": "subir", "params": {"uids": [j.uid]}}])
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

    def test_sin_prevencion_el_jinete_sube_a_la_mano(self):
        game = partida(98312)
        j = jinete(game, P1)
        x = efecto_con(game, P0, [
            {"v": "subir", "params": {"uids": [j.uid]}}])
        jugar_y_responder(game, x, None)
        self.assertIs(j.zona, Zone.MANO)

    def test_salir_del_juego_no_se_ofrece_contra_subir_a_quien_no_es_jinete(self):
        game = partida(98313)
        a = O.aliado(game, P1, 1, Zone.LINEA_DEFENSA)
        x = efecto_con(game, P0, [
            {"v": "subir", "params": {"uids": [a.uid]}}])
        p = prevenir_dano(game, P1, evento="salir_del_juego", filtro="jinete")
        game.aplicar(Action.jugar(x.uid))
        self.assertNotIn(Action.jugar(p.uid), game.acciones_legales(P1))


# ----------------------------------------------------------------------
# Eventos sin objeto carta dentro de un marco (D8.1): Oro, mirar y buscar
# ----------------------------------------------------------------------
def efecto_con(game, dueno, pasos, *, ranuras=None, d=None):
    t = O.expulsar(game, dueno, programa=pasos,
                   ranuras=ranuras if ranuras is not None else [])
    return t


def prevenir_evento(game, dueno, evento, d=ENOC):
    t = poner(game, d, dueno, Zone.MANO)
    game.habilidades[d.id] = {
        "nombre": "Fixture prevención de evento",
        "resolucion_talisman": {
            "objetivos_declaracion": [],
            "programa": [{"v": "prevenir", "params": {"evento": evento}}],
            "respuesta": {"categoria": "prevenir", "evento": evento},
        },
        "completo": False, "completo_carta": False,
    }
    oros(game, dueno, int(d.coste_oro or 0))
    return t


ORO_A_PAGADO = {"v": "poner_en_oro_pagado",
                "params": {"n": 1, "desde": "mano", "carta": None}}


class EventosSinObjeto(unittest.TestCase):
    def _oro_en_mano(self, game, dueno):
        d = O.def_limpia(game, CardType.ORO)
        return poner(game, d, dueno, Zone.MANO)

    def _efecto_oro(self, game, dueno, oro):
        paso = {"v": "poner_en_oro_pagado",
                "params": {"carta": oro.uid, "desde": "mano"}}
        return efecto_con(game, dueno, [paso, {"v": "robar",
                                              "params": {"n": 1}}])

    def test_prevenir_que_un_oro_sea_puesto_en_juego_por_un_efecto_oponente(self):
        game = partida(98401)
        oro = self._oro_en_mano(game, P0)
        x = self._efecto_oro(game, P0, oro)
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        mano = len(game.state.jugadores[P0].mano)
        jugar_y_responder(game, x, p)
        self.assertIs(oro.zona, Zone.MANO)                  # el Oro no entró
        self.assertEqual(eventos(game, "accion_prevenida")[0].datos["evento"],
                         "oro_puesto_en_juego")
        self.assertEqual(len(cp(game, "CP-080")), 1)
        # El resto del efecto se resuelve: robó una carta.
        self.assertEqual(len(game.state.jugadores[P0].mano), mano)

    def test_sin_prevencion_el_oro_entra(self):
        game = partida(98402)
        oro = self._oro_en_mano(game, P0)
        x = self._efecto_oro(game, P0, oro)
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        jugar_y_responder(game, x, None)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_no_se_ofrece_si_el_efecto_no_pone_oro(self):
        game = partida(98403, "siempre")
        x = efecto_con(game, P0, [{"v": "robar", "params": {"n": 1}}])
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_no_se_ofrece_contra_un_efecto_propio(self):
        game = partida(98404)
        oro = self._oro_en_mano(game, P0)
        x = self._efecto_oro(game, P0, oro)
        p = prevenir_evento(game, P0, "oro_puesto_en_juego")
        game.aplicar(Action.jugar(x.uid))
        while ventana(game) is not None and ventana(game).jugador != P0:
            game.aplicar(Action.no_responder())
        if ventana(game) is not None:
            self.assertNotIn(Action.jugar(p.uid), game.acciones_legales(P0))

    def test_el_oro_de_turno_por_regla_no_abre_ventana(self):
        game = partida(98405)
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        oro = self._oro_en_mano(game, P0)
        game.state.tp = TP.PONER_ORO
        game.aplicar(Action.oro(oro.uid))
        self.assertIsNone(ventana(game))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_prevenir_mirar_la_mano(self):
        game = partida(98406)
        x = efecto_con(game, P0, [
            {"v": "mirar", "params": {"zona": "mano", "de": "rival",
                                      "todas": True}},
            {"v": "robar", "params": {"n": 1}}])
        p = prevenir_evento(game, P1, "mirar_mano")
        mano = len(game.state.jugadores[P0].mano)
        jugar_y_responder(game, x, p)
        self.assertEqual(eventos(game, "accion_prevenida")[0].datos["evento"],
                         "mirar_mano")
        self.assertEqual(len(game.state.jugadores[P0].mano), mano)
        self.assertEqual(len(cp(game, "CP-080")), 1)

    def test_mirar_la_mano_se_ofrece_pero_mirar_el_castillo_no(self):
        game = partida(98407, "siempre")
        x = efecto_con(game, P0, [{"v": "mirar", "params": {"zona": "castillo",
                                                          "de": "rival"}}])
        prevenir_evento(game, P1, "mirar_mano")
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_prevenir_buscar(self):
        game = partida(98408)
        x = efecto_con(game, P0, [
            {"v": "buscar", "params": {"n": 1, "destino": "mano",
                                       "castillo": "rival"}}])
        p = prevenir_evento(game, P1, "buscar")
        jugar_y_responder(game, x, p)
        self.assertEqual(eventos(game, "accion_prevenida")[0].datos["evento"],
                         "buscar")
        self.assertEqual(game.elecciones, [])

    def test_el_evento_no_cruza_a_otro_marco(self):
        game = partida(98409)
        oro = self._oro_en_mano(game, P0)
        x = self._efecto_oro(game, P0, oro)
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        jugar_y_responder(game, x, p)
        self.assertIs(oro.zona, Zone.MANO)
        oro2 = self._oro_en_mano(game, P0)
        y = self._efecto_oro(game, P0, oro2)
        jugar_y_responder(game, y, None)
        self.assertIs(oro2.zona, Zone.ORO_PAGADO)

    def test_consulta_pura(self):
        game = partida(98410)
        oro = self._oro_en_mano(game, P0)
        x = self._efecto_oro(game, P0, oro)
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        game.aplicar(Action.jugar(x.uid))
        antes = foto(game)
        game.acciones_legales(P1)
        game.acciones_legales(P1)
        self.assertEqual(foto(game), antes)


# ----------------------------------------------------------------------
# ECL-024: «un Oro», Lamec contra buscar, Colapso (todas las miradas y
# búsquedas del marco)
# ----------------------------------------------------------------------
def oro_limpio(game):
    return O.def_limpia(game, CardType.ORO)


def mirar_mano_rival():
    return {"v": "mirar", "params": {"zona": "mano", "de": "rival",
                                     "todas": True}}


def buscar_rival():
    return {"v": "buscar", "params": {"n": 1, "destino": "mano",
                                      "castillo": "rival"}}


class Ecl024Oro(unittest.TestCase):
    def _oros_en_mano(self, game, dueno, n):
        return [poner(game, oro_limpio(game), dueno, Zone.MANO)
                for _ in range(n)]

    def test_prevenir_un_oro_deja_entrar_a_los_demas_del_paso(self):
        game = partida(98430)
        o1, o2 = self._oros_en_mano(game, P0, 2)
        x = efecto_con(game, P0, [
            {"v": "poner_en_oro_pagado",
             "params": {"n": 2, "desde": "mano",
                        "seleccion": [o1.uid, o2.uid]}}])
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        jugar_y_responder(game, x, p)
        self.assertEqual(sorted(z.zona.value for z in (o1, o2)),
                         sorted([Zone.MANO.value, Zone.ORO_PAGADO.value]))
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        self.assertEqual(len(cp(game, "CP-080")), 1)

    def test_sin_prevencion_entran_los_dos_oros(self):
        game = partida(98431)
        o1, o2 = self._oros_en_mano(game, P0, 2)
        x = efecto_con(game, P0, [
            {"v": "poner_en_oro_pagado",
             "params": {"n": 2, "desde": "mano",
                        "seleccion": [o1.uid, o2.uid]}}])
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        jugar_y_responder(game, x, None)
        self.assertIs(o1.zona, Zone.ORO_PAGADO)
        self.assertIs(o2.zona, Zone.ORO_PAGADO)

    def test_la_prevencion_de_un_oro_se_gasta_con_el_primero(self):
        """Dos pasos con un Oro cada uno: solo el primero queda prevenido."""
        game = partida(98432)
        o1, o2 = self._oros_en_mano(game, P0, 2)
        x = efecto_con(game, P0, [
            {"v": "poner_en_oro_pagado",
             "params": {"carta": o1.uid, "desde": "mano"}},
            {"v": "poner_en_oro_pagado",
             "params": {"carta": o2.uid, "desde": "mano"}}])
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        jugar_y_responder(game, x, p)
        self.assertIs(o1.zona, Zone.MANO)
        self.assertIs(o2.zona, Zone.ORO_PAGADO)

    def _buscar_oro(self, game, extra=()):
        oro = poner(game, oro_limpio(game), P0, Zone.CASTILLO)
        x = efecto_con(game, P0, [
            {"v": "buscar",
             "params": {"n": 1, "origen": "castillo_propio",
                        "destino": "oro_pagado", "seleccion": [oro.uid]}},
            *extra])
        return x, oro

    def test_lamec_contra_buscar_un_oro_solo_impide_la_entrada(self):
        """ECL-024 (usuario): la búsqueda y el barajado ocurren y el Oro se
        queda donde estaba (no va a la Mano ni al Oro Pagado)."""
        game = partida(98433)
        x, oro = self._buscar_oro(game)
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        mano = len(game.state.jugadores[P0].mano)
        jugar_y_responder(game, x, p)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(game.state.jugadores[P0].mano), mano - 1)
        self.assertEqual([e.datos["evento"]
                          for e in eventos(game, "accion_prevenida")],
                         ["oro_puesto_en_juego"])
        self.assertEqual(len(cp(game, "CP-080")), 1)

    def test_buscar_un_oro_sin_prevencion_lo_pone_en_oro_pagado(self):
        game = partida(98434)
        x, oro = self._buscar_oro(game)
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        jugar_y_responder(game, x, None)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)

    def _etb(self, game, dueno, pasos):
        """Aliado cuyo ETB (disparada) ejecuta ``pasos``: los constructores
        (`luego`) solo existen en programas de habilidad, no en Talismanes."""
        a = aliado_etb(game, dueno, declaracion_etb(pasos, "fix:etb_ecl024"))
        jugar_aliado(game, a)
        return a

    def test_prevenir_parte_de_lo_previo_a_un_luego_pierde_lo_posterior(self):
        game = partida(98435)
        oro = poner(game, oro_limpio(game), P0, Zone.CASTILLO)
        p = prevenir_evento(game, P1, "oro_puesto_en_juego")
        self._etb(game, P0, [{
            "op": "luego", "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "castillo_propio", "destino": "oro_pagado",
            "seleccion": [oro.uid]}])
        game.aplicar(Action.jugar(p.uid))
        pasar_ventanas(game)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "luego_no_se_resuelve")), 1)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)

    def test_luego_sin_prevencion_resuelve_lo_posterior(self):
        game = partida(98436)
        oro = poner(game, oro_limpio(game), P0, Zone.CASTILLO)
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        self._etb(game, P0, [{
            "op": "luego", "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "castillo_propio", "destino": "oro_pagado",
            "seleccion": [oro.uid]}])
        pasar_ventanas(game)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "luego_primera_completa")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_nada_posterior_a_un_luego_se_ofrece(self):
        """DAR 08:347-348: lo posterior a «Luego» no se prevé."""
        game = partida(98437, "siempre")
        o1 = self._oros_en_mano(game, P0, 1)[0]
        prevenir_evento(game, P1, "oro_puesto_en_juego")
        self._etb(game, P0, [{
            "op": "luego", "verbos_1": ["robar"],
            "verbos_2": ["poner_en_oro_pagado"], "n": 1, "carta": o1.uid,
            "desde": "mano"}])
        self.assertIsNotNone(ventana(game))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])


class Ecl024Colapso(unittest.TestCase):
    EV = "mirar_mano_o_buscar"

    def test_previene_todas_las_miradas_y_busquedas_del_marco(self):
        game = partida(98440)
        x = efecto_con(game, P0, [
            mirar_mano_rival(), buscar_rival(), buscar_rival(),
            mirar_mano_rival(), {"v": "robar", "params": {"n": 1}}])
        p = prevenir_evento(game, P1, self.EV)
        mano = len(game.state.jugadores[P0].mano)
        jugar_y_responder(game, x, p)
        prev = eventos(game, "accion_prevenida")
        self.assertEqual(len(prev), 4)                       # las 4 acciones
        self.assertEqual(game.elecciones, [])                # ni elección
        self.assertEqual(eventos(game, "barajar_castillo"), [])  # sin barajar
        # El resto del efecto se resuelve: robó una carta (la jugada gastó otra).
        self.assertEqual(len(game.state.jugadores[P0].mano), mano)
        self.assertEqual(len(cp(game, "CP-080")), 4)

    def test_sin_prevencion_la_busqueda_se_realiza(self):
        game = partida(98441)
        x = efecto_con(game, P0, [buscar_rival()])
        prevenir_evento(game, P1, self.EV)
        game.aplicar(Action.jugar(x.uid))
        pasar_ventanas(game)
        # Sin respuesta: la búsqueda se realiza y abre su elección privada.
        self.assertTrue(game.elecciones)

    def test_se_ofrece_con_solo_mirar_o_solo_buscar(self):
        for paso in (mirar_mano_rival(), buscar_rival()):
            game = partida(98442, "siempre")
            x = efecto_con(game, P0, [paso])
            p = prevenir_evento(game, P1, self.EV)
            game.aplicar(Action.jugar(x.uid))
            self.assertIn(Action.jugar(p.uid), game.acciones_legales(P1))

    def test_no_se_ofrece_si_el_efecto_ni_mira_la_mano_ni_busca(self):
        game = partida(98443, "siempre")
        x = efecto_con(game, P0, [
            {"v": "mirar", "params": {"zona": "castillo", "de": "rival"}}])
        prevenir_evento(game, P1, self.EV)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_mostrar_la_mano_no_es_mirarla(self):
        """08_glosario.md:351-353, 362: que el oponente muestre su Mano no es
        mirar; el evento no existe y no se ofrece."""
        from myl.engine.game import Game
        self.assertEqual(
            Game._eventos_de_paso("mostrar", {"zona": "mano", "de": "rival"}),
            ())

    def test_no_se_ofrece_contra_un_efecto_propio(self):
        game = partida(98444, "siempre")
        x = efecto_con(game, P0, [mirar_mano_rival()])
        p = prevenir_evento(game, P0, self.EV)
        game.aplicar(Action.jugar(x.uid))
        while ventana(game) is not None and ventana(game).jugador != P0:
            game.aplicar(Action.no_responder())
        if ventana(game) is not None:
            self.assertNotIn(Action.jugar(p.uid), game.acciones_legales(P0))

    def test_no_se_ofrece_contra_un_efecto_que_no_puede_ser_prevenido(self):
        """ECL-009 D10 (#278/#295): regresión, no se ofrece por ninguna vía."""
        game = partida(98445, "siempre")
        x = efecto_con(game, P0, [mirar_mano_rival()])
        game.habilidades[x.def_id]["resolucion_talisman"][
            "inmunidades"] = ["prevenir"]
        prevenir_evento(game, P1, self.EV)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_la_prevencion_no_cruza_a_otro_marco(self):
        game = partida(98446)
        x = efecto_con(game, P0, [mirar_mano_rival()])
        p = prevenir_evento(game, P1, self.EV)
        jugar_y_responder(game, x, p)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)
        y = efecto_con(game, P0, [mirar_mano_rival()])
        jugar_y_responder(game, y, None)
        self.assertEqual(len(eventos(game, "accion_prevenida")), 1)

    def test_consulta_pura(self):
        game = partida(98447)
        x = efecto_con(game, P0, [mirar_mano_rival(), buscar_rival()])
        prevenir_evento(game, P1, self.EV)
        game.aplicar(Action.jugar(x.uid))
        antes = foto(game)
        game.acciones_legales(P1)
        game.acciones_legales(P1)
        self.assertEqual(foto(game), antes)


if __name__ == "__main__":
    unittest.main()
