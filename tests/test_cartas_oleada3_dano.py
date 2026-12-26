"""F4 oleada 3 / D.DANO 1B-1: cartas conectadas (``datos/programas/oleada3_dano.json``).

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``):

* #033 Enoc — «Una vez por turno, Roba dos cartas o un Aliado hace doble dano de
  combate por el turno» (la reduccion de coste sigue pendiente de D.COSTE).
* #077 Moloch — «los Aliados bloqueados no hacen dano» y el tope de tres
  atacantes (la activada de los Cementerios sigue pendiente).
* #223 Hem Hem Real — «una vez por turno, un Aliado no hace dano de combate este
  turno» (la segunda clausula, Subir el propio Oro como coste, sigue pendiente).

El contrato del motor esta en ``test_dano_modificadores.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, eventos, jugar_desde_mano,
    partida, relleno,
)
from test_cartas_oleada3_fuerza import activar, responder  # noqa: E402
from test_dano_modificadores import dano_recibido, preparar_combate  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import modificador_dano_combate  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


class C033Enoc(PlantillaCartas):
    def test_c033_entrada_del_catalogo(self):
        e = self.assert_entrada(33, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual([op["id"] for op in e["activadas"][0]["opciones"]],
                         ["robar_dos", "doble_dano"])
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def test_c033_opcion_robar_dos_cartas(self):
        g = partida(61)
        enoc = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 10)
        mano = len(g.state.jugadores[P0].mano)
        activar(g, enoc, 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c033_opcion_doble_dano_a_un_aliado_rival(self):
        g = partida(62)
        enoc = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        objetivo = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        activar(g, enoc, 1, objetivo.uid)
        self.assertEqual(modificador_dano_combate(objetivo), "doble")

    def test_c033_el_doble_duplica_el_dano_en_combate(self):
        g = partida(63)
        enoc = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, enoc, 1, enoc.uid)
        n0 = preparar_combate(g, enoc)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 2 * g.fuerza_efectiva(enoc))

    def test_c033_una_vez_por_turno(self):
        g = partida(64)
        enoc = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 10)
        activar(g, enoc, 0)
        self.assertEqual(activaciones(g, enoc), [])


class C077Moloch(PlantillaCartas):
    def test_c077_entrada_del_catalogo(self):
        e = self.assert_entrada(77, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(len(e["restricciones"]), 1)
        self.assertEqual(e["restricciones"][0]["prohibe"],
                         "limite_atacantes")

    def test_c077_los_bloqueados_no_hacen_dano(self):
        g = partida(71)
        colocar(g, P1, 77, Zone.LINEA_APOYO)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # 5
        b = colocar(g, P1, 158, Zone.LINEA_DEFENSA)  # 3
        n0 = preparar_combate(g, a, b)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)
        self.assertIs(b.zona, Zone.CEMENTERIO)

    def test_c077_el_no_bloqueado_sigue_haciendo_dano(self):
        g = partida(72)
        colocar(g, P1, 77, Zone.LINEA_APOYO)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), g.fuerza_efectiva(a))

    def test_c077_tope_de_tres_atacantes_por_jugador(self):
        g = partida(73)
        colocar(g, P1, 77, Zone.LINEA_APOYO)
        self.assertEqual(C.limite_atacantes(g, P0), 3)
        self.assertEqual(C.limite_atacantes(g, P1), 3)


class C223HemHemReal(PlantillaCartas):
    def test_c223_entrada_del_catalogo(self):
        e = self.assert_entrada(223, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def test_c223_un_aliado_no_hace_dano_de_combate_este_turno(self):
        g = partida(81)
        oro = colocar(g, P0, 223, Zone.RESERVA_ORO)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, oro, 0, objetivo.uid)
        self.assertEqual(modificador_dano_combate(objetivo), "anula")

    def test_c223_el_objetivo_puede_ser_un_aliado_rival(self):
        g = partida(82)
        oro = colocar(g, P0, 223, Zone.RESERVA_ORO)
        objetivo = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        activar(g, oro, 0, objetivo.uid)
        self.assertEqual(modificador_dano_combate(objetivo), "anula")

    def test_c223_una_vez_por_turno(self):
        g = partida(83)
        oro = colocar(g, P0, 223, Zone.RESERVA_ORO)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, oro, 0, objetivo.uid)
        self.assertEqual([a for a in activaciones(g, oro)
                          if a.objetivo == 0], [])

    def test_c223_el_dano_queda_en_cero_en_el_combate(self):
        g = partida(84)
        oro = colocar(g, P0, 223, Zone.RESERVA_ORO)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, oro, 0, objetivo.uid)
        n0 = preparar_combate(g, objetivo)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)


class C186CarroEgipcio(PlantillaCartas):
    def test_c186_entrada_del_catalogo(self):
        e = self.assert_entrada(186, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")

    def _montar(self, seed=91):
        g = partida(seed)
        carro = colocar(g, P0, 186, Zone.LINEA_APOYO)
        portador = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        portador.armas.append(carro.uid)
        return g, carro, portador

    def test_c186_portador_gana_1_de_fuerza(self):
        g, _carro, portador = self._montar(91)
        self.assertEqual(
            g.fuerza_efectiva(portador),
            g.db.get(portador.def_id).fuerza + 1)

    def test_c186_portador_gana_furia(self):
        g, _carro, portador = self._montar(92)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c186_portador_gana_imbloqueable(self):
        g, _carro, portador = self._montar(93)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_IMBLOQUEABLE)

    def test_c186_portador_hace_dano_de_combate_al_destierro(self):
        g, _carro, portador = self._montar(94)
        self.assertEqual(g.destino_dano_combate(portador), "destierro")

    def test_c186_etb_busca_una_carta_que_no_sea_talisman(self):
        g = partida(95)
        portador = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        carro = colocar(g, P0, 186, Zone.MANO)
        relleno(g, P0, Zone.CASTILLO, 8, tipo=CardType.ALIADO)
        jugar_desde_mano(g, carro, portador.uid)
        responder(g)
        self.assertTrue(eventos(g, "buscar_resuelto"))


class C203ArcoDelTriunfo(PlantillaCartas):
    def test_c203_entrada_del_catalogo(self):
        e = self.assert_entrada(203, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)

    def test_c203_aliados_ganan_1_y_hacen_dano_al_destierro(self):
        g = partida(96)
        aliado = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        colocar(g, P0, 203, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 1)
        self.assertEqual(g.destino_dano_combate(aliado), "destierro")


class C158Cush(PlantillaCartas):
    def test_c158_entrada_del_catalogo(self):
        e = self.assert_entrada(158, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["programa"][0]["evento"], "entrada")
        self.assertEqual(e["programa"][0]["desde_zonas"], ["cementerio"])


    CLAVE_SUBIR = "entrada:cush_sube_desde_cementerio"

    def _escenario_entrada_cush(self, seed):
        g = partida(seed)
        g.primer_turno = False
        g.state.turno = 2
        for jugador in (P0, P1):
            relleno(g, jugador, Zone.CASTILLO, 12)
        return g

    def _jugar_aliado_cush(self, g, carta):
        jugador = carta.owner
        g.state.turno_de = g.state.activo = jugador
        g.state.inactivo = 1 - jugador
        for _ in range(g.coste_efectivo(carta)):
            colocar(g, jugador, 223, Zone.RESERVA_ORO)  # Oro impreso, no centinela.
        a = Action.jugar(carta.uid)
        self.assertIn(a, g.acciones_legales())
        g.aplicar(a)

    def _cush_declarar_subida(self, g, aceptar=True):
        self.assertEqual(len(g.elecciones), 1)
        e = g.elecciones[0]
        self.assertEqual(e.jugador, P0)
        self.assertEqual(e.parametro, "declaracion_disparadores")
        self.assertEqual(len(e.candidatos), 1)
        a = Action.elegir_cartas(tuple(e.candidatos) if aceptar else ())
        self.assertIn(a, g.acciones_legales())
        g.aplicar(a)
        self.assertFalse(g.elecciones)

    def _subidas_cush(self, g, cush):
        return [
            e for e in eventos(g, "entrada_efecto")
            if e.datos.get("clave") == self.CLAVE_SUBIR
            and e.datos.get("carta") == cush.uid
        ]

    def test_c158_jugar_cush_no_ofrece_subir_desde_defensa(self):
        g = self._escenario_entrada_cush(15801)
        cush = colocar(g, P0, 158, Zone.MANO)
        self._jugar_aliado_cush(g, cush)
        self.assertIs(cush.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones, "Cush no puede declarar su propio retorno")
        self.assertEqual(self._subidas_cush(g, cush), [])
        pagos = [e for e in eventos(g, "coste_pagado")
                 if e.datos.get("carta") == cush.uid]
        self.assertEqual([e.datos.get("coste") for e in pagos], [1])

    def test_c158_fuera_del_cementerio_no_observa_otra_entrada(self):
        for i, zona in enumerate((Zone.LINEA_DEFENSA, Zone.MANO, Zone.DESTIERRO)):
            with self.subTest(zona=zona):
                g = self._escenario_entrada_cush(15802 + i)
                cush = colocar(g, P0, 158, zona)
                aliado = colocar(g, P0, 266, Zone.MANO)  # Jinete de la Peste, sin disparada de entrada.
                self._jugar_aliado_cush(g, aliado)
                self.assertIs(cush.zona, zona)
                self.assertFalse(g.elecciones)
                self.assertEqual(self._subidas_cush(g, cush), [])

    def test_c158_desde_cementerio_puede_subir_al_entrar_otro_aliado(self):
        for jugador in (P0, P1):
            with self.subTest(jugador=jugador):
                g = self._escenario_entrada_cush(15805 + jugador)
                cush = colocar(g, P0, 158, Zone.CEMENTERIO)
                aliado = colocar(g, jugador, 266, Zone.MANO)
                self._jugar_aliado_cush(g, aliado)
                self._cush_declarar_subida(g)
                self.assertIs(cush.zona, Zone.MANO)
                self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
                usadas = self._subidas_cush(g, cush)
                self.assertEqual(len(usadas), 1)
                self.assertEqual(tuple(usadas[0].datos["evento_entrada"]["uids"]),
                                 (aliado.uid,))

    def test_c158_declinar_no_gasta_y_no_sube_de_nuevo_desde_mano(self):
        g = self._escenario_entrada_cush(15807)
        cush = colocar(g, P0, 158, Zone.CEMENTERIO)
        self._jugar_aliado_cush(g, colocar(g, P0, 266, Zone.MANO))
        self._cush_declarar_subida(g, aceptar=False)
        self.assertIs(cush.zona, Zone.CEMENTERIO)
        self.assertEqual(self._subidas_cush(g, cush), [])
        self._jugar_aliado_cush(g, colocar(g, P0, 266, Zone.MANO))
        self._cush_declarar_subida(g)
        self.assertIs(cush.zona, Zone.MANO)
        self._jugar_aliado_cush(g, colocar(g, P0, 266, Zone.MANO))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(self._subidas_cush(g, cush)), 1)


    def test_c158_un_aliado_gana_imbloqueable(self):
        g = partida(97)
        cush = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, cush, 0, objetivo.uid)
        self.assertTrue(C.keywords_con_auras(g, objetivo) & KW_IMBLOQUEABLE)

    def test_c158_un_aliado_hace_dano_al_destierro(self):
        g = partida(98)
        cush = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, cush, 1, objetivo.uid)
        self.assertEqual(g.destino_dano_combate(objetivo), "destierro")

    def test_c158_una_vez_por_turno(self):
        g = partida(99)
        cush = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, cush, 0, objetivo.uid)
        self.assertEqual(activaciones(g, cush), [])


class C205LaboratorioSiniestro(PlantillaCartas):
    def test_c205_entrada_del_catalogo(self):
        e = self.assert_entrada(205, completo_carta=True)
        claves = [a.get("clave") for a in e["activadas"]]
        self.assertIn("activada:laboratorio_buscar_aliado_y_oro", claves)

    def test_c205_un_aliado_gana_furia_y_dano_al_destierro(self):
        g = partida(100)
        lab = colocar(g, P0, 205, Zone.LINEA_APOYO)
        objetivo = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        activar(g, lab, 0, objetivo.uid)
        self.assertTrue(C.keywords_con_auras(g, objetivo) & KW_FURIA)
        self.assertEqual(g.destino_dano_combate(objetivo), "destierro")


class C248PaladinDavid(PlantillaCartas):
    def test_c248_entrada_del_catalogo(self):
        e = self.assert_entrada(248, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 2)

    def test_c248_tus_aliados_ganan_imbloqueable(self):
        g = partida(101)
        aliado = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        colocar(g, P0, 248, Zone.LINEA_APOYO)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_IMBLOQUEABLE)

    def test_c248_solo_los_que_portan_armas_van_al_destierro(self):
        g = partida(102)
        arma = colocar(g, P0, 186, Zone.LINEA_APOYO)
        armado = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        armado.armas.append(arma.uid)
        desarmado = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        colocar(g, P0, 248, Zone.LINEA_APOYO)
        self.assertEqual(g.destino_dano_combate(armado), "destierro")
        self.assertEqual(g.destino_dano_combate(desarmado), "cementerio")


class C267JineteDeLaGuerra(PlantillaCartas):
    def test_c267_entrada_del_catalogo(self):
        e = self.assert_entrada(267, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)

    def test_c267_con_tres_jinetes_no_hay_continua(self):
        g = partida(103)
        jinetes = [colocar(g, P0, n, Zone.LINEA_DEFENSA) for n in (266, 268, 269)]
        self.assertFalse(C.keywords_con_auras(g, jinetes[0]) & KW_FURIA)
        self.assertEqual(g.destino_dano_combate(jinetes[0]), "cementerio")

    def test_c267_con_cuatro_jinetes_ganan_furia_y_dano_al_destierro(self):
        g = partida(104)
        jinetes = [colocar(g, P0, n, Zone.LINEA_DEFENSA)
                   for n in (267, 266, 268, 269)]
        for j in jinetes:
            self.assertEqual(g.destino_dano_combate(j), "destierro")
        # #266 no tiene Furia impresa: la gana por la continua.
        self.assertTrue(C.keywords_con_auras(g, jinetes[1]) & KW_FURIA)


if __name__ == "__main__":
    unittest.main()