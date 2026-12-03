"""Lote 68 de la edicion Dracula: #1046 SOMBRA ETEREA.

Clausulas:
1. Puedes jugarla al comienzo de cualquier Fase.
2. Nombra una carta; las habilidades ACTIVADAS de las cartas con ese nombre no
   pueden utilizarse por el turno (ambos jugadores).
3. Muestra del tope de tu Castillo hasta una carta del mismo tipo que la
   nombrada y ponla en tu mano.
"""

from __future__ import annotations

import dataclasses
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardDb, CardType, PlantillaDracula, Zone, colocar_dracula,
    def_de_dracula, eventos_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
SOMBRA = 1046
TOTEM = 1048            # Abadia de Carfax
ALIADO = 1152           # Duque Godofredo
WHITE_WORM = 1037
SEWARD = 1036           # Dr. Jack Seward: ETB + activada


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def jugar_sombra(g, nombre, seed):
    g = partida_dracula(seed)
    sombra = colocar_dracula(g, P0, SOMBRA, Zone.MANO)
    jugar_dracula(g, sombra)
    responder_dracula(g, opcion=nombre)
    return g, sombra


class SombraEterea1046(PlantillaDracula):
    def test_c1046_entrada_del_catalogo(self):
        e = self.assert_entrada(SOMBRA, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["cualquier_fase"])
        pasos = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in pasos], ["nombrar", "mostrar"])
        nombrar = pasos[0]["params"]
        self.assertTrue(nombrar["prohibe_activar"])
        self.assertEqual(nombrar["duracion"], "turno")
        self.assertEqual(pasos[1]["params"]["filtro"], "tipo_nombrado")
        self.assertEqual(pasos[1]["params"]["destino"], "mano")

    def test_c1046_nombra_y_muestra_carta_del_mismo_tipo(self):
        g = partida_dracula(1046001)
        sombra = colocar_dracula(g, P0, SOMBRA, Zone.MANO)
        totem = poner(g, P0, TOTEM, Zone.CASTILLO)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        jugar_dracula(g, sombra)
        responder_dracula(g, opcion="DUQUE GODOFREDO")
        self.assertIs(sombra.zona, Zone.CEMENTERIO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[P0].mano, [aliado])
        self.assertEqual(
            g.state.activaciones_prohibidas_por_nombre[0]["nombre"],
            "DUQUE GODOFREDO")

    def test_c1046_bloquea_habilidades_activadas_del_nombre(self):
        g, _ = jugar_sombra(None, "WHITE WORM", 1046002)
        white = colocar_dracula(g, P1, WHITE_WORM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(white)
        self.assertFalse(g.puede_activar_habilidad(
            white, "activada:white_worm_convierte_en_oro")[0])
        self.assertFalse([
            a for a in g.acciones_legales(P1)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == white.uid])

    def test_c1046_no_bloquea_habilidades_disparadas(self):
        g = partida_dracula(1046003)
        sombra = colocar_dracula(g, P0, SOMBRA, Zone.MANO)
        jugar_dracula(g, sombra)
        responder_dracula(g, opcion="DR. JACK SEWARD")
        poner(g, P1, 1013, Zone.LINEA_APOYO)   # Arma: activa el ETB
        seward = colocar_dracula(g, P1, SEWARD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(seward)
        g._registrar_y_disparar_etb(seward)
        disparos = eventos_dracula(g, "etb_dispara")
        self.assertTrue(disparos)
        self.assertFalse(disparos[-1].datos.get("suprimida"))
        self.assertFalse(g.puede_activar_habilidad(
            seward, "activada:seward_oro_armas_o_reparte")[0])

    def test_c1046_caduca_al_cambiar_de_turno(self):
        g, _ = jugar_sombra(None, "WHITE WORM", 1046004)
        white = colocar_dracula(g, P1, WHITE_WORM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(white)
        self.assertFalse(g.puede_activar_habilidad(
            white, "activada:white_worm_convierte_en_oro")[0])
        g._avanzar_turno()
        self.assertTrue(g.puede_activar_habilidad(
            white, "activada:white_worm_convierte_en_oro")[0])

    def test_c1046_sin_carta_del_tipo_no_mueve_nada(self):
        g = partida_dracula(1046005)
        sombra = colocar_dracula(g, P0, SOMBRA, Zone.MANO)
        poner(g, P0, TOTEM, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5, tipo=CardType.TOTEM)
        jugar_dracula(g, sombra)
        responder_dracula(g, opcion="DUQUE GODOFREDO")
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1046_nombre_multitipo_falla_cerrado(self):
        g = partida_dracula(1046007)
        base = g.db.get(def_de_dracula(ALIADO).id)
        db = CardDb(dict(g.db._defs), g.db.edicion, g.db.ediciones)
        db._defs[99999] = dataclasses.replace(
            base, id=99999, nombre="DUQUE GODOFREDO",
            tipo=CardType.TOTEM)
        g.db = db
        g.state.db = db
        sombra = colocar_dracula(g, P0, SOMBRA, Zone.MANO)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        jugar_dracula(g, sombra)
        responder_dracula(g, opcion="DUQUE GODOFREDO")
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1046_cualquier_aliado_del_tipo_vale(self):
        g = partida_dracula(1046006)
        sombra = colocar_dracula(g, P0, SOMBRA, Zone.MANO)
        otro = poner(g, P0, 1050, Zone.CASTILLO)   # Lobos, Aliado
        jugar_dracula(g, sombra)
        responder_dracula(g, opcion="DUQUE GODOFREDO")
        self.assertIs(otro.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
