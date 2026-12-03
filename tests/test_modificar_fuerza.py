"""F4 oleada 3 / D.FUERZA: verbo ``modificar_fuerza`` y Marca de los Justos.

Contrato (DAR 7.5, Glosario Fuerza, ECL-010 E.MARCAJUSTOS):

* ``modificar_fuerza`` gana o pierde Fuerza por efecto, como EFECTO TEMPORAL de
  la copia (``cards.EFECTO_FUERZA``): ``turno`` (sin duracion expresa el DAR 7.5
  fija siempre "por el turno"), ``proximo_turno`` o ``permanente``. Lo lee
  ``Game.fuerza_efectiva``; se pierde al salir del juego y sobrevive a los
  movimientos dentro del juego.
* La Fuerza efectiva nunca es negativa (se acumula la suma literal de
  modificadores; solo la lectura se acota en 0).
* ``marca_justos`` (E.MARCAJUSTOS): este turno toda ganancia de Fuerza por
  efecto es ``min(2X, 4)`` y cualquier otra modificacion por efecto se bloquea.
  Las continuas (auras) no se ven afectadas. Aplicacion efectiva = CP-089.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, CardInst, CardType, TP, Zone, colocar, definicion_libre, eventos,
    partida, relleno,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1


def def_fuerza(g, minimo=3):
    for d in DB.all():
        if (d.tipo is CardType.ALIADO and d.id not in g.habilidades
                and d.fuerza is not None and d.fuerza >= minimo):
            return d
    # El pool «sin entrada» puede agotarse al completar el catalogo: se usa un
    # Aliado real y se deja INERTE en esta partida (misma idea que
    # `plantilla_cartas.definicion_libre`).
    for d in DB.all():
        if (d.tipo is CardType.ALIADO and d.fuerza is not None
                and d.fuerza >= minimo):
            g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
            g.continuas_declaradas.pop(d.id, None)
            g.restricciones_declaradas.pop(d.id, None)
            return d
    raise AssertionError("sin Aliado de relleno")


def aliado(g, jugador=P0, zona=Zone.LINEA_DEFENSA, minimo=3):
    d = def_fuerza(g, minimo)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def base(g, inst):
    return g.db.get(inst.def_id).fuerza


def mod(g, inst, n, signo="gana", duracion="turno", jugador=P0, **extra):
    return E.aplicar(g, ["modificar_fuerza"], jugador, carta=inst.uid, n=n,
                     signo=signo, duracion=duracion, **extra)


def fin_de_turno(g):
    g.state.expirar_efectos_fin_turno()


def comienzo_turno(g, jugador):
    g.state.expirar_efectos_comienzo_turno(jugador)


class VerboBasico(unittest.TestCase):
    def test_gana_fuerza_la_lee_fuerza_efectiva(self):
        g = partida(3)
        a = aliado(g)
        mod(g, a, 2)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_pierde_fuerza(self):
        g = partida(3)
        a = aliado(g)
        mod(g, a, 2, signo="pierde")
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) - 2)

    def test_sin_duracion_es_por_el_turno(self):
        g = partida(3)
        a = aliado(g)
        E.aplicar(g, ["modificar_fuerza"], P0, carta=a.uid, n=1)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 1)
        fin_de_turno(g)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))

    def test_varias_fuentes_suman(self):
        g = partida(3)
        a = aliado(g)
        mod(g, a, 1)
        mod(g, a, 2)
        mod(g, a, 1, signo="pierde")
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_signo_o_duracion_invalidos_son_error(self):
        g = partida(3)
        a = aliado(g)
        self.assertTrue(mod(g, a, 1, signo="duplica")["errores"])
        self.assertTrue(mod(g, a, 1, duracion="siempre")["errores"])
        self.assertFalse(a.efectos_temporales)

    def test_cantidad_negativa_o_cero_no_cambia_nada(self):
        g = partida(3)
        a = aliado(g)
        mod(g, a, 0)
        mod(g, a, -3)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))
        self.assertFalse(a.efectos_temporales)

    def test_cantidad_dinamica_d_cant(self):
        g = partida(3)
        a = aliado(g)
        aliado(g, P0)
        aliado(g, P0)
        r = E.aplicar(g, ["modificar_fuerza"], P0, carta=a.uid,
                      n={"tipo": "conteo", "filtro": "aliado", "a": "propio"})
        self.assertFalse(r["errores"])
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 3)

    def test_solo_aliados_en_juego(self):
        g = partida(3)
        fuera = aliado(g, zona=Zone.CEMENTERIO)
        d_oro = definicion_libre(g, CardType.ORO)
        oro = CardInst(uid=g.state.nuevo_uid(), def_id=d_oro.id, owner=P0,
                       controller=P0, zona=Zone.RESERVA_ORO,
                       texto_flags=d_oro.texto_flags)
        g.state.jugadores[P0].reserva_oro.append(oro)
        mod(g, fuera, 2)
        mod(g, oro, 2)
        self.assertFalse(fuera.efectos_temporales)
        self.assertFalse(oro.efectos_temporales)

    def test_carta_jugandose_no_es_interactuable(self):
        g = partida(3)
        a = aliado(g)
        a.jugandose = True
        mod(g, a, 2)
        self.assertFalse(a.efectos_temporales)


class Duraciones(unittest.TestCase):
    def test_turno_expira_en_la_fase_final(self):
        g = partida(4)
        a = aliado(g)
        mod(g, a, 2, duracion="turno")
        fin_de_turno(g)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))
        self.assertFalse(a.efectos_temporales)

    def test_proximo_turno_sobrevive_al_fin_de_turno(self):
        g = partida(4)
        a = aliado(g)
        mod(g, a, 2, duracion="proximo_turno", jugador=P0)
        fin_de_turno(g)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_proximo_turno_no_vence_en_el_turno_ajeno(self):
        g = partida(4)
        a = aliado(g)
        mod(g, a, 2, duracion="proximo_turno", jugador=P0)
        comienzo_turno(g, P1)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_proximo_turno_vence_al_comenzar_el_del_beneficiario(self):
        g = partida(4)
        a = aliado(g)
        mod(g, a, 2, duracion="proximo_turno", jugador=P0)
        comienzo_turno(g, P0)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))

    def test_permanente_no_expira(self):
        g = partida(4)
        a = aliado(g)
        mod(g, a, 2, duracion="permanente")
        fin_de_turno(g)
        comienzo_turno(g, P0)
        comienzo_turno(g, P1)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)


class SalidaDelJuego(unittest.TestCase):
    def test_permanente_sobrevive_a_moverse_dentro_del_juego(self):
        g = partida(5)
        a = aliado(g)
        mod(g, a, 2, duracion="permanente")
        g.state.mover(a, Zone.LINEA_ATAQUE)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_se_pierde_al_salir_del_juego(self):
        g = partida(5)
        a = aliado(g)
        mod(g, a, 2, duracion="permanente")
        g.state.mover(a, Zone.CEMENTERIO)
        g.state.mover(a, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))
        self.assertFalse(a.efectos_temporales)

    def test_se_pierde_al_subir_a_la_mano(self):
        g = partida(5)
        a = aliado(g)
        mod(g, a, 3, duracion="permanente")
        g.state.mover(a, Zone.MANO)
        g.state.mover(a, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))

    def test_snapshot_de_salida_conserva_la_fuerza_modificada(self):
        g = partida(5)
        a = aliado(g)
        mod(g, a, 2, duracion="permanente")
        datos = g._capturar_datos_origen(a, a.zona, a.controller)
        self.assertEqual(datos["fuerza_efectiva"], base(g, a) + 2)


class FuerzaNoNegativa(unittest.TestCase):
    def test_la_lectura_nunca_es_negativa(self):
        g = partida(6)
        a = aliado(g)
        mod(g, a, base(g, a) + 5, signo="pierde")
        self.assertEqual(g.fuerza_efectiva(a), 0)

    def test_la_suma_de_modificadores_es_literal(self):
        # DAR Glosario Fuerza: base + modificadores positivos y negativos.
        g = partida(6)
        a = aliado(g)
        mod(g, a, base(g, a) + 5, signo="pierde")
        mod(g, a, base(g, a) + 5, signo="gana")
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))


class ConsultaPura(unittest.TestCase):
    def test_fuerza_efectiva_no_toca_log_ni_estado(self):
        g = partida(7)
        a = aliado(g)
        mod(g, a, 2, duracion="permanente")
        n = len(g.state.log.events)
        efectos = list(a.efectos_temporales)
        for _ in range(3):
            g.fuerza_efectiva(a)
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(a.efectos_temporales, efectos)

    def test_inmunidad_ante_modificar_fuerza_es_pura(self):
        g = partida(7)
        a = aliado(g)
        n = len(g.state.log.events)
        self.assertTrue(E._inmunidad_ante_verbo(g, "modificar_fuerza", a, None))
        self.assertEqual(len(g.state.log.events), n)
        self.assertFalse(a.efectos_temporales)


def _cp089(g):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-089" in repr(e.datos)]


class MarcaDeLosJustos(unittest.TestCase):
    def _marca(self, g, jugador=P0):
        return E.aplicar(g, ["marca_justos"], jugador)

    def test_duplica_la_ganancia(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        mod(g, a, 1)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_tope_de_cuatro_por_vez(self):
        g = partida(8)
        a, b, c = aliado(g), aliado(g), aliado(g)
        self._marca(g)
        mod(g, a, 2)
        mod(g, b, 3)
        mod(g, c, 5)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 4)
        self.assertEqual(g.fuerza_efectiva(b), base(g, b) + 4)
        self.assertEqual(g.fuerza_efectiva(c), base(g, c) + 4)

    def test_aplica_a_ganancias_permanentes(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        mod(g, a, 1, duracion="permanente")
        fin_de_turno(g)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_bloquea_las_perdidas(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        mod(g, a, 2, signo="pierde")
        self.assertEqual(g.fuerza_efectiva(a), base(g, a))
        self.assertTrue(eventos(g, "fuerza_bloqueada_marca_justos"))

    def test_dos_marcas_no_se_acumulan(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        self._marca(g)
        mod(g, a, 1)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 2)

    def test_alcanza_a_ambos_jugadores_y_a_los_que_entran_despues(self):
        g = partida(8)
        a, r = aliado(g, P0), aliado(g, P1)
        self._marca(g)
        tarde = aliado(g, P1)
        for x in (a, r, tarde):
            mod(g, x, 1)
            self.assertEqual(g.fuerza_efectiva(x), base(g, x) + 2)

    def test_solo_dura_el_turno(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        fin_de_turno(g)
        g.state.turno += 1
        mod(g, a, 1)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 1)

    def test_las_continuas_no_se_duplican_ni_se_bloquean(self):
        g = partida(8)
        a = aliado(g)
        colocar(g, P1, 51, Zone.LINEA_DEFENSA)      # Sariel: aura
        con_aura = g.fuerza_efectiva(a)
        self._marca(g)
        self.assertEqual(g.fuerza_efectiva(a), con_aura)
        mod(g, a, 1)
        self.assertEqual(g.fuerza_efectiva(a), con_aura + 2)

    def test_emite_cp089_solo_auditoria_una_vez_por_aplicacion(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        n0 = len(_cp089(g))
        mod(g, a, 1)
        self.assertEqual(len(_cp089(g)), n0 + 1)
        mod(g, a, 2, signo="pierde")
        self.assertEqual(len(_cp089(g)), n0 + 2)
        for e in _cp089(g):
            self.assertTrue(e.datos.get("solo_auditoria"))
            self.assertEqual(e.datos.get("destinatarios"), [])
        for vista in (g.eventos_publicos(), g.eventos_para(0),
                      g.eventos_para(1)):
            self.assertFalse(any(
                x["tipo"] == "criterio_provisional_aplicado"
                and x.get("criterio") == "CP-089" for x in vista))

    def test_no_emite_cp089_si_el_criterio_no_cambia_el_resultado(self):
        g = partida(8)
        a = aliado(g)
        self._marca(g)
        n0 = len(_cp089(g))
        mod(g, a, 4)          # min(8, 4) == 4: igual que sin la Marca
        self.assertEqual(len(_cp089(g)), n0)
        self.assertEqual(g.fuerza_efectiva(a), base(g, a) + 4)

    def test_marca_sin_ganancias_no_emite_aviso(self):
        g = partida(8)
        self._marca(g)
        self.assertEqual(len(_cp089(g)), 0)


if __name__ == "__main__":
    unittest.main()
