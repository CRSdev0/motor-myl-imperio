"""F4 oleada 3 / D.CANT: #189 Spada da Lato, #119 Paladin de la Esperanza,
#201 Karakorum, #184 Saltigue, #142 Cadenas del Abismo, #076 Metatron y
#153 Sandalfon (fragmento ``datos/programas/oleada3_cant.json``).

Un test por clausula (nombres ``test_cNNN_*``, ver ``plantilla_cartas.py``). El
contrato generico de las cantidades esta en ``test_cantidades_dinamicas.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    def_de, entrada_de, eventos, jugar_desde_mano, partida, relleno, uids,
)

P0, P1 = 0, 1


_BASE = []


def base():
    """Partida cualquiera: solo se usa para leer el catalogo cargado."""
    if not _BASE:
        _BASE.append(partida(1))
    return _BASE[0]


def declarar(g, usar=True):
    assert g.elecciones, "no hay declaracion pendiente"
    assert g.elecciones[0].parametro == "declaracion_disparadores"
    g.aplicar(Action.elegir_cartas((-1,) if usar else ()))


def elegir(g, *uids_):
    """Elige cartas en la eleccion pendiente y la confirma si sigue abierta
    (la seleccion de «hasta N» es acumulativa: repetirla la confirma)."""
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(tuple(uids_)))
    if g.elecciones and g.elecciones[0] is e:
        g.aplicar(Action.elegir_cartas(tuple(uids_)))


def mano(g, j=P0):
    return g.state.jugadores[j].mano


def castillo_rival(g, n=12):
    relleno(g, P1, Zone.CASTILLO, n)


def def_aliado(g, *, coste=None, minimo=None, maximo=None, raza=None,
               no_raza=None):
    """Definicion de Aliado que cumple lo pedido.

    Prefiere una sin programa de catalogo (fixture estable); si el catalogo ya
    las conecto todas, acepta una conectada, porque el test solo necesita tipo,
    coste y raza.
    """
    candidatos = []
    for d in DB.all():
        if d.tipo is not CardType.ALIADO:
            continue
        if coste is not None and d.coste_oro != coste:
            continue
        if minimo is not None and (d.coste_oro or 0) < minimo:
            continue
        if maximo is not None and (d.coste_oro or 0) > maximo:
            continue
        if raza is not None and d.raza != raza:
            continue
        if no_raza is not None and d.raza == no_raza:
            continue
        candidatos.append(d)
    libres = [d for d in candidatos if d.id not in g.habilidades]
    if libres:
        return libres[0]
    if candidatos:
        return candidatos[0]
    raise AssertionError("no hay Aliado de relleno con esas caracteristicas")


def poner_def(g, jugador, d, zona):
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def responder_ventanas(g):
    while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        g.aplicar(Action.no_responder())


def activar(g, fuente, *sel):
    g.aplicar(Action.habilidad(fuente.uid, seleccion=tuple(sel) or None))
    responder_ventanas(g)


def jugar_con_oro_real(g, inst):
    """Juega ``inst`` pagando con Oros reales (la condicion de algunas cartas
    recorre los Aliados en juego y el Oro de prueba no esta en la base)."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.tp = TP.VIGILIA_LIBRE
    relleno(g, j, Zone.RESERVA_ORO, DB.get(inst.def_id).coste_oro or 0,
            CardType.ORO)
    g.aplicar(Action.jugar(inst.uid))


def a_fase_final(g):
    g.state.tp = TP.INICIO_FASE_FINAL
    g.auto_avanzar()


