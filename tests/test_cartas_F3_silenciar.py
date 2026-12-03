"""F3 etapas 1 y 2 (silenciar): #212, #134, #138, #202, #191, #234, #193 y #063.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Completas:
#202, #234, #193 y, tras U1 (ECL-013 Q1: objetivo en el Paso A de activadas y
disparadas), #212 y #134. Las demas son conexiones parciales cuyas clausulas
pendientes se documentan en ``Documentacion/jugabilidad/F3_etapa_1_2.md``.

Criterios: ECL-008 (``F3_adopciones.md``), DICTAMEN_02 D13.1-D13.5 y DAR 7.1,
7.4 y 7.7.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, def_de,
    definicion_libre, eventos, jugar_desde_mano, neutralizar, partida,
    poner_oro_en_reserva, relleno,
)
from test_continuas_ampliadas import (  # noqa: E402
    KW_IMBLOQUEABLE, aliado, aliado_fuerza_cero,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.modcoste import coste_en_juego  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def activar(g, fuente, indice=None, jugador=0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
            and (indice is None or a.objetivo == indice)]


def resolver(g, *, nombre=None, cartas=None, tope=40):
    """Resuelve las elecciones pendientes: nombre para ``nombrar``, el resto
    elige las primeras candidatas (o ``cartas`` si se indican)."""
    for _ in range(tope):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.clave.startswith("nombrar:"):
            g.aplicar(Action.elegir_opcion(nombre))
        elif e.tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.name == "ORDEN":
            g.aplicar(Action.elegir_orden(
                next(c for c in e.candidatos if c not in e.eleccion_uids)))
        elif e.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            elegidas = cartas if cartas is not None else e.candidatos[:e.maximo]
            g.aplicar(Action.elegir_cartas(tuple(elegidas)))
    raise AssertionError("elecciones sin resolver")


def pasar(g, tope=40):
    """Cierra ventanas de respuesta (NO_RESPONDER) y resuelve el resto."""
    for _ in range(tope):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        elif e.tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))
    raise AssertionError("elecciones sin resolver")


def aliados_distintos(g, n=2, **kw):
    """Aliados de costes distintos. Prefiere los que NO tienen entrada; si el
    catálogo los agotó, toma conectados y los neutraliza (el fixture no prueba
    sus habilidades, y un ETB/continua viva alteraría la escena)."""
    out = []
    for permitir_conectada in (False, True):
        for d in DB.by_type(CardType.ALIADO):
            if len(out) == n:
                return out
            if d.id in {x.id for x in out}:
                continue
            if not permitir_conectada and d.id in g.habilidades:
                continue
            if d.coste_oro in [x.coste_oro for x in out]:
                continue
            if kw.get("coste") is not None and d.coste_oro != kw["coste"]:
                continue
            neutralizar(g, d)
            out.append(d)
    raise AssertionError("faltan Aliados de fixture")


# ===========================================================================
# #212 Tetramorfo
# ===========================================================================
class Tetramorfo212(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        tet = colocar(g, 0, 212, Zone.RESERVA_ORO)
        return g, tet

    def test_c212_entrada_del_catalogo(self):
        e = self.assert_entrada(212, completo_carta=True)  # completa tras U1
        self.assertEqual(len(e["activadas"]), 1)

    def test_c212_etb_roba_una_carta(self):
        g = partida(2100)
        g.primer_turno = False
        tet = colocar(g, 0, 212, Zone.MANO)
        relleno(g, 0, Zone.CASTILLO, 3)
        antes = len(g.state.jugadores[0].castillo)
        poner_oro_en_reserva(g, tet)
        self.assertIs(tet.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].castillo), antes - 1)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c212_activada_silencia_a_la_carta_y_a_todas_sus_copias_en_juego(self):
        """D13.1/D13.2: objetivo en juego, no Oro; la copia en mano la conserva."""
        g, tet = self._montar(2101)
        carta = relleno(g, 0, Zone.CEMENTERIO, 1)[0]            # coste: Desterrar
        objetivo = aliado(g, 1)
        d = DB.get(objetivo.def_id)
        copia_propia = colocar(g, 0, d.numero, Zone.LINEA_DEFENSA)
        copia_mano = colocar(g, 1, d.numero, Zone.MANO)
        ajeno = aliado(g, 1)
        oro_rival = colocar(g, 1, 190, Zone.RESERVA_ORO)
        acc = activar(g, tet)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        # U1: la carta se elige en el Paso A, antes de pagar el coste.
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        e = g.elecciones[0]
        self.assertNotIn(oro_rival.uid, e.candidatos)             # «que no sea Oro»
        self.assertNotIn(tet.uid, e.candidatos)
        self.assertIn(objetivo.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(carta.zona, Zone.DESTIERRO)                # coste pagado
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertTrue(C.silenciada(g, copia_propia))
        self.assertFalse(C.silenciada(g, copia_mano))
        self.assertFalse(C.silenciada(g, ajeno))

    def test_c212_hasta_la_fase_final_y_d13_4_recupera_al_reentrar(self):
        g, tet = self._montar(2102)
        relleno(g, 0, Zone.CEMENTERIO, 1)
        objetivo = aliado(g, 1)
        aliado(g, 0)
        g.aplicar(activar(g, tet)[0])
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertTrue(C.silenciada(g, objetivo))
        # D13.4: sale y vuelve a entrar antes de la Fase Final.
        g.state.mover(objetivo, Zone.MANO, razon="test")
        g.state.mover(objetivo, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(C.silenciada(g, objetivo))
        # y el silencio de otra carta termina en la Fase Final.
        otro = aliado(g, 1)
        g.state.silenciar(otro)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, otro))

    def test_c212_una_vez_en_tu_turno_y_necesita_cementerio(self):
        g, tet = self._montar(2103)
        aliado(g, 1)
        self.assertEqual(activar(g, tet), [], "sin carta que Desterrar no se ofrece")
        relleno(g, 0, Zone.CEMENTERIO, 2)
        self.assertTrue(activar(g, tet))
        g.aplicar(activar(g, tet)[0])
        resolver(g)
        self.assertEqual(activar(g, tet), [], "una vez por turno")
        # Solo en tu turno.
        g.state.turno += 1
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        self.assertFalse(g.puede_activar_habilidad(tet, "activada:tetramorfo_silencia")[0])

    def test_c212_u1_objetivo_en_el_paso_a_visible_en_el_paso_d_y_revalidado(self):
        """ECL-013 Q1: se elige antes del coste, el rival lo ve en el Paso D y
        el efecto lo revalida (misma regla que los Talismanes, CP-041)."""
        g, tet = self._montar(2105)
        g.modo_ventana_respuesta = "siempre"
        carta = relleno(g, 0, Zone.CEMENTERIO, 1)[0]
        objetivo = aliado(g, 1)
        otro = aliado(g, 1)
        g.aplicar(activar(g, tet)[0])
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(g, "habilidad_activada"), [])
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        # Paso D: ventana del rival con el objetivo ya público; efecto pendiente.
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertIn("objetivos_declarados",
                      [x["tipo"] for x in g.eventos_para(1)])
        self.assertFalse(C.silenciada(g, objetivo))
        # Entre A y E el objetivo sale y vuelve a entrar: copia nueva.
        g.state.mover(objetivo, Zone.MANO, razon="test")
        g.state.mover(objetivo, Zone.LINEA_DEFENSA, razon="test")
        pasar(g)
        self.assertFalse(C.silenciada(g, objetivo))
        self.assertFalse(C.silenciada(g, otro))          # sin sustitución
        self.assertEqual(len(eventos(g, "objetivo_no_vigente")), 1)
        self.assertIs(carta.zona, Zone.DESTIERRO)        # el coste no se devuelve

    def test_c212_u1_sin_carta_que_no_sea_oro_no_se_ofrece(self):
        g, tet = self._montar(2106)
        relleno(g, 0, Zone.CEMENTERIO, 1)
        colocar(g, 1, 190, Zone.RESERVA_ORO)             # solo un Oro rival
        self.assertEqual(activar(g, tet), [])

    def test_c212_silenciado_no_puede_activar(self):
        g, tet = self._montar(2104)
        relleno(g, 0, Zone.CEMENTERIO, 1)
        aliado(g, 1)
        self.assertTrue(activar(g, tet))
        g.state.silenciar(tet)
        self.assertEqual(activar(g, tet), [])


# ===========================================================================
# #202 Xanadu
# ===========================================================================
class Xanadu202(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        xan = colocar(g, 0, 202, Zone.LINEA_APOYO)
        return g, xan

    def test_c202_entrada_del_catalogo(self):
        e = self.assert_entrada(202, completo_carta=True)
        self.assertEqual(len(e["continuas"]), 1)
        self.assertEqual(len(e["activadas"]), 1)

    def test_c202_continua_aliados_de_fuerza_cero_pierden_su_habilidad(self):
        g, xan = self._montar(2020)
        cero = aliado_fuerza_cero(g, 0)
        cero_rival = aliado_fuerza_cero(g, 1)
        fuerte = aliado(g, 1, fuerza=4)
        self.assertTrue(C.silenciada(g, cero))
        self.assertTrue(C.silenciada(g, cero_rival))      # sin calificador: todos
        self.assertFalse(C.silenciada(g, fuerte))
        self.assertFalse(C.silenciada(g, xan))            # no es Aliado
        cero.fuerza_mod = 1                                # ya no es Fuerza 0
        self.assertFalse(C.silenciada(g, cero))

    def test_c202_el_silenciado_pierde_activadas_y_keywords(self):
        g, xan = self._montar(2021)
        cero = aliado_fuerza_cero(g, 0)
        g.habilidades[cero.def_id] = {"activadas": [{
            "clave": "fixture:act", "una_vez_por_turno": False,
            "programa": [{"v": "robar", "params": {"n": 1}}]}]}
        self.assertFalse(g.puede_activar_habilidad(cero, "fixture:act")[0])
        cero.fuerza_mod = 0
        self.assertTrue(g.puede_activar_habilidad(cero, "fixture:act")[0])

    def test_c202_la_continua_se_va_con_el_totem(self):
        g, xan = self._montar(2022)
        cero = aliado_fuerza_cero(g, 0)
        self.assertTrue(C.silenciada(g, cero))
        g.state.mover(xan, Zone.CEMENTERIO, razon="test")
        self.assertFalse(C.silenciada(g, cero))

    def test_c202_activada_roba_si_controlas_dos_o_mas_totem(self):
        g, xan = self._montar(2023)
        relleno(g, 0, Zone.CASTILLO, 3)
        self.assertEqual(activar(g, xan), [])              # un solo Totem
        otro_totem = definicion_libre(g, CardType.TOTEM)
        colocar(g, 0, otro_totem.numero, Zone.LINEA_APOYO)
        acc = activar(g, xan)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(activar(g, xan), [], "una vez por turno")


# ===========================================================================
# #234 Alicia en Wonderland
# ===========================================================================
class Alicia234(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        alicia = colocar(g, 0, 234, Zone.MANO)
        return g, alicia

    def test_c234_entrada_del_catalogo(self):
        e = self.assert_entrada(234, completo_carta=True)
        self.assertEqual(len([p for p in e["programa"] if p["evento"] == "etb"]), 2)

    def test_c234_etb_muestra_dos_aliados_de_distinto_coste(self):
        g, alicia = self._montar(2340)
        a, b = aliados_distintos(g, 2)
        c1 = colocar(g, 0, a.numero, Zone.CASTILLO)
        c2 = colocar(g, 0, a.numero, Zone.CASTILLO)         # mismo coste: se baraja
        c3 = colocar(g, 0, b.numero, Zone.CASTILLO)
        jugar_desde_mano(g, alicia)
        resolver(g, nombre="Tetramorfo")
        mano = g.state.jugadores[0].mano
        self.assertIn(c1, mano)
        self.assertIn(c3, mano)
        self.assertNotIn(c2, mano)

    def test_c234_etb_nombra_una_carta_que_pierde_su_habilidad_en_todas_las_zonas(self):
        g, alicia = self._montar(2341)
        a, b = aliados_distintos(g, 2)
        colocar(g, 0, a.numero, Zone.CASTILLO)
        colocar(g, 0, b.numero, Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 4)
        objetivo = aliado(g, 1)
        nombre = g.state.nombre_de(objetivo)
        en_mano = colocar(g, 1, DB.get(objetivo.def_id).numero, Zone.MANO)
        en_cem = colocar(g, 1, DB.get(objetivo.def_id).numero, Zone.CEMENTERIO)
        otro = aliado(g, 1)
        jugar_desde_mano(g, alicia)
        e = next(x for x in g.elecciones) if g.elecciones else None
        resolver(g, nombre=nombre)
        self.assertTrue(eventos(g, "nombrar"))
        for c in (objetivo, en_mano, en_cem):
            self.assertTrue(C.silenciada(g, c), g.state.nombre_de(c))
        self.assertFalse(C.silenciada(g, otro))
        # «mientras este Aliado este en juego»: al salir Alicia, vuelve.
        g.state.mover(alicia, Zone.CEMENTERIO, razon="test")
        self.assertFalse(C.silenciada(g, objetivo))
        self.assertFalse(C.silenciada(g, en_mano))

    def test_c234_alicia_silenciada_no_deja_de_silenciar_a_la_nombrada(self):
        """ECL-008 §B: efecto de ETB con duracion, no continua."""
        g, alicia = self._montar(2342)
        a, b = aliados_distintos(g, 2)
        colocar(g, 0, a.numero, Zone.CASTILLO)
        colocar(g, 0, b.numero, Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 4)
        objetivo = aliado(g, 1)
        jugar_desde_mano(g, alicia)
        resolver(g, nombre=g.state.nombre_de(objetivo))
        g.state.silenciar(alicia)
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c234_la_eleccion_ofrece_nombres_del_catalogo_y_es_publica(self):
        g, alicia = self._montar(2343)
        a, b = aliados_distintos(g, 2)
        colocar(g, 0, a.numero, Zone.CASTILLO)
        colocar(g, 0, b.numero, Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 4)
        jugar_desde_mano(g, alicia)
        for _ in range(10):
            if g.elecciones[0].clave.startswith("nombrar:"):
                break
            r = g.elecciones[0]
            g.aplicar(Action.elegir_orden(
                next(c for c in r.candidatos if c not in r.eleccion_uids))
                if r.tipo.name == "ORDEN"
                else Action.elegir_cartas(tuple(r.candidatos[:r.minimo])))
        e = g.elecciones[0]
        self.assertIn("Tetramorfo", e.opciones)
        self.assertEqual(len(e.opciones), len(set(e.opciones)))

    def test_c234_d1_un_etb_ya_capturado_termina_de_resolverse_si_alicia_pierde_la_habilidad(self):
        """ECL-008 D1: perder la habilidad impide usos futuros, no los ya capturados."""
        g, alicia = self._montar(2344)
        a, b = aliados_distintos(g, 2)
        colocar(g, 0, a.numero, Zone.CASTILLO)
        colocar(g, 0, b.numero, Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 4)
        objetivo = aliado(g, 1)
        jugar_desde_mano(g, alicia)
        self.assertEqual(g.elecciones[0].tipo.name, "ORDEN")    # ambos ETB capturados
        g.state.silenciar(alicia)                               # antes de resolver
        resolver(g, nombre=g.state.nombre_de(objetivo))
        self.assertEqual(len(g.state.jugadores[0].mano), 2, "el Mostrar resolvio")
        self.assertTrue(C.silenciada(g, objetivo), "y el nombre quedo registrado")


# ===========================================================================
# #191 Malleus Maleficarum
# ===========================================================================
class Malleus191(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        mal = colocar(g, 0, 191, Zone.MANO)
        return g, mal

    def test_c191_etb_nombra_una_carta_que_no_sea_malleus(self):
        g, mal = self._montar(1910)
        poner_oro_en_reserva(g, mal)
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("nombrar:"))
        self.assertNotIn("Malleus Maleficarum", e.opciones)
        self.assertIn("Tetramorfo", e.opciones)
        g.aplicar(Action.elegir_opcion("Tetramorfo"))
        self.assertEqual(
            [x.datos["nombre"] for x in mal.efectos_temporales], ["Tetramorfo"])

    def test_c191_continua_silencia_a_las_nombradas_solo_en_la_reserva(self):
        g, mal = self._montar(1911)
        objetivo = aliado(g, 1)
        nombre = g.state.nombre_de(objetivo)
        poner_oro_en_reserva(g, mal)
        g.aplicar(Action.elegir_opcion(nombre))
        self.assertTrue(C.silenciada(g, objetivo))
        otro = aliado(g, 1)
        self.assertFalse(C.silenciada(g, otro))
        # Pagado (Oro Pagado): la continua no actua; el nombre sigue registrado.
        g.state.mover(mal, Zone.ORO_PAGADO, razon="test")
        self.assertFalse(C.silenciada(g, objetivo))
        g.state.mover(mal, Zone.RESERVA_ORO, razon="test")
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c191_q5_solo_silencia_cartas_en_juego(self):
        g, mal = self._montar(1913)
        objetivo = aliado(g, 1)
        en_mano = colocar(g, 1, DB.get(objetivo.def_id).numero, Zone.MANO)
        poner_oro_en_reserva(g, mal)
        g.aplicar(Action.elegir_opcion(g.state.nombre_de(objetivo)))
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertFalse(C.silenciada(g, en_mano))

    def test_c191_malleus_silenciado_deja_de_silenciar(self):
        g, mal = self._montar(1912)
        objetivo = aliado(g, 1)
        poner_oro_en_reserva(g, mal)
        g.aplicar(Action.elegir_opcion(g.state.nombre_de(objetivo)))
        self.assertTrue(C.silenciada(g, objetivo))
        g.state.silenciar(mal)
        self.assertFalse(C.silenciada(g, objetivo))


# ===========================================================================
# #134 Azrael
# ===========================================================================
class Azrael134(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        az = colocar(g, 0, 134, Zone.MANO)
        return g, az

    def test_c134_etb_aliado_oponente_pierde_habilidad_y_no_sale_hasta_tu_proximo_turno(self):
        g, az = self._montar(1340)
        rival = aliado(g, 1)
        jugar_desde_mano(g, az)
        resolver(g)
        self.assertTrue(C.silenciada(g, rival))
        self.assertFalse(g.state.puede_salir_del_juego(rival))
        # No expira en la Fase Final ni en el comienzo del turno del rival.
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertTrue(C.silenciada(g, rival))
        # Al comienzo de MI proximo turno.
        g.state.turno += 2
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(C.silenciada(g, rival))
        self.assertTrue(g.state.puede_salir_del_juego(rival))

    def test_c134_u1_objetivo_en_el_paso_a_del_etb_visible_en_el_paso_d(self):
        """ECL-013 Q1: «un Aliado oponente» se elige al declarar el ETB (antes
        de su Paso D y de la búsqueda), no al resolver."""
        g, az = self._montar(1347)
        g.modo_ventana_respuesta = "siempre"
        r1 = aliado(g, 1)
        r2 = aliado(g, 1)
        relleno(g, 0, Zone.CASTILLO, 3)
        relleno(g, 1, Zone.CASTILLO, 3)
        jugar_desde_mano(g, az)
        while g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())        # ventanas de la jugada
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertEqual(set(e.candidatos), {r1.uid, r2.uid})
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)  # sin buscar aún
        g.aplicar(Action.elegir_cartas((r1.uid,)))
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")  # Paso D
        self.assertIn("objetivos_declarados",
                      [x["tipo"] for x in g.eventos_para(1)])
        self.assertFalse(C.silenciada(g, r1))
        pasar(g)
        self.assertTrue(C.silenciada(g, r1))
        self.assertFalse(g.state.puede_salir_del_juego(r1))
        self.assertFalse(C.silenciada(g, r2))
        # El resto del ETB (buscar un Aliado en cada Castillo) se resuelve.
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)

    def test_c134_u1_objetivo_no_vigente_omite_solo_esa_parte(self):
        g, az = self._montar(1348)
        g.modo_ventana_respuesta = "siempre"
        r1 = aliado(g, 1)
        aliado(g, 1)
        relleno(g, 0, Zone.CASTILLO, 3)
        relleno(g, 1, Zone.CASTILLO, 3)
        jugar_desde_mano(g, az)
        while g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        g.aplicar(Action.elegir_cartas((r1.uid,)))
        g.state.mover(r1, Zone.MANO, razon="test")
        g.state.mover(r1, Zone.LINEA_DEFENSA, razon="test")
        pasar(g)
        self.assertFalse(C.silenciada(g, r1))
        self.assertEqual(len(eventos(g, "objetivo_no_vigente")), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)  # busca igual

    def test_c134_u1_sin_aliado_oponente_el_etb_no_se_utiliza(self):
        """ECL-019 Q2 (CP-060): sin objetivo legal en el Paso A la disparada
        obligatoria no se utiliza: tampoco aplica «Busca un Aliado en cada
        Castillo»."""
        g, az = self._montar(1349)
        relleno(g, 0, Zone.CASTILLO, 3)
        relleno(g, 1, Zone.CASTILLO, 3)
        jugar_desde_mano(g, az)
        resolver(g)
        self.assertEqual(eventos(g, "objetivos_declarados"), [])
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 0)
        self.assertEqual(len(eventos(g, "disparada_no_utilizada")), 1)

    def test_c134_etb_solo_un_aliado_oponente_a_elegir(self):
        g, az = self._montar(1341)
        r1 = aliado(g, 1)
        r2 = aliado(g, 1)
        propio = aliado(g, 0)
        jugar_desde_mano(g, az)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {r1.uid, r2.uid})
        g.aplicar(Action.elegir_cartas((r2.uid,)))
        resolver(g)
        self.assertTrue(C.silenciada(g, r2))
        self.assertFalse(C.silenciada(g, r1))
        self.assertFalse(C.silenciada(g, propio))

    def test_c134_etb_busca_un_aliado_en_cada_castillo_y_lo_pone_en_el_cementerio(self):
        g, az = self._montar(1342)
        aliado(g, 1)
        mio = relleno(g, 0, Zone.CASTILLO, 3)
        suyo = relleno(g, 1, Zone.CASTILLO, 3)
        jugar_desde_mano(g, az)
        resolver(g)
        self.assertEqual(len([c for c in g.state.jugadores[0].cementerio]), 1)
        self.assertEqual(len([c for c in g.state.jugadores[1].cementerio]), 1)

    def test_c134_continua_las_cartas_oponentes_pierden_imbloqueable(self):
        g, az = self._montar(1343)
        imb = aliado(g, 1, flags=KW_IMBLOQUEABLE)
        propio = aliado(g, 0, flags=KW_IMBLOQUEABLE)
        self.assertTrue(g.es_imbloqueable(imb))
        g.state.mover(az, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(g.es_imbloqueable(imb))
        self.assertTrue(g.es_imbloqueable(propio))

    def test_c134_continua_las_cartas_oponentes_en_juego_reducen_su_coste_en_un_oro(self):
        g, az = self._montar(1344)
        rival = aliado(g, 1, coste=3)
        propio = aliado(g, 0, coste=3)
        mano_rival = colocar(g, 1, DB.get(rival.def_id).numero, Zone.MANO)
        self.assertEqual(coste_en_juego(g, rival), 3)
        g.state.mover(az, Zone.LINEA_DEFENSA, razon="test")
        self.assertEqual(coste_en_juego(g, rival), 2)
        self.assertEqual(coste_en_juego(g, propio), 3)
        self.assertEqual(coste_en_juego(g, mano_rival), 3)         # solo en juego
        g.state.silenciar(az)                                       # D1: la continua cesa
        self.assertEqual(coste_en_juego(g, rival), 3)

    def test_c134_azrael_silenciado_pierde_sus_continuas_pero_no_el_etb_resuelto(self):
        """ECL-008 D1: el silencio ya impuesto sigue; la continua cesa."""
        g, az = self._montar(1345)
        rival = aliado(g, 1)
        imb = aliado(g, 1, flags=KW_IMBLOQUEABLE)
        jugar_desde_mano(g, az)
        resolver(g, cartas=(rival.uid,))
        self.assertFalse(g.es_imbloqueable(imb))
        g.state.silenciar(az)
        self.assertTrue(C.silenciada(g, rival))
        self.assertTrue(g.es_imbloqueable(imb))

    def test_c134_el_aliado_silenciado_no_puede_salir_del_juego_hasta_tu_proximo_turno(self):
        g, az = self._montar(1346)
        rival = aliado(g, 1)
        jugar_desde_mano(g, az)
        resolver(g)
        self.assertEqual(g.destruir_varias([rival], razon="destruida"), [])
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        g.state.turno += 2                     # llega mi proximo turno
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(g.destruir_varias([rival], razon="destruida"),
                         [rival.uid])


# ===========================================================================
# #138 Intervencion Divina (solo el modo «pierde su habilidad», fixture)
# ===========================================================================
class IntervencionDivina138(PlantillaCartas):
    """El catalogo solo conecta su destino final: la carta no es jugable. El
    modo «pierde su habilidad» se prueba con una ``resolucion_talisman``
    inyectada (como ``test_talismanes_objetivos``) sobre la definicion real."""

    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        t = colocar(g, 0, 138, Zone.MANO)
        g.habilidades[t.def_id] = {
            **g.habilidades.get(t.def_id, {}),
            "resolucion_talisman": {
                "objetivos_declaracion": [{
                    "clave": "o1", "clase": "carta", "zonas": ["en_juego"],
                    "de": "cualquiera", "filtro": "coste_2_o_menos",
                    "n": 1, "minimo": 1}],
                "programa": [{"v": "perder_habilidad",
                              "params": {"carta": {"ref": "o1"}}}],
            },
        }
        return g, t

    def test_c138_catalogo_es_jugable(self):
        g = partida(1380)
        t = colocar(g, 0, 138, Zone.MANO)
        for _ in range(DB.get(t.def_id).coste_oro or 0):
            g.state.oro_de_prueba(0)
        self.assertTrue(any(a.tipo.name == "JUGAR_CARTA" and a.uid == t.uid
                            for a in g.acciones_legales(0)))

    def test_c138_modo_una_carta_de_coste_2_o_menos_pierde_su_habilidad_por_el_turno(self):
        g, t = self._montar(1381)
        barata = aliado(g, 1, coste=2)
        otra = aliado(g, 0, coste=1)
        cara = aliado(g, 1, coste=4)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {barata.uid, otra.uid})
        self.assertIn(barata.uid, e.candidatos)
        self.assertNotIn(cara.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((barata.uid,)))
        resolver(g)
        self.assertTrue(C.silenciada(g, barata))
        self.assertFalse(C.silenciada(g, cara))
        g.state.expirar_efectos_fin_turno()                    # «por el turno»
        self.assertFalse(C.silenciada(g, barata))


# ===========================================================================
# #193 Expulsar del Eden
# ===========================================================================
class Expulsar193(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        t = colocar(g, 0, 193, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        return g, t

    def test_c193_entrada_del_catalogo(self):
        e = self.assert_entrada(193, completo_carta=True)
        self.assertEqual(
            [p["v"] for p in e["resolucion_talisman"]["programa"]],
            ["barajar", "entrada_sin_habilidad"])

    def test_c193_baraja_una_carta_oponente_de_coste_2_o_menos(self):
        g, t = self._montar(1930)
        barata = aliado(g, 1, coste=2)
        barata2 = aliado(g, 1, coste=1)
        cara = aliado(g, 1, coste=4)
        propia = aliado(g, 0, coste=1)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {barata.uid, barata2.uid})
        g.aplicar(Action.elegir_cartas((barata.uid,)))
        self.assertIs(barata.zona, Zone.CASTILLO)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)

    def test_c193_el_proximo_aliado_o_totem_oponente_entra_sin_habilidad(self):
        g, t = self._montar(1931)
        barata = aliado(g, 1, coste=2)
        aliado(g, 1, coste=1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas((barata.uid,)))
        self.assertEqual(len(g.state.entradas_sin_habilidad), 1)
        relleno(g, 1, Zone.CASTILLO, 3)
        lilith1 = colocar(g, 1, 91, Zone.MANO)
        # #091 tiene un límite real de una copia por turno: el segundo Aliado
        # de la prueba es #156 Yomiel, que también tiene ETB de robo y no
        # impone límite.
        segundo = colocar(g, 1, 156, Zone.MANO)
        propia = colocar(g, 0, 91, Zone.MANO)
        mano_antes = len(g.state.jugadores[1].mano)
        jugar_desde_mano(g, lilith1)
        self.assertTrue(C.silenciada(g, lilith1))
        self.assertEqual(len(g.state.jugadores[1].mano), mano_antes - 1,
                         "el ETB (robar) de la carta sin habilidad no se captura")
        self.assertEqual(g.state.entradas_sin_habilidad, [])
        jugar_desde_mano(g, segundo)
        self.assertFalse(C.silenciada(g, segundo))            # solo «el proximo»
        self.assertTrue(eventos(g, "entra_sin_habilidad"))

    def test_c193_dura_hasta_el_comienzo_de_su_proximo_turno(self):
        g, t = self._montar(1932)
        barata = aliado(g, 1, coste=2)
        aliado(g, 1, coste=1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas((barata.uid,)))
        relleno(g, 1, Zone.CASTILLO, 2)
        nuevo = colocar(g, 1, 91, Zone.MANO)
        jugar_desde_mano(g, nuevo)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertTrue(C.silenciada(g, nuevo))
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertFalse(C.silenciada(g, nuevo))


# ===========================================================================
# #063 Trompeta del Apocalipsis (solo «el portador pierde su habilidad»)
# ===========================================================================
class Trompeta063(PlantillaCartas):
    def _montar(self, seed=630):
        from myl.engine.keywords import KW_EXHUMAR

        g = partida(seed)
        arma = colocar(g, 0, 63, Zone.LINEA_APOYO)
        portador = aliado(g, 0, flags=0)
        self.assertTrue(g.db.get(arma.def_id).texto_flags & KW_EXHUMAR)
        portador.armas.append(arma.uid)
        g.registrar_habilidades_de(arma)
        relleno(g, 0, Zone.CASTILLO, 8)
        relleno(g, 1, Zone.CASTILLO, 8)
        return g, arma, portador

    def test_c063_continua_el_portador_pierde_su_habilidad(self):
        g = partida(630)
        arma = colocar(g, 0, 63, Zone.LINEA_APOYO)
        portador = aliado(g, 0, flags=0)
        otro = aliado(g, 0)
        self.assertFalse(C.silenciada(g, portador))
        portador.armas.append(arma.uid)
        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, otro))
        portador.armas.clear()
        self.assertFalse(C.silenciada(g, portador))

    def test_c063_continua_el_portador_pierde_su_fuerza(self):
        g = partida(631)
        arma = colocar(g, 0, 63, Zone.LINEA_APOYO)
        portador = aliado(g, 0, flags=0, fuerza=4)
        base = g.db.get(portador.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(portador), base)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 0)
        # La pérdida es continua: desaparece al retirar el Arma.
        portador.armas.clear()
        self.assertEqual(g.fuerza_efectiva(portador), base)

    def test_c063_exhumar_impresa(self):
        from myl.engine.keywords import KW_EXHUMAR

        g = partida(632)
        arma = colocar(g, 0, 63, Zone.LINEA_APOYO)
        self.assertTrue(g.db.get(arma.def_id).texto_flags & KW_EXHUMAR)

    def test_c063_entrada_del_catalogo(self):
        e = self.assert_entrada(63, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "fase_final")
        self.assertEqual(e["programa"][0]["turno"], "oponente")
        self.assertEqual(e["continuas"][0]["efectos"][1]["tipo"],
                         "fuerza_fijar")

    def test_c063_fase_final_del_oponente_pone_aliado_y_tu_botas(self):
        g, _arma, _portador = self._montar(633)
        cem = aliado(g, 1)
        g.state.mover(cem, Zone.CEMENTERIO, razon="prueba")
        otro_cem = aliado(g, 1)
        g.state.mover(otro_cem, Zone.CEMENTERIO, razon="prueba")
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.turno = 2
        castillo0 = len(g.state.jugadores[0].castillo)
        castillo1 = len(g.state.jugadores[1].castillo)
        g._disparar_ventana("fase_final")
        e = g.elecciones[0]
        self.assertEqual(e.jugador, 1)          # el oponente elige
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas((cem.uid,)))
        resolver(g)
        self.assertIs(cem.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(cem.controller, 1)
        self.assertEqual(g.fuerza_efectiva(cem), 2)
        self.assertTrue(C.silenciada(g, cem))
        self.assertEqual(len(g.state.jugadores[0].castillo), castillo0 - 1)
        self.assertEqual(len(g.state.jugadores[1].castillo), castillo1)
        self.assertIs(otro_cem.zona, Zone.CEMENTERIO)

    def test_c063_fase_final_sin_poner_carta_no_bota(self):
        g, _arma, _portador = self._montar(634)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.turno = 2
        castillo0 = len(g.state.jugadores[0].castillo)
        g._disparar_ventana("fase_final")
        # Sin cartas en ningún Cementerio, «hasta una» se resuelve con cero y
        # no hay Aliado sin habilidad que Botar.
        resolver(g)
        self.assertEqual(len(g.state.jugadores[0].castillo), castillo0)

    def test_c063_no_dispara_en_la_fase_final_del_controlador(self):
        g, _arma, _portador = self._montar(635)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.turno = 1
        g._disparar_ventana("fase_final")
        self.assertFalse(g.elecciones)


if __name__ == "__main__":
    unittest.main()


