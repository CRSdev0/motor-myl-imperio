"""F3 etapa 7B: conversion con habilidad concedida (ECL-008 D1/D4, CP-075).

``convertir`` admite ``habilidad``: una habilidad con texto propio (activadas,
disparadas, continuas, restricciones, palabras clave) que se AÑADE a la caja de
texto de la carta convertida y funciona por las rutas comunes. Dura lo que la
conversion, se purga al salir del juego (ECL-008 P1), respeta el silencio y la
proteccion «no puede perder su habilidad». Fixtures sobre definiciones reales
(#151, #152, #143, #288/#289 como escenarios): no se toca ``datos/programas/``.
"""
from __future__ import annotations

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, Zone, colocar, eventos, partida, relleno,
)
from test_cartas_F3_agrupar_exhumar import (  # noqa: E402
    a_fase_final, montar_turno, responder,
)
from test_cartas_F3_silenciar import activar, pasar  # noqa: E402
from test_continuas_ampliadas import aliado  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_CONVERSION, EXP_FIN_TURNO, keywords_efectivas,
)
from myl.engine.efectos import ErrorDeEfecto, convertir  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402

ACTIVADA_ROBAR = {
    "clave": "activada:concedida_robar", "texto": "Roba una carta.",
    "una_vez_por_turno": True, "momentos": ["vigilia_propia"],
    "programa": [{"v": "robar", "params": {"n": 1}}],
}
FASE_FINAL_ROBAR = {
    "evento": "fase_final", "turno": "propio",
    "clave": "fase_final:concedida_robar", "op": "secuencia",
    "pasos": [{"v": "robar", "params": {"n": 1}}],
}


def h_activada():
    return {"activadas": [copy.deepcopy(ACTIVADA_ROBAR)]}


def h_fase_final():
    return {"programa": [copy.deepcopy(FASE_FINAL_ROBAR)]}


def robos(g, jugador=0):
    """Robos del jugador que NO son el robo ordinario del turno."""
    return [e for e in eventos(g, "robar") if e.jugador == jugador
            and e.datos.get("tp") != "ROBAR_Y_LIMITE"]


def cp075(g):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == "CP-075"]


def azi_oro_pagado(g, habilidad, duracion="proximo_turno", numero=151):
    """#151 Azi Demoniaco convertido en Oro con ``habilidad`` y en Oro Pagado."""
    azi = colocar(g, 0, numero, Zone.LINEA_DEFENSA)
    convertir(g, 0, carta=azi.uid, a="oro", duracion=duracion,
              habilidad=habilidad, zona="oro_pagado", fuente=azi)
    return azi


class Keywords(unittest.TestCase):
    def test_keyword_concedida_dura_la_conversion(self):
        g = montar_turno(7101)
        al = aliado(g, 0)
        self.assertFalse(g.es_indesterrable(al))
        convertir(g, 0, carta=al.uid, a="totem", duracion="proximo_turno",
                  habilidad={"keywords": ["Indesterrable"]})
        self.assertTrue(keywords_efectivas(al) & KW_INDESTERRABLE)
        self.assertTrue(g.es_indesterrable(al))
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertFalse(g.es_indesterrable(al))
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)

    def test_keyword_concedida_se_pierde_con_el_silencio_y_vuelve(self):
        g = montar_turno(7102)
        al = aliado(g, 0)
        convertir(g, 0, carta=al.uid, a="totem", duracion="permanente",
                  habilidad={"keywords": ["Indesterrable"]})
        efecto = g.state.silenciar(al)
        self.assertFalse(g.es_indesterrable(al))
        al.efectos_temporales.remove(efecto)
        self.assertTrue(g.es_indesterrable(al))

    def test_keyword_desconocida_se_rechaza_sin_cambios(self):
        g = montar_turno(7103)
        al = aliado(g, 0)
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="totem",
                      habilidad={"keywords": ["Volar"]})
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        self.assertEqual(al.efectos_temporales, [])


