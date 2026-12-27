"""Correcciones del sondeo de Onyria: texto, objetivos y ventanas."""
import unittest

from mesa_sondeo import (
    ALIADO, APOYO, CASTILLO, CEMENTERIO, DEFENSA, DESTIERRO, MANO, P0, P1,
    RESERVA, TALISMAN, TOTEM, Action, Mesa)
from plantilla_onyria import entrada_de_onyria

LEGION = ((3025, DEFENSA),)
REINA = ((3317, DEFENSA),)


class PrevencionOnyria(unittest.TestCase):

    def _etb(self, numero, clave, respondedores=LEGION, coste=1,
             **kw):
        m = Mesa(numero, MANO, respondedores=respondedores)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, coste)[0]
        m.jugar()
        self.assertTrue(m.ventana_de(clave, elegir=[rival], **kw), clave)
        return m, rival

    def test_c3267_baraja_masiva_se_puede_prevenir(self):
        self._etb(3267, "etb:inti_baraja_totems_y_demas_aliados")

    def test_c3316_objetivo_antes_de_responder(self):
        m, rival = self._etb(3316, "etb:blanca_nieves_baraja_aliado")
        m.seguir()
        self.assertIs(rival.zona, CASTILLO)

    def test_c3009_c3169_objetivos_antes_de_responder(self):
        for numero in (3009, 3169):
            m, rival = self._etb(
                numero, "etb:cthulhu_convierte_suma_3", REINA)
            m.seguir()
            self.assertEqual(rival.controller, P0)

    def test_c3129_c3228_objetivos_antes_de_responder(self):
        for numero in (3129, 3228):
            m, rival = self._etb(
                numero, "etb:gente_reptil_destruye_dos_no_oro", coste=2)
            m.seguir()
            self.assertIs(rival.zona, CEMENTERIO)

    def test_c3137_c3236_objetivos_antes_de_responder(self):
        for numero in (3137, 3236):
            m, rival = self._etb(
                numero, "etb:vathek_muestra_aliado_baraja_rivales")
            m.seguir()
            self.assertIs(rival.zona, CASTILLO)

    def test_c3317_objetivo_antes_de_responder(self):
        m, rival = self._etb(3317, "etb:reina_bruja_destierra_y_roba")
        m.seguir()
        self.assertIs(rival.zona, DESTIERRO)

    def test_c3365_objetivo_antes_de_responder(self):
        m, rival = self._etb(
            3365, "etb:caballero_espejado_destruye_y_juega", coste=2)
        m.seguir()
        self.assertIs(rival.zona, CEMENTERIO)

    def test_c3365_sin_objetivo_juega_igual(self):
        m = Mesa(3365, DEFENSA)
        for j in (P0, P1):
            for z in (DEFENSA, APOYO, RESERVA, m.modulo.Zone.ORO_PAGADO):
                for c in list(m.zona(j, z)):
                    if c is not m.carta:
                        m.zona(j, z).remove(c)
        m.turno(P0)
        uno = m.tipo_coste(P0, MANO, ALIADO, 1)[0]
        m.etb()
        m.seguir(elegir=[uno])
        self.assertIs(uno.zona, DEFENSA)

    def test_c3008_c3168_aliado_antes_de_responder(self):
        for numero in (3008, 3168):
            m = Mesa(numero, DEFENSA, respondedores=LEGION)
            m.turno(P0)
            rival = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
            m.activar(0)
            self.assertTrue(m.ventana_de(
                "activada:dr_frankenstein_reparte_y_destierra",
                elegir=[rival]))

    def test_c3311_objetivo_antes_de_responder(self):
        m = Mesa(3311, DEFENSA, respondedores=LEGION)
        m.turno(P0)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
        m.activar(0)
        self.assertTrue(m.ventana_de(
            "activada:caperucita_destierra_mano_y_baraja", elegir=[rival]))

    def test_c3107_c3206_una_carta_por_aliado_propio(self):
        for numero in (3107, 3206):
            m = Mesa(numero, MANO, respondedores=LEGION)
            for c in m.tipo_coste(P0, DEFENSA, ALIADO)[1:]:
                m.zona(P0, DEFENSA).remove(c)
            m.jugar()
            e = m.objetivos("lenore_desterradas")
            # Lenore y otro Aliado: hasta dos cartas de coste 2 o menos.
            self.assertEqual((e.minimo, e.maximo), (0, 2))
            self.assertGreater(len(e.candidatos), 2)
            with self.assertRaises(Exception):
                m.g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:3])))
            dos = [m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0],
                   m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]]
            self.assertTrue(m.ventana_de(
                "etb:lenore_destierra_y_baraja", elegir=dos))
            e = m.seguir(hasta=lambda e: e.tipo.value == "cartas")
            self.assertTrue(all(c.zona is DESTIERRO for c in dos))
            self.assertEqual(e.maximo, 4)


