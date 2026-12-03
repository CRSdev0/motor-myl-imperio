"""F4: Talismanes con solo `destino_final` o `inmunidades` declarados.

Politica (ver ``Documentacion/jugabilidad/F4_ecl012.md``, Parte 2):

  * Una entrada de Talisman puede declarar, a nivel de carta y sin
    `resolucion_talisman`, la clausula «Al jugarlo, Destierralo»
    (`destino_final: "destierro"`) y/o «No puede ser Anulado»
    (`inmunidades: ["anular"]`). El cargador la conserva (consultas e
    inmunidades), pero SIN `resolucion_talisman` la carta NO es jugable: se
    trata exactamente como hoy (no se ofrece y `jugar` lanza GameError), asi que
    nunca hay una jugada con un efecto falso.
  * Cuando mas adelante se conecte su resolucion, `destino_final` declarado a
    nivel de carta rige como valor por defecto de la resolucion; una
    contradiccion entre ambos niveles se rechaza.
  * Valores invalidos, o declarar estos campos en una carta que no es Talisman,
    son un error del catalogo (no se tragan).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, RAIZ, PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)
from myl.engine import Action, GameError  # noqa: E402
from myl.engine import catalogo  # noqa: E402
from myl.engine import game as game_mod  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def con_fragmento(cartas: dict):
    """Directorio temporal con `_comun.json` + un fragmento `zz.json`."""
    d = tempfile.mkdtemp(prefix="frag_parcial_")
    shutil.copy(os.path.join(catalogo.DIR_PROGRAMAS, "_comun.json"), d)
    with open(os.path.join(d, "zz.json"), "w", encoding="utf-8") as fh:
        json.dump({"cartas": cartas}, fh)
    return d


def cargar_con(cartas: dict):
    d = con_fragmento(cartas)
    previo = game_mod.RUTA_PROGRAMAS
    game_mod.RUTA_PROGRAMAS = d
    try:
        return game_mod._cargar_programas(DB)
    finally:
        game_mod.RUTA_PROGRAMAS = previo
        shutil.rmtree(d, ignore_errors=True)


NUM_TALISMAN = "0254"   # Fision Nuclear (Talisman real, sin entrada propia aqui)


def entrada_parcial(**extra):
    return {"nombre": "Fision Nuclear", "texto": "x", "completo": False,
            "completo_carta": False, "pendiente": "parcial", **extra}


class CargadorParcial(unittest.TestCase):
    def test_destino_final_solo_se_carga(self):
        hab = cargar_con({NUM_TALISMAN: entrada_parcial(
            destino_final="destierro")})
        self.assertEqual(hab[def_de(254).id]["destino_final"], "destierro")

    def test_inmunidades_solas_se_cargan(self):
        hab = cargar_con({"0275": entrada_parcial(inmunidades=["anular"])})
        self.assertEqual(hab[def_de(275).id]["inmunidades"], ["anular"])

    def test_destino_final_invalido_es_error_de_catalogo(self):
        with self.assertRaises(GameError):
            cargar_con({NUM_TALISMAN: entrada_parcial(destino_final="mano")})

    def test_inmunidades_invalidas_son_error_de_catalogo(self):
        for malas in (["otra"], "anular", [3]):
            with self.assertRaises(GameError, msg=repr(malas)):
                cargar_con({"0275": entrada_parcial(inmunidades=malas)})

    def test_carta_que_no_es_talisman_no_puede_declararlos(self):
        aliado = next(d for d in DB.all() if d.tipo.value == "Aliado"
                      and d.numero.lstrip("0") not in
                      {str(k).lstrip("0") for k in partida().habilidades})
        with self.assertRaises(GameError):
            cargar_con({aliado.numero: entrada_parcial(
                destino_final="destierro")})

    def test_entrada_vacia_sigue_descartada(self):
        hab = cargar_con({NUM_TALISMAN: entrada_parcial()})
        self.assertNotIn(def_de(254).id, hab)


class SinResolucionNoEsJugable(PlantillaCartas):
    def _preparar(self, **decl):
        g = partida(31)
        d = def_de(254)
        g.habilidades[d.id] = entrada_parcial(**decl)
        t = colocar(g, 0, 254, Zone.MANO)
        for _ in range(d.coste_oro or 0):
            g.state.oro_de_prueba(0)
        g.state.tp = TP.VIGILIA_LIBRE
        return g, t

    def test_no_se_ofrece_ni_se_puede_jugar(self):
        for decl in ({"destino_final": "destierro"},
                     {"inmunidades": ["anular"]},
                     {"destino_final": "destierro", "inmunidades": ["anular"]}):
            g, t = self._preparar(**decl)
            self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(0))
            antes = (len(g.state.log.events), t.zona)
            with self.assertRaises(GameError):
                g.aplicar(Action.jugar(t.uid))
            self.assertEqual((len(g.state.log.events), t.zona), antes)
            self.assertFalse(t.jugandose)

    def test_las_declaraciones_se_pueden_consultar(self):
        g, t = self._preparar(destino_final="destierro", inmunidades=["anular"])
        destino_si_anulado, inmun = g._declaracion_anulacion(t)
        self.assertEqual(inmun, frozenset({"anular"}))
        self.assertEqual(g.destino_final_declarado(t), "destierro")

    def test_sin_declaracion_el_destino_declarado_es_none(self):
        g, t = self._preparar(inmunidades=["anular"])
        self.assertIsNone(g.destino_final_declarado(t))


class ConResolucionConectada(PlantillaCartas):
    def _jugar(self, decl_carta, decl_res=None):
        g = partida(32)
        g.primer_turno = False
        d = def_de(254)
        res = {"objetivos_declaracion": [],
               "programa": [{"v": "robar", "params": {"n": 1}}],
               **(decl_res or {})}
        g.habilidades[d.id] = entrada_parcial(
            resolucion_talisman=res, **decl_carta)
        t = colocar(g, 0, 254, Zone.MANO)
        for _ in range(d.coste_oro or 0):
            g.state.oro_de_prueba(0)
        relleno(g, 0, Zone.CASTILLO, 3)
        g.state.tp = TP.VIGILIA_LIBRE
        return g, t

    def test_destino_final_de_carta_rige_si_la_resolucion_no_lo_dice(self):
        g, t = self._jugar({"destino_final": "destierro"})
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_sin_declaracion_el_destino_es_cementerio(self):
        g, t = self._jugar({})
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_coincidir_en_ambos_niveles_es_valido(self):
        g, t = self._jugar({"destino_final": "destierro"},
                           {"destino_final": "destierro"})
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_contradiccion_entre_niveles_se_rechaza_sin_mutar(self):
        g, t = self._jugar({"destino_final": "destierro"},
                           {"destino_final": "cementerio"})
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main(verbosity=1)
