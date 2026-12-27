"""Correcciones del sondeo de Los Libertadores: texto, objetivos y ventanas."""
import unittest

from mesa_sondeo import (
    ALIADO, APOYO, ARMA, CASTILLO, CEMENTERIO, DEFENSA, DESTIERRO, MANO, ORO,
    P0, P1, PAGADO, RESERVA, TALISMAN, TOTEM, Action, Mesa)
from plantilla_libertadores import entrada_de_libertadores

NGENECHAN = ((2004, DEFENSA),)


class PrevencionLibertadores(unittest.TestCase):
    """El oponente conoce lo que se afectará antes de responder."""

    def _etb(self, numero, clave, **kw):
        m = Mesa(numero, MANO, respondedores=NGENECHAN)
        m.jugar()
        self.assertTrue(m.ventana_de(clave, **kw), clave)

    def _activa(self, numero, zona, clave, indice=0):
        m = Mesa(numero, zona, respondedores=NGENECHAN)
        m.turno(P0)
        m.activar(indice)
        self.assertTrue(m.ventana_de(clave), clave)

    def test_c2003_baraja_masiva_se_puede_prevenir(self):
        for n in (2003, 2169):
            self._etb(n, "etb:trentren_baraja_demas_no_oro")

    def test_c2039_baraja_masiva_se_puede_prevenir(self):
        self._etb(2039, "etb:hijo_tierra_baraja_todas_coste_3")

    def test_c2101_baraja_masiva_se_puede_prevenir(self):
        self._etb(2101, "etb:laftrache_baraja_aliados_menores")

    def test_c2228_baraja_masiva_se_puede_prevenir(self):
        self._etb(2228, "etb:makemake_baraja_oponentes_no_oro")

    def test_c2145_objetivos_antes_de_responder(self):
        m = Mesa(2145, MANO, respondedores=NGENECHAN)
        dos = [m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0],
               m.tipo_coste(P1, APOYO, TOTEM, 2)[0]]
        m.jugar()
        e = m.objetivos("hipolito_destruidas")
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        self.assertTrue(all(m.db.get(m.g._buscar_instancia(u).def_id).coste_oro
                            == 2 for u in e.candidatos))
        self.assertTrue(m.ventana_de("etb:hipolito_destruye_dos_coste_2",
                                     elegir=dos))
        m.seguir()
        self.assertTrue(all(c.zona is CEMENTERIO for c in dos))

    def test_c2149_objetivo_antes_de_responder(self):
        self._etb(2149, "etb:luisa_pierde_habilidad")

    def test_c2213_objetivo_antes_de_responder(self):
        self._etb(2213, "etb:chashkel_bota_tres_baraja")

    def test_c2220_objetivo_antes_de_responder(self):
        m = Mesa(2220, MANO, respondedores=NGENECHAN)
        m.jugar(m.tipo_coste(P0, DEFENSA, ALIADO, 1)[0].uid)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]
        self.assertTrue(m.ventana_de(
            "etb:flechas_xoon_destierra_coste_2", elegir=[rival]))
        m.seguir()
        self.assertIs(rival.zona, DESTIERRO)

    def test_c2217_objetivo_antes_de_responder(self):
        m = Mesa(2217, DEFENSA, respondedores=NGENECHAN)
        m.turno(P0)
        m.activar(0)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
        self.assertTrue(m.ventana_de(
            "activada:kotaix_roba_dos_baraja_oponente", elegir=[rival]))
        m.seguir()
        self.assertIs(rival.zona, CASTILLO)

    def test_c2234_objetivo_antes_de_responder(self):
        self._activa(2234, APOYO, "activada:hiva_destruye_aliado")

    def test_c2238_ataque_declara_objetivos_con_suma_tres(self):
        m = Mesa(2238, DEFENSA, respondedores=NGENECHAN)
        m.turno(P0)
        m.g.disparar_evento_lote("ataque", (m.carta,))
        caro = [m.inerte(P1, DEFENSA, ALIADO, 4)]
        e = m.objetivos("ryujin_desterradas")
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        self.assertNotIn(caro[0].uid, e.candidatos)
        uno = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
        dos = m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]
        self.assertTrue(m.ventana_de("ataque:ryujin_desterrar_dos",
                                     elegir=[uno, dos]))
        m.seguir()
        self.assertIs(uno.zona, DESTIERRO)
        self.assertIs(dos.zona, DESTIERRO)

    def test_c2161_destierro_masivo_se_puede_prevenir(self):
        self._etb(2161, "etb:mina_maldita_destierra_coste_2")

    def test_c2109_conversion_masiva_se_puede_prevenir(self):
        self._etb(2109, "etb:isabel_riquelme_convertir_oponente")

    def test_c2232_destierro_masivo_se_puede_prevenir(self):
        m = Mesa(2232, MANO, respondedores=((2255, DEFENSA),))
        m.jugar()
        e = m.seguir(hasta=lambda e: e.tipo.value == "respuesta"
                     and e.jugador == P1)
        self.assertIsNotNone(e)
        self.assertTrue([a for a in m.g.acciones_legales(P1)
                         if a.uid == m.respondedores[0].uid])

    def test_c2107_duplicar_fuerza_se_puede_prevenir(self):
        m = Mesa(2107, DEFENSA, respondedores=NGENECHAN)
        m.turno(P0)
        m.activar(0)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]
        self.assertTrue(m.ventana_de(
            "activada:javiera_duplica_o_triplica", elegir=[rival]))

    def test_c2208_duplicar_fuerza_se_puede_prevenir(self):
        m = Mesa(2208, APOYO, respondedores=NGENECHAN)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]
        m.turno(P0)
        indices = sorted({a.objetivo for a in m.activas()})
        m.activar(indices[-1])
        self.assertTrue(m.ventana_de(
            "activada:xalpen_fuerza_0_o_duplica", elegir=[rival]))

    def test_c2188_impedir_agrupar_se_puede_prevenir(self):
        m = Mesa(2188, MANO, respondedores=NGENECHAN)
        oro = m.tipo_coste(P1, RESERVA, ORO)[0]
        m.jugar(m.tipo_coste(P0, DEFENSA, ALIADO, 1)[0].uid)
        self.assertTrue(m.ventana_de(
            "etb:el_huascar_oro_no_agrupable", elegir=[oro]))

    def test_c2212_convertir_en_arma_se_puede_prevenir(self):
        m = Mesa(2212, DEFENSA, respondedores=NGENECHAN)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]
        m.turno(P0)
        m.activar(0)
        self.assertTrue(m.ventana_de(
            "activada:kwanyip_convierte_armas", elegir=[rival]))

    def test_c2133_paga_y_elige_antes_de_responder(self):
        m = Mesa(2133, MANO, respondedores=NGENECHAN)
        dos = [m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0],
               m.tipo_coste(P1, DEFENSA, ALIADO, 2)[0]]
        m.jugar()
        self.assertTrue(m.ventana_de("etb:cuchivilu_paga_y_destruye",
                                     opcion="pagar_2", elegir=dos))
        m.seguir()
        self.assertTrue(all(c.zona is CEMENTERIO for c in dos))

    def test_c2133_solo_ofrece_lo_que_se_puede_pagar(self):
        m = Mesa(2133, DEFENSA, oro=0)
        for c in list(m.zona(P0, RESERVA)):
            m.zona(P0, RESERVA).remove(c)
        m.turno(P0)
        m.g.state.oro_de_prueba(P0)
        m.etb()
        e = m.seguir(hasta=lambda e: e.tipo.value == "opcion")
        self.assertFalse(e and {"pagar_2", "pagar_3"} & set(e.opciones))