# ======================================================================
# #189 Spada da Lato
# ======================================================================
class Spada189(PlantillaCartas):
    def _montar(self, seed=31, extra=0):
        g = partida(seed)
        port = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        relleno(g, P0, Zone.CASTILLO, 14)
        arma = colocar(g, P0, 189, Zone.MANO)
        return g, port, arma

    def test_c189_entrada_del_catalogo(self):
        e = self.assert_entrada(189, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertIs(e["programa"][0]["opcional"], True)

    def test_c189_el_portador_gana_1_de_fuerza(self):
        g, port, arma = self._montar()
        base = g.fuerza_efectiva(port)
        jugar_desde_mano(g, arma, port.uid)
        self.assertIn(arma.uid, port.armas)
        self.assertEqual(g.fuerza_efectiva(port), base + 1)

    def test_c189_etb_roba_tantas_cartas_como_la_fuerza_del_portador(self):
        g, port, arma = self._montar(32)
        base = g.fuerza_efectiva(port)
        jugar_desde_mano(g, arma, port.uid)
        declarar(g)
        # La Fuerza del portador ya cuenta el +1 de esta Arma (vista efectiva).
        self.assertEqual(len(mano(g)), base + 1)
        calculo = eventos(g, "robar_calculo")[0].datos
        self.assertEqual(calculo["calculo"], "fuerza_carta")
        self.assertEqual(calculo["resultado"], base + 1)

    def test_c189_etb_lee_la_fuerza_con_modificadores(self):
        g, port, arma = self._montar(33)
        port.fuerza_mod = 2
        base = g.fuerza_efectiva(port)
        jugar_desde_mano(g, arma, port.uid)
        declarar(g)
        self.assertEqual(len(mano(g)), base + 1)

    def test_c189_etb_es_opcional(self):
        g, port, arma = self._montar(34)
        jugar_desde_mano(g, arma, port.uid)
        declarar(g, usar=False)
        self.assertEqual(len(mano(g)), 0)
        self.assertFalse(eventos(g, "etb_efecto"))


# ======================================================================
# #119 Paladin de la Esperanza
# ======================================================================
class Paladin119(PlantillaCartas):
    def _montar(self, seed, n_aliados=2, n_armas=1):
        g = partida(seed)
        aliados = relleno(g, P0, Zone.CASTILLO, n_aliados)
        armas = relleno(g, P0, Zone.CASTILLO, n_armas, CardType.ARMA)
        totem = relleno(g, P0, Zone.CASTILLO, 1, CardType.TOTEM)[0]
        relleno(g, P0, Zone.CASTILLO, 6, CardType.TALISMAN)
        pal = colocar(g, P0, 119, Zone.MANO)
        jugar_desde_mano(g, pal)
        return g, pal, aliados, armas, totem

    def _buscar(self, g, *elegidas):
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 2)
        self.assertEqual(e.minimo, 0)
        elegir(g, *(c.uid for c in elegidas))

    def test_c119_entrada_del_catalogo(self):
        e = self.assert_entrada(119, completo_carta=True)
        self.assertEqual(len(e["programa"]), 1)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertIs(e["programa"][0]["opcional"], True)

    def test_c119_busca_hasta_dos_aliados_y_o_armas_y_los_pone_en_el_cementerio(self):
        g, pal, aliados, armas, totem = self._montar(41)
        declarar(g)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos),
                         set(uids(aliados + armas)))        # ni Totem ni Talisman
        self.assertNotIn(totem.uid, e.candidatos)
        self._buscar(g, aliados[0], armas[0])
        self.assertIs(aliados[0].zona, Zone.CEMENTERIO)
        self.assertIs(armas[0].zona, Zone.CEMENTERIO)
        self.assertIs(aliados[1].zona, Zone.CASTILLO)
        self.assertEqual(len(mano(g)), 0)

    def test_c119_puede_buscar_menos_de_dos(self):
        g, pal, aliados, armas, totem = self._montar(42)
        declarar(g)
        self._buscar(g, aliados[0])
        self.assertIs(aliados[0].zona, Zone.CEMENTERIO)
        self.assertIs(armas[0].zona, Zone.CASTILLO)

    def test_c119_si_lo_haces_roba_hasta_una_por_aliado_puesto(self):
        g, pal, aliados, armas, totem = self._montar(43)
        declarar(g)
        self._buscar(g, aliados[0], aliados[1])
        e = g.elecciones[0]
        self.assertEqual(e.opciones, ("0", "1", "2"))      # «puedes» por unidad
        g.aplicar(Action.elegir_opcion("2"))
        self.assertEqual(len(mano(g)), 2)
        self.assertFalse(g.elecciones)

    def test_c119_puede_robar_menos_que_los_aliados_puestos(self):
        g, pal, aliados, armas, totem = self._montar(44)
        declarar(g)
        self._buscar(g, aliados[0], aliados[1])
        g.aplicar(Action.elegir_opcion("1"))
        self.assertEqual(len(mano(g)), 1)

    def test_c119_las_armas_puestas_no_dan_robo(self):
        g, pal, aliados, armas, totem = self._montar(46, n_aliados=1, n_armas=2)
        declarar(g)
        self._buscar(g, aliados[0], armas[0])
        self.assertEqual(g.elecciones[0].opciones, ("0", "1"))
        g.aplicar(Action.elegir_opcion("1"))
        self.assertEqual(len(mano(g)), 1)

    def test_c119_sin_aliados_puestos_no_se_pregunta_ni_se_roba(self):
        g, pal, aliados, armas, totem = self._montar(47, n_armas=2)
        declarar(g)
        self._buscar(g, armas[0], armas[1])
        self.assertFalse(g.elecciones)
        self.assertEqual(len(mano(g)), 0)
        self.assertIs(armas[1].zona, Zone.CEMENTERIO)

    def test_c119_si_no_buscas_nada_no_hay_robo(self):
        g, pal, aliados, armas, totem = self._montar(48)
        declarar(g)
        self._buscar(g, *())
        self.assertFalse(g.elecciones)
        self.assertEqual(len(mano(g)), 0)

    def test_c119_solo_cuentan_los_aliados_puestos_de_esta_forma(self):
        g = partida(49)
        relleno(g, P0, Zone.CEMENTERIO, 3)          # ya estaban: no cuentan
        arma = relleno(g, P0, Zone.CASTILLO, 1, CardType.ARMA)[0]
        relleno(g, P0, Zone.CASTILLO, 6, CardType.TALISMAN)
        jugar_desde_mano(g, colocar(g, P0, 119, Zone.MANO))
        declarar(g)
        g.aplicar(Action.elegir_cartas((arma.uid,)))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(mano(g)), 0)

    def test_c119_etb_es_opcional(self):
        g, pal, aliados, armas, totem = self._montar(50)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)
        self.assertIs(aliados[0].zona, Zone.CASTILLO)