class Activadas(unittest.TestCase):
    def _convertida(self, seed, duracion="proximo_turno"):
        g = montar_turno(seed)
        al = aliado(g, 0)
        convertir(g, 0, carta=al.uid, a="totem", duracion=duracion,
                  habilidad=h_activada())
        return g, al

    def test_activada_concedida_se_ofrece_y_resuelve_por_la_ruta_comun(self):
        g, al = self._convertida(7110)
        acc = activar(g, al)
        self.assertEqual(len(acc), 1)
        antes = len(robos(g))
        g.aplicar(acc[0])
        pasar(g)
        self.assertEqual(len(robos(g)), antes + 1)
        self.assertEqual(activar(g, al), [], "una vez por turno")

    def test_sin_conversion_no_hay_activada(self):
        g = montar_turno(7111)
        al = aliado(g, 0)
        self.assertEqual(activar(g, al), [])

    def test_activada_concedida_expira_con_la_conversion(self):
        g, al = self._convertida(7112)
        self.assertTrue(activar(g, al))
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(activar(g, al), [])

    def test_activada_concedida_no_se_ofrece_si_pierde_la_habilidad(self):
        g, al = self._convertida(7113, duracion="permanente")
        efecto = g.state.silenciar(al)
        self.assertEqual(activar(g, al), [])
        al.efectos_temporales.remove(efecto)
        self.assertTrue(activar(g, al))

    def test_proteccion_no_puede_perder_su_habilidad_conserva_la_activada(self):
        g, al = self._convertida(7114, duracion="permanente")
        proteccion = C._Declaracion(
            clave="fixture:protegida", texto="fixture", condiciones=[],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente")
        proteccion.normalizar()
        g.continuas_declaradas[al.def_id] = [proteccion]
        g.state.silenciar(al)
        self.assertTrue(C.protegida(g, al))
        self.assertTrue(activar(g, al))

    def test_la_habilidad_se_anade_a_la_impresa(self):
        g = montar_turno(7115)
        al = aliado(g, 0)
        impresa = {"clave": "activada:impresa", "texto": "x",
                   "una_vez_por_turno": True, "momentos": ["vigilia_propia"],
                   "programa": [{"v": "robar", "params": {"n": 1}}]}
        g.habilidades[al.def_id] = {"nombre": "fixture", "activadas": [impresa]}
        self.assertEqual(len(activar(g, al)), 1)
        convertir(g, 0, carta=al.uid, a="totem", habilidad=h_activada())
        self.assertEqual(len(activar(g, al)), 2)
        self.assertEqual(g.habilidades[al.def_id]["activadas"], [impresa])

    def test_la_activada_impresa_gana_si_repite_clave(self):
        g = montar_turno(7116)
        al = aliado(g, 0)
        impresa = dict(ACTIVADA_ROBAR, texto="impresa")
        g.habilidades[al.def_id] = {"nombre": "fixture", "activadas": [impresa]}
        convertir(g, 0, carta=al.uid, a="totem", habilidad=h_activada())
        self.assertEqual(len(activar(g, al)), 1)

    def test_salir_del_juego_purga_la_activada(self):
        g, al = self._convertida(7117, duracion="permanente")
        self.assertTrue(al.conversion.concedida)
        g.state.mover(al, Zone.CEMENTERIO, razon="fixture")
        self.assertIsNone(al.conversion)
        self.assertEqual(g.entrada_concedida(al), {})
        g.state.mover(al, Zone.LINEA_DEFENSA, razon="fixture_entra",
                      controlador=0)
        self.assertEqual(activar(g, al), [])
        self.assertEqual(g.entrada_concedida(al), {})

    def test_cambio_de_copia_dentro_del_juego_conserva_la_activada(self):
        """ECL-008 P1: moverse dentro del juego no purga los efectos."""
        g, al = self._convertida(7118, duracion="permanente")
        g.state.mover(al, Zone.LINEA_APOYO, razon="fixture_interna",
                      controlador=0)
        self.assertEqual(len(activar(g, al)), 1)


class Disparadas(unittest.TestCase):
    def test_fase_final_concedida_dispara_y_azi_va_a_oro_pagado(self):
        """Escenario #151: Oro Pagado con una disparada de Fase Final."""
        g = montar_turno(7120)
        azi = azi_oro_pagado(g, h_fase_final())
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ORO)
        self.assertIs(azi.zona, Zone.ORO_PAGADO)
        a_fase_final(g)
        responder(g)
        self.assertEqual(len(robos(g)), 1)

    def test_fase_final_concedida_no_dispara_tras_expirar(self):
        g = montar_turno(7121)
        azi = azi_oro_pagado(g, h_fase_final())
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(g.entrada_concedida(azi), {})
        self.assertEqual(
            [d for d in g.registro.de(azi.uid)
             if d.clave == FASE_FINAL_ROBAR["clave"]], [])
        a_fase_final(g)
        responder(g)
        self.assertEqual(robos(g), [])

    def test_fase_final_concedida_no_dispara_si_la_carta_esta_silenciada(self):
        g = montar_turno(7122)
        azi_oro_pagado(g, h_fase_final())
        azi = next(c for c in g.state.jugadores[0].oro_pagado
                   if c.def_id >= 0)
        g.state.silenciar(azi)
        a_fase_final(g)
        responder(g)
        self.assertEqual(robos(g), [])

    def test_fase_final_concedida_no_dispara_si_salio_del_juego(self):
        g = montar_turno(7123)
        azi = azi_oro_pagado(g, h_fase_final(), duracion="permanente")
        g.state.mover(azi, Zone.CEMENTERIO, razon="fixture")
        a_fase_final(g)
        responder(g)
        self.assertEqual(robos(g), [])

    def test_fase_final_concedida_solo_en_mi_fase_final(self):
        g = montar_turno(7124)
        azi_oro_pagado(g, h_fase_final(), duracion="permanente")
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        a_fase_final(g)
        responder(g)
        self.assertEqual(robos(g, 0), [])

    def test_permanente_dispara_en_cada_fase_final(self):
        g = montar_turno(7125)
        azi_oro_pagado(g, h_fase_final(), duracion="permanente")
        a_fase_final(g)
        responder(g)
        self.assertEqual(len(robos(g)), 1)

    def test_etb_no_se_concede(self):
        g = montar_turno(7126)
        al = aliado(g, 0)
        etb = {"evento": "etb", "clave": "etb:x", "op": "secuencia",
               "pasos": [{"v": "robar", "params": {"n": 1}}]}
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="totem", habilidad={"programa": [etb]})
        self.assertEqual(al.efectos_temporales, [])
        self.assertEqual(eventos(g, "convertir"), [])


