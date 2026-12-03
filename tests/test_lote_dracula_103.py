"""Lote 103 de la edicion Dracula: #1193 ZAGOVORNIK.

Clausulas:
1. Una vez por turno, busca un Talisman en tu Castillo y ponlo en tu Cementerio.
2. Ese Talisman gana Exhumar y reduce su coste en un Oro hasta un minimo de 1,
   por el turno.
3. Los Aliados oponentes pierden 2 de Fuerza (continua mientras esta en juego).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, eventos_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from myl.engine.game import _declaraciones_restricciones  # noqa: E402

P0, P1 = 0, 1
ZAG = 1193
TAL_2 = 1101          # coste 2, sin Exhumar impresa
TAL_1 = 1012          # coste 1, sin Exhumar impresa
TAL_0 = 1232          # coste 0, sin Exhumar impresa
TAL_SOLO = 1119       # coste 4, solo_coste_impreso
ALIADO = 1152         # Aliado de Fuerza 3


def montar(seed):
    g = partida_dracula(seed)
    zag = colocar_dracula(g, P0, ZAG, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(zag)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, zag


def tope(g, jugador, numero):
    inst = colocar_dracula(g, jugador, numero, Zone.CASTILLO)
    z = g.state.jugadores[jugador].zona(Zone.CASTILLO)
    z.remove(inst)
    z.appendleft(inst)
    return inst


def aliado_limpio(g, jugador, zona=Zone.LINEA_DEFENSA):
    neutralizar_dracula(g, def_de_dracula(ALIADO))
    inst = colocar_dracula(g, jugador, ALIADO, zona)
    g.registrar_habilidades_de(inst)
    return inst


def buscar(g, zag, elegir=(), vaciar=False):
    acc = [a for a in activaciones_dracula(g, zag) if a.objetivo is None]
    if not acc:
        raise AssertionError("la activada de Zagovornik no se ofrece")
    g.aplicar(acc[0])
    responder_dracula(g, elegir=elegir, vaciar=vaciar)


class Zagovornik1193(PlantillaDracula):
    def test_c1193_entrada_del_catalogo(self):
        e = self.assert_entrada(ZAG, completo_carta=True)
        (act,) = e["activadas"]
        self.assertIs(act["una_vez_por_turno"], True)
        self.assertNotIn("momentos", act)
        pasos = act["programa"]
        self.assertEqual([p.get("op") or p.get("v") for p in pasos],
                         ["registro_pasos", "buscar", "registro_pasos",
                          "conceder_keyword", "reducir_coste_jugar"])
        buscar_paso = pasos[1]["params"]
        self.assertEqual(buscar_paso["origen"], "castillo_propio")
        self.assertEqual(buscar_paso["destino"], "cementerio")
        self.assertEqual(buscar_paso["filtro"], "talisman")
        keyword = pasos[3]["params"]
        self.assertEqual(keyword["keyword"], "exhumar")
        self.assertEqual(keyword["duracion"], "turno")
        self.assertEqual(keyword["carta"]["paso"], "talisman_buscado")
        reduccion = pasos[4]["params"]
        self.assertEqual(
            (reduccion["n"], reduccion["minimo"], reduccion["duracion"]),
            (1, 1, "turno"))
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -2}])

    def test_c1193_busca_talisman_y_lo_pone_en_el_cementerio(self):
        g, zag = montar(1039001)
        t = tope(g, P0, TAL_2)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        buscar(g, zag, elegir=[t.uid])
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos_dracula(g, "mostrar_carta"))
        self.assertTrue(eventos_dracula(g, "barajar_castillo"))

    def test_c1193_sin_talismanes_no_mueve_y_baraja(self):
        g, zag = montar(1039002)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        buscar(g, zag)
        resueltos = eventos_dracula(g, "buscar_resuelto")
        self.assertTrue(resueltos)
        self.assertEqual(resueltos[0].datos.get("motivo"), "sin_candidatas")
        self.assertTrue(eventos_dracula(g, "barajar_castillo"))

    def test_c1193_fallo_voluntario_no_concede_nada(self):
        g, zag = montar(1039003)
        t = tope(g, P0, TAL_2)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        buscar(g, zag, vaciar=True)
        self.assertIs(t.zona, Zone.CASTILLO)
        self.assertFalse(tiene_exhumar(t))
        self.assertEqual(g.coste_efectivo(t), 2)

    def test_c1193_solo_busca_en_el_castillo(self):
        g, zag = montar(1039004)
        en_mano = colocar_dracula(g, P0, TAL_1, Zone.MANO)
        en_cementerio = colocar_dracula(g, P0, TAL_2, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        buscar(g, zag)
        self.assertIs(en_mano.zona, Zone.MANO)
        self.assertIs(en_cementerio.zona, Zone.CEMENTERIO)
        self.assertFalse(tiene_exhumar(en_mano))

    def test_c1193_el_buscado_gana_exhumar_y_otro_no(self):
        g, zag = montar(1039005)
        t = tope(g, P0, TAL_2)
        otro = colocar_dracula(g, P0, TAL_1, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertTrue(tiene_exhumar(t))
        self.assertIn(t.uid, [c.uid for c in g.exhumables(P0)])
        self.assertFalse(tiene_exhumar(otro))

    def test_c1193_exhumar_caduca_al_final_del_turno(self):
        g, zag = montar(1039006)
        t = tope(g, P0, TAL_2)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertTrue(tiene_exhumar(t))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(tiene_exhumar(t))

    def test_c1193_reduce_el_coste_uno_con_minimo_uno(self):
        g, zag = montar(1039007)
        t = tope(g, P0, TAL_2)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 1)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        g.state.oro_de_prueba(P0)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == t.uid
                    and a.via_exhumar]
        self.assertEqual(len(acciones), 1)
        g.aplicar(acciones[0])
        responder_dracula(g)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c1193_coste_uno_no_baja_de_uno(self):
        g, zag = montar(1039008)
        t = tope(g, P0, TAL_1)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c1193_coste_cero_no_sube(self):
        g, zag = montar(1039009)
        t = tope(g, P0, TAL_0)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 0)

    def test_c1193_reduccion_solo_a_esa_carta(self):
        g, zag = montar(1039010)
        t = tope(g, P0, TAL_2)
        otro = colocar_dracula(g, P0, TAL_2, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 1)
        self.assertEqual(g.coste_efectivo(otro), 2)

    def test_c1193_reduccion_caduca_al_final_del_turno(self):
        g, zag = montar(1039011)
        t = tope(g, P0, TAL_2)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 1)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.coste_efectivo(t), 2)

    def test_c1193_no_aplica_a_solo_coste_impreso(self):
        g, zag = montar(1039012)
        t = tope(g, P0, TAL_SOLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 4)

    def test_c1193_no_aplica_si_se_prohibe_reducir_costes(self):
        g, zag = montar(1039013)
        t = tope(g, P0, TAL_2)
        d = def_de_dracula(ALIADO)
        g.restricciones_declaradas[d.id] = _declaraciones_restricciones({
            "restricciones": [{
                "clave": "r:no_reducir", "texto": "no reducir costes",
                "objetivo": "jugador", "prohibe": "reducir_costes",
                "alcance": "ambos", "condiciones": []}]})
        guardia = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(guardia)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(g.coste_efectivo(t), 2)

    def test_c1193_continua_resta_dos_a_los_rivales(self):
        g, zag = montar(1039014)
        rival = aliado_limpio(g, P1)
        propio = aliado_limpio(g, P0)
        base_rival = def_de_dracula(ALIADO).fuerza
        base_propio = def_de_dracula(ALIADO).fuerza
        self.assertEqual(g.fuerza_efectiva(rival), max(0, base_rival - 2))
        self.assertEqual(g.fuerza_efectiva(propio), base_propio)

    def test_c1193_continua_cesa_al_salir_del_juego(self):
        g, zag = montar(1039015)
        rival = aliado_limpio(g, P1)
        base = def_de_dracula(ALIADO).fuerza
        self.assertEqual(g.fuerza_efectiva(rival), max(0, base - 2))
        E.destruir(g, P1, carta=zag.uid)
        self.assertIs(zag.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(rival), base)

    def test_c1193_una_vez_por_turno(self):
        g, zag = montar(1039016)
        t = tope(g, P0, TAL_2)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        buscar(g, zag, elegir=[t.uid])
        self.assertEqual(
            [a for a in activaciones_dracula(g, zag) if a.objetivo is None],
            [])
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(
            [a for a in activaciones_dracula(g, zag) if a.objetivo is None])

    def test_c1193_no_se_ofrece_en_la_vigilia_rival(self):
        g, zag = montar(1039017)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(
            [a for a in activaciones_dracula(g, zag, P0)], [])

    def test_c1193_se_ofrece_en_la_guerra(self):
        g, zag = montar(1039018)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P0
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertTrue(
            [a for a in activaciones_dracula(g, zag, P0)
             if a.objetivo is None])

    def test_c1193_no_tiene_etb(self):
        g, zag = montar(1039019)
        disparos = [ev.datos.get("carta")
                    for ev in eventos_dracula(g, "etb_dispara")]
        self.assertNotIn(zag.uid, disparos)


if __name__ == "__main__":
    unittest.main()
