"""MD-PA: pruebas de las 66 interacciones dificiles.

Las cartas con prefijo ``FIC-MDPA-`` son ficticias de laboratorio: se crean en
un ``CardDb`` copiado por partida y nunca se cargan desde ``datos/``. Las cartas
reales se usan cuando el escenario lo permite.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, Zone, colocar, definicion_libre, eventos, partida,
    relleno,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.triggers import Disparador  # noqa: E402
from ficticias_md_pa import (  # noqa: E402
    anexar, arma_en, continua, entrada_observadora, ficha, partida_ficticia,
    poner, restriccion,
)

P0, P1 = 0, 1


def _portador_cap_dos(g, nombre="portadorCap", fuerza=3):
    return ficha(
        g, nombre, "Portador con capacidad doble", CardType.ALIADO, fuerza=fuerza,
        continuas=[continua(
            "fic:capPropia", "Puede portar dos Armas.",
            ambito="solo_fuente",
            efectos=[{"tipo": "capacidad_armas", "n": 2}],
        )],
    )


def _totem_cap_dos(g, jugador=P0):
    d = ficha(
        g, "totemCap2", "Totem de capacidad doble", CardType.TOTEM,
        continuas=[continua(
            "fic:cap2", "Tus Aliados pueden portar dos Armas.",
            ambito="aliados_propios",
            efectos=[{"tipo": "capacidad_armas", "n": 2}],
        )],
    )
    return poner(g, jugador, d, Zone.LINEA_APOYO)


def _arma_silencia(g, jugador=P0):
    d = ficha(
        g, "silencia", "Arma que silencia al portador", CardType.ARMA,
        coste=1, continuas=[continua(
            "fic:silencia", "El portador pierde su habilidad.",
            ambito="portador", efectos=[{"tipo": "silencia"}],
        )],
    )
    return d


class MD_PA_A_Capacidad(unittest.TestCase):
    def test_a01_segunda_arma_conserva_la_ultima_y_silencia(self):
        g = partida_ficticia(91001)
        portador = poner(g, P0, _portador_cap_dos(g, "pA1"), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(
            g, "armaA", "Arma A", CardType.ARMA, coste=1,
            continuas=[continua("fic:a", "El portador gana 1 de Fuerza.",
                                ambito="portador",
                                efectos=[{"tipo": "fuerza", "valor": 1}])],
        ), portador)
        b = arma_en(g, P0, _arma_silencia(g), portador)

        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIn(a, g.state.jugadores[P0].cementerio)

    def test_a02_la_salida_de_la_fuente_no_reanexa(self):
        g = partida_ficticia(91002)
        portador = poner(g, P0, _portador_cap_dos(g, "pA2"), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaA2", "Arma A", CardType.ARMA, coste=1),
                    portador)
        b = arma_en(g, P0, _arma_silencia(g), portador)
        g._revalidar_armas_estable()
        self.assertEqual(portador.armas, [b.uid])

        # B ya salio en la determinacion inicial; no vuelve aunque su salida
        # hipotetica hubiera devuelto capacidad.
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.LINEA_APOYO)
        self.assertTrue(C.silenciada(g, portador))

    def test_a03_capacidad_del_arma_y_orden_de_anexion(self):
        g = partida_ficticia(91003)
        portador = poner(g, P0, ficha(
            g, "portador3", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(
            g, "armaCap", "Arma que da capacidad", CardType.ARMA, coste=1,
            continuas=[continua("fic:cap", "El portador puede portar dos Armas.",
                                ambito="portador",
                                efectos=[{"tipo": "capacidad_armas", "n": 2}])],
        ), portador)
        b = arma_en(g, P0, ficha(g, "armaB3", "Arma B", CardType.ARMA, coste=1),
                    portador)
        self.assertEqual(g.capacidad_armas(portador), 2)

        E.perder_habilidad(g, P0, carta=a.uid)
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_a04_el_arma_entrante_no_se_autohabilita(self):
        g = partida_ficticia(91004)
        portador = poner(g, P0, ficha(
            g, "portador4", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma_en(g, P0, ficha(g, "armaA4", "Arma A", CardType.ARMA, coste=1),
                portador)
        b = ficha(
            g, "auto", "Arma que se autohabilita", CardType.ARMA, coste=1,
            continuas=[continua("fic:auto", "El portador puede portar dos Armas.",
                                ambito="portador",
                                efectos=[{"tipo": "capacidad_armas", "n": 2}])],
        )
        with self.assertRaises(GameError):
            g._validar_portador_arma(P0, poner(g, P0, b, Zone.MANO), portador.uid)

    def test_a08_ultima_portada_no_ultima_jugada(self):
        g = partida_ficticia(91008)
        portador = poner(g, P0, _portador_cap_dos(g, "pA8"), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaA8", "Arma A", CardType.ARMA, coste=1),
                    portador)
        # B no se "juega": se pone en juego y se anexa despues.
        b = ficha(g, "armaB8", "Arma B", CardType.ARMA, coste=1)
        b_inst = poner(g, P0, b, Zone.LINEA_APOYO)
        anexar(g, portador, b_inst)
        E.perder_habilidad(g, P0, carta=portador.uid, duracion="fin_de_turno")
        g._revalidar_armas_estable()

        self.assertIn(b_inst.uid, portador.armas)
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_a09_capacidad_ilimitada_cae_a_una(self):
        g = partida_ficticia(91009)
        fuente = ficha(
            g, "ilim", "Totem de capacidad ilimitada", CardType.TOTEM,
            continuas=[continua(
                "fic:ilim", "Tus Aliados pueden portar cualquier numero de Armas.",
                ambito="aliados_propios",
                efectos=[{"tipo": "capacidad_armas", "n": "ilimitada"}],
            )],
        )
        fuente_inst = poner(g, P0, fuente, Zone.LINEA_APOYO)
        portador = poner(g, P0, ficha(
            g, "portador9", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        armas = [arma_en(g, P0, ficha(
            g, f"arma9{i}", f"Arma {i}", CardType.ARMA, coste=1), portador)
            for i in range(4)]
        self.assertEqual(g.capacidad_armas(portador), 999)

        E.perder_habilidad(g, P0, carta=fuente_inst.uid)
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [armas[-1].uid])
        for arma in armas[:-1]:
            self.assertIs(arma.zona, Zone.CEMENTERIO)

    def test_a05_arma_con_peso_cero_no_consume_capacidad(self):
        g = partida_ficticia(91005)
        portador = poner(g, P0, _portador_cap_dos(g, "pA5"),
                         Zone.LINEA_DEFENSA)
        libre = arma_en(g, P0, ficha(
            g, "peso0", "Arma que no cuenta", CardType.ARMA, coste=1,
            continuas=[continua(
                "fic:peso0", "Esta Arma no cuenta para el limite.",
                ambito="fuente",
                efectos=[{"tipo": "peso_armas", "n": 0}])],
        ), portador)
        b = arma_en(g, P0, ficha(g, "pesoB", "Arma B", CardType.ARMA, coste=1),
                    portador)
        c = arma_en(g, P0, ficha(g, "pesoC", "Arma C", CardType.ARMA, coste=1),
                    portador)
        self.assertEqual(g.peso_arma(libre), 0)
        self.assertEqual(sum(g.peso_arma(x) for x in (libre, b, c)), 2)

        # Al caer la capacidad a 1, el peso total 2 excede: sale la positiva
        # mas antigua (B); el Arma de peso 0 no se elige para compensar.
        E.perder_habilidad(g, P0, carta=portador.uid)
        g._revalidar_armas_estable()

        self.assertIn(libre.uid, portador.armas)
        self.assertIn(c.uid, portador.armas)
        self.assertIs(b.zona, Zone.CEMENTERIO)

    def test_a05_peso_cero_permite_segunda_arma(self):
        g = partida_ficticia(910051)
        portador = poner(g, P0, ficha(
            g, "pA5b", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        libre = arma_en(g, P0, ficha(
            g, "peso0b", "Arma que no cuenta", CardType.ARMA, coste=1,
            continuas=[continua(
                "fic:peso0b", "Esta Arma no cuenta para el limite.",
                ambito="fuente",
                efectos=[{"tipo": "peso_armas", "n": 0}])],
        ), portador)
        normal = poner(g, P0, ficha(
            g, "normalA5", "Arma normal", CardType.ARMA, coste=1),
            Zone.LINEA_APOYO)
        self.assertIs(g._validar_portador_arma(P0, normal, portador.uid),
                      portador)
        anexar(g, portador, normal)
        g._revalidar_armas_estable()
        self.assertEqual(portador.armas, [libre.uid, normal.uid])

    def test_a06_peso_cero_silenciado_vuelve_a_contar(self):
        g = partida_ficticia(91006)
        portador = poner(g, P0, ficha(
            g, "pA6", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        libre = arma_en(g, P0, ficha(
            g, "peso0A6", "Arma que no cuenta", CardType.ARMA, coste=1,
            continuas=[continua(
                "fic:peso0A6", "Esta Arma no cuenta para el limite.",
                ambito="fuente",
                efectos=[{"tipo": "peso_armas", "n": 0}])],
        ), portador)
        normal = arma_en(g, P0, ficha(
            g, "normalA6", "Arma normal", CardType.ARMA, coste=1), portador)
        self.assertEqual(g.peso_arma(libre), 0)
        self.assertEqual(sum(g.peso_arma(x) for x in (libre, normal)), 1)

        E.perder_habilidad(g, P0, carta=libre.uid)
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [normal.uid])
        self.assertIs(libre.zona, Zone.CEMENTERIO)
        self.assertIs(normal.zona, Zone.LINEA_APOYO)

        g.state.expirar_efectos_fin_turno()
        g._revalidar_armas_estable()
        self.assertEqual(portador.armas, [normal.uid])
        self.assertIs(libre.zona, Zone.CEMENTERIO)

    def test_a10_prohibicion_de_portar_expulsa_todas(self):
        g = partida_ficticia(91010)
        portador = poner(g, P0, ficha(
            g, "portador10", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaA10", "Arma A", CardType.ARMA, coste=1),
                    portador)
        b = ficha(
            g, "prohibe", "Arma que prohibe portar", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                "fic:no_portar", "El portador no puede portar Armas.",
                objetivo="portador", prohibe="portar_arma",
                alcance="ambos")],
        )
        b_inst = poner(g, P0, b, Zone.LINEA_APOYO)
        anexar(g, portador, b_inst)
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b_inst.zona, Zone.CEMENTERIO)


class MD_PA_B_Concesiones(unittest.TestCase):
    def test_b07_entra_sin_habilidad_recibe_arma(self):
        g = partida_ficticia(92007)
        d = ficha(g, "portadorB7", "Portador", CardType.ALIADO, fuerza=3)
        portador = poner(g, P0, d, Zone.MANO)
        g.state.registrar_entrada_sin_habilidad(
            controlador=P0, tipos=(CardType.ALIADO,), fuente=None, jugador=P0)
        g.state.mover(portador, Zone.LINEA_DEFENSA, razon="test_b07")
        self.assertTrue(C.silenciada(g, portador))

        arma = arma_en(g, P0, ficha(
            g, "armaB7", "Arma de regalo", CardType.ARMA, coste=1,
            continuas=[continua(
                "fic:regalo", "El portador gana Indestructible y 2 de Fuerza.",
                ambito="portador",
                efectos=[{"tipo": "keyword", "keyword": "indestructible"},
                         {"tipo": "fuerza", "valor": 2}],
            )],
        ), portador)

        self.assertTrue(C.silenciada(g, portador))
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)
        self.assertEqual(g.fuerza_efectiva(portador), 5)
        self.assertIn(arma.uid, portador.armas)

    def test_b08_silencio_simultaneo_usa_estado_previo(self):
        g = partida_ficticia(92008)
        portador = poner(g, P0, ficha(
            g, "portadorB8", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        protector = arma_en(g, P0, ficha(
            g, "protB8", "Arma protectora", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                "fic:prot", "El portador no puede perder su habilidad.",
                objetivo="portador", prohibe="perder_habilidad")],
        ), portador)

        hechas = E._silenciar_cartas(
            g, P0, [protector, portador], fuente=None,
            duracion="fin_de_turno", copias=False, no_sale=False,
            simultaneo=True)

        self.assertEqual(hechas, [protector.uid])
        self.assertTrue(C.silenciada(g, protector))
        self.assertFalse(C.silenciada(g, portador))


class MD_PA_C_Proteccion(unittest.TestCase):
    def _protege_portador(self, g, nombre="prot"):
        return ficha(
            g, nombre, "Arma que protege al portador", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                f"fic:{nombre}", "El portador no puede perder su habilidad.",
                objetivo="portador", prohibe="perder_habilidad")],
        )

    def test_c01_el_arma_protege_solo_a_su_portador(self):
        g = partida_ficticia(93001)
        portador = poner(g, P0, ficha(
            g, "pC1", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ficha(
            g, "bC1", "Otro Aliado", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, self._protege_portador(g), portador)

        self.assertTrue(C.protegida(g, portador))
        self.assertFalse(C.protegida(g, otro))
        self.assertEqual(E.perder_habilidad(g, P1, carta=portador.uid), [])
        self.assertEqual(E.perder_habilidad(g, P1, carta=otro.uid), [otro.uid])

        E.perder_habilidad(g, P0, carta=arma.uid)
        self.assertFalse(C.protegida(g, portador))
        self.assertEqual(E.perder_habilidad(g, P1, carta=portador.uid),
                         [portador.uid])

    def test_c02_dos_armas_una_protege_y_otra_silencia(self):
        g = partida_ficticia(93002)
        _totem_cap_dos(g)
        portador = poner(g, P0, ficha(
            g, "pC2", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        protector = arma_en(g, P0, self._protege_portador(g, "protC2"), portador)
        silenciador = arma_en(g, P0, _arma_silencia(g), portador)

        self.assertTrue(C.protegida(g, portador))
        self.assertFalse(C.silenciada(g, portador))

        E.perder_habilidad(g, P0, carta=protector.uid)
        g._revalidar_armas_estable()
        self.assertTrue(C.silenciada(g, portador))
        self.assertIn(silenciador.uid, portador.armas)

    def test_c03_orden_de_silenciar_al_protector(self):
        g = partida_ficticia(93003)
        _totem_cap_dos(g)
        portador = poner(g, P0, ficha(
            g, "pC3", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        protector = arma_en(g, P0, self._protege_portador(g, "protC3"), portador)
        arma_en(g, P0, _arma_silencia(g), portador)

        # Protector primero: cesa la proteccion y luego el Aliado pierde.
        E.perder_habilidad(g, P0, carta=protector.uid)
        self.assertEqual(E.perder_habilidad(g, P1, carta=portador.uid),
                         [portador.uid])

    def test_c05_proteccion_impresa_vs_externa(self):
        g = partida_ficticia(93005)
        portador = poner(g, P0, ficha(
            g, "pC5", "Portador con proteccion impresa", CardType.ALIADO,
            fuerza=3, continuas=[continua(
                "fic:propia", "No puede perder su habilidad.",
                ambito="solo_fuente",
                efectos=[{"tipo": "no_pierde_habilidad"}])],
        ), Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, self._protege_portador(g, "protC5"), portador)

        self.assertTrue(C.protegida(g, portador))
        E.perder_habilidad(g, P0, carta=arma.uid)
        self.assertTrue(C.protegida(g, portador))
        self.assertEqual(E.perder_habilidad(g, P1, carta=portador.uid), [])

    def test_c06_no_ganar_y_no_perder(self):
        g = partida_ficticia(93006)
        portador = poner(g, P0, ficha(
            g, "pC6", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma_en(g, P0, self._protege_portador(g, "protC6"), portador)
        g.restricciones_declaradas[portador.def_id] = [
            C._Declaracion(clave="fic:no_ganar", texto="No puede ganar habilidades.",
                           objetivo="propia", prohibe="ganar_habilidad")]

        self.assertEqual(E.perder_habilidad(g, P1, carta=portador.uid), [])
        self.assertEqual(E.conceder_keyword(
            g, P0, keyword="furia", carta=portador.uid), [])
        self.assertTrue(E.modificar_fuerza(
            g, P0, carta=portador.uid, n=2, signo="gana",
            duracion="fin_de_turno"))
        self.assertEqual(g.fuerza_efectiva(portador), 5)

    def test_c07_proteccion_frente_a_efectos_oponentes(self):
        g = partida_ficticia(93007)
        portador = poner(g, P0, ficha(
            g, "pC7", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma_en(g, P0, ficha(
            g, "protC7", "Arma inmune a oponentes", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                "fic:inmune", "El portador no puede ser afectado por efectos oponentes.",
                objetivo="portador", prohibe="ser_afectado",
                fuentes_bloqueadas="oponente")],
        ), portador)
        fuente_rival = poner(g, P1, ficha(
            g, "fuenteC7", "Fuente rival", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)
        fuente_propia = poner(g, P0, ficha(
            g, "fuenteC7b", "Fuente propia", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)

        self.assertEqual(E.perder_habilidad(
            g, P1, carta=portador.uid, fuente=fuente_rival), [])
        self.assertEqual(E.perder_habilidad(
            g, P0, carta=portador.uid, fuente=fuente_propia), [portador.uid])


class MD_PA_D_Momentos(unittest.TestCase):
    def test_d01_cuando_portes_observa_solo_al_portador(self):
        g = partida_ficticia(94001)
        portador = poner(g, P0, ficha(
            g, "pD1", "Portador observador", CardType.ALIADO, fuerza=3,
            programa=[entrada_observadora(
                "fic:portada", [{"v": "robar", "params": {"n": 1}}],
                tipos=["Arma"], portador=True)],
        ), Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ficha(
            g, "pD1b", "Otro Aliado", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        # El mismo observador en otro Aliado no debe dispararse.
        otro_prog = entrada_observadora(
            "fic:portada2", [{"v": "robar", "params": {"n": 1}}],
            tipos=["Arma"], portador=True)
        g.habilidades[otro.def_id] = {"programa": [otro_prog]}
        g.registrar_habilidades_de(otro)

        arma = ficha(
            g, "armaD1", "Arma que silencia al entrar", CardType.ARMA, coste=1,
            continuas=[continua("fic:silD1", "El portador pierde su habilidad.",
                                ambito="portador", efectos=[{"tipo": "silencia"}])],
        )
        arma_inst = poner(g, P0, arma, Zone.MANO)
        mano0 = len(g.state.jugadores[P0].mano)
        g.state.mover(arma_inst, Zone.LINEA_APOYO, razon="arma_equipada",
                      controlador=P0)
        anexar(g, portador, arma_inst)
        self.assertTrue(C.silenciada(g, portador))
        g._registrar_y_disparar_etb(arma_inst)

        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 - 1)
        self.assertFalse(any(
            e.datos.get("carta") == portador.uid
            and not e.datos.get("suprimida")
            for e in eventos(g, "entrada_dispara")))

    def test_d07_la_capacidad_que_vence_revalida(self):
        g = partida_ficticia(94007)
        portador = poner(g, P0, ficha(
            g, "pD7", "Portador con capacidad propia", CardType.ALIADO, fuerza=3,
            continuas=[continua("fic:capD7", "Puede portar dos Armas.",
                                ambito="solo_fuente",
                                efectos=[{"tipo": "capacidad_armas", "n": 2}])],
        ), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaD7a", "Arma A", CardType.ARMA, coste=1),
                    portador)
        b = arma_en(g, P0, ficha(g, "armaD7b", "Arma B", CardType.ARMA, coste=1),
                    portador)
        self.assertEqual(g.capacidad_armas(portador), 2)

        # La fuente temporal cesa justo en el cierre del turno; el chequeo de
        # estado debe ocurrir ahi, no en la siguiente accion.
        g.continuas_declaradas[portador.def_id] = []
        g._concluir_efectos_de_turno()

        self.assertEqual(portador.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)


class MD_PA_E_Control(unittest.TestCase):
    def test_e01_duenos_distintos_y_ultima_portada(self):
        g = partida_ficticia(94001)
        _totem_cap_dos(g)
        portador = poner(g, P0, ficha(
            g, "pE1", "Portador", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA, controlador=P1)
        a = arma_en(g, P0, ficha(g, "armaE1a", "Arma de P0", CardType.ARMA,
                                 coste=1), portador)
        b = arma_en(g, P1, ficha(g, "armaE1b", "Arma de P1", CardType.ARMA,
                                 coste=1), portador)
        # Quitar la capacidad externa: se conserva la ultima (B) y A va al
        # Cementerio de su dueno (P0).
        fuente = next(c for j in g.state.jugadores for z in (Zone.LINEA_APOYO,)
                      for c in j.zona(z) if c.def_id in g.continuas_declaradas)
        g.state.mover(fuente, Zone.CEMENTERIO, razon="test_e01")
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIn(a, g.state.jugadores[P0].cementerio)

    def test_e02_cambio_de_control_y_silencio_posterior(self):
        g = partida_ficticia(94002)
        portador = poner(g, P0, _portador_cap_dos(g, "pE2"),
                         Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaE2a", "Arma A", CardType.ARMA,
                                 coste=1), portador)
        b = arma_en(g, P0, ficha(g, "armaE2b", "Arma B", CardType.ARMA,
                                 coste=1), portador)
        self.assertEqual(E.ganar_control(g, P1, carta=portador.uid),
                         [portador.uid])
        self.assertEqual(portador.armas, [a.uid, b.uid])
        self.assertEqual(a.controller, P1)

        E.perder_habilidad(g, P1, carta=portador.uid)
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_e06_prohibicion_de_cambiar_control_cesa_al_silenciar(self):
        g = partida_ficticia(94006)
        portador = poner(g, P0, ficha(
            g, "pE6", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, ficha(
            g, "armaE6", "Arma que fija el control", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                "fic:no_control", "El portador no puede cambiar de controlador.",
                objetivo="portador", prohibe="cambiar_control")],
        ), portador)

        self.assertEqual(E.ganar_control(g, P1, carta=portador.uid), [])
        E.perder_habilidad(g, P0, carta=arma.uid)
        self.assertEqual(E.ganar_control(g, P1, carta=portador.uid),
                         [portador.uid])

    def test_e08_arma_anexada_sigue_al_portador_y_conserva_apoyo(self):
        g = partida_ficticia(94008)
        portador = poner(g, P0, ficha(
            g, "pE8", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, ficha(
            g, "armaE8", "Arma", CardType.ARMA, coste=1), portador)

        self.assertEqual(E.ganar_control(g, P1, carta=portador.uid),
                         [portador.uid])

        self.assertEqual(portador.controller, P1)
        self.assertEqual(arma.controller, P1)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador.armas)

    def test_e08_arma_sola_cambia_de_portador_y_queda_en_apoyo(self):
        g = partida_ficticia(940081)
        viejo = poner(g, P0, ficha(
            g, "pE8a", "Portador viejo", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, ficha(
            g, "armaE8b", "Arma", CardType.ARMA, coste=1), viejo)
        nuevo = poner(g, P1, ficha(
            g, "pE8b", "Portador nuevo", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)

        self.assertEqual(E.ganar_control(
            g, P1, carta=arma.uid, portador=nuevo.uid), [arma.uid])

        self.assertEqual(arma.controller, P1)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertNotIn(arma.uid, viejo.armas)
        self.assertIn(arma.uid, nuevo.armas)

    def test_e04_condiciones_iniciales_frente_a_continuas(self):
        g = partida_ficticia(940041)
        _totem_cap_dos(g)
        portador = poner(g, P0, ficha(
            g, "pE4", "Portador Fuerza 5", CardType.ALIADO, fuerza=5),
            Zone.LINEA_DEFENSA)
        inicial = ficha(
            g, "armaE4i", "Arma con requisito inicial", CardType.ARMA, coste=1,
            requisitos={"fuerza_min": 5})
        continua = ficha(
            g, "armaE4c", "Arma con requisito continuo", CardType.ARMA, coste=1,
            requisitos_continuos={"fuerza_min": 5})
        w1 = arma_en(g, P0, inicial, portador)
        w2 = arma_en(g, P0, continua, portador)
        # La capacidad no es el objeto de esta prueba: se anexan directamente.
        portador.fuerza_mod = -2
        g._revalidar_armas_estable()

        self.assertIn(w1.uid, portador.armas)       # inicial: no se revalida
        self.assertNotIn(w2.uid, portador.armas)    # continua: si se revalida
        self.assertIs(w2.zona, Zone.CEMENTERIO)

    def test_e04_no_se_inventa_requisito_por_controlador(self):
        g = partida_ficticia(940042)
        portador = poner(g, P0, ficha(
            g, "pE4b", "Portador", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)
        arma = ficha(
            g, "armaE4b", "Arma con clave desconocida", CardType.ARMA, coste=1,
            requisitos_continuos={"controlador": P0})
        w = poner(g, P0, arma, Zone.LINEA_APOYO)
        self.assertFalse(g._cumple_requisitos_portador(
            w, portador, continuo=True))

    def test_e07_fin_del_control_temporal_no_reanexa(self):
        g = partida_ficticia(94007)
        portador = poner(g, P0, _portador_cap_dos(g, "pE7"),
                         Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaE7a", "Arma A", CardType.ARMA,
                                 coste=1), portador)
        b = arma_en(g, P0, ficha(g, "armaE7b", "Arma B", CardType.ARMA,
                                 coste=1), portador)
        E.ganar_control(g, P1, carta=portador.uid, duracion="turno")
        E.perder_habilidad(g, P1, carta=portador.uid)
        g._revalidar_armas_estable()
        self.assertEqual(portador.armas, [b.uid])

        g._concluir_efectos_de_turno()
        self.assertEqual(portador.controller, P0)
        self.assertEqual(portador.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)


class MD_PA_F_Conversion(unittest.TestCase):
    def test_f01_arma_convertida_en_aliado_rompe_anexion(self):
        g = partida_ficticia(95001)
        portador = poner(g, P0, ficha(
            g, "pF1", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(
            g, "armaF1", "Arma que da capacidad", CardType.ARMA, coste=1,
            continuas=[continua("fic:capF1", "El portador puede portar dos Armas.",
                                ambito="portador",
                                efectos=[{"tipo": "capacidad_armas", "n": 2}])],
        ), portador)
        b = arma_en(g, P0, ficha(g, "armaF1b", "Arma B", CardType.ARMA, coste=1),
                    portador)
        E.convertir(g, P0, carta=a.uid, a="aliado", duracion="fin_de_turno")
        g._revalidar_armas_estable()

        self.assertNotIn(a.uid, portador.armas)
        self.assertIn(b.uid, portador.armas)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(portador), 1)

    def test_f04_arma_convertida_en_totem_rompe_anexion(self):
        g = partida_ficticia(95004)
        portador = poner(g, P0, ficha(
            g, "pF4", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(g, "armaF4", "Arma A", CardType.ARMA, coste=1),
                    portador)
        E.convertir(g, P0, carta=a.uid, a="totem", duracion="fin_de_turno")
        g._revalidar_armas_estable()

        self.assertNotIn(a.uid, portador.armas)
        self.assertIs(a.zona, Zone.LINEA_APOYO)

    def test_f06_requisito_categorico_silenciable(self):
        g = partida_ficticia(95006)
        portador = poner(g, P0, ficha(
            g, "pF6", "Portador Bestia", CardType.ALIADO, fuerza=3,
            raza="Bestia", raza_slug="bestia"), Zone.LINEA_DEFENSA)
        arma = ficha(
            g, "armaF6", "Arma solo para Bestias", CardType.ARMA, coste=1,
            requisitos_continuos={"raza": "Bestia"},
            requisitos_silenciables=True,
        )
        w = arma_en(g, P0, arma, portador)
        self.assertIn(w.uid, portador.armas)

        E.perder_habilidad(g, P0, carta=w.uid)
        E.convertir(g, P0, carta=portador.uid, raza="Humano",
                    duracion="permanente")
        g._revalidar_armas_estable()
        self.assertIn(w.uid, portador.armas)

        g.state.expirar_efectos_fin_turno()
        g._revalidar_armas_estable()
        self.assertNotIn(w.uid, portador.armas)
        self.assertIs(w.zona, Zone.CEMENTERIO)

    def test_f07_conversion_sin_habilidad_no_la_impide_la_proteccion(self):
        g = partida_ficticia(95007)
        portador = poner(g, P0, ficha(
            g, "pF7", "Portador", CardType.ALIADO, fuerza=3,
            habilidad="Habilidad impresa."), Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, ficha(
            g, "protF7", "Arma protectora", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                "fic:protF7", "El portador no puede perder su habilidad.",
                objetivo="portador", prohibe="perder_habilidad")],
        ), portador)

        E.convertir(g, P0, carta=portador.uid, a="mismo_tipo",
                    sin_habilidad=True, duracion="fin_de_turno")

        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(g.state.definicion_efectiva(portador).habilidad, "")
        self.assertIn(arma.uid, portador.armas)


class MD_PA_G_Requisitos(unittest.TestCase):
    def test_g01_el_arma_no_aporta_su_propia_fuerza_al_requisito(self):
        g = partida_ficticia(96001)
        portador = poner(g, P0, ficha(
            g, "pG1", "Portador Fuerza 3", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)
        arma = ficha(
            g, "armaG1", "Arma para Fuerza 5", CardType.ARMA, coste=1,
            requisitos={"fuerza_min": 5},
            continuas=[continua("fic:+2G1", "El portador gana 2 de Fuerza.",
                                ambito="portador",
                                efectos=[{"tipo": "fuerza", "valor": 2}])],
        )
        w = poner(g, P0, arma, Zone.LINEA_APOYO)
        with self.assertRaises(GameError):
            g._validar_portador_arma(P0, w, portador.uid)

        E.modificar_fuerza(g, P0, carta=portador.uid, n=2, signo="gana",
                           duracion="fin_de_turno")
        self.assertIs(g._validar_portador_arma(P0, w, portador.uid), portador)
        anexar(g, portador, w)
        self.assertEqual(g.fuerza_efectiva(portador), 7)

    def test_g04_raza_concedida_por_arma_permite_otra(self):
        g = partida_ficticia(96004)
        portador = poner(g, P0, ficha(
            g, "pG4", "Portador Humano", CardType.ALIADO, fuerza=3,
            raza="Humano", raza_slug="humano"), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(
            g, "armaG4a", "Arma que concede raza", CardType.ARMA, coste=1,
            continuas=[continua("fic:razaG4", "El portador es de raza Bestia.",
                                ambito="portador",
                                efectos=[{"tipo": "raza", "raza": "Bestia",
                                          "raza_slug": "bestia"},
                                         {"tipo": "capacidad_armas", "n": 2}]),
                       ],
        ), portador)
        b = ficha(
            g, "armaG4b", "Arma para Bestias", CardType.ARMA, coste=1,
            requisitos_continuos={"raza": "Bestia"},
        )
        b_inst = poner(g, P0, b, Zone.LINEA_APOYO)
        self.assertIs(g._validar_portador_arma(P0, b_inst, portador.uid),
                      portador)
        anexar(g, portador, b_inst)
        self.assertEqual(g.raza_efectiva(portador), ("Bestia", "bestia"))

        E.perder_habilidad(g, P0, carta=a.uid)
        g._revalidar_armas_estable()

        self.assertNotIn(b_inst.uid, portador.armas)
        self.assertIs(b_inst.zona, Zone.CEMENTERIO)

    def test_g06_gog_bajo_marca_justos_duplica_la_ganancia(self):
        from test_cartas_oleada3_fuerza import responder

        g = partida(960061)
        gog = colocar(g, P0, 82, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(gog)
        objetivo = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(objetivo)
        E.aplicar(g, ["marca_justos"], P0)

        g._registrar_y_disparar_etb(gog)
        responder(g, elegir=[objetivo.uid])

        # Gog da +2 por efecto; la Marca lo convierte en min(2*2, 4) = +4.
        self.assertEqual(g.fuerza_efectiva(objetivo), base + 4)

    def test_g06_perder_aura_no_es_reduccion_bloqueada_por_marca(self):
        g = partida_ficticia(960062)
        portador = poner(g, P0, ficha(
            g, "pG6", "Portador", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, ficha(
            g, "armaG6", "Arma con +2 continuo", CardType.ARMA, coste=1,
            continuas=[continua("fic:+2G6", "El portador gana 2 de Fuerza.",
                                ambito="portador",
                                efectos=[{"tipo": "fuerza", "valor": 2}])],
        ), portador)
        self.assertEqual(g.fuerza_efectiva(portador), 5)
        E.aplicar(g, ["marca_justos"], P0)

        E.perder_habilidad(g, P0, carta=arma.uid)
        g._revalidar_armas_estable()

        # La desaparicion de una continua es recomputacion, no una reduction
        # por efecto que la Marca deba bloquear.
        self.assertEqual(g.fuerza_efectiva(portador), 3)
        self.assertFalse(eventos(g, "fuerza_bloqueada_marca_justos"))

    def test_g05_requisitos_mutuos_hasta_punto_fijo(self):
        g = partida_ficticia(96005)
        portador = poner(g, P0, ficha(
            g, "pG5", "Portador Fuerza 3", CardType.ALIADO, fuerza=3),
            Zone.LINEA_DEFENSA)
        a = ficha(
            g, "armaG5a", "Arma A", CardType.ARMA, coste=1,
            requisitos_continuos={"fuerza_min": 5},
            continuas=[continua("fic:+1a", "El portador gana 1 de Fuerza.",
                                ambito="portador",
                                efectos=[{"tipo": "fuerza", "valor": 1}])],
        )
        b = ficha(
            g, "armaG5b", "Arma B", CardType.ARMA, coste=1,
            requisitos_continuos={"fuerza_min": 5},
            continuas=[continua("fic:+1b", "El portador gana 1 de Fuerza.",
                                ambito="portador",
                                efectos=[{"tipo": "fuerza", "valor": 1}])],
        )
        # Colocacion directa: el escenario parte de ambas ya anexadas.
        a_inst = poner(g, P0, a, Zone.LINEA_APOYO)
        b_inst = poner(g, P0, b, Zone.LINEA_APOYO)
        anexar(g, portador, a_inst)
        anexar(g, portador, b_inst)
        self.assertEqual(g.fuerza_efectiva(portador), 5)

        g.state.mover(b_inst, Zone.CEMENTERIO, razon="test_g05")
        g._revalidar_armas_estable()

        self.assertNotIn(a_inst.uid, portador.armas)
        self.assertIs(a_inst.zona, Zone.CEMENTERIO)


class MD_PA_H_Circular(unittest.TestCase):
    def test_h04_salida_concede_al_ultimo_portador(self):
        g = partida_ficticia(97004)
        portador = poner(g, P0, ficha(
            g, "pH4", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        arma = arma_en(g, P0, ficha(g, "armaH4", "Arma", CardType.ARMA, coste=1),
                       portador)
        g.registro.registrar(arma.uid, Disparador(
            "salida", "fic:salidaH4", ["conceder_keyword"],
            params={"programa": [{
                "v": "conceder_keyword",
                "params": {"keyword": "indestructible",
                           "carta": {"ref": "portador"},
                           "duracion": "turno"},
            }]},
        ))
        g.destruir(arma)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)

    def test_h03_dos_armas_invalidas_salen_antes_de_disparar(self):
        g = partida_ficticia(97003)
        portador = poner(g, P0, ficha(
            g, "pH3", "Portador", CardType.ALIADO, fuerza=3), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(
            g, "armaH3a", "Arma A invalida", CardType.ARMA, coste=1,
            requisitos_continuos={"fuerza_min": 99}), portador)
        b = arma_en(g, P0, ficha(
            g, "armaH3b", "Arma B invalida", CardType.ARMA, coste=1,
            requisitos_continuos={"fuerza_min": 99}), portador)
        g._revalidar_armas_estable()

        self.assertEqual(portador.armas, [])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)

    def test_h08_proteccion_capacidad_y_silencio(self):
        g = partida_ficticia(97008)
        portador = poner(g, P0, _portador_cap_dos(g, "pH8"),
                         Zone.LINEA_DEFENSA)
        protector = arma_en(g, P0, ficha(
            g, "protH8", "Arma protectora", CardType.ARMA, coste=1,
            restricciones=[restriccion(
                "fic:protH8", "El portador no puede perder su habilidad.",
                objetivo="portador", prohibe="perder_habilidad")],
        ), portador)
        otra = arma_en(g, P0, ficha(
            g, "armaH8b", "Arma B", CardType.ARMA, coste=1), portador)
        self.assertTrue(C.protegida(g, portador))

        # El efecto negativo alcanza primero al protector; luego al portador.
        E.perder_habilidad(g, P0, carta=protector.uid)
        self.assertFalse(C.protegida(g, portador))
        E.perder_habilidad(g, P0, carta=portador.uid)
        g._revalidar_armas_estable()

        self.assertTrue(C.silenciada(g, portador))
        self.assertEqual(portador.armas, [otra.uid])
        self.assertIs(protector.zona, Zone.CEMENTERIO)

    def test_h07_cascada_de_salidas_hasta_punto_fijo(self):
        g = partida_ficticia(97007)
        p1 = poner(g, P0, ficha(g, "pH7a", "Portador 1", CardType.ALIADO,
                                fuerza=3), Zone.LINEA_DEFENSA)
        a = arma_en(g, P0, ficha(
            g, "armaH7a", "Arma A que da capacidad", CardType.ARMA, coste=1,
            continuas=[continua("fic:capH7a", "El portador puede portar dos Armas.",
                                ambito="portador",
                                efectos=[{"tipo": "capacidad_armas", "n": 2}])],
        ), p1)
        b = arma_en(g, P0, ficha(g, "armaH7b", "Arma B", CardType.ARMA, coste=1),
                    p1)
        p2 = poner(g, P0, ficha(g, "pH7b", "Portador 2", CardType.ALIADO,
                                fuerza=3), Zone.LINEA_DEFENSA)
        d = arma_en(g, P0, ficha(
            g, "armaH7d", "Arma D", CardType.ARMA, coste=1,
            continuas=[continua("fic:capH7", "El portador puede portar dos Armas.",
                                ambito="portador",
                                efectos=[{"tipo": "capacidad_armas", "n": 2}])],
        ), p2)
        e = arma_en(g, P0, ficha(g, "armaH7e", "Arma E", CardType.ARMA, coste=1),
                    p2)
        f = arma_en(g, P0, ficha(g, "armaH7f", "Arma F", CardType.ARMA, coste=1),
                    p2)
        g.registro.registrar(a.uid, Disparador(
            "salida", "fic:salidaH7", ["perder_habilidad"],
            params={"programa": [{
                "v": "perder_habilidad",
                "params": {"carta": d.uid, "duracion": "fin_de_turno"},
            }]},
        ))
        # Silenciar A le quita la capacidad a p1: sale A; su salida silencia D
        # y la capacidad de p2 cae, por lo que D y E salen y queda F.
        E.perder_habilidad(g, P0, carta=a.uid)
        g._revalidar_armas_estable()

        self.assertEqual(p1.armas, [b.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(p2.armas, [f.uid])
        self.assertIs(d.zona, Zone.CEMENTERIO)
        self.assertIs(e.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