class ContinuasYRestricciones(unittest.TestCase):
    def test_continua_concedida_da_fuerza_mientras_dure(self):
        """Escenario #152: «Tus demás Aliados ganan 1 de Fuerza» concedido."""
        g = montar_turno(7130)
        otro = aliado(g, 0)
        fuente = aliado(g, 0)
        base = g.fuerza_efectiva(otro)
        cont = {"clave": "cont:concedida_fuerza", "texto": "+1",
                "ambito": "aliados_propios", "excluye_fuente": True,
                "efectos": [{"tipo": "fuerza", "valor": 1}]}
        convertir(g, 0, carta=fuente.uid, a="mismo_tipo",
                  duracion="proximo_turno", habilidad={"continuas": [cont]})
        self.assertEqual(g.fuerza_efectiva(otro), base + 1)
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(g.fuerza_efectiva(otro), base)

    def test_continua_concedida_se_suprime_con_el_silencio(self):
        g = montar_turno(7131)
        otro = aliado(g, 0)
        fuente = aliado(g, 0)
        base = g.fuerza_efectiva(otro)
        cont = {"clave": "cont:concedida_fuerza", "texto": "+1",
                "ambito": "aliados_propios", "excluye_fuente": True,
                "efectos": [{"tipo": "fuerza", "valor": 1}]}
        convertir(g, 0, carta=fuente.uid, a="mismo_tipo", duracion="permanente",
                  habilidad={"continuas": [cont]})
        efecto = g.state.silenciar(fuente)
        self.assertEqual(g.fuerza_efectiva(otro), base)
        fuente.efectos_temporales.remove(efecto)
        self.assertEqual(g.fuerza_efectiva(otro), base + 1)

    def test_restriccion_concedida_actua_y_expira(self):
        g = montar_turno(7132)
        fuente = aliado(g, 0)
        restr = {"clave": "restr:concedida_sin_oro", "texto": "No oro",
                 "prohibe": "generar_oro", "alcance": "ambos"}
        convertir(g, 0, carta=fuente.uid, a="mismo_tipo",
                  duracion="proximo_turno", habilidad={"restricciones": [restr]})
        self.assertTrue(C.restricciones_activas(g))
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(C.restricciones_activas(g), [])

    def test_silenciar_o_proteger_no_se_concede(self):
        g = montar_turno(7133)
        fuente = aliado(g, 0)
        for efecto in ({"tipo": "no_pierde_habilidad"},):
            cont = {"clave": "cont:p", "texto": "x", "ambito": "fuente",
                    "efectos": [efecto]}
            with self.assertRaises(ErrorDeEfecto):
                convertir(g, 0, carta=fuente.uid, a="mismo_tipo",
                          habilidad={"continuas": [cont]})
        self.assertEqual(fuente.efectos_temporales, [])