# ======================================================================
# #201 Karakorum
# ======================================================================
class Karakorum201(PlantillaCartas):
    def _montar(self, seed, propios, rivales=0):
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        tot = colocar(g, P0, 201, Zone.LINEA_APOYO)
        if propios:
            relleno(g, P0, Zone.LINEA_DEFENSA, propios)
        if rivales:
            relleno(g, P1, Zone.LINEA_DEFENSA, rivales)
        return g, tot

    def _elegir_mano(self, g, indice):
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas((e.candidatos[indice],)))

    def test_c201_entrada_del_catalogo(self):
        e = self.assert_entrada(201, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(len(e["activadas"]), 1)

    def test_c201_tus_aliados_ganan_1_de_fuerza(self):
        g = partida(60)
        al = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        base = g.fuerza_efectiva(al)
        colocar(g, P0, 201, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(al), base + 1)

    def test_c201_mira_tantas_cartas_como_aliados_pone_dos_en_mano_y_baraja_el_resto(self):
        g, tot = self._montar(61, propios=4)
        top = [c.uid for c in g.state.jugadores[P0].castillo][:4]
        activar(g, tot)
        e = g.elecciones[0]
        self.assertEqual(tuple(e.candidatos), tuple(top))      # mira 4, no mas
        self._elegir_mano(g, 1)
        self._elegir_mano(g, 0)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(mano(g)), 2)
        self.assertTrue(set(uids(mano(g))) <= set(top))
        resuelto = eventos(g, "mirar_destinos_resueltos")[0].datos
        self.assertEqual(len(resuelto["uids_mirados"]), 4)
        self.assertEqual(len(resuelto["a_mano"]), 2)
        self.assertTrue(eventos(g, "barajar_castillo"))

    def test_c201_con_un_solo_aliado_mira_y_pone_una_carta(self):
        g, tot = self._montar(62, propios=1)
        activar(g, tot)
        self.assertEqual(len(mano(g)), 1)
        self.assertEqual(eventos(g, "mirar_resuelto")[0].datos["cantidad"], 1)

    def test_c201_los_aliados_del_oponente_no_cuentan(self):
        g, tot = self._montar(63, propios=1, rivales=3)
        activar(g, tot)
        self.assertEqual(eventos(g, "mirar_resuelto")[0].datos["cantidad"], 1)

    def test_c201_sin_aliados_la_habilidad_no_se_ofrece(self):
        # ECL-027 P2: con 0 Aliados resolveria un 0 % (antes miraba 0 cartas y
        # barajaba el Castillo). Detalle en test_ecl027.py.
        g, tot = self._montar(64, propios=0)
        self.assertNotIn(Action.habilidad(tot.uid), g.acciones_legales(P0))
        self.assertEqual(eventos(g, "mirar_resuelto"), [])

    def test_c201_una_vez_por_turno(self):
        g, tot = self._montar(65, propios=2)
        activar(g, tot)
        while g.elecciones:
            self._elegir_mano(g, 0)
        self.assertNotIn(Action.habilidad(tot.uid), g.acciones_legales(P0))


