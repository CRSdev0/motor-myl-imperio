"""Correcciones del sondeo de Drácula: texto, objetivos y ventanas."""
import unittest

from mesa_sondeo import (
    ALIADO, APOYO, CASTILLO, CEMENTERIO, DEFENSA, DESTIERRO, MANO, ORO, P0,
    P1, RESERVA, TOTEM, Mesa)
from plantilla_dracula import entrada_de_dracula


class SondeoDracula(unittest.TestCase):

    def test_c1008_c1027_bota_por_los_totems_de_ambos(self):
        for numero in (1008, 1027):
            m = Mesa(numero, DEFENSA)
            m.turno(P0)
            esperado = sum(len(m.tipo_coste(j, APOYO, TOTEM))
                           for j in (P0, P1))
            self.assertEqual(esperado, 4)
            antes = len(m.zona(P1, CASTILLO))
            m.g.desterrar_varias([m.carta])
            m.seguir()
            self.assertEqual(antes - len(m.zona(P1, CASTILLO)), esperado)

    def test_c1010_ofrece_oros_y_respeta_la_suma(self):
        m = Mesa(1010, DEFENSA)
        m.turno(P0)
        m.activar(1)
        e = m.objetivos("cartas")
        oro = m.tipo_coste(P1, RESERVA, ORO)[0]
        aliado = m.tipo_coste(P1, DEFENSA, ALIADO, 3)[0]
        self.assertIn(oro.uid, e.candidatos)
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        m.seguir(elegir=[oro, aliado])
        self.assertIs(oro.zona, DESTIERRO)
        self.assertIs(aliado.zona, DESTIERRO)

    def test_c1105_ofrece_oros(self):
        m = Mesa(1105, APOYO)
        m.turno(P0)
        m.etb()
        e = m.objetivos("cartas", opcion="barajar_en_juego")
        oro = m.tipo_coste(P1, RESERVA, ORO)[0]
        self.assertIn(oro.uid, e.candidatos)
        m.seguir(elegir=[oro])
        self.assertIs(oro.zona, CASTILLO)

    def test_c1095_baraja_masiva_se_puede_prevenir(self):
        m = Mesa(1095, MANO, respondedores=((1222, MANO),))
        m.jugar()
        self.assertTrue(m.ventana_de("etb:valerious_baraja_oponente_no_oro"))

    def test_c1198_baraja_masiva_se_puede_prevenir(self):
        m = Mesa(1198, MANO, respondedores=((1222, MANO),))
        m.jugar()
        self.assertTrue(m.ventana_de(
            "etb:catrina_baraja_no_oro_y_destierra_por_oro"))

    def test_c1119_solo_desde_la_mano_y_pagando(self):
        e = entrada_de_dracula(1119)
        self.assertTrue(e["solo_desde_mano"])
        self.assertTrue(e["no_jugable_sin_pagar"])

    def test_c1126_dispara_desterrada_desde_mano_por_aliado(self):
        m = Mesa(1126, MANO)
        fuente = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
        m.turno(P0)
        m.g.desterrar_varias([m.carta], fuente=fuente, controlador=P1,
                             fuente_movimiento=fuente)
        self.assertIs(m.carta.zona, DESTIERRO)
        mano = len(m.zona(P0, MANO))
        m.seguir()
        self.assertEqual(len(m.zona(P0, MANO)), mano + 1)

    def test_c1180_un_uso_por_turno_entre_copias(self):
        m = Mesa(1180, CEMENTERIO, propias=((1180, CEMENTERIO),))
        otra = m.propias[0]
        m.turno(P0)
        self.assertTrue(m.activas(otra))
        m.activar(0)
        m.seguir()
        self.assertIs(m.carta.zona, MANO)
        self.assertFalse(m.activas(otra))
        self.assertTrue(m.tipo_coste(P0, APOYO, TOTEM))

    def test_c1196_dos_respuestas_y_modo_libre(self):
        modos = entrada_de_dracula(1196)[
            "resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([("respuesta" in x) for x in modos],
                         [True, True, False])
        self.assertTrue(all(x["objetivos_declaracion"][0]["de"] == "cualquiera"
                            for x in modos))


if __name__ == "__main__":
    unittest.main()
