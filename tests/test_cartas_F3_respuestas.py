"""F3 etapa 8C-1: Talismanes de respuesta con modos y vía gratuita condicionada
(``datos/programas/F3_respuestas_modos.json`` y ``datos/costes_alternativos.json``).

Un test por cláusula (``test_cNNN_*``, ver ``plantilla_cartas.py``). Catálogo
real; el efecto del oponente que se previene o anula es un fixture inyectado
en ``game.habilidades`` (#193 Expulsar del Edén y otros Talismanes).

* #041 Visión de Enoc: PARCIAL (falta «Cuando Botes esta carta por daño…»,
  D.TRIGMOV, oleada 3). Modos anular / prevenir elegidos en el Paso A (CP-081).
* #280 Transformación: completa (dos modos; el segundo, CP-083).
* #023 / #059 Fuego Purificador: completas (vía gratuita condicionada, CP-082).
* Registro: ``Documentacion/jugabilidad/F3_etapa_8C1.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, TP, Zone, colocar, def_de,
    entrada_de, eventos, neutralizar,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, montar, quitar_oro_de_prueba,
)
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    atacante, cerrar, cp, en_mesa, oro_real, prevenidas,
)

P0, P1 = 0, 1


def efecto(g, dueno, programa, ranuras=None, *, coste=3, numero=None):
    """Talismán del oponente con ``programa`` (fixture sobre una definición
    real de ese coste)."""
    if numero is None:
        candidatas = [d for d in DB.by_type(CardType.TALISMAN)
                      if d.coste_oro == coste and d.texto_flags == 0]
        d = next((x for x in candidatas if x.id not in g.habilidades), None)
        if d is None:
            # El pool «Talisman de coste N sin entrada» se agota al conectar el
            # catalogo: se acepta uno conectado y se neutraliza en esta partida.
            d = candidatas[0]
            neutralizar(g, d)
    else:
        d = def_de(numero)
    x = colocar(g, dueno, d.numero, Zone.MANO)
    g.habilidades[x.def_id] = {"resolucion_talisman": {
        "objetivos_declaracion": ranuras or [], "programa": programa}}
    oro_real(g, dueno, coste)
    return x


def elegir_si_hay(g, *cartas):
    if cartas and g.elecciones and g.elecciones[0].tipo.value == "cartas":
        g.aplicar(Action.elegir_cartas(tuple(c.uid for c in cartas)))


def lanzar(g, x, *objetivos):
    g.aplicar(Action.jugar(x.uid))
    for o in objetivos:
        elegir_si_hay(g, o)


def ofrecidas(g, carta, jugador=P1):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == carta.uid]


def modo(g):
    ev = eventos(g, "talisman_modo_elegido")
    return ev[-1].datos["modo"] if ev else None


def resolver(g, *objetivos):
    """Cierra el Paso A pendiente (objetivos de la respuesta) y el Paso D."""
    for o in objetivos:
        elegir_si_hay(g, o)
    cerrar(g)


def anulador(g, dueno, numero=199):
    """Fixture: respuesta que anula la jugada en curso (sobre una definición
    real distinta de las demás)."""
    a = colocar(g, dueno, numero, Zone.MANO)
    g.habilidades[a.def_id] = {"resolucion_talisman": {
        "respuesta": {"categoria": "anular"},
        "objetivos_declaracion": [{
            "clave": "j", "clase": "jugada_en_curso", "de": "cualquiera"}],
        "programa": [{"v": "anular", "params": {"carta": {"ref": "j"}}}]}}
    oro_real(g, dueno, int(def_de(numero).coste_oro or 0))
    return a


def pasos_botar_rival(n=2):
    return [{"v": "botar", "params": {"n": n, "a": "rival"}}]


# ======================================================================
# #041 Visión de Enoc
# ======================================================================
class Enoc041(PlantillaCartas):
    def _montar(self, seed, programa=None, ranuras=None, *, coste=None,
                aliado_propio=True):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        enoc = en_mesa(g, P1, 41, Zone.MANO)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA) if aliado_propio else None
        oro_real(g, P1)
        if coste is None:
            x = atacante(g, programa=programa, ranuras=ranuras)
        else:
            x = efecto(g, P0, programa or [O.paso("destruir")],
                       ranuras if ranuras is not None
                       else [O.ranura(filtro="aliado")], coste=coste)
        return g, enoc, a, x

    def test_c041_entrada_del_catalogo(self):
        e = self.assert_entrada(41, completo_carta=True)   # D.TRIGMOV
        r = e["resolucion_talisman"]
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["anular", "prevenir"])
        self.assertEqual(r["destino_final"], "barajar_castillo")
        self.assertEqual(r["modos_declaracion"][0]["respuesta"],
                         {"categoria": "anular"})
        self.assertEqual(r["modos_declaracion"][1]["respuesta"],
                         {"categoria": "prevenir"})

    def test_c041_unica_es_palabra_clave_impresa(self):
        from myl.engine.keywords import KW_UNICA
        self.assertTrue(def_de(41).texto_flags & KW_UNICA)

    def test_c041_modo_anular_un_talisman_de_coste_2_o_menos(self):
        g, enoc, a, x = self._montar(1)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        g.aplicar(Action.elegir_opcion("anular"))
        resolver(g, x)
        self.assertEqual(modo(g), "anular")
        self.assertIs(x.zona, Zone.CEMENTERIO)             # anulado
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)          # no se destruyó

    def test_c041_anular_exige_coste_2_o_menos(self):
        # coste 3: no se anula; sí se previene (un solo modo aplicable)
        g, enoc, a, x = self._montar(2, coste=3)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        resolver(g, a)
        self.assertEqual(modo(g), "prevenir")
        self.assertEqual(eventos(g, "jugada_anulada"), [])

    def test_c041_anular_no_vale_contra_un_talisman_que_no_puede_ser_anulado(self):
        g, enoc, a, x = self._montar(3)
        g.habilidades[x.def_id]["resolucion_talisman"]["inmunidades"] = [
            "anular"]
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        resolver(g, a)
        self.assertEqual(modo(g), "prevenir")
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_c041_anular_solo_contra_talismanes(self):
        """Contra la jugada de un Aliado solo se ofrecería el modo anular y
        un Aliado no es Talismán: la carta no se ofrece."""
        g, enoc, a, x = self._montar(4, programa=[{"v": "robar",
                                                   "params": {"n": 1}}],
                                     ranuras=[])
        g.aplicar(Action.jugar(x.uid))
        # sí se ofrece (anular el Talismán x de coste 1)...
        self.assertEqual(len(ofrecidas(g, enoc)), 1)
        # ...pero no contra uno de coste 3 que no afecta a ningún Aliado
        g2, enoc2, a2, x2 = self._montar(
            5, programa=[{"v": "robar", "params": {"n": 1}}], ranuras=[],
            coste=3)
        g2.aplicar(Action.jugar(x2.uid))
        self.assertEqual(ofrecidas(g2, enoc2), [])

    def test_c041_modo_prevenir_que_un_aliado_sea_afectado_por_un_efecto_oponente(self):
        g, enoc, a, x = self._montar(6, coste=3)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        resolver(g, a)
        self.assertEqual(modo(g), "prevenir")
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertEqual(len(cp(g, "CP-078")), 1)
        self.assertEqual(eventos(g, "jugada_anulada"), [])

    def test_c041_prevenir_protege_a_un_aliado_de_cualquier_controlador(self):
        """Un Aliado del propio oponente que su efecto va a afectar también
        es prevenible («un Aliado», sin controlador)."""
        g, enoc, a, x = self._montar(
            7, coste=3, aliado_propio=False,
            ranuras=[O.ranura(filtro="aliado", de="propio")])
        suyo = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        lanzar(g, x, suyo)
        self.assertEqual(len(ofrecidas(g, enoc)), 1)
        g.aplicar(Action.jugar(enoc.uid))
        resolver(g, suyo)
        self.assertEqual(prevenidas(g), [suyo.uid])
        self.assertIs(suyo.zona, Zone.LINEA_DEFENSA)

    def test_c041_prevenir_solo_protege_a_aliados(self):
        g, enoc, a, x = self._montar(
            8, coste=3, aliado_propio=False,
            ranuras=[O.ranura(filtro="oro", zonas=["reserva_oro"])])
        oro = oro_real(g, P1)[0]
        lanzar(g, x, oro)
        self.assertEqual(ofrecidas(g, enoc), [])

    def test_c041_prevenir_no_se_ofrece_contra_un_efecto_propio(self):
        g = montar(9)
        quitar_oro_de_prueba(g)
        enoc = en_mesa(g, P1, 41, Zone.MANO)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        oro_real(g, P1, 3)
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        x = efecto(g, P1, [O.paso("destruir")],
                   [O.ranura(filtro="aliado", de="propio")], coste=3)
        lanzar(g, x, a)
        self.assertEqual(ofrecidas(g, enoc), [])

    def test_c041_los_dos_modos_se_eligen_en_el_paso_a_antes_de_pagar(self):
        g, enoc, a, x = self._montar(10)
        lanzar(g, x, a)
        antes = g.state.jugadores[P1].n_oro_total("")
        g.aplicar(Action.jugar(enoc.uid))
        pend = g.elecciones[0]
        self.assertEqual(pend.tipo.value, "opcion")
        self.assertEqual(pend.jugador, P1)
        self.assertEqual(sorted(pend.opciones), ["anular", "prevenir"])
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes)
        self.assertEqual(len(cp(g, "CP-081")), 0)
        g.aplicar(Action.elegir_opcion("prevenir"))
        resolver(g, a)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes - 1)
        self.assertEqual(len(cp(g, "CP-081")), 1)

    def test_c041_cuando_se_resuelva_barajalo_en_tu_castillo_con_el_modo_anular(self):
        g, enoc, a, x = self._montar(11)
        castillo = len(g.state.jugadores[P1].castillo)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        g.aplicar(Action.elegir_opcion("anular"))
        resolver(g, x)
        self.assertIs(enoc.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo + 1)
        self.assertTrue([e for e in eventos(g, "barajar_castillo")
                         if e.jugador == P1
                         and e.datos["razon"] == "talisman_resuelto"])

    def test_c041_cuando_se_resuelva_barajalo_en_tu_castillo_con_el_modo_prevenir(self):
        g, enoc, a, x = self._montar(12)
        castillo = len(g.state.jugadores[P1].castillo)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        g.aplicar(Action.elegir_opcion("prevenir"))
        resolver(g, a)
        self.assertIs(enoc.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo + 1)
        self.assertNotIn(enoc, g.state.jugadores[P1].cementerio)

    def test_c041_anulada_no_se_resuelve_y_va_al_cementerio(self):
        """ECL-005 Q8.3: «Cuando se resuelva, Barájalo» no se aplica si la
        carta es Anulada."""
        g, enoc, a, x = self._montar(13)
        anul = anulador(g, P0, 199)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(enoc.uid))
        g.aplicar(Action.elegir_opcion("prevenir"))
        elegir_si_hay(g, a)
        barajados = len(eventos(g, "barajar_castillo"))
        g.aplicar(Action.jugar(anul.uid))
        resolver(g, enoc)
        self.assertIs(enoc.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "barajar_castillo")), barajados)
        self.assertIs(a.zona, Zone.CEMENTERIO)        # x sí se resolvió

    def test_c041_solo_se_juega_como_respuesta(self):
        g, enoc, a, x = self._montar(14)
        self.assertEqual(ofrecidas(g, enoc), [])            # Vigilia libre
        self.assertTrue(g.state.tp is TP.VIGILIA_LIBRE)

    def test_c041_paga_su_coste_de_un_oro(self):
        g, enoc, a, x = self._montar(15, coste=3)
        lanzar(g, x, a)
        antes = g.state.jugadores[P1].n_oro_total("")
        g.aplicar(Action.jugar(enoc.uid))
        resolver(g, a)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes - 1)
        self.assertEqual(eventos(g, "jugada_sin_coste"), [])

    def test_c041_cuando_botes_esta_carta_por_dano_esta_conectada(self):
        """D.TRIGMOV conecto la disparada `movida` por Botar (tests/
        test_cartas_oleada3_trigmov.py)."""
        e = entrada_de(41)
        self.assertIs(e["completo_carta"], True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["movida"])

    def test_c041_consulta_pura(self):
        g, enoc, a, x = self._montar(16)
        lanzar(g, x, a)
        n = len(g.state.log.events)
        rng = g.rng.getstate()
        g.acciones_legales(P1)
        g.respuestas_legales(P1, g.en_curso[-1])
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(g.rng.getstate(), rng)


# ======================================================================
# #280 Transformación
# ======================================================================
class Transformacion280(PlantillaCartas):
    def _montar(self, seed, programa=None, ranuras=None, *, aliado_propio=True):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        tr = en_mesa(g, P1, 280, Zone.MANO)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA) if aliado_propio else None
        oro_real(g, P1)
        x = atacante(g, programa=programa, ranuras=ranuras)
        return g, tr, a, x

    def test_c280_entrada_del_catalogo(self):
        e = self.assert_entrada(280, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["carta", "jugador"])
        self.assertEqual(r["destino_final"], "destierro")
        self.assertEqual(r["destino_si_anulado"], "destierro")

    def test_c280_solo_en_respuesta_a_un_marco_del_oponente(self):
        g, tr, a, x = self._montar(1)
        self.assertEqual(ofrecidas(g, tr), [])             # Vigilia libre
        # un efecto propio no es un marco del oponente
        g2 = montar(2)
        quitar_oro_de_prueba(g2)
        tr2 = en_mesa(g2, P1, 280, Zone.MANO)
        a2 = aliado(g2, P1, 1, Zone.LINEA_DEFENSA)
        oro_real(g2, P1, 3)
        g2.state.turno_de = g2.state.activo = P1
        g2.state.activo, g2.state.inactivo = P1, P0
        x2 = efecto(g2, P1, [O.paso("destruir")],
                    [O.ranura(filtro="aliado", de="propio")], coste=3)
        lanzar(g2, x2, a2)
        self.assertEqual(ofrecidas(g2, tr2), [])

    def test_c280_modo_1_previene_que_una_carta_que_controles_sea_afectada_y_roba(self):
        g, tr, a, x = self._montar(3)
        castillo = len(g.state.jugadores[P1].castillo)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(tr.uid))
        resolver(g, a)
        self.assertEqual(modo(g), "carta")
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo - 1)
        self.assertEqual(len(eventos(g, "robar")), 1)

    def test_c280_modo_1_exige_que_el_marco_afecte_a_una_carta_que_controlas(self):
        # el efecto destruye una carta del propio oponente
        g, tr, a, x = self._montar(
            4, ranuras=[O.ranura(filtro="aliado", de="propio")])
        suyo = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        lanzar(g, x, suyo)
        self.assertEqual(ofrecidas(g, tr), [])

    def test_c280_modo_1_previene_cartas_que_no_son_aliados(self):
        g, tr, a, x = self._montar(
            5, programa=[O.paso("desterrar")],
            ranuras=[O.ranura(filtro="oro", zonas=["reserva_oro"])],
            aliado_propio=False)
        oro = oro_real(g, P1)[0]
        lanzar(g, x, oro)
        g.aplicar(Action.jugar(tr.uid))
        resolver(g, oro)
        self.assertEqual(prevenidas(g), [oro.uid])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c280_modo_1_roba_aunque_la_prevencion_no_llegue_a_actuar(self):
        g, tr, a, x = self._montar(6)
        lanzar(g, x, a)
        marco_x = g.en_curso[0]
        original = g._resolver_talisman_jugado
        hecho = []

        def envoltura(jugador, uid, *args, **kwargs):
            if uid == tr.uid and not hecho:
                hecho.append(1)
                marco_x.inmunidades_fijadas = frozenset({"prevenir"})
            return original(jugador, uid, *args, **kwargs)

        g._resolver_talisman_jugado = envoltura
        castillo = len(g.state.jugadores[P1].castillo)
        g.aplicar(Action.jugar(tr.uid))
        resolver(g, a)
        self.assertEqual(len(eventos(g, "prevencion_sin_efecto")), 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo - 1)
        self.assertIs(tr.zona, Zone.DESTIERRO)

    def test_c280_modo_2_previene_un_efecto_que_fuera_a_afectarte_y_busca_un_aliado(self):
        g, tr, a, x = self._montar(
            7, programa=pasos_botar_rival(2), ranuras=[], aliado_propio=False)
        castillo = len(g.state.jugadores[P1].castillo)
        mano = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(tr.uid))
        self.assertEqual(modo(g), "jugador")
        # «busca un Aliado en tu Castillo»: elección privada del Aliado
        pend = g.elecciones[0]
        self.assertEqual(pend.jugador, P1)
        elegido = pend.candidatos[0]
        g.aplicar(Action.elegir_cartas((elegido,)))
        cerrar(g)
        self.assertEqual(len(eventos(g, "accion_prevenida")), 1)
        self.assertEqual(len(cp(g, "CP-083")), 1)
        # no botó 2 (prevenido); buscó 1 Aliado a la mano; Transformación sale
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo - 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano)   # +1 -Tr
        self.assertTrue(any(c.uid == elegido
                            for c in g.state.jugadores[P1].mano))

    def test_c280_modo_2_exige_que_el_marco_vaya_a_afectarte_a_ti(self):
        g, tr, a, x = self._montar(
            8, programa=[{"v": "robar", "params": {"n": 1}}], ranuras=[],
            aliado_propio=False)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(ofrecidas(g, tr), [])

    def test_c280_modo_2_alcance_minimo_el_resto_del_efecto_se_resuelve(self):
        g, tr, a, x = self._montar(
            9, programa=[*pasos_botar_rival(2),
                         {"v": "robar", "params": {"n": 1}}],
            ranuras=[], aliado_propio=False)
        c0 = len(g.state.jugadores[P0].castillo)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(tr.uid))
        g.aplicar(Action.elegir_cartas((g.elecciones[0].candidatos[0],)))
        cerrar(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), c0 - 1)  # robó
        self.assertEqual(eventos(g, "jugada_anulada"), [])

    def test_c280_modo_2_busca_aunque_la_prevencion_no_llegue_a_actuar(self):
        g, tr, a, x = self._montar(
            10, programa=pasos_botar_rival(2), ranuras=[],
            aliado_propio=False)
        g.aplicar(Action.jugar(x.uid))
        marco_x = g.en_curso[0]
        original = g._resolver_talisman_jugado
        hecho = []

        def envoltura(jugador, uid, *args, **kwargs):
            if uid == tr.uid and not hecho:
                hecho.append(1)
                marco_x.inmunidades_fijadas = frozenset({"prevenir"})
            return original(jugador, uid, *args, **kwargs)

        g._resolver_talisman_jugado = envoltura
        mano = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(tr.uid))
        g.aplicar(Action.elegir_cartas((g.elecciones[0].candidatos[0],)))
        cerrar(g)
        self.assertEqual(len(eventos(g, "prevencion_sin_efecto")), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano)      # +1 -Tr

    def test_c280_ambos_modos_aplicables_se_eligen_en_el_paso_a(self):
        g, tr, a, x = self._montar(
            11, programa=[O.paso("destruir"), *pasos_botar_rival(1)])
        lanzar(g, x, a)
        antes = g.state.jugadores[P1].n_oro_total("")
        g.aplicar(Action.jugar(tr.uid))
        pend = g.elecciones[0]
        self.assertEqual(sorted(pend.opciones), ["carta", "jugador"])
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes)
        g.aplicar(Action.elegir_opcion("carta"))
        resolver(g, a)
        self.assertEqual(modo(g), "carta")
        self.assertEqual(len(cp(g, "CP-081")), 1)

    def test_c280_y_destierralo_es_el_destino_final(self):
        g, tr, a, x = self._montar(12)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(tr.uid))
        resolver(g, a)
        self.assertIs(tr.zona, Zone.DESTIERRO)
        self.assertNotIn(tr, g.state.jugadores[P1].cementerio)

    def test_c280_anulada_tambien_va_al_destierro(self):
        """«y Destiérralo» es una condición de juego (ECL-005 Q8.2)."""
        g, tr, a, x = self._montar(13)
        anul = anulador(g, P0, 199)
        lanzar(g, x, a)
        g.aplicar(Action.jugar(tr.uid))
        elegir_si_hay(g, a)
        g.aplicar(Action.jugar(anul.uid))
        resolver(g, tr)
        self.assertIs(tr.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)

    def test_c280_responde_a_una_habilidad_del_oponente(self):
        """«Utilice una habilidad»: la disparada ETB de un Aliado del
        oponente que destruye un Aliado tuyo (marco de habilidad)."""
        from tests.test_paso_d_disparadas import (
            aliado_etb, declaracion_etb, jugar_aliado, marco_de_habilidad,
        )
        from tests.test_buscar_jugar_talismanes import poner
        g = montar(14)
        quitar_oro_de_prueba(g)
        tr = en_mesa(g, P1, 280, Zone.MANO)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        oro_real(g, P1)
        decl = declaracion_etb([O.paso("destruir")], "fix:etb")
        decl["objetivos_declaracion"] = [O.ranura(filtro="aliado")]
        fuente = aliado_etb(g, P0, decl)
        jugar_aliado(g, fuente)
        elegir_si_hay(g, a)
        self.assertEqual(marco_de_habilidad(g).tipo, "disparada")
        self.assertEqual(len(ofrecidas(g, tr)), 1)
        g.aplicar(Action.jugar(tr.uid))
        resolver(g, a)
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(tr.zona, Zone.DESTIERRO)

    def test_c280_consulta_pura(self):
        g, tr, a, x = self._montar(15)
        lanzar(g, x, a)
        n = len(g.state.log.events)
        rng = g.rng.getstate()
        g.acciones_legales(P1)
        g.respuestas_legales(P1, g.en_curso[-1])
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(g.rng.getstate(), rng)


# ======================================================================
# #023 / #059 Fuego Purificador
# ======================================================================
class Fuego023(PlantillaCartas):
    NUMEROS = (23, 59)

    def _montar(self, seed, numero=23, *, oros=1, objetivo="oro",
                con_aliado=True):
        """P0 juega un efecto «Destierra» sobre ``objetivo`` ('oro' de P1,
        'aliado' de P1, 'oro_rival' propio de P0 o 'ambos')."""
        g = montar(seed)
        quitar_oro_de_prueba(g)
        fuego = en_mesa(g, P1, numero, Zone.MANO)
        mi_oro = oro_real(g, P1, oros)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA) if con_aliado else None
        ranuras = {
            "oro": [O.ranura(filtro="oro", zonas=["reserva_oro"])],
            "aliado": [O.ranura(filtro="aliado")],
            "oro_rival": [O.ranura(filtro="oro", zonas=["reserva_oro"],
                                   de="propio")],
            "ambos": [O.ranura("o1", filtro="aliado"),
                      O.ranura("o2", filtro="oro", zonas=["reserva_oro"])],
        }[objetivo]
        programa = [O.paso("desterrar")]
        if objetivo == "ambos":
            programa = [O.paso("desterrar", "o1"), O.paso("desterrar", "o2")]
        x = atacante(g, programa=programa, ranuras=ranuras)
        return g, fuego, mi_oro, a, x

    def _gratis(self, g, fuego):
        return [a for a in ofrecidas(g, fuego) if a.sin_coste]

    def _pagando(self, g, fuego):
        return [a for a in ofrecidas(g, fuego) if not a.sin_coste]

    def test_c023_entrada_del_catalogo(self):
        from myl.engine.datos import costes_alternativos as CA
        for n in self.NUMEROS:
            e = self.assert_entrada(n, completo_carta=True)
            r = e["resolucion_talisman"]
            self.assertEqual(r["respuesta"], {"categoria": "prevenir"})
            self.assertEqual(r["objetivos_declaracion"][0]["de"], "propio")
            d = def_de(n)
            self.assertEqual(CA.condicion_ventana_de(d),
                             ("oro_propio_afectado",))
            self.assertEqual(CA.destino_via_gratuita_de(d), "destierro")
            self.assertEqual(CA.alternativo_de(d)["oro"], 0)

    def test_c023_via_gratuita_si_un_oro_que_controlas_va_a_ser_afectado(self):
        for n in self.NUMEROS:
            with self.subTest(numero=n):
                g, fuego, (mi_oro,), a, x = self._montar(10 + n, n)
                lanzar(g, x, mi_oro)
                antes = g.state.jugadores[P1].n_oro_total("")
                self.assertEqual(len(self._gratis(g, fuego)), 1)
                g.aplicar(self._gratis(g, fuego)[0])
                resolver(g, mi_oro)
                self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes)
                self.assertEqual(
                    g.state.jugadores[P1].jugadas_sin_coste_este_turno, 1)
                self.assertEqual(len(eventos(g, "jugada_sin_coste")), 1)
                self.assertEqual(prevenidas(g), [mi_oro.uid])
                self.assertIs(mi_oro.zona, Zone.RESERVA_ORO)

    def test_c023_sin_pagar_su_coste_y_destierralo(self):
        for n in self.NUMEROS:
            with self.subTest(numero=n):
                g, fuego, (mi_oro,), a, x = self._montar(20 + n, n)
                lanzar(g, x, mi_oro)
                g.aplicar(self._gratis(g, fuego)[0])
                resolver(g, mi_oro)
                self.assertIs(fuego.zona, Zone.DESTIERRO)
                self.assertNotIn(fuego, g.state.jugadores[P1].cementerio)

    def test_c023_la_via_gratuita_es_una_jugada_sin_pagar_su_coste(self):
        g, fuego, (mi_oro,), a, x = self._montar(30)
        lanzar(g, x, mi_oro)
        g.aplicar(self._gratis(g, fuego)[0])
        resolver(g, mi_oro)
        self.assertEqual(len(cp(g, "CP-066")), 1)
        self.assertEqual(len(cp(g, "CP-082")), 1)

    def test_c023_pagando_su_coste_va_al_cementerio_y_no_al_destierro(self):
        g, fuego, _, a, x = self._montar(31, objetivo="aliado", oros=1)
        lanzar(g, x, a)
        self.assertEqual(self._gratis(g, fuego), [])       # no afecta a un Oro
        antes = g.state.jugadores[P1].n_oro_total("")
        g.aplicar(Action.jugar(fuego.uid))
        resolver(g, a)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), antes - 1)
        self.assertIs(fuego.zona, Zone.CEMENTERIO)
        self.assertEqual(cp(g, "CP-082"), [])
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_c023_pagando_se_juega_cuando_el_oro_si_esta_afectado_pero_se_elige_pagar(self):
        g, fuego, mis_oros, a, x = self._montar(32, oros=2)
        lanzar(g, x, mis_oros[0])
        self.assertEqual(len(self._gratis(g, fuego)), 1)
        self.assertEqual(len(self._pagando(g, fuego)), 1)

    def test_c023_la_via_gratuita_no_se_ofrece_si_el_efecto_no_afecta_a_un_oro(self):
        g, fuego, _, a, x = self._montar(33, objetivo="aliado")
        lanzar(g, x, a)
        self.assertEqual(self._gratis(g, fuego), [])
        self.assertEqual(len(self._pagando(g, fuego)), 1)

    def test_c023_el_oro_afectado_debe_ser_uno_que_controlas(self):
        g, fuego, _, a, x = self._montar(34, objetivo="oro_rival")
        suyo = oro_real(g, P0)[0]
        lanzar(g, x, suyo)
        self.assertEqual(self._gratis(g, fuego), [])
        self.assertEqual(ofrecidas(g, fuego), [])          # nada tuyo afectado

    def test_c023_prevencion_de_una_carta_que_controles_afectada_por_efecto_oponente(self):
        """La vía gratuita la abre el Oro, pero la prevención protege la
        carta que controles que elijas (aquí el Aliado)."""
        g, fuego, (mi_oro,), a, x = self._montar(35, objetivo="ambos")
        g.aplicar(Action.jugar(x.uid))
        elegir_si_hay(g, a)
        elegir_si_hay(g, mi_oro)
        self.assertEqual(len(self._gratis(g, fuego)), 1)
        g.aplicar(self._gratis(g, fuego)[0])
        pend = g.elecciones[0]
        self.assertEqual(sorted(pend.candidatos), sorted([a.uid, mi_oro.uid]))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        cerrar(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)          # prevenido
        self.assertIs(mi_oro.zona, Zone.DESTIERRO)         # sin proteger

    def test_c023_no_protege_cartas_ajenas(self):
        g, fuego, (mi_oro,), a, x = self._montar(36, objetivo="ambos")
        g.aplicar(Action.jugar(x.uid))
        elegir_si_hay(g, a)
        elegir_si_hay(g, mi_oro)
        g.aplicar(Action.jugar(fuego.uid))
        pend = g.elecciones[0]
        self.assertTrue(set(pend.candidatos) <= {a.uid, mi_oro.uid})

    def test_c023_no_se_ofrece_contra_un_efecto_propio(self):
        g = montar(37)
        quitar_oro_de_prueba(g)
        fuego = en_mesa(g, P1, 23, Zone.MANO)
        mi_oro = oro_real(g, P1, 2)[0]
        g.state.turno_de = g.state.activo = P1
        g.state.activo, g.state.inactivo = P1, P0
        x = efecto(g, P1, [O.paso("desterrar")],
                   [O.ranura(filtro="oro", zonas=["reserva_oro"],
                             de="propio")], coste=1)
        lanzar(g, x, mi_oro)
        self.assertEqual(ofrecidas(g, fuego), [])

    def test_c023_con_mar_de_azufre_solo_se_juega_pagando(self):
        g, fuego, (mi_oro, otro), a, x = self._montar(38, oros=2)
        en_mesa(g, P0, 174, Zone.LINEA_APOYO)
        lanzar(g, x, mi_oro)
        self.assertEqual(self._gratis(g, fuego), [])
        self.assertEqual(len(self._pagando(g, fuego)), 1)
        # y entonces NO va al Destierro por esa cláusula
        g.aplicar(self._pagando(g, fuego)[0])
        resolver(g, mi_oro)
        self.assertIs(fuego.zona, Zone.CEMENTERIO)

    def test_c023_la_via_gratuita_cuenta_para_el_cupo_de_tablas(self):
        g, fuego, (mi_oro,), a, x = self._montar(39)
        g.state.jugadores[P1].jugadas_sin_coste_este_turno = 1
        en_mesa(g, P0, 116, Zone.LINEA_APOYO)
        lanzar(g, x, mi_oro)
        self.assertEqual(self._gratis(g, fuego), [])

    def test_c023_con_camino_del_inca_la_via_gratuita_cuesta_un_oro_adicional(self):
        g, fuego, (mi_oro, otro), a, x = self._montar(40, oros=2)
        en_mesa(g, P0, 208, Zone.RESERVA_ORO)
        lanzar(g, x, mi_oro)
        gratis = self._gratis(g, fuego)
        self.assertEqual(len(gratis), 1)
        g.aplicar(gratis[0])
        resolver(g, mi_oro)
        self.assertIs(fuego.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P1].jugadas_sin_coste_este_turno, 1)

    def test_c023_la_via_gratuita_puede_ser_anulada_y_va_al_destierro(self):
        """Santa Diestra #211 anula una carta jugada sin pagar su coste;
        «y Destiérralo» es condición de juego (ECL-005 Q8.2)."""
        g, fuego, (mi_oro,), a, x = self._montar(41)
        santa = en_mesa(g, P0, 211, Zone.RESERVA_ORO)
        lanzar(g, x, mi_oro)
        g.aplicar(self._gratis(g, fuego)[0])
        elegir_si_hay(g, mi_oro)
        acc = [h for h in g.acciones_legales(P0)
               if h.tipo.name == "ACTIVAR_HABILIDAD" and h.uid == santa.uid]
        if not acc:
            self.skipTest("Santa Diestra no puede responder en este montaje")
        g.aplicar(acc[0])
        resolver(g)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)
        self.assertIs(fuego.zona, Zone.DESTIERRO)

    def test_c023_solo_se_juega_como_respuesta(self):
        g, fuego, (mi_oro,), a, x = self._montar(42)
        self.assertEqual(ofrecidas(g, fuego), [])

    def test_c023_consulta_pura(self):
        g, fuego, (mi_oro,), a, x = self._montar(43)
        lanzar(g, x, mi_oro)
        n = len(g.state.log.events)
        rng = g.rng.getstate()
        g.acciones_legales(P1)
        g.respuestas_legales(P1, g.en_curso[-1])
        g._ventana_cumple_via_gratuita(fuego, DB.get(fuego.def_id),
                                       g.en_curso[-1], P1)
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(g.rng.getstate(), rng)

    # -- #059 es reimpresión de #023: mismas cláusulas, número propio -------
    def test_c059_prevenir_una_carta_que_controles_pagando(self):
        g, fuego, _, a, x = self._montar(50, 59, objetivo="aliado")
        lanzar(g, x, a)
        g.aplicar(Action.jugar(fuego.uid))
        resolver(g, a)
        self.assertEqual(prevenidas(g), [a.uid])
        self.assertIs(fuego.zona, Zone.CEMENTERIO)

    def test_c059_via_gratuita_y_destierro(self):
        g, fuego, (mi_oro,), a, x = self._montar(51, 59)
        lanzar(g, x, mi_oro)
        (gratis,) = self._gratis(g, fuego)
        g.aplicar(gratis)
        resolver(g, mi_oro)
        self.assertIs(fuego.zona, Zone.DESTIERRO)
        self.assertEqual(len(cp(g, "CP-082")), 1)

    def test_c059_sin_via_gratuita_si_no_hay_un_oro_afectado(self):
        g, fuego, _, a, x = self._montar(52, 59, objetivo="aliado")
        lanzar(g, x, a)
        self.assertEqual(self._gratis(g, fuego), [])


if __name__ == "__main__":
    unittest.main()