class TextoOnyria(unittest.TestCase):

    def test_solo_desde_la_mano_y_pagando(self):
        for numero in (3108, 3207, 3110, 3209, 3150, 3249):
            e = entrada_de_onyria(numero)
            self.assertTrue(e["solo_desde_mano"], numero)
            self.assertTrue(e["no_jugable_sin_pagar"], numero)

    def test_c3108_no_se_ofrece_sin_pagar_ni_desde_cementerio(self):
        for zona, esperado in ((MANO, True), (CEMENTERIO, False),
                               (DESTIERRO, False)):
            m = Mesa(3108, zona)
            m.turno(P0)
            jugadas = [a for a in m.g.acciones_legales(P0)
                       if a.uid == m.carta.uid]
            self.assertEqual(bool(jugadas), esperado, zona)
            self.assertFalse([a for a in jugadas if a.sin_coste])

    def _turnos(self, numero, zona, indice, oponente):
        for turno, guerra, esperado in (
                (P0, False, True), (P0, True, True), (P1, True, oponente)):
            m = Mesa(numero, zona)
            m.turno(turno, guerra=guerra)
            hay = any((a.objetivo or 0) == indice for a in m.activas())
            self.assertEqual(hay, esperado, (numero, turno, guerra))

    def test_c3033_una_vez_por_turno(self):
        self._turnos(3033, APOYO, 0, True)

    def test_una_vez_en_tu_turno(self):
        for numero in (3045, 3057, 3349):
            with self.subTest(numero=numero):
                self._turnos(numero, DEFENSA, 0, False)

    def test_c3312_no_mezcla_cementerios(self):
        for modo, ref, j in (("cementerio_propio", "lobo_cem_propio", P0),
                             ("cementerio_rival", "lobo_cem_rival", P1)):
            from myl.engine import efectos as E
            m = Mesa(3312, DEFENSA)
            m.turno(P0)
            aliado = m.tipo_coste(P0, DEFENSA, ALIADO, 1)[0]
            E.modificar_fuerza(m.g, P0, carta=aliado.uid, n=1, signo="gana",
                               duracion="turno", fuente=m.carta)
            e = m.objetivos(ref, opcion=modo)
            self.assertEqual({m.g._buscar_instancia(u).owner
                              for u in e.candidatos}, {j})
            self.assertEqual((e.minimo, e.maximo), (0, 2))

    def test_c3147_c3246_un_uso_entre_copias(self):
        for numero in (3147, 3246):
            m = Mesa(numero, MANO, propias=((numero, MANO), (3317, MANO)))
            segunda, reina = m.propias
            m.turno(P0)
            objetivo = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
            m._f("jugar")(m.g, reina)
            m.seguir(elegir=[objetivo, m.carta, segunda])
            jugadas = [c for c in (m.carta, segunda) if c.zona.en_juego]
            self.assertEqual(len(jugadas), 1, numero)


if __name__ == "__main__":
    unittest.main()
