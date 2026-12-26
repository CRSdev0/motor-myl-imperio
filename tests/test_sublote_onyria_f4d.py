"""Sublote F4-D de Onyria: 7 diseños únicos / 9 fichas (cierre 384/384).

Cubre:
* 3002 / 3162 Sherlock Holmes (Aliado Caballero, base + Legendaria) — AMB-459
* 3009 / 3169 Cthulhu (Aliado Sombra, base + Legendaria) — AMB-460
* 3020 Jabberwocky (Aliado Dragón)
* 3267 Inti (Aliado Eterno) — AMB-461
* 3324 Nombre de Horus (Oro)
* 3337 Líder del Comité (Aliado Bestia / Faerie)
* 3358 Regresa la Razón (Talismán)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.actions import ActionType  # noqa: E402
from myl.engine.cards import CardDef, CardInst, CardType, estado_temporal  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, neutralizar_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306          # Oro sin habilidad
ALIADO_C1 = 3041        # Mr. Hyde (Aliado Bestia, coste 1, F0)
ALIADO_C1_F3 = 3044     # Nemo (Aliado Caballero, coste 1, F3)
ALIADO_C2 = 3018        # Moby Dick (Aliado Bestia, coste 2, F3)
ALIADO_C4 = 3003        # Padre Dagon (Aliado Dragón, coste 4, F6)
TOTEM_ACT = 3033        # Londres (Tótem con habilidad activada sin coste)
TOTEM_C1 = 3360         # Cueva de Montesinos (Tótem coste 1)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _relleno_castillos(g, n=8):
    for _ in range(n):
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)


def _neutralizar(g, inst):
    neutralizar_onyria(g, g.db.get(inst.def_id))


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.prioridad = jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.ventana_oro_abierta = True
    g.primer_turno = False


def _tiene_kw(g, inst, flag):
    return bool(C.keywords_con_auras(g, inst) & flag)


def _pasar_respuestas(g, max_pasos=25):
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _elegir_opcion(g, opcion):
    _pasar_respuestas(g)
    g.aplicar(Action.elegir_opcion(opcion))
    _pasar_respuestas(g)


def _elegir_cartas(g, uids):
    _pasar_respuestas(g)
    g.aplicar(Action.elegir_cartas(tuple(uids)))
    _pasar_respuestas(g)


def _elegir_orden(g, uids):
    _pasar_respuestas(g)
    for uid in uids:
        g.aplicar(Action.elegir_orden(uid))
    _pasar_respuestas(g)


def _responder_opcional(g, aceptar=True):
    _pasar_respuestas(g)
    pend = g.elecciones[0]
    if pend.tipo.name == "OPCION":
        g.aplicar(Action.elegir_opcion("si" if aceptar else "no"))
    else:
        if aceptar:
            g.aplicar(Action.elegir_cartas(tuple(pend.candidatos)))
        else:
            g.aplicar(Action.elegir_cartas(()))
    _pasar_respuestas(g)


def _declarar_ataque(g, atacante):
    atacante.turno_entrada_juego = 0
    g.state.tp = TP.INICIO_BATALLA
    g.auto_avanzar()
    assert g.state.tp is TP.DECLARAR_ATAQUE
    g.aplicar(Action.atacar((atacante.uid,)))
    _pasar_respuestas(g)


def _registrar_def_sintetica(g, def_id, nombre, tipo, coste, programa):
    g.db._defs[def_id] = CardDef(
        id=def_id,
        numero=str(def_id),
        nombre=nombre,
        slug=nombre.lower(),
        tipo=tipo,
        raza="Sin Raza",
        raza_slug="noraza",
        rareza="Comun",
        coste_oro=coste,
        fuerza=2 if tipo is CardType.ALIADO else None,
        habilidad="",
        sabores="",
        palabras_clave=(),
        ilustrador="",
    )
    g.habilidades[def_id] = programa


def _colocar_sintetica(g, jugador, def_id, zona):
    d = g.db.get(def_id)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _talisman_anulador(g, def_id=99001):
    _registrar_def_sintetica(
        g, def_id, f"AnuladorTest{def_id}", CardType.TALISMAN, 0,
        {
            "resolucion_talisman": {
                "respuesta": {"categoria": "anular"},
                "objetivos_declaracion": [
                    {
                        "clave": "jugada",
                        "clase": "jugada_en_curso",
                        "de": "cualquiera",
                        "n": 1,
                        "minimo": 1,
                    }
                ],
                "programa": [
                    {"v": "anular", "params": {"carta": {"ref": "jugada"}}}
                ],
            }
        },
    )


def _talisman_cancelador(g, def_id=99002):
    _registrar_def_sintetica(
        g, def_id, f"CanceladorTest{def_id}", CardType.TALISMAN, 0,
        {
            "resolucion_talisman": {
                "respuesta": {"categoria": "cancelar"},
                "objetivos_declaracion": [
                    {
                        "clave": "hab",
                        "clase": "habilidad_en_curso",
                        "de": "cualquiera",
                        "n": 1,
                        "minimo": 1,
                    }
                ],
                "programa": [
                    {"v": "cancelar", "params": {"carta": {"ref": "hab"}}}
                ],
            }
        },
    )


# =========================================================================
# 1. #3002 / #3162 Sherlock Holmes (AMB-459)
# =========================================================================

class TestSherlockHolmes(unittest.TestCase):

    def _verificar_no_cancelable(self, cid: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 4)
        _talisman_cancelador(g)
        canc = _colocar_sintetica(g, P1, 99002, Zone.MANO)
        sh = colocar_onyria(g, P0, cid, Zone.MANO)
        g.aplicar(Action.jugar(sh.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == canc.uid
                    for a in g.acciones_legales(P1)),
                f"#{cid} Sherlock Holmes no debe permitir cancelar su habilidad",
            )

    def _verificar_etb_en_juego(self, cid: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 5)
        oro_rival = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        tot_rival = colocar_onyria(g, P1, TOTEM_C1, Zone.LINEA_APOYO)
        ali_rival = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)
        _neutralizar(g, tot_rival)
        _neutralizar(g, ali_rival)
        sh = colocar_onyria(g, P0, cid, Zone.MANO)
        mano_antes = len(g.state.jugadores[P0].mano) - 1

        g.aplicar(Action.jugar(sh.uid))
        _pasar_respuestas(g)
        _elegir_opcion(g, "en_juego")
        self.assertTrue(g.elecciones)
        cands = set(g.elecciones[0].candidatos)
        self.assertNotIn(oro_rival.uid, cands)
        self.assertIn(tot_rival.uid, cands)
        self.assertIn(ali_rival.uid, cands)
        _elegir_cartas(g, (tot_rival.uid, ali_rival.uid))

        for c in (tot_rival, ali_rival):
            self.assertIs(g.state.tipo_efectivo(c), CardType.ALIADO)
            self.assertEqual(g.fuerza_efectiva(c), 3)
            self.assertTrue(C.silenciada(g, c))
            self.assertEqual(c.controller, P0)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        self.assertTrue(estado_temporal(sh, "no_sale"))
        self.assertTrue(estado_temporal(tot_rival, "no_sale"))

    def _verificar_tope_castillo_y_ataque(self, cid: int, rama: str, n_esperado: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        sh = colocar_onyria(g, P0, cid, Zone.LINEA_DEFENSA)
        dueno_tope = P0 if "propio" in rama else P1
        topes = list(g.state.jugadores[dueno_tope].castillo)[:n_esperado]
        mano_antes = len(g.state.jugadores[P0].mano)

        _declarar_ataque(g, sh)
        _elegir_opcion(g, rama)

        for c in topes:
            self.assertTrue(c.zona.en_juego)
            self.assertIs(g.state.tipo_efectivo(c), CardType.ALIADO)
            self.assertEqual(g.fuerza_efectiva(c), 3)
            self.assertTrue(C.silenciada(g, c))
            self.assertEqual(c.controller, P0)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        self.assertTrue(estado_temporal(sh, "no_sale"))

    def test_c3002_no_se_puede_cancelar(self):
        self._verificar_no_cancelable(3002)

    def test_c3002_etb_en_juego_no_oro_gana_control_roba_y_no_sale(self):
        self._verificar_etb_en_juego(3002)

    def test_c3002_ataque_tope_castillo_propio_y_rival(self):
        self._verificar_tope_castillo_y_ataque(3002, "tope_propio_2", 2)
        self._verificar_tope_castillo_y_ataque(3002, "tope_rival_1", 1)

    def test_c3162_variante_no_se_puede_cancelar(self):
        self._verificar_no_cancelable(3162)

    def test_c3162_variante_etb_en_juego_no_oro_gana_control(self):
        self._verificar_etb_en_juego(3162)

    def test_c3162_variante_ataque_tope_castillo_rival(self):
        self._verificar_tope_castillo_y_ataque(3162, "tope_rival_2", 2)


# =========================================================================
# 2. #3009 / #3169 Cthulhu (AMB-460)
# =========================================================================

class TestCthulhu(unittest.TestCase):

    def _verificar_exhumar_y_etb_suma_3(self, cid: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 4)
        c1 = colocar_onyria(g, P1, ALIADO_C1_F3, Zone.LINEA_DEFENSA)  # coste 1
        c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)     # coste 2
        c4 = colocar_onyria(g, P1, ALIADO_C4, Zone.LINEA_DEFENSA)     # coste 4 (>3)
        _neutralizar(g, c1)
        _neutralizar(g, c2)
        _neutralizar(g, c4)
        cth = colocar_onyria(g, P0, cid, Zone.MANO)
        self.assertTrue(_tiene_kw(g, cth, K.KW_EXHUMAR))

        g.aplicar(Action.jugar(cth.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertNotIn(c4.uid, pend.candidatos)
        # c1 (1) + c2 (2) = 3 <= 3: válido
        _elegir_cartas(g, (c1.uid, c2.uid))
        for c in (c1, c2):
            self.assertIs(g.state.tipo_efectivo(c), CardType.ALIADO)
            self.assertTrue(C.silenciada(g, c))
            self.assertEqual(c.controller, P0)

    def _verificar_activada_escala_2n(self, cid: int):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        cth = colocar_onyria(g, P0, cid, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        _neutralizar(g, otro)
        # N = 2 Aliados controlados -> destierra 2 del tope y baraja hasta 2*2 = 4
        cem_rival = [
            colocar_onyria(g, P1, ORO_SIN, Zone.CEMENTERIO) for _ in range(5)
        ]
        dest_rival_antes = len(g.state.jugadores[P1].destierro)
        cast_rival_antes = len(g.state.jugadores[P1].castillo)

        # DAR A: choose both public zones and CEM identities before D.
        acts = activaciones_onyria(g, cth, P0)
        roots = g._activadas_de(cth)
        modes = {roots[0 if a.objetivo is None else a.objetivo]["opcion"]: a for a in acts}
        self.assertEqual(set(modes), {
            "castillo_propio__cem_propio", "castillo_propio__cem_rival",
            "castillo_rival__cem_propio", "castillo_rival__cem_rival",
        })
        g.aplicar(modes["castillo_rival__cem_rival"])
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "CARTAS")
        self.assertEqual(g.elecciones[0].maximo, 4)
        self.assertEqual(g.elecciones[0].minimo, 0)
        self.assertEqual(set(g.elecciones[0].candidatos), {c.uid for c in cem_rival})
        self.assertEqual(len(g.state.jugadores[P1].destierro), dest_rival_antes)
        self.assertEqual(len(g.state.jugadores[P1].castillo), cast_rival_antes)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 5)
        _elegir_cartas(g, tuple(c.uid for c in cem_rival[:4]))
        self.assertEqual(len(g.state.jugadores[P1].destierro), dest_rival_antes + 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), cast_rival_antes + 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 1)
        self.assertIs(cem_rival[4].zona, Zone.CEMENTERIO)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cem_rival[:4]))
        self.assertEqual(len(activaciones_onyria(g, cth, P0)), 0)

    def test_c3009_exhumar_y_etb_convierte_suma_3_gana_control(self):
        self._verificar_exhumar_y_etb_suma_3(3009)

    def test_c3009_activada_escala_destierro_n_y_baraja_2n(self):
        self._verificar_activada_escala_2n(3009)

    def test_c3169_variante_exhumar_y_etb_convierte_suma_3(self):
        self._verificar_exhumar_y_etb_suma_3(3169)

    def test_c3169_variante_activada_escala_2n(self):
        self._verificar_activada_escala_2n(3169)


# =========================================================================
# 3. #3020 Jabberwocky
# =========================================================================

class TestJabberwocky(unittest.TestCase):

    def test_c3020_reduce_coste_si_no_controlas_aliado_coste_1(self):
        g = partida_onyria()
        _vigilia(g, P0)
        jab = colocar_onyria(g, P0, 3020, Zone.MANO)
        self.assertEqual(g.coste_efectivo(jab), 1)
        a2 = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        _neutralizar(g, a2)
        self.assertEqual(g.coste_efectivo(jab), 1)
        a1 = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        _neutralizar(g, a1)
        self.assertEqual(g.coste_efectivo(jab), 2)

    def test_c3020_no_anular_ni_cancelar(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 5)
        _oros(g, P0, 2)
        _talisman_anulador(g)
        _talisman_cancelador(g)
        anul = _colocar_sintetica(g, P1, 99001, Zone.MANO)
        canc = _colocar_sintetica(g, P1, 99002, Zone.MANO)
        jab = colocar_onyria(g, P0, 3020, Zone.MANO)

        g.aplicar(Action.jugar(jab.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == anul.uid
                    for a in g.acciones_legales(P1))
            )
            g.aplicar(Action.no_responder())
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == canc.uid
                    for a in g.acciones_legales(P1))
            )

    def test_c3020_etb_convierte_primera_castillo_rival_en_oro_pagado(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 5)
        _oros(g, P0, 2)
        tope = g.state.jugadores[P1].castillo[0]
        jab = colocar_onyria(g, P0, 3020, Zone.MANO)
        g.aplicar(Action.jugar(jab.uid))
        _pasar_respuestas(g)
        self.assertIs(tope.zona, Zone.ORO_PAGADO)
        self.assertEqual(tope.controller, P0)
        self.assertIs(g.state.tipo_efectivo(tope), CardType.ORO)
        self.assertTrue(C.silenciada(g, tope))

    def test_c3020_ataque_convierte_primera_castillo_rival_en_oro_pagado(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 5)
        jab = colocar_onyria(g, P0, 3020, Zone.LINEA_DEFENSA)
        tope = g.state.jugadores[P1].castillo[0]
        _declarar_ataque(g, jab)
        self.assertIs(tope.zona, Zone.ORO_PAGADO)
        self.assertEqual(tope.controller, P0)
        self.assertIs(g.state.tipo_efectivo(tope), CardType.ORO)
        self.assertTrue(C.silenciada(g, tope))


# =========================================================================
# 4. #3267 Inti (AMB-461)
# =========================================================================

class TestInti(unittest.TestCase):

    def test_c3267_unica_indestructible_inmune_anular_y_etb_baraja(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 5)
        inti = colocar_onyria(g, P0, 3267, Zone.MANO)
        # Official INM-058 front, SHA 88040D86787F8DCA72876F589658DCF32C3A74BD2D0D6A7DA8E706972FEBC7F3.
        self.assertTrue(_tiene_kw(g, inti, K.KW_UNICA))
        self.assertTrue(_tiene_kw(g, inti, K.KW_INDESTERRABLE))
        self.assertFalse(_tiene_kw(g, inti, K.KW_INDESTRUCTIBLE))
        # Con 2 Tótem: aún NO tiene inmunidad condicional a anular
        t1 = colocar_onyria(g, P0, TOTEM_C1, Zone.LINEA_APOYO)
        t2 = colocar_onyria(g, P0, TOTEM_C1, Zone.LINEA_APOYO)
        _neutralizar(g, t1)
        self.assertNotIn("anular", g.inmunidades_condicionales_de(inti, P0))
        # Con 3 Tótem: SÍ es inmune a anular
        t3 = colocar_onyria(g, P0, TOTEM_C1, Zone.LINEA_APOYO)
        self.assertIn("anular", g.inmunidades_condicionales_de(inti, P0))

        tot_rival = colocar_onyria(g, P1, TOTEM_C1, Zone.LINEA_APOYO)
        ali_prop = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        ali_rival = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)
        _neutralizar(g, ali_prop)
        _neutralizar(g, ali_rival)

        g.aplicar(Action.jugar(inti.uid))
        _pasar_respuestas(g)

        self.assertIs(tot_rival.zona, Zone.CASTILLO)
        self.assertIs(ali_prop.zona, Zone.CASTILLO)
        self.assertIs(ali_rival.zona, Zone.CASTILLO)
        self.assertTrue(inti.zona.en_juego)
        self.assertTrue(t1.zona.en_juego)
        self.assertTrue(t2.zona.en_juego)
        self.assertTrue(t3.zona.en_juego)
        causa=colocar_onyria(g,P1,3251,Zone.MANO)
        self.assertFalse(g.puede_desterrar(inti,fuente=causa))
        self.assertTrue(g.puede_destruir(inti,fuente=causa))
        self.assertEqual(E.desterrar(g,P1,carta=inti.uid,fuente=causa,a="rival"),[])
        self.assertTrue(inti.zona.en_juego)
        self.assertIn(inti.uid,E.destruir(g,P1,carta=inti.uid,fuente=causa))
        self.assertIs(inti.zona,Zone.CEMENTERIO)

    def test_c3267_activada_totem_en_juego_rival_y_cementerio_propio(self):
        # Caso A: activar habilidad activada de un Tótem OPONENTE en juego (#3033 Londres)
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 3)
        inti = colocar_onyria(g, P0, 3267, Zone.LINEA_DEFENSA)
        tot_rival = colocar_onyria(g, P1, TOTEM_ACT, Zone.LINEA_APOYO)
        self.assertEqual(len(activaciones_onyria(g, tot_rival, P0)), 0)

        acts_inti = activaciones_onyria(g, inti, P0)
        self.assertEqual(len(acts_inti), 1)
        g.aplicar(acts_inti[0])
        _pasar_respuestas(g)
        self.assertTrue(
            any(e.tipo == "permiso_activar_fuera" for e in g.state.log.events)
        )
        acts_tot = activaciones_onyria(g, tot_rival, P0)
        self.assertGreaterEqual(len(acts_tot), 1)

        # Caso B: activar habilidad activada de un Tótem en TU Cementerio,
        # pero NO en Cementerio rival ni de un Aliado en tu Cementerio
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 6)
        _oros(g2, P0, 3)
        inti2 = colocar_onyria(g2, P0, 3267, Zone.LINEA_DEFENSA)
        tot_cem_p0 = colocar_onyria(g2, P0, TOTEM_ACT, Zone.CEMENTERIO)
        tot_cem_p1 = colocar_onyria(g2, P1, TOTEM_ACT, Zone.CEMENTERIO)
        ali_cem_p0 = colocar_onyria(g2, P0, 3009, Zone.CEMENTERIO)

        self.assertEqual(len(activaciones_onyria(g2, tot_cem_p0, P0)), 0)
        g2.aplicar(activaciones_onyria(g2, inti2, P0)[0])
        _pasar_respuestas(g2)

        self.assertGreaterEqual(len(activaciones_onyria(g2, tot_cem_p0, P0)), 1)
        self.assertEqual(len(activaciones_onyria(g2, tot_cem_p1, P0)), 0)
        self.assertEqual(len(activaciones_onyria(g2, ali_cem_p0, P0)), 0)

        # Caso C: activar un Tótem PROPIO en juego NO consume el permiso de Inti;
        # luego se puede activar efectivamente el Tótem del Cementerio.
        tot_propio = colocar_onyria(g2, P0, TOTEM_ACT, Zone.LINEA_APOYO)
        acts_propio = activaciones_onyria(g2, tot_propio, P0)
        self.assertGreaterEqual(len(acts_propio), 1)
        g2.aplicar(acts_propio[0])
        _pasar_respuestas(g2)
        if g2.elecciones:
            _elegir_cartas(g2, (g2.elecciones[0].candidatos[0],))
        self.assertEqual(g2.state.permisos_activar_fuera[-1]["usadas"], 0)
        acts_cem = activaciones_onyria(g2, tot_cem_p0, P0)
        self.assertGreaterEqual(len(acts_cem), 1)
        g2.aplicar(acts_cem[0])
        _pasar_respuestas(g2)
        if g2.elecciones:
            _elegir_cartas(g2, (g2.elecciones[0].candidatos[0],))
        self.assertEqual(g2.state.permisos_activar_fuera[-1]["usadas"], 1)
        self.assertEqual(len(activaciones_onyria(g2, tot_cem_p0, P0)), 0)


# =========================================================================
# 5. #3324 Nombre de Horus
# =========================================================================

class TestNombreDeHorus(unittest.TestCase):

    def test_c3324_no_se_puede_cancelar_y_castillo_oponente_destierra_3(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _talisman_cancelador(g)
        canc = _colocar_sintetica(g, P1, 99002, Zone.MANO)
        horus = colocar_onyria(g, P0, 3324, Zone.MANO)
        top6_rival = list(g.state.jugadores[P1].castillo)[:6]

        g.aplicar(Action.oro(horus.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == canc.uid
                    for a in g.acciones_legales(P1))
            )
            _pasar_respuestas(g)
        _responder_opcional(g, aceptar=True)
        _elegir_opcion(g, "castillo_oponente")
        _elegir_cartas(g, (top6_rival[0].uid,))
        _elegir_cartas(g, (top6_rival[1].uid,))
        _elegir_cartas(g, (top6_rival[2].uid,))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "ORDEN")
        _elegir_orden(g, (top6_rival[5].uid, top6_rival[4].uid, top6_rival[3].uid))

        for c in top6_rival[:3]:
            self.assertIs(c.zona, Zone.DESTIERRO)
            self.assertEqual(c.owner, P1)
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P1].castillo)[:3]],
            [top6_rival[5].uid, top6_rival[4].uid, top6_rival[3].uid],
        )

    def test_c3324_tu_castillo_1_mano_2_cementerio_y_ordena_resto(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        horus = colocar_onyria(g, P0, 3324, Zone.MANO)
        top6 = list(g.state.jugadores[P0].castillo)[:6]

        g.aplicar(Action.oro(horus.uid))
        _pasar_respuestas(g)
        _responder_opcional(g, aceptar=True)
        _elegir_opcion(g, "tu_castillo")
        _elegir_cartas(g, (top6[0].uid,))
        _elegir_cartas(g, (top6[1].uid,))
        _elegir_cartas(g, (top6[2].uid,))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "ORDEN")
        _elegir_orden(g, (top6[5].uid, top6[3].uid, top6[4].uid))

        self.assertIs(top6[0].zona, Zone.MANO)
        self.assertIs(top6[1].zona, Zone.CEMENTERIO)
        self.assertIs(top6[2].zona, Zone.CEMENTERIO)
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P0].castillo)[:3]],
            [top6[5].uid, top6[3].uid, top6[4].uid],
        )


# =========================================================================
# 6. #3337 Líder del Comité
# =========================================================================

class TestLiderDelComite(unittest.TestCase):

    def test_c3337_etb_roba_una(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 2)
        lider = colocar_onyria(g, P0, 3337, Zone.MANO)
        mano_antes = len(g.state.jugadores[P0].mano) - 1
        g.aplicar(Action.jugar(lider.uid))
        _pasar_respuestas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)

    def test_c3337_vigilia_descarta_mira_nombra_silencio_persistente_y_expira(self):
        g = partida_onyria()
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 6)
        lider = colocar_onyria(g, P0, 3337, Zone.LINEA_DEFENSA)
        descarte = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        moby_mesa = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)
        moby_mano = colocar_onyria(g, P1, ALIADO_C2, Zone.MANO)
        nombre_moby = g.state.nombre_de(moby_mesa)

        acts = activaciones_onyria(g, lider, P0)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g, (descarte.uid,))
        self.assertTrue(g.elecciones)
        _elegir_opcion(g, nombre_moby)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

        # Sacamos a Líder del Comité del juego: silencio y prohibición DEBEN persistir
        g.state.mover(lider, Zone.DESTIERRO, razon="test_salida")
        self.assertFalse(C.silenciada(g, moby_mesa))
        prohibida, _ = g.jugada_prohibida_por_nombre(P1, moby_mano)
        self.assertFalse(prohibida)

        # En el próximo turno (turno 3, turno de P1): sigue silenciada y prohibida
        g.state.turno = 3
        g.state.turno_de = P1
        g.state.tp = TP.AGRUPACION
        g.auto_avanzar()
        self.assertTrue(C.silenciada(g, moby_mesa))
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, moby_mano)[0])

        # Al llegar el próximo turno de P0 (turno 4 == hasta_turno): ambos expiran
        g.state.turno = 4
        g.state.turno_de = P0
        self.assertFalse(C.silenciada(g, moby_mesa))
        self.assertFalse(g.jugada_prohibida_por_nombre(P1, moby_mano)[0])


# =========================================================================
# 7. #3358 Regresa la Razón
# =========================================================================

class TestRegresaLaRazon(unittest.TestCase):

    def test_c3358_al_ser_anulado_genera_oro_arma(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 2)
        _talisman_anulador(g)
        anul = _colocar_sintetica(g, P1, 99001, Zone.MANO)
        ali = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        _neutralizar(g, ali)
        regresa = colocar_onyria(g, P0, 3358, Zone.MANO)
        oros_antes = g.state.jugadores[P0].oro_virtual

        g.aplicar(Action.jugar(regresa.uid))
        # P1 responde anulando Regresa la Razón
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        g.aplicar(Action.jugar(anul.uid))
        _pasar_respuestas(g)

        self.assertEqual(g.state.jugadores[P0].oro_virtual, oros_antes + 1)
        creditos = g.state.jugadores[P0].creditos_oro_virtual
        self.assertTrue(creditos)
        self.assertIn("Armas", creditos[-1].restriccion.tipos)

    def test_c3358_propias_a_mano_y_ordena_rival_usa_fuerza_impresa(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 2)
        # Moby Dick tiene Fuerza impresa 3; le damos +2 Fuerza temporal (efectiva 5)
        ali = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        _neutralizar(g, ali)
        E.modificar_fuerza(g, P0, ali.uid, 2)
        self.assertEqual(g.fuerza_efectiva(ali), 5)

        top3_p0 = list(g.state.jugadores[P0].castillo)[:3]
        top3_p1 = list(g.state.jugadores[P1].castillo)[:3]
        regresa = colocar_onyria(g, P0, 3358, Zone.MANO)

        g.aplicar(Action.jugar(regresa.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g, (ali.uid,))
        # Debe mirar 3 (Fuerza impresa), no 5
        _elegir_opcion(g, "propias_a_mano")
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "ORDEN")
        self.assertEqual(len(g.elecciones[0].candidatos), 3)
        _elegir_orden(g, (top3_p1[2].uid, top3_p1[1].uid, top3_p1[0].uid))

        for c in top3_p0:
            self.assertIs(c.zona, Zone.MANO)
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P1].castillo)[:3]],
            [top3_p1[2].uid, top3_p1[1].uid, top3_p1[0].uid],
        )

    def test_c3358_rivales_a_cementerio_y_ordena_propio(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        _oros(g, P0, 2)
        ali = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)  # Fuerza impresa 3
        _neutralizar(g, ali)
        top3_p0 = list(g.state.jugadores[P0].castillo)[:3]
        top3_p1 = list(g.state.jugadores[P1].castillo)[:3]
        regresa = colocar_onyria(g, P0, 3358, Zone.MANO)

        g.aplicar(Action.jugar(regresa.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g, (ali.uid,))
        _elegir_opcion(g, "rivales_a_cementerio")
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "ORDEN")
        _elegir_orden(g, (top3_p0[2].uid, top3_p0[0].uid, top3_p0[1].uid))

        for c in top3_p1:
            self.assertIs(c.zona, Zone.CEMENTERIO)
            self.assertEqual(c.owner, P1)
        self.assertEqual(
            [c.uid for c in list(g.state.jugadores[P0].castillo)[:3]],
            [top3_p0[2].uid, top3_p0[0].uid, top3_p0[1].uid],
        )

    def test_c3358_derrota_d17_no_deja_orden_pendiente(self):
        g = partida_onyria()
        _vigilia(g, P0)
        for _ in range(4):
            colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        _oros(g, P0, 2)
        ali = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)  # Fuerza impresa 3
        _neutralizar(g, ali)
        regresa = colocar_onyria(g, P0, 3358, Zone.MANO)

        g.aplicar(Action.jugar(regresa.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g, (ali.uid,))
        _elegir_opcion(g, "rivales_a_cementerio")

        self.assertEqual(g.state.ganador, P0)
        self.assertEqual(g.elecciones, [])


if __name__ == "__main__":
    unittest.main()