# ======================================================================
# #184 Saltigue
# ======================================================================
class Saltigue184(PlantillaCartas):
    def _montar(self, seed, cem_propio=2, cem_rival=2, otros=()):
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        propias = relleno(g, P0, Zone.CEMENTERIO, cem_propio)
        rivales = relleno(g, P1, Zone.CEMENTERIO, cem_rival)
        for d in otros:
            poner_def(g, P0, d, Zone.LINEA_DEFENSA)
        salt = colocar(g, P0, 184, Zone.MANO)
        jugar_con_oro_real(g, salt)
        return g, salt, propias, rivales

    def _repartir(self, g, barajar=(), desterrar=()):
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "repartir_uids")
        elegir(g, *(c.uid for c in barajar))
        if g.elecciones and g.elecciones[0].parametro == "repartir_uids":
            elegir(g, *(c.uid for c in desterrar))

    def test_c184_entrada_del_catalogo(self):
        e = self.assert_entrada(184, completo_carta=True)
        p = e["programa"][0]
        self.assertEqual(p["evento"], "etb")
        self.assertIs(p["opcional"], True)
        self.assertEqual(p["condiciones"][0]["tipo"], "solo_controlas_aliados")

    def test_c184_etb_se_ofrece_si_solo_controlas_sacerdotes(self):
        g, salt, propias, rivales = self._montar(70)
        self.assertEqual(g.elecciones[0].parametro,
                         "declaracion_disparadores")

    def test_c184_etb_se_ofrece_con_otro_sacerdote(self):
        sacerdote = def_aliado(base(), raza="Sacerdote")
        g, salt, *_ = self._montar(71, otros=(sacerdote,))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].parametro,
                         "declaracion_disparadores")

    def test_c184_etb_no_se_ofrece_si_controlas_un_aliado_de_otra_raza(self):
        otro = def_aliado(base(), no_raza="Sacerdote")
        g, salt, *_ = self._montar(72, otros=(otro,))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(mano(g)), 0)

    def test_c184_baraja_hasta_dos_y_roba_esa_misma_cantidad(self):
        g, salt, propias, rivales = self._montar(73)
        declarar(g)
        self._repartir(g, barajar=(propias[0], rivales[0]))
        self.assertFalse(g.elecciones)
        self.assertIs(propias[0].zona, Zone.CASTILLO)
        self.assertIs(rivales[0].zona, Zone.CASTILLO)
        self.assertEqual(len(mano(g)), 2)

    def test_c184_baraja_y_destierra_reparten_el_mismo_presupuesto(self):
        g, salt, propias, rivales = self._montar(74)
        declarar(g)
        self._repartir(g, barajar=(propias[0],), desterrar=(rivales[0],))
        self.assertIs(propias[0].zona, Zone.CASTILLO)
        self.assertIs(rivales[0].zona, Zone.DESTIERRO)
        self.assertEqual(len(mano(g)), 2)

    def test_c184_roba_solo_tantas_como_cartas_movidas(self):
        g, salt, propias, rivales = self._montar(75)
        declarar(g)
        self._repartir(g, barajar=(propias[0],))
        if g.elecciones:
            elegir(g)
        self.assertEqual(len(mano(g)), 1)
        self.assertEqual(
            eventos(g, "robar_calculo")[-1].datos["calculo"],
            "resultado_paso")

    def test_c184_sin_cartas_movidas_no_roba(self):
        g, salt, propias, rivales = self._montar(76)
        declarar(g)
        self._repartir(g)
        if g.elecciones:
            elegir(g)
        self.assertEqual(len(mano(g)), 0)

    def test_c184_etb_es_opcional(self):
        g, salt, propias, rivales = self._montar(77)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(mano(g)), 0)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)


