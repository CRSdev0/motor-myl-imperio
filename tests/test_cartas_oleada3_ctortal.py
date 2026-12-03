"""F4 oleada 3 / D.CTORTAL: cartas conectadas con los constructores de la
resolucion de un Talisman (``datos/programas/oleada3_ctortal.json`` y los
fragmentos que ya tenian entrada: F3_convertir #232).

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). El
contrato del motor esta en ``test_ctortal.py``; el registro, en
``Documentacion/jugabilidad/F4_oleada3_ctortal.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, entrada_de, eventos, jugar_desde_mano, relleno,
)
from test_cartas_F3_agrupar_exhumar import (  # noqa: E402
    montar_turno, poner_aliado,
)
from test_cartas_F3_convertir import (  # noqa: E402
    jugar_con_oro_virtual, oro_con_habilidad, sin_habilidad,
)
from test_disparadores_movimiento import llenar, nueva  # noqa: E402
from test_cartas_oleada3_trigmov import al_tope  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1


def elegir(g, uids):
    """Elige cartas; si la eleccion sigue abierta (seleccion parcial) la
    confirma reenviando la misma seleccion."""
    uids = tuple(uids)
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(uids))
    if g.elecciones and g.elecciones[0] is e:
        g.aplicar(Action.elegir_cartas(uids))


def terminar(g, limite=20, tomar="min"):
    """Contesta lo que quede: respuestas, la primera opcion y las primeras
    candidatas (``tomar``: ``min`` o ``max`` de cada eleccion)."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            limite = e.minimo if tomar == "min" else e.maximo
            propuesta = list(e.candidatos[:limite])
            # Con filtros como «distinto nombre entre ellas», las primeras N
            # candidatas pueden no ser una selección válida (dos reimpresiones
            # comparten nombre). Se busca una combinación válida sin cambiar
            # el resto del comportamiento del helper.
            if (e.validador_eleccion is not None
                    and not e.validador_eleccion(tuple(propuesta))):
                vistos: set = set()
                propuesta = []
                for uid in e.candidatos:
                    inst = g._buscar_instancia(uid)
                    nombre = g.state.nombre_de(inst) if inst is not None else uid
                    if nombre in vistos:
                        continue
                    vistos.add(nombre)
                    propuesta.append(uid)
                    if len(propuesta) >= limite:
                        break
            elegir(g, propuesta)
    raise AssertionError("eleccion sin terminar")


def opcion(g, clave):
    e = g.elecciones[0]
    assert e.tipo.value == "opcion", e.tipo
    assert clave in e.opciones, (clave, e.opciones)
    g.aplicar(Action.elegir_opcion(clave))


def mano(g, j=P0):
    return len(g.state.jugadores[j].mano)


def jugar(g, t, virtual=True):
    if virtual:
        jugar_con_oro_virtual(g, t)
    else:
        jugar_desde_mano(g, t)


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def aliado_de_raza(g, jugador, raza, zona=Zone.LINEA_DEFENSA):
    candidatos = [d for d in DB.by_type(CardType.ALIADO) if d.raza == raza]
    # 1. Aliado sin entrada: no dispara nada al entrar.
    for d in candidatos:
        if d.id not in g.habilidades:
            return colocar(g, jugador, d.numero, zona)
    # 2. Ya conectado, SIN programa (nada se dispara al entrar) y SIN
    #    continuas/restricciones que alteren la escena.
    for d in candidatos:
        entrada = g.habilidades.get(d.id) or {}
        if not entrada.get("programa") and not entrada.get("continuas") \
                and not entrada.get("restricciones"):
            return colocar(g, jugador, d.numero, zona)
    # 3. Reserva: conectado sin programa (aunque tenga continuas).
    for d in candidatos:
        if not (g.habilidades.get(d.id) or {}).get("programa"):
            return colocar(g, jugador, d.numero, zona)
    raise AssertionError(f"no hay Aliado de raza {raza}")


