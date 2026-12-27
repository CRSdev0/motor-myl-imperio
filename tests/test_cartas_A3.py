"""F4 lote A3 (Destruir / Desterrar): clausulas de destierro y destruccion.

Cartas: #237 Belial, #131 Lamec, #011/#049 Leviathan, #004/#054 Uriel, #118
Furfur, #133 Azazel y #033 Enoc. Un test por clausula (``test_cNNN_*``). Sin zona
= en juego de ambos jugadores (ECL-012 Q1).
Registro: ``Documentacion/jugabilidad/F4_lotes_A1_A2_A3.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, Zone, candidatas_fixture,
    colocar, eventos, neutralizar, partida, relleno, uids,
)


def aliado_neutro(g, jugador, zona):
    """Aliado de fixture SIN keywords y que no sea Heroe.

    #033 Enoc destruye a todos los Aliados y protege a los Heroes PROPIOS: un
    relleno con Indestructible o con raza Heroe cambiaria el resultado del
    test. Se usa una definicion de la reserva de fixtures y se neutraliza en
    ESTA partida (no toca el catalogo).
    """
    usadas = {c.def_id for j in g.state.jugadores for z in Zone
              for c in j.zona(z)}
    for d in candidatas_fixture(CardType.ALIADO, g=g, excluir=usadas):
        if d.texto_flags or (d.raza or "").strip() == "Héroe":
            continue
        neutralizar(g, d)
        return colocar(g, jugador, d.numero, zona)
    raise AssertionError("sin Aliado neutro para el fixture")


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    return g


def con_coste(g, jugador, zona, n, tipo=CardType.ALIADO):
    """Carta de relleno (sin programa) del tipo y coste dados."""
    usadas = {c.def_id for j in g.state.jugadores
              for z in Zone for c in j.zona(z)}
    # El pool "sin entrada" se agota al conectar el catalogo: se acepta una
    # conectada inocua (y, como ultimo recurso, cualquiera del tipo y coste).
    from plantilla_cartas import candidatas_fixture

    d = next((x for x in candidatas_fixture(tipo, g=g, coste=n,
                                            excluir=usadas)), None)
    if d is None:
        d = candidatas_fixture(tipo, g=g, coste=n)[0]
    inst = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                    controller=jugador if zona.en_juego else None, zona=zona,
                    texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def jugar(g, inst):
    """Juega ``inst`` pagando con Oros REALES en la Reserva (no ``oro_de_prueba``,
    cuyo def_id -1 no es filtrable por los verbos que recorren la mesa)."""
    for _ in range(DB.get(inst.def_id).coste_oro or 0):
        colocar(g, inst.owner, 227, Zone.RESERVA_ORO)
    g.aplicar(Action.jugar(inst.uid))


def activar(g, fuente, indice=0):
    acc = [a for a in g.acciones_legales(fuente.owner)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
           and a.objetivo in (None, indice)]
    assert len(acc) == 1, acc
    g.aplicar(acc[0])


def elegir(g, elegidas):
    """Elige y, si es un «hasta» incompleto, confirma (protocolo de elecciones)."""
    elegidas = tuple(elegidas)
    g.aplicar(Action.elegir_cartas(elegidas))
    if g.elecciones and tuple(g.elecciones[0].eleccion_uids) == elegidas:
        g.aplicar(Action.elegir_cartas(elegidas))


class Belial237(PlantillaCartas):
    def test_c237_entrada_del_catalogo(self):
        e = self.assert_entrada(237, completo_carta=True)
        pasos = e["programa"][0]["pasos"]
        self.assertEqual(pasos[0]["op"], "hasta")
        self.assertEqual(pasos[1]["v"], "robar")
        act = e["activadas"][0]
        self.assertEqual(act["zona"], "cementerio")
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "botar", "n": 2})
        self.assertEqual(act["programa"][0]["v"], "subir")
        self.assertTrue(act["programa"][0]["params"]["fuente_propia"])

    def _jugar(self, seed):
        g = montar(seed)
        relleno(g, 0, Zone.CASTILLO, 4)
        chica = con_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        grande = con_coste(g, 1, Zone.LINEA_ATAQUE, 3)
        propia = con_coste(g, 0, Zone.LINEA_APOYO, 1)
        oro = colocar(g, 1, 227, Zone.RESERVA_ORO)
        bel = colocar(g, 0, 237, Zone.MANO)
        jugar(g, bel)
        return g, bel, chica, grande, propia, oro

    def test_c237_etb_destierra_hasta_una_de_coste_2_o_menos_y_roba(self):
        g, bel, chica, grande, propia, oro = self._jugar(100)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")   # «hasta»: 0 o 1
        g.aplicar(Action.elegir_opcion("1"))
        e = g.elecciones[0]
        self.assertIn(chica.uid, e.candidatos)
        self.assertIn(propia.uid, e.candidatos)      # abierto: tambien las propias
        self.assertNotIn(grande.uid, e.candidatos)   # coste 3
        g.aplicar(Action.elegir_cartas((chica.uid,)))
        self.assertIs(chica.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c237_etb_hasta_cero_no_destierra_pero_roba(self):
        g, bel, chica, grande, propia, oro = self._jugar(101)
        g.aplicar(Action.elegir_opcion("0"))
        self.assertFalse(g.elecciones)
        self.assertIs(chica.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c237_activada_desde_el_cementerio_bota_dos_y_sube(self):
        g = montar(102)
        relleno(g, 0, Zone.CASTILLO, 4)
        bel = colocar(g, 0, 237, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bel)
        en_castillo = list(g.state.jugadores[0].castillo)
        activar(g, bel)
        self.assertIs(bel.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].castillo),
                         len(en_castillo) - 2)
        quedan = {c.uid for c in g.state.jugadores[0].castillo}
        botadas = [c.uid for c in en_castillo if c.uid not in quedan]
        self.assertEqual(
            sorted(c.uid for c in g.state.jugadores[0].zona(Zone.CEMENTERIO)),
            sorted(botadas))

    def test_c237_activada_exige_dos_cartas_en_el_castillo(self):
        g = montar(103)
        relleno(g, 0, Zone.CASTILLO, 1)
        bel = colocar(g, 0, 237, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bel)
        self.assertEqual(
            [a for a in g.acciones_legales(0)
             if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == bel.uid], [])
        self.assertIs(bel.zona, Zone.CEMENTERIO)

    def test_c237_activada_solo_se_ofrece_desde_el_cementerio(self):
        g = montar(104)
        relleno(g, 0, Zone.CASTILLO, 4)
        bel = colocar(g, 0, 237, Zone.MANO)
        g.registrar_habilidades_de(bel)
        self.assertEqual(
            [a for a in g.acciones_legales(0)
             if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == bel.uid], [])


class Lamec131(PlantillaCartas):
    def test_c131_entrada_del_catalogo(self):
        e = self.assert_entrada(131, completo_carta=True)   # F3 8B: + prevención
        self.assertIs(e["programa"][0]["opcional"], True)
        p = e["programa"][0]["pasos"][0]["params"]
        self.assertIs(p["cada_jugador"], True)
        self.assertEqual(p["zonas"], ["mano"])

    def _jugar(self, seed):
        g = montar(seed)
        m0 = relleno(g, 0, Zone.MANO, 3)
        m1 = relleno(g, 1, Zone.MANO, 3)
        lam = colocar(g, 0, 131, Zone.MANO)
        jugar(g, lam)
        return g, m0, m1

    def test_c131_etb_cada_jugador_destierra_dos_de_su_mano(self):
        g, m0, m1 = self._jugar(102)
        g.aplicar(Action.elegir_cartas((-1,)))           # usa el «puedes»
        vistos = []
        for _ in range(6):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            vistos.append(e.jugador)
            mano = g.state.jugadores[e.jugador].mano
            self.assertTrue(set(e.candidatos) <= set(uids(mano)))
            elegir(g, e.candidatos[:2])
        self.assertEqual(sorted(vistos), [0, 1])         # cada uno elige lo suyo
        self.assertEqual(sum(c.zona is Zone.DESTIERRO for c in m0), 2)
        self.assertEqual(sum(c.zona is Zone.DESTIERRO for c in m1), 2)

    def test_c131_etb_es_opcional(self):
        g, m0, m1 = self._jugar(103)
        g.aplicar(Action.elegir_cartas(()))
        self.assertFalse(g.elecciones)
        self.assertTrue(all(c.zona is Zone.MANO for c in m0 + m1))


class Leviathan011(PlantillaCartas):
    def test_c011_entrada_del_catalogo(self):
        e = self.assert_entrada(11, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["n"], 2)
        self.assertEqual(self.assert_entrada(49, completo_carta=True)["nombre"],
                         "Leviathan")                    # reimpresion generada

    def _jugar(self, seed):
        g = montar(seed)
        relleno(g, 0, Zone.CASTILLO, 4)
        # Centinela de fixture inerte: Aliados de coste 1 sin keywords, para
        # que una carta Indesterrable no impida el destierro.
        mio = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        rival = [colocar(g, 1, -1, Zone.LINEA_DEFENSA) for _ in range(2)]
        oro = colocar(g, 1, 227, Zone.RESERVA_ORO)
        lev = colocar(g, 0, 11, Zone.MANO)
        jugar(g, lev)
        return g, mio, rival, oro

    def test_c011_etb_destierra_hasta_dos_que_no_sean_oro_y_roba_dos(self):
        g, mio, rival, oro = self._jugar(104)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        g.aplicar(Action.elegir_opcion("2"))
        e = g.elecciones[0]
        self.assertNotIn(oro.uid, e.candidatos)           # «que no sean Oro»
        self.assertTrue({mio.uid, rival[0].uid, rival[1].uid} <= set(e.candidatos))
        elegir(g, (rival[0].uid, rival[1].uid))
        self.assertIs(rival[0].zona, Zone.DESTIERRO)
        self.assertIs(rival[1].zona, Zone.DESTIERRO)
        self.assertIs(mio.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c011_etb_hasta_cero_solo_roba(self):
        g, mio, rival, oro = self._jugar(105)
        g.aplicar(Action.elegir_opcion("0"))
        self.assertFalse(g.elecciones)
        self.assertIs(rival[0].zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


class Uriel004(PlantillaCartas):
    def test_c004_entrada_del_catalogo(self):
        e = self.assert_entrada(4, completo_carta=True)   # D.TRIGMOV
        prog = e["activadas"][0]["programa"]
        self.assertEqual([p.get("op") or p.get("v") for p in prog],
                         ["repartir", "robar", "desterrar"])
        self.assertEqual(self.assert_entrada(54, completo_carta=True)["nombre"],
                         "Uriel")                        # reimpresion generada

    def _preparar(self, seed):
        g = montar(seed)
        relleno(g, 0, Zone.CASTILLO, 4)
        uri = colocar(g, 0, 4, Zone.LINEA_DEFENSA)
        mano = relleno(g, 0, Zone.MANO, 2)
        cem0 = relleno(g, 0, Zone.CEMENTERIO, 2)
        cem1 = relleno(g, 1, Zone.CEMENTERIO, 2)
        return g, uri, mano, cem0, cem1

    def test_c004_activada_reparte_roba_y_destierra_de_la_mano(self):
        g, uri, mano, cem0, cem1 = self._preparar(106)
        activar(g, uri)
        e = g.elecciones[0]
        self.assertTrue(set(uids(cem0 + cem1)) <= set(e.candidatos))
        self.assertLessEqual(e.maximo, 3)                # presupuesto compartido
        elegir(g, (cem0[0].uid,))                        # baraja una
        elegir(g, (cem1[0].uid, cem1[1].uid))            # destierra dos
        self.assertIs(cem0[0].zona, Zone.CASTILLO)
        self.assertIs(cem1[0].zona, Zone.DESTIERRO)
        self.assertIs(cem1[1].zona, Zone.DESTIERRO)
        # Roba una carta y despues destierra una carta de SU mano.
        e = g.elecciones[0]
        self.assertEqual(len(e.candidatos), 3)           # 2 de la mano + la robada
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        self.assertIs(mano[0].zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c004_una_vez_por_turno(self):
        g, uri, mano, cem0, cem1 = self._preparar(107)
        activar(g, uri)
        for _ in range(6):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            elegir(g, e.candidatos[:e.minimo])
        acc = [a for a in g.acciones_legales(0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uri.uid]
        self.assertFalse(acc)


class Furfur118(PlantillaCartas):
    def test_c118_entrada_del_catalogo(self):
        e = self.assert_entrada(118, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["zonas"],
                         ["cementerio"])
        self.assertEqual(e["programa"][1]["evento"], "dano_combate")

    def test_c118_etb_una_sola_carta_no_mezcla_dos_cementerios(self):
        # «Un Cementerio» con hasta 1: cualquier elección pertenece a uno solo.
        g = montar(1180)
        cem0 = relleno(g, 0, Zone.CEMENTERIO, 1)
        cem1 = relleno(g, 1, Zone.CEMENTERIO, 1)
        fur = colocar(g, 0, 118, Zone.MANO)
        jugar(g, fur)
        g.aplicar(Action.elegir_opcion("1"))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {cem0[0].uid, cem1[0].uid})
        elegir(g, (cem1[0].uid,))
        self.assertIs(cem1[0].zona, Zone.DESTIERRO)
        self.assertIs(cem0[0].zona, Zone.CEMENTERIO)

    def test_c118_etb_destierra_hasta_una_de_un_cementerio(self):
        g = montar(108)
        cem0 = relleno(g, 0, Zone.CEMENTERIO, 2)
        cem1 = relleno(g, 1, Zone.CEMENTERIO, 2)
        mia = relleno(g, 0, Zone.MANO, 1)[0]
        fur = colocar(g, 0, 118, Zone.MANO)
        jugar(g, fur)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        g.aplicar(Action.elegir_opcion("1"))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), set(uids(cem0 + cem1)))
        elegir(g, (cem1[0].uid,))
        self.assertIs(cem1[0].zona, Zone.DESTIERRO)
        self.assertIs(cem0[0].zona, Zone.CEMENTERIO)
        self.assertIs(mia.zona, Zone.MANO)

    def test_c118_etb_hasta_cero_no_destierra(self):
        g = montar(109)
        cem1 = relleno(g, 1, Zone.CEMENTERIO, 2)
        fur = colocar(g, 0, 118, Zone.MANO)
        jugar(g, fur)
        g.aplicar(Action.elegir_opcion("0"))
        self.assertFalse(g.elecciones)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cem1))


class Azazel133(PlantillaCartas):
    def test_c133_entrada_del_catalogo(self):
        # F3 etapa 5 completo la carta (coste alternativo y limite): ver
        # test_cartas_F3_jugar.py. Aqui solo se prueba su ETB.
        e = self.assert_entrada(133, completo_carta=True)
        p = e["programa"][0]["pasos"][0]["params"]
        self.assertEqual((p["a"], p["zonas"]), ("rival", ["fondo_castillo"]))

    def test_c133_etb_destierra_el_fondo_del_castillo_oponente(self):
        g = montar(110)
        rival = relleno(g, 1, Zone.CASTILLO, 4)
        propio = relleno(g, 0, Zone.CASTILLO, 3)
        aza = colocar(g, 0, 133, Zone.MANO)
        jugar(g, aza)
        self.assertFalse(g.elecciones)
        p1 = g.state.jugadores[1]
        self.assertEqual(len(p1.castillo), 3)
        self.assertIs(rival[-1].zona, Zone.DESTIERRO)    # el fondo (ultimo)
        self.assertEqual(list(p1.castillo), rival[:-1])
        self.assertEqual(len(g.state.jugadores[0].castillo), 3)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in propio))


class Enoc033(PlantillaCartas):
    def test_c033_entrada_del_catalogo(self):
        e = self.assert_entrada(33, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["op"], "elegir_entre")
        self.assertEqual(e["continuas"][0]["efectos"][0]["keyword"], "indestructible")
        self.assertEqual(e["coste_propio"][0]["efecto"], "reducir")

    def test_c033_reduce_su_coste_con_cero_o_un_aliado(self):
        from myl.engine import modcoste

        g = montar(114)
        eno = colocar(g, 0, 33, Zone.MANO)
        ajuste = modcoste.ajuste_propio(g, eno, 0)
        self.assertEqual(ajuste.reduccion, 1)
        # El texto no indica un minimo: rige el general (1 Oro).
        self.assertIsNone(ajuste.suelo)
        # Con dos Aliados propios ya no reduce.
        relleno(g, 0, Zone.LINEA_DEFENSA, 2)
        self.assertEqual(modcoste.ajuste_propio(g, eno, 0).reduccion, 0)

    def _preparar(self, seed):
        g = montar(seed)
        al0 = aliado_neutro(g, 0, Zone.LINEA_DEFENSA)
        al1 = aliado_neutro(g, 1, Zone.LINEA_DEFENSA)
        tot0 = relleno(g, 0, Zone.LINEA_APOYO, 1, CardType.TOTEM)[0]
        tot1 = relleno(g, 1, Zone.LINEA_APOYO, 1, CardType.TOTEM)[0]
        eno = colocar(g, 0, 33, Zone.MANO)
        jugar(g, eno)
        return g, eno, al0, al1, tot0, tot1

    def test_c033_etb_modo_destruye_todos_los_aliados_en_juego(self):
        g, eno, al0, al1, tot0, tot1 = self._preparar(111)
        self.assertEqual(g.elecciones[0].opciones,
                         ("todos_los_aliados", "todos_los_totem"))
        g.aplicar(Action.elegir_opcion("todos_los_aliados"))
        self.assertIs(al0.zona, Zone.CEMENTERIO)
        self.assertIs(al1.zona, Zone.CEMENTERIO)         # de ambos jugadores
        self.assertIs(tot0.zona, Zone.LINEA_APOYO)
        self.assertIs(tot1.zona, Zone.LINEA_APOYO)

    def test_c033_etb_modo_destruye_todos_los_totem_en_juego(self):
        g, eno, al0, al1, tot0, tot1 = self._preparar(112)
        g.aplicar(Action.elegir_opcion("todos_los_totem"))
        self.assertIs(tot0.zona, Zone.CEMENTERIO)
        self.assertIs(tot1.zona, Zone.CEMENTERIO)
        self.assertIs(al0.zona, Zone.LINEA_DEFENSA)
        self.assertIs(al1.zona, Zone.LINEA_DEFENSA)

    def test_c033_los_heroes_propios_son_indestructibles(self):
        g, eno, al0, al1, tot0, tot1 = self._preparar(113)
        g.aplicar(Action.elegir_opcion("todos_los_aliados"))
        self.assertTrue(g.es_indestructible(eno))        # Enoc es Heroe: sobrevive
        self.assertNotEqual(eno.zona, Zone.CEMENTERIO)
        self.assertFalse(g.es_indestructible(al1))


if __name__ == "__main__":
    unittest.main()