# ======================================================================
# #142 Cadenas del Abismo
# ======================================================================
class Cadenas142(PlantillaCartas):
    def _montar(self, seed, cementerio=8, equipada=True):
        g = partida(seed)
        # El portador necesita Fuerza >= 3 (el test mide «hasta N = Fuerza»):
        # se elige una definicion de fixture con esa Fuerza y se deja inerte.
        from plantilla_cartas import candidatas_fixture, neutralizar

        d_port = next(d for d in candidatas_fixture(
            CardType.ALIADO, g=g, fuerza=3))
        neutralizar(g, d_port)
        port = colocar(g, P0, d_port.numero, Zone.LINEA_DEFENSA)
        cad = colocar(g, P0, 142, Zone.LINEA_APOYO)
        if equipada:
            port.armas.append(cad.uid)
        relleno(g, P0, Zone.CEMENTERIO, cementerio // 2)
        relleno(g, P1, Zone.CEMENTERIO, cementerio - cementerio // 2)
        g.state.turno_de = g.state.activo = P0
        return g, port, cad

    def test_c142_entrada_del_catalogo(self):
        e = self.assert_entrada(142, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["programa"][0]["evento"], "fase_final")

    def test_c142_el_portador_gana_1_de_fuerza(self):
        g, port, cad = self._montar(80, equipada=False)
        base = g.fuerza_efectiva(port)
        port.armas.append(cad.uid)
        self.assertEqual(g.fuerza_efectiva(port), base + 1)

    def test_c142_vigilia_busca_un_arma_y_la_pone_en_la_mano(self):
        g, port, cad = self._montar(81)
        relleno(g, P0, Zone.CASTILLO, 6)
        arma = relleno(g, P0, Zone.CASTILLO, 1, CardType.ARMA)[0]
        g.state.tp = TP.VIGILIA_LIBRE
        activar(g, cad)
        e = g.elecciones[0]
        self.assertIn(arma.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((arma.uid,)))
        self.assertIn(arma, mano(g))

    def test_c142_fase_final_baraja_y_o_destierra_hasta_tantas_como_la_fuerza_del_portador(self):
        g, port, cad = self._montar(82, cementerio=10)
        fuerza = g.fuerza_efectiva(port)
        self.assertGreaterEqual(fuerza, 3)
        a_fase_final(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "repartir_uids")
        self.assertEqual(e.maximo, min(fuerza, 10))
        self.assertIn(f"quedan {fuerza} de {fuerza}", e.prompt)
        cem = list(g.state.jugadores[P0].cementerio) + list(
            g.state.jugadores[P1].cementerio)
        barajada, desterrada = cem[0], cem[1]
        elegir(g, barajada.uid)
        elegir(g, desterrada.uid)
        self.assertIs(barajada.zona, Zone.CASTILLO)
        self.assertIs(desterrada.zona, Zone.DESTIERRO)

    def test_c142_el_presupuesto_incluye_el_bonus_de_la_propia_arma(self):
        g, port, cad = self._montar(83, cementerio=10)
        a_fase_final(g)
        declarar(g)
        calculo = eventos(g, "repartir_calculo")[0].datos
        self.assertEqual(calculo["calculo"], "fuerza_carta")
        self.assertEqual(calculo["resultado"], g.fuerza_efectiva(port))

    def test_c142_fase_final_es_opcional(self):
        g, port, cad = self._montar(84)
        a_fase_final(g)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)

    def test_c142_sin_portador_no_hay_presupuesto(self):
        g, port, cad = self._montar(85, equipada=False)
        a_fase_final(g)
        if g.elecciones and g.elecciones[0].parametro == \
                "declaracion_disparadores":
            declarar(g)
        self.assertFalse(g.elecciones)
        self.assertTrue(eventos(g, "repartir_cantidad_no_resuelta")
                        or eventos(g, "repartir_cantidad_cero"))

    def test_c142_solo_en_tu_fase_final(self):
        g, port, cad = self._montar(86)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        a_fase_final(g)
        self.assertFalse(
            g.elecciones and g.elecciones[0].parametro ==
            "declaracion_disparadores")


# ======================================================================
# #076 Metatron
# ======================================================================
class Metatron076(PlantillaCartas):
    def test_c076_entrada_del_catalogo(self):
        e = self.assert_entrada(76, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["coste_propio"][0]["por_cada"],
                         {"contar": "mano_otras"})

    def test_c076_indestructible(self):
        g = partida(90)
        met = colocar(g, P0, 76, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(met))

    def test_c076_reduce_su_coste_en_un_oro_por_cada_otra_carta_en_la_mano(self):
        g = partida(91)
        met = colocar(g, P0, 76, Zone.MANO)
        self.assertEqual(g.coste_efectivo(met), 5)
        relleno(g, P0, Zone.MANO, 2)
        self.assertEqual(g.coste_efectivo(met), 3)        # no cuenta a si misma

    def test_c076_el_coste_tiene_un_minimo_de_1(self):
        g = partida(92)
        met = colocar(g, P0, 76, Zone.MANO)
        relleno(g, P0, Zone.MANO, 9)
        self.assertEqual(g.coste_efectivo(met), 1)

    def test_c076_vigilia_busca_aliado_o_totem_de_coste_3_o_mas(self):
        g = partida(93)
        met = colocar(g, P0, 76, Zone.LINEA_DEFENSA)
        grande = poner_def(g, P0, def_aliado(g, minimo=3), Zone.CASTILLO)
        chico = poner_def(g, P0, def_aliado(g, maximo=2), Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 4)
        g.state.tp = TP.VIGILIA_LIBRE
        activar(g, met)
        g.aplicar(Action.elegir_opcion("buscar_aliado_o_totem"))
        e = g.elecciones[0]
        self.assertIn(grande.uid, e.candidatos)
        self.assertNotIn(chico.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((grande.uid,)))
        self.assertIn(grande, mano(g))

    def test_c076_vigilia_o_genera_un_oro_para_cartas_de_coste_3_o_mas(self):
        g = partida(94)
        met = colocar(g, P0, 76, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        activar(g, met)
        g.aplicar(Action.elegir_opcion("generar_oro_coste_3"))
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)


# ======================================================================
# #005 Chamuel (y su reimpresion #078)
# ======================================================================
class Chamuel005(PlantillaCartas):
    def _montar(self, seed, modo=None):
        g = partida(seed)
        if modo is not None:
            g.modo_ventana_respuesta = modo
        ch = colocar(g, P0, 5, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 14)
        return g, ch

    def _accion(self, g, ch, indice):
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == ch.uid]
        return acc[indice]

    def _cerrar(self, g):
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())

    def test_c005_entrada_del_catalogo(self):
        e = self.assert_entrada(5, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(e["programa"][0]["evento"], "fase_final")
        self.assertEqual(entrada_de(78)["programa"], e["programa"])
        self.assertEqual(entrada_de(78)["activadas"], e["activadas"])

    def test_c078_reimpresion_con_el_mismo_programa(self):
        e = self.assert_entrada(78, completo_carta=True)
        self.assertEqual(e["activadas"], entrada_de(5)["activadas"])

    def test_c005_vigilia_baraja_hasta_dos_cartas_de_coste_2_o_menos(self):
        g, ch = self._montar(110)
        chicos = [poner_def(g, P0, def_aliado(base(), coste=2), Zone.LINEA_DEFENSA),
                  poner_def(g, P1, def_aliado(base(), coste=1), Zone.LINEA_DEFENSA)]
        grande = poner_def(g, P1, def_aliado(base(), minimo=4),
                           Zone.LINEA_DEFENSA)
        g.aplicar(self._accion(g, ch, 0))
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        self.assertEqual(set(e.candidatos), set(uids(chicos)))
        self.assertNotIn(grande.uid, e.candidatos)
        elegir(g, *uids(chicos))
        self._cerrar(g)
        for c in chicos:
            self.assertIs(c.zona, Zone.CASTILLO)
        self.assertIs(grande.zona, Zone.LINEA_DEFENSA)

    def test_c005_vigilia_puede_barajar_menos_de_dos(self):
        g, ch = self._montar(111)
        chico = poner_def(g, P1, def_aliado(base(), coste=2), Zone.LINEA_DEFENSA)
        g.aplicar(self._accion(g, ch, 0))
        elegir(g, chico.uid)
        self._cerrar(g)
        self.assertIs(chico.zona, Zone.CASTILLO)

    def test_c005_vigilia_roba_dos_y_genera_un_oro_para_jugar_totem(self):
        g, ch = self._montar(112)
        g.aplicar(self._accion(g, ch, 1))
        self._cerrar(g)
        p = g.state.jugadores[P0]
        self.assertEqual(len(p.mano), 2)
        self.assertEqual(p.oro_virtual, 1)
        regla = p.creditos_oro_virtual[0].restriccion
        self.assertTrue(regla.compatible("Tótems", 1))
        for tipo in ("Aliados", "Armas", "Talismanes", "Oros"):
            self.assertFalse(regla.compatible(tipo, 1), tipo)

    def test_c005_vigilia_una_vez_por_turno_para_las_dos_opciones(self):
        g, ch = self._montar(113)
        g.aplicar(self._accion(g, ch, 1))
        self._cerrar(g)
        quedan = [a for a in g.acciones_legales(P0)
                  if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == ch.uid]
        self.assertEqual(len(quedan), 1)           # solo la segunda activada

    def test_c005_el_oponente_bota_tantas_cartas_como_el_coste_de_la_carta(self):
        g, ch = self._montar(114)
        tres = poner_def(g, P1, def_aliado(base(), coste=3), Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P1].castillo)
        g.aplicar(self._accion(g, ch, 2))
        elegir(g, tres.uid)
        self._cerrar(g)
        self.assertEqual(antes - len(g.state.jugadores[P1].castillo), 3)

    def test_c005_usa_el_coste_en_juego_de_la_carta_elegida(self):
        g, ch = self._montar(115)
        colocar(g, P0, 13, Zone.LINEA_DEFENSA)       # Asmodeus: +1 al coste
        tres = poner_def(g, P0, def_aliado(base(), coste=3), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(tres), 4)
        antes = len(g.state.jugadores[P1].castillo)
        g.aplicar(self._accion(g, ch, 2))
        elegir(g, tres.uid)
        self._cerrar(g)
        self.assertEqual(antes - len(g.state.jugadores[P1].castillo), 4)

    def test_c005_un_oro_no_tiene_coste_y_no_es_objetivo_legal(self):
        # ECL-027 P4: antes se podia elegir y valia 0; ahora no es candidato.
        g, ch = self._montar(116)
        oro = relleno(g, P1, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        tres = poner_def(g, P1, def_aliado(base(), coste=3), Zone.LINEA_DEFENSA)
        g.aplicar(self._accion(g, ch, 2))
        self.assertNotIn(oro.uid, g.elecciones[0].candidatos)
        self.assertIn(tres.uid, g.elecciones[0].candidatos)

    def test_c005_objetivo_que_deja_de_ser_valido_aporta_cero(self):
        g, ch = self._montar(117, modo="siempre")
        tres = poner_def(g, P1, def_aliado(base(), coste=3), Zone.LINEA_DEFENSA)
        g.aplicar(self._accion(g, ch, 2))
        elegir(g, tres.uid)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        g.state.mover(tres, Zone.CEMENTERIO, razon="fixture")
        antes = len(g.state.jugadores[P1].castillo)
        self._cerrar(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        self.assertTrue(eventos(g, "objetivo_no_vigente"))

    def test_c005_activada_del_oponente_es_una_vez_por_turno(self):
        g, ch = self._montar(118)
        g.aplicar(self._accion(g, ch, 2))       # unica candidata: se capta sola
        self._cerrar(g)
        quedan = [a for a in g.acciones_legales(P0)
                  if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == ch.uid]
        self.assertEqual(len(quedan), 2)           # las dos opciones de Vigilia

    def test_c005_fase_final_baraja_y_o_destierra_hasta_cuatro_de_los_cementerios(self):
        g, ch = self._montar(119)
        propias = relleno(g, P0, Zone.CEMENTERIO, 3)
        rivales = relleno(g, P1, Zone.CEMENTERIO, 3)
        a_fase_final(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertIn("quedan 4 de 4", e.prompt)
        elegir(g, propias[0].uid, rivales[0].uid)
        elegir(g, propias[1].uid, rivales[1].uid)
        self.assertIs(propias[0].zona, Zone.CASTILLO)
        self.assertIs(rivales[0].zona, Zone.CASTILLO)
        self.assertIs(propias[1].zona, Zone.DESTIERRO)
        self.assertIs(rivales[1].zona, Zone.DESTIERRO)

    def test_c005_fase_final_es_opcional(self):
        g, ch = self._montar(120)
        relleno(g, P0, Zone.CEMENTERIO, 2)
        a_fase_final(g)
        declarar(g, usar=False)
        self.assertFalse(g.elecciones)


# ======================================================================
# #153 Sandalfon
# ======================================================================
class Sandalfon153(PlantillaCartas):
    def _montar_activa(self, seed, castillo_defs, rival=14):
        g = partida(seed)
        for d in castillo_defs:
            poner_def(g, P0, d, Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 3)
        castillo_rival(g, rival)
        sand = colocar(g, P0, 153, Zone.LINEA_DEFENSA)
        return g, sand

    def test_c153_entrada_del_catalogo(self):
        e = self.assert_entrada(153, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["coste_propio"][0]["n"], 2)

    def test_c153_reduce_su_coste_en_dos_oros_por_cada_carta_de_coste_3_o_mas(self):
        g = partida(100)
        sand = colocar(g, P0, 153, Zone.MANO)
        self.assertEqual(g.coste_efectivo(sand), 5)
        poner_def(g, P0, def_aliado(g, minimo=3), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(sand), 3)
        poner_def(g, P0, def_aliado(g, minimo=3), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(sand), 1)

    def test_c153_el_coste_tiene_un_minimo_de_1(self):
        g = partida(101)
        sand = colocar(g, P0, 153, Zone.MANO)
        for _ in range(4):
            poner_def(g, P0, def_aliado(g, minimo=3), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(sand), 1)

    def test_c153_las_cartas_de_menos_coste_y_los_oros_no_cuentan(self):
        g = partida(102)
        sand = colocar(g, P0, 153, Zone.MANO)
        poner_def(g, P0, def_aliado(g, maximo=2), Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.RESERVA_ORO, 2, CardType.ORO)
        self.assertEqual(g.coste_efectivo(sand), 5)

    def test_c153_las_cartas_del_oponente_no_cuentan(self):
        g = partida(103)
        sand = colocar(g, P0, 153, Zone.MANO)
        poner_def(g, P1, def_aliado(g, minimo=3), Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(sand), 5)

    def test_c153_muestra_hasta_coste_4_o_mas_la_pone_en_mano_baraja_y_el_oponente_bota_su_coste(self):
        d4 = def_aliado(base(), minimo=4, maximo=4)
        g, sand = self._montar_activa(104, [d4])
        objetivo = next(c for c in g.state.jugadores[P0].castillo
                        if c.def_id == d4.id)
        antes = len(g.state.jugadores[P1].castillo)
        activar(g, sand)
        self.assertFalse(g.elecciones)
        self.assertIn(objetivo, mano(g))
        self.assertEqual(antes - len(g.state.jugadores[P1].castillo), 4)
        self.assertTrue(eventos(g, "barajar_castillo"))

    def test_c153_el_oponente_bota_cartas_igual_al_coste_de_la_carta_puesta_en_mano(self):
        d5 = def_aliado(base(), minimo=5)
        g, sand = self._montar_activa(105, [d5])
        antes = len(g.state.jugadores[P1].castillo)
        activar(g, sand)
        self.assertEqual(antes - len(g.state.jugadores[P1].castillo),
                         DB.get(d5.id).coste_oro)

    def test_c153_sin_carta_de_coste_4_o_mas_no_pone_nada_ni_bota(self):
        g, sand = self._montar_activa(106, [])
        for c in list(g.state.jugadores[P0].castillo):
            self.assertLess(DB.get(c.def_id).coste_oro or 0, 4)
        antes = len(g.state.jugadores[P1].castillo)
        activar(g, sand)
        self.assertEqual(len(mano(g)), 0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)

    def test_c153_una_vez_por_turno(self):
        d4 = def_aliado(base(), minimo=4, maximo=4)
        g, sand = self._montar_activa(107, [d4])
        activar(g, sand)
        self.assertNotIn(Action.habilidad(sand.uid), g.acciones_legales(P0))


if __name__ == "__main__":
    unittest.main()
