"""Oleada 1, D.COSTE: modificadores de coste declarativos (``modcoste.py``).

Fixtures inyectados en ``g.habilidades[def_id]`` (``coste_propio`` y
``modificadores_coste``) sobre definiciones reales sin programa. No toca
``datos/programas/``. Cubre: reducir/aumentar, «por cada», suelo («hasta un
minimo de M»), condiciones, ``prohibe_reducir_costes`` (Mar de Azufre #174),
costes adicionales a quien juega (B2), coste de las cartas EN JUEGO y su efecto
sobre los filtros de coste.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, Zone, colocar, eventos, partida, relleno,
)
from myl.engine import filtros as F  # noqa: E402
from myl.engine.efectos import destruir  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def foto(g):
    st = g.state
    zonas = tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
                  for j in st.jugadores for z in Zone)
    log = tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events)
    return zonas, log, g.rng.getstate(), tuple(g.elecciones)


def carta(g, zona, tipo=CardType.ALIADO, coste=None, *, jugador=0,
          controlador=None):
    """Copia de una definicion real SIN programa, de ``tipo`` y ``coste``."""
    usadas = {c.def_id for j in g.state.jugadores for z in Zone
              for c in j.zona(z)}
    def _sin_etb(x):
        entrada = g.habilidades.get(x.id)
        if not entrada:
            return True
        if any(entrada.get(k) for k in ("modificadores_coste", "coste_propio")):
            return False      # falsearia la medicion del test
        return not any(
            isinstance(p, dict)
            and p.get("evento") in ("etb", "entrada")
            for p in entrada.get("programa") or ())

    candidatas = [
        d for d in DB.all()
        if d.tipo is tipo
        and d.id not in usadas       # una copia distinta por carta del test
        and (coste is None or d.coste_oro == coste)
    ]
    # En la Mano una carta con programa no dispara nada y el test sobrescribe su
    # entrada; en juego se admite una conectada que no dispare al entrar. Si el
    # pool "limpio" se agota (el catalogo conectado crece), se acepta cualquier
    # carta del tipo/coste y, como ultimo recurso, una COPIA de una ya usada: el
    # test mide costes, no la identidad de la definicion.
    preferidas = [
        d for d in candidatas
        if d.id not in g.habilidades or zona is Zone.MANO or _sin_etb(d)
    ]
    if preferidas:
        d = preferidas[0]
    elif candidatas:
        d = candidatas[0]
    else:
        d = next(d for d in DB.all()
                 if d.tipo is tipo
                 and (coste is None or d.coste_oro == coste))
    if controlador is None and zona.en_juego:
        controlador = jugador
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def propio(g, inst, *decls):
    g.habilidades[inst.def_id] = {"coste_propio": list(decls)}


def modif(g, inst, *decls):
    g.habilidades[inst.def_id] = {"modificadores_coste": list(decls)}


def reducir(n=1, **kw):
    return {"clave": "fx:reducir", "efecto": "reducir", "n": n, **kw}


class CostePropio(unittest.TestCase):
    def test_reducir_fijo(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=4)
        propio(g, c, reducir(1))
        self.assertEqual(g.coste_efectivo(c), 3)

    def test_aumentar_propio(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=2)
        propio(g, c, {"clave": "fx:aumentar", "efecto": "aumentar", "n": 2})
        self.assertEqual(g.coste_efectivo(c), 4)

    def test_por_cada_aliado_con_minimo(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={"contar": "aliados_controlados"},
                             minimo=1))
        self.assertEqual(g.coste_efectivo(c), 5)
        for _ in range(2):
            carta(g, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.coste_efectivo(c), 3)
        for _ in range(6):
            carta(g, Zone.LINEA_ATAQUE, coste=1)
        self.assertEqual(g.coste_efectivo(c), 1)        # suelo

    def test_aliados_del_rival_no_cuentan_como_controlados(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={"contar": "aliados_controlados"}))
        carta(g, Zone.LINEA_DEFENSA, coste=1, jugador=1)
        self.assertEqual(g.coste_efectivo(c), 5)

    def test_n_por_contador_multiplica(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=7)
        propio(g, c, reducir(2, por_cada={"contar": "aliados_controlados"},
                             minimo=1))
        carta(g, Zone.LINEA_DEFENSA, coste=1)
        carta(g, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.coste_efectivo(c), 3)

    def test_el_suelo_no_sube_el_coste_por_encima_del_normal(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=1)
        propio(g, c, reducir(1, minimo=2))
        self.assertEqual(g.coste_efectivo(c), 1)

    def test_suelo_cero_permite_coste_cero(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=2)
        propio(g, c, reducir(5, minimo=0))
        self.assertEqual(g.coste_efectivo(c), 0)

    def test_sin_suelo_el_coste_no_baja_de_cero(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=2)
        propio(g, c, reducir(9))
        self.assertEqual(g.coste_efectivo(c), 0)

    def test_condicion_no_controlas_aliados(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=3)
        propio(g, c, reducir(1, condicion={"tipo": "no_controlas", "de": "aliado"}))
        self.assertEqual(g.coste_efectivo(c), 2)
        carta(g, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.coste_efectivo(c), 3)

    def test_condicion_como_maximo_un_aliado(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=3)
        propio(g, c, reducir(1, condicion={
            "tipo": "controlas_como_maximo", "de": "aliado", "n": 1}))
        carta(g, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.coste_efectivo(c), 2)
        carta(g, Zone.LINEA_ATAQUE, coste=1)
        self.assertEqual(g.coste_efectivo(c), 3)

    def test_contador_cartas_en_mano_otras(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={"contar": "mano_otras"}, minimo=1))
        relleno(g, 0, Zone.MANO, 2)
        self.assertEqual(g.coste_efectivo(c), 3)

    def test_contador_oros_mas_que_el_rival(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={"contar": "oros_mas_que_rival"},
                             minimo=1))
        for _ in range(3):
            g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(1)
        self.assertEqual(g.coste_efectivo(c), 3)
        for _ in range(3):
            g.state.oro_de_prueba(1)
        self.assertEqual(g.coste_efectivo(c), 5)      # nunca negativo

    def test_contador_filtro_nombrado(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={
            "contar": "controladas_filtro", "filtro": "coste_2_o_menos"}))
        carta(g, Zone.LINEA_DEFENSA, coste=1)
        carta(g, Zone.LINEA_ATAQUE, coste=4)
        self.assertEqual(g.coste_efectivo(c), 4)

    def test_contador_desconocido_no_se_aplica_y_queda_registrado(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={"contar": "inventado"}))
        self.assertEqual(g.coste_efectivo(c), 5)

    def test_coste_efectivo_es_una_consulta_pura(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        propio(g, c, reducir(1, por_cada={"contar": "inventado"}),
               reducir(1, condicion={"tipo": "raro"}))
        antes = foto(g)
        for _ in range(3):
            g.coste_efectivo(c)
        self.assertEqual(foto(g), antes)

    def test_mar_de_azufre_anula_la_reduccion_pero_no_el_aumento(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=4)
        propio(g, c, reducir(2),
               {"clave": "fx:mas", "efecto": "aumentar", "n": 1})
        self.assertEqual(g.coste_efectivo(c), 3)
        colocar(g, 1, 174, Zone.LINEA_APOYO)          # Mar de Azufre #174
        self.assertEqual(g.coste_efectivo(c), 5)

    def test_el_recargo_b2_no_lo_reduce_ninguna_reduccion(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=2)
        propio(g, c, reducir(5, minimo=0))
        c.coste_adicional = 1
        self.assertEqual(g.coste_efectivo(c), 1)

    def test_se_combina_con_coste_mod_de_la_copia(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=5)
        c.coste_mod = -1
        propio(g, c, reducir(1))
        self.assertEqual(g.coste_efectivo(c), 3)

    def test_jugar_la_carta_cobra_el_coste_modificado(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=3)
        propio(g, c, reducir(1, por_cada={"contar": "aliados_controlados"},
                             minimo=1))
        carta(g, Zone.LINEA_DEFENSA, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(2):
            g.state.oro_de_prueba(0)
        self.assertIn(Action.jugar(c.uid), g.acciones_legales(0))
        g.aplicar(Action.jugar(c.uid))
        self.assertIn(c, g.state.jugadores[0].linea_defensa)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 2)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 0)

    def test_no_alcanza_el_oro_con_el_coste_modificado(self):
        g = partida(2)
        c = carta(g, Zone.MANO, coste=3)
        propio(g, c, {"clave": "fx:mas", "efecto": "aumentar", "n": 2})
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(4):
            g.state.oro_de_prueba(0)
        self.assertNotIn(Action.jugar(c.uid), g.acciones_legales(0))
        g.state.oro_de_prueba(0)
        self.assertIn(Action.jugar(c.uid), g.acciones_legales(0))


class ModificadoresContinuos(unittest.TestCase):
    def test_aumento_en_juego_a_las_propias(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        propia = carta(g, Zone.LINEA_ATAQUE, coste=2)
        ajena = carta(g, Zone.LINEA_ATAQUE, coste=2, jugador=1)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias"}})
        self.assertEqual(g.coste_en_juego(propia), 3)
        self.assertEqual(g.coste_en_juego(fuente), 3)   # «tus cartas en juego»
        self.assertEqual(g.coste_en_juego(ajena), 2)

    def test_excluir_fuente(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        otra = carta(g, Zone.LINEA_ATAQUE, coste=2)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias",
                                       "excluir_fuente": True}})
        self.assertEqual(g.coste_en_juego(fuente), 2)
        self.assertEqual(g.coste_en_juego(otra), 3)

    def test_reduccion_en_juego_a_las_oponentes_nunca_baja_de_cero(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=1)
        rival = carta(g, Zone.LINEA_ATAQUE, coste=1, jugador=1)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "reducir", "n": 3,
                          "objetivo": {"quien": "oponentes"}})
        self.assertEqual(g.coste_en_juego(rival), 0)
        self.assertEqual(g.coste_en_juego(fuente), 1)

    def test_filtro_de_tipo_en_el_objetivo(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        totem = carta(g, Zone.LINEA_APOYO, CardType.TOTEM, 2)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias", "tipo": ["totem"]}})
        self.assertEqual(g.coste_en_juego(totem), 3)
        self.assertEqual(g.coste_en_juego(fuente), 2)

    def test_la_fuente_fuera_de_juego_no_modifica_nada(self):
        g = partida(2)
        fuente = carta(g, Zone.MANO, coste=2)
        propia = carta(g, Zone.LINEA_ATAQUE, coste=2)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias"}})
        self.assertEqual(g.coste_en_juego(propia), 2)
        fuente.jugandose = False
        g.state.mover(fuente, Zone.LINEA_DEFENSA, razon="test")
        self.assertEqual(g.coste_en_juego(propia), 3)

    def test_condicion_de_la_fuente(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        propia = carta(g, Zone.LINEA_ATAQUE, coste=2)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias"},
                          "condicion": {"tipo": "controlas_al_menos",
                                        "de": "aliado", "n": 2}})
        self.assertEqual(g.coste_en_juego(propia), 2)
        carta(g, Zone.LINEA_ATAQUE, coste=1)
        self.assertEqual(g.coste_en_juego(propia), 3)

    def test_dos_fuentes_se_suman(self):
        g = partida(2)
        f1 = carta(g, Zone.LINEA_DEFENSA, coste=2)
        f2 = carta(g, Zone.LINEA_DEFENSA, coste=2)
        for f in (f1, f2):
            modif(g, f, {"clave": "fx", "aplica": "en_juego",
                         "efecto": "aumentar", "n": 1,
                         "objetivo": {"quien": "propias"}})
        self.assertEqual(g.coste_en_juego(f1), 4)

    def test_mar_de_azufre_anula_reducciones_en_juego_no_aumentos(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=1)
        rival = carta(g, Zone.LINEA_ATAQUE, coste=3, jugador=1)
        modif(g, fuente,
              {"clave": "r", "aplica": "en_juego", "efecto": "reducir",
               "n": 1, "objetivo": {"quien": "oponentes"}},
              {"clave": "a", "aplica": "en_juego", "efecto": "aumentar",
               "n": 1, "objetivo": {"quien": "propias"}})
        self.assertEqual(g.coste_en_juego(rival), 2)
        colocar(g, 0, 174, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_en_juego(rival), 3)
        self.assertEqual(g.coste_en_juego(fuente), 2)

    def test_un_oro_sin_coste_impreso_no_tiene_coste_que_modificar(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        oro = carta(g, Zone.RESERVA_ORO, CardType.ORO)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias"}})
        self.assertIsNone(g.coste_en_juego(oro))

    def test_los_filtros_de_coste_ven_el_coste_en_juego(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        victima = carta(g, Zone.LINEA_ATAQUE, coste=2)
        f2 = F.filtro_por_nombre("coste_2_o_menos")
        self.assertTrue(f2(g.def_filtrable(victima), F.Contexto()))
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias"}})
        self.assertFalse(f2(g.def_filtrable(victima), F.Contexto()))
        # fuera de juego la definicion es la impresa
        g.state.mover(victima, Zone.CEMENTERIO, razon="test")
        self.assertTrue(f2(g.def_filtrable(victima), F.Contexto()))

    def test_destruir_respeta_el_coste_en_juego(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2, jugador=1)
        victima = carta(g, Zone.LINEA_ATAQUE, coste=2, jugador=1)
        f2 = F.filtro_por_nombre("coste_2_o_menos")
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "propias"}})
        self.assertEqual(destruir(g, 0, 1, f2, a="rival"), [])
        self.assertEqual(victima.zona, Zone.LINEA_ATAQUE)
        g.habilidades.pop(fuente.def_id)
        self.assertEqual(len(destruir(g, 0, 2, f2, a="rival")), 2)

    def test_recargo_a_quien_juega_talismanes(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_APOYO, CardType.TOTEM, 2, jugador=0)
        t_op = carta(g, Zone.MANO, CardType.TALISMAN, 2, jugador=1)
        t_pr = carta(g, Zone.MANO, CardType.TALISMAN, 2, jugador=0)
        a_op = carta(g, Zone.MANO, CardType.ALIADO, 2, jugador=1)
        modif(g, fuente, {"clave": "fx", "aplica": "jugar",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "oponentes",
                                       "tipo": ["talisman"]}})
        self.assertEqual(g.coste_efectivo(t_op, jugador=1), 3)
        self.assertEqual(g.coste_efectivo(t_pr, jugador=0), 2)
        self.assertEqual(g.coste_efectivo(a_op, jugador=1), 2)
        self.assertEqual(g.coste_adicional_total(t_op, 1), 1)

    def test_el_recargo_no_lo_reduce_una_reduccion_propia(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_APOYO, CardType.TOTEM, 2, jugador=0)
        t_op = carta(g, Zone.MANO, CardType.TALISMAN, 2, jugador=1)
        modif(g, fuente, {"clave": "fx", "aplica": "jugar",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "oponentes"}})
        # el Talisman del rival se reduce a 0 y aun asi cuesta el recargo
        t_op_def = t_op.def_id
        g.habilidades[t_op_def] = {"coste_propio": [reducir(9, minimo=0)]}
        self.assertEqual(g.coste_efectivo(t_op, jugador=1), 1)

    def test_el_recargo_se_cobra_al_jugar(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_APOYO, CardType.TOTEM, 2, jugador=0)
        a_op = carta(g, Zone.MANO, CardType.ALIADO, 2, jugador=1)
        modif(g, fuente, {"clave": "fx", "aplica": "jugar",
                          "efecto": "aumentar", "n": 1,
                          "objetivo": {"quien": "oponentes",
                                       "tipo": ["aliado"]}})
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(2):
            g.state.oro_de_prueba(1)
        self.assertNotIn(Action.jugar(a_op.uid), g.acciones_legales(1))
        g.state.oro_de_prueba(1)
        g.aplicar(Action.jugar(a_op.uid))
        self.assertEqual(len(g.state.jugadores[1].oro_pagado), 3)

    def test_consultas_puras(self):
        g = partida(2)
        fuente = carta(g, Zone.LINEA_DEFENSA, coste=2)
        modif(g, fuente, {"clave": "fx", "aplica": "en_juego",
                          "efecto": "aumentar", "n": 1,
                          "por_cada": {"contar": "inventado"},
                          "objetivo": {"quien": "propias"}})
        antes = foto(g)
        g.coste_en_juego(fuente)
        g.def_filtrable(fuente)
        g.coste_efectivo(fuente)
        self.assertEqual(foto(g), antes)


if __name__ == "__main__":
    unittest.main()
