"""F3 etapas 1 y 2: perder la habilidad (silenciar), DAR 7.1, 7.4 y 7.7.

Etapa 1 (una instancia con duracion): el verbo ``perder_habilidad`` y
``continuas.silenciada``, consultada por activar, disparar, auras, restricciones
y keywords. Criterio de cierre: D13.2 (la carta y todas sus copias EN JUEGO) y
D13.4 (sale del juego y vuelve: copia nueva, recupera la habilidad).

Etapa 2: silencio continuo (declaraciones ``silencia``), control anti-bucle de
DAR 7.7 con un contador propio de orden de entrada (ECL-013 Q2), «entra sin habilidad»
y «no puede perder su habilidad» (ECL-008, F3_adopciones.md).

Los fixtures se inyectan sobre definiciones reales en
``game.continuas_declaradas`` / ``game.habilidades``; no se toca el catalogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, Zone, colocar, definicion_libre, eventos,
    jugar_desde_mano, neutralizar, partida,
)
from test_continuas_ampliadas import (  # noqa: E402
    KW_FURIA, KW_INDESTERRABLE, aliado, aliado_fuerza_cero, declarar_aura,
    declarar_restr,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_KEYWORDS, EFECTO_NOMBRE_ELEGIDO, EFECTO_SILENCIO,
    EFECTO_SILENCIO_NOMBRE, EXP_FIN_TURNO, EXP_PERMANENTE, EXP_PROXIMO_TURNO,
    keywords_efectivas,
)
from myl.engine.timing import TP  # noqa: E402


def oro(g, jugador, zona=Zone.RESERVA_ORO):
    """Oro real de fixture, sin programa/continuas/activadas.

    Con el catálogo completo ya no quedan Oros sin entrada; se acepta una
    definición conectada inerte (p. ej. `sin_habilidades`) y, si no hay, se
    neutraliza una conectada en ESTA partida.
    """
    usados = g.__dict__.setdefault("_defs_usadas_test", set())
    for d in DB.by_type(CardType.ORO):
        if d.id in usados:
            continue
        entrada = g.habilidades.get(d.id) or {}
        if any(entrada.get(k) for k in
               ("programa", "continuas", "restricciones", "activadas")):
            continue
        usados.add(d.id)
        return colocar(g, jugador, d.numero, zona)
    for d in DB.by_type(CardType.ORO):
        if d.id in usados:
            continue
        usados.add(d.id)
        neutralizar(g, d)
        return colocar(g, jugador, d.numero, zona)
    raise AssertionError("no hay Oro de fixture")


def silencia(**kw):
    return dict(efectos=[{"tipo": "silencia"}], **kw)


def declarar_silencio(g, fuente, clave="fixture:silencia", **kw):
    g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
        clave=clave, texto="fixture", efectos=[{"tipo": "silencia"}], **kw)]


def foto(g):
    st = g.state
    return (
        tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log.events), tuple(g.elecciones), g.rng.getstate(),
        st.rng.getstate(), st._siguiente_identidad_copia,
        tuple((c.uid, tuple(c.efectos_temporales)) for j in st.jugadores
              for c in j.todas()),
    )


# ---------------------------------------------------------------------------
# Etapa 1: silenciar una instancia
# ---------------------------------------------------------------------------
class Etapa1Instancia(unittest.TestCase):
    def test_silenciada_por_efecto_de_instancia_y_expira_en_fase_final(self):
        g = partida(301)
        a = aliado(g, 0)
        self.assertFalse(C.silenciada(g, a))
        g.state.silenciar(a, expiracion=EXP_FIN_TURNO)
        self.assertTrue(C.silenciada(g, a))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, a))

    def test_hasta_proximo_turno_del_beneficiario(self):
        g = partida(302)
        a = aliado(g, 1)
        g.state.silenciar(a, expiracion=EXP_PROXIMO_TURNO, jugador=0)
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(C.silenciada(g, a))
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertTrue(C.silenciada(g, a))
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(C.silenciada(g, a))

    def test_keywords_efectivas_pierde_impresas_y_concedidas(self):
        """D13.3: Furia e Indestructible (impresas) y las concedidas se pierden."""
        g = partida(303)
        a = aliado(g, 0)
        a.texto_flags = KW_FURIA
        g.state.agregar_efecto_temporal(
            a, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO, flags=KW_INDESTERRABLE)
        self.assertEqual(keywords_efectivas(a), KW_FURIA | KW_INDESTERRABLE)
        self.assertTrue(g.es_con_furia(a))
        self.assertTrue(g.es_indesterrable(a))
        g.state.silenciar(a)
        self.assertEqual(keywords_efectivas(a), 0)
        self.assertFalse(g.es_con_furia(a))
        self.assertFalse(g.es_indesterrable(a))

    def test_keywords_por_aura_tambien_se_pierden(self):
        g = partida(304)
        fuente = aliado(g, 0, fuerza=3)
        a = aliado(g, 0)
        declarar_aura(g, fuente, [{"tipo": "keyword", "keyword": "furia"}])
        self.assertTrue(g.es_con_furia(a))
        g.state.silenciar(a)
        self.assertFalse(g.es_con_furia(a))

    def test_no_puede_activar_ni_disparar_y_la_consulta_es_pura(self):
        g = partida(305)
        a = aliado(g, 0)
        self.assertEqual(C.puede_activar_habilidades(g, a), (True, ""))
        self.assertEqual(C.puede_disparar_habilidades(g, a), (True, ""))
        g.state.silenciar(a)
        antes = foto(g)
        ok_a, motivo_a = C.puede_activar_habilidades(g, a)
        ok_d, motivo_d = C.puede_disparar_habilidades(g, a)
        self.assertFalse(ok_a)
        self.assertFalse(ok_d)
        self.assertIn("pierd", motivo_a.lower())
        self.assertIn("pierd", motivo_d.lower())
        self.assertEqual(foto(g), antes)

    def test_activada_declarada_no_se_ofrece_ni_se_activa_si_esta_silenciada(self):
        g = partida(306)
        a = aliado(g, 0)
        g.habilidades[a.def_id] = {"activadas": [{
            "clave": "fixture:act", "una_vez_por_turno": False,
            "programa": [{"v": "robar", "params": {"n": 1}}]}]}
        self.assertTrue(g.puede_activar_habilidad(a, "fixture:act")[0])
        g.state.silenciar(a)
        self.assertFalse(g.puede_activar_habilidad(a, "fixture:act")[0])
        self.assertFalse(any(x.uid == a.uid and x.tipo.name == "ACTIVAR_HABILIDAD"
                             for x in g.acciones_legales(0)))

    def test_aura_de_una_fuente_silenciada_deja_de_aplicar_y_vuelve(self):
        g = partida(307)
        fuente = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 2}],
                      excluye_fuente=True)
        base = DB.get(otro.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(otro), base + 2)
        g.state.silenciar(fuente)
        self.assertEqual(g.fuerza_efectiva(otro), base)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(otro), base + 2)

    def test_restriccion_de_una_fuente_silenciada_deja_de_aplicar(self):
        g = partida(308)
        fuente = aliado(g, 0)
        objetivo = oro(g, 1)
        declarar_restr(g, fuente, objetivo="oro", prohibe="activar")
        self.assertFalse(C.puede_activar_habilidades(g, objetivo)[0])
        g.state.silenciar(fuente)
        self.assertTrue(C.puede_activar_habilidades(g, objetivo)[0])

    def test_d1_no_revierte_lo_ya_resuelto(self):
        """ECL-008 D1: la Fuerza ganada de forma permanente se mantiene."""
        g = partida(309)
        a = aliado(g, 0, fuerza=2)
        a.fuerza_mod = 2
        g.state.silenciar(a)
        self.assertEqual(g.fuerza_efectiva(a), DB.get(a.def_id).fuerza + 2)

    def test_d6_perder_y_recuperar_sin_moverse_no_restituye_el_uso(self):
        g = partida(310)
        a = aliado(g, 0)
        g.habilidades[a.def_id] = {"activadas": [{
            "clave": "fixture:act",
            "programa": [{"v": "robar", "params": {"n": 1}}]}]}
        g.aplicar(Action.habilidad(a.uid))
        g.state.silenciar(a)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, a))
        self.assertFalse(g.puede_activar_habilidad(a, "fixture:act")[0])

    # -- criterio de cierre: D13.2 y D13.4 --------------------------------
    def test_d13_2_el_verbo_alcanza_a_la_carta_y_a_todas_sus_copias_en_juego(self):
        g = partida(311)
        a1 = aliado(g, 0)
        d = DB.get(a1.def_id)
        a2 = colocar(g, 1, d.numero, Zone.LINEA_DEFENSA)
        en_mano = colocar(g, 1, d.numero, Zone.MANO)
        en_cem = colocar(g, 0, d.numero, Zone.CEMENTERIO)
        otro = aliado(g, 0)
        r = E.aplicar(g, ["perder_habilidad"], 0, carta=a1.uid, copias=True)
        self.assertFalse(r["errores"])
        self.assertTrue(C.silenciada(g, a1))
        self.assertTrue(C.silenciada(g, a2))
        self.assertFalse(C.silenciada(g, en_mano))
        self.assertFalse(C.silenciada(g, en_cem))
        self.assertFalse(C.silenciada(g, otro))

    def test_d13_2_sin_copias_solo_la_carta(self):
        g = partida(312)
        a1 = aliado(g, 0)
        a2 = colocar(g, 1, DB.get(a1.def_id).numero, Zone.LINEA_DEFENSA)
        E.aplicar(g, ["perder_habilidad"], 0, carta=a1.uid)
        self.assertTrue(C.silenciada(g, a1))
        self.assertFalse(C.silenciada(g, a2))

    def test_d13_4_sale_del_juego_y_vuelve_recupera_la_habilidad(self):
        g = partida(313)
        a = aliado(g, 0)
        E.aplicar(g, ["perder_habilidad"], 0, carta=a.uid)
        self.assertTrue(C.silenciada(g, a))
        g.state.mover(a, Zone.MANO, razon="test")
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(C.silenciada(g, a))

    def test_p1_moverse_dentro_del_juego_conserva_el_silencio(self):
        g = partida(314)
        a = aliado(g, 0)
        E.aplicar(g, ["perder_habilidad"], 0, carta=a.uid)
        g.state.mover(a, Zone.LINEA_ATAQUE, razon="test")
        self.assertTrue(C.silenciada(g, a))

    def test_el_verbo_expira_a_la_fase_final_por_defecto(self):
        g = partida(315)
        a = aliado(g, 0)
        E.aplicar(g, ["perder_habilidad"], 0, carta=a.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, a))

    def test_el_verbo_hasta_proximo_turno_del_controlador_del_efecto(self):
        g = partida(316)
        a = aliado(g, 1)
        E.aplicar(g, ["perder_habilidad"], 0, carta=a.uid,
                  duracion="proximo_turno")
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertTrue(C.silenciada(g, a))
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(C.silenciada(g, a))

    def test_el_verbo_elige_entre_las_candidatas_y_filtra_oros(self):
        g = partida(317)
        a = aliado(g, 0)
        b = aliado(g, 1)
        o = oro(g, 1)
        E.aplicar(g, ["perder_habilidad"], 0, filtro="no_oro")
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {a.uid, b.uid})
        self.assertNotIn(o.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((b.uid,)))
        self.assertTrue(C.silenciada(g, b))
        self.assertFalse(C.silenciada(g, a))

    def test_el_verbo_respeta_la_inmunidad_a_ser_afectado(self):
        g = partida(318)
        a = aliado(g, 0)
        a.texto_flags = 0
        g.puede_ser_afectado = lambda inst, fuente, **kw: (False, "inmune")
        r = E.aplicar(g, ["perder_habilidad"], 0, carta=a.uid)
        self.assertFalse(C.silenciada(g, a))
        self.assertTrue(eventos(g, "perder_habilidad_omitida"))


# ---------------------------------------------------------------------------
# Etapa 2: silencio continuo, anti-bucle, entra sin habilidad, protegida
# ---------------------------------------------------------------------------
class Etapa2Continuo(unittest.TestCase):
    def test_silencio_continuo_con_filtro_de_fuerza_cero(self):
        """Xanadu: «Los Aliados de Fuerza 0 pierden su habilidad»."""
        g = partida(321)
        xan = colocar(g, 0, definicion_libre(g, CardType.TOTEM).numero,
                      Zone.LINEA_APOYO)
        cero = aliado_fuerza_cero(g, 0)
        fuerte = aliado(g, 1, fuerza=4)
        declarar_silencio(g, xan, ambito="aliados_todos",
                          filtro={"fuerza_igual": 0})
        self.assertTrue(C.silenciada(g, cero))
        self.assertFalse(C.silenciada(g, fuerte))
        cero.fuerza_mod = 0           # recupera Fuerza 1
        self.assertFalse(C.silenciada(g, cero))

    def test_la_continua_se_va_con_su_fuente(self):
        g = partida(322)
        fuente = aliado(g, 0)
        objetivo = oro(g, 1)
        declarar_silencio(g, fuente, ambito="oros_oponentes")
        self.assertTrue(C.silenciada(g, objetivo))
        g.state.mover(fuente, Zone.CEMENTERIO, razon="test")
        self.assertFalse(C.silenciada(g, objetivo))

    def test_condicion_de_la_continua_malleus_solo_en_reserva(self):
        g = partida(323)
        mal = oro(g, 0, Zone.RESERVA_ORO)
        g.state.agregar_efecto_temporal(
            mal, EFECTO_NOMBRE_ELEGIDO, fuente=mal.uid,
            expiracion=EXP_PERMANENTE, nombre="Nombre Falso")
        objetivo = aliado(g, 1)
        g.state.agregar_efecto_temporal(
            mal, EFECTO_NOMBRE_ELEGIDO, fuente=mal.uid,
            expiracion=EXP_PERMANENTE, nombre=g.state.nombre_de(objetivo))
        decl = C._Declaracion(
            clave="fixture:malleus", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "silencia"}], ambito="nombrada")
        decl.normalizar()
        g.continuas_declaradas[mal.def_id] = [decl]
        self.assertTrue(C.silenciada(g, objetivo))
        g.state.mover(mal, Zone.ORO_PAGADO, razon="test")
        self.assertFalse(C.silenciada(g, objetivo))
        g.state.mover(mal, Zone.RESERVA_ORO, razon="test")
        self.assertTrue(C.silenciada(g, objetivo))

    def test_q5_la_continua_nombrada_solo_silencia_cartas_en_juego(self):
        """ECL-013 Q5: Malleus no alcanza a la mano ni al Cementerio."""
        g = partida(326)
        mal = oro(g, 0, Zone.RESERVA_ORO)
        objetivo = aliado(g, 1)
        nombre = g.state.nombre_de(objetivo)
        g.state.agregar_efecto_temporal(
            mal, EFECTO_NOMBRE_ELEGIDO, fuente=mal.uid,
            expiracion=EXP_PERMANENTE, nombre=nombre)
        decl = C._Declaracion(
            clave="fixture:malleus", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "silencia"}], ambito="nombrada")
        decl.normalizar()
        g.continuas_declaradas[mal.def_id] = [decl]
        en_mano = colocar(g, 1, DB.get(objetivo.def_id).numero, Zone.MANO)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertFalse(C.silenciada(g, en_mano))

    def test_nombre_silenciado_alicia_en_todas_las_zonas_y_sobrevive_a_su_silencio(self):
        g = partida(324)
        alicia = aliado(g, 0)
        objetivo = aliado(g, 1)
        nombre = g.state.nombre_de(objetivo)
        en_mano = colocar(g, 1, DB.get(objetivo.def_id).numero, Zone.MANO)
        g.state.agregar_efecto_temporal(
            alicia, EFECTO_SILENCIO_NOMBRE, fuente=alicia.uid,
            expiracion=EXP_PERMANENTE, nombre=nombre)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertTrue(C.silenciada(g, en_mano))      # «en todas las Zonas»
        g.state.silenciar(alicia)                      # ECL-008 §B: efecto de ETB
        self.assertTrue(C.silenciada(g, objetivo))
        g.state.mover(alicia, Zone.CEMENTERIO, razon="test")
        self.assertFalse(C.silenciada(g, objetivo))
        self.assertFalse(C.silenciada(g, en_mano))

    def test_no_puede_perder_su_habilidad(self):
        """#046: protegida frente al efecto de instancia y al continuo."""
        g = partida(325)
        libro = oro(g, 0, Zone.RESERVA_ORO)
        decl = C._Declaracion(
            clave="fixture:libro", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente")
        decl.normalizar()
        g.continuas_declaradas[libro.def_id] = [decl]
        fuente = aliado(g, 1)
        declarar_silencio(g, fuente, ambito="oros_oponentes")
        r = E.aplicar(g, ["perder_habilidad"], 1, carta=libro.uid)
        self.assertFalse(r["errores"])
        self.assertFalse(C.silenciada(g, libro))
        self.assertEqual(libro.efectos_temporales, [])
        # fuera de la Reserva ya no esta protegida
        g.state.mover(libro, Zone.ORO_PAGADO, razon="test")
        self.assertTrue(C.silenciada(g, libro))

    # -- DAR 7.7 ---------------------------------------------------------
    def _bucle(self, seed):
        """Ejemplo de DAR 7.7: A (Aliado coste 1), O (Oro) y C (Aliado coste 3).

        * A: «Los Aliados de coste 3 o mas pierden su habilidad».
        * O: «Si esta en tu Reserva, los Aliados de coste 1 pierden su
          habilidad».
        * C (el ultimo en entrar): «Los Oros oponentes pierden su habilidad».
        """
        g = partida(seed)
        a = aliado(g, 0, coste=1)
        o = oro(g, 1)
        c = aliado(g, 0, coste=3)
        declarar_silencio(g, a, ambito="aliados_todos",
                          filtro={"coste_min": 3})
        decl_o = C._Declaracion(
            clave="fixture:o", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "silencia"}], ambito="aliados_todos",
            filtro={"coste_igual": 1})
        decl_o.normalizar()
        g.continuas_declaradas[o.def_id] = [decl_o]
        declarar_silencio(g, c, ambito="oros_oponentes")
        for x in (a, o, c):              # orden de entrada: A, O, C
            g.state.asignar_orden_entrada(x)
        return g, a, o, c

    def test_dar_7_7_el_ultimo_en_entrar_no_cambia_el_estado_con_el_bucle(self):
        g, a, o, c = self._bucle(331)
        self.assertTrue(C.silenciada(g, a))       # O (activo) silencia a A
        self.assertFalse(C.silenciada(g, o))      # C no le quita la habilidad
        self.assertFalse(C.silenciada(g, c))      # A, silenciado, no actua

    def test_dar_7_7_sale_el_aliado_de_coste_1_y_c_empieza_a_silenciar_al_oro(self):
        g, a, o, c = self._bucle(332)
        g.state.mover(a, Zone.CEMENTERIO, razon="test")
        self.assertTrue(C.silenciada(g, o))
        self.assertFalse(C.silenciada(g, c))

    def test_dar_7_7_sale_el_oro_y_a_silencia_a_c(self):
        g, a, o, c = self._bucle(333)
        g.state.mover(o, Zone.CEMENTERIO, razon="test")
        self.assertTrue(C.silenciada(g, c))
        self.assertFalse(C.silenciada(g, a))

    def test_dar_7_7_el_orden_de_entrada_decide(self):
        """Si la ultima en entrar es A, es A quien no cambia el estado."""
        g, a, o, c = self._bucle(334)
        g.state.asignar_orden_entrada(a)         # A "entra" la ultima
        self.assertFalse(C.silenciada(g, a))      # O queda sin efecto util:
        self.assertTrue(C.silenciada(g, o))       # C silencia a O
        self.assertFalse(C.silenciada(g, c))      # A no actua sobre C

    def test_q2_moverse_dentro_del_juego_no_cambia_el_orden_de_entrada(self):
        """ECL-013 Q2: declarar atacante al Aliado de coste 1 no lo hace «el ultimo»."""
        g, a, o, c = self._bucle(337)
        g.state.mover(a, Zone.LINEA_ATAQUE, razon="atacante")
        self.assertTrue(C.silenciada(g, a))
        self.assertFalse(C.silenciada(g, o))
        self.assertFalse(C.silenciada(g, c))

    def test_q2_entrar_desde_fuera_del_juego_asigna_un_orden_nuevo(self):
        g, a, o, c = self._bucle(338)
        orden_a = a.orden_entrada
        g.state.mover(a, Zone.MANO, razon="test")
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="test")
        self.assertGreater(a.orden_entrada, orden_a)
        self.assertGreater(a.orden_entrada, c.orden_entrada)
        # ahora A es la ultima: su silencio sobre C no cuenta
        self.assertFalse(C.silenciada(g, a))
        self.assertTrue(C.silenciada(g, o))

    def test_dos_cartas_que_se_silencian_mutuamente_gana_la_mas_antigua(self):
        g = partida(335)
        x = aliado(g, 0)
        y = aliado(g, 1)
        declarar_silencio(g, x, ambito="aliados_oponentes")
        declarar_silencio(g, y, ambito="aliados_oponentes")
        g.state.asignar_orden_entrada(x)
        g.state.asignar_orden_entrada(y)
        self.assertFalse(C.silenciada(g, x))
        self.assertTrue(C.silenciada(g, y))

    def test_consultas_de_silencio_son_puras_incluso_con_bucle(self):
        g, a, o, c = self._bucle(336)
        antes = foto(g)
        for x in (a, o, c):
            C.silenciada(g, x)
            C.puede_activar_habilidades(g, x)
            C.puede_disparar_habilidades(g, x)
            C.keywords_con_auras(g, x)
        self.assertEqual(foto(g), antes)

    # -- entra sin habilidad ----------------------------------------------
    def test_entra_sin_habilidad_no_captura_su_etb_y_expira_en_su_proximo_turno(self):
        g = partida(341)
        g.primer_turno = False
        lilith = colocar(g, 0, 91, Zone.MANO)               # Aliado, ETB robar 1
        relleno_castillo = [colocar(g, 0, 91, Zone.CASTILLO) for _ in range(3)]
        g.state.registrar_entrada_sin_habilidad(
            controlador=0, tipos=(CardType.ALIADO, CardType.TOTEM),
            fuente=None, jugador=0)
        mano_antes = len(g.state.jugadores[0].mano)
        jugar_desde_mano(g, lilith)
        self.assertIs(lilith.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, lilith))
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes - 1,
                         "el ETB silenciado no roba")
        self.assertEqual(g.state.entradas_sin_habilidad, [])
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(C.silenciada(g, lilith))
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(C.silenciada(g, lilith))

    def test_entra_sin_habilidad_solo_el_proximo_y_solo_del_controlador(self):
        g = partida(342)
        g.state.registrar_entrada_sin_habilidad(
            controlador=1, tipos=(CardType.ALIADO,), fuente=None, jugador=1)
        propio = colocar(g, 0, 91, Zone.MANO)
        rival1 = colocar(g, 1, 91, Zone.MANO)
        rival2 = colocar(g, 1, 91, Zone.MANO)
        g.state.mover(propio, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(C.silenciada(g, propio))
        g.state.mover(rival1, Zone.LINEA_DEFENSA, razon="test")
        g.state.mover(rival2, Zone.LINEA_DEFENSA, razon="test")
        self.assertTrue(C.silenciada(g, rival1))
        self.assertFalse(C.silenciada(g, rival2))

    def test_q3_dos_reemplazos_pendientes_los_consume_la_misma_carta(self):
        g = partida(344)
        for _ in range(2):
            g.state.registrar_entrada_sin_habilidad(
                controlador=1, tipos=(CardType.ALIADO, CardType.TOTEM),
                fuente=None, jugador=1)
        r1 = colocar(g, 1, 91, Zone.MANO)
        r2 = colocar(g, 1, 91, Zone.MANO)
        g.state.mover(r1, Zone.LINEA_DEFENSA, razon="test")
        self.assertEqual(g.state.entradas_sin_habilidad, [])
        self.assertTrue(C.silenciada(g, r1))
        g.state.mover(r2, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(C.silenciada(g, r2))

    def test_q3_cuenta_el_tipo_con_que_entra_y_el_resto_sigue_pendiente(self):
        g = partida(345)
        g.state.registrar_entrada_sin_habilidad(
            controlador=1, tipos=(CardType.ALIADO,), fuente=None, jugador=1)
        g.state.registrar_entrada_sin_habilidad(
            controlador=1, tipos=(CardType.ALIADO, CardType.TOTEM),
            fuente=None, jugador=1)
        tot = colocar(g, 1, definicion_libre(g, CardType.TOTEM).numero,
                      Zone.MANO)
        g.state.mover(tot, Zone.LINEA_APOYO, razon="test")
        self.assertTrue(C.silenciada(g, tot))
        self.assertEqual(len(g.state.entradas_sin_habilidad), 1)

    def test_q3_si_es_inmune_el_efecto_se_agota_sin_silenciar(self):
        g = partida(346)
        g.state.registrar_entrada_sin_habilidad(
            controlador=1, tipos=(CardType.ALIADO,), fuente=None, jugador=1)
        g.puede_ser_afectado = lambda inst, fuente, **kw: (False, "inmune")
        r = colocar(g, 1, 91, Zone.MANO)
        g.state.mover(r, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(C.silenciada(g, r))
        self.assertEqual(g.state.entradas_sin_habilidad, [])

    def test_entra_sin_habilidad_no_aplica_a_un_tipo_ajeno(self):
        g = partida(343)
        g.state.registrar_entrada_sin_habilidad(
            controlador=1, tipos=(CardType.ALIADO, CardType.TOTEM),
            fuente=None, jugador=1)
        o = colocar(g, 1, next(d.numero for d in DB.by_type(CardType.ORO)),
                    Zone.MANO)
        g.state.mover(o, Zone.RESERVA_ORO, razon="test")
        self.assertFalse(C.silenciada(g, o))
        self.assertEqual(len(g.state.entradas_sin_habilidad), 1)


# ---------------------------------------------------------------------------
# Criterios provisionales canonizados (CP-047 a CP-050)
# ---------------------------------------------------------------------------
def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


class CriteriosProvisionales(unittest.TestCase):
    def test_cp047_una_vez_por_resolucion_que_deja_a_alguien_sin_habilidad(self):
        g = partida(351)
        a = aliado(g, 0)
        b = aliado(g, 1)
        E.aplicar(g, ["perder_habilidad"], 0, carta=a.uid)
        avisos = cp(g, "CP-047")
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0].datos.get("escenario"),
                         "PERDER-HABILIDAD-CAJA-COMPLETA-NO-REVIERTE-LO-RESUELTO")
        self.assertTrue(avisos[0].datos.get("solo_auditoria"))
        E.aplicar(g, ["perder_habilidad"], 0, carta=b.uid, copias=True)
        self.assertEqual(len(cp(g, "CP-047")), 2)

    def test_cp047_no_se_emite_sin_candidatas_ni_desde_consultas(self):
        g = partida(352)
        E.aplicar(g, ["perder_habilidad"], 0, filtro="no_oro")   # sin cartas en juego
        a = aliado(g, 0)
        g.state.silenciar(a)                      # efecto directo: no es una resolucion
        C.silenciada(g, a)
        C.puede_activar_habilidades(g, a)
        g.acciones_legales(0)
        self.assertEqual(cp(g, "CP-047"), [])

    def test_cp048_el_negativo_prevalece_cuando_la_proteccion_bloquea_el_silencio(self):
        g = partida(353)
        libro = oro(g, 0, Zone.RESERVA_ORO)
        decl = C._Declaracion(
            clave="fixture:libro", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente")
        decl.normalizar()
        g.continuas_declaradas[libro.def_id] = [decl]
        E.aplicar(g, ["perder_habilidad"], 1, carta=libro.uid)
        avisos = cp(g, "CP-048")
        self.assertEqual(len(avisos), 1)
        self.assertEqual(
            avisos[0].datos.get("escenario"),
            "NEGATIVO-PREVALECE-NO-PUEDE-PERDER-SU-HABILIDAD")
        self.assertEqual(cp(g, "CP-047"), [], "nadie quedo sin habilidad")
        C.silenciada(g, libro)
        self.assertEqual(len(cp(g, "CP-048")), 1, "las consultas no emiten")

    def test_cp049_entra_sin_habilidad_se_aplica_antes_de_capturar_el_etb(self):
        g = partida(354)
        g.state.registrar_entrada_sin_habilidad(
            controlador=1, tipos=(CardType.ALIADO,), fuente=None, jugador=1)
        ajeno = colocar(g, 0, 91, Zone.MANO)
        g.state.mover(ajeno, Zone.LINEA_DEFENSA, razon="test")
        self.assertEqual(cp(g, "CP-049"), [], "otro controlador: no se aplica")
        rival = colocar(g, 1, 91, Zone.MANO)
        g.state.mover(rival, Zone.LINEA_DEFENSA, razon="test")
        avisos = cp(g, "CP-049")
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0].datos.get("escenario"),
                         "ENTRA-SIN-HABILIDAD-ANTES-DE-CAPTURAR-SU-ETB")
        self.assertTrue(avisos[0].datos.get("solo_auditoria"))

    def test_cp050_nombrar_silencio_es_un_efecto_de_etb_con_duracion(self):
        g = partida(355)
        alicia = aliado(g, 0)
        E.aplicar(g, ["nombrar"], 0, efecto="silencio", nombre="Tetramorfo",
                  fuente=alicia)
        avisos = cp(g, "CP-050")
        self.assertEqual(len(avisos), 1)
        self.assertEqual(
            avisos[0].datos.get("escenario"),
            "NOMBRAR-SILENCIO-EFECTO-DE-ETB-CON-DURACION-NO-CONTINUA")
        # Malleus (continua condicionada): solo guarda el nombre, sin aviso.
        mal = oro(g, 0)
        E.aplicar(g, ["nombrar"], 0, efecto="elegido", nombre="Tetramorfo",
                  fuente=mal)
        self.assertEqual(len(cp(g, "CP-050")), 1)


if __name__ == "__main__":
    unittest.main()
