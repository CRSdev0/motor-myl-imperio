"""Lote 43 de la edicion Dracula: #1052 BLAJINI.

Interpretacion conservadora (texto literal + default AMB-199): la frase
«un jugador Bota tres cartas» se resuelve con `elegir_entre` propio/rival;
no se lee como «cada jugador» (#1053) ni como «tu oponente» (#1181).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    DB_DRACULA, CardType, PlantillaDracula, TP, Zone, colocar_dracula,
    def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR, KW_FURIA  # noqa: E402

P0, P1 = 0, 1
BLAJINI = 1052
ALIADO2 = 1152          # Aliado inerte de coste 2 / Fuerza 2
TALISMAN = 1016         # Talisman de coste 0 (para el filtro no_Talisman)


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def exhumado(g, jugador, numero):
    """Pone ``numero`` en el Cementerio y lo Juega por la via Exhumar."""
    inst = colocar_dracula(g, jugador, numero, Zone.CEMENTERIO)
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    for _ in range(DB_DRACULA.get(inst.def_id).coste_oro or 0):
        g.state.oro_de_prueba(jugador)
    elegible = Action.jugar(inst.uid, via_exhumar=True)
    assert elegible in g.acciones_legales(jugador), g.acciones_legales(
        jugador)
    g.aplicar(elegible)
    return inst


class Blajini1052(PlantillaDracula):
    def test_c1052_entrada_del_catalogo(self):
        e = self.assert_entrada(BLAJINI, completo_carta=True)
        self.assertEqual(
            [p["evento"] for p in e["programa"]], ["etb", "etb", "salida"])
        clave = {
            p["clave"]: p for p in e["programa"]
        }["etb:blajini_desde_cementerio_roba_descarta"]
        self.assertEqual(clave["condiciones"],
                         [{"tipo": "fuente_entro_desde",
                           "zonas": ["cementerio"]}])

    def test_c1052_furia_y_exhumar_impresas(self):
        flags = def_de_dracula(BLAJINI).texto_flags
        self.assertTrue(flags & KW_FURIA)
        self.assertTrue(flags & KW_EXHUMAR)

    def test_c1052_entrando_desde_cementerio_roba_dos_y_descarta(self):
        # Printed "Descarta hasta una": explicit cardinality after drawing.
        for j in (P0, P1):
            for cantidad in (0, 1):
                with self.subTest(j=j, cantidad=cantidad):
                    r=1-j
                    g=partida_dracula(105201)
                    relleno_dracula(g,j,Zone.CASTILLO,6,tipo=CardType.TALISMAN,
                                     excluir=(BLAJINI,))
                    con_castillo(g,r,6)
                    otro=poner(g,j,ALIADO2,Zone.CEMENTERIO)
                    exhumado(g,j,BLAJINI)
                    while g.elecciones and g.elecciones[0].tipo.value=="orden":
                        e=g.elecciones[0]
                        pend=[u for u in e.candidatos if u not in e.eleccion_uids]
                        g.aplicar(Action.elegir_orden(pend[0]))
                    self.assertEqual(len(g.state.jugadores[j].castillo),4)
                    self.assertEqual(len(g.state.jugadores[j].mano),2)
                    q=g.elecciones[0]
                    self.assertEqual((q.tipo.value,q.clave,q.parametro,q.jugador),
                                     ("opcion","hasta","elige",j))
                    self.assertEqual(set(q.opciones),{"0","1"})
                    self.assertIn(Action.elegir_opcion(str(cantidad)),g.acciones_legales(j))
                    g.aplicar(Action.elegir_opcion(str(cantidad)))
                    if cantidad:
                        q=g.elecciones[0]
                        self.assertEqual(q.tipo.value,"cartas")
                        self.assertEqual((q.minimo,q.maximo,q.jugador),(1,1,j))
                        self.assertTrue(q.privada)
                        descarte=q.candidatos[0]
                        responder_dracula(g,opcion="rival",elegir=[descarte,otro.uid])
                        self.assertIn(descarte,[c.uid for c in g.state.jugadores[j].zona(Zone.CEMENTERIO)])
                    else:
                        responder_dracula(g,opcion="rival",elegir=[otro.uid])
                    self.assertEqual(len(g.state.jugadores[j].castillo),4)
                    self.assertEqual(len(g.state.jugadores[j].mano),3-cantidad)
                    self.assertIs(otro.zona,Zone.MANO)
                    self.assertEqual(len(g.state.jugadores[r].castillo),3)

    def test_c1052_entrando_desde_mano_no_roba(self):
        g = partida_dracula(105202)
        con_castillo(g, P0, 5, excluir=(BLAJINI,))
        con_castillo(g, P1, 6)
        otro = poner(g, P0, ALIADO2, Zone.CEMENTERIO)
        c = colocar_dracula(g, P0, BLAJINI, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, opcion="rival", elegir=[otro.uid])
        # La clausula de Robar exige entrada DESDE el Cementerio: el Castillo
        # no se mueve. Solo se sube el Aliado del Cementerio.
        self.assertEqual(len(g.state.jugadores[0].castillo), 5)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertIs(otro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c1052_un_jugador_es_eleccion_no_cada_ni_oponente(self):
        g = partida_dracula(105203)
        con_castillo(g, P0, 6, excluir=(BLAJINI,))
        con_castillo(g, P1, 6)
        poner(g, P0, ALIADO2, Zone.CEMENTERIO)
        c = colocar_dracula(g, P0, BLAJINI, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, opcion="propio")
        # Eligio "propio": solo el Castillo propio pierde tres; el rival queda
        # intacto (descarta "cada_jugador" y "rival" fijo).
        self.assertEqual(len(g.state.jugadores[0].castillo), 3)
        self.assertEqual(len(g.state.jugadores[1].castillo), 6)

    def test_c1052_salida_un_jugador_bota_y_sube(self):
        g = partida_dracula(105204)
        con_castillo(g, P0, 5, excluir=(BLAJINI,))
        con_castillo(g, P1, 6)
        c = colocar_dracula(g, P0, BLAJINI, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO2, Zone.CEMENTERIO)
        g.registrar_habilidades_de(c)
        from myl.engine import efectos as E

        E.destruir(g, P0, 1, carta=c.uid, a="propio")
        responder_dracula(g, opcion="rival", elegir=[otro.uid])
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)
        self.assertEqual(len(g.state.jugadores[0].castillo), 5)
        self.assertIs(otro.zona, Zone.MANO)

    def test_c1052_sube_solo_carta_no_talisman(self):
        g = partida_dracula(105205)
        con_castillo(g, P0, 5, excluir=(BLAJINI,))
        con_castillo(g, P1, 6)
        talisman = poner(g, P0, TALISMAN, Zone.CEMENTERIO)
        c = colocar_dracula(g, P0, BLAJINI, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, opcion="rival")
        # El unico candidato del Cementerio es un Talisman: no se sube nada.
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)


if __name__ == "__main__":
    unittest.main()
