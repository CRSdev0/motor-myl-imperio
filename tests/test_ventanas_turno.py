"""F4 oleada 1, D.FASE: ventanas de turno y efectos retardados.

Mecanismo (DAR 5): los disparadores «Al comienzo del juego», «Al comienzo del
turno / de la Agrupacion», «Al comienzo de la Vigilia» y «En la Fase Final» se
despachan por el coordinador APNAP de entradas (declaracion de opcionales,
orden, Paso D). Un efecto retardado ("al comienzo del siguiente turno", "en la
proxima Fase Final oponente") es un disparador capturado que espera su ventana.

Todas las pruebas usan fixtures inyectados en ``game.habilidades`` sobre cartas
de relleno reales (sin tocar el catalogo).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, Game, TP, Zone, colocar, construir_mazo,
    definicion_libre, eventos, partida, relleno,
)
from myl.engine.efectos import EFECTOS  # noqa: E402
from myl.engine.game import EVENTOS_CONOCIDOS, GameError  # noqa: E402

MARCA = "_vt_marca"


class Base(unittest.TestCase):
    def setUp(self):
        self.reg = []
        EFECTOS[MARCA] = self._marca

    def tearDown(self):
        EFECTOS.pop(MARCA, None)

    def _marca(self, game, jugador, **p):
        fuente = p.get("fuente")
        self.reg.append((
            p.get("etiqueta"), jugador, game.state.turno_de, game.state.tp.name,
            getattr(fuente, "uid", None),
        ))
        return {"hecho": True}

    # -- montaje ---------------------------------------------------------
    def montar(self, seed=3):
        """Turno 2 de J0 (hay Agrupacion), Castillos llenos, J0 en Vigilia."""
        g = partida(seed)
        g.primer_turno = False
        g.state.turno = 2
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, 12)
        return g

    def fuente(self, g, jugador, programa, zona=Zone.LINEA_DEFENSA, **extra):
        """Aliado de relleno con `programa` inyectado (lista de pasos)."""
        inst = relleno(g, jugador, zona, 1)[0]
        g.habilidades[inst.def_id] = {"programa": programa, **extra}
        return inst

    @staticmethod
    def paso(evento, etiqueta, **extra):
        return {
            "evento": evento, "clave": f"vt:{etiqueta}", "op": "secuencia",
            "pasos": [{"v": MARCA, "params": {"etiqueta": etiqueta}}],
            **extra,
        }

    @staticmethod
    def a_fase_final(g):
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()

    def etiquetas(self):
        return [r[0] for r in self.reg]


class EventosRegistrados(Base):
    def test_eventos_de_ventana_son_conocidos(self):
        for ev in ("comienzo_juego", "comienzo_turno", "comienzo_vigilia",
                   "fase_final"):
            self.assertIn(ev, EVENTOS_CONOCIDOS)

    def test_registrar_no_avisa_disparador_desconocido(self):
        g = self.montar()
        inst = self.fuente(g, 0, [self.paso("fase_final", "a")])
        g.registrar_habilidades_de(inst)
        self.assertFalse(eventos(g, "disparador_desconocido"))
        self.assertEqual([d.evento for d in g.registro.de(inst.uid)],
                         ["fase_final"])

    def test_turno_invalido_se_rechaza_al_registrar(self):
        g = self.montar()
        inst = self.fuente(g, 0, [self.paso("fase_final", "a", turno="nunca")])
        with self.assertRaises(GameError):
            g.registrar_habilidades_de(inst)


class FaseFinal(Base):
    def test_propio_dispara_solo_en_fase_final_del_controlador(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "j0")])
        self.fuente(g, 1, [self.paso("fase_final", "j1")])
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["j0"])
        # El turno paso a J1: su Fase Final dispara la carta de J1.
        self.assertEqual(g.state.turno_de, 1)
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["j0", "j1"])

    def test_dispara_en_la_fase_final_antes_de_robar_y_con_tp_de_fase_final(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "a")])
        mano_antes = len(g.state.jugadores[0].mano)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        etiqueta, _j, turno_de, tp, _uid = self.reg[0]
        self.assertEqual(turno_de, 0)
        self.assertIn(tp, ("FASE_FINAL_LIBRE", "FIN_DE_TURNO", "INICIO_FASE_FINAL"))
        # Despues robo normalmente una carta (paso d de la Fase Final).
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 1)

    def test_oponente_dispara_en_la_fase_final_rival(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "op", turno="oponente")])
        self.a_fase_final(g)            # Fase Final de J0
        self.assertEqual(self.etiquetas(), [])
        self.a_fase_final(g)            # Fase Final de J1
        self.assertEqual(self.etiquetas(), ["op"])

    def test_ambos_dispara_en_cada_fase_final(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "cada", turno="ambos")])
        self.a_fase_final(g)
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["cada", "cada"])

    def test_cabecera_y_efecto_en_el_log(self):
        g = self.montar()
        inst = self.fuente(g, 0, [self.paso("fase_final", "a")])
        self.a_fase_final(g)
        cab = eventos(g, "fase_final_dispara")
        efe = eventos(g, "fase_final_efecto")
        self.assertEqual(len(cab), 1)
        self.assertEqual(len(efe), 1)
        self.assertEqual(cab[0].datos["carta"], inst.uid)
        self.assertEqual(efe[0].datos["clave"], "vt:a")

    def test_sin_fuentes_no_cambia_el_flujo(self):
        g = self.montar()
        self.a_fase_final(g)
        self.assertEqual(g.state.turno_de, 1)
        self.assertFalse(eventos(g, "fase_final_dispara"))


class ComienzoTurnoYVigilia(Base):
    def test_comienzo_turno_dispara_tras_agrupar(self):
        g = self.montar()
        atacante = relleno(g, 1, Zone.LINEA_ATAQUE, 1)[0]
        g.habilidades[atacante.def_id] = {}
        vistos = []

        def espia(game, jugador, **p):
            vistos.append((atacante.zona, game.state.tp.name))
            return {"hecho": True}

        EFECTOS["_vt_espia"] = espia
        try:
            # La fuente del disparador debe ser OTRA definicion: si relleno
            # repite la del atacante, los dos tienen el mismo programa y la
            # ventana abre una eleccion de ORDEN que el test no contesta. Con
            # el catalogo casi completo el pool de relleno puede agotarse y
            # repetir definiciones, asi que se excluye de forma expresa.
            inst = colocar(g, 1, definicion_libre(
                g, CardType.ALIADO, excluir={atacante.def_id}).numero,
                Zone.LINEA_DEFENSA)
            g.habilidades[inst.def_id] = {"programa": [{
                "evento": "comienzo_turno", "clave": "vt:esp",
                "op": "secuencia", "pasos": [{"v": "_vt_espia"}],
            }]}
            self.a_fase_final(g)        # termina J0; arranca J1
        finally:
            EFECTOS.pop("_vt_espia", None)
        self.assertEqual(len(vistos), 1)
        # DAR 5.A: se agrupa (paso 1) antes de disparar «Al comienzo del turno».
        self.assertIs(vistos[0][0], Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.turno_de, 1)

    def test_comienzo_turno_propio_y_oponente(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("comienzo_turno", "mio")])           # propio
        self.fuente(g, 0, [self.paso("comienzo_turno", "del_rival",
                                     turno="oponente")])
        self.a_fase_final(g)            # empieza el turno de J1
        self.assertEqual(self.etiquetas(), ["del_rival"])
        self.a_fase_final(g)            # termina J1; empieza el turno de J0
        self.assertEqual(self.etiquetas(), ["del_rival", "mio"])

    def test_comienzo_vigilia_dispara_en_inicio_de_vigilia(self):
        g = self.montar()
        self.fuente(g, 1, [self.paso("comienzo_vigilia", "v")])
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["v"])
        self.assertEqual(self.reg[0][3], "PONER_ORO")   # tp ya avanzado

    def test_orden_dentro_del_turno_turno_vigilia(self):
        g = self.montar()
        self.fuente(g, 1, [self.paso("comienzo_turno", "t"),
                           self.paso("comienzo_vigilia", "v")])
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["t", "v"])

    def test_primer_turno_omite_agrupacion_pero_no_la_vigilia(self):
        """DAR 4.3: el primer turno se salta la Agrupacion (sin «comienzo del
        turno»), pero tiene Vigilia."""
        g = partida(5)
        g.state.log.clear()
        # partida() ya termino el mulligan: se vuelve al arranque real.
        g.state.turno = 1
        g.primer_turno = True
        g.state.tp = TP.INICIO_DE_VIGILIA
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, 12)
        a = self.fuente(g, 0, [self.paso("comienzo_turno", "t"),
                               self.paso("comienzo_vigilia", "v")])
        g.auto_avanzar()
        self.assertEqual(self.etiquetas(), ["v"])
        self.assertIsNotNone(a)

    def test_ecl012_q5_comienzo_del_turno_no_se_dispara_en_el_turno_1(self):
        """ECL-012 Q5: ni propio, ni oponente, ni ambos; «comienzo de la
        Vigilia» si. El turno 2 (segundo jugador, con Agrupacion) si dispara."""
        g = partida(6)
        g.state.log.clear()
        g.state.turno = 1
        g.primer_turno = True
        g.state.tp = TP.INICIO_DE_VIGILIA
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, 12)
        self.fuente(g, 0, [self.paso("comienzo_turno", "t_propio"),
                           self.paso("comienzo_turno", "t_oponente", turno="oponente"),
                           self.paso("comienzo_turno", "t_ambos", turno="ambos"),
                           self.paso("comienzo_vigilia", "v")])
        self.fuente(g, 1, [self.paso("comienzo_turno", "r_ambos", turno="ambos")])
        g.auto_avanzar()
        self.assertEqual(self.etiquetas(), ["v"])

    def test_comienzo_juego_dispara_al_arrancar_la_partida(self):
        g = Game(
            [construir_mazo(DB, seed=8, nombre="A"),
             construir_mazo(DB, seed=9, nombre="B")],
            DB, seed=77, nombres=("A", "B"),
        )
        inst = relleno(g, 0, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        g.habilidades[inst.def_id] = {"programa": [
            self.paso("comienzo_juego", "inicio", turno="ambos")]}
        self.assertEqual(self.reg, [])
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        self.assertEqual(self.etiquetas(), ["inicio"])
        self.assertEqual(g.state.turno, 1)


class CoordinadorAPNAP(Base):
    def test_jugador_del_turno_primero(self):
        g = self.montar()
        self.fuente(g, 1, [self.paso("fase_final", "rival", turno="ambos")])
        self.fuente(g, 0, [self.paso("fase_final", "activo", turno="ambos")])
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["activo", "rival"])

    def test_dos_del_mismo_jugador_piden_orden_y_se_respeta(self):
        g = self.montar()
        a = self.fuente(g, 0, [self.paso("fase_final", "a")])
        b = self.fuente(g, 0, [self.paso("fase_final", "b")])
        self.a_fase_final(g)
        pend = g.elecciones[0]
        self.assertEqual(pend.tipo.value, "orden")
        self.assertEqual(self.reg, [])
        tareas = list(pend.candidatos)
        # Se elige el orden inverso al de captura.
        for tok in reversed(tareas):
            g.aplicar(Action.elegir_orden(tok))
        self.assertFalse(g.elecciones)
        self.assertEqual(self.etiquetas(), ["b", "a"])
        g.auto_avanzar()
        self.assertEqual(g.state.turno_de, 1)       # el turno siguio
        self.assertEqual(len(self.reg), 2)           # y no se repitio

    def test_opcional_pide_declaracion_y_se_puede_omitir(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "op", opcional=True)])
        self.a_fase_final(g)
        pend = g.elecciones[0]
        self.assertEqual(pend.parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(self.reg, [])
        g.auto_avanzar()
        self.assertEqual(g.state.turno_de, 1)

    def test_opcional_aceptada_se_ejecuta_una_vez(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "op", opcional=True)])
        self.a_fase_final(g)
        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
        self.assertEqual(self.etiquetas(), ["op"])
        g.auto_avanzar()
        self.assertEqual(self.etiquetas(), ["op"])
        self.assertEqual(g.state.turno_de, 1)

    def test_eleccion_interna_pausa_la_fase_y_reanuda_sin_repetir(self):
        g = self.montar()
        mano = relleno(g, 0, Zone.MANO, 3)
        inst = self.fuente(g, 0, [{
            "evento": "fase_final", "clave": "vt:desc", "op": "secuencia",
            "pasos": [{"v": "descartar", "params": {"n": 1}},
                      {"v": MARCA, "params": {"etiqueta": "despues"}}],
        }])
        self.a_fase_final(g)
        self.assertTrue(g.elecciones)               # espera al jugador
        self.assertEqual(g.state.turno_de, 0)       # el turno NO avanzo
        self.assertEqual(self.reg, [])
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        self.assertEqual(self.etiquetas(), ["despues"])
        g.auto_avanzar()
        self.assertEqual(g.state.turno_de, 1)
        self.assertEqual(self.etiquetas(), ["despues"])
        self.assertIs(mano[0].zona, Zone.CEMENTERIO)
        self.assertIsNotNone(inst)

    def test_una_vez_por_turno_en_la_ventana(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "u", una_vez_por_turno=True)])
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["u"])


class FuentesFueraDeJuego(Base):
    def test_desde_zonas_dispara_con_la_fuente_en_el_cementerio(self):
        """«Al comienzo de tu Fase Final, si esta en tu Cementerio...»"""
        g = self.montar()
        c = self.fuente(g, 0, [self.paso("fase_final", "cem",
                                         desde_zonas=["Cementerio"])],
                        zona=Zone.CEMENTERIO)
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["cem"])
        self.assertIs(c.zona, Zone.CEMENTERIO)
        # Lo atribuye a su dueno (fuera de juego no hay controlador).
        self.assertEqual(self.reg[0][1], 0)

    def test_sin_desde_zonas_no_dispara_desde_el_cementerio(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "x")], zona=Zone.CEMENTERIO)
        self.a_fase_final(g)
        self.assertEqual(self.reg, [])

    def test_desde_zonas_no_dispara_desde_otra_zona(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("fase_final", "x",
                                     desde_zonas=["Cementerio"])],
                    zona=Zone.MANO)
        self.a_fase_final(g)
        self.assertEqual(self.reg, [])

    def test_turno_oponente_con_fuente_en_cementerio_usa_al_dueno(self):
        g = self.montar()
        self.fuente(g, 0, [self.paso("comienzo_turno", "x", turno="oponente",
                                     desde_zonas=["Cementerio"])],
                    zona=Zone.CEMENTERIO)
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["x"])


class PartidaTerminada(Base):
    def test_ganador_en_la_ventana_detiene_el_avance(self):
        g = self.montar()
        rival = g.state.jugadores[1]
        rival.castillo.clear()
        relleno(g, 1, Zone.CASTILLO, 2)
        self.fuente(g, 0, [{
            "evento": "fase_final", "clave": "vt:bota", "op": "secuencia",
            "pasos": [{"v": "botar", "params": {"n": 10, "a": "rival"}}],
        }])
        self.a_fase_final(g)
        self.assertEqual(g.state.ganador, 0)


class Retardados(Base):
    def programar(self, g, jugador, evento, cuando, etiqueta="r", **extra):
        """Una activada fixture que programa un efecto retardado."""
        inst = relleno(g, jugador, Zone.LINEA_DEFENSA, 1)[0]
        g.habilidades[inst.def_id] = {"activadas": [{
            "clave": "vt:prog", "una_vez_por_turno": False,
            "programa": [{"v": "retardar", "params": {
                "evento": evento, "cuando": cuando, "clave": etiqueta,
                "programa": [{"v": MARCA, "params": {"etiqueta": etiqueta}}],
                **extra,
            }}],
        }]}
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(inst.uid))
        return inst

    def test_siguiente_turno_al_comienzo_del_turno(self):
        g = self.montar()
        self.programar(g, 0, "comienzo_turno", "siguiente_turno")
        self.assertEqual(self.reg, [])
        self.a_fase_final(g)            # comienza el turno 3 (J1)
        self.assertEqual(self.etiquetas(), ["r"])
        self.assertEqual(self.reg[0][1], 0)       # el efecto es de J0
        self.a_fase_final(g)
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["r"])  # una sola vez

    def test_proximo_oponente_fase_final(self):
        g = self.montar()
        self.programar(g, 0, "fase_final", "proximo_oponente")
        self.a_fase_final(g)            # Fase Final de J0: no
        self.assertEqual(self.reg, [])
        self.a_fase_final(g)            # Fase Final de J1: si
        self.assertEqual(self.etiquetas(), ["r"])
        self.a_fase_final(g)
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["r"])

    def test_proximo_propio_comienzo_de_turno(self):
        g = self.montar()
        self.programar(g, 0, "comienzo_turno", "proximo_propio")
        self.a_fase_final(g)            # empieza J1: no
        self.assertEqual(self.reg, [])
        self.a_fase_final(g)            # empieza J0 (turno 4): si
        self.assertEqual(self.etiquetas(), ["r"])

    def test_este_turno_en_la_fase_final(self):
        g = self.montar()
        self.programar(g, 0, "fase_final", "este_turno")
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["r"])

    def test_no_dispara_en_el_turno_de_creacion_si_es_siguiente(self):
        g = self.montar()
        self.programar(g, 0, "fase_final", "siguiente_turno")
        self.a_fase_final(g)            # Fase Final del mismo turno: no
        self.assertEqual(self.reg, [])
        self.a_fase_final(g)            # Fase Final del turno siguiente
        self.assertEqual(self.etiquetas(), ["r"])

    def test_sobrevive_a_que_la_fuente_salga_de_juego(self):
        g = self.montar()
        inst = self.programar(g, 0, "comienzo_turno", "siguiente_turno")
        g.state.mover(inst, Zone.CEMENTERIO, razon="test")
        self.a_fase_final(g)
        self.assertEqual(self.etiquetas(), ["r"])

    def test_combina_con_un_disparador_normal_en_la_misma_ventana(self):
        g = self.montar()
        self.programar(g, 0, "comienzo_turno", "siguiente_turno", etiqueta="ret")
        self.fuente(g, 1, [self.paso("comienzo_turno", "norm")])
        self.a_fase_final(g)
        # Turno de J1: primero las del jugador del turno (APNAP).
        self.assertEqual(sorted(self.etiquetas()), ["norm", "ret"])
        self.assertEqual(self.etiquetas()[0], "norm")

    def test_cuando_invalido_o_ventana_ya_pasada_se_rechaza(self):
        g = self.montar()
        inst = relleno(g, 0, Zone.LINEA_DEFENSA, 1)[0]
        for ev, cu in (("comienzo_turno", "este_turno"),
                       ("fase_final", "nunca"), ("etb", "este_turno")):
            res = EFECTOS["retardar"](
                g, 0, evento=ev, cuando=cu, clave="x",
                programa=[{"v": MARCA}], fuente=inst,
            )
            self.assertTrue(res.get("errores"), (ev, cu))
        self.assertFalse(g.retardados)

    def test_el_retardado_no_cuenta_como_pendiente_sin_efecto_en_acciones_legales(self):
        g = self.montar()
        self.programar(g, 0, "fase_final", "este_turno")
        self.assertEqual(len(g.retardados), 1)
        antes = len(g.state.log.events)
        g.acciones_legales()
        self.assertEqual(len(g.state.log.events), antes)


if __name__ == "__main__":
    unittest.main()
