"""Lote 115 de la edicion Dracula: #1015 MORDIDA DE VAMPIRO.

Clausulas (texto impreso):
1. Al jugarlo se destierra.
2. Baraja o Destierra una carta de coste 2 o menos (en juego).
3. Busca UNA copia de esa carta en un Castillo y la destierra.
4. Destierra una carta del fondo de un Castillo mas una adicional por cada
   otra Mordida de Vampiro en tu Destierro.

El controlador elige en el Paso A (CP-081): los cuatro modos combinan el modo
de la clausula 2 (Barajar/Destierra) con el Castillo de la clausula 4
(propio/rival). La clausula 3 busca en cualquiera de los dos Castillos
(precedente #1195: «un Castillo o Cementerio» con `origenes`).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
MORDIDA = 1015
VICTIMA = 1189      # Vukodlak: Aliado de coste 1
VICTIMA_3 = 1003    # Balaur: Aliado de coste 3
VICTIMA_REPRINT = 1007  # Lady Mina Harker: Aliado de coste 2
REPRINT = 1026      # Lady Mina Harker (misma carta): copia por NOMBRE


def montar(seed, *, otras=0, fondo_p0=5, fondo_p1=5, copias_p0=0,
           copias_p1=0, victima=VICTIMA, victima_en=P0,
           copia_def=None):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    excl = (MORDIDA, victima)
    relleno_dracula(g, P0, Zone.CASTILLO, fondo_p0, excluir=excl)
    relleno_dracula(g, P1, Zone.CASTILLO, fondo_p1, excluir=excl)
    v = colocar_dracula(g, victima_en, victima, Zone.LINEA_DEFENSA)
    copias = []
    for _ in range(copias_p0):
        c = relleno_dracula(g, P0, Zone.CASTILLO, 1, excluir=excl)[0]
        c.def_id = (def_de_dracula(copia_def).id
                    if copia_def is not None else v.def_id)
        copias.append(c)
    for _ in range(copias_p1):
        c = relleno_dracula(g, P1, Zone.CASTILLO, 1, excluir=excl)[0]
        c.def_id = (def_de_dracula(copia_def).id
                    if copia_def is not None else v.def_id)
        copias.append(c)
    for _ in range(otras):
        colocar_dracula(g, P0, MORDIDA, Zone.DESTIERRO)
    m = colocar_dracula(g, P0, MORDIDA, Zone.MANO)
    return g, m, v, copias


def resolver(g, m, modo, *, elegir=()):
    jugar_dracula(g, m)
    responder_dracula(g, opcion=modo, elegir=elegir)


def cast(g, j):
    return list(g.state.jugadores[j].castillo)


def des(g, j):
    return list(g.state.jugadores[j].destierro)


class MordidaDeVampiro1015(PlantillaDracula):
    def test_c1015_entrada_del_catalogo(self):
        e = self.assert_entrada(1015, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        modos = {m["id"]: m["programa"] for m in res["modos_declaracion"]}
        self.assertEqual(list(modos), ["barajar_propio", "barajar_rival",
                                       "desterrar_propio", "desterrar_rival"])
        for modo, programa in modos.items():
            self.assertEqual([p.get("v") or p.get("op") for p in programa],
                             ["registro_pasos", "barajar"
                              if modo.startswith("barajar") else "desterrar",
                              "registro_pasos", "buscar", "desterrar"])
            self.assertEqual(programa[3]["params"]["nombre_de_paso"],
                             {"paso": "mordida_carta"})
            self.assertEqual(
                programa[4]["params"]["a"],
                "controlador" if modo.endswith("propio") else "rival")
            self.assertEqual(
                programa[4]["params"]["n"]["filtro"],
                "copia_de_mordida_de_vampiro")

    # --- clausula 1: se destierra --------------------------------------
    def test_c1015_se_destierra_en_los_cuatro_modos(self):
        for modo in ("barajar_propio", "barajar_rival",
                     "desterrar_propio", "desterrar_rival"):
            g, m, _v, _c = montar(115001)
            resolver(g, m, modo)
            self.assertIs(m.zona, Zone.DESTIERRO, modo)

    # --- clausula 2: Baraja o Destierra una carta de coste 2 o menos ----
    def test_c1015_modo_desterrar_manda_la_victima_a_destierro(self):
        g, m, v, _c = montar(115002)
        resolver(g, m, "desterrar_rival")
        self.assertIs(v.zona, Zone.DESTIERRO)

    def test_c1015_modo_barajar_manda_la_victima_al_castillo(self):
        # Una segunda copia en el castillo propio: la busqueda (c) destierra
        # ESA copia y deja la carta barajada en el Castillo.
        g, m, v, copias = montar(115003, copias_p0=1)
        resolver(g, m, "barajar_rival", elegir=[copias[0].uid])
        self.assertIs(v.zona, Zone.CASTILLO)
        self.assertIn(v.uid, [c.uid for c in cast(g, P0)])
        self.assertIs(copias[0].zona, Zone.DESTIERRO)

    def test_c1015_elige_entre_dos_candidatas(self):
        g = partida_dracula(115004)
        g.state.turno = 5
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        relleno_dracula(g, P0, Zone.CASTILLO, 5, excluir=(MORDIDA,))
        relleno_dracula(g, P1, Zone.CASTILLO, 5, excluir=(MORDIDA,))
        v1 = colocar_dracula(g, P0, VICTIMA, Zone.LINEA_DEFENSA)
        v2 = colocar_dracula(g, P0, VICTIMA, Zone.LINEA_DEFENSA)
        m = colocar_dracula(g, P0, MORDIDA, Zone.MANO)
        resolver(g, m, "desterrar_propio", elegir=[v2.uid])
        self.assertIs(v1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(v2.zona, Zone.DESTIERRO)

    def test_c1015_una_carta_de_coste_3_no_es_candidata(self):
        g, m, v3, _c = montar(115005, victima=VICTIMA_3)
        resolver(g, m, "desterrar_propio")
        self.assertIs(v3.zona, Zone.LINEA_DEFENSA)
        # la clausula (d) sigue resolviendose (1 carta del fondo)
        self.assertEqual(len(des(g, P0)), 2)

    def test_c1015_victima_del_rival(self):
        g, m, v, _c = montar(115006, victima_en=P1)
        resolver(g, m, "desterrar_rival")
        self.assertIs(v.zona, Zone.DESTIERRO)
        self.assertIn(v.uid, [c.uid for c in des(g, P1)])

    # --- clausula 3: busca UNA copia y la destierra ---------------------
    def test_c1015_copia_una_sola_de_varias(self):
        g, m, _v, copias = montar(115007, copias_p0=3)
        resolver(g, m, "desterrar_rival", elegir=[copias[1].uid])
        self.assertIs(copias[1].zona, Zone.DESTIERRO)
        self.assertEqual([c.zona for c in copias].count(Zone.CASTILLO), 2)

    def test_c1015_copia_por_nombre_con_reimpresion(self):
        g, m, v, copias = montar(115008, victima=VICTIMA_REPRINT,
                                 copia_def=REPRINT, copias_p0=1)
        copy = copias[0]
        self.assertEqual(copy.def_id, def_de_dracula(REPRINT).id)
        resolver(g, m, "desterrar_rival", elegir=[copy.uid])
        self.assertIs(copy.zona, Zone.DESTIERRO)
        self.assertIs(v.zona, Zone.DESTIERRO)

    def test_c1015_barajar_sin_otra_copia_no_destierra_la_barajada(self):
        # Tras Barajar, la propia carta queda en el Castillo: NO es una copia
        # de si misma y no puede ser el objetivo de (c). Con «barajar_rival»
        # la clausula (d) toma del Castillo rival, asi que la barajada sigue
        # en el Castillo propio de forma determinista.
        g, m, v, _c = montar(115013, copias_p0=0)
        jugar_dracula(g, m)
        g.aplicar(Action.elegir_opcion("barajar_rival"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        self.assertEqual(list(g.elecciones), [])
        self.assertIs(v.zona, Zone.CASTILLO)
        self.assertEqual(len(des(g, P0)), 1)

    def test_c1015_la_barajada_no_se_ofrece_como_copia(self):
        g, m, v, copias = montar(115015, copias_p0=1)
        jugar_dracula(g, m)
        g.aplicar(Action.elegir_opcion("barajar_rival"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        elec = g.elecciones[0]
        self.assertNotIn(v.uid, elec.candidatos)
        self.assertIn(copias[0].uid, elec.candidatos)
        g.aplicar(Action.elegir_cartas((copias[0].uid,)))
        self.assertIs(v.zona, Zone.CASTILLO)
        self.assertIs(copias[0].zona, Zone.DESTIERRO)

    def test_c1015_barajar_puede_tomar_una_carta_del_rival(self):
        # "una carta" sin "tu": puede ser del rival; Barajar la manda al
        # Castillo de su dueno.
        g, m, v, _c = montar(115016, victima_en=P1, otras=0)
        resolver(g, m, "barajar_rival")
        self.assertIs(v.zona, Zone.CASTILLO)
        self.assertIn(v.uid, [c.uid for c in cast(g, P1)])

    def test_c1015_la_copia_puede_estar_en_el_castillo_rival(self):
        g, m, v, copias = montar(115014, copias_p1=1)
        jugar_dracula(g, m)
        # modo del Paso A
        g.aplicar(Action.elegir_opcion("desterrar_rival"))
        # (c) pregunta que Castillo buscar: elegir el rival
        origen = g.elecciones[0]
        self.assertEqual(origen.tipo.value, "opcion")
        self.assertIn("castillo_rival", origen.opciones)
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        responder_dracula(g, elegir=[copias[0].uid])
        self.assertIs(copias[0].zona, Zone.DESTIERRO)
        self.assertIn(copias[0].uid, [c.uid for c in des(g, P1)])

    def test_c1015_sin_copia_la_clausula_no_hace_nada(self):
        g, m, v, _c = montar(115009, copias_p0=0)
        resolver(g, m, "desterrar_propio")
        self.assertIs(v.zona, Zone.DESTIERRO)
        # (d) exilia 1 del fondo y la Mordida queda en Destierro
        self.assertEqual(len(des(g, P0)), 3)

    # --- clausula 4: fondo + una por cada otra Mordida ------------------
    def test_c1015_fondo_una_sin_otras(self):
        g, m, _v, _c = montar(115010, otras=0, fondo_p0=5)
        resolver(g, m, "desterrar_propio")
        # victima + 1 del fondo + la propia Mordida
        self.assertEqual(len(cast(g, P0)), 5 - 1)
        self.assertEqual(len(des(g, P0)), 3)

    def test_c1015_fondo_una_mas_por_cada_otra(self):
        g, m, _v, _c = montar(115011, otras=2, fondo_p0=5)
        resolver(g, m, "desterrar_propio")
        self.assertEqual(len(cast(g, P0)), 5 - 3)
        self.assertEqual(len(des(g, P0)), 2 + 1 + 3 + 1)

    def test_c1015_el_castillo_del_fondo_es_el_del_modo(self):
        g, m, _v, _c = montar(115012, otras=1, fondo_p0=5, fondo_p1=5)
        resolver(g, m, "desterrar_rival")
        self.assertEqual(len(cast(g, P0)), 5)
        self.assertEqual(len(cast(g, P1)), 5 - 2)


if __name__ == "__main__":
    unittest.main()