class EleccionesLibertadores(unittest.TestCase):

    def test_c2226_muestra_y_juega_obligatoriamente(self):
        m = Mesa(2226, MANO)
        m.jugar()
        e = m.seguir(hasta=lambda e: e.tipo.value == "cartas"
                     and e.parametro != "declaracion_disparadores")
        self.assertEqual((e.minimo, e.maximo), (1, 1))
        with self.assertRaises(Exception):
            m.g.aplicar(Action.elegir_cartas(()))
        elegida = m.g._buscar_instancia(e.candidatos[0])
        m.seguir(elegir=[elegida])
        self.assertIsNot(elegida.zona, CASTILLO)

    def test_c2226_sin_carta_valida_no_se_traba(self):
        m = Mesa(2226, MANO)
        m.zona(P0, CASTILLO).clear()
        for _ in range(7):
            m.inerte(P0, CASTILLO, ALIADO, 3)
        m.jugar()
        m.seguir()
        self.assertIs(m.carta.zona, DEFENSA)
        self.assertEqual(len(m.zona(P0, CASTILLO)), 7)

    def test_c2226_una_vez_por_turno_entre_copias(self):
        m = Mesa(2226, MANO)
        m.jugar()
        m.seguir()
        segunda = m.poner(P0, 2226, DEFENSA)
        antes = len(m.zona(P0, CASTILLO))
        m.g.disparar_evento_lote("etb", (segunda,))
        m.seguir()
        self.assertEqual(len(m.zona(P0, CASTILLO)), antes)

    def test_c2244_mueve_un_oro_de_cualquier_jugador(self):
        for j in (P0, P1):
            m = Mesa(2244, RESERVA)
            oro = m.tipo_coste(j, RESERVA, ORO)[0]
            m.turno(P0)
            m.activar(0)
            e = m.objetivos("tyet_oro")
            self.assertIn(oro.uid, e.candidatos)
            m.seguir(elegir=[oro])
            self.assertIs(oro.zona, PAGADO)
            self.assertEqual(oro.controller, j)
            self.assertIs(m.carta.zona, PAGADO)

    def test_un_cementerio_no_mezcla_los_dos(self):
        for numero, zona, clave, evento in (
                (2033, APOYO, "palacio_cem", "jugada"),
                (2197, DEFENSA, "arturo_cem", "entrada")):
            for modo, ref, j in (("cementerio_propio", "propio", P0),
                                 ("cementerio_rival", "rival", P1)):
                m = Mesa(numero, zona)
                paso = next(p for p in
                            entrada_de_libertadores(numero)["programa"]
                            if p.get("modos_declaracion"))
                self.assertEqual(paso["evento"], evento)
                nuevo = m.tipo_coste(P0, MANO, ALIADO, 1)[0]
                m._f("jugar")(m.g, nuevo)
                modo_d = next(x for x in paso["modos_declaracion"]
                              if x["id"] == modo)
                ranura = modo_d["objetivos_declaracion"][0]["clave"]
                e = m.objetivos(ranura, opcion=modo)
                self.assertIsNotNone(e, (numero, modo))
                self.assertEqual({m.g._buscar_instancia(u).owner
                                  for u in e.candidatos}, {j})
                self.assertEqual(e.maximo, 2)


