"""F4 D.CONVERTIR/D.COSTE: #084 Nimrod.

Un test por cláusula:

* Furia e Imbloqueable (impresas);
* cuando hace daño de combate, puedes Barajarlo en tu Castillo como coste para
  poner en juego una carta de un Cementerio como un Aliado de Fuerza 3 con la
  habilidad concedida «a los jugadores les cuesta un Oro adicional jugar
  Talismanes».

Interpretación de IA (EDE), no ruling oficial. AMB-096: solo Aliados del
Cementerio, porque `poner_en_juego` no admite Talismanes como materia prima.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402
from test_combate_eventos import preparar as preparar_combate  # noqa: E402

P0, P1 = 0, 1
NIMROD = 84
ALIADO = 88            # Aliado sin entrada
ALIADO_ETB = 118       # Furfur: Aliado con ETB (no debe dispararse)
TALISMAN = 106         # Cuarto Sello (Talismán)
CEM_ALIADO = -1       # relleno inerte coste 1


def montar(seed=9800):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    nimrod = colocar(g, P0, NIMROD, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(nimrod)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g, nimrod


class Nimrod084(PlantillaCartas):
    def test_c084_entrada_del_catalogo(self):
        e = self.assert_entrada(NIMROD, completo_carta=True)
        dano = e["programa"][0]
        self.assertEqual(dano["evento"], "dano_combate")
        self.assertTrue(dano["opcional"])
        self.assertEqual(dano["coste"]["accion"], "barajar")
        self.assertTrue(dano["coste"]["fuente"])
        efecto = dano["pasos"][1]
        self.assertEqual(efecto["v"], "poner_en_juego")
        params = efecto["params"]
        self.assertEqual((params["n"], params["alcance"]), (1, "ambos"))
        self.assertEqual(params["filtro"], "aliado")
        self.assertEqual(params["conversion"]["fuerza"], 3)
        cont = params["conversion"]["habilidad"]["modificadores_coste"][0]
        self.assertEqual(cont["aplica"], "jugar")
        self.assertEqual(cont["n"], 1)

    def test_c084_furia_e_imbloqueable_impresas(self):
        from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE
        g, nimrod = montar(9801)
        flags = g.db.get(nimrod.def_id).texto_flags
        self.assertTrue(flags & KW_FURIA)
        self.assertTrue(flags & KW_IMBLOQUEABLE)

    # ------------------------------------------------------------------
    # Disparada
    # ------------------------------------------------------------------
    def test_c084_al_hacer_dano_pone_un_aliado_del_cementerio(self):
        g, nimrod = montar(9802)
        objetivo = colocar(g, P1, CEM_ALIADO, Zone.CEMENTERIO)
        preparar_combate(g, nimrod)
        g._asignar_dano()
        responder(g)
        self.assertIs(nimrod.zona, Zone.CASTILLO)      # coste: se barajó
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(objetivo), 3)

    def test_c084_la_carta_puesta_gana_la_habilidad_concedida(self):
        g, nimrod = montar(9803)
        objetivo = colocar(g, P1, CEM_ALIADO, Zone.CEMENTERIO)
        preparar_combate(g, nimrod)
        g._asignar_dano()
        responder(g)
        talisman = colocar(g, P0, TALISMAN, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        # Al salir del juego la carta, la habilidad concedida se apaga.
        g.state.mover(objetivo, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(g.coste_adicional_total(talisman, P0), 0)

    def test_c084_la_carta_entra_sin_disparar_su_etb(self):
        g, nimrod = montar(9804)
        objetivo = colocar(g, P1, ALIADO_ETB, Zone.CEMENTERIO)
        preparar_combate(g, nimrod)
        g._asignar_dano()
        responder(g)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        etb = [e for e in g.state.log.events
               if e.tipo == "etb_dispara" and e.datos.get("carta") == objetivo.uid]
        self.assertEqual(etb, [])

    def test_c084_es_opcional(self):
        g, nimrod = montar(9805)
        colocar(g, P1, CEM_ALIADO, Zone.CEMENTERIO)
        preparar_combate(g, nimrod)
        g._asignar_dano()
        # La disparada opcional se rechaza eligiendo cero.
        g.aplicar(Action.elegir_cartas(()))
        responder(g)
        self.assertTrue(nimrod.zona.en_juego)

    def test_c084_no_ofrece_talismanes_del_cementerio(self):
        g, nimrod = montar(9806)
        colocar(g, P1, TALISMAN, Zone.CEMENTERIO)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        preparar_combate(g, nimrod)
        g._asignar_dano()
        # Primero la disparada opcional; despues la seleccion del objetivo.
        if g.elecciones[0].parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos)))
        e = g.elecciones[0]
        self.assertEqual(e.clave.split(":")[0], "poner_en_juego")
        por_uid = {c.uid: c for j in g.state.jugadores for z in Zone
                   for c in j.zona(z)}
        numeros = {g.db.get(por_uid[u].def_id).numero for u in e.candidatos}
        self.assertNotIn("106", numeros)
        self.assertIn("088", numeros)
        solo = next(u for u in e.candidatos
                    if g.db.get(por_uid[u].def_id).numero == "088")
        g.aplicar(Action.elegir_cartas((solo,)))
        responder(g)


if __name__ == "__main__":
    unittest.main()