class ParametrosYCatalogo(unittest.TestCase):
    def test_habilidad_por_nombre_lee_concedidas_de_la_carta_que_convierte(self):
        g = montar_turno(7140)
        fuente = aliado(g, 0)
        objetivo = aliado(g, 1)
        g.habilidades[fuente.def_id] = {
            "nombre": "fixture", "concedidas": {"robar": h_activada()}}
        convertir(g, 0, carta=objetivo.uid, a="totem", habilidad="robar",
                  fuente=fuente)
        self.assertEqual(
            [d["clave"] for d in g.entrada_concedida(objetivo)["activadas"]],
            [ACTIVADA_ROBAR["clave"]])

    def test_habilidad_por_nombre_inexistente_o_sin_fuente(self):
        g = montar_turno(7141)
        fuente = aliado(g, 0)
        objetivo = aliado(g, 1)
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=objetivo.uid, a="totem", habilidad="x")
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=objetivo.uid, a="totem", habilidad="x",
                      fuente=fuente)

    def test_concedidas_invalidas_del_catalogo_fallan_al_cargar(self):
        from myl.engine.game import Game, GameError
        g = montar_turno(7142)
        fuente = aliado(g, 0)
        g.habilidades[fuente.def_id] = {
            "concedidas": {"mala": {"programa": [{
                "evento": "etb", "clave": "etb:mala"}]}}}
        with self.assertRaises(ErrorDeEfecto):
            from myl.engine.efectos import _validar_habilidad_concedida
            _validar_habilidad_concedida(
                None, g.habilidades[fuente.def_id]["concedidas"]["mala"])
        self.assertTrue(Game and GameError)

    def test_no_puede_ser_sin_habilidad_y_conceder(self):
        g = montar_turno(7143)
        al = aliado(g, 0)
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="totem", sin_habilidad=True,
                      habilidad=h_activada())

    def test_respuesta_y_claves_ajenas_se_rechazan(self):
        g = montar_turno(7144)
        al = aliado(g, 0)
        resp = dict(ACTIVADA_ROBAR, respuesta={"categoria": "anular"})
        for h in ({"activadas": [resp]}, {"activadas": [{"programa": []}]},
                  {"magia": []}, {}, {"texto": "solo texto"}):
            with self.assertRaises(ErrorDeEfecto, msg=repr(h)):
                convertir(g, 0, carta=al.uid, a="totem", habilidad=h)
        self.assertEqual(al.efectos_temporales, [])

    def test_zona_oro_pagado_requiere_oro(self):
        g = montar_turno(7145)
        al = aliado(g, 0)
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="totem", zona="oro_pagado")
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="oro", zona="mano")

    def test_zona_oro_pagado_sin_habilidad_concedida(self):
        """#151: «ponlo en tu Oro Pagado» conserva el turno de entrada."""
        g = montar_turno(7146)
        azi = colocar(g, 0, 151, Zone.LINEA_DEFENSA)
        azi.turno_entrada_juego = 3
        convertir(g, 0, carta=azi.uid, a="oro", zona="oro_pagado",
                  duracion="proximo_turno")
        self.assertIs(azi.zona, Zone.ORO_PAGADO)
        self.assertEqual(azi.turno_entrada_juego, 3)
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertIs(azi.zona, Zone.LINEA_DEFENSA)

    def test_misma_concesion_dos_veces_no_cambia_nada(self):
        g = montar_turno(7147)
        al = aliado(g, 0)
        convertir(g, 0, carta=al.uid, a="totem", habilidad=h_activada())
        n = len(eventos(g, "convertir"))
        convertir(g, 0, carta=al.uid, a="totem", habilidad=h_activada())
        self.assertEqual(len(eventos(g, "convertir")), n)
        self.assertEqual(len(eventos(g, "convertir_omitida")), 1)
        self.assertEqual(len(activar(g, al)), 1)

    def test_dos_conversiones_cada_concesion_dura_la_suya(self):
        """DUDA anotada: una conversion posterior no retira la concesion de la
        anterior; cada una dura lo que su conversion."""
        g = montar_turno(7148)
        al = aliado(g, 0)
        convertir(g, 0, carta=al.uid, a="totem", duracion="permanente",
                  habilidad={"keywords": ["Indesterrable"]})
        convertir(g, 0, carta=al.uid, a="aliado", duracion="proximo_turno",
                  habilidad=h_activada())
        self.assertTrue(g.es_indesterrable(al))
        self.assertEqual(len(activar(g, al)), 1)
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(activar(g, al), [])
        self.assertTrue(g.es_indesterrable(al))

    def test_la_definicion_impresa_no_se_muta(self):
        g = montar_turno(7149)
        al = aliado(g, 0)
        antes = copy.deepcopy(g.habilidades.get(al.def_id))
        d = DB.get(al.def_id)
        habilidad_impresa = d.habilidad
        convertir(g, 0, carta=al.uid, a="totem", habilidad=h_activada())
        self.assertEqual(g.habilidades.get(al.def_id), antes)
        self.assertEqual(DB.get(al.def_id).habilidad, habilidad_impresa)