class RespuestasLibertadores(unittest.TestCase):

    def _anula_propia(self, numero, zona, tipo, coste=1):
        m = Mesa(numero, zona, propias=((2043, MANO),))
        m.turno(P0)
        # Los Talismanes inertes no se pueden jugar: se usa uno real (#2043).
        propia = (m.propias[0] if tipo is TALISMAN
                  else m.tipo_coste(P0, MANO, tipo, coste)[0])
        m._f("jugar")(m.g, propia)
        e = m.seguir(hasta=lambda e: e.tipo.value == "respuesta"
                     and e.jugador == P0
                     and any(a.uid == m.carta.uid
                             for a in m.g.acciones_legales(P0)))
        self.assertIsNotNone(e, numero)
        m.g.aplicar(next(a for a in m.g.acciones_legales(P0)
                         if a.uid == m.carta.uid))
        m.seguir()
        self.assertFalse(propia.zona.en_juego)

    def test_pueden_anular_una_carta_propia(self):
        for numero, zona, tipo in (
                (2019, DEFENSA, TOTEM), (2066, DEFENSA, TOTEM),
                (2239, DEFENSA, TOTEM), (2257, DEFENSA, ALIADO),
                (2183, MANO, TALISMAN)):
            with self.subTest(numero=numero):
                self._anula_propia(numero, zona, tipo)

    def test_c2010_dos_respuestas_y_modo_libre(self):
        for numero in (2010, 2176):
            modos = entrada_de_libertadores(numero)[
                "resolucion_talisman"]["modos_declaracion"]
            self.assertEqual([x["id"] for x in modos], [
                "permanente_sin_habilidad", "talisman_sin_efecto",
                "baraja_roba"])
            self.assertEqual([("respuesta" in x) for x in modos],
                             [True, True, False])

    def test_c2255_previene_sin_importar_el_origen(self):
        r = entrada_de_libertadores(2255)["activadas"][0]
        self.assertEqual(r["objetivos_declaracion"][0]["origen"], "cualquiera")

    def test_c2004_previene_carta_o_jugador(self):
        m = Mesa(2003, MANO, respondedores=NGENECHAN)
        m.jugar()
        acc = m.ventana_de("etb:trentren_baraja_demas_no_oro")
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 1)[0]
        m.g.aplicar(acc[0])
        m.seguir(elegir=[rival], opcion="carta")
        self.assertIs(rival.zona, DEFENSA)
        self.assertIsNot(m.respondedores[0].zona, DEFENSA)


    def test_c2004_previene_que_te_hagan_botar(self):
        m = Mesa(2043, MANO, respondedores=NGENECHAN)
        antes = len(m.zona(P1, CASTILLO))
        m.jugar()
        e = m.seguir(hasta=lambda e: e.tipo.value == "respuesta"
                     and e.jugador == P1)
        self.assertIsNotNone(e)
        acc = [a for a in m.g.acciones_legales(P1)
               if a.uid == m.respondedores[0].uid]
        self.assertTrue(acc)
        mano = len(m.zona(P0, MANO))
        m.g.aplicar(acc[0])
        m.seguir()
        # Barajó una carta como coste y no Botó las tres; el Talismán sale de
        # la Mano y su controlador Roba las dos igualmente.
        self.assertEqual(len(m.zona(P1, CASTILLO)), antes + 1)
        self.assertEqual(len(m.zona(P0, MANO)), mano + 2 - 1)


