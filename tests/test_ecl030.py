"""ECL-030 (dudas de ECL-028, ECL-029 y D.KWTEMP): C1 (#095 Orden Restaurado,
CP-098), B2 (#071 Camael: la rama Cementerio es un objetivo del Paso A), C3
(#113 Corona de la Bestia, CP-099), C2 (#014/#047 Belfegor: Exhumar con coste
adicional de Botar tres, CP-101) y C5 (`debe_atacar` con tope de atacantes).

Criterio: F4_adopciones.md (Adopciones de ECL-030) y el dictamen
ECL-030_dudas_ecl028_ecl029_kwtemp.md. Registro: F4_ecl030.md.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    definicion_libre,
    DB, Action, CardType, PlantillaCartas, TP, Zone, colocar,
    eventos, jugar_desde_mano, relleno,
)
from myl.engine.cards import estado_temporal, keywords_efectivas  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402
from test_cartas_oleada3_kwtemp import (  # noqa: E402
    activar, aliado, def_aliado, montar, oros, poner,
)
from test_ecl029 import arma_de_coste, resolver_todo  # noqa: E402
from test_disparadores_movimiento import llenar, nueva  # noqa: E402

P0, P1 = 0, 1


def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


# ======================================================================
# C1 - #095 Orden Restaurado: Indestructible es indefinido (CP-098)
# ======================================================================
class C1OrdenRestaurado(PlantillaCartas):
    def _escena(self, seed):
        g = montar(seed)
        orden = colocar(g, P0, 95, Zone.CEMENTERIO)
        x = aliado(g, P0)
        return g, orden, x

    def test_c095_c1_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(95, completo_carta=True)
        self.assertNotIn("DUDA", e.get("pendiente", ""))
        pasos = e["activadas"][0]["programa"]
        por_verbo = {p["v"]: p["params"] for p in pasos}
        self.assertEqual(por_verbo["conceder_estado"]["duracion"], "turno")
        self.assertEqual(por_verbo["conceder_keyword"]["duracion"],
                         "permanente")

    def test_c095_c1_indestructible_sobrevive_al_fin_del_turno(self):
        g, orden, x = self._escena(3001)
        activar(g, orden, 0, x.uid)
        self.assertTrue(keywords_efectivas(x) & KW_INDESTRUCTIBLE)
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(keywords_efectivas(x) & KW_INDESTRUCTIBLE)
        g.state.expirar_efectos_comienzo_turno(P0)
        g.state.expirar_efectos_comienzo_turno(P1)
        self.assertTrue(keywords_efectivas(x) & KW_INDESTRUCTIBLE)

    def test_c095_c1_la_inmunidad_a_efectos_oponentes_dura_el_turno(self):
        g, orden, x = self._escena(3002)
        activar(g, orden, 0, x.uid)
        self.assertTrue(estado_temporal(x, "inmune_oponentes"))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(estado_temporal(x, "inmune_oponentes"))

    def test_c095_c1_indestructible_se_pierde_al_salir_del_juego(self):
        g, orden, x = self._escena(3003)
        activar(g, orden, 0, x.uid)
        g.state.mover(x, Zone.CEMENTERIO)
        g.state.mover(x, Zone.LINEA_DEFENSA, controlador=P0)
        self.assertFalse(keywords_efectivas(x) & KW_INDESTRUCTIBLE)

    def test_c095_c1_aviso_cp098_una_vez_solo_auditoria(self):
        g, orden, x = self._escena(3004)
        self.assertEqual(cp(g, "CP-098"), [])
        activar(g, orden, 0, x.uid)
        av = cp(g, "CP-098")
        self.assertEqual(len(av), 1)
        self.assertEqual(
            av[0].datos.get("escenario"),
            "INDESTRUCTIBLE-INDEFINIDO-SOLO-LA-INMUNIDAD-DURA-EL-TURNO")
        self.assertTrue(av[0].datos.get("solo_auditoria"))

    def test_c095_c1_las_consultas_no_emiten_el_aviso(self):
        g, orden, x = self._escena(3005)
        n = len(g.state.log.events)
        for _ in range(3):
            g.acciones_legales(P0)
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(cp(g, "CP-098"), [])


# ======================================================================
# B2 - #071 Camael: la rama Cementerio es un objetivo del Paso A
# ======================================================================
class B2Camael(PlantillaCartas):
    def _escena(self, seed, cem=True, cas=True, coste_arma=2, oros_n=4,
                rival=False, ventana=True):
        g = nueva(seed)
        if ventana:
            g.modo_ventana_respuesta = "siempre"
        llenar(g, 8)
        relleno(g, P0, Zone.LINEA_DEFENSA, 1)           # portador
        cam = colocar(g, P0, 71, Zone.MANO)
        a_cem = a_cas = a_rival = None
        if cem:
            d = arma_de_coste(g, coste_arma)
            a_cem = colocar(g, P0, d.numero, Zone.CEMENTERIO)
        from plantilla_cartas import candidatas_fixture, neutralizar

        if cas:
            d2 = next(x for x in candidatas_fixture(CardType.ARMA, g=g)
                      if x.coste_oro in (1, 2, 3)
                      and (a_cem is None or x.id != a_cem.def_id))
            neutralizar(g, d2)
            a_cas = colocar(g, P0, d2.numero, Zone.CASTILLO)
        if rival:
            d3 = next(x for x in candidatas_fixture(CardType.ARMA, g=g)
                      if x.coste_oro == 1
                      and x.id not in {getattr(a_cem, "def_id", -1),
                                       getattr(a_cas, "def_id", -1)})
            neutralizar(g, d3)
            a_rival = colocar(g, P1, d3.numero, Zone.CEMENTERIO)
        for _ in range(oros_n):
            g.state.oro_de_prueba(P0)
        return g, cam, a_cem, a_cas, a_rival

    def _hasta(self, g, pred, limite=20):
        """Procesa elecciones hasta que la primera cumpla ``pred``."""
        for _ in range(limite):
            if not g.elecciones:
                return None
            e = g.elecciones[0]
            if pred(e):
                return e
            if e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            elif e.tipo.name == "RESPUESTA":
                g.aplicar(Action.no_responder())
            elif e.tipo.name == "OPCION":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(
                    tuple(e.candidatos[:max(e.minimo, 1)])))
        return None

    def test_c071_b2_entrada_del_catalogo_completa_con_modos(self):
        e = self.assert_entrada(71, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual([m["id"] for m in etb["modos_declaracion"]],
                         ["cementerio_propio", "castillo_propio"])

    def test_c071_b2_con_las_dos_ramas_el_paso_a_ofrece_elegir(self):
        g, cam, a_cem, a_cas, _ = self._escena(3010)
        jugar_desde_mano(g, cam)
        e = self._hasta(g, lambda e: e.tipo.name == "OPCION")
        self.assertIsNotNone(e)
        self.assertEqual(set(e.opciones),
                         {"cementerio_propio", "castillo_propio"})

    def test_c071_b2_el_arma_del_cementerio_se_elige_en_el_paso_a(self):
        g, cam, a_cem, a_cas, _ = self._escena(3011)
        jugar_desde_mano(g, cam)
        self._hasta(g, lambda e: e.tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        # Paso A: la unica candidata queda capturada (08:377-386) y aun no se
        # ha jugado ni pagado nada; la ventana del Paso D ya la tiene elegida.
        decl = eventos(g, "objetivos_declarados")
        self.assertEqual(len(decl), 1)
        self.assertEqual(
            [(o["ref"], o["uid"], o["zona"]) for o in decl[0].datos["objetivos"]],
            [("arma", a_cem.uid, "Cementerio")])
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        self.assertIs(a_cem.zona, Zone.CEMENTERIO)

    def test_c071_b2_la_ventana_del_paso_d_ve_el_arma_ya_elegida(self):
        g, cam, a_cem, a_cas, _ = self._escena(3012, ventana=True)
        jugar_desde_mano(g, cam)
        self._hasta(g, lambda e: e.tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        e = self._hasta(g, lambda e: e.tipo.name == "RESPUESTA")
        self.assertIsNotNone(e)
        self.assertIs(a_cem.zona, Zone.CEMENTERIO)    # elegida, no jugada
        self.assertEqual(len(eventos(g, "coste_pagado")), 1)

    def test_c071_b2_si_el_arma_se_va_antes_del_paso_e_no_se_juega(self):
        g, cam, a_cem, a_cas, _ = self._escena(3013, ventana=True)
        jugar_desde_mano(g, cam)
        self._hasta(g, lambda e: e.tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        self._hasta(g, lambda e: e.tipo.name == "RESPUESTA")
        g.state.mover(a_cem, Zone.DESTIERRO)           # respuesta del rival
        resolver_todo(g)
        self.assertIs(a_cem.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos(g, "coste_pagado")), 1)
        self.assertTrue(eventos(g, "objetivo_no_vigente"))
        self.assertIs(a_cas.zona, Zone.CASTILLO)       # sin sustituir

    def test_c071_b2_la_rama_del_castillo_no_hace_objetivo(self):
        g, cam, a_cem, a_cas, _ = self._escena(3014)
        jugar_desde_mano(g, cam)
        self._hasta(g, lambda e: e.tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        e = self._hasta(g, lambda e: e.parametro == "objetivo"
                        or e.tipo.name == "RESPUESTA")
        self.assertEqual(e.tipo.name, "RESPUESTA")
        resolver_todo(g, carta=a_cas)
        self.assertIs(a_cas.zona, Zone.LINEA_APOYO)
        self.assertIs(a_cem.zona, Zone.CEMENTERIO)

    def test_c071_b2_sin_arma_en_el_cementerio_solo_queda_el_castillo(self):
        g, cam, a_cem, a_cas, _ = self._escena(3015, cem=False)
        jugar_desde_mano(g, cam)
        self.assertIsNone(
            self._hasta(g, lambda e: e.tipo.name == "OPCION"))   # sin modo
        self.assertIs(a_cas.zona, Zone.LINEA_APOYO)

    def test_c071_b2_un_arma_que_no_se_puede_pagar_no_ofrece_la_rama(self):
        g, cam, a_cem, a_cas, _ = self._escena(
            3016, coste_arma=3, oros_n=0)
        jugar_desde_mano(g, cam)        # solo los 2 Oros de Camael
        self.assertIsNone(self._hasta(g, lambda e: e.tipo.name == "OPCION"))
        self.assertIs(a_cem.zona, Zone.CEMENTERIO)

    def test_c071_b2_el_cementerio_rival_no_es_candidato(self):
        g, cam, a_cem, a_cas, a_rival = self._escena(
            3017, cas=False, rival=True)
        jugar_desde_mano(g, cam)
        self._hasta(g, lambda e: e.tipo.name == "OPCION"
                    or bool(eventos(g, "objetivos_declarados")))
        if g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion("cementerio_propio"))
        decl = eventos(g, "objetivos_declarados")
        self.assertEqual([o["uid"] for o in decl[0].datos["objetivos"]],
                         [a_cem.uid])

    def test_c071_b2_aviso_cp068_al_jugar_el_objetivo(self):
        g, cam, a_cem, a_cas, _ = self._escena(3018)
        jugar_desde_mano(g, cam)
        self._hasta(g, lambda e: e.tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        resolver_todo(g, carta=a_cem)
        self.assertIs(a_cem.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(cp(g, "CP-068")), 1)


# ======================================================================
# C3 - #113 Corona de la Bestia: condicion del pago fijada en el Paso B
# ======================================================================
class C3Corona(PlantillaCartas):
    def _historial(self, g, n_ataques=2):
        st = g.state
        turno = st.turno
        st.turno = turno - 2          # turno propio anterior
        for _ in range(n_ataques):
            st.registrar_historial(P0, "ataque", tipo_carta="aliado")
        st.turno = turno

    def _escena(self, seed, *, coste=2, ataques=2, corona_primero=True,
                tipo="aliado", extra=2):
        g = montar(seed)
        self._historial(g, ataques)
        if corona_primero:
            corona = colocar(g, P0, 113, Zone.RESERVA_ORO)
            oros(g, P0, extra)
        else:
            oros(g, P0, extra)
            corona = colocar(g, P0, 113, Zone.RESERVA_ORO)
        if tipo == "aliado":
            carta = poner(g, P0, def_aliado(g, coste=coste), Zone.MANO)
        else:
            d = definicion_libre(g, CardType.TOTEM, coste=coste)
            carta = poner(g, P0, d, Zone.MANO)
        return g, corona, carta

    def _jugar(self, g, carta):
        marcos = []
        original = g._abrir_marco_jugada

        def espia(c, *args, **kw):
            marco = original(c, *args, **kw)
            marcos.append((c.uid, marco))
            return marco

        g._abrir_marco_jugada = espia
        g.aplicar(Action.jugar(carta.uid))
        while g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        return [m for u, m in marcos if u == carta.uid][0]

    def test_c113_c3_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(113, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(len(e["al_pagar_jugada"]), 1)

    def test_c113_c3_pagada_con_la_corona_no_puede_ser_anulada(self):
        g, corona, al = self._escena(3020)
        marco = self._jugar(g, al)
        self.assertIn("anular", marco.inmunidades_fijadas)
        usados = [u for e in eventos(g, "coste_pagado")
                  for u in e.datos["oros"]]
        self.assertIn(corona.uid, usados)

    def test_c113_c3_el_aliado_entra_con_furia(self):
        g, corona, al = self._escena(3021)
        self._jugar(g, al)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(keywords_efectivas(al) & KW_FURIA)
        self.assertTrue(g.es_con_furia(al))

    def test_c113_c3_no_es_una_inmunidad_condicional_del_paso_a(self):
        g, corona, al = self._escena(3022)
        self.assertFalse(g.inmunidades_condicionales_de(al, P0))
        marco = self._jugar(g, al)
        self.assertIn("anular", marco.inmunidades_fijadas)

    def test_c113_c3_un_aliado_de_coste_3_no_cuenta(self):
        g, corona, al = self._escena(3023, coste=3, extra=3)
        marco = self._jugar(g, al)
        self.assertNotIn("anular", marco.inmunidades_fijadas)
        self.assertFalse(keywords_efectivas(al) & KW_FURIA)

    def test_c113_c3_sin_dos_ataques_el_turno_anterior_no_se_aplica(self):
        g, corona, al = self._escena(3024, ataques=1)
        marco = self._jugar(g, al)
        self.assertNotIn("anular", marco.inmunidades_fijadas)
        self.assertFalse(keywords_efectivas(al) & KW_FURIA)
        self.assertEqual(cp(g, "CP-099"), [])

    def test_c113_c3_si_la_corona_no_paga_no_se_aplica(self):
        g, corona, al = self._escena(
            3025, coste=1, corona_primero=False, extra=2)
        marco = self._jugar(g, al)
        self.assertIs(corona.zona, Zone.RESERVA_ORO)
        self.assertNotIn("anular", marco.inmunidades_fijadas)
        self.assertFalse(keywords_efectivas(al) & KW_FURIA)

    def test_c113_c3_un_totem_no_cuenta(self):
        g, corona, al = self._escena(3026, tipo="totem")
        marco = self._jugar(g, al)
        self.assertNotIn("anular", marco.inmunidades_fijadas)

    def test_c113_c3_con_la_habilidad_perdida_no_se_aplica(self):
        g, corona, al = self._escena(3027)
        g.state.silenciar(corona)
        marco = self._jugar(g, al)
        self.assertNotIn("anular", marco.inmunidades_fijadas)
        self.assertFalse(keywords_efectivas(al) & KW_FURIA)

    def test_c113_c3_aviso_cp099_una_vez_solo_auditoria(self):
        g, corona, al = self._escena(3028)
        self._jugar(g, al)
        av = cp(g, "CP-099")
        self.assertEqual(len(av), 1)
        self.assertTrue(av[0].datos.get("solo_auditoria"))

    def test_c113_c3_no_consume_la_activada_de_una_vez_por_turno(self):
        g, corona, al = self._escena(3029)
        self._jugar(g, al)
        relleno(g, P0, Zone.MANO, 2)
        activar(g, corona, 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c113_c3_las_consultas_no_alteran_nada(self):
        g, corona, al = self._escena(3030)
        n = len(g.state.log.events)
        for _ in range(3):
            g.acciones_legales(P0)
        self.assertEqual(len(g.state.log.events), n)


# ======================================================================
# C2 - #014/#047 Belfegor: Exhumar con coste adicional de Botar tres
# ======================================================================
class C2Belfegor(PlantillaCartas):
    NUMEROS = (14, 47)

    def _escena(self, seed, numero=14, oros_n=1, castillo=None):
        g = montar(seed)
        bel = colocar(g, P0, numero, Zone.CEMENTERIO)
        oros(g, P0, oros_n)
        if castillo is not None:
            p = g.state.jugadores[P0]
            while len(p.castillo) > castillo:
                p.castillo.pop()
        return g, bel

    def _jugar(self, g, bel):
        g.aplicar(Action.jugar(bel.uid, via_exhumar=True))
        for _ in range(10):
            if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
                g.aplicar(Action.no_responder())
            else:
                break

    def test_c014_c2_entrada_del_catalogo_completa(self):
        for n in self.NUMEROS:
            e = self.assert_entrada(n, completo_carta=True)
            self.assertEqual(e["exhumar_con_coste"]["accion"], "botar")
            self.assertEqual(e["exhumar_con_coste"]["n"], 3)

    def test_c014_c2_se_ofrece_exhumarlo_en_la_vigilia_propia(self):
        for n in self.NUMEROS:
            g, bel = self._escena(3040 + n, numero=n)
            self.assertTrue(g._tiene_exhumar(bel))
            self.assertIn(Action.jugar(bel.uid, via_exhumar=True),
                          g.acciones_legales(P0))

    def test_c014_c2_paga_el_oro_y_bota_las_tres_primeras_en_orden(self):
        g, bel = self._escena(3050)
        p = g.state.jugadores[P0]
        tope = [c.uid for c in list(p.castillo)[:3]]
        self._jugar(g, bel)
        self.assertIs(bel.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [c.uid for c in p.cementerio if c.uid in tope], tope)
        self.assertEqual(len(p.castillo), 14 - 3)
        self.assertEqual(p.n_oro_disponible, 0)

    def test_c014_c2_el_botar_del_coste_no_es_dano(self):
        g, bel = self._escena(3051)
        self._jugar(g, bel)
        p = g.state.jugadores[P0]
        self.assertEqual(
            [r for r in p.historial if r.evento == "dano_recibido"], [])
        self.assertEqual(eventos(g, "dano_hecho"), [])
        self.assertEqual(eventos(g, "dano_recibido"), [])

    def test_c014_c2_con_menos_de_tres_cartas_no_se_ofrece_ni_se_cobra(self):
        g, bel = self._escena(3052, castillo=2)
        self.assertNotIn(Action.jugar(bel.uid, via_exhumar=True),
                         g.acciones_legales(P0))
        n = len(g.state.log.events)
        oro = g.state.jugadores[P0].n_oro_disponible
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(bel.uid, via_exhumar=True))
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(g.state.jugadores[P0].n_oro_disponible, oro)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)
        self.assertIs(bel.zona, Zone.CEMENTERIO)

    def test_c014_c2_sin_oro_no_se_bota_nada(self):
        g, bel = self._escena(3053, oros_n=0)
        n = len(g.state.log.events)
        self.assertNotIn(Action.jugar(bel.uid, via_exhumar=True),
                         g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(bel.uid, via_exhumar=True))
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 14)

    def test_c014_c2_no_se_ofrece_fuera_de_la_vigilia_propia(self):
        g, bel = self._escena(3054)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertNotIn(Action.jugar(bel.uid, via_exhumar=True),
                         g.acciones_legales(P0))

    def test_c014_c2_silenciado_no_tiene_exhumar(self):
        g, bel = self._escena(3055)
        g.state.silenciar(bel, fuera_de_juego=True)
        self.assertFalse(g._tiene_exhumar(bel))
        self.assertNotIn(Action.jugar(bel.uid, via_exhumar=True),
                         g.acciones_legales(P0))

    def test_c014_c2_cuenta_como_carta_con_exhumar(self):
        g, bel = self._escena(3056)
        self.assertIn(bel, g.exhumables(P0))

    def test_c014_c2_las_cartas_protegidas_del_tope_se_omiten(self):
        g, bel = self._escena(3057)
        p = g.state.jugadores[P0]
        protegida = p.castillo[0]
        protegida.jugandose = True
        siguientes = [c.uid for c in list(p.castillo)[1:4]]
        self._jugar(g, bel)
        self.assertIs(protegida.zona, Zone.CASTILLO)
        self.assertEqual(
            [c.uid for c in p.cementerio if c.uid in siguientes], siguientes)

    def test_c014_c2_aviso_cp101_una_vez_solo_auditoria(self):
        g, bel = self._escena(3058)
        self.assertEqual(cp(g, "CP-101"), [])
        g.acciones_legales(P0)
        self.assertEqual(cp(g, "CP-101"), [])
        self._jugar(g, bel)
        av = cp(g, "CP-101")
        self.assertEqual(len(av), 1)
        self.assertTrue(av[0].datos.get("solo_auditoria"))

    def test_c014_c2_es_una_jugada_no_una_habilidad(self):
        g, bel = self._escena(3059)
        g.modo_ventana_respuesta = "siempre"
        g.aplicar(Action.jugar(bel.uid, via_exhumar=True))
        # El coste (Oro y Botar) ya esta pagado en el Paso B; la unica ventana
        # es el Paso D de la JUGADA de la carta, no el de una habilidad.
        self.assertEqual(len(eventos(g, "jugada_declarada")), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 11)
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        self.assertIsNotNone(g._marco_jugada(bel.uid))
        self.assertEqual(eventos(g, "habilidad_declarada"), [])


# ======================================================================
# C5 - `debe_atacar` con tope de atacantes: el jugador elige a los obligados
# ======================================================================
class C5DebeAtacarConTope(PlantillaCartas):
    def _escena(self, seed):
        from test_disparadores_kwtemp import estado
        g = montar(seed)
        xs = [aliado(g, P0) for _ in range(4)]
        for x in xs:
            x.turno_entrada_juego = 0
        for x in xs[:3]:
            estado(g, P0, x, "debe_atacar")
        g.limite_atacantes = lambda j: 2 if j == P0 else None
        g.state.tp = TP.DECLARAR_ATAQUE
        return g, xs

    def test_c5_cualquier_par_de_obligados_llena_las_plazas(self):
        g, xs = self._escena(3070)
        legales = {frozenset(a.uids) for a in g.acciones_legales(P0)}
        obligados = xs[:3]
        for i in range(3):
            for j in range(i + 1, 3):
                self.assertIn(
                    frozenset({obligados[i].uid, obligados[j].uid}), legales)

    def test_c5_un_no_obligado_no_ocupa_una_plaza_de_un_obligado(self):
        g, xs = self._escena(3071)
        obl = {x.uid for x in xs[:3]}
        for a in {frozenset(a.uids) for a in g.acciones_legales(P0)}:
            self.assertLessEqual(len(a), 2)
            self.assertEqual(len(a & obl), 2)
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([xs[0].uid, xs[3].uid]))
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar([xs[0].uid]))

    def test_c5_el_jugador_elige_cuales_atacan(self):
        g, xs = self._escena(3072)
        g.aplicar(Action.atacar([xs[1].uid, xs[2].uid]))
        self.assertEqual(sorted(g.atacantes),
                         sorted([xs[1].uid, xs[2].uid]))


# ======================================================================
# A3 - #120 Raguel: con varios Oros y un solo hueco elige quien hace la puesta
# ======================================================================
class A3RaguelLote(PlantillaCartas):
    def _escena(self, seed, oros_n=2, raguel=True):
        from test_ecl028 import escena, oros_mano
        from test_ecl028 import raguel as poner_raguel
        g = escena(seed)
        if raguel:
            poner_raguel(g)
        return g, oros_mano(g, P0, oros_n)

    def _poner_lote(self, g, oros_lote):
        from myl.engine import efectos as E
        return E.poner_en_juego(
            g, P0, n=len(oros_lote), desde="mano",
            seleccion=tuple(o.uid for o in oros_lote))

    def _eleccion_de_oro(self, g):
        return [e for e in g.elecciones if e.tipo.name == "CARTAS"]

    def test_a3_con_dos_oros_y_un_hueco_se_ofrece_elegir_cual_entra(self):
        g, (o1, o2) = self._escena(3080)
        self._poner_lote(g, [o1, o2])
        pend = self._eleccion_de_oro(g)
        self.assertEqual(len(pend), 1)
        self.assertEqual(set(pend[0].candidatos), {o1.uid, o2.uid})
        self.assertEqual((pend[0].minimo, pend[0].maximo), (1, 1))
        self.assertEqual(pend[0].jugador, P0)
        # nada se ha movido mientras espera
        self.assertIs(o1.zona, Zone.MANO)
        self.assertIs(o2.zona, Zone.MANO)

    def test_a3_entra_el_elegido_aunque_no_sea_el_primero_del_orden_fisico(self):
        g, (o1, o2) = self._escena(3081)
        self._poner_lote(g, [o1, o2])
        g.aplicar(Action.elegir_cartas((o2.uid,)))
        self.assertIs(o2.zona, Zone.RESERVA_ORO)
        self.assertIs(o1.zona, Zone.MANO)           # se queda en su origen
        self.assertEqual(len(eventos(g, "entrada_oro_vetada")), 1)
        self.assertEqual(len(cp(g, "CP-092")), 1)

    def test_a3_el_otro_elegido_tambien_vale(self):
        g, (o1, o2) = self._escena(3082)
        self._poner_lote(g, [o1, o2])
        g.aplicar(Action.elegir_cartas((o1.uid,)))
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.MANO)

    def test_a3_una_eleccion_invalida_se_rechaza_sin_sustituir_por_azar(self):
        g, (o1, o2) = self._escena(3083)
        self._poner_lote(g, [o1, o2])
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((o1.uid, o2.uid)))
        self.assertIs(o1.zona, Zone.MANO)
        self.assertIs(o2.zona, Zone.MANO)
        self.assertEqual(len(self._eleccion_de_oro(g)), 1)

    def test_a3_un_solo_oro_no_pregunta(self):
        g, (o1,) = self._escena(3084, oros_n=1)
        self._poner_lote(g, [o1])
        self.assertEqual(self._eleccion_de_oro(g), [])
        self.assertIs(o1.zona, Zone.RESERVA_ORO)

    def test_a3_sin_raguel_entran_los_dos_sin_preguntar(self):
        g, (o1, o2) = self._escena(3085, raguel=False)
        self._poner_lote(g, [o1, o2])
        self.assertEqual(self._eleccion_de_oro(g), [])
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.RESERVA_ORO)

    def test_a3_sin_hueco_ninguno_entra_y_no_se_pregunta(self):
        from test_ecl028 import oro_de_turno
        g, (o1, o2, o3) = self._escena(3086, oros_n=3)
        oro_de_turno(g, o3)
        self._poner_lote(g, [o1, o2])
        self.assertEqual(self._eleccion_de_oro(g), [])
        self.assertIs(o1.zona, Zone.MANO)
        self.assertIs(o2.zona, Zone.MANO)

    def test_a3_en_un_lote_mixto_solo_se_elige_entre_los_oros(self):
        g, (o1, o2) = self._escena(3087)
        al = aliado(g, P0, Zone.MANO)
        from myl.engine import efectos as E
        E.poner_en_juego(g, P0, n=3, desde="mano",
                         seleccion=(al.uid, o1.uid, o2.uid))
        pend = self._eleccion_de_oro(g)
        self.assertEqual(len(pend), 1)
        self.assertEqual(set(pend[0].candidatos), {o1.uid, o2.uid})
        g.aplicar(Action.elegir_cartas((o2.uid,)))
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertIs(o2.zona, Zone.RESERVA_ORO)
        self.assertIs(o1.zona, Zone.MANO)

    def test_a3_la_consulta_del_cupo_es_pura(self):
        g, (o1, o2) = self._escena(3088)
        n = len(g.state.log.events)
        for _ in range(3):
            self.assertEqual(g.cupo_entrada_oro(P0), 1)
        self.assertEqual(len(g.state.log.events), n)


if __name__ == "__main__":
    unittest.main()
