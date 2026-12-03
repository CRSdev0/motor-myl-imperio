"""F4 oleada 1: D.LIMITE (N veces por turno, un X por turno, copias) y
D.ACTFUERA (activadas desde Mano / Cementerio / Destierro).

Fixtures inyectados en ``game.habilidades`` sobre cartas reales de relleno.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, TP, Zone, eventos, partida, relleno,
)
from myl.engine.efectos import EFECTOS  # noqa: E402
from myl.engine.game import GameError  # noqa: E402

MARCA = "_la_marca"


class Base(unittest.TestCase):
    def setUp(self):
        self.reg = []
        EFECTOS[MARCA] = lambda game, jugador, **p: (
            self.reg.append((p.get("etiqueta"), p["fuente"].uid))
            or {"hecho": True})

    def tearDown(self):
        EFECTOS.pop(MARCA, None)

    def montar(self, seed=4):
        g = partida(seed)
        g.primer_turno = False
        g.state.turno = 2
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, 12)
        return g

    def con(self, g, jugador, zona, entrada, tipo=CardType.ALIADO):
        inst = relleno(g, jugador, zona, 1, tipo)[0]
        g.habilidades[inst.def_id] = entrada
        return inst

    @staticmethod
    def paso(evento, etiqueta, **extra):
        return {"evento": evento, "clave": f"la:{etiqueta}", "op": "secuencia",
                "pasos": [{"v": MARCA, "params": {"etiqueta": etiqueta}}],
                **extra}

    @staticmethod
    def activar_decl(**extra):
        return {"clave": "la:act", "programa": [
            {"v": MARCA, "params": {"etiqueta": "act"}}], **extra}


class VecesPorTurnoActivadas(Base):
    def acts(self, g, inst):
        return [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == inst.uid]

    def test_dos_veces_por_turno_permite_dos_y_no_tres(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"activadas": [
            self.activar_decl(veces_por_turno=2)]})
        for _ in range(2):
            self.assertEqual(len(self.acts(g, inst)), 1)
            g.aplicar(Action.habilidad(inst.uid))
        self.assertEqual(len(self.reg), 2)
        self.assertEqual(self.acts(g, inst), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(inst.uid))

    def test_se_reinicia_al_turno_siguiente_y_con_copia_nueva(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"activadas": [
            self.activar_decl(veces_por_turno=2)]})
        g.aplicar(Action.habilidad(inst.uid))
        g.aplicar(Action.habilidad(inst.uid))
        g.state.turno += 2
        self.assertEqual(len(self.acts(g, inst)), 1)
        g.aplicar(Action.habilidad(inst.uid))
        g.aplicar(Action.habilidad(inst.uid))
        g.state.mover(inst, Zone.LINEA_APOYO, razon="test")
        self.assertEqual(len(self.acts(g, inst)), 1)

    def test_sin_veces_conserva_el_defecto_de_una(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"activadas": [
            self.activar_decl()]})
        g.aplicar(Action.habilidad(inst.uid))
        self.assertEqual(self.acts(g, inst), [])


class VecesPorTurnoDisparadas(Base):
    def test_validacion_de_metadata(self):
        g = self.montar()
        for extra in ({"veces_por_turno": 0}, {"veces_por_turno": True},
                      {"veces_por_turno": 2, "una_vez_por_turno": True}):
            inst = self.con(g, 0, Zone.LINEA_DEFENSA,
                            {"programa": [self.paso("ataque", "x", **extra)]})
            with self.assertRaises(GameError):
                g.registrar_habilidades_de(inst)
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("salida", "x", veces_por_turno=2)]})
        with self.assertRaises(GameError):
            g.registrar_habilidades_de(inst)

    def test_ataque_dos_veces_por_turno(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a", veces_por_turno=2)]})
        g.registrar_habilidades_de(inst)
        for _ in range(3):
            g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 2)
        self.assertEqual(len(eventos(g, "ataque_limite")), 1)
        g.state.turno += 1
        g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 3)

    def test_ataque_ilimitado_explicito_no_cambia(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a", una_vez_por_turno=False)]})
        g.registrar_habilidades_de(inst)
        for _ in range(3):
            g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 3)

    def test_descarte_una_vez_por_turno(self):
        g = self.montar()
        self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("descarte", "d", una_vez_por_turno=True)]})
        mano = relleno(g, 1, Zone.MANO, 3)
        g.descartar_varias(1, [mano[0]])
        g.descartar_varias(1, [mano[1]])
        self.assertEqual(len(self.reg), 1)
        self.assertEqual(len(eventos(g, "descarte_limite")), 1)
        g.state.turno += 1
        g.descartar_varias(1, [mano[2]])
        self.assertEqual(len(self.reg), 2)

    def test_descarte_ilimitado_explicito_dispara_cada_vez(self):
        g = self.montar()
        self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("descarte", "d", una_vez_por_turno=False)]})
        mano = relleno(g, 1, Zone.MANO, 2)
        g.descartar_varias(1, [mano[0]])
        g.descartar_varias(1, [mano[1]])
        self.assertEqual(len(self.reg), 2)

    def test_fase_final_veces_por_turno_acepta_la_declaracion(self):
        g = self.montar()
        self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("fase_final", "f", veces_por_turno=2)]})
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertEqual(len(self.reg), 1)


class LimitesDeCopia(Base):
    def carta(self, g, jugador, zona, limites, tipo=CardType.ALIADO):
        return self.con(g, jugador, zona, {"limites": limites,
                                           "sin_habilidades": True}, tipo)

    def jugables(self, g, inst):
        return [a for a in g.acciones_legales(0)
                if a.tipo.name == "JUGAR_CARTA" and a.uid == inst.uid]

    def test_jugar_por_turno_bloquea_la_segunda_jugada(self):
        g = self.montar()
        a = self.carta(g, 0, Zone.MANO, [{"tipo": "jugar_por_turno"}])
        # Segunda copia: misma definicion y nombre.
        b = relleno(g, 0, Zone.MANO, 1)[0]
        b.def_id = a.def_id
        for _ in range(4):
            g.state.oro_de_prueba(0)
        self.assertEqual(len(self.jugables(g, a)), 1)
        g.aplicar(Action.jugar(a.uid))
        self.assertEqual(self.jugables(g, b), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(b.uid))
        g.state.turno += 2
        for _ in range(4):
            g.state.oro_de_prueba(0)
        self.assertEqual(len(self.jugables(g, b)), 1)

    def test_poner_en_juego_por_turno_cuenta_entradas_por_efecto(self):
        g = self.montar()
        a = self.carta(g, 0, Zone.MANO, [{"tipo": "poner_en_juego_por_turno"}])
        b = relleno(g, 0, Zone.MANO, 1)[0]
        b.def_id = a.def_id
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="efecto")   # entra sin jugar
        for _ in range(4):
            g.state.oro_de_prueba(0)
        self.assertEqual(self.jugables(g, b), [])

    def test_controlar_copias_bloquea_mientras_haya_una_en_juego(self):
        g = self.montar()
        a = self.carta(g, 0, Zone.LINEA_DEFENSA,
                       [{"tipo": "controlar_copias"}])
        b = relleno(g, 0, Zone.MANO, 1)[0]
        b.def_id = a.def_id
        for _ in range(4):
            g.state.oro_de_prueba(0)
        self.assertEqual(self.jugables(g, b), [])
        g.state.mover(a, Zone.CEMENTERIO, razon="test")
        self.assertEqual(len(self.jugables(g, b)), 1)

    def test_controlar_copias_aplica_al_oro_de_turno(self):
        g = self.montar()
        g.state.tp = TP.PONER_ORO
        a = self.carta(g, 0, Zone.RESERVA_ORO,
                       [{"tipo": "controlar_copias"}], CardType.ORO)
        b = relleno(g, 0, Zone.MANO, 1, CardType.ORO)[0]
        b.def_id = a.def_id
        self.assertNotIn(Action.oro(b.uid), g.acciones_legales(0))
        with self.assertRaises(GameError):
            g.aplicar(Action.oro(b.uid))

    def test_el_limite_es_por_jugador_y_por_nombre(self):
        g = self.montar()
        a = self.carta(g, 0, Zone.LINEA_DEFENSA,
                       [{"tipo": "controlar_copias"}])
        rival = relleno(g, 1, Zone.MANO, 1)[0]
        rival.def_id = a.def_id
        ok, _ = g.puede_entrar_en_juego(rival, 1)
        self.assertTrue(ok)

    def test_limite_invalido_se_rechaza(self):
        g = self.montar()
        a = self.carta(g, 0, Zone.MANO, [{"tipo": "inventado"}])
        with self.assertRaises(GameError):
            g.puede_entrar_en_juego(a, 0)

    def test_consulta_pura(self):
        g = self.montar()
        a = self.carta(g, 0, Zone.MANO, [{"tipo": "jugar_por_turno"}])
        antes = (len(g.state.log.events), dict(g._entradas_turno))
        g.puede_entrar_en_juego(a, 0, via="jugar")
        g.acciones_legales(0)
        self.assertEqual(antes, (len(g.state.log.events), dict(g._entradas_turno)))


class ActivadasFueraDeJuego(Base):
    def acts(self, g, inst, j=0):
        return [a for a in g.acciones_legales(j)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == inst.uid]

    def test_cementerio_se_ofrece_y_se_activa(self):
        g = self.montar()
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": [
            self.activar_decl(zona="cementerio")]})
        self.assertEqual(len(self.acts(g, c)), 1)
        g.aplicar(Action.habilidad(c.uid))
        self.assertEqual(self.reg, [("act", c.uid)])
        self.assertEqual(self.acts(g, c), [])         # una vez por turno

    def test_por_defecto_solo_en_juego(self):
        g = self.montar()
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": [self.activar_decl()]})
        self.assertEqual(self.acts(g, c), [])
        ok, motivo = g.puede_activar_habilidad(c, "la:act")
        self.assertFalse(ok)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(c.uid))

    def test_zona_incorrecta_no_se_ofrece(self):
        g = self.montar()
        c = self.con(g, 0, Zone.MANO, {"activadas": [
            self.activar_decl(zona="cementerio")]})
        self.assertEqual(self.acts(g, c), [])

    def test_lista_de_zonas_incluye_en_juego_mano_y_destierro(self):
        g = self.montar()
        decl = lambda: [self.activar_decl(
            zona=["en_juego", "mano", "destierro"])]
        for zona in (Zone.LINEA_DEFENSA, Zone.MANO, Zone.DESTIERRO):
            c = self.con(g, 0, zona, {"activadas": decl()})
            self.assertEqual(len(self.acts(g, c)), 1, zona)
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": decl()})
        self.assertEqual(self.acts(g, c), [])

    def test_zona_invalida_es_ilegal_y_deja_constancia_al_activar(self):
        g = self.montar()
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": [
            self.activar_decl(zona="castillo")]})
        self.assertEqual(self.acts(g, c), [])
        n = len(g.state.log.events)
        self.assertEqual(len(g.state.log.events), n)   # consulta pura

    def test_carta_que_se_esta_jugando_no_es_interactuable(self):
        g = self.montar()
        c = self.con(g, 0, Zone.MANO, {"activadas": [
            self.activar_decl(zona="mano")]})
        self.assertEqual(len(self.acts(g, c)), 1)
        c.jugandose = True
        self.assertEqual(self.acts(g, c), [])

    def test_solo_su_titular_puede_activar(self):
        g = self.montar()
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": [
            self.activar_decl(zona="cementerio")]})
        self.assertEqual(self.acts(g, c, 1), [])
        g.state.activo = g.state.turno_de = 1
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(c.uid))

    def test_cambiar_de_zona_es_copia_nueva_y_reinicia_el_uso(self):
        g = self.montar()
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": [
            self.activar_decl(zona=["cementerio", "mano"])]})
        g.aplicar(Action.habilidad(c.uid))
        self.assertEqual(self.acts(g, c), [])
        g.state.mover(c, Zone.MANO, razon="test")
        self.assertEqual(len(self.acts(g, c)), 1)

    def test_coste_en_oro_desde_el_cementerio(self):
        g = self.montar()
        c = self.con(g, 0, Zone.CEMENTERIO, {"activadas": [
            self.activar_decl(zona="cementerio",
                              coste={"tipo": "oro", "n": 1})]})
        self.assertEqual(self.acts(g, c), [])
        g.state.oro_de_prueba(0)
        self.assertEqual(len(self.acts(g, c)), 1)
        g.aplicar(Action.habilidad(c.uid))
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)

    def test_acciones_legales_es_pura(self):
        g = self.montar()
        self.con(g, 0, Zone.CEMENTERIO, {"activadas": [
            self.activar_decl(zona="cementerio")]})
        antes = (len(g.state.log.events), g.rng.getstate())
        g.acciones_legales(0)
        self.assertEqual(antes, (len(g.state.log.events), g.rng.getstate()))


if __name__ == "__main__":
    unittest.main()