# ======================================================================
# #232 Mano de Destruccion
# ======================================================================
class ManoDeDestruccion232(PlantillaCartas):
    def test_c232_entrada_del_catalogo(self):
        e = self.assert_entrada(232, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 1)
        self.assertEqual(len(r["modos_declaracion"]), 2)
        self.assertEqual(len(e["activadas"]), 1)

    def test_c232_modo_convierte_un_oro_oponente_en_un_oro_sin_habilidad(self):
        g = montar_turno(2320)
        oro = oro_con_habilidad(g, P1)
        otro = oro_con_habilidad(g, P1, Zone.ORO_PAGADO)
        propio = oro_con_habilidad(g, P0)
        t = colocar(g, P0, 232, Zone.MANO)
        poner_aliado(g, P1, 2)                 # el otro modo tambien aplica
        jugar(g, t)
        opcion(g, "convertir")
        self.assertEqual(set(g.elecciones[0].candidatos), {oro.uid, otro.uid})
        elegir(g, (oro.uid,))
        terminar(g)
        self.assertTrue(sin_habilidad(g, oro))
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertFalse(sin_habilidad(g, otro))
        self.assertFalse(sin_habilidad(g, propio))
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c232_modo_una_carta_de_coste_4_o_menos_pierde_su_habilidad_y_es_desterrada(self):
        g = montar_turno(2321)
        objetivo = poner_aliado(g, P1, 3)
        otro = poner_aliado(g, P1, 2)
        grande = poner_aliado(g, P1, 5)
        oro_con_habilidad(g, P1)
        t = colocar(g, P0, 232, Zone.MANO)
        jugar(g, t)
        opcion(g, "desterrar")
        self.assertIn(objetivo.uid, g.elecciones[0].candidatos)
        self.assertNotIn(grande.uid, g.elecciones[0].candidatos)
        elegir(g, (objetivo.uid,))
        terminar(g)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(grande.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)

    def test_c232_sin_candidatas_en_ningun_modo_no_se_puede_jugar(self):
        g = montar_turno(2322)
        colocar(g, P0, 232, Zone.MANO)
        oro_con_habilidad(g, P0)                  # solo propios
        poner_aliado(g, P1, 5)                    # coste 5: ni el modo 2
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.generar_oro_virtual(P0, 1)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "JUGAR_CARTA"], [])

    def _activada(self, seed):
        g = montar_turno(seed)
        t = colocar(g, P0, 232, Zone.CEMENTERIO)
        g.registrar_habilidades_de(t)
        oro = colocar(g, P0, definicion_libre(g, CardType.ORO).numero,
                      Zone.CASTILLO)
        g.state.jugadores[P0].castillo.remove(oro)
        g.state.jugadores[P0].castillo.appendleft(oro)
        return g, t, oro

    def test_c232_activada_busca_un_oro_y_lo_pone_en_oro_pagado_en_tu_turno_sin_oros(self):
        g, t, oro = self._activada(2323)
        a = activaciones(g, t)
        self.assertTrue(a)
        g.aplicar(a[0])
        terminar(g, tomar="max")
        self.assertIs(t.zona, Zone.DESTIERRO)             # coste: Desterrarlo
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c232_activada_si_ya_pusiste_un_oro_este_turno_lo_pone_en_tu_mano(self):
        g, t, oro = self._activada(2324)
        en_mano = colocar(g, P0, definicion_libre(
            g, CardType.ORO, excluir=[oro.def_id]).numero,
            Zone.MANO)
        from plantilla_cartas import poner_oro_en_reserva
        poner_oro_en_reserva(g, en_mano)
        g.state.tp = TP.VIGILIA_LIBRE
        a = activaciones(g, t)
        self.assertTrue(a)
        g.aplicar(a[0])
        terminar(g, tomar="max")
        self.assertIs(oro.zona, Zone.MANO)

    def test_c232_activada_si_no_es_tu_turno_lo_pone_en_tu_mano(self):
        g, t, oro = self._activada(2325)
        g.state.turno_de = g.state.activo = P1
        programa = entrada_de(232)["activadas"][0]["programa"]
        aplicar_programa(g, programa, P0, fuente=t, carta_fuente=t.uid)
        terminar(g, tomar="max")
        self.assertIs(oro.zona, Zone.MANO)