class TurnosLibertadores(unittest.TestCase):
    """«Una vez por turno» frente a «una vez en tu turno»."""

    def _comprobar(self, numero, zona, indice, en_oponente):
        m = Mesa(numero, zona)
        if zona is APOYO and m.db.get(m.carta.def_id).tipo is ARMA:
            coste = 1
            m.portar(m.carta, m.tipo_coste(P0, DEFENSA, ALIADO, coste)[0])
        for turno, guerra, esperado in (
                (P0, False, True), (P1, True, en_oponente)):
            m.turno(turno, guerra=guerra)
            hay = any((a.objetivo or 0) == indice for a in m.activas())
            self.assertEqual(hay, esperado, (numero, turno, m.activas()))

    def test_una_vez_por_turno_tambien_en_el_del_oponente(self):
        for numero, zona, indice in (
                (2009, DEFENSA, 2), (2175, DEFENSA, 2), (2070, DEFENSA, 0),
                (2091, DEFENSA, 0), (2123, APOYO, 2), (2248, APOYO, 0),
                (2251, RESERVA, 0), (2034, APOYO, 0)):
            with self.subTest(numero=numero):
                self._comprobar(numero, zona, indice, True)

    def test_una_vez_en_tu_turno_no_en_el_del_oponente(self):
        for numero, zona, indice in (
                (2001, DEFENSA, 0), (2167, DEFENSA, 0), (2017, DEFENSA, 0),
                (2031, APOYO, 0), (2037, DEFENSA, 0), (2056, DEFENSA, 0),
                (2108, DEFENSA, 0), (2213, DEFENSA, 0)):
            with self.subTest(numero=numero):
                self._comprobar(numero, zona, indice, False)

    def test_c2254_sin_limite_de_turno(self):
        self.assertNotIn("limite", entrada_de_libertadores(2254)["activadas"][0])

    def test_c2048_c2244_limite_compartido_entre_copias(self):
        for numero, zona, indice in ((2048, DEFENSA, 0), (2244, RESERVA, 1)):
            m = Mesa(numero, zona)
            otra = m.poner(P0, numero, zona)
            m.turno(P0)
            self.assertTrue(any((a.objetivo or 0) == indice
                                for a in m.activas(otra)))
            m.activar(indice)
            m.seguir()
            self.assertFalse(any((a.objetivo or 0) == indice
                                 for a in m.activas(otra)), numero)


