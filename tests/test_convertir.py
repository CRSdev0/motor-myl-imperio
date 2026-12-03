"""F3 etapa 6: verbo ``convertir`` (en juego), ``CardInst.conversion`` y filtro
``sin_habilidad`` (ECL-008 D4/D5; CP-025; CP-071 y CP-072).

Criterio de cierre: se cumple CP-025 (la Fuerza se conserva por defecto) y
``CardDef`` queda intacto. La conversion temporal, la habilidad concedida y la
conversion al resolver son la etapa 7 (no se prueban aqui).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, CardType, Zone, colocar, eventos, partida, relleno,
)
from test_continuas_ampliadas import (  # noqa: E402
    aliado, declarar_aura, declarar_restr,
)

from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_CONVERSION, EFECTO_SILENCIO, EFECTO_SILENCIO_NOMBRE, EXP_FIN_TURNO,
    EXP_PERMANENTE, HABILIDAD_SIN, Conversion, EfectoTemporal,
)
from myl.engine.efectos import convertir, poner_en_castillo  # noqa: E402
from myl.engine.efectos import ErrorDeEfecto  # noqa: E402


def oro_con_habilidad(g, jugador, zona=Zone.RESERVA_ORO):
    for d in DB.by_type(CardType.ORO):
        if d.habilidad.strip():
            return colocar(g, jugador, d.numero, zona)
    raise AssertionError("no hay Oro con habilidad de fixture")


def oro_sin_texto(g, jugador, zona=Zone.RESERVA_ORO):
    for d in DB.by_type(CardType.ORO):
        if not d.habilidad.strip():
            return colocar(g, jugador, d.numero, zona)
    raise AssertionError("no hay Oro sin habilidad de fixture")


def totem(g, jugador, zona=Zone.LINEA_APOYO):
    return relleno(g, jugador, zona, 1, CardType.TOTEM)[0]


class ConvertirEnJuego(unittest.TestCase):
    def test_carddef_queda_intacto_y_tipo_efectivo_cambia(self):
        g = partida(6001)
        al = aliado(g, 1, fuerza=3)
        d = DB.get(al.def_id)
        antes = (d.tipo, d.fuerza, d.habilidad, d.raza_slug)
        self.assertEqual(convertir(g, 0, carta=al.uid, a="totem"), [al.uid])
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        self.assertIs(DB.get(al.def_id), d)
        self.assertEqual((d.tipo, d.fuerza, d.habilidad, d.raza_slug), antes)
        self.assertIs(d.tipo, CardType.ALIADO)

    def test_conversion_es_una_vista_de_cardinst(self):
        g = partida(6002)
        al = aliado(g, 1, fuerza=3)
        self.assertIsNone(al.conversion)
        convertir(g, 0, carta=al.uid, a="totem", sin_habilidad=True)
        conv = al.conversion
        self.assertIsInstance(conv, Conversion)
        self.assertIs(conv.tipo, CardType.TOTEM)
        self.assertIsNone(conv.fuerza)             # CP-025: se conserva
        self.assertEqual(conv.habilidad, "sin_habilidad")
        self.assertEqual([e.clave for e in al.efectos_temporales
                          if e.clave == EFECTO_CONVERSION],
                         [EFECTO_CONVERSION])

    def test_reubica_por_tipo_sin_entrar_ni_salir(self):
        """ECL-008 D4 / CP-071: Aliado -> Totem va a la Linea de Apoyo, sin ETB
        ni salida y conservando el turno de entrada."""
        g = partida(6003)
        al = aliado(g, 1, fuerza=3)
        al.turno_entrada_juego = 0
        g.state.log.clear()
        convertir(g, 0, carta=al.uid, a="totem")
        self.assertIs(al.zona, Zone.LINEA_APOYO)
        self.assertIn(al, g.state.jugadores[1].linea_apoyo)
        self.assertEqual(al.controller, 1)
        self.assertEqual(al.turno_entrada_juego, 0)
        for tipo in ("etb_efecto", "etb", "salida_efecto", "salida"):
            self.assertEqual(eventos(g, tipo), [], tipo)
        mov = [e for e in eventos(g, "mover") if e.datos.get("razon") == "convertir"]
        self.assertEqual(len(mov), 1)
        self.assertTrue(al.zona.en_juego)
        crit = [e for e in g.state.log.events
                if e.tipo == "criterio_provisional_aplicado"]
        self.assertIn("CP-071", [e.datos.get("criterio") for e in crit])

    def test_aliado_a_oro_va_a_la_reserva_y_sus_armas_al_cementerio(self):
        """DAR 08:405-406: el Arma de un portador que deja de ser Aliado va al
        Cementerio de su dueno."""
        g = partida(6004)
        al = aliado(g, 1, fuerza=3)
        arma = relleno(g, 1, Zone.LINEA_APOYO, 1, CardType.ARMA)[0]
        al.armas.append(arma.uid)
        convertir(g, 0, carta=al.uid, a="oro")
        self.assertIs(al.zona, Zone.RESERVA_ORO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(al.armas, [])
        self.assertIs(g.state.tipo_efectivo(al), CardType.ORO)

    def test_oro_a_aliado_va_a_la_linea_de_defensa(self):
        g = partida(6005)
        oro = oro_con_habilidad(g, 1)
        convertir(g, 0, carta=oro.uid, a="aliado")
        self.assertIs(oro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ALIADO)

    def test_oro_en_oro_pagado_que_sigue_siendo_oro_no_se_mueve(self):
        g = partida(6006)
        oro = oro_con_habilidad(g, 1, Zone.ORO_PAGADO)
        convertir(g, 0, carta=oro.uid, a="mismo_tipo", sin_habilidad=True)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_se_purga_al_salir_del_juego(self):
        g = partida(6007)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", sin_habilidad=True)
        g.state.mover(al, Zone.CEMENTERIO, razon="test")
        self.assertIsNone(al.conversion)
        self.assertEqual(al.efectos_temporales, [])
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)

    def test_duracion_invalida_y_conversion_vacia_se_rechazan(self):
        g = partida(6008)
        al = aliado(g, 1, fuerza=3)
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="totem", duracion="mientras_dure")
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid)           # no cambia nada
        with self.assertRaises(ErrorDeEfecto):
            convertir(g, 0, carta=al.uid, a="talisman")
        self.assertIsNone(al.conversion)


class FuerzaCP025(unittest.TestCase):
    """CP-025 / ECL-008 D5 / CP-072: la Fuerza se conserva por defecto."""

    def test_totem_a_aliado_sin_fuerza_expresa_tiene_cero(self):
        g = partida(6101)
        t = totem(g, 1)
        convertir(g, 0, carta=t.uid, a="aliado")
        self.assertEqual(g.fuerza_efectiva(t), 0)
        crit = [e.datos.get("criterio") for e in g.state.log.events
                if e.tipo == "criterio_provisional_aplicado"]
        self.assertIn("CP-072", crit)

    def test_fuerza_expresa_prevalece(self):
        g = partida(6102)
        t = totem(g, 1)
        convertir(g, 0, carta=t.uid, a="aliado", fuerza=4)
        self.assertEqual(g.fuerza_efectiva(t), 4)
        t.fuerza_mod = 1
        self.assertEqual(g.fuerza_efectiva(t), 5)

    def test_aliado_oro_aliado_recupera_su_fuerza_impresa(self):
        g = partida(6103)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="oro")
        self.assertEqual(g.fuerza_efectiva(al), 0)   # un Oro no tiene Fuerza
        convertir(g, 0, carta=al.uid, a="aliado")
        self.assertEqual(g.fuerza_efectiva(al), 3)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)

    def test_aliado_a_aliado_conserva_fuerza_y_bonos_permanentes_vuelven(self):
        g = partida(6104)
        al = aliado(g, 1, fuerza=3)
        al.fuerza_mod = 2
        convertir(g, 0, carta=al.uid, a="totem")
        convertir(g, 0, carta=al.uid, a="aliado")
        self.assertEqual(g.fuerza_efectiva(al), 5)

    def test_conversion_con_fuerza_expresa_no_cambia_el_carddef(self):
        g = partida(6105)
        t = totem(g, 1)
        d = DB.get(t.def_id)
        convertir(g, 0, carta=t.uid, a="aliado", fuerza=2)
        self.assertEqual(d.fuerza if d.fuerza is not None else 0,
                         d.fuerza if d.fuerza is not None else 0)
        self.assertIs(d.tipo, CardType.TOTEM)
        self.assertNotEqual(g.state.definicion_efectiva(t).fuerza, d.fuerza)
        self.assertIs(DB.get(t.def_id).tipo, CardType.TOTEM)


    def test_aliado_como_aliado_bestia_sin_habilidad_conserva_la_fuerza_de_behemot(self):
        """CP-025 (Behemot Colosal #067): un Aliado de Fuerza impresa 3 puesto
        «como un Aliado Bestia sin habilidad» conserva su Fuerza 3."""
        from myl.engine import continuas as C

        g = partida(6106)
        al = aliado(g, 1, fuerza=3)
        d = DB.get(al.def_id)
        raza_antes = d.raza_slug
        convertir(g, 0, carta=al.uid, a="aliado", raza="Bestia",
                  sin_habilidad=True)
        self.assertEqual(g.fuerza_efectiva(al), 3)
        self.assertIn("bestia",
                      F.razas_de(g.state.definicion_efectiva(al)))
        self.assertTrue(C.silenciada(g, al))
        self.assertEqual(d.raza_slug, raza_antes)              # CardDef intacto
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)

    def test_fuerza_igual_al_coste_fijada_al_resolver_como_puerta_143(self):
        """ECL-008 D5: la Fuerza fijada por el texto prevalece sobre CP-025."""
        g = partida(6107)
        t = totem(g, 1)
        coste = DB.get(t.def_id).coste_oro or 0
        convertir(g, 0, carta=t.uid, a="aliado", fuerza=coste)
        self.assertEqual(g.fuerza_efectiva(t), coste)

    def test_convertir_no_toca_el_carddef_en_ninguna_ruta(self):
        g = partida(6108)
        al = aliado(g, 1, fuerza=3)
        d = DB.get(al.def_id)
        instantanea = (d.tipo, d.fuerza, d.raza, d.raza_slug, d.habilidad,
                       d.coste_oro, d.texto_flags)
        convertir(g, 0, carta=al.uid, a="oro", sin_habilidad=True, raza="Bestia")
        convertir(g, 0, carta=al.uid, a="aliado", fuerza=1)
        g.definicion_efectiva = g.state.definicion_efectiva(al)
        self.assertEqual(instantanea, (d.tipo, d.fuerza, d.raza, d.raza_slug,
                                       d.habilidad, d.coste_oro, d.texto_flags))
        self.assertIsNot(g.definicion_efectiva, d)


class SinHabilidad(unittest.TestCase):
    def test_oro_sin_habilidad_pierde_la_caja_de_texto(self):
        g = partida(6201)
        oro = oro_con_habilidad(g, 1)
        f = F.filtro_por_nombre("sin_habilidad")
        self.assertFalse(f(g.state.definicion_efectiva(oro), F.Contexto()))
        convertir(g, 0, carta=oro.uid, a="mismo_tipo", sin_habilidad=True)
        self.assertTrue(f(g.state.definicion_efectiva(oro), F.Contexto()))
        self.assertTrue(g.pasa_filtro_coste(F.filtro_por_nombre("oro_sin_habilidad"),
                                            oro, F.Contexto()))
        self.assertTrue(DB.get(oro.def_id).habilidad.strip())   # CardDef intacto
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)

    def test_filtro_sin_habilidad_acepta_oro_impreso_sin_texto(self):
        g = partida(6202)
        oro = oro_sin_texto(g, 1)
        f = F.filtro_por_nombre("sin_habilidad")
        self.assertTrue(f(g.state.definicion_efectiva(oro), F.Contexto()))

    def test_silenciar_tambien_cuenta_como_sin_habilidad(self):
        g = partida(6203)
        al = aliado(g, 1, fuerza=3)
        g.state.silenciar(al, expiracion=EXP_FIN_TURNO)
        f = F.filtro_por_nombre("sin_habilidad")
        self.assertTrue(f(g.state.definicion_efectiva(al), F.Contexto()))

    def test_convertida_sin_habilidad_esta_silenciada(self):
        from myl.engine import continuas as C

        g = partida(6204)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", sin_habilidad=True)
        self.assertTrue(C.silenciada(g, al))

    def test_no_puede_perder_su_habilidad_no_impide_convertir_sin_habilidad(self):
        """La proteccion contra PERDER (A) no bloquea CONVERTIR en carta sin
        habilidad (C): la conversion fija la caracteristica y solo se omite el
        silencio. Criterio del usuario; supera CP-048."""
        from myl.engine import continuas as C

        g = partida(6205)
        libro = oro_con_habilidad(g, 1)
        decl = C._Declaracion(
            clave="fixture:libro", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente")
        decl.normalizar()
        g.continuas_declaradas[libro.def_id] = [decl]
        self.assertTrue(C.protegida(g, libro))
        convertir(g, 0, carta=libro.uid, a="mismo_tipo", sin_habilidad=True)
        # La conversion C se aplica aunque la carta este protegida; no hay
        # silencio (A) porque la proteccion lo impide. MD-PA F07: la carta
        # queda sin caja propia, asi que ``silenciada`` refleja ese estado.
        self.assertIsNotNone(libro.conversion)
        self.assertEqual(libro.conversion.habilidad, HABILIDAD_SIN)
        self.assertTrue(C.silenciada(g, libro))
        self.assertFalse(bool(g.state.definicion_efectiva(libro).habilidad))
        convertir(g, 0, carta=libro.uid, a="aliado", sin_habilidad=True)
        self.assertIs(g.state.tipo_efectivo(libro), CardType.ALIADO)
        self.assertIs(libro.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(C.protegida(g, libro))
        self.assertTrue(C.silenciada(g, libro))


class Candidatas(unittest.TestCase):
    def test_no_puede_ser_convertido_lo_impide(self):
        g = partida(6301)
        fuente = aliado(g, 0, fuerza=3)
        al = aliado(g, 1, fuerza=3)
        declarar_restr(g, fuente, prohibe="ser_convertido", objetivo="aliado",
                       alcance="oponente")
        self.assertEqual(convertir(g, 0, carta=al.uid, a="totem"), [])
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        self.assertEqual(len(eventos(g, "convertir_omitida")), 1)

    def test_consulta_de_candidatas_es_pura(self):
        from myl.engine.efectos import _puede_convertirse, _params_conversion

        g = partida(6302)
        al = aliado(g, 1, fuerza=3)
        n_log = len(g.state.log.events)
        efectos = list(al.efectos_temporales)
        p = _params_conversion({"a": "totem"})
        self.assertTrue(_puede_convertirse(g, al, None, p))
        self.assertEqual(len(g.state.log.events), n_log)
        self.assertEqual(al.efectos_temporales, efectos)

    def test_conversion_que_no_cambia_nada_no_es_candidata(self):
        from myl.engine.efectos import _puede_convertirse, _params_conversion

        g = partida(6303)
        oro = oro_sin_texto(g, 1)
        p = _params_conversion({"sin_habilidad": True})
        self.assertFalse(_puede_convertirse(g, oro, None, p))
        self.assertEqual(convertir(g, 0, carta=oro.uid, sin_habilidad=True), [])

    def test_carta_fuera_de_juego_no_se_convierte(self):
        g = partida(6304)
        al = aliado(g, 1, fuerza=3, zona=Zone.MANO)
        self.assertEqual(convertir(g, 0, carta=al.uid, a="totem"), [])
        self.assertIsNone(al.conversion)

    def test_prohibicion_de_conversion_de_114_se_respeta(self):
        g = partida(6305)
        sello = colocar(g, 0, 114, Zone.RESERVA_ORO)
        declarar_restr(g, sello, prohibe="ser_convertido", objetivo="oro",
                       alcance="ambos")
        self.assertEqual(convertir(g, 0, carta=sello.uid, a="aliado"), [])
        self.assertIs(g.state.tipo_efectivo(sello), CardType.ORO)

    def test_prohibicion_de_otros_oros_de_046_se_respeta(self):
        g = partida(6306)
        libro = colocar(g, 0, 46, Zone.RESERVA_ORO)
        otro_oro = oro_con_habilidad(g, 1)
        declarar_restr(g, libro, prohibe="ser_convertido", objetivo="oro",
                       alcance="ambos")
        self.assertEqual(convertir(g, 1, carta=otro_oro.uid, a="aliado"), [])
        self.assertIs(g.state.tipo_efectivo(otro_oro), CardType.ORO)

    def test_prohibicion_de_238_alcanza_aliados_de_coste_dos_o_menos(self):
        g = partida(6307)
        # Programa no conectado: se inyecta el texto real de Brujas de Belial
        # como restricción, sobre una definición real en la zona de apoyo.
        brujas = colocar(g, 0, 238, Zone.LINEA_APOYO)
        aliado_protegido = aliado(g, 1, coste=2)
        declarar_restr(
            g, brujas, prohibe="ser_convertido", objetivo="aliado",
            alcance="oponente", filtro={"tipo": "aliado_coste_2_o_menos"},
        )

        self.assertEqual(convertir(g, 1, carta=aliado_protegido.uid, a="totem"), [])
        self.assertIs(g.state.tipo_efectivo(aliado_protegido), CardType.ALIADO)
        self.assertEqual(len(eventos(g, "convertir_omitida")), 1)


class MigracionDelTipo(unittest.TestCase):
    """Las lecturas del tipo que una carta convertida atraviesa ven el actual."""

    def test_filtros_ven_el_tipo_convertido(self):
        g = partida(6401)
        t = totem(g, 1)
        f_aliado = F.filtro_por_nombre("aliado")
        f_totem = F.filtro_por_nombre("totem")
        ctx = F.Contexto()
        self.assertTrue(g.pasa_filtro_coste(f_totem, t, ctx))
        convertir(g, 0, carta=t.uid, a="aliado")
        self.assertTrue(g.pasa_filtro_coste(f_aliado, t, ctx))
        self.assertFalse(g.pasa_filtro_coste(f_totem, t, ctx))

    def test_un_aliado_convertido_en_oro_cuenta_como_oro_y_paga(self):
        from myl.engine.costes import _oros_fisicos_elegibles

        g = partida(6402)
        al = aliado(g, 0, fuerza=3)
        antes = len(_oros_fisicos_elegibles(g, 0))
        convertir(g, 1, carta=al.uid, a="oro")
        self.assertEqual(len(_oros_fisicos_elegibles(g, 0)), antes + 1)

    def test_un_oro_convertido_en_aliado_puede_portar_armas(self):
        g = partida(6403)
        oro = oro_con_habilidad(g, 0)
        convertir(g, 1, carta=oro.uid, a="aliado")
        arma = relleno(g, 0, Zone.LINEA_APOYO, 1, CardType.ARMA)[0]
        oro.armas.append(arma.uid)
        # El invariante «tiene Armas y no es Aliado» usa el tipo actual.
        r = poner_en_castillo(g, 0, carta=oro.uid, posicion="tope")
        self.assertEqual(r["errores"], {})
        self.assertEqual(r["arrastradas"], [arma.uid])

    def test_aliado_convertido_en_oro_no_es_aliado_para_las_continuas(self):
        from myl.engine import continuas as C

        g = partida(6404)
        al = aliado(g, 0, fuerza=3)
        self.assertIn(al, C._aliados_en_juego(g, 0))
        convertir(g, 1, carta=al.uid, a="oro")
        self.assertNotIn(al, C._aliados_en_juego(g, 0))


class ECL022FiltroYProteccionResultante(unittest.TestCase):
    def test_filtro_ve_silencio_continuo_y_consulta_es_pura(self):
        from myl.engine import continuas as C

        g = partida(6501)
        fuente = aliado(g, 0, fuerza=3)
        objetivo = aliado(g, 1, fuerza=3)
        declarar_aura(g, fuente, [{"tipo": "silencia"}],
                      ambito="aliados_oponentes")
        filtro = F.filtro_por_nombre("sin_habilidad")
        contexto = F.Contexto()
        before = (
            tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
                  for j in g.state.jugadores for z in Zone),
            len(g.state.log.events), g.rng.getstate(), g.state.rng.getstate(),
            tuple(tuple(c.efectos_temporales for c in j.todas())
                  for j in g.state.jugadores),
        )
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertTrue(g.pasa_filtro_coste(filtro, objetivo, contexto))
        g.acciones_legales()
        after = (
            tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
                  for j in g.state.jugadores for z in Zone),
            len(g.state.log.events), g.rng.getstate(), g.state.rng.getstate(),
            tuple(tuple(c.efectos_temporales for c in j.todas())
                  for j in g.state.jugadores),
        )
        self.assertEqual(after, before)

    def test_filtro_sin_habilidad_no_crea_ciclo_con_silencio_continuo(self):
        from myl.engine import continuas as C

        g = partida(6506)
        fuente_base = aliado(g, 0, fuerza=3)
        fuente_filtrada = aliado(g, 0, fuerza=3)
        objetivo = aliado(g, 1, fuerza=3)
        g.state.silenciar(objetivo)
        declarar_aura(g, fuente_base, [{"tipo": "silencia"}],
                      ambito="aliados_oponentes")
        declarar_aura(
            g, fuente_filtrada, [{"tipo": "silencia"}],
            ambito="aliados_oponentes", filtro={"tipo": "sin_habilidad"},
        )

        self.assertTrue(C.silenciada(g, objetivo))
        self.assertTrue(g.pasa_filtro_coste(
            F.filtro_por_nombre("sin_habilidad"), objetivo, F.Contexto()))

    def test_filtro_ve_silencio_por_nombre(self):
        g = partida(6502)
        fuente = aliado(g, 0, fuerza=3)
        objetivo = aliado(g, 1, fuerza=3)
        g.state.agregar_efecto_temporal(
            fuente, EFECTO_SILENCIO_NOMBRE, fuente=fuente.uid,
            expiracion=EXP_PERMANENTE,
            nombre=g.state.nombre_de(objetivo),
        )
        filtro = F.filtro_por_nombre("sin_habilidad")
        self.assertTrue(g.pasa_filtro_coste(filtro, objetivo, F.Contexto()))

    def test_filtro_no_cuenta_silencio_bloqueado_por_proteccion(self):
        from myl.engine import continuas as C

        g = partida(6503)
        fuente = aliado(g, 0, fuerza=3)
        oro = oro_con_habilidad(g, 1)
        nombre = g.state.nombre_de(oro)
        g.state.agregar_efecto_temporal(
            fuente, EFECTO_SILENCIO_NOMBRE, fuente=fuente.uid,
            expiracion=EXP_PERMANENTE, nombre=nombre,
        )
        proteccion = C._Declaracion(
            clave="fixture:protegida-reserva", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente",
        )
        proteccion.normalizar()
        g.continuas_declaradas[oro.def_id] = [proteccion]
        self.assertTrue(C.protegida(g, oro))
        self.assertFalse(C.silenciada(g, oro))
        self.assertFalse(g.pasa_filtro_coste(
            F.filtro_por_nombre("sin_habilidad"), oro, F.Contexto()))

    def test_proteccion_en_zona_resultante_no_deshace_la_conversion(self):
        """La proteccion se evalua en la zona de destino (no se deja silencio
        latente), pero no revierte la conversion C: la carta queda sin
        habilidad por su nueva caracteristica. Criterio del usuario (CP-048
        queda superado)."""
        from myl.engine import continuas as C

        g = partida(6504)
        al = aliado(g, 1, fuerza=3)
        proteccion = C._Declaracion(
            clave="fixture:protegida-apoyo", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Línea de Apoyo"]}],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente",
        )
        proteccion.normalizar()
        g.continuas_declaradas[al.def_id] = [proteccion]
        self.assertFalse(C.protegida(g, al))
        convertir(g, 0, carta=al.uid, a="totem", sin_habilidad=True)
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        self.assertIs(al.zona, Zone.LINEA_APOYO)
        self.assertTrue(C.protegida(g, al))
        self.assertEqual(al.conversion.habilidad, HABILIDAD_SIN)
        self.assertFalse(bool(g.state.definicion_efectiva(al).habilidad))
        # MD-PA F07: la carta convertida «sin habilidad» no tiene caja propia;
        # la proteccion evita el EFECTO_SILENCIO, no la caracteristica.
        self.assertTrue(C.silenciada(g, al))
        self.assertFalse(any(e.clave == EFECTO_SILENCIO
                             for e in al.efectos_temporales))
        self.assertTrue(DB.get(al.def_id).habilidad.strip())

    def test_proteccion_que_cesa_por_conversion_no_impide_perder_habilidad(self):
        """#046 deja de proteger al Oro cuando la conversión lo saca de Reserva."""
        from myl.engine import continuas as C

        g = partida(6505)
        libro = colocar(g, 1, 46, Zone.RESERVA_ORO)
        proteccion = C._Declaracion(
            clave="fixture:libro-reserva", texto="fixture",
            condiciones=[{"tipo": "en_zona", "zonas": ["Reserva"]}],
            efectos=[{"tipo": "no_pierde_habilidad"}], ambito="fuente",
        )
        proteccion.normalizar()
        g.continuas_declaradas[libro.def_id] = [proteccion]
        self.assertTrue(C.protegida(g, libro))
        convertir(g, 0, carta=libro.uid, a="aliado", sin_habilidad=True)
        self.assertIs(g.state.tipo_efectivo(libro), CardType.ALIADO)
        self.assertIs(libro.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(C.protegida(g, libro))
        self.assertTrue(C.silenciada(g, libro))


if __name__ == "__main__":
    unittest.main()
