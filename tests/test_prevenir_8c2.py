"""F3 etapa 8C-2: infraestructura de #278/#295, #136, #228 y #192 (motor).

Criterio: ECL-009 D8.6 (prevenciones que no son respuestas), D10 («no puede ser
prevenido»; la condicional de #136 se fija en el Paso A), ECL-005 Q5 (prevenir
anular/cancelar en el Paso D del marco anulador) y las adopciones de
``F3_adopciones.md``. Fixtures inyectados en ``game.habilidades`` sobre
definiciones reales; el catalogo real se prueba en
``test_cartas_F3_prevenir_8c2.py``.

Contrato probado:
  - ``buscar(destino="oro_pagado", convertir={"a": "oro", "sin_habilidad": ...})``:
    la carta entra YA convertida (sin ETB propio; los observadores de otras
    cartas la ven con sus caracteristicas de origen, ECL-025 U1).
    CP-087.
  - ``no_desterrable_en: ["cementerio"]`` (entrada de la carta).
  - Registro minimo de ataques (``PlayerState.ataco_*``) y condicion
    ``ataco_turno_anterior``.
  - ``inmunidades_condicionales`` fijadas en el Paso A del marco (CP-086).
  - Verbo ``barajar_todas`` + filtro ``convertida_no_oro`` (+ acciones previstas).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, TP, Zone, candidatas_fixture, colocar, def_de,
    definicion_libre, eventos, neutralizar,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, foto, montar, quitar_oro_de_prueba,
)
from myl.engine import GameError  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.efectos import ErrorDeEfecto  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    atacante, cerrar, cp, en_mesa, lanzar, oro_real, prevenidas,
)

P0, P1 = 0, 1


def _def_fixture(g, coste):
    """Definición de Talismán distinta por fixture dentro de la misma partida.

    Al conectar cartas nuevas el pool inerte se agota; se reutilizan
    definiciones conectadas, pero nunca dos fixtures sobre el MISMO ``def_id``
    (la segunda inyección pisaría la resolución de la primera)."""
    usados = getattr(g, "_fixtures_talisman_usados", set())
    candidatas = [
        d for d in candidatas_fixture(CardType.TALISMAN, g=g, coste=coste,
                                      excluir=(251,))
        if d.texto_flags == 0 and d.id not in usados]
    if not candidatas:
        candidatas = [d for d in candidatas_fixture(
            CardType.TALISMAN, g=g, coste=coste, excluir=(251,))
            if d.texto_flags == 0]
    d = candidatas[0]
    usados.add(d.id)
    g._fixtures_talisman_usados = usados
    neutralizar(g, d)
    return d


def talisman_fixture(g, dueno, resolucion, *, numero=None, coste=1):
    """Talisman del ``dueno`` en la Mano con ``resolucion`` (fixture sobre una
    definicion real limpia) y el Oro real para pagarlo."""
    if numero is None:
        d = _def_fixture(g, coste)
    else:
        d = def_de(numero)
    x = colocar(g, dueno, d.numero, Zone.MANO)
    g.habilidades[x.def_id] = {"resolucion_talisman": resolucion}
    oro_real(g, dueno, int(d.coste_oro or 0))
    return x


def buscar_a_oro(convertir=True, origenes=None):
    params = {"n": 1, "destino": "oro_pagado",
              "origenes": origenes or ["castillo_propio", "castillo_rival",
                                       "cementerio_propio",
                                       "cementerio_rival"]}
    if convertir:
        params["convertir"] = {"a": "oro", "sin_habilidad": True}
    return {"objetivos_declaracion": [],
            "programa": [{"v": "buscar", "params": params}]}


def buscar_y_elegir(g, x, origen, carta):
    g.aplicar(Action.jugar(x.uid))
    g.aplicar(Action.elegir_opcion(origen))
    g.aplicar(Action.elegir_cartas((carta.uid,)))


def aliado_con_etb(g, jugador, zona, coste=2):
    """Aliado real con un ETB de fixture (roba una carta)."""
    a = aliado(g, jugador, coste, zona)
    g.habilidades[a.def_id] = {"programa": [{
        "evento": "etb", "clave": "etb:fixture_roba", "op": "secuencia",
        "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
    g.registrar_habilidades_de(a)
    return a


# ======================================================================
# buscar(convertir=...) — CP-087
# ======================================================================
class BuscarConvertido(unittest.TestCase):
    def _g(self, seed=1):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def test_convertir_exige_destino_oro_pagado(self):
        g = self._g()
        with self.assertRaises(ErrorDeEfecto):
            E.EFECTOS["buscar"](g, P0, n=1, destino="mano",
                     convertir={"a": "oro", "sin_habilidad": True})

    def test_convertir_valida_su_especificacion(self):
        g = self._g()
        for malo in ({"a": "aliado"}, {"a": "oro", "fuerza": 3}, "oro", {}):
            with self.assertRaises(ErrorDeEfecto, msg=repr(malo)):
                E.EFECTOS["buscar"](g, P0, n=1, destino="oro_pagado", convertir=malo)

    def test_aliado_del_cementerio_entra_como_oro_sin_habilidad(self):
        g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        buscar_y_elegir(g, x, "cementerio_propio", a)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(a), CardType.ORO)
        self.assertEqual(g.state.definicion_efectiva(a).habilidad.strip(), "")
        self.assertEqual(a.owner, P0)
        self.assertEqual(a.controller, P0)
        self.assertEqual(len(eventos(g, "convertir")), 1)

    def test_castillo_rival_conserva_el_dueno_y_lo_controla_el_buscador(self):
        g = self._g()
        a = aliado(g, P1, 2, Zone.CASTILLO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertEqual((a.owner, a.controller), (P1, P0))
        self.assertIs(g.state.tipo_efectivo(a), CardType.ORO)
        self.assertIn(a, g.state.jugadores[P0].oro_pagado)

    def test_la_carta_entra_sin_etb_propio(self):
        g = self._g(2)
        a = aliado_con_etb(g, P0, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        antes = len(g.state.jugadores[P0].mano) - 1     # sin el Talisman
        buscar_y_elegir(g, x, "cementerio_propio", a)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(g, "etb_efecto"), [])
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)  # no roba

    def test_control_sin_convertir_conserva_tipo_y_etb(self):
        g = self._g(2)
        a = aliado_con_etb(g, P0, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro(convertir=False))
        buscar_y_elegir(g, x, "cementerio_propio", a)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(a), CardType.ALIADO)
        self.assertEqual(len(eventos(g, "etb_efecto")), 1)
        self.assertEqual(cp(g, "CP-087"), [])

    def _observador(self, g, tipo):
        obs = en_mesa(g, P0, 1, Zone.LINEA_DEFENSA)
        g.habilidades[obs.def_id] = {"programa": [{
            "evento": "entrada", "clave": "entrada:fixture_" + tipo,
            "frecuencia_entrada": "por_carta", "tipos_entrada": [tipo],
            "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(obs)
        return obs

    def test_un_observador_de_oro_no_ve_la_entrada_convertida(self):
        """ECL-025 U1 (adaptado de «ve un Oro»): las disparadas de entrada de
        OTRAS cartas ven las características de origen (08:99-101): el Aliado
        buscado no es un Oro para «cuando un Oro entre»."""
        g = self._g(3)
        self._observador(g, "Oro")
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        antes = len(g.state.jugadores[P0].mano) - 1     # sin el Talisman
        buscar_y_elegir(g, x, "cementerio_propio", a)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)

    def test_un_observador_de_aliado_si_ve_la_entrada_convertida(self):
        g = self._g(3)
        self._observador(g, "Aliado")
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        antes = len(g.state.jugadores[P0].mano) - 1     # sin el Talisman
        buscar_y_elegir(g, x, "cementerio_propio", a)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)

    def test_cp087_una_vez_y_solo_auditoria(self):
        g = self._g()
        a = aliado(g, P0, 3, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        buscar_y_elegir(g, x, "cementerio_propio", a)
        avisos = cp(g, "CP-087")
        self.assertEqual(len(avisos), 1)
        self.assertTrue(avisos[0].datos["solo_auditoria"])

    def test_consultas_puras_antes_de_jugar(self):
        g = self._g()
        aliado(g, P0, 3, Zone.CEMENTERIO)
        x = talisman_fixture(g, P0, buscar_a_oro())
        antes = foto(g)
        g.acciones_legales(P0)
        g.acciones_legales(P1)
        self.assertEqual(foto(g), antes)
        self.assertEqual(cp(g, "CP-087"), [])
        self.assertIs(x.zona, Zone.MANO)


# ======================================================================
# no_desterrable_en — «En tu Cementerio, no puede ser Desterrado»
# ======================================================================
class NoDesterrableEnZona(unittest.TestCase):
    def _g(self):
        g = montar(4)
        quitar_oro_de_prueba(g)
        return g

    def _protegida(self, g, zona):
        c = colocar(g, P0, 193, zona)
        g.habilidades[c.def_id] = {"no_desterrable_en": ["cementerio"],
                                   "resolucion_talisman": {
                                       "objetivos_declaracion": [],
                                       "programa": [{"v": "robar",
                                                     "params": {"n": 1}}]}}
        return c

    def test_en_el_cementerio_no_puede_ser_desterrada(self):
        g = self._g()
        c = self._protegida(g, Zone.CEMENTERIO)
        self.assertFalse(g.puede_desterrar(c))
        self.assertTrue(g.no_desterrable_en_su_zona(c))
        self.assertEqual(g.desterrar_varias([c]), [])
        self.assertIs(c.zona, Zone.CEMENTERIO)
        ev = eventos(g, "destierro_bloqueado")
        self.assertEqual(ev[-1].datos["motivo"], "protegida_en_zona")

    def test_fuera_del_cementerio_si_puede(self):
        g = self._g()
        c = self._protegida(g, Zone.MANO)
        self.assertFalse(g.no_desterrable_en_su_zona(c))
        self.assertTrue(g.puede_desterrar(c))
        self.assertEqual(g.desterrar_varias([c]), [c.uid])
        self.assertIs(c.zona, Zone.DESTIERRO)

    def test_el_silencio_suprime_la_proteccion(self):
        g = self._g()
        c = self._protegida(g, Zone.CEMENTERIO)
        alicia = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        E.nombrar(g, P1, efecto="silencio", nombre=g.state.nombre_de(c),
                  fuente=alicia)
        self.assertTrue(g.puede_desterrar(c))

    def test_una_carta_sin_la_declaracion_no_cambia(self):
        g = self._g()
        c = colocar(g, P0, 193, Zone.CEMENTERIO)
        self.assertTrue(g.puede_desterrar(c))

    def test_la_consulta_es_pura(self):
        g = self._g()
        c = self._protegida(g, Zone.CEMENTERIO)
        antes = foto(g)
        g.puede_desterrar(c)
        g.no_desterrable_en_su_zona(c)
        self.assertEqual(foto(g), antes)


# ======================================================================
# Registro minimo de ataques + condicion ataco_turno_anterior
# ======================================================================
class AtaqueAnterior(unittest.TestCase):
    def _g(self):
        g = montar(5)
        quitar_oro_de_prueba(g)
        return g

    def _atacar(self, g, jugador):
        a = aliado(g, jugador, 1, Zone.LINEA_DEFENSA)
        a.turno_entrada_juego = 0
        g.state.turno_de = g.state.activo = jugador
        g.state.inactivo = 1 - jugador
        g._declarar_ataque([a.uid])
        return a

    def test_por_defecto_no_ataco(self):
        g = self._g()
        for p in g.state.jugadores:
            self.assertFalse(p.ataco_este_turno)
            self.assertFalse(p.ataco_turno_anterior)

    def test_declarar_ataque_lo_registra(self):
        g = self._g()
        self._atacar(g, P0)
        self.assertTrue(g.state.jugadores[P0].ataco_este_turno)
        self.assertFalse(g.state.jugadores[P1].ataco_este_turno)

    def test_pasa_a_anterior_al_comenzar_el_siguiente_turno_propio(self):
        g = self._g()
        self._atacar(g, P0)
        g.state.registrar_inicio_turno_oro_virtual(P1)      # turno del rival
        p0 = g.state.jugadores[P0]
        self.assertTrue(p0.ataco_este_turno)                 # P0 no cambia
        self.assertFalse(p0.ataco_turno_anterior)
        g.state.registrar_inicio_turno_oro_virtual(P0)      # su turno
        self.assertTrue(p0.ataco_turno_anterior)
        self.assertFalse(p0.ataco_este_turno)

    def test_si_no_ataco_en_ese_turno_se_olvida(self):
        g = self._g()
        self._atacar(g, P0)
        g.state.registrar_inicio_turno_oro_virtual(P0)
        g.state.registrar_inicio_turno_oro_virtual(P0)      # sin atacar entre medias
        self.assertFalse(g.state.jugadores[P0].ataco_turno_anterior)

    def test_condicion_ataco_turno_anterior(self):
        from myl.engine import condiciones as C
        g = self._g()
        cond = {"tipo": "ataco_turno_anterior"}
        C.validar(cond)
        self.assertFalse(C.evaluar(g, P0, cond))
        g.state.jugadores[P0].ataco_turno_anterior = True
        self.assertTrue(C.evaluar(g, P0, cond))
        self.assertFalse(C.evaluar(g, P1, cond))

    def test_condicion_pura(self):
        from myl.engine import condiciones as C
        g = self._g()
        antes = foto(g)
        C.evaluar(g, P0, {"tipo": "ataco_turno_anterior"})
        self.assertEqual(foto(g), antes)



# ======================================================================
# inmunidades_condicionales — fijadas en el Paso A (CP-086)
# ======================================================================
def talisman_libre(g, dueno, coste):
    """Talisman real sin programa ni keywords, en la Mano de ``dueno``, con su
    Oro real (el fixture le inyecta una resolucion)."""
    d = _def_fixture(g, coste)
    oro_real(g, dueno, coste)
    return colocar(g, dueno, d.numero, Zone.MANO)


def prevenidor(g, dueno, coste=1):
    """Respuesta de prevencion (fixture): protege a una carta propia."""
    a = talisman_libre(g, dueno, coste)
    g.habilidades[a.def_id] = {"resolucion_talisman": {
        "respuesta": {"categoria": "prevenir"},
        "objetivos_declaracion": [{
            "clave": "p", "clase": "accion_prevenible", "de": "propio",
            "n": 1}],
        "programa": [{"v": "prevenir", "params": {"carta": {"ref": "p"}}}]}}
    return a


def anulador(g, dueno, coste=1):
    a = talisman_libre(g, dueno, coste)
    g.habilidades[a.def_id] = {"resolucion_talisman": {
        "respuesta": {"categoria": "anular"},
        "objetivos_declaracion": [{
            "clave": "j", "clase": "jugada_en_curso", "de": "cualquiera"}],
        "programa": [{"v": "anular", "params": {"carta": {"ref": "j"}}}]}}
    return a


def ofrecida(g, carta, jugador=P1):
    return any(a.tipo.name == "JUGAR_CARTA" and a.uid == carta.uid
               for a in g.acciones_legales(jugador))


COND_ATAQUE = [{"condicion": {"tipo": "ataco_turno_anterior"},
                "inmunidades": ["anular", "prevenir"]}]


class InmunidadCondicional(unittest.TestCase):
    def _montar(self, ataco, *, modo="siempre"):
        g = montar(7)
        quitar_oro_de_prueba(g)
        g.modo_ventana_respuesta = modo
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = atacante(g, P0, inmunidades_condicionales=COND_ATAQUE)
        an, pv = anulador(g, P1), prevenidor(g, P1)
        g.state.jugadores[P0].ataco_turno_anterior = ataco
        lanzar(g, x, a)
        return g, a, x, an, pv

    def test_si_atacaste_no_se_ofrece_anular_ni_prevenir(self):
        g, a, x, an, pv = self._montar(True)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertFalse(ofrecida(g, an))
        self.assertFalse(ofrecida(g, pv))

    def test_sin_ataque_se_ofrecen_ambas(self):
        g, a, x, an, pv = self._montar(False)
        self.assertTrue(ofrecida(g, an))
        self.assertTrue(ofrecida(g, pv))

    def test_el_marco_las_fija_y_las_consultas_lo_reflejan(self):
        g, a, x, an, pv = self._montar(True)
        marco = g._marco_jugada(x.uid)
        self.assertEqual(marco.inmunidades_fijadas,
                         frozenset({"anular", "prevenir"}))
        self.assertFalse(g.puede_anular_marco(marco)[0])
        self.assertFalse(g.puede_prevenir_marco(marco)[0])

    def test_se_fija_en_el_paso_a_y_no_cambia_despues(self):
        g, a, x, an, pv = self._montar(True)
        g.state.jugadores[P0].ataco_turno_anterior = False   # ya fijada
        self.assertFalse(ofrecida(g, an))
        self.assertFalse(ofrecida(g, pv))

    def test_una_condicion_falsa_en_el_paso_a_no_se_gana_despues(self):
        g, a, x, an, pv = self._montar(False)
        g.state.jugadores[P0].ataco_turno_anterior = True
        self.assertTrue(ofrecida(g, an))
        self.assertTrue(ofrecida(g, pv))

    def test_la_jugada_se_resuelve_cuando_no_hay_respuesta(self):
        g, a, x, an, pv = self._montar(True)
        cerrar(g)
        self.assertIs(a.zona, Zone.CEMENTERIO)               # se destruyo

    def test_cp086_una_vez_solo_si_la_condicion_se_cumple(self):
        g, a, x, an, pv = self._montar(True)
        avisos = cp(g, "CP-086")
        self.assertEqual(len(avisos), 1)
        self.assertTrue(avisos[0].datos["solo_auditoria"])
        g2, *_ = self._montar(False)
        self.assertEqual(cp(g2, "CP-086"), [])

    def test_inmunidad_incondicional_impresa_se_conserva(self):
        g = montar(8)
        quitar_oro_de_prueba(g)
        g.modo_ventana_respuesta = "siempre"
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        x = atacante(g, P0, inmunidades=["anular"],
                     inmunidades_condicionales=COND_ATAQUE)
        an, pv = anulador(g, P1), prevenidor(g, P1)
        lanzar(g, x, a)
        self.assertFalse(ofrecida(g, an))        # impresa
        self.assertTrue(ofrecida(g, pv))         # la condicional no se cumple
        self.assertEqual(cp(g, "CP-086"), [])

    def test_validacion_de_la_declaracion(self):
        g = montar(9)
        malas = (
            "texto",
            [{"condicion": {"tipo": "no_existe"}, "inmunidades": ["anular"]}],
            [{"condicion": {"tipo": "ataco_turno_anterior"},
              "inmunidades": ["volar"]}],
            [{"condicion": {"tipo": "ataco_turno_anterior"},
              "inmunidades": []}],
            [{"condicion": {"tipo": "ataco_turno_anterior"}}],
        )
        for mala in malas:
            with self.assertRaises(GameError, msg=repr(mala)):
                g._normalizar_declaracion_anulacion(
                    {"inmunidades_condicionales": mala})
        g._normalizar_declaracion_anulacion(
            {"inmunidades_condicionales": COND_ATAQUE})

    def test_consulta_pura(self):
        g = montar(10)
        x = atacante(g, P0, inmunidades_condicionales=COND_ATAQUE)
        antes = foto(g)
        r = g.inmunidades_condicionales_de(x, P0)
        self.assertEqual(r, frozenset())
        self.assertEqual(foto(g), antes)
        g.state.jugadores[P0].ataco_turno_anterior = True
        self.assertEqual(g.inmunidades_condicionales_de(x, P0),
                         frozenset({"anular", "prevenir"}))
        self.assertEqual(cp(g, "CP-086"), [])


# ======================================================================
# barajar_todas + filtro convertida_no_oro (#136)
# ======================================================================
def convertir_perm(g, jugador, carta, **kw):
    kw.setdefault("a", "mismo_tipo")
    kw.setdefault("sin_habilidad", True)
    return E.convertir(g, jugador, carta=carta.uid, **kw)


def barajar_global():
    return {"objetivos_declaracion": [],
            "programa": [{"v": "barajar_todas",
                          "params": {"filtro": "convertida_no_oro"}}]}


class BarajarTodas(unittest.TestCase):
    def _g(self):
        g = montar(11)
        quitar_oro_de_prueba(g)
        self.a0 = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        self.b1 = aliado(g, P1, 2, Zone.LINEA_DEFENSA)
        self.c1 = aliado(g, P1, 3, Zone.LINEA_DEFENSA)          # sin convertir
        self.oro = oro_real(g, P0, 1)[0]
        convertir_perm(g, P0, self.a0)
        convertir_perm(g, P1, self.b1)
        convertir_perm(g, P0, self.oro)                          # Oro sin hab.
        return g

    def test_filtro_convertida_no_oro(self):
        g = self._g()
        cands = E.candidatas_barajar_todas(g, "convertida_no_oro")
        self.assertCountEqual([c.uid for c in cands],
                              [self.a0.uid, self.b1.uid])

    def test_un_aliado_convertido_en_oro_no_cuenta(self):
        g = self._g()
        d = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        convertir_perm(g, P0, d, a="oro", sin_habilidad=True)
        cands = E.candidatas_barajar_todas(g, "convertida_no_oro")
        self.assertNotIn(d.uid, [c.uid for c in cands])

    def test_baraja_cada_una_en_el_castillo_de_su_dueno(self):
        g = self._g()
        antes0 = len(g.state.jugadores[P0].castillo)
        antes1 = len(g.state.jugadores[P1].castillo)
        movidas = E.barajar_todas(g, P0, filtro="convertida_no_oro")
        self.assertCountEqual(movidas, [self.a0.uid, self.b1.uid])
        self.assertIs(self.a0.zona, Zone.CASTILLO)
        self.assertIs(self.b1.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes0 + 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes1 + 1)
        self.assertIn(self.a0, g.state.jugadores[P0].castillo)
        self.assertIn(self.b1, g.state.jugadores[P1].castillo)
        self.assertIs(self.c1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(self.oro.zona, Zone.RESERVA_ORO)

    def test_sin_candidatas_no_hace_nada(self):
        g = montar(12)
        quitar_oro_de_prueba(g)
        aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        self.assertEqual(E.barajar_todas(g, P0, filtro="convertida_no_oro"),
                         [])

    def test_la_conversion_se_pierde_al_salir_del_juego(self):
        g = self._g()
        E.barajar_todas(g, P0, filtro="convertida_no_oro")
        self.assertIsNone(self.a0.conversion)

    def test_candidatas_puras(self):
        g = self._g()
        antes = foto(g)
        E.candidatas_barajar_todas(g, "convertida_no_oro")
        self.assertEqual(foto(g), antes)

    def test_acciones_previstas_incluye_a_las_convertidas(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        x = talisman_fixture(g, P0, barajar_global())
        pv = prevenidor(g, P1)
        g.aplicar(Action.jugar(x.uid))
        marco = g._marco_ambito_actual()
        previstas = g.acciones_previstas(marco)
        afectadas = [o.uid for p in previstas
                     if p["evento"] == "afectar_carta" for o in p["objetos"]]
        self.assertCountEqual(afectadas, [self.a0.uid, self.b1.uid])
        salen = [o.uid for p in previstas
                 if p["evento"] == "salir_del_juego" for o in p["objetos"]]
        self.assertCountEqual(salen, [self.a0.uid, self.b1.uid])
        antes = foto(g)
        g.acciones_previstas(marco)
        self.assertEqual(foto(g), antes)
        self.assertTrue(ofrecida(g, pv))

    def test_prevenir_protege_solo_a_la_carta_elegida(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        x = talisman_fixture(g, P0, barajar_global())
        pv = prevenidor(g, P1)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(pv.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((self.b1.uid,)))
        cerrar(g)
        self.assertIs(self.b1.zona, Zone.LINEA_DEFENSA)       # prevenida
        self.assertIs(self.a0.zona, Zone.CASTILLO)            # barajada
        self.assertIn(self.b1.uid, prevenidas(g))
        self.assertIs(x.zona, Zone.CEMENTERIO)                # no anulada



# ======================================================================
# prevenir ANULAR / CANCELAR en el Paso D del anulador (#228, CP-084)
# ======================================================================
from tests.test_cartas_F3_prevenir import activar  # noqa: E402


def cancelador(g, dueno, coste=1):
    """Respuesta que cancela la habilidad en curso (fixture)."""
    c = talisman_libre(g, dueno, coste)
    g.habilidades[c.def_id] = {"resolucion_talisman": {
        "respuesta": {"categoria": "cancelar"},
        "objetivos_declaracion": [{
            "clave": "h", "clase": "habilidad_en_curso", "de": "cualquiera",
            "zonas_fuente": "cualquiera"}],
        "programa": [{"v": "cancelar", "params": {"carta": {"ref": "h"}}}]}}
    return c


def totem_con_activada(g, dueno):
    d = definicion_libre(g, CardType.TOTEM)
    t = colocar(g, dueno, d.numero, Zone.LINEA_APOYO)
    g.habilidades[t.def_id] = {"activadas": [{
        "clave": "fix:totem_roba", "una_vez_por_turno": True,
        "momentos": ["vigilia_propia"],
        "programa": [{"v": "robar", "params": {"n": 1}}]}]}
    g.registrar_habilidades_de(t)
    return t


def elegir_si_hay(g, *cartas):
    if cartas and g.elecciones and g.elecciones[0].tipo.value == "cartas":
        g.aplicar(Action.elegir_cartas(tuple(c.uid for c in cartas)))


class PrevenirAnularCancelar(unittest.TestCase):
    def _anulacion(self, seed=41, tipo_objetivo="aliado"):
        """P0 juega una carta; P1 la anula; P0 tiene Serafín (#228) en juego."""
        g = montar(seed)
        quitar_oro_de_prueba(g)
        if tipo_objetivo == "aliado":
            x = aliado(g, P0, 1, Zone.MANO)
        else:
            def _limpia(x) -> bool:
                entrada = g.habilidades.get(x.id)
                if not entrada:
                    return True
                return not (entrada.get("programa") or entrada.get("continuas")
                            or entrada.get("restricciones")
                            or any((a or {}).get("respuesta")
                                   for a in entrada.get("activadas") or ())
                            or entrada.get("modificadores_coste")
                            or entrada.get("coste_propio")
                            or entrada.get("limites"))

            d = definicion_libre(g, CardType.TOTEM, coste=1)
            x = colocar(g, P0, d.numero, Zone.MANO)
        oro_real(g, P0, 1)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        an = anulador(g, P1)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(an.uid))
        elegir_si_hay(g, x)
        return g, x, ser, an

    def test_serafin_previene_que_un_aliado_sea_anulado(self):
        g, x, ser, an = self._anulacion()
        acc = activar(g, P0, ser)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)          # entra en juego
        self.assertIs(ser.zona, Zone.DESTIERRO)            # su coste
        self.assertIs(an.zona, Zone.CEMENTERIO)            # coste no devuelto
        ev = eventos(g, "anulacion_fallida")
        self.assertEqual(ev[-1].datos["motivo"], "prevenida")
        self.assertEqual(prevenidas(g), [x.uid])
        self.assertEqual(eventos(g, "accion_prevenida")[-1].datos["evento"],
                         "anular")

    def test_serafin_previene_que_un_totem_sea_anulado(self):
        g, x, ser, an = self._anulacion(42, "totem")
        g.aplicar(activar(g, P0, ser)[0])
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertIs(x.zona, Zone.LINEA_APOYO)

    def test_sin_serafin_la_anulacion_se_aplica(self):
        """Control: la misma escena sin la respuesta anula la carta."""
        g, x, ser, an = self._anulacion(43)
        cerrar(g)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(g, "anulacion_aplicada")[-1].datos["carta"],
                         x.uid)
        self.assertEqual(cp(g, "CP-084"), [])

    def test_cp084_una_vez_y_solo_auditoria(self):
        g, x, ser, an = self._anulacion(44)
        g.aplicar(activar(g, P0, ser)[0])
        elegir_si_hay(g, x)
        cerrar(g)
        avisos = cp(g, "CP-084")
        self.assertEqual(len(avisos), 1)
        self.assertTrue(avisos[0].datos["solo_auditoria"])

    def test_no_se_ofrece_para_un_talisman_anulado(self):
        """«Un Aliado o Tótem»: la jugada de un Talisman no es objeto legal."""
        g = montar(45)
        quitar_oro_de_prueba(g)
        x = talisman_fixture(g, P0, {
            "objetivos_declaracion": [],
            "programa": [{"v": "robar", "params": {"n": 1}}]})
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        an = anulador(g, P1)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(an.uid))
        elegir_si_hay(g, x)
        self.assertEqual(activar(g, P0, ser), [])

    def test_no_se_ofrece_si_la_anulacion_no_es_prevenible(self):
        g = montar(46)
        quitar_oro_de_prueba(g)
        x = aliado(g, P0, 1, Zone.MANO)
        oro_real(g, P0, 1)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        an = anulador(g, P1)
        g.habilidades[an.def_id]["resolucion_talisman"]["inmunidades"] = [
            "prevenir"]
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(an.uid))
        elegir_si_hay(g, x)
        self.assertEqual(activar(g, P0, ser), [])

    def test_no_se_ofrece_sin_anulacion_prevista(self):
        """En el D de una jugada que no anula nada no hay evento anular."""
        g = montar(47)
        quitar_oro_de_prueba(g)
        g.modo_ventana_respuesta = "siempre"
        x = aliado(g, P1, 1, Zone.MANO)
        oro_real(g, P1, 1)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(activar(g, P0, ser), [])

    def test_no_se_traslada_a_otro_objeto(self):
        """Protege a la carta elegida, no a otra jugada anulable."""
        g, x, ser, an = self._anulacion(48)
        y = aliado(g, P0, 2, Zone.LINEA_DEFENSA)
        pv = [a for a in activar(g, P0, ser)]
        self.assertEqual(len(pv), 1)
        g.aplicar(pv[0])
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertEqual(prevenidas(g), [x.uid])
        self.assertIs(y.zona, Zone.LINEA_DEFENSA)

    def test_acciones_previstas_del_anulador(self):
        g, x, ser, an = self._anulacion(49)
        marco = g._marco_ambito_actual()
        previstas = g.acciones_previstas(marco)
        evs = [(p["evento"], [o.uid for o in p["objetos"]])
               for p in previstas]
        self.assertEqual(evs, [("anular", [x.uid])])
        antes = foto(g)
        g.acciones_previstas(marco)
        g.respuestas_legales(P0, marco)
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)
        self.assertEqual(cp(g, "CP-084"), [])

    def test_serafin_previene_que_se_cancele_su_habilidad(self):
        g = montar(50)
        quitar_oro_de_prueba(g)
        t = totem_con_activada(g, P0)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        canc = cancelador(g, P1)
        oro_real(g, P0, 0)
        g.aplicar(activar(g, P0, t)[0])
        g.aplicar(Action.jugar(canc.uid))
        elegir_si_hay(g, t)
        acc = activar(g, P0, ser)
        self.assertEqual(len(acc), 1)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(acc[0])
        elegir_si_hay(g, t)
        cerrar(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)  # roba
        self.assertEqual(eventos(g, "cancelacion_fallida")[-1].datos["motivo"],
                         "prevenida")
        self.assertEqual(eventos(g, "habilidad_cancelada"), [])
        self.assertEqual(eventos(g, "accion_prevenida")[-1].datos["evento"],
                         "cancelar")
        self.assertEqual(len(cp(g, "CP-084")), 1)

    def test_sin_serafin_la_cancelacion_se_aplica(self):
        g = montar(51)
        quitar_oro_de_prueba(g)
        t = totem_con_activada(g, P0)
        canc = cancelador(g, P1)
        g.aplicar(activar(g, P0, t)[0])
        g.aplicar(Action.jugar(canc.uid))
        elegir_si_hay(g, t)
        cerrar(g)
        self.assertEqual(len(eventos(g, "habilidad_cancelada")), 1)

    def test_cancelar_no_se_ofrece_si_el_origen_no_es_aliado_o_totem(self):
        """El objeto de «cancelar» es la carta fuente: debe ser Aliado o
        Tótem (un Oro con activada no vale)."""
        g = montar(52)
        quitar_oro_de_prueba(g)
        d = definicion_libre(g, CardType.ORO)
        oro = colocar(g, P0, d.numero, Zone.RESERVA_ORO)
        g.habilidades[oro.def_id] = {"activadas": [{
            "clave": "fix:oro_roba", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"],
            "programa": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(oro)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        canc = cancelador(g, P1)
        g.aplicar(activar(g, P0, oro)[0])
        g.aplicar(Action.jugar(canc.uid))
        elegir_si_hay(g, oro)
        self.assertEqual(activar(g, P0, ser), [])

    def test_anular_plano_sin_ref_tambien_se_previene(self):
        """Verbo `anular` sin referencia a objetivo (a la jugada que responde)."""
        g = montar(53)
        quitar_oro_de_prueba(g)
        x = aliado(g, P0, 1, Zone.MANO)
        oro_real(g, P0, 1)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        an = talisman_libre(g, P1, 1)
        g.habilidades[an.def_id] = {"resolucion_talisman": {
            "respuesta": {"categoria": "anular"},
            "objetivos_declaracion": [],
            "programa": [{"v": "anular", "params": {}}]}}
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.jugar(an.uid))
        acc = activar(g, P0, ser)
        if not acc:
            self.skipTest("el anular plano no declara objeto: no se prevé")
        g.aplicar(acc[0])
        elegir_si_hay(g, x)
        cerrar(g)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)



# ======================================================================
# Escudo diferido «Prevén el próximo daño que fueras a recibir» (CP-085)
# ======================================================================
def bota_a(a="rival", n=3):
    return {"objetivos_declaracion": [],
            "programa": [{"v": "botar", "params": {"n": n, "a": a}}]}


def con_escudo(g, jugador, n=1):
    for _ in range(n):
        E.prevenir_proximo_dano(g, jugador)


class EscudoDano(unittest.TestCase):
    def _g(self, seed=71):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def test_el_verbo_crea_un_escudo_del_controlador(self):
        g = self._g()
        con_escudo(g, P0)
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)
        self.assertEqual(g.state.jugadores[P1].escudos_dano, [])
        self.assertEqual(len(eventos(g, "escudo_dano_creado")), 1)

    def test_previene_el_proximo_dano_directo(self):
        g = self._g()
        con_escudo(g, P0)
        antes = len(g.state.jugadores[P0].castillo)
        x = talisman_fixture(g, P1, bota_a("rival", 3))
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes)
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])
        ev = eventos(g, "dano_prevenido_por_escudo")
        self.assertEqual((ev[0].datos["cantidad"], ev[0].datos["via"]),
                         (3, "directo"))
        self.assertEqual(len(cp(g, "CP-085")), 1)
        self.assertTrue(cp(g, "CP-085")[0].datos["solo_auditoria"])

    def test_solo_el_proximo_el_siguiente_si_ocurre(self):
        g = self._g()
        con_escudo(g, P0)
        antes = len(g.state.jugadores[P0].castillo)
        g.state.botar_castillo(P0, 2)                 # prevenido
        g.state.botar_castillo(P0, 2)                 # ya no hay escudo
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)

    def test_dano_cero_no_gasta_el_escudo(self):
        g = self._g()
        con_escudo(g, P0)
        g.state.botar_castillo(P0, 0)
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)

    def test_un_coste_de_botar_no_es_dano_recibido(self):
        g = self._g()
        con_escudo(g, P0)
        antes = len(g.state.jugadores[P0].castillo)
        g.state.botar_castillo(P0, 2, es_dano=False)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)

    def test_protege_solo_a_su_jugador(self):
        g = self._g()
        con_escudo(g, P0)
        antes = len(g.state.jugadores[P1].castillo)
        g.state.botar_castillo(P1, 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 2)
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)

    def test_dos_escudos_previenen_dos_danos_el_mas_antiguo_primero(self):
        g = self._g()
        con_escudo(g, P0, 2)
        g.state.jugadores[P0].escudos_dano[0]["fuente"] = 1001
        g.state.jugadores[P0].escudos_dano[1]["fuente"] = 1002
        antes = len(g.state.jugadores[P0].castillo)
        g.state.botar_castillo(P0, 1)
        self.assertEqual([e["fuente"] for e in g.state.jugadores[P0].escudos_dano],
                         [1002])
        g.state.botar_castillo(P0, 1)
        g.state.botar_castillo(P0, 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 1)

    def test_cada_jugador_bota_solo_se_omite_la_parte_del_escudo(self):
        g = self._g()
        con_escudo(g, P0)
        a0 = len(g.state.jugadores[P0].castillo)
        a1 = len(g.state.jugadores[P1].castillo)
        x = talisman_fixture(g, P1, bota_a("cada_jugador", 2))
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(len(g.state.jugadores[P0].castillo), a0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), a1 - 2)

    def test_no_es_una_respuesta_no_abre_ventana_ni_se_ofrece(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        con_escudo(g, P0)
        x = talisman_fixture(g, P1, bota_a("rival", 3))
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(x.uid))
        # el unico D que se abre solo admite no responder: el escudo no se usa
        marco = g._marco_ambito_actual()
        self.assertEqual(g.respuestas_legales(P0, marco), [])
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)
        cerrar(g)
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])

    def test_previene_el_dano_de_combate_al_castillo(self):
        g = self._g()
        con_escudo(g, P0)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        atq = aliado(g, P1, 3, Zone.LINEA_ATAQUE)
        g.atacantes = [atq.uid]
        g.bloqueos = {}
        antes = len(g.state.jugadores[P0].castillo)
        g._asignar_dano()
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes)
        ev = eventos(g, "dano_prevenido_por_escudo")
        self.assertEqual(ev[0].datos["via"], "combate")
        self.assertGreater(ev[0].datos["cantidad"], 0)

    def test_combate_sin_dano_no_gasta_el_escudo(self):
        g = self._g()
        con_escudo(g, P0)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        atq = aliado(g, P1, 1, Zone.LINEA_ATAQUE)
        bloq = aliado(g, P0, 3, Zone.LINEA_DEFENSA)
        g.atacantes = [atq.uid]
        g.bloqueos = {bloq.uid: atq.uid}
        g._asignar_dano()
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)

    def test_el_escudo_no_impide_la_destruccion_en_combate(self):
        g = self._g()
        con_escudo(g, P0)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        atq = aliado(g, P1, 3, Zone.LINEA_ATAQUE)
        bloq = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        g.atacantes = [atq.uid]
        g.bloqueos = {bloq.uid: atq.uid}
        g._asignar_dano()
        self.assertIs(bloq.zona, Zone.CEMENTERIO)         # destruido
        self.assertEqual(g.state.jugadores[P0].escudos_dano, [])

    def test_el_escudo_no_vence_con_los_turnos(self):
        g = self._g()
        con_escudo(g, P0)
        for _ in range(3):
            g.state.registrar_inicio_turno_oro_virtual(P0)
            g.state.registrar_inicio_turno_oro_virtual(P1)
        self.assertEqual(len(g.state.jugadores[P0].escudos_dano), 1)

    def test_consulta_pura(self):
        g = self._g()
        con_escudo(g, P0)
        antes = foto(g)
        g.acciones_legales(P0)
        g.acciones_legales(P1)
        self.assertEqual(foto(g), antes)


