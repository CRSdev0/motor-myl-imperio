"""F4 oleada 3 / D.FUERZA: #043 Espada del Juicio, #057 Marca de los Justos,
#087 Abel (parcial), #173 Altar del Juramento, #222 Udjat y #236 Dulce Canasta
(fragmento ``datos/programas/oleada3_fuerza.json``; #236 extiende A1_buscar).

Un test por clausula (nombres ``test_cNNN_*``, ver ``plantilla_cartas.py``). El
contrato del verbo ``modificar_fuerza`` y de la Marca esta en
``test_modificar_fuerza.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    def_de, definicion_libre, entrada_de, eventos, jugar_desde_mano, partida,
    poner_oro_en_reserva, relleno, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1


def responder(g, opcion=None, elegir=None, limite=30):
    """Contesta las elecciones pendientes.

    ``opcion``: id de opcion/modo o cantidad ("0", "1", "2") a preferir;
    ``elegir``: UID preferidos en elecciones de cartas (el resto, las primeras).
    Las ventanas de respuesta se cierran sin responder y la declaracion de
    disparadores opcionales los declara todos.
    """
    elegir = list(elegir or ())
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            clave = opcion if opcion in e.opciones else e.opciones[0]
            g.aplicar(Action.elegir_opcion(clave))
        elif e.tipo.value == "orden":
            g.aplicar(Action.elegir_orden(
                [c for c in e.candidatos if c not in e.eleccion_uids][0]))
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        else:
            pref = [u for u in elegir if u in e.candidatos][:e.maximo]
            if len(pref) < e.minimo:
                pref += [u for u in e.candidatos if u not in pref][
                    :e.minimo - len(pref)]
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar(g, fuente, indice=0, *objetivos, opcion=None):
    """Activa la opcion ``indice`` de la habilidad de ``fuente`` y resuelve
    (sin opciones, la accion lleva ``objetivo=None``)."""
    acc = [a for a in activaciones(g, fuente)
           if a.objetivo == indice or a.objetivo is None]
    assert acc, (indice, activaciones(g, fuente))
    g.aplicar(acc[0])
    responder(g, opcion=opcion, elegir=objetivos)


def aliados(g, jugador, n, zona=Zone.LINEA_DEFENSA, raza=None):
    from plantilla_cartas import candidatas_fixture

    out = []
    for d in candidatas_fixture(CardType.ALIADO, g=g):
        if len(out) == n:
            break
        if (d.fuerza is not None and d.fuerza >= 3
                and (raza is None or d.raza == raza)
                and (raza is not None or d.raza != "H\u00e9roe")):
            inst = CardInst(
                uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                controller=jugador if zona.en_juego else None, zona=zona,
                texto_flags=d.texto_flags)
            g.state.jugadores[jugador].zona(zona).append(inst)
            out.append(inst)
    assert len(out) == n
    return out

def base(g, inst):
    return g.db.get(inst.def_id).fuerza


def a_fase_final(g):
    g.state.tp = TP.INICIO_FASE_FINAL
    g.auto_avanzar()


def montar_turno(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 14)
    return g


def cp089(g):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-089" in repr(e.datos)]


# ======================================================================
# #043 Espada del Juicio
# ======================================================================
class Espada043(PlantillaCartas):
    def _montar(self, seed=51):
        g = partida(seed)
        port = aliados(g, P0, 1)[0]
        relleno(g, P0, Zone.CASTILLO, 14)
        relleno(g, P1, Zone.CASTILLO, 14)
        espada = colocar(g, P0, 43, Zone.MANO)
        return g, port, espada

    def _jugada(self, seed=51, opcion="castillo_propio"):
        g, port, espada = self._montar(seed)
        jugar_desde_mano(g, espada, port.uid)
        responder(g, opcion=opcion)
        return g, port, espada

    def test_c043_entrada_del_catalogo(self):
        e = self.assert_entrada(43, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 2)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_turno"])
        self.assertEqual(len(e["activadas"]), 1)

    def test_c043_el_portador_gana_2_de_fuerza(self):
        g, port, espada = self._montar()
        antes = g.fuerza_efectiva(port)
        jugar_desde_mano(g, espada, port.uid)
        responder(g)
        self.assertEqual(g.fuerza_efectiva(port), antes + 2)

    def test_c043_el_portador_gana_imbloqueable(self):
        g, port, espada = self._montar(52)
        self.assertFalse(C.keywords_con_auras(g, port) & KW_IMBLOQUEABLE)
        jugar_desde_mano(g, espada, port.uid)
        responder(g)
        self.assertTrue(C.keywords_con_auras(g, port) & KW_IMBLOQUEABLE)

    def test_c043_etb_destierra_tres_del_tope_de_tu_castillo_y_roba(self):
        g, port, espada = self._montar(53)
        tope = [c.uid for c in list(g.state.jugadores[P0].castillo)[:3]]
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar_desde_mano(g, espada, port.uid)
        responder(g, opcion="castillo_propio")
        self.assertEqual([c.uid for c in g.state.jugadores[P0].destierro], tope)
        # La Espada sale de la mano al jugarse y el ETB roba una carta.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)

    def test_c043_etb_puede_desterrar_del_tope_del_castillo_oponente(self):
        g, port, espada = self._montar(54)
        tope = [c.uid for c in list(g.state.jugadores[P1].castillo)[:3]]
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar_desde_mano(g, espada, port.uid)
        responder(g, opcion="castillo_oponente")
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro], tope)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)

    def test_c043_en_tu_agrupacion_destierra_tres_y_roba(self):
        g = montar_turno(55)
        port = aliados(g, P1, 1)[0]
        espada = colocar(g, P1, 43, Zone.LINEA_APOYO)
        port.armas.append(espada.uid)
        mano_antes = len(g.state.jugadores[P1].mano)
        a_fase_final(g)                      # termina J0; arranca J1
        responder(g, opcion="castillo_propio")
        self.assertEqual(g.state.turno_de, P1)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes + 1)
        self.assertTrue(any(e.jugador == P1 and e.datos.get("n") == 1
                            for e in eventos(g, "robar")))

    def test_c043_agrupacion_solo_en_el_turno_propio(self):
        g = montar_turno(56)
        port = aliados(g, P0, 1)[0]
        espada = colocar(g, P0, 43, Zone.LINEA_APOYO)
        port.armas.append(espada.uid)
        a_fase_final(g)                      # arranca J1: no es tu Agrupacion
        responder(g, opcion="castillo_propio")
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)

    def _en_cementerio(self, seed):
        g = partida(seed)
        objetivo = aliados(g, P0, 1)[0]
        espada = colocar(g, P0, 43, Zone.CEMENTERIO)
        return g, objetivo, espada

    def test_c043_desterrarla_del_cementerio_un_aliado_gana_2_permanente(self):
        g, objetivo, espada = self._en_cementerio(57)
        antes = g.fuerza_efectiva(objetivo)
        activar(g, espada, 0, objetivo.uid)
        self.assertIs(espada.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(objetivo), antes + 2)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(objetivo), antes + 2)

    def test_c043_desterrarla_del_cementerio_un_aliado_pierde_2_permanente(self):
        g, objetivo, espada = self._en_cementerio(58)
        antes = g.fuerza_efectiva(objetivo)
        activar(g, espada, 1, objetivo.uid)
        self.assertIs(espada.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(objetivo), antes - 2)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(objetivo), antes - 2)

    def test_c043_el_objetivo_puede_ser_un_aliado_rival(self):
        g, objetivo, espada = self._en_cementerio(59)
        rival = aliados(g, P1, 1)[0]
        antes = g.fuerza_efectiva(rival)
        activar(g, espada, 1, rival.uid)
        self.assertEqual(g.fuerza_efectiva(rival), antes - 2)

    def test_c043_la_activada_solo_se_ofrece_desde_el_cementerio(self):
        g = partida(60)
        aliados(g, P0, 1)
        espada = colocar(g, P0, 43, Zone.MANO)
        self.assertFalse(activaciones(g, espada))


# ======================================================================
# #057 Marca de los Justos
# ======================================================================
class Marca057(PlantillaCartas):
    def _marca_resuelta(self, seed):
        g = partida(seed)
        x, y = aliados(g, P0, 2)
        marca = colocar(g, P0, 57, Zone.MANO)
        jugar_desde_mano(g, marca)
        responder(g)
        return g, x, y, marca

    def test_c057_entrada_del_catalogo(self):
        e = self.assert_entrada(57, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["programa"],
                         [{"v": "marca_justos"}])
        self.assertEqual(len(e["activadas"]), 1)

    def test_c057_resuelta_fija_la_marca_del_turno(self):
        g, x, y, marca = self._marca_resuelta(61)
        self.assertEqual(g.state.marca_justos_turno, g.state.turno)
        self.assertIs(marca.zona, Zone.CEMENTERIO)

    def test_c057_las_ganancias_de_fuerza_se_duplican_hasta_cuatro_por_vez(self):
        from myl.engine import efectos as E
        g, x, y, marca = self._marca_resuelta(62)
        for uid, n in ((x.uid, 1), (y.uid, 3)):
            E.aplicar(g, ["modificar_fuerza"], P0, carta=uid, n=n)
        self.assertEqual(g.fuerza_efectiva(x), base(g, x) + 2)
        self.assertEqual(g.fuerza_efectiva(y), base(g, y) + 4)

    def test_c057_no_puede_modificar_su_fuerza_de_otra_forma(self):
        from myl.engine import efectos as E
        g, x, y, marca = self._marca_resuelta(63)
        E.aplicar(g, ["modificar_fuerza"], P1, carta=x.uid, n=2, signo="pierde")
        self.assertEqual(g.fuerza_efectiva(x), base(g, x))
        self.assertTrue(eventos(g, "fuerza_bloqueada_marca_justos"))

    def test_c057_no_afecta_a_las_continuas(self):
        g, x, y, marca = self._marca_resuelta(64)
        sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
        self.assertTrue(sariel.zona.en_juego)
        # Sariel resta 1 a los Aliados oponentes sin que la Marca lo bloquee.
        self.assertEqual(g.fuerza_efectiva(x), base(g, x) - 1)

    def test_c057_la_marca_dura_solo_el_turno(self):
        from myl.engine import efectos as E
        g, x, y, marca = self._marca_resuelta(65)
        g.state.expirar_efectos_fin_turno()
        g.state.turno += 1
        E.aplicar(g, ["modificar_fuerza"], P0, carta=x.uid, n=1)
        self.assertEqual(g.fuerza_efectiva(x), base(g, x) + 1)

    def test_c057_desterrarlo_del_cementerio_un_aliado_gana_1_por_el_turno(self):
        g = partida(66)
        x = aliados(g, P0, 1)[0]
        marca = colocar(g, P0, 57, Zone.CEMENTERIO)
        activar(g, marca, 0, x.uid)
        self.assertIs(marca.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(x), base(g, x) + 1)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(x), base(g, x))

    def test_c057_la_activada_del_cementerio_tambien_se_duplica_con_otra_marca(self):
        g, x, y, marca = self._marca_resuelta(67)
        otra = colocar(g, P0, 57, Zone.CEMENTERIO)
        activar(g, otra, 0, x.uid)
        self.assertEqual(g.fuerza_efectiva(x), base(g, x) + 2)
        self.assertEqual(len(cp089(g)), 1)

    def test_c057_la_activada_solo_se_ofrece_desde_el_cementerio(self):
        g = partida(68)
        aliados(g, P0, 1)
        marca = colocar(g, P0, 57, Zone.MANO)
        self.assertFalse(activaciones(g, marca))


# ======================================================================
# #087 Abel
# ======================================================================
class Abel087(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        abel = colocar(g, P0, 87, Zone.LINEA_DEFENSA)
        return g, abel

    def test_c087_entrada_del_catalogo(self):
        e = self.assert_entrada(87, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        rec = e["continuas"][0]["efectos"][0]
        self.assertEqual(rec["tipo"], "recargo_accion")
        self.assertEqual(rec["verbos"], ["convertir", "barajar"])
        self.assertEqual(rec["tipos"], ["aliado"])
        self.assertEqual(rec["filtro"], {"raza": "heroe"})

    def test_c087_indestructible(self):
        g, abel = self._montar(71)
        self.assertTrue(C.keywords_con_auras(g, abel) & KW_INDESTRUCTIBLE)

    def test_c087_un_aliado_gana_fuerza_igual_a_los_heroes_que_controlas(self):
        g, abel = self._montar(72)
        aliados(g, P0, 2, raza="Héroe")
        objetivo = aliados(g, P0, 1)[0]
        antes = g.fuerza_efectiva(objetivo)
        activar(g, abel, 0, objetivo.uid)       # Abel + 2 Heroes
        self.assertEqual(g.fuerza_efectiva(objetivo), antes + 3)

    def test_c087_o_igual_a_los_aliados_que_controla_tu_oponente(self):
        g, abel = self._montar(73)
        aliados(g, P1, 4)
        objetivo = aliados(g, P0, 1)[0]
        antes = g.fuerza_efectiva(objetivo)
        activar(g, abel, 1, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), antes + 4)

    def test_c087_la_fuerza_ganada_dura_el_turno(self):
        g, abel = self._montar(74)
        aliados(g, P1, 2)
        objetivo = aliados(g, P0, 1)[0]
        antes = g.fuerza_efectiva(objetivo)
        activar(g, abel, 1, objetivo.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(objetivo), antes)

    def test_c087_una_vez_por_turno(self):
        g, abel = self._montar(75)
        aliados(g, P1, 2)
        objetivo = aliados(g, P0, 1)[0]
        activar(g, abel, 1, objetivo.uid)
        self.assertFalse(activaciones(g, abel))

    def test_c087_el_objetivo_puede_ser_el_propio_abel_o_un_rival(self):
        g, abel = self._montar(76)
        aliados(g, P1, 3)
        rival = aliados(g, P1, 1)[0]
        antes = g.fuerza_efectiva(rival)
        activar(g, abel, 1, rival.uid)
        self.assertGreater(g.fuerza_efectiva(rival), antes)

    def test_c087_convertir_o_barajar_heroes_cuesta_un_oro_adicional(self):
        g, _abel = self._montar(77)
        heroe = aliados(g, P0, 1, raza="Héroe")[0]
        no_heroe = aliados(g, P0, 1)[0]
        self.assertEqual(g.recargo_accion_max(P1, ("convertir",)), 1)
        self.assertEqual(g.recargo_accion_max(P1, ("barajar",)), 1)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "convertir", "objetos": (heroe,)}]), 1)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "barajar", "objetos": (heroe,)}]), 1)
        # Un Aliado que no es Héroe no recibe el recargo, ni otro verbo.
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "convertir", "objetos": (no_heroe,)}]), 0)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "destruir", "objetos": (heroe,)}]), 0)
        # El recargo protege las cartas de P0: no lo paga su controlador.
        self.assertEqual(g.recargo_accion_max(P0, ("convertir",)), 0)
        self.assertEqual(
            g.recargo_por_accion(
                P0, [{"verbo": "barajar", "objetos": (heroe,)}]), 0)

    def _fuente_barajar(self, g, jugador):
        d = definicion_libre(g, CardType.TOTEM)
        fuente = colocar(g, jugador, d.numero, Zone.LINEA_APOYO)
        g.habilidades[d.id] = {
            "nombre": "Fixture barajar",
            "activadas": [{
                "clave": "activada:fixture_barajar",
                "texto": "Baraja una carta.",
                "coste": {"tipo": "oro", "n": 1},
                "objetivos_declaracion": [{
                    "clave": "carta", "clase": "carta",
                    "zonas": ["linea_defensa", "linea_ataque"],
                    "de": "cualquiera", "n": 1, "minimo": 1,
                }],
                "programa": [
                    {"v": "barajar", "params": {"carta": {"ref": "carta"}}},
                ],
            }],
            "completo": False, "completo_carta": False,
        }
        g.registrar_habilidades_de(fuente)
        return fuente

    def _activar_barajar(self, g, objetivo):
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        fuente = self._fuente_barajar(g, P1)
        g.state.oro_de_prueba(P1)
        g.state.oro_de_prueba(P1)
        acc = activaciones(g, fuente, P1)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g, elegir=(objetivo.uid,))

    def test_c087_barajar_un_heroe_paga_el_oro_adicional(self):
        g, _abel = self._montar(78)
        heroe = aliados(g, P0, 1, raza="Héroe")[0]
        self._activar_barajar(g, heroe)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.ORO_PAGADO)), 2)
        self.assertIs(heroe.zona, Zone.CASTILLO)

    def test_c087_barajar_un_aliado_no_heroe_no_paga_recargo(self):
        g, _abel = self._montar(79)
        no_heroe = aliados(g, P0, 1)[0]
        self._activar_barajar(g, no_heroe)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.ORO_PAGADO)), 1)
        self.assertIs(no_heroe.zona, Zone.CASTILLO)


# ======================================================================
# #173 Altar del Juramento
# ======================================================================
class Altar173(PlantillaCartas):
    def test_c173_entrada_del_catalogo(self):
        e = self.assert_entrada(173, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertEqual(len(e["programa"][0]["modos_declaracion"]), 2)
        self.assertEqual(len(e["activadas"]), 1)

    def _etb(self, seed, modo, elegir):
        g = partida(seed)
        p, r = aliados(g, P0, 1)[0], aliados(g, P1, 1)[0]
        bp, br = g.fuerza_efectiva(p), g.fuerza_efectiva(r)
        altar = colocar(g, P0, 173, Zone.MANO)
        jugar_desde_mano(g, altar)
        responder(g, opcion=modo, elegir=[{"p": p, "r": r}[k].uid for k in elegir])
        return g, altar, p, r, bp, br

    def test_c173_etb_hasta_dos_aliados_ganan_2_permanentemente(self):
        g, altar, p, r, bp, br = self._etb(81, "ganan", "pr")
        self.assertEqual(g.fuerza_efectiva(p), bp + 2)
        self.assertEqual(g.fuerza_efectiva(r), br + 2)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(p), bp + 2)

    def test_c173_etb_hasta_dos_aliados_pierden_2_permanentemente(self):
        g, altar, p, r, bp, br = self._etb(82, "pierden", "pr")
        self.assertEqual(g.fuerza_efectiva(p), bp - 2)
        self.assertEqual(g.fuerza_efectiva(r), br - 2)

    def test_c173_etb_puede_elegir_solo_uno(self):
        g, altar, p, r, bp, br = self._etb(83, "ganan", "r")
        self.assertEqual(g.fuerza_efectiva(p), bp)
        self.assertEqual(g.fuerza_efectiva(r), br + 2)

    def test_c173_etb_sin_aliados_no_hace_nada(self):
        g = partida(84)
        altar = colocar(g, P0, 173, Zone.MANO)
        jugar_desde_mano(g, altar)
        responder(g)
        self.assertIs(altar.zona, Zone.LINEA_APOYO)
        self.assertFalse(eventos(g, "fuerza_modificada"))

    def _con_cementerio(self, seed, n=3):
        g = partida(seed)
        altar = colocar(g, P0, 173, Zone.LINEA_APOYO)
        cem = relleno(g, P0, Zone.CEMENTERIO, n)
        return g, altar, cem

    def test_c173_desterrarlo_sube_hasta_dos_cartas_al_azar_del_cementerio(self):
        g, altar, cem = self._con_cementerio(85)
        activar(g, altar, 0, opcion="2")
        self.assertIs(altar.zona, Zone.DESTIERRO)
        mano = g.state.jugadores[P0].mano
        self.assertEqual(len(mano), 2)
        self.assertTrue(set(uids(mano)) <= set(uids(cem)))
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertEqual(len(eventos(g, "subir_al_azar")), 1)

    def test_c173_el_azar_es_reproducible_con_la_misma_semilla(self):
        resultados = []
        for _ in range(2):
            g, altar, cem = self._con_cementerio(86)
            activar(g, altar, 0, opcion="2")
            resultados.append(sorted(
                cem.index(c) for c in g.state.jugadores[P0].mano))
        self.assertEqual(resultados[0], resultados[1])

    def test_c173_hasta_dos_puede_ser_cero_y_aun_asi_se_paga_el_coste(self):
        g, altar, cem = self._con_cementerio(87)
        activar(g, altar, 0, opcion="0")
        self.assertIs(altar.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 3)

    def test_c173_con_una_sola_carta_en_el_cementerio_sube_esa(self):
        g, altar, cem = self._con_cementerio(88, n=1)
        activar(g, altar, 0, opcion="2")
        self.assertEqual(uids(g.state.jugadores[P0].mano), uids(cem))

    def test_c173_el_azar_no_toca_el_cementerio_oponente(self):
        g, altar, cem = self._con_cementerio(89, n=1)
        relleno(g, P1, Zone.CEMENTERIO, 4)
        activar(g, altar, 0, opcion="2")
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 4)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)


# ======================================================================
# #222 Udjat
# ======================================================================
class Udjat222(PlantillaCartas):
    def _montar(self, seed, propios=1, rivales=1):
        g = partida(seed)
        udjat = colocar(g, P0, 222, Zone.RESERVA_ORO)
        a = aliados(g, P0, propios)
        b = aliados(g, P1, rivales)
        return g, udjat, a, b

    def test_c222_entrada_del_catalogo(self):
        e = self.assert_entrada(222, completo_carta=True)
        self.assertEqual(len(e["activadas"][0]["opciones"]), 4)
        self.assertEqual(e["programa"][0]["evento"], "fase_final")

    def test_c222_dos_aliados_ganan_1_de_fuerza_por_el_turno(self):
        g, udjat, a, b = self._montar(91)
        ba, bb = g.fuerza_efectiva(a[0]), g.fuerza_efectiva(b[0])
        activar(g, udjat, 0, a[0].uid, b[0].uid)
        self.assertEqual(g.fuerza_efectiva(a[0]), ba + 1)
        self.assertEqual(g.fuerza_efectiva(b[0]), bb + 1)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(a[0]), ba)

    def test_c222_dos_aliados_pierden_1_de_fuerza_por_el_turno(self):
        g, udjat, a, b = self._montar(92)
        ba, bb = g.fuerza_efectiva(a[0]), g.fuerza_efectiva(b[0])
        activar(g, udjat, 1, a[0].uid, b[0].uid)
        self.assertEqual(g.fuerza_efectiva(a[0]), ba - 1)
        self.assertEqual(g.fuerza_efectiva(b[0]), bb - 1)

    def test_c222_un_aliado_gana_y_otro_pierde(self):
        g, udjat, a, b = self._montar(93)
        ba, bb = g.fuerza_efectiva(a[0]), g.fuerza_efectiva(b[0])
        activar(g, udjat, 2, a[0].uid, b[0].uid)
        self.assertEqual(g.fuerza_efectiva(a[0]), ba + 1)
        self.assertEqual(g.fuerza_efectiva(b[0]), bb - 1)

    def test_c222_las_opciones_de_fuerza_exigen_dos_aliados(self):
        g, udjat, a, b = self._montar(94, propios=1, rivales=0)
        relleno(g, P0, Zone.MANO, 1)
        ofrecidas = {x.objetivo for x in activaciones(g, udjat)}
        self.assertFalse(ofrecidas & {0, 1, 2})
        self.assertIn(3, ofrecidas)

    def test_c222_barajar_una_carta_de_la_mano_para_robar_una(self):
        g, udjat, a, b = self._montar(95)
        relleno(g, P0, Zone.CASTILLO, 10)
        carta = relleno(g, P0, Zone.MANO, 1)[0]
        activar(g, udjat, 3, carta.uid)
        self.assertIs(carta.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertNotEqual(g.state.jugadores[P0].mano[0].uid, carta.uid)

    def test_c222_una_vez_por_turno(self):
        g, udjat, a, b = self._montar(96)
        activar(g, udjat, 0, a[0].uid, b[0].uid)
        self.assertFalse(activaciones(g, udjat))

    def test_c222_fase_final_destierra_una_propia_para_desterrar_hasta_dos_oponentes(self):
        g = montar_turno(97)
        colocar(g, P0, 222, Zone.RESERVA_ORO)
        propia = relleno(g, P0, Zone.CEMENTERIO, 2)
        rival = relleno(g, P1, Zone.CEMENTERIO, 3)
        a_fase_final(g)
        responder(g, opcion="2",
                  elegir=[propia[0].uid, rival[0].uid, rival[1].uid])
        self.assertIs(propia[0].zona, Zone.DESTIERRO)
        self.assertIs(propia[1].zona, Zone.CEMENTERIO)
        self.assertEqual(sum(c.zona is Zone.DESTIERRO for c in rival), 2)
        self.assertIs(rival[2].zona, Zone.CEMENTERIO)

    def test_c222_fase_final_es_opcional(self):
        g = montar_turno(98)
        colocar(g, P0, 222, Zone.RESERVA_ORO)
        propia = relleno(g, P0, Zone.CEMENTERIO, 1)
        rival = relleno(g, P1, Zone.CEMENTERIO, 2)
        a_fase_final(g)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas(()))
        responder(g)
        self.assertEqual(
            sum(c.zona is Zone.DESTIERRO for c in propia + rival), 0)

    def test_c222_fase_final_solo_en_tu_fase_final(self):
        g = montar_turno(99)
        colocar(g, P1, 222, Zone.RESERVA_ORO)
        relleno(g, P1, Zone.CEMENTERIO, 1)
        relleno(g, P0, Zone.CEMENTERIO, 2)
        a_fase_final(g)                      # Fase Final de J0, no de J1
        responder(g)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)


# ======================================================================
# #236 Dulce Canasta
# ======================================================================
class Dulce236(PlantillaCartas):
    def test_c236_entrada_del_catalogo(self):
        e = self.assert_entrada(236, completo_carta=True)
        self.assertEqual(len(e["activadas"][0]["opciones"]), 2)
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_desterrado")

    def test_c236_etb_busca_un_oro_y_lo_pone_en_la_mano(self):
        g = partida(101)
        oros = relleno(g, P0, Zone.CASTILLO, 3, CardType.ORO)
        relleno(g, P0, Zone.CASTILLO, 6)
        dc = colocar(g, P0, 236, Zone.MANO)
        poner_oro_en_reserva(g, dc)
        responder(g, elegir=[oros[0].uid])
        self.assertIs(oros[0].zona, Zone.MANO)

    def test_c236_un_aliado_gana_2_de_fuerza_permanentemente(self):
        g = partida(102)
        dc = colocar(g, P0, 236, Zone.RESERVA_ORO)
        x = aliados(g, P0, 1)[0]
        antes = g.fuerza_efectiva(x)
        activar(g, dc, 0, x.uid)
        self.assertEqual(g.fuerza_efectiva(x), antes + 2)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(x), antes + 2)

    def test_c236_un_aliado_pierde_2_de_fuerza_permanentemente(self):
        g = partida(103)
        dc = colocar(g, P0, 236, Zone.RESERVA_ORO)
        x = aliados(g, P1, 1)[0]
        antes = g.fuerza_efectiva(x)
        activar(g, dc, 1, x.uid)
        self.assertEqual(g.fuerza_efectiva(x), antes - 2)

    def test_c236_la_activada_es_una_vez_por_turno(self):
        g = partida(104)
        dc = colocar(g, P0, 236, Zone.RESERVA_ORO)
        x = aliados(g, P0, 1)[0]
        activar(g, dc, 0, x.uid)
        self.assertFalse(activaciones(g, dc))

    def _aliado_coste(self, g, jugador, coste_max=None, coste_min=None):
        from plantilla_cartas import candidatas_fixture

        for d in candidatas_fixture(CardType.ALIADO, g=g):
            c = d.coste_oro
            if (d.texto_flags == 0 and c is not None
                    and (coste_max is None or c <= coste_max)
                    and (coste_min is None or c >= coste_min)):
                inst = CardInst(
                    uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                    controller=jugador, zona=Zone.LINEA_DEFENSA,
                    texto_flags=d.texto_flags)
                g.state.jugadores[jugador].linea_defensa.append(inst)
                return inst
        raise AssertionError("sin Aliado de ese coste")

    def test_c236_en_la_reserva_los_aliados_de_coste_1_o_menos_no_se_destierran(self):
        g = partida(105)
        colocar(g, P0, 236, Zone.RESERVA_ORO)
        barato = self._aliado_coste(g, P1, coste_max=1)
        caro = self._aliado_coste(g, P1, coste_min=2)
        self.assertTrue(g.es_indesterrable(barato))
        self.assertFalse(g.es_indesterrable(caro))

    def test_c236_fuera_de_la_reserva_no_protege(self):
        g = partida(106)
        colocar(g, P0, 236, Zone.ORO_PAGADO)
        barato = self._aliado_coste(g, P1, coste_max=1)
        self.assertFalse(g.es_indesterrable(barato))

    def test_c236_protege_tambien_a_los_aliados_del_oponente_de_su_controlador(self):
        g = partida(107)
        colocar(g, P1, 236, Zone.RESERVA_ORO)
        barato = self._aliado_coste(g, P0, coste_max=1)
        self.assertTrue(g.es_indesterrable(barato))


if __name__ == "__main__":
    unittest.main()


# ======================================================================
# modificar_fuerza AFECTA a la carta (Glosario): prevenir y objetivo del
# Talisman con ref (contrato del verbo, usado por estas cartas)
# ======================================================================
class PrevenirFuerza(unittest.TestCase):
    def _escena(self, seed):
        from test_cartas_F3_prevenir import atacante, en_mesa
        from test_jugar_verbo import aliado as aliado_coste, montar, \
            quitar_oro_de_prueba

        g = montar(seed)
        quitar_oro_de_prueba(g)
        luc = en_mesa(g, P1, 8, Zone.LINEA_DEFENSA)
        a = aliado_coste(g, P1, 1, Zone.LINEA_DEFENSA)
        carta = aliado_coste(g, P1, 2, Zone.MANO)
        prog = [{"v": "modificar_fuerza", "params": {
            "carta": {"ref": "o1"}, "n": 2, "signo": "pierde"}}]
        x = atacante(g, programa=prog)
        return g, luc, a, carta, x

    def test_un_talisman_con_ref_baja_la_fuerza_del_objetivo(self):
        from test_cartas_F3_prevenir import cerrar, lanzar

        g, luc, a, carta, x = self._escena(111)
        antes = g.fuerza_efectiva(a)
        lanzar(g, x, a)
        cerrar(g)
        self.assertEqual(g.fuerza_efectiva(a), max(0, antes - 2))
        self.assertTrue(eventos(g, "fuerza_modificada"))

    def test_prevenir_cubre_un_efecto_que_cambia_la_fuerza(self):
        from test_cartas_F3_prevenir import (
            activar as activar_p, cerrar, lanzar, prevenidas)

        g, luc, a, carta, x = self._escena(112)
        antes = g.fuerza_efectiva(a)
        lanzar(g, x, a)
        acc = activar_p(g, P1, luc)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)
        self.assertEqual(g.fuerza_efectiva(a), antes)
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertFalse(eventos(g, "fuerza_modificada"))