class Criterio(unittest.TestCase):
    def test_cp075_una_aplicacion_solo_auditoria(self):
        g = montar_turno(7150)
        a1, a2 = aliado(g, 0), aliado(g, 0)
        convertir(g, 0, n=2, filtro="aliado", de="propio", a="totem",
                  habilidad=h_activada())
        self.assertEqual(len(cp075(g)), 1)
        for e in cp075(g):
            self.assertFalse(e.destinatarios_privados)
        for vista in (g.eventos_publicos(), g.eventos_para(0),
                      g.eventos_para(1)):
            self.assertFalse(any(
                e["tipo"] == "criterio_provisional_aplicado"
                and e.get("criterio") == "CP-075" for e in vista))
        self.assertTrue(a1.conversion.concedida and a2.conversion.concedida)

    def test_sin_concesion_no_hay_cp075(self):
        g = montar_turno(7151)
        al = aliado(g, 0)
        convertir(g, 0, carta=al.uid, a="totem")
        self.assertEqual(cp075(g), [])

    def test_consultas_puras(self):
        g = montar_turno(7152)
        al = aliado(g, 0)
        convertir(g, 0, carta=al.uid, a="totem", habilidad=h_activada())
        n = len(g.state.log.events)
        estado = g.state.rng_estado if hasattr(g.state, "rng_estado") else None
        g.acciones_legales(0)
        g.entrada_concedida(al)
        C.restricciones_activas(g)
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(estado, getattr(g.state, "rng_estado", None))