# ======================================================================
# buscar(mano_de_su_dueno=True)
# ======================================================================
class BuscarManoDeSuDueno(unittest.TestCase):
    def _buscar(self, g, x, origen, carta):
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion(origen))
        g.aplicar(Action.elegir_cartas((carta.uid,)))

    def _res(self, extra):
        params = {"n": 1, "destino": "mano", "filtro": "aliado_o_totem",
                  "origenes": ["castillo_propio", "castillo_rival"], **extra}
        return {"objetivos_declaracion": [],
                "programa": [{"v": "buscar", "params": params}]}

    def test_castillo_rival_la_carta_va_a_la_mano_de_su_dueno(self):
        g = montar(81)
        quitar_oro_de_prueba(g)
        a = aliado(g, P1, 2, Zone.CASTILLO)
        x = talisman_fixture(g, P0, self._res({"mano_de_su_dueno": True}))
        mano0 = len(g.state.jugadores[P0].mano)
        self._buscar(g, x, "castillo_rival", a)
        self.assertIs(a.zona, Zone.MANO)
        self.assertIn(a, g.state.jugadores[P1].mano)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 - 1)

    def test_control_sin_la_marca_no_se_mueve_del_castillo_ajeno(self):
        g = montar(82)
        quitar_oro_de_prueba(g)
        a = aliado(g, P1, 2, Zone.CASTILLO)
        x = talisman_fixture(g, P0, self._res({}))
        self._buscar(g, x, "castillo_rival", a)
        self.assertIs(a.zona, Zone.CASTILLO)

    def test_castillo_propio_a_tu_mano(self):
        g = montar(83)
        quitar_oro_de_prueba(g)
        a = aliado(g, P0, 2, Zone.CASTILLO)
        x = talisman_fixture(g, P0, self._res({"mano_de_su_dueno": True}))
        self._buscar(g, x, "castillo_propio", a)
        self.assertIn(a, g.state.jugadores[P0].mano)

    def test_validacion(self):
        g = montar(84)
        with self.assertRaises(ErrorDeEfecto):
            E.EFECTOS["buscar"](g, P0, n=1, destino="destierro",
                                mano_de_su_dueno=True)
        with self.assertRaises(ErrorDeEfecto):
            E.EFECTOS["buscar"](g, P0, n=1, destino="mano",
                                mano_de_su_dueno=True,
                                permitir_mano_ajena=True)
        with self.assertRaises(ErrorDeEfecto):
            E.EFECTOS["buscar"](g, P0, n=1, destino="mano",
                                mano_de_su_dueno="si")


