"""Lote 0 de la edicion Dracula: ocho cartas de calibracion.

Cartas y clausulas (texto literal de ``Edicion Dracula/dracula_maestro.json``):

* #1164 LLAMAR A LA MANADA — «Unica. Roba tres cartas de tu Castillo.»
* #1159 BOLA DE FUEGO — «Destruye una carta en juego que no sea un Oro.»
* #1165 GUILLATUN — «Unica. Busca una carta en tu Castillo y ponla en tu mano.»
* #1149 SIR PERSIVAL — «Cuando entra en juego, Baraja un Aliado oponente en
  juego.»
* #1154 DRAGON DE MAGMA — «Cuando entra en juego, Destruye un Aliado oponente
  en juego.»
* #1161 FAVOR DE LA CORTE — «Sube una carta oponente en juego que no sea Oro a
  la Mano de su dueno.»
* #1158 DRACO CONJURADOR — «Cuando entra en juego, puedes buscar un Oro en tu
  Castillo y ponerlo en tu Mano.»
* #1162 ESPADA LARGA — «El portador gana 1 de Fuerza. Cuando entra en juego,
  Roba dos cartas de tu Castillo.»

Interpretacion conservadora (texto literal + precedentes del proyecto), no
ruling oficial. Las decisiones abiertas se registran en
``Documentacion/jugabilidad/DRACULA_DECISIONES.md``.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    DB_DRACULA, Action, PlantillaDracula, Zone,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import ActionType, Deck, GameError  # noqa: E402
from myl.engine.efectos import destruir  # noqa: E402

P0, P1 = 0, 1

#: Fixtures: Aliados y Oro reales de la edicion. Se neutraliza su entrada en la
#: partida (nunca el catalogo) para que un lote posterior no altere el test.
ALIADO = 1152          # Duque Godofredo, Aliado de coste 2 / Fuerza 2
ALIADO2 = 1155         # Draig Ifang, Aliado de coste 3 / Fuerza 2
ORO = 1129             # Huitzilin, Oro


def poner(g, jugador, numero, zona, *, controlador=None):
    """Coloca una copia de ``numero`` como fixture inerte."""
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def jugables(g, uid):
    return [a for a in g.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA and a.uid == uid]


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class LlamarALaManada1164(PlantillaDracula):
    def test_c1164_entrada_del_catalogo(self):
        e = self.assert_entrada(1164, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["objetivos_declaracion"], [])
        self.assertEqual(res["programa"],
                         [{"v": "robar", "params": {"n": 3}}])

    def test_c1164_unica_es_palabra_clave_impresa(self):
        d = def_de_dracula(1164)
        self.assertTrue(d.es_unica)
        errores = Deck([d.id, d.id], DB_DRACULA).validar()
        self.assertTrue(
            any("max 1" in x and "LLAMAR A LA MANADA" in x for x in errores),
            errores)

    def test_c1164_roba_tres_cartas(self):
        g = partida_dracula(116401)
        castillo = con_castillo(g, P0, 6)
        t = colocar_dracula(g, P0, 1164, Zone.MANO)
        mano_antes = [c.uid for c in g.state.jugadores[P0].mano]
        jugar_dracula(g, t)
        responder_dracula(g)
        mano = [c.uid for c in g.state.jugadores[P0].mano]
        robadas = [u for u in mano if u not in mano_antes and u != t.uid]
        self.assertEqual(len(robadas), 3)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 3)
        self.assertTrue(set(robadas).issubset({c.uid for c in castillo}))
        self.assertIs(t.zona, Zone.CEMENTERIO)


class BolaDeFuego1159(PlantillaDracula):
    def test_c1159_entrada_del_catalogo(self):
        e = self.assert_entrada(1159, completo_carta=True)
        res = e["resolucion_talisman"]
        (ranura,) = res["objetivos_declaracion"]
        self.assertEqual(ranura["filtro"], "no_oro")
        self.assertEqual(ranura["de"], "cualquiera")
        self.assertEqual(res["programa"], [{
            "v": "destruir",
            "params": {"carta": {"ref": "carta_no_oro"}},
        }])

    def test_c1159_destruye_carta_no_oro(self):
        g = partida_dracula(115901)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1159, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c1159_en_juego_incluye_lo_propio(self):
        """Sin calificador, «en juego» son los dos jugadores (precedente ECL-012)."""
        g = partida_dracula(115902)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1159, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g)
        self.assertIs(propia.zona, Zone.CEMENTERIO)

    def test_c1159_elige_entre_varias_cartas_en_el_paso_a(self):
        g = partida_dracula(115903)
        a = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        b = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1159, Zone.MANO)
        jugar_dracula(g, t)
        eleccion = g.elecciones[0]
        self.assertEqual(set(eleccion.candidatos), {a.uid, b.uid})
        g.aplicar(Action.elegir_cartas([b.uid]))
        responder_dracula(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.CEMENTERIO)

    def test_c1159_no_se_juega_sin_carta_legal(self):
        g = partida_dracula(115904)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        t = colocar_dracula(g, P0, 1159, Zone.MANO)
        # El Talisman cuesta 2; el test comprueba ademas que no se cobra.
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        self.assertEqual(jugables(g, t.uid), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(t.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 0)

    def test_c1159_no_se_ofrece_si_el_unico_objetivo_es_indestructible(self):
        """Umbral 0 % (ECL-007 Q2): elegible, pero la jugada no resuelve nada."""
        g = partida_dracula(115905)
        poner(g, P1, 1058, Zone.LINEA_DEFENSA)   # Volve Negre, Indestructible
        t = colocar_dracula(g, P0, 1159, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        self.assertEqual(jugables(g, t.uid), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)


class Guillatun1165(PlantillaDracula):
    def test_c1165_entrada_del_catalogo(self):
        e = self.assert_entrada(1165, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["programa"], [{
            "v": "buscar",
            "params": {"n": 1, "destino": "mano"},
        }])

    def test_c1165_unica_es_palabra_clave_impresa(self):
        d = def_de_dracula(1165)
        self.assertTrue(d.es_unica)
        errores = Deck([d.id, d.id], DB_DRACULA).validar()
        self.assertTrue(
            any("2 copias (max 1)" in x for x in errores), errores)

    def test_c1165_busca_y_ponla_en_la_mano(self):
        g = partida_dracula(116501)
        castillo = con_castillo(g, P0, 6)
        t = colocar_dracula(g, P0, 1165, Zone.MANO)
        elegida = castillo[2]
        jugar_dracula(g, t)
        eleccion = g.elecciones[0]
        self.assertEqual(set(eleccion.candidatos),
                         {c.uid for c in castillo})
        g.aplicar(Action.elegir_cartas([elegida.uid]))
        responder_dracula(g)
        self.assertIs(elegida.zona, Zone.MANO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 5)

    def test_c1165_permite_fallo_voluntario_en_zona_privada(self):
        """Convencion transversal del verbo Buscar (CP-008): fallar es legal."""
        g = partida_dracula(116502)
        con_castillo(g, P0, 4)
        t = colocar_dracula(g, P0, 1165, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, vaciar=True)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)
        self.assertIs(t.zona, Zone.CEMENTERIO)


class SirPersival1149(PlantillaDracula):
    def test_c1149_entrada_del_catalogo(self):
        e = self.assert_entrada(1149, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "barajar")
        self.assertEqual(paso["params"], {"carta": {"ref": "persival_aliado"}})
        (blanco,) = etb["objetivos_declaracion"]
        self.assertEqual(blanco["clave"], "persival_aliado")
        self.assertEqual(blanco["clase"], "carta")
        self.assertEqual(blanco["de"], "rival")
        self.assertEqual(blanco["filtro"], "aliado")
        self.assertEqual((blanco["n"], blanco["minimo"]), (1, 1))
        self.assertEqual(set(blanco["zonas"]), {
            "linea_defensa", "linea_ataque", "linea_apoyo", "reserva_oro", "oro_pagado"
        })

    def test_c1149_etb_baraja_un_aliado_oponente(self):
        g = partida_dracula(114901)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1149, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CASTILLO)
        self.assertEqual(victima.owner, P1)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c1149_no_toca_los_aliados_propios(self):
        g = partida_dracula(114902)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1149, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)
        self.assertIs(victima.zona, Zone.CASTILLO)

    def test_c1149_sin_aliado_rival_no_hace_nada(self):
        g = partida_dracula(114903)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1149, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertFalse(g.elecciones)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)


class DragonDeMagma1154(PlantillaDracula):
    def test_c1154_entrada_del_catalogo(self):
        e = self.assert_entrada(1154, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "destruir")
        self.assertEqual(paso["params"], {"carta": {"ref": "magma_aliado"}})
        (blanco,) = etb["objetivos_declaracion"]
        self.assertEqual(blanco["clave"], "magma_aliado")
        self.assertEqual(blanco["clase"], "carta")
        self.assertEqual(blanco["de"], "rival")
        self.assertEqual(blanco["filtro"], "aliado")
        self.assertEqual((blanco["n"], blanco["minimo"]), (1, 1))
        self.assertEqual(set(blanco["zonas"]), {
            "linea_defensa", "linea_ataque", "linea_apoyo", "reserva_oro", "oro_pagado"
        })

    def test_c1154_etb_destruye_un_aliado_oponente(self):
        g = partida_dracula(115401)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1154, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c1154_no_destruye_aliados_propios(self):
        g = partida_dracula(115402)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1154, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1154_sin_aliado_rival_no_hace_nada(self):
        g = partida_dracula(115403)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1154, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertFalse(g.elecciones)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)


class FavorDeLaCorte1161(PlantillaDracula):
    def test_c1161_entrada_del_catalogo(self):
        e = self.assert_entrada(1161, completo_carta=True)
        res = e["resolucion_talisman"]
        (ranura,) = res["objetivos_declaracion"]
        self.assertEqual(ranura["filtro"], "no_oro")
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(res["programa"], [{
            "v": "subir",
            "params": {"carta": {"ref": "carta_no_oro"}},
        }])

    def test_c1161_sube_carta_oponente_a_la_mano_de_su_dueno(self):
        g = partida_dracula(116101)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1161, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.MANO)
        self.assertIn(victima.uid, [c.uid for c in g.state.jugadores[P1].mano])
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c1161_usa_el_dueno_para_la_mano_destino(self):
        """Una carta propia controlada por el rival vuelve a la mano de P0."""
        g = partida_dracula(116102)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA, controlador=P1)
        t = colocar_dracula(g, P0, 1161, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g)
        self.assertIs(propia.zona, Zone.MANO)
        self.assertIn(propia.uid, [c.uid for c in g.state.jugadores[P0].mano])
        self.assertNotIn(propia.uid,
                         [c.uid for c in g.state.jugadores[P1].mano])

    def test_c1161_no_elige_oro_ni_cartas_propias(self):
        g = partida_dracula(116103)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1161, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        self.assertEqual(jugables(g, t.uid), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)

    def test_c1161_carta_del_oponente_controlada_por_mi_no_es_candidata(self):
        """«Carta oponente» se mide por el controlador, no por el dueno."""
        g = partida_dracula(116104)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA, controlador=P0)
        t = colocar_dracula(g, P0, 1161, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        self.assertEqual(jugables(g, t.uid), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))

    def test_c1161_sube_un_arma_portada_y_la_desanexa(self):
        g = partida_dracula(116105)
        portador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P1, 1080, Zone.LINEA_APOYO)   # Kukri
        portador.armas.append(arma.uid)
        t = colocar_dracula(g, P0, 1161, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIn(arma.uid, [c.uid for c in g.state.jugadores[P1].mano])
        self.assertEqual(portador.armas, [])


class DracoConjurador1158(PlantillaDracula):
    def test_c1158_entrada_del_catalogo(self):
        e = self.assert_entrada(1158, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertTrue(etb["opcional"])
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "buscar")
        self.assertEqual(paso["params"]["destino"], "mano")
        self.assertEqual(paso["params"]["filtro"], "oro")

    def test_c1158_etb_opcional_busca_un_oro(self):
        g = partida_dracula(115801)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        con_castillo(g, P0, 3, excluir=(ORO,))
        c = colocar_dracula(g, P0, 1158, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c1158_etb_se_puede_declinar(self):
        g = partida_dracula(115802)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        c = colocar_dracula(g, P0, 1158, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, aceptar=False)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c1158_solo_ofrece_oros(self):
        g = partida_dracula(115803)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        c = colocar_dracula(g, P0, 1158, Zone.MANO)
        jugar_dracula(g, c)
        # Acepta la disparada; la eleccion de la busqueda solo ve el Oro.
        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
        eleccion = g.elecciones[0]
        self.assertEqual(set(eleccion.candidatos), {oro.uid})
        self.assertNotIn(aliado.uid, eleccion.candidatos)
        g.aplicar(Action.elegir_cartas([oro.uid]))
        responder_dracula(g)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)


class EspadaLarga1162(PlantillaDracula):
    def test_c1162_entrada_del_catalogo(self):
        e = self.assert_entrada(1162, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["pasos"][0],
                         {"v": "robar", "params": {"n": 2}})
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["requiere_tipo"], "arma")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": 1}])

    def test_c1162_el_portador_gana_1_de_fuerza(self):
        g = partida_dracula(116201)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        base = g.db.get(portador.def_id).fuerza
        base_otro = g.db.get(otro.def_id).fuerza
        arma = colocar_dracula(g, P0, 1162, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador.armas)
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        self.assertEqual(g.fuerza_efectiva(otro), base_otro)

    def test_c1162_etb_roba_dos_cartas(self):
        g = partida_dracula(116202)
        castillo = con_castillo(g, P0, 6)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1162, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        mano = [c.uid for c in g.state.jugadores[P0].mano]
        robadas = [u for u in mano if u in {c.uid for c in castillo}]
        self.assertEqual(len(robadas), 2)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1162_el_bonus_desaparece_al_salir_del_juego(self):
        g = partida_dracula(116203)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(portador.def_id).fuerza
        arma = colocar_dracula(g, P0, 1162, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        destruir(g, P0, 1, a="propio", carta=arma.uid)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(portador), base)


if __name__ == "__main__":
    unittest.main()
