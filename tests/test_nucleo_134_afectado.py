"""Pruebas de nucleo del lote 134: evento posterior `afectado` y bloqueos.

Complementa ``test_lote_dracula_134.py`` con los contratos de primitiva del
plan ``PLAN_PRUEBAS_NUCLEO_PESADOS.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, responder_dracula,
)
from plantilla_nucleo import (  # noqa: E402
    P0, P1, assert_invariantes, eventos, hash_log, huella_estado,
    partida_nucleo, poner, resolver, viva,
)
from myl.engine import Action  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

BATHORY = 1194
ALIADO = 1152
ALIADO_2 = 1039
ABRAHAM = 1041
NOMBRES_CASTILLO = (1001, 1002, 1003, 1004, 1005, 1006)


def base(seed: int, *, turno_de: int = P0):
    g = partida_nucleo(seed)
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = P1 if turno_de == P0 else P0
    return g


def castillo(g, jugador, numeros=NOMBRES_CASTILLO):
    return [poner(g, jugador, n, Zone.CASTILLO) for n in numeros]


def historial_ataque(g, jugador, inst, *, turno=None):
    if turno is None:
        g.state.registrar_historial(jugador, "ataque", inst=inst)
        return
    anterior = g.state.turno
    g.state.turno = turno
    g.state.registrar_historial(jugador, "ataque", inst=inst)
    g.state.turno = anterior


def historial_bloqueo(g, jugador, bloqueador, atacante, *, turno=None):
    if turno is None:
        g.state.registrar_historial(jugador, "bloqueo", inst=bloqueador,
                                    objeto=atacante)
        return
    anterior = g.state.turno
    g.state.turno = turno
    g.state.registrar_historial(jugador, "bloqueo", inst=bloqueador,
                                objeto=atacante)
    g.state.turno = anterior


def preparar(seed: int, *, ataque=True, bloqueos: int = 0):
    g = base(seed)
    bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
    castillo(g, P0)
    castillo(g, P1)
    if ataque:
        historial_ataque(g, P0, bathory)
    for i in range(bloqueos):
        b = poner(g, P1, ALIADO if i == 0 else ALIADO_2,
                  Zone.LINEA_DEFENSA)
        historial_bloqueo(g, P0, b, bathory)
    return g, bathory, []


def disparos(g):
    return eventos(g, "afectado_dispara")


def desterrar_y_elegir(g, *, castillo_opcion="propio", bloqueador=None,
                       limite=30):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "cartas":
            elegido = (bloqueador if (bloqueador is not None
                                      and bloqueador in e.candidatos)
                       else e.candidatos[0])
            g.aplicar(Action.elegir_cartas((elegido,)))
        elif e.tipo.value == "opcion":
            if e.clave in ("bathory_castillo", f"habilidad_modo:{e.jugador}:afectado:bathory_destierra_bloqueador_y_fondo"):
                g.aplicar(Action.elegir_opcion(castillo_opcion))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            responder_dracula(g)
    raise AssertionError("elecciones de Bathory sin terminar")


class Afectado1194(unittest.TestCase):
    def test_n134_multi_verbo_dispara_una_sola_vez(self):
        g = base(134900)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza", "conceder_keyword"], P1,
                  carta=bathory.uid, signo="pierde", n=1,
                  duracion="turno", keyword="furia")
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)
        assert_invariantes(self, g)

    def test_n134_efecto_propio_no_dispara(self):
        g = base(134901)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P0, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_n134_efecto_sobre_otra_carta_no_dispara(self):
        g = base(134902)
        viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=otro.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_n134_efecto_global_alcanza_a_dos_copias(self):
        g = base(134903)
        b1 = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        b2 = viva(g, P0, BATHORY, Zone.LINEA_ATAQUE)
        castillo(g, P0)
        historial_ataque(g, P0, b1)
        historial_ataque(g, P0, b2)
        E.aplicar(g, ["modificar_fuerza"], P1, todas=True, de="rival",
                  filtro="aliado", signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 2)
        desterrar_y_elegir(g)
        assert_invariantes(self, g)

    def test_n134_afectado_sin_ataque_no_dispara(self):
        g = base(134904)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_n134_afectado_ataque_anterior_dispara(self):
        g = base(134905)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory, turno=g.state.turno - 1)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 1)

    def test_n134_afectado_ataque_hace_dos_turnos_no_dispara(self):
        g = base(134906)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory, turno=g.state.turno - 2)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_n134_consultas_no_alteran_estado(self):
        g = base(134907)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        antes = (hash_log(g), huella_estado(g), len(g.elecciones))
        g.acciones_legales(P0)
        g.acciones_legales(P1)
        self.assertEqual((hash_log(g), huella_estado(g),
                          len(g.elecciones)), antes)
        desterrar_y_elegir(g)


class Bloqueos1194(unittest.TestCase):
    def test_n134_bloqueo_se_registra_en_el_historial_del_atacante(self):
        g = base(134910)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        for c in (bathory, bloqueador):
            c.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([bathory.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([(bloqueador.uid, bathory.uid)])
        registros = [r for r in g.state.jugadores[P0].historial
                     if r.evento == "bloqueo"]
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].uid, bloqueador.uid)
        self.assertEqual(registros[0].objeto_uid, bathory.uid)

    def test_n134_bloqueo_sigue_visible_en_el_turno_siguiente(self):
        g = base(134911)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        g.state.turno += 1
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.DESTIERRO)

    def test_n134_bloqueador_que_ya_salio_no_es_objetivo(self):
        g = base(134912)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory)
        g.state.mover(bloqueador, Zone.CEMENTERIO, razon="prueba")
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.CEMENTERIO)

    def test_n134_varios_bloqueadores_abren_eleccion(self):
        g = base(134913)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        uno = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        otro = poner(g, P1, ALIADO_2, Zone.LINEA_ATAQUE)
        castillo(g, P0)
        castillo(g, P1)
        fondo_rival = list(g.state.jugadores[P1].castillo)[-2:]
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, uno, bathory)
        historial_bloqueo(g, P0, otro, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        eleccion_castillo = g.elecciones[0]
        self.assertEqual(eleccion_castillo.tipo.value, "opcion")
        self.assertEqual(eleccion_castillo.clave,
                         f"habilidad_modo:{P0}:afectado:bathory_destierra_bloqueador_y_fondo")
        self.assertEqual(eleccion_castillo.jugador, P0)
        self.assertFalse(eleccion_castillo.privada)
        self.assertEqual(set(eleccion_castillo.opciones), {"propio", "rival"})
        self.assertEqual(len(g.state.jugadores[P0].castillo), 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 6)
        g.aplicar(Action.elegir_opcion("rival"))
        self.assertTrue(g.elecciones)
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.tipo.value, "cartas")
        self.assertEqual(eleccion.clave,
                         f"habilidad_objetivo:{P0}:afectado:bathory_destierra_bloqueador_y_fondo:bathory_bloqueador_historico")
        self.assertEqual(eleccion.parametro, "objetivo")
        self.assertEqual((eleccion.minimo, eleccion.maximo), (1, 1))
        self.assertFalse(eleccion.privada)
        self.assertEqual(set(eleccion.candidatos), {uno.uid, otro.uid})
        desterrar_y_elegir(g, bloqueador=otro.uid, castillo_opcion="rival")
        self.assertIs(otro.zona, Zone.DESTIERRO)
        self.assertIs(uno.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 4)
        self.assertTrue(all(c.zona is Zone.DESTIERRO for c in fondo_rival))

    def test_n134_bloqueo_de_hace_dos_turnos_no_es_objetivo(self):
        g = base(134914)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        historial_bloqueo(g, P0, bloqueador, bathory,
                          turno=g.state.turno - 2)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.LINEA_DEFENSA)

    def test_n134_fondo_del_castillo_propio_y_rival(self):
        g = base(134915)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        castillo(g, P1)
        historial_ataque(g, P0, bathory)
        fondo_rival = list(g.state.jugadores[P1].castillo)[-2:]
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        eleccion_castillo = g.elecciones[0]
        self.assertEqual(eleccion_castillo.tipo.value, "opcion")
        self.assertEqual(eleccion_castillo.clave,
                         f"habilidad_modo:{P0}:afectado:bathory_destierra_bloqueador_y_fondo")
        self.assertEqual(eleccion_castillo.jugador, P0)
        self.assertFalse(eleccion_castillo.privada)
        self.assertEqual(set(eleccion_castillo.opciones), {"propio", "rival"})
        desterrar_y_elegir(g, castillo_opcion="rival")
        self.assertEqual(len(g.state.jugadores[0].castillo), 6)
        self.assertEqual(len(g.state.jugadores[1].castillo), 4)
        self.assertTrue(all(c.zona is Zone.DESTIERRO for c in fondo_rival))

    def _dispara(self, verbo, seed, **kw):
        g, bathory, _ = preparar(seed, bloqueos=1)
        if verbo != "convertir":
            kw.setdefault("a", "ambos")
        E.aplicar(g, [verbo], P1, carta=bathory.uid, **kw)
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)
        assert_invariantes(self, g)

    def test_n134_destierro_dispara(self):
        self._dispara("desterrar", 134930)

    def test_n134_perder_habilidad_dispara(self):
        self._dispara("perder_habilidad", 134931)

    def test_n134_keyword_dispara(self):
        self._dispara("conceder_keyword", 134934, keyword="furia")

    def test_n134_sin_bloqueador_solo_fondo(self):
        g, bathory, _ = preparar(134937, bloqueos=0)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)

    def test_n134_afectado_en_cementerio_no_dispara(self):
        g = base(134938)
        bathory = viva(g, P0, BATHORY, Zone.CEMENTERIO)
        castillo(g, P0)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_n134_una_por_copia(self):
        g = base(134939)
        b1 = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        b2 = viva(g, P0, BATHORY, Zone.LINEA_ATAQUE)
        castillo(g, P0)
        for b in (b1, b2):
            historial_ataque(g, P0, b)
        E.aplicar(g, ["modificar_fuerza"], P1, todas=True, de="rival",
                  filtro="aliado", signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 2)
        desterrar_y_elegir(g)
        assert_invariantes(self, g)

    def test_n134_coste_no_dispara(self):
        g, bathory, _ = preparar(134940, bloqueos=1)
        g.destruir_varias([bathory], razon="coste_destruir")
        self.assertEqual(disparos(g), [])

    def test_n134_combate_no_dispara(self):
        g, bathory, _ = preparar(134941, bloqueos=1)
        g.destruir_varias([bathory], razon="destruido_combate")
        self.assertEqual(disparos(g), [])

    def test_n134_global_solo_bathory_dispara(self):
        g = base(134950)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, todas=True, de="rival",
                  filtro="aliado", signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)

    def test_n134_dos_efectos_dos_disparos(self):
        g, bathory, _ = preparar(134951, bloqueos=1)
        for _ in range(2):
            E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                      signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 2)
        desterrar_y_elegir(g)

    def test_n134_dos_bloqueadores_en_el_historial(self):
        g, bathory, _ = preparar(134952)
        uno = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        otro = poner(g, P1, ALIADO_2, Zone.LINEA_ATAQUE)
        historial_bloqueo(g, P0, uno, bathory)
        historial_bloqueo(g, P0, otro, bathory)
        registros = [r for r in g.state.jugadores[P0].historial
                     if r.evento == "bloqueo"]
        self.assertEqual(len(registros), 2)

    def test_n134_bloqueo_de_otro_atacante_no_cuenta(self):
        g, bathory, _ = preparar(134953)
        otro = viva(g, P0, BATHORY, Zone.LINEA_ATAQUE)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        historial_ataque(g, P0, otro)
        historial_bloqueo(g, P0, bloqueador, otro)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        desterrar_y_elegir(g)
        self.assertIs(bloqueador.zona, Zone.LINEA_DEFENSA)

    def test_n134_bloqueo_sin_ataque_no_dispara(self):
        g = base(134954)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_bloqueo(g, P0, bloqueador, bathory)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])

    def test_n134_destruir_propio_no_dispara(self):
        g = base(134955)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        castillo(g, P0)
        historial_ataque(g, P0, bathory)
        E.aplicar(g, ["destruir"], P0, n=1, carta=bathory.uid, a="propio")
        self.assertEqual(disparos(g), [])

    def test_n134_trigger_castillo_rival(self):
        g, bathory, _ = preparar(134956, bloqueos=1)
        fondo_rival = list(g.state.jugadores[P1].castillo)[-2:]
        bloqueadores = list(g.state.jugadores[P1].linea_defensa)
        self.assertEqual(len(bloqueadores), 1)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        eleccion_castillo = g.elecciones[0]
        self.assertEqual(eleccion_castillo.tipo.value, "opcion")
        self.assertEqual(eleccion_castillo.clave,
                         f"habilidad_modo:{P0}:afectado:bathory_destierra_bloqueador_y_fondo")
        self.assertEqual(eleccion_castillo.jugador, P0)
        self.assertFalse(eleccion_castillo.privada)
        self.assertEqual(set(eleccion_castillo.opciones), {"propio", "rival"})
        desterrar_y_elegir(g, castillo_opcion="rival")
        self.assertEqual(len(g.state.jugadores[0].castillo), 6)
        self.assertEqual(len(g.state.jugadores[1].castillo), 4)
        self.assertTrue(all(c.zona is Zone.DESTIERRO for c in fondo_rival))
        self.assertIs(bloqueadores[0].zona, Zone.DESTIERRO)

    def test_n134_dos_verbos_un_disparo(self):
        g, bathory, _ = preparar(134957, bloqueos=1)
        E.aplicar(g, ["modificar_fuerza", "perder_habilidad"], P1,
                  carta=bathory.uid, signo="pierde", n=1, duracion="turno")
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)

    def test_n134_convertir_dispara(self):
        self._dispara("convertir", 134960, a="totem")

    def test_n134_subir_dispara(self):
        g, bathory, _ = preparar(134961, bloqueos=1)
        E.aplicar(g, ["subir"], P1, uids=[bathory.uid])
        self.assertEqual(len(disparos(g)), 1)
        desterrar_y_elegir(g)
        assert_invariantes(self, g)

    def test_n134_prevencion_no_dispara(self):
        g, bathory, _ = preparar(134962, bloqueos=1)
        E.prevenir_pendiente(g, P0, carta=bathory.uid,
                            eventos=["afectar"])
        E.aplicar(g, ["modificar_fuerza"], P1, carta=bathory.uid,
                  signo="pierde", n=1, duracion="turno")
        self.assertEqual(disparos(g), [])
        desterrar_y_elegir(g)

    def test_n134_bloqueo_forzado_no_duplica(self):
        g = base(134963)
        bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        for c in (bathory, bloqueador):
            c.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([bathory.uid])
        E.elegir_bloqueador(g, P0, carta=bloqueador.uid, fuente=bathory)
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([(bloqueador.uid, bathory.uid)])
        registros = [r for r in g.state.jugadores[P0].historial
                     if r.evento == "bloqueo"]
        self.assertEqual(len(registros), 1)

    def test_n134_indestructible_no_dispara_por_destruccion(self):
        g, bathory, _ = preparar(134964, bloqueos=1)
        E.conceder_keyword(g, P0, keyword="indestructible",
                           carta=bathory.uid, duracion="permanente")
        E.aplicar(g, ["destruir"], P1, n=1, carta=bathory.uid, a="rival")
        self.assertIs(bathory.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(disparos(g), [])


if __name__ == "__main__":
    unittest.main()
