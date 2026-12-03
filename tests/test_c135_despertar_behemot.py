"""F4 lote K: #135 Despertar de Behemot (Talisman).

Texto impreso (DB): «Exhumar. / No puede ser Anulada. / Baraja una carta
oponente de coste 3 o mas o busca en tu Castillo una carta de coste 3 o mas y
ponla en tu mano. No puedes jugar cartas ni utilizar habilidades por el resto
del turno.»

Decisiones conservadoras (AMB-174): Exhumar es palabra clave impresa; la
prohibicion final es una regla global temporal del TURNO y alcanza solo al
controlador («No puedes»); «utilizar habilidades» es ACTIVAR, no las
disparadas (AMB-129); el modo Barajar/Buscar se declara en el Paso A (CP-081).

Un test por clausula (``test_c135_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ayudas_lote_k import (  # noqa: E402
    P0,
    P1,
    aliado,
    jugar,
    montar,
    neutralizar,
)
from plantilla_cartas import (  # noqa: E402
    DB,
    PlantillaCartas,
    Zone,
    colocar,
)
from test_cartas_F3_convertir import oro_con_habilidad  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402


def carta_de(g, numero, zona, jugador=0, *, neutralizada=True):
    d = DB.get(next(x.id for x in DB.all()
                    if x.numero.lstrip("0") == str(numero)))
    if neutralizada:
        neutralizar(g, d)
    return colocar(g, jugador, d.numero, zona)


def castillo_vacio(g, jugador=P0):
    g.state.jugadores[jugador].castillo.clear()


class DespertarDeBehemot135(PlantillaCartas):
    def test_c135_entrada_completa(self):
        e = self.assert_entrada(135, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertTrue(DB.get(next(x.id for x in DB.all()
                                    if x.numero.lstrip("0") == "135"))
                        .texto_flags & KW_EXHUMAR)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 1)
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["barajar", "buscar"])

    def test_c135_baraja_una_carta_oponente_de_coste_3_o_mas(self):
        g = montar(33001)
        objetivo = aliado(g, P1, 3)
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t, respuestas=["barajar"])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c135_coste_2_no_es_candidato(self):
        # Limite: «de coste 3 o mas». Sin candidato, el modo Barajar no se
        # ofrece; con un solo modo aplicable no se pregunta (CP-069) y la
        # carta resuelve por Buscar sin tocar al Aliado de coste 2.
        g = montar(33002)
        objetivo = aliado(g, P1, 2)
        castillo_vacio(g, P0)
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        elegidos = g.state.log.of_type("talisman_modo_elegido")
        self.assertEqual([e.datos["modo"] for e in elegidos], ["buscar"])

    def test_c135_busca_en_tu_castillo_de_coste_3_o_mas(self):
        g = montar(33003)
        castillo_vacio(g, P0)
        elegida = carta_de(g, 13, Zone.CASTILLO)     # Asmodeus: coste 3
        carta_de(g, 3, Zone.CASTILLO)                # Rafael: coste 2
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t, respuestas=[(elegida.uid,)])
        self.assertIs(elegida.zona, Zone.MANO)

    def test_c135_buscar_sin_candidatas_no_mueve_nada(self):
        g = montar(33004)
        castillo_vacio(g, P0)
        rellena = carta_de(g, 3, Zone.CASTILLO)      # coste 2: no sirve
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t)
        self.assertIs(rellena.zona, Zone.CASTILLO)

    def test_c135_no_puede_jugar_cartas_por_el_resto_del_turno(self):
        g = montar(33010)
        aliado(g, P1, 3)                  # objetivo del modo Barajar
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t, respuestas=["barajar"])
        en_mano = aliado(g, P0, 1, Zone.MANO)
        rival = aliado(g, P1, 1, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(P0, en_mano)[0])
        self.assertTrue(g.puede_jugar_carta(P1, rival)[0])

    def test_c135_no_puede_utilizar_habilidades(self):
        g = montar(33011)
        aliado(g, P1, 3)
        propio = oro_con_habilidad(g, P0)
        ajeno = oro_con_habilidad(g, P1)
        self.assertTrue(C.puede_activar_habilidades(g, propio)[0])
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t, respuestas=["barajar"])
        self.assertFalse(C.puede_activar_habilidades(g, propio)[0])
        self.assertTrue(C.puede_activar_habilidades(g, ajeno)[0])
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "ACTIVAR_HABILIDAD"], [])

    def test_c135_la_restriccion_caduca_al_fin_del_turno(self):
        g = montar(33012)
        aliado(g, P1, 3)
        t = colocar(g, P0, 135, Zone.MANO)
        jugar(g, t, respuestas=["barajar"])
        en_mano = aliado(g, P0, 1, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(P0, en_mano)[0])
        g._concluir_efectos_de_turno()
        self.assertTrue(g.puede_jugar_carta(P0, en_mano)[0])
        self.assertEqual(g.state.reglas_globales_temporales, [])

    def test_c135_exhumar_desde_el_cementerio(self):
        g = montar(33020)
        propio = aliado(g, P1, 3)          # objetivo: barajar
        t = colocar(g, P0, 135, Zone.CEMENTERIO)
        self.assertTrue(tiene_exhumar(t))
        jugar(g, t, via_exhumar=True, respuestas=["barajar"])
        self.assertIs(propio.zona, Zone.CASTILLO)
        # Exhumar: la copia resuelta termina en el Destierro de su dueno.
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_c135_no_puede_ser_anulada(self):
        e = self.assert_entrada(135, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])



if __name__ == "__main__":
    unittest.main(verbosity=2)