class EscenariosDeCartas(unittest.TestCase):
    """Textos reales de #151, #152, #288 y #289 (lectura en la base)."""

    def test_c288_indesterrable_y_activada_concedidas_a_hasta_dos_cartas(self):
        """#288: «ganan la habilidad “Indesterrable. Una vez por turno, …”»:
        palabra clave + activada, permanentes, a cada carta convertida en Tótem."""
        g = montar_turno(7160)
        a1, a2 = aliado(g, 0), aliado(g, 0)
        h = {"keywords": ["Indesterrable"],
             "activadas": [copy.deepcopy(ACTIVADA_ROBAR)]}
        convertir(g, 0, n=2, filtro="aliado", de="propio", a="totem",
                  habilidad=h)
        for c in (a1, a2):
            self.assertIs(g.state.tipo_efectivo(c), CardType.TOTEM)
            self.assertTrue(g.es_indesterrable(c))
            self.assertEqual(len(activar(g, c)), 1)

    def test_c289_disparada_de_comienzo_de_vigilia_concedida_a_carta_oponente(self):
        """#289: una carta OPONENTE gana «Al comienzo de tu Vigilia, tu oponente
        Roba una carta». «Tu» es de quien controla la carta convertida."""
        g = montar_turno(7161)
        rival = aliado(g, 1)
        trig = {"evento": "comienzo_vigilia", "turno": "propio",
                "clave": "comienzo_vigilia:concedida_oponente_roba",
                "op": "secuencia",
                "pasos": [{"v": "robar", "params": {"n": 1, "a": "rival"}}]}
        convertir(g, 0, carta=rival.uid, a="totem", habilidad={"programa": [trig]})
        self.assertIs(g.state.tipo_efectivo(rival), CardType.TOTEM)
        self.assertEqual(
            [d.evento for d in g.registro.de(rival.uid)], ["comienzo_vigilia"])
        self.assertEqual(rival.controller, 1)

    def test_c152_azi_del_abismo_con_continua_concedida_expira_y_recupera(self):
        g = montar_turno(7162)
        otro = aliado(g, 0)
        azi = colocar(g, 0, 152, Zone.LINEA_DEFENSA)
        cont = {"clave": "cont:azi_abismo_reduce", "texto": "reduce",
                "ambito": "fuente", "efectos": [{"tipo": "fuerza", "valor": 0}]}
        convertir(g, 0, carta=azi.uid, a="oro", duracion="proximo_turno",
                  habilidad={"continuas": [cont]}, fuente=azi)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ORO)
        self.assertEqual(len(C.declaraciones_concedidas(azi, "continuas")), 1)
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ALIADO)
        self.assertEqual(C.declaraciones_concedidas(azi, "continuas"), [])
        self.assertEqual(g.fuerza_efectiva(azi), DB.get(azi.def_id).fuerza)
        self.assertIsNotNone(otro)


class FlujoDeActivadaConConcedidas(unittest.TestCase):
    """La carta que convierte declara el texto en ``concedidas`` y una activada
    con objetivo del Paso A lo concede: ruta comun de punta a punta."""

    def test_activada_con_objetivo_concede_una_habilidad_de_su_entrada(self):
        g = montar_turno(7170)
        fuente = aliado(g, 0)
        objetivo = aliado(g, 1)
        aliado(g, 1)
        g.habilidades[fuente.def_id] = {
            "nombre": "fixture",
            "concedidas": {"robar": h_activada()},
            "activadas": [{
                "clave": "activada:fixture_concede", "texto": "x",
                "momentos": ["vigilia_propia"], "una_vez_por_turno": True,
                "objetivos_declaracion": [{
                    "clave": "otro", "clase": "carta", "zonas": ["en_juego"],
                    "de": "rival", "filtro": "aliado", "n": 1, "minimo": 1}],
                "programa": [{"v": "convertir", "params": {
                    "carta": {"ref": "otro"}, "a": "totem",
                    "duracion": "proximo_turno", "habilidad": "robar"}}],
            }],
        }
        acc = activar(g, fuente)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertIn(objetivo.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        pasar(g)
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.TOTEM)
        self.assertEqual(
            [d["clave"] for d in g.entrada_concedida(objetivo)["activadas"]],
            [ACTIVADA_ROBAR["clave"]])
        self.assertTrue(cp075(g))
        # La concede quien convierte, la usa quien controla la carta (J1).
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        self.assertEqual(len(activar(g, objetivo, jugador=1)), 1)


if __name__ == "__main__":
    unittest.main()