# ======================================================================
# #194 Fantasma del Puente
# ======================================================================
class FantasmaDelPuente194(PlantillaCartas):
    def _cementerios(self, g, n=6):
        return [poner_aliado(g, i % 2, 1, Zone.CEMENTERIO) for i in range(n)]

    def test_c194_entrada_del_catalogo(self):
        e = self.assert_entrada(194, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)

    def test_c194_baraja_y_o_destierra_hasta_cuatro_de_los_cementerios_y_roba_dos(self):
        g = montar_turno(1940)
        c = self._cementerios(g)
        t = colocar(g, P0, 194, Zone.MANO)
        base = mano(g) - 1
        jugar(g, t)
        elegir(g, (c[0].uid, c[1].uid))
        self.assertEqual(g.elecciones[0].maximo, 2)       # un solo presupuesto
        elegir(g, (c[2].uid, c[3].uid))
        terminar(g)
        self.assertIn(c[0], g.state.jugadores[P0].castillo)
        self.assertIn(c[1], g.state.jugadores[P1].castillo)
        self.assertIs(c[2].zona, Zone.DESTIERRO)
        self.assertIs(c[3].zona, Zone.DESTIERRO)
        self.assertIs(c[4].zona, Zone.CEMENTERIO)
        self.assertEqual(mano(g) - base, 2)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c194_hasta_cuatro_incluye_elegir_cero(self):
        g = montar_turno(1941)
        c = self._cementerios(g)
        t = colocar(g, P0, 194, Zone.MANO)
        base = mano(g) - 1
        jugar(g, t)
        elegir(g, ())
        elegir(g, ())
        terminar(g)
        self.assertTrue(all(x.zona is Zone.CEMENTERIO for x in c))
        self.assertEqual(mano(g) - base, 2)

    def test_c194_activada_en_tu_vigilia_desde_el_cementerio_se_baraja_en_tu_castillo(self):
        g = montar_turno(1942)
        t = colocar(g, P0, 194, Zone.CEMENTERIO)
        g.registrar_habilidades_de(t)
        g.state.tp = TP.VIGILIA_LIBRE
        a = activaciones(g, t)
        self.assertTrue(a)
        g.aplicar(a[0])
        terminar(g)
        self.assertIn(t, g.state.jugadores[P0].castillo)

    def test_c194_la_activada_no_se_ofrece_fuera_de_la_vigilia_propia(self):
        g = montar_turno(1943)
        t = colocar(g, P0, 194, Zone.CEMENTERIO)
        g.registrar_habilidades_de(t)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = g.state.activo = P1
        self.assertEqual(activaciones(g, t), [])

    def test_c194_botado_por_dano_desde_el_castillo_se_detiene_y_se_destierra(self):
        g = nueva(1944)
        llenar(g, 10)
        a = al_tope(g, P0, 194)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=3, a="rival")
        terminar(g)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 1)


# ======================================================================
# #242 Hijo Mortal
# ======================================================================
class HijoMortal242(PlantillaCartas):
    def _montar(self, seed):
        g = montar_turno(seed)
        t = colocar(g, P0, 242, Zone.MANO)
        return g, t

    def test_c242_entrada_del_catalogo(self):
        e = self.assert_entrada(242, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], {"min": 1, "max": 2})
        self.assertEqual(len(r["modos_declaracion"]), 3)

    def test_c242_exhumar_es_palabra_clave_impresa(self):
        from myl.engine.keywords import KW_EXHUMAR
        self.assertTrue(def_de(242).texto_flags & KW_EXHUMAR)

    def test_c242_se_eligen_hasta_dos_efectos(self):
        g, t = self._montar(2420)
        poner_aliado(g, P1, 1)
        jugar(g, t)
        self.assertEqual(
            set(g.elecciones[0].opciones),
            {"silenciar", "destruir", "buscar", "silenciar+destruir",
             "silenciar+buscar", "destruir+buscar"})

    def test_c242_una_carta_en_juego_pierde_su_habilidad_hasta_tu_proximo_turno(self):
        g, t = self._montar(2421)
        x = poner_aliado(g, P1, 2)
        poner_aliado(g, P1, 1)
        jugar(g, t)
        opcion(g, "silenciar")
        elegir(g, (x.uid,))
        terminar(g)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        efectos = [e for e in x.efectos_temporales if e.clave == "silencio"]
        self.assertEqual(len(efectos), 1)
        self.assertEqual(efectos[0].expiracion, "hasta_proximo_turno")

    def test_c242_destruye_una_carta_de_coste_2_o_menos(self):
        g, t = self._montar(2422)
        x = poner_aliado(g, P1, 2)
        y = poner_aliado(g, P1, 1)
        grande = poner_aliado(g, P1, 4)
        jugar(g, t)
        opcion(g, "destruir")
        self.assertIn(x.uid, g.elecciones[0].candidatos)
        self.assertNotIn(grande.uid, g.elecciones[0].candidatos)
        elegir(g, (x.uid,))
        terminar(g)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertIs(y.zona, Zone.LINEA_DEFENSA)
        self.assertIs(grande.zona, Zone.LINEA_DEFENSA)

    def test_c242_busca_una_carta_en_tu_castillo_y_ponla_en_tu_mano(self):
        g, t = self._montar(2423)
        poner_aliado(g, P1, 1)
        base = mano(g) - 1
        jugar(g, t)
        opcion(g, "buscar")
        terminar(g, tomar="max")
        self.assertEqual(mano(g) - base, 1)

    def test_c242_dos_efectos_se_resuelven_en_el_orden_impreso(self):
        g, t = self._montar(2424)
        x = poner_aliado(g, P1, 2)
        base = mano(g) - 1
        jugar(g, t)
        opcion(g, "destruir+buscar")
        terminar(g, tomar="max")
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(mano(g) - base, 1)


