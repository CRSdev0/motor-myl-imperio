"""Lote 65 de la edicion Dracula: #1119 No Mas Magia y #1183 Zhong Kui.

Clausulas de #1119:
1. Solo desde la Mano y pagando su coste impreso; al jugarlo se Destierra.
2. Por el resto del juego, jugar Talismanes o cartas sin pagar su coste cuesta
   un Oro adicional a ambos jugadores (+1 por clausula, no +2).

Clausulas de #1183:
1. Al entrar, busca un Arma o Totem en tu Castillo y lo juega con -1 Oro,
   minimo 0.
2. Al entrar, hasta tu proximo turno, jugar cartas sin pagar su coste, de coste
   0 o Talismanes cuesta un Oro adicional a ambos jugadores.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action  # noqa: E402
from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
NO_MAS_MAGIA = 1119
ZHONG_KUI = 1183
TALISMAN = 1098         # Toque Helado
ALIADO = 1152           # Duque Godofredo, coste 2
TOTEM_2 = 1085          # Manicomio, coste 2
TOTEM_1 = 1048          # Abadia de Carfax, coste 1
ARMA_0 = 1013           # Carruaje Infernal, coste 0


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_habilidad(g, numero, zona):
    carta = colocar_dracula(g, P0, numero, zona)
    g.registrar_habilidades_de(carta)
    return carta


class NoMasMagia1119(PlantillaDracula):
    def test_c1119_entrada_del_catalogo(self):
        e = self.assert_entrada(NO_MAS_MAGIA, completo_carta=True)
        self.assertEqual(e["condicion_jugar"],
                         {"tipo": "fuente_en_zona", "zonas": ["mano"]})
        self.assertTrue(e["solo_coste_impreso"])
        self.assertEqual(e["destino_final"], "destierro")
        paso = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(paso["v"], "modificar_coste")
        self.assertEqual(paso["params"]["duracion"], "permanente")
        self.assertEqual(paso["params"]["ambito"], "ambos")
        self.assertEqual(paso["params"]["jugada"],
                         "talisman_o_sin_pagar_coste")

    def test_c1119_se_juega_y_se_destierra(self):
        g = partida_dracula(1119001)
        carta = con_habilidad(g, NO_MAS_MAGIA, Zone.MANO)
        jugar_dracula(g, carta)
        responder_dracula(g)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        mods = g.state.costes_adicionales_temporales
        self.assertTrue(any(m.get("permanente") for m in mods))

    def test_c1119_talisman_pagando_cuesta_uno_mas(self):
        g = partida_dracula(1119002)
        con_habilidad(g, NO_MAS_MAGIA, Zone.MANO)
        jugar_dracula(g, g.state.jugadores[P0].mano[-1])
        responder_dracula(g)
        talisman = poner(g, P0, TALISMAN, Zone.MANO)
        self.assertEqual(
            g.coste_adicional_total(talisman, P0, sin_pagar_coste=False), 1)

    def test_c1119_talisman_gratis_suma_uno_no_dos(self):
        g = partida_dracula(1119003)
        con_habilidad(g, NO_MAS_MAGIA, Zone.MANO)
        jugar_dracula(g, g.state.jugadores[P0].mano[-1])
        responder_dracula(g)
        talisman = poner(g, P0, TALISMAN, Zone.MANO)
        self.assertEqual(
            g.coste_adicional_total(talisman, P0, sin_pagar_coste=True), 1)

    def test_c1119_aliado_pagando_no_suma_y_gratis_suma_uno(self):
        g = partida_dracula(1119004)
        con_habilidad(g, NO_MAS_MAGIA, Zone.MANO)
        jugar_dracula(g, g.state.jugadores[P0].mano[-1])
        responder_dracula(g)
        aliado = poner(g, P0, ALIADO, Zone.MANO)
        self.assertEqual(
            g.coste_adicional_total(aliado, P0, sin_pagar_coste=False), 0)
        self.assertEqual(
            g.coste_adicional_total(aliado, P0, sin_pagar_coste=True), 1)

    def test_c1119_es_global_para_ambos_jugadores(self):
        g = partida_dracula(1119005)
        con_habilidad(g, NO_MAS_MAGIA, Zone.MANO)
        jugar_dracula(g, g.state.jugadores[P0].mano[-1])
        responder_dracula(g)
        talisman_rival = poner(g, P1, TALISMAN, Zone.MANO)
        self.assertEqual(
            g.coste_adicional_total(talisman_rival, P1,
                                    sin_pagar_coste=False), 1)

    def test_c1119_permanece_en_turnos_posteriores(self):
        g = partida_dracula(1119006)
        con_habilidad(g, NO_MAS_MAGIA, Zone.MANO)
        jugar_dracula(g, g.state.jugadores[P0].mano[-1])
        responder_dracula(g)
        talisman = poner(g, P0, TALISMAN, Zone.MANO)
        g.state.turno = 8
        self.assertEqual(
            g.coste_adicional_total(talisman, P0, sin_pagar_coste=False), 1)

    def test_c1119_no_se_puede_jugar_desde_cementerio(self):
        g = partida_dracula(1119007)
        carta = con_habilidad(g, NO_MAS_MAGIA, Zone.CEMENTERIO)
        ok, _ = g.puede_jugar_carta(P0, carta)
        self.assertFalse(ok)
        ok, _ = g.puede_jugar_por_efecto(
            P0, carta, sin_pagar_coste_impreso=True)
        self.assertFalse(ok)


class ZhongKui1183(PlantillaDracula):
    def test_c1183_entrada_del_catalogo(self):
        e = self.assert_entrada(ZHONG_KUI, completo_carta=True)
        self.assertEqual(len(e["programa"]), 2)
        disparos = {d["clave"]: d for d in e["programa"]}
        self.assertEqual(set(disparos), {"etb:zhong_kui_recarga", "etb:zhong_kui_busca"})
        recarga = disparos["etb:zhong_kui_recarga"]
        busqueda = disparos["etb:zhong_kui_busca"]
        for disparo in (recarga, busqueda):
            self.assertEqual(set(disparo), {"evento", "clave", "op", "pasos"})
            self.assertEqual((disparo["evento"], disparo["op"]), ("etb", "secuencia"))
            self.assertEqual(len(disparo["pasos"]), 1)
        (rec,) = recarga["pasos"]
        (bus,) = busqueda["pasos"]
        self.assertEqual((rec["v"], bus["v"]), ("modificar_coste", "buscar"))
        mod = rec["params"]
        self.assertEqual(mod, {"tipo": "*", "n": 1, "ambito": "ambos", "aplica": "jugar",
                              "duracion": "proximo_turno_propio", "jugada": "sin_pagar_coste_o_coste_0_o_talisman"})
        self.assertEqual(mod["duracion"], "proximo_turno_propio")
        self.assertEqual(mod["ambito"], "ambos")
        self.assertEqual(
            mod["jugada"],
            "sin_pagar_coste_o_coste_0_o_talisman")
        buscar = bus["params"]
        self.assertEqual(buscar, {"n": 1, "origen": "castillo_propio", "destino": "jugar",
                                 "filtro": "arma_o_totem", "autorizar_jugar_desde_origen": True,
                                 "reduccion_coste": {"cantidad": 1, "minimo": 0}})
        self.assertEqual(buscar["destino"], "jugar")
        self.assertEqual(buscar["filtro"], "arma_o_totem")
        self.assertEqual(buscar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})

    def test_c1183_busca_y_juega_totem_coste_2(self):
        g = partida_dracula(1183001)
        zhong = con_habilidad(g, ZHONG_KUI, Zone.LINEA_DEFENSA)
        totem = poner(g, P0, TOTEM_2, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(zhong)
        responder_dracula(g)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        pagos = [e for e in g.state.log.events if e.tipo == "coste_pagado"
                 and e.datos.get("carta") == totem.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [1])

    def _ordenar_zhong(self, g, primero):
        # Only the existing arbiter's legal order; never edit trigger queues.
        if (g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores"):
            p = g.elecciones[0]
            self.assertEqual(p.jugador, P0)
            self.assertEqual(len(p.candidatos), 2)
            self.assertEqual(p.minimo, 2)
            g.aplicar(Action.elegir_cartas(tuple(p.candidatos)))
        self.assertTrue(g.elecciones)
        p = g.elecciones[0]
        self.assertEqual((p.tipo.value, p.jugador), ("orden", P0))
        self.assertEqual(len(p.candidatos), 2)
        tokens = {}
        for k in ("recarga", "busca"):
            coincidencias = [u for u in p.candidatos if ("etb:zhong_kui_" + k) in p.orden_etiquetas[u]]
            self.assertEqual(len(coincidencias), 1)
            tokens[k] = coincidencias[0]
        self.assertNotEqual(tokens["recarga"], tokens["busca"])
        for k in (primero, "busca" if primero == "recarga" else "recarga"):
            acc = Action.elegir_orden(tokens[k])
            self.assertIn(acc, g.acciones_legales(P0))
            g.aplicar(acc)

    def test_c1183_carta_de_coste_0_recibe_el_recargo(self):
        g = partida_dracula(1183002)
        zhong = con_habilidad(g, ZHONG_KUI, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA_0, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(zhong)
        self._ordenar_zhong(g, "recarga")
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        pagos = [e for e in g.state.log.events if e.tipo == "coste_pagado"
                 and e.datos.get("carta") == arma.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [1])

    def test_c1183_coste_0_si_ordena_buscar_antes_de_recarga(self):
        g = partida_dracula(1183005)
        zhong = con_habilidad(g, ZHONG_KUI, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA_0, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)
        g._registrar_y_disparar_etb(zhong)
        self._ordenar_zhong(g, "busca")
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        pagos = [e.datos["coste"] for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == arma.uid]
        self.assertEqual(sum(pagos), 0)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 0)
        talisman = poner(g, P1, TALISMAN, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P1, sin_pagar_coste=False), 1)

    def test_c1183_recargo_global_y_por_tipo(self):
        g = partida_dracula(1183003)
        zhong = con_habilidad(g, ZHONG_KUI, Zone.LINEA_DEFENSA)
        poner(g, P0, TOTEM_1, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(zhong)
        responder_dracula(g)
        talisman = poner(g, P1, TALISMAN, Zone.MANO)
        aliado = poner(g, P1, ALIADO, Zone.MANO)
        self.assertEqual(
            g.coste_adicional_total(talisman, P1, sin_pagar_coste=False), 1)
        self.assertEqual(
            g.coste_adicional_total(aliado, P1, sin_pagar_coste=False), 0)
        self.assertEqual(
            g.coste_adicional_total(aliado, P1, sin_pagar_coste=True), 1)

    def test_c1183_caduca_al_comenzar_tu_proximo_turno(self):
        g = partida_dracula(1183004)
        zhong = con_habilidad(g, ZHONG_KUI, Zone.LINEA_DEFENSA)
        poner(g, P0, TOTEM_1, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(zhong)
        responder_dracula(g)
        talisman = poner(g, P0, TALISMAN, Zone.MANO)
        g.state.turno = 2
        self.assertEqual(
            g.coste_adicional_total(talisman, P0, sin_pagar_coste=False), 1)
        g.state.turno = 3
        self.assertEqual(
            g.coste_adicional_total(talisman, P0, sin_pagar_coste=False), 0)


if __name__ == "__main__":
    unittest.main()