class DuracionesLibertadores(unittest.TestCase):

    def test_c2128_fuerza_solo_este_turno(self):
        m = Mesa(2128, APOYO)
        m.turno(P0)
        aliado = m.tipo_coste(P0, DEFENSA, ALIADO, 1)[0]
        antes = m.g.fuerza_efectiva(aliado)
        buscado = m.tipo_coste(P0, CASTILLO, ALIADO, 3)[0]
        m.activar(0)
        m.seguir(elegir=[aliado, buscado])
        self.assertEqual(m.g.fuerza_efectiva(aliado), antes + 3)
        m.pasar_turno()
        self.assertEqual(m.g.fuerza_efectiva(aliado), antes)

    def test_c2035_recargo_solo_el_proximo_turno(self):
        m = Mesa(2035, RESERVA)
        m.turno(P0)
        victima = m.tipo_coste(P1, MANO, ALIADO, 2)[0]
        nombre = m.db.get(victima.def_id).nombre
        m.activar(0)
        m.seguir(opcion=nombre)
        costes = []
        for _ in range(3):
            costes.append(m.g.coste_efectivo(victima, jugador=P1))
            m.pasar_turno()
        self.assertEqual(costes, [2, 3, 2])

    def test_c2008_c2174_cuentan_aliado_de_cualquiera(self):
        for numero in (2008, 2174):
            for duenno in (P0, P1):
                m = Mesa(numero, DEFENSA)
                m.turno(P0)
                aliado = m.tipo_coste(duenno, CEMENTERIO, ALIADO, 1)[0]
                quedan = m.tipo_coste(P1, CEMENTERIO, TOTEM)[0]
                m.g.desterrar_varias([aliado], fuente=m.carta)
                m.g.despachar_destierro_pendientes()
                m.seguir(elegir=[quedan])
                self.assertIsNot(quedan.zona, CEMENTERIO)
                self.assertTrue(m.eventos("robar"))

    def test_c2008_no_dispara_por_otro_tipo(self):
        m = Mesa(2008, DEFENSA)
        m.turno(P0)
        totem = m.tipo_coste(P1, APOYO, TOTEM, 1)[0]
        m.g.desterrar_varias([totem], fuente=m.carta)
        m.g.despachar_destierro_pendientes()
        self.assertFalse(m.g.elecciones)

    def test_c2008_destierro_por_una_habilidad_real(self):
        m = Mesa(2009, DEFENSA, propias=((2008, DEFENSA),))
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 3)[0]
        quedan = m.tipo_coste(P1, CEMENTERIO, TOTEM)[0]
        m.turno(P0)
        m.activar(1)
        m.seguir(elegir=[rival, quedan])
        self.assertIs(rival.zona, DESTIERRO)
        self.assertIsNot(quedan.zona, CEMENTERIO)

    def test_c2108_dispara_desde_mano_por_habilidad_de_aliado(self):
        m = Mesa(2108, MANO)
        copia = m.poner(P0, 2108, DEFENSA)
        rival = m.tipo_coste(P1, DEFENSA, ALIADO, 3)[0]
        quedan = m.tipo_coste(P1, CEMENTERIO, TOTEM)[0]
        m.turno(P0)
        m.activar(0, carta=copia, uids=(m.carta.uid,))
        m.seguir(elegir=[rival, quedan], opcion="barajar")
        self.assertIs(m.carta.zona, DESTIERRO)
        self.assertIsNot(quedan.zona, CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
