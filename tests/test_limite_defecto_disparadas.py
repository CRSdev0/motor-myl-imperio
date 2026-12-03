"""ECL-011 P2/P3/P4: limite por defecto de DAR 7.5 en habilidades disparadas.

«Todas las habilidades por regla general se pueden utilizar una vez por turno,
a menos que se especifique lo contrario.» Una disparada sin
``una_vez_por_turno`` / ``veces_por_turno`` queda limitada a una vez por turno;
solo ``una_vez_por_turno: False`` explicito la deja ilimitada. El contador va
por habilidad y por copia fisica (una copia nueva lo reinicia). CP-062 se emite
(solo auditoria) cuando el limite POR DEFECTO bloquea una disparada efectiva;
CP-063 cuando otra copia de la misma habilidad dispara en el mismo turno.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, TP, Zone, eventos, partida, relleno,
)
from myl.engine.efectos import EFECTOS, poner_en_juego  # noqa: E402

MARCA = "_ld_marca"


def cps(g, cp):
    return [e for e in g.state.log.of_type("criterio_provisional_aplicado")
            if e.datos.get("criterio") == cp]


class Base(unittest.TestCase):
    def setUp(self):
        self.reg = []
        EFECTOS[MARCA] = lambda game, jugador, **p: (
            self.reg.append((p.get("etiqueta"), p["fuente"].uid))
            or {"hecho": True})

    def tearDown(self):
        EFECTOS.pop(MARCA, None)

    def montar(self, seed=5):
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
        return {"evento": evento, "clave": f"ld:{etiqueta}", "op": "secuencia",
                "pasos": [{"v": MARCA, "params": {"etiqueta": etiqueta}}],
                **extra}


class DefectoEnAtaqueYDescarte(Base):
    def test_ataque_sin_marcador_dispara_una_vez_por_turno(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a")]})
        g.registrar_habilidades_de(inst)
        for _ in range(3):
            g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 1)
        self.assertEqual(len(eventos(g, "ataque_limite")), 2)
        g.state.turno += 1
        g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 2)

    def test_ataque_una_vez_por_turno_false_es_ilimitada(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a", una_vez_por_turno=False)]})
        g.registrar_habilidades_de(inst)
        for _ in range(3):
            g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 3)
        self.assertEqual(cps(g, "CP-062"), [])

    def test_veces_por_turno_explicito_manda_sobre_el_defecto(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a", veces_por_turno=3)]})
        g.registrar_habilidades_de(inst)
        for _ in range(4):
            g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 3)
        # el limite era explicito: no es el criterio por defecto
        self.assertEqual(cps(g, "CP-062"), [])

    def test_descarte_sin_marcador_una_vez_por_turno(self):
        g = self.montar()
        self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("descarte", "d")]})
        mano = relleno(g, 1, Zone.MANO, 3)
        g.descartar_varias(1, [mano[0]])
        g.descartar_varias(1, [mano[1]])
        self.assertEqual(len(self.reg), 1)
        self.assertEqual(len(eventos(g, "descarte_limite")), 1)
        g.state.turno += 1
        g.descartar_varias(1, [mano[2]])
        self.assertEqual(len(self.reg), 2)

    def test_cp062_auditoria_cuando_el_defecto_bloquea(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a")]})
        g.registrar_habilidades_de(inst)
        g.disparar_ataque(inst)
        self.assertEqual(cps(g, "CP-062"), [])
        g.disparar_ataque(inst)
        ev = cps(g, "CP-062")
        self.assertEqual(len(ev), 1)
        self.assertTrue(ev[0].datos.get("solo_auditoria"))

    def test_cp062_tambien_en_descarte(self):
        g = self.montar()
        self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("descarte", "d")]})
        mano = relleno(g, 1, Zone.MANO, 2)
        g.descartar_varias(1, [mano[0]])
        g.descartar_varias(1, [mano[1]])
        self.assertEqual(len(cps(g, "CP-062")), 1)

    def test_una_vez_explicito_bloquea_sin_cp062(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a", una_vez_por_turno=True)]})
        g.registrar_habilidades_de(inst)
        g.disparar_ataque(inst)
        g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 1)
        self.assertEqual(cps(g, "CP-062"), [])


class ContadorPorCopiaYHabilidad(Base):
    def test_dos_copias_simultaneas_tienen_contador_propio_y_cp063(self):
        g = self.montar()
        a = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a")]})
        b = relleno(g, 0, Zone.LINEA_DEFENSA, 1)[0]
        b.def_id = a.def_id  # segunda copia fisica de la misma carta
        g.registrar_habilidades_de(a)
        g.registrar_habilidades_de(b)
        g.disparar_ataque(a)
        self.assertEqual(cps(g, "CP-063"), [])
        g.disparar_ataque(b)
        self.assertEqual(len(self.reg), 2)
        self.assertEqual(len(cps(g, "CP-063")), 1)
        g.disparar_ataque(a)
        g.disparar_ataque(b)
        self.assertEqual(len(self.reg), 2)

    def test_dos_habilidades_distintas_de_una_carta_son_independientes(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a1"), self.paso("ataque", "a2")]})
        g.registrar_habilidades_de(inst)
        g.disparar_ataque(inst)
        # ECL-015 Q1: dos disparadas del mismo jugador piden confirmar el orden.
        while g.elecciones and g.elecciones[0].tipo.value == "orden":
            e = g.elecciones[0]
            g.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        g.disparar_ataque(inst)
        self.assertEqual(sorted(e for e, _ in self.reg), ["a1", "a2"])

    def test_copia_nueva_reinicia_el_contador(self):
        g = self.montar()
        inst = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("ataque", "a")]})
        g.registrar_habilidades_de(inst)
        g.disparar_ataque(inst)
        g.state.mover(inst, Zone.MANO, razon="test")
        g.state.mover(inst, Zone.LINEA_DEFENSA, razon="test")
        g.registrar_habilidades_de(inst)
        g.disparar_ataque(inst)
        self.assertEqual(len(self.reg), 2)


class DefectoEnCoordinadas(Base):
    def _entra(self, g, carta):
        poner_en_juego(g, 0, n=1, desde="mano", alcance="propio",
                       seleccion=(carta.uid,))

    def test_observador_de_entrada_se_usa_una_vez_por_turno(self):
        g = self.montar()
        obs = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("entrada", "o", frecuencia_entrada="por_carta")]})
        g.registrar_habilidades_de(obs)
        c1, c2 = relleno(g, 0, Zone.MANO, 2)
        self._entra(g, c1)
        self._entra(g, c2)
        self.assertEqual(len(self.reg), 1)
        self.assertEqual(len(cps(g, "CP-062")), 1)

    def test_observador_de_entrada_ilimitado_con_false(self):
        g = self.montar()
        obs = self.con(g, 0, Zone.LINEA_DEFENSA, {"programa": [
            self.paso("entrada", "o", frecuencia_entrada="por_carta",
                      una_vez_por_turno=False)]})
        g.registrar_habilidades_de(obs)
        c1, c2 = relleno(g, 0, Zone.MANO, 2)
        self._entra(g, c1)
        self._entra(g, c2)
        self.assertEqual(len(self.reg), 2)
        self.assertEqual(cps(g, "CP-062"), [])

    def test_etb_de_dos_copias_dispara_cada_una(self):
        g = self.montar()
        a, b = relleno(g, 0, Zone.MANO, 2)
        b.def_id = a.def_id
        g.habilidades[a.def_id] = {"programa": [self.paso("etb", "e")]}
        self._entra(g, a)
        self._entra(g, b)
        self.assertEqual(len(self.reg), 2)

    def test_jugada_sin_coste_tercera_vez_queda_bloqueada(self):
        g = self.montar()
        self.con(g, 0, Zone.MANO, {"programa": [
            self.paso("jugada_sin_coste", "j", minimo=2,
                      desde_zonas=["Mano"])]})
        jugada = relleno(g, 1, Zone.MANO, 1)[0]
        d = g.db.get(jugada.def_id)
        g.disparar_jugada_sin_coste(jugada, d, 2)
        g.disparar_jugada_sin_coste(jugada, d, 3)
        self.assertEqual(len(self.reg), 1)
        self.assertEqual(len(cps(g, "CP-062")), 1)


if __name__ == "__main__":
    unittest.main()