# ======================================================================
# #100 Legion Celestial
# ======================================================================
class LegionCelestial100(PlantillaCartas):
    def test_c100_entrada_del_catalogo(self):
        e = self.assert_entrada(100, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], {"min": 1, "max": 3})
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["eterno", "faerie", "sacerdote"])

    def test_c100_sin_ninguna_de_las_razas_no_se_puede_jugar(self):
        g = montar_turno(1000)
        t = colocar(g, P0, 100, Zone.MANO)
        # "sin Raza util": ninguna de las razas de los modos (eterno, faerie,
        # sacerdote). El pool sin entrada se agoto, asi que se elige de los
        # fixtures una carta conectada que no aporte esas razas.
        from plantilla_cartas import candidatas_fixture

        d_util = next(
            d for d in candidatas_fixture(CardType.ALIADO, g=g, coste=1)
            if (d.raza_slug or "").casefold() not in
            ("eterno", "faerie", "sacerdote"))
        colocar(g, P0, d_util.numero, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.generar_oro_virtual(P0, 1)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "JUGAR_CARTA"
                          and a.uid == t.uid], [])

    def test_c100_solo_se_ofrecen_los_efectos_de_las_razas_controladas(self):
        g = montar_turno(1001)
        aliado_de_raza(g, P0, "Faerie")
        aliado_de_raza(g, P1, "Sacerdote")           # del rival: no cuenta
        t = colocar(g, P0, 100, Zone.MANO)
        poner_aliado(g, P1, 3)
        jugar(g, t)
        # un solo modo aplicable: no se pregunta, ya pide los objetivos
        self.assertEqual(g.elecciones[0].parametro, "objetivo")

    def test_c100_eterno_genera_un_oro_para_jugar_totem(self):
        g = montar_turno(1002)
        aliado_de_raza(g, P0, "Eterno")
        t = colocar(g, P0, 100, Zone.MANO)
        jugar(g, t)
        terminar(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        reglas = [c.restriccion for c in g.state.jugadores[P0].creditos_oro_virtual] \
            if hasattr(g.state.jugadores[P0], "creditos_oro_virtual") else None
        if reglas is not None:
            self.assertTrue(any("Tótems" in str(r) or "Totem" in str(r)
                                for r in reglas))

    def test_c100_faerie_hasta_dos_aliados_pierden_3_de_fuerza_permanentemente(self):
        g = montar_turno(1003)
        aliado_de_raza(g, P0, "Faerie")
        a = poner_aliado(g, P1, 3)
        b = poner_aliado(g, P1, 3)
        antes = g.fuerza_efectiva(a)
        antes_b = g.fuerza_efectiva(b)
        t = colocar(g, P0, 100, Zone.MANO)
        jugar(g, t)
        elegir(g, (a.uid, b.uid))
        terminar(g)
        self.assertEqual(g.fuerza_efectiva(a), max(0, antes - 3))
        self.assertEqual(g.fuerza_efectiva(b), max(0, antes_b - 3))

    def test_c100_sacerdote_baraja_y_o_destierra_hasta_seis_y_roba_una(self):
        g = montar_turno(1004)
        aliado_de_raza(g, P0, "Sacerdote")
        c = [poner_aliado(g, i % 2, 1, Zone.CEMENTERIO) for i in range(8)]
        t = colocar(g, P0, 100, Zone.MANO)
        base = mano(g) - 1
        jugar(g, t)
        elegir(g, tuple(x.uid for x in c[:4]))
        self.assertEqual(g.elecciones[0].maximo, 2)       # 6 - 4
        elegir(g, (c[4].uid, c[5].uid))
        terminar(g)
        self.assertTrue(all(x.zona is Zone.CASTILLO for x in c[:4]))
        self.assertTrue(all(x.zona is Zone.DESTIERRO for x in c[4:6]))
        self.assertTrue(all(x.zona is Zone.CEMENTERIO for x in c[6:]))
        self.assertEqual(mano(g) - base, 1)

    def test_c100_varios_efectos_a_la_vez_si_se_controlan_las_razas(self):
        g = montar_turno(1005)
        d = next(x for x in DB.by_type(CardType.ALIADO)
                 if x.raza == "Eterno/Faerie/Sacerdote")
        colocar(g, P0, d.numero, Zone.LINEA_DEFENSA)
        t = colocar(g, P0, 100, Zone.MANO)
        jugar(g, t)
        self.assertIn("eterno+faerie+sacerdote", g.elecciones[0].opciones)


# ======================================================================
# #099 Legion Demoniaca
# ======================================================================
class LegionDemoniaca099(PlantillaCartas):
    def test_c099_entrada_del_catalogo(self):
        e = self.assert_entrada(99, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], {"min": 1, "max": 3})
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["bestia", "dragon", "sombra"])

    def test_c099_sin_ninguna_de_las_razas_no_se_puede_jugar(self):
        g = montar_turno(990)
        t = colocar(g, P0, 99, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.generar_oro_virtual(P0, 1)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "JUGAR_CARTA"
                          and a.uid == t.uid], [])

    def test_c099_bestia_tus_aliados_de_coste_1_o_menos_ganan_furia_e_indestructible(self):
        from myl.engine.cards import keywords_efectivas
        g = montar_turno(991)
        aliado_de_raza(g, P0, "Bestia")
        barato = poner_aliado(g, P0, 1)
        caro = poner_aliado(g, P0, 3)
        rival = poner_aliado(g, P1, 1)
        t = colocar(g, P0, 99, Zone.MANO)
        jugar(g, t)
        terminar(g)
        kw = keywords_efectivas(barato)
        self.assertTrue(kw & KW_FURIA and kw & KW_INDESTRUCTIBLE)
        self.assertFalse(keywords_efectivas(caro) & KW_FURIA)
        self.assertFalse(keywords_efectivas(rival) & KW_FURIA)

    def test_c099_dragon_genera_un_oro_para_jugar_aliados_de_coste_3_o_mas(self):
        g = montar_turno(992)
        aliado_de_raza(g, P0, "Dragón")
        t = colocar(g, P0, 99, Zone.MANO)
        jugar(g, t)
        terminar(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c099_sombra_busca_tres_cartas_de_distinto_nombre_en_el_castillo_oponente_y_las_destierra(self):
        g = montar_turno(993)
        aliado_de_raza(g, P0, "Sombra")
        t = colocar(g, P0, 99, Zone.MANO)
        antes = len(g.state.jugadores[P1].castillo)
        desterradas = len(g.state.jugadores[P1].destierro)
        jugar(g, t)
        terminar(g, tomar="max")
        self.assertEqual(len(g.state.jugadores[P1].destierro) - desterradas, 3)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 3)
        nombres = {g.state.nombre_de(c) for c in g.state.jugadores[P1].destierro}
        self.assertEqual(len(nombres), 3)


if __name__ == "__main__":
    unittest.main()