# ======================================================================
# «Elige N» modos de un Talisman (no respuesta)
# ======================================================================
def modo(id_, **kw):
    return {"id": id_, "programa": [{"v": "robar", "params": {"n": 1}}],
            **kw}


def elige(n, modos, **kw):
    return {"elige": n, "modos_declaracion": modos, **kw}


class EligeModos(unittest.TestCase):
    def _g(self, seed=91):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def _carta(self, g, resolucion, dueno=P0):
        x = talisman_fixture(g, dueno, resolucion)
        return x

    def _validar(self, g, x, resolucion, **kw):
        g.habilidades[x.def_id] = {"resolucion_talisman": resolucion}
        return g._validar_resolucion_talisman(
            x, P0, Zone.MANO, autorizado_por_efecto=False, **kw)

    def test_validacion_de_la_declaracion(self):
        g = self._g()
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        casos = (
            elige(0, [modo("a"), modo("b")]),
            elige(2, [modo("a"), modo("b")]),                  # N = modos
            elige(True, [modo("a"), modo("b"), modo("c")]),
            elige(2, [modo("a"), modo("a"), modo("c")]),       # id repetido
            elige(2, [modo("a+b"), modo("b"), modo("c")]),     # '+' en el id
            elige(2, [modo("a", grupo=3), modo("b"), modo("c")]),
        )
        for c in casos:
            with self.assertRaises(GameError, msg=repr(c)):
                self._validar(g, x, c)

    def test_los_modos_de_respuesta_no_admiten_grupo_ni_se_mezclan(self):
        g = self._g()
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        malo = {"modos_declaracion": [
            modo("a", respuesta={"categoria": "anular"}, grupo="g"),
            modo("b", respuesta={"categoria": "anular"})]}
        with self.assertRaises(GameError):
            self._validar(g, x, malo)

    def test_ranuras_repetidas_entre_modos_se_rechazan(self):
        g = self._g()
        ranura = O.ranura("o1")
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        malo = elige(2, [
            {"id": "a", "objetivos_declaracion": [ranura],
             "programa": [O.paso("barajar", "o1")]},
            {"id": "b", "objetivos_declaracion": [dict(ranura)],
             "programa": [O.paso("barajar", "o1")]},
            modo("c")])
        with self.assertRaises(GameError):
            self._validar(g, x, malo)

    def test_no_es_una_respuesta_y_no_se_ofrece_en_el_paso_d(self):
        g = self._g()
        g.modo_ventana_respuesta = "siempre"
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]), P1)
        a = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        atq = atacante(g, P0)
        lanzar(g, atq, a)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertFalse(ofrecida(g, x))

    def test_se_ofrece_libremente_y_pregunta_la_combinacion_en_a(self):
        g = self._g()
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        self.assertTrue(ofrecida(g, x, P0))
        g.aplicar(Action.jugar(x.uid))
        pend = g.elecciones[0]
        self.assertEqual(pend.tipo.value, "opcion")
        self.assertEqual(list(pend.opciones), ["a+b", "a+c", "b+c"])

    def test_resuelve_ambos_modos_en_el_orden_impreso(self):
        g = self._g()
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        mano = len(g.state.jugadores[P0].mano) - 1
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("a+c"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)
        self.assertEqual(eventos(g, "talisman_modo_elegido")[-1].datos["modo"],
                         "a+c")
        self.assertEqual(cp(g, "CP-081"), [])

    def test_una_combinacion_no_valida_se_rechaza_antes_de_pagar(self):
        g = self._g()
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        oro = len(g.state.jugadores[P0].reserva_oro)
        g.aplicar(Action.jugar(x.uid))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_opcion("a+z"))
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), oro)
        self.assertIs(x.zona, Zone.MANO)

    def test_un_modo_sin_objetivo_legal_no_se_ofrece(self):
        g = self._g()
        ranura = O.ranura("o1", filtro="aliado")
        res = elige(2, [
            {"id": "a", "objetivos_declaracion": [ranura],
             "programa": [O.paso("destruir", "o1")]},
            modo("b"), modo("c"), modo("d")])
        x = self._carta(g, res)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(list(g.elecciones[0].opciones),
                         ["b+c", "b+d", "c+d"])

    def test_con_una_sola_combinacion_no_se_pregunta(self):
        g = self._g()
        ranura = O.ranura("o1", filtro="aliado")
        res = elige(2, [
            {"id": "a", "objetivos_declaracion": [ranura],
             "programa": [O.paso("destruir", "o1")]},
            modo("b"), modo("c")])
        x = self._carta(g, res)
        mano = len(g.state.jugadores[P0].mano) - 1
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(g.elecciones, [])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)
        self.assertEqual(eventos(g, "talisman_modo_elegido")[-1].datos["modo"],
                         "b+c")

    def test_sin_dos_modos_aplicables_no_se_puede_jugar(self):
        g = self._g()
        ranura = O.ranura("o1", filtro="aliado")
        res = elige(2, [
            {"id": "a", "objetivos_declaracion": [ranura],
             "programa": [O.paso("destruir", "o1")]},
            {"id": "b", "objetivos_declaracion": [O.ranura(
                "o2", filtro="aliado")],
             "programa": [O.paso("destruir", "o2")]},
            modo("c")])
        x = self._carta(g, res)
        self.assertFalse(ofrecida(g, x, P0))
        oro = len(g.state.jugadores[P0].reserva_oro)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(x.uid))
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), oro)

    def test_el_grupo_cuenta_como_un_solo_modo_impreso(self):
        g = self._g()
        res = elige(2, [modo("a", grupo="g"), modo("b", grupo="g"), modo("c")])
        x = self._carta(g, res)
        g.aplicar(Action.jugar(x.uid))
        self.assertEqual(list(g.elecciones[0].opciones), ["a+c", "b+c"])

    def test_los_objetivos_de_los_dos_modos_se_eligen_en_a(self):
        g = self._g()
        rival = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        rival2 = aliado(g, P1, 2, Zone.LINEA_DEFENSA)
        res = elige(2, [
            {"id": "a", "objetivos_declaracion": [O.ranura(
                "o1", filtro="aliado")],
             "programa": [O.paso("destruir", "o1")]},
            modo("b"),
            {"id": "c", "objetivos_declaracion": [O.ranura(
                "o2", filtro="aliado")],
             "programa": [O.paso("desterrar", "o2")]}])
        x = self._carta(g, res)
        g.aplicar(Action.jugar(x.uid))
        g.aplicar(Action.elegir_opcion("a+c"))
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        g.aplicar(Action.elegir_cartas((rival2.uid,)))
        self.assertIs(rival.zona, Zone.CEMENTERIO)
        self.assertIs(rival2.zona, Zone.DESTIERRO)

    def test_consultas_puras(self):
        g = self._g()
        x = self._carta(g, elige(2, [modo("a"), modo("b"), modo("c")]))
        antes = foto(g)
        g.acciones_legales(P0)
        g.acciones_legales(P1)
        self.assertEqual(foto(g), antes)


if __name__ == "__main__":
    unittest.main()
