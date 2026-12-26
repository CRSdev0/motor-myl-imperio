"""Sublote F4-C de Onyria: 8 diseños únicos / 12 fichas.

Cubre:
* 3001 / 3161 El Monstruo (Aliado Bestia, base + Legendaria)
* 3006 / 3166 Dhampir (Aliado Guerrero, base + Legendaria) — AMB-457
* 3022 Sombrerero Loco (Aliado Faerie)
* 3084 / 3183 Dorian Gray (Aliado Caballero, base + Foil) — AMB-458
* 3126 / 3225 Roderick Usher (Aliado Caballero, base + Foil)
* 3273 Endimión (Aliado Héroe)
* 3335 El Rey y el Verdugo (Aliado Caballero / Guerrero)
* 3375 Imentet (Aliado Faerie, Promo)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.actions import ActionType  # noqa: E402
from myl.engine.cards import CardDef, CardType  # noqa: E402
from myl.engine.oro_virtual import RestriccionOroVirtual  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ALIADO_BESTIA = 3018      # Moby Dick (Aliado Bestia, coste 2, F3)
ALIADO_FAERIE = 3005      # Peter Pan (Aliado Faerie, coste 2, F3)
ALIADO_HEROE = 3007       # Alicia (Aliado Héroe, coste 2, F2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado Caballero, coste 3, F5)
ALIADO_C4 = 3003          # Padre Dagon (Aliado Dragón, coste 4, F6)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)

FICHAS_F4C = (
    3001, 3161,
    3006, 3166,
    3022,
    3084, 3183,
    3126, 3225,
    3273,
    3335,
    3375,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _relleno_castillos(g, n=8):
    for _ in range(n):
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.ventana_oro_abierta = True
    g.primer_turno = False


def _fase_final(g, turno_de=P0, activo=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = turno_de
    g.state.activo = activo
    g.state.inactivo = 1 - activo
    g.state.prioridad = activo
    g.state.tp = TP.FASE_FINAL_LIBRE
    g.primer_turno = False


def _tiene_kw(g, inst, flag):
    return bool(C.keywords_con_auras(g, inst) & flag)


def _pasar_respuestas(g, max_pasos=20):
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _responder_opcional(g, aceptar=True):
    _pasar_respuestas(g)
    pend = g.elecciones[0]
    if pend.tipo.name == "OPCION":
        g.aplicar(Action.elegir_opcion("si" if aceptar else "no"))
    else:
        # En entrada:declarar_entrada, elegir los candidatos acepta; () declina
        if aceptar:
            g.aplicar(Action.elegir_cartas(tuple(pend.candidatos)))
        else:
            g.aplicar(Action.elegir_cartas(()))
    _pasar_respuestas(g)


def _elegir_opcion(g, opcion):
    _pasar_respuestas(g)
    g.aplicar(Action.elegir_opcion(opcion))
    _pasar_respuestas(g)


def _elegir_cartas(g, uids):
    _pasar_respuestas(g)
    pend = g.elecciones[0]
    clave = pend.clave
    g.aplicar(Action.elegir_cartas(tuple(uids)))
    # Si la elección era de rango variable y quedó abierta, confirmar enviando el mismo subconjunto
    if g.elecciones and g.elecciones[0].clave == clave and uids:
        g.aplicar(Action.elegir_cartas(tuple(uids)))
    _pasar_respuestas(g)


def _clave_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    if isinstance(idx, int) and 0 <= idx < len(decls):
        return decls[idx].get("clave", "")
    return ""


def _opcion_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    if isinstance(idx, int) and 0 <= idx < len(decls):
        d = decls[idx]
        return d.get("opcion") or d.get("opcion_id") or d.get("id")
    return None


def _activar(g, fuente, subclave="", opcion=None):
    accs = [
        a for a in activaciones_onyria(g, fuente)
        if (not subclave or subclave in _clave_de(g, fuente, a))
        and (opcion is None or _opcion_de(g, fuente, a) == opcion)
    ]
    if not accs:
        raise AssertionError(
            f"No hay activación disponible para {fuente.uid} "
            f"(subclave={subclave!r}, opcion={opcion!r})"
        )
    res = g.aplicar(accs[0])
    _pasar_respuestas(g)
    return res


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


def _talisman_destructor(g, def_id=99003):
    _registrar_def_sintetica(
        g, def_id, f"DestructorTest{def_id}", CardType.TALISMAN, 0,
        {
            "resolucion_talisman": {
                "objetivos_declaracion": [
                    {
                        "clave": "blanco",
                        "clase": "carta",
                        "zonas": ["en_juego"],
                        "de": "cualquiera",
                        "filtro": "aliado",
                        "n": 1,
                        "minimo": 1,
                    }
                ],
                "programa": [
                    {"v": "destruir", "params": {"carta": {"ref": "blanco"}}}
                ],
            }
        },
    )


class TestSubloteOnyriaF4C(unittest.TestCase):
    """Pruebas del sublote F4-C (12 fichas)."""

    # ------------------------------------------------------------------
    # #3001 / #3161 El Monstruo
    # ------------------------------------------------------------------

    def _check_monstruo_coste_e_inmunidad(self, def_id):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 1)
        _talisman_anulador(g)
        anul = colocar_onyria(g, P1, 99001, Zone.MANO)

        monstruo = colocar_onyria(g, P0, def_id, Zone.MANO)
        self.assertTrue(bool(monstruo.texto_flags & K.KW_EXHUMAR))

        b1 = colocar_onyria(g, P0, ALIADO_BESTIA, Zone.MANO)
        b2 = colocar_onyria(g, P0, ALIADO_BESTIA, Zone.MANO)
        b3 = colocar_onyria(g, P0, ALIADO_BESTIA, Zone.MANO)
        no_bestia = colocar_onyria(g, P0, ALIADO_FAERIE, Zone.MANO)

        # Con 1 Oro y 3 Bestias SÍ debe ofrecerse en acciones_legales()
        self.assertTrue(
            any(a.tipo is ActionType.JUGAR_CARTA and a.uid == monstruo.uid
                for a in g.acciones_legales(P0))
        )

        # Jugar con 1 Oro: exige descartar exactamente 2 Bestias (coste 3 -> min 1)
        g.aplicar(Action.jugar(monstruo.uid))
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertEqual(pend.minimo, 2)
        self.assertEqual(pend.maximo, 2)
        self.assertIn(b1.uid, pend.candidatos)
        self.assertIn(b2.uid, pend.candidatos)
        self.assertIn(b3.uid, pend.candidatos)
        self.assertNotIn(no_bestia.uid, pend.candidatos)

        g.aplicar(Action.elegir_cartas((b1.uid, b2.uid)))
        # P1 no debe poder Anular a El Monstruo
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == anul.uid
                    for a in g.acciones_legales(P1))
            )
            _pasar_respuestas(g)

        self.assertIs(monstruo.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b1.zona, Zone.CEMENTERIO)
        self.assertIs(b2.zona, Zone.CEMENTERIO)
        self.assertIs(b3.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

        # Con 0 Oros y 3 Bestias NO puede jugarse porque el mínimo es 1
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 8)
        m2 = colocar_onyria(g2, P0, def_id, Zone.MANO)
        for _ in range(3):
            colocar_onyria(g2, P0, ALIADO_BESTIA, Zone.MANO)
        self.assertFalse(
            any(a.tipo is ActionType.JUGAR_CARTA and a.uid == m2.uid
                for a in g2.acciones_legales(P0))
        )

        # Con 1 Oro virtual restringido a Aliados y 2 Bestias SÍ se ofrece y juega
        g3 = partida_onyria()
        _vigilia(g3, P0)
        _relleno_castillos(g3, 8)
        g3.state.generar_oro_virtual(
            P0, 1,
            restriccion=RestriccionOroVirtual(
                accion="jugar_carta", tipos=("Aliados",)),
        )
        m3 = colocar_onyria(g3, P0, def_id, Zone.MANO)
        vb1 = colocar_onyria(g3, P0, ALIADO_BESTIA, Zone.MANO)
        vb2 = colocar_onyria(g3, P0, ALIADO_BESTIA, Zone.MANO)
        self.assertTrue(
            any(a.tipo is ActionType.JUGAR_CARTA and a.uid == m3.uid
                for a in g3.acciones_legales(P0))
        )
        g3.aplicar(Action.jugar(m3.uid))
        self.assertTrue(g3.elecciones)
        self.assertEqual(g3.elecciones[0].minimo, 2)
        g3.aplicar(Action.elegir_cartas((vb1.uid, vb2.uid)))
        self.assertIs(m3.zona, Zone.LINEA_DEFENSA)
        self.assertIs(vb1.zona, Zone.CEMENTERIO)
        self.assertIs(vb2.zona, Zone.CEMENTERIO)

        # Con 1 Oro físico + recargo B2 (+1) y 3 Bestias NO debe ofrecerse
        # porque el mínimo 1 aplica a B1 antes de sumar B2 (total mínimo 2)
        g4 = partida_onyria()
        _vigilia(g4, P0)
        _relleno_castillos(g4, 8)
        _oros(g4, P0, 1)
        m4 = colocar_onyria(g4, P0, def_id, Zone.MANO)
        m4.coste_adicional = 1
        for _ in range(3):
            colocar_onyria(g4, P0, ALIADO_BESTIA, Zone.MANO)
        self.assertFalse(
            any(a.tipo is ActionType.JUGAR_CARTA and a.uid == m4.uid
                for a in g4.acciones_legales(P0))
        )

    def _check_monstruo_activada_botar(self, def_id):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)

        monstruo = colocar_onyria(g, P0, def_id, Zone.LINEA_DEFENSA)
        a1 = colocar_onyria(g, P0, ALIADO_HEROE, Zone.LINEA_DEFENSA)
        a2 = colocar_onyria(g, P0, ALIADO_FAERIE, Zone.LINEA_DEFENSA)
        _neutralizar(g, a1)
        _neutralizar(g, a2)

        f1_antes = g.fuerza_efectiva(a1)
        f2_antes = g.fuerza_efectiva(a2)
        castillo_antes = len(g.state.jugadores[P0].castillo)

        _activar(g, monstruo, subclave="el_monstruo_botar_furia_fuerza")
        _elegir_cartas(g, (a1.uid, a2.uid))

        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_antes - 2)
        self.assertTrue(_tiene_kw(g, a1, K.KW_FURIA))
        self.assertTrue(_tiene_kw(g, a2, K.KW_FURIA))
        self.assertEqual(g.fuerza_efectiva(a1), f1_antes + 1)
        self.assertEqual(g.fuerza_efectiva(a2), f2_antes + 1)

        # Una vez por turno
        self.assertEqual(activaciones_onyria(g, monstruo), [])

    def test_c3001_exhumar_inmunidad_anular_y_reduccion_descarte_minimo_1(self):
        self._check_monstruo_coste_e_inmunidad(3001)

    def test_c3001_activada_botar_dos_da_furia_y_fuerza(self):
        self._check_monstruo_activada_botar(3001)

    def test_c3161_exhumar_inmunidad_anular_y_reduccion_descarte_minimo_1(self):
        self._check_monstruo_coste_e_inmunidad(3161)

    def test_c3161_activada_botar_dos_da_furia_y_fuerza(self):
        self._check_monstruo_activada_botar(3161)

    # ------------------------------------------------------------------
    # #3006 / #3166 Dhampir (AMB-457)
    # ------------------------------------------------------------------

    def _check_dhampir_etb_robar(self, def_id):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 2)

        dhampir = colocar_onyria(g, P0, def_id, Zone.MANO)
        self.assertTrue(bool(dhampir.texto_flags & K.KW_FURIA))
        aliado_mano = colocar_onyria(g, P0, ALIADO_HEROE, Zone.MANO)
        _neutralizar(g, aliado_mano)

        g.aplicar(Action.jugar(dhampir.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g, (aliado_mano.uid,))
        _elegir_opcion(g, "robar")

        self.assertIs(dhampir.zona, Zone.LINEA_DEFENSA)
        # aliado_mano sigue en mano + 2 cartas robadas = 3
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)

    def _check_dhampir_ataque_desterrar(self, def_id):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)

        dhampir = colocar_onyria(g, P0, def_id, Zone.LINEA_DEFENSA)
        aliado_mano = colocar_onyria(g, P0, ALIADO_HEROE, Zone.MANO)
        blanco_c2 = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        blanco_c4 = colocar_onyria(g, P1, ALIADO_C4, Zone.LINEA_DEFENSA)
        _neutralizar(g, aliado_mano)
        _neutralizar(g, blanco_c2)
        _neutralizar(g, blanco_c4)

        g.state.tp = TP.INICIO_BATALLA
        g.auto_avanzar()
        assert g.state.tp is TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar((dhampir.uid,)))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g, (aliado_mano.uid,))
        _elegir_opcion(g, "desterrar")
        if g.elecciones:
            pend = g.elecciones[0]
            self.assertIn(blanco_c2.uid, pend.candidatos)
            self.assertNotIn(blanco_c4.uid, pend.candidatos)
            _elegir_cartas(g, (blanco_c2.uid,))

        self.assertIs(blanco_c2.zona, Zone.DESTIERRO)
        self.assertIs(blanco_c4.zona, Zone.LINEA_DEFENSA)

    def _check_dhampir_salida_amb457(self, def_id):
        # Sin Aliado en mano (AMB-457): no resuelve ni Destierro ni Robo
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _talisman_destructor(g)

        dhampir = colocar_onyria(g, P0, def_id, Zone.LINEA_DEFENSA)
        solo_oro_mano = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        destr = colocar_onyria(g, P0, 99003, Zone.MANO)
        blanco = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g, blanco)

        g.aplicar(Action.jugar(destr.uid))
        _pasar_respuestas(g)
        if g.elecciones:
            _elegir_cartas(g, (dhampir.uid,))

        self.assertIs(dhampir.zona, Zone.CEMENTERIO)
        self.assertEqual(g.elecciones, [])
        self.assertIs(blanco.zona, Zone.LINEA_APOYO)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].mano], [solo_oro_mano.uid])

        # Con Aliado en mano al salir: sí muestra y roba 2
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 8)
        _talisman_destructor(g2)
        dhampir2 = colocar_onyria(g2, P0, def_id, Zone.LINEA_DEFENSA)
        aliado_m = colocar_onyria(g2, P0, ALIADO_HEROE, Zone.MANO)
        destr2 = colocar_onyria(g2, P0, 99003, Zone.MANO)
        _neutralizar(g2, aliado_m)

        g2.aplicar(Action.jugar(destr2.uid))
        _pasar_respuestas(g2)
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS" and dhampir2.uid in g2.elecciones[0].candidatos:
            _elegir_cartas(g2, (dhampir2.uid,))
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas(g2, (aliado_m.uid,))
        _elegir_opcion(g2, "robar")
        self.assertEqual(len(g2.state.jugadores[P0].mano), 3)

    def _check_dhampir_jugada_rival(self, def_id):
        # Turno rival: bota 2 hasta 3 veces por turno (4ta no dispara)
        g = partida_onyria()
        _vigilia(g, P1, turno=3)
        _relleno_castillos(g, 12)
        _oros(g, P1, 8)

        colocar_onyria(g, P0, def_id, Zone.LINEA_DEFENSA)
        cartas_p1 = []
        for _ in range(4):
            c = colocar_onyria(g, P1, ALIADO_HEROE, Zone.MANO)
            _neutralizar(g, c)
            cartas_p1.append(c)

        cem_antes = len(g.state.jugadores[P1].cementerio)
        for i, c in enumerate(cartas_p1):
            g.aplicar(Action.jugar(c.uid))
            _pasar_respuestas(g)
            esperado = cem_antes + 2 * min(i + 1, 3)
            self.assertEqual(len(g.state.jugadores[P1].cementerio), esperado)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)

        # Turno propio de P0: cuando P1 juega en Fase Final de P0 (p. ej. Sombrerero Loco), destierra 2 del tope
        g2 = partida_onyria()
        _fase_final(g2, turno_de=P0, activo=P1, turno=4)
        _relleno_castillos(g2, 12)
        _oros(g2, P1, 4)

        colocar_onyria(g2, P0, def_id, Zone.LINEA_DEFENSA)
        som = colocar_onyria(g2, P1, 3022, Zone.MANO)
        dest_antes = len(g2.state.jugadores[P1].destierro)
        g2.aplicar(Action.jugar(som.uid))
        _pasar_respuestas(g2)
        if g2.elecciones:
            _responder_opcional(g2, aceptar=False)
        self.assertEqual(len(g2.state.jugadores[P1].destierro), dest_antes + 2)

    def test_c3006_etb_muestra_aliado_y_roba_dos(self):
        self._check_dhampir_etb_robar(3006)

    def test_c3006_ataque_muestra_aliado_y_destierra_coste_3(self):
        self._check_dhampir_ataque_desterrar(3006)

    def test_c3006_salida_amb457_sin_aliado_en_mano_no_resuelve(self):
        self._check_dhampir_salida_amb457(3006)

    def test_c3006_jugada_rival_bota_o_destierra_hasta_tres(self):
        self._check_dhampir_jugada_rival(3006)

    def test_c3166_etb_muestra_aliado_y_roba_dos(self):
        self._check_dhampir_etb_robar(3166)

    def test_c3166_ataque_muestra_aliado_y_destierra_coste_3(self):
        self._check_dhampir_ataque_desterrar(3166)

    def test_c3166_salida_amb457_sin_aliado_en_mano_no_resuelve(self):
        self._check_dhampir_salida_amb457(3166)

    def test_c3166_jugada_rival_bota_o_destierra_hasta_tres(self):
        self._check_dhampir_jugada_rival(3166)

    # ------------------------------------------------------------------
    # #3022 Sombrerero Loco
    # ------------------------------------------------------------------

    def test_c3022_jugable_en_fase_final_propia_y_oponente(self):
        # Fase Final propia
        g = partida_onyria()
        _fase_final(g, turno_de=P0, activo=P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 1)
        som = colocar_onyria(g, P0, 3022, Zone.MANO)
        self.assertTrue(
            any(a.tipo is ActionType.JUGAR_CARTA and a.uid == som.uid
                for a in g.acciones_legales(P0))
        )
        g.aplicar(Action.jugar(som.uid))
        _pasar_respuestas(g)
        if g.elecciones:
            _responder_opcional(g, aceptar=False)
        self.assertIs(som.zona, Zone.LINEA_DEFENSA)

        # Fase Final oponente
        g2 = partida_onyria()
        _fase_final(g2, turno_de=P1, activo=P0)
        _relleno_castillos(g2, 8)
        _oros(g2, P0, 1)
        som2 = colocar_onyria(g2, P0, 3022, Zone.MANO)
        self.assertTrue(g2.puede_jugar_carta(P0, som2)[0])
        g2.aplicar(Action.jugar(som2.uid))
        _pasar_respuestas(g2)
        if g2.elecciones:
            _responder_opcional(g2, aceptar=False)
        self.assertIs(som2.zona, Zone.LINEA_DEFENSA)

    def test_c3022_no_anular_ni_cancelar_habilidad(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 1)
        _talisman_anulador(g)
        _talisman_cancelador(g)
        anul = colocar_onyria(g, P1, 99001, Zone.MANO)
        canc = colocar_onyria(g, P1, 99002, Zone.MANO)
        som = colocar_onyria(g, P0, 3022, Zone.MANO)

        g.aplicar(Action.jugar(som.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == anul.uid
                    for a in g.acciones_legales(P1))
            )
            _pasar_respuestas(g)
        # Al aceptar el ETB, P1 no puede cancelarlo
        if g.elecciones:
            _responder_opcional(g, aceptar=True)
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == canc.uid
                    for a in g.acciones_legales(P1))
            )
            _pasar_respuestas(g)

    def test_c3022_etb_barajar_aliado_f3_o_buscar_castillo(self):
        # Opción 1: Barajar un Aliado de Fuerza 3 o menos
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 1)
        som = colocar_onyria(g, P0, 3022, Zone.MANO)
        a_f2 = colocar_onyria(g, P1, ALIADO_HEROE, Zone.LINEA_DEFENSA)  # F2 (-1 = 1 <= 3)
        a_f6 = colocar_onyria(g, P1, ALIADO_C4, Zone.LINEA_DEFENSA)     # F6 (-1 = 5 > 3)
        _neutralizar(g, a_f2)
        _neutralizar(g, a_f6)

        g.aplicar(Action.jugar(som.uid))
        _pasar_respuestas(g)
        _responder_opcional(g, aceptar=True)
        _elegir_opcion(g, "barajar")
        if g.elecciones:
            pend = g.elecciones[0]
            self.assertIn(a_f2.uid, pend.candidatos)
            self.assertNotIn(a_f6.uid, pend.candidatos)
            _elegir_cartas(g, (a_f2.uid,))
        self.assertIs(a_f2.zona, Zone.CASTILLO)
        self.assertIs(a_f6.zona, Zone.LINEA_DEFENSA)

        # Opción 2: Buscar una carta en tu Castillo a tu mano
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 4)
        objetivo_mazo = colocar_onyria(g2, P0, ARMA_C1, Zone.CASTILLO)
        _oros(g2, P0, 1)
        som2 = colocar_onyria(g2, P0, 3022, Zone.MANO)
        g2.aplicar(Action.jugar(som2.uid))
        _pasar_respuestas(g2)
        _responder_opcional(g2, aceptar=True)
        _elegir_opcion(g2, "buscar")
        _elegir_cartas(g2, (objetivo_mazo.uid,))
        self.assertIs(objetivo_mazo.zona, Zone.MANO)

    def test_c3022_continua_aliados_oponentes_pierden_1_fuerza(self):
        g = partida_onyria()
        _vigilia(g, P0)
        propio = colocar_onyria(g, P0, ALIADO_C3, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_C3, Zone.LINEA_DEFENSA)
        _neutralizar(g, propio)
        _neutralizar(g, rival)
        f_propio = g.fuerza_efectiva(propio)
        f_rival = g.fuerza_efectiva(rival)

        colocar_onyria(g, P0, 3022, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio), f_propio)
        self.assertEqual(g.fuerza_efectiva(rival), f_rival - 1)

    # ------------------------------------------------------------------
    # #3084 / #3183 Dorian Gray (AMB-458)
    # ------------------------------------------------------------------

    def _check_dorian_inmunidades_condicionales(self, def_id):
        # Sin Armas controladas ni jugadas: no tiene inmunidad condicional
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 2)
        dorian = colocar_onyria(g, P0, def_id, Zone.MANO)
        self.assertEqual(g.inmunidades_condicionales_de(dorian, P0), frozenset())

        # Controlando un Arma: inmune a Anular y a cancelar habilidad
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 8)
        _oros(g2, P0, 2)
        _talisman_anulador(g2)
        _talisman_cancelador(g2)
        anul2 = colocar_onyria(g2, P1, 99001, Zone.MANO)
        canc2 = colocar_onyria(g2, P1, 99002, Zone.MANO)
        portador = colocar_onyria(g2, P0, ALIADO_C3, Zone.LINEA_DEFENSA)
        _neutralizar(g2, portador)
        arma = colocar_onyria(g2, P0, ARMA_C1, Zone.LINEA_DEFENSA)
        _neutralizar(g2, arma)
        portador.armas.append(arma.uid)
        dorian2 = colocar_onyria(g2, P0, def_id, Zone.MANO)
        self.assertIn("anular", g2.inmunidades_condicionales_de(dorian2, P0))
        g2.aplicar(Action.jugar(dorian2.uid))
        if g2.elecciones and g2.elecciones[0].tipo.name == "RESPUESTA":
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == anul2.uid
                    for a in g2.acciones_legales(P1))
            )
            self.assertFalse(
                any(a.tipo is ActionType.JUGAR_CARTA and a.uid == canc2.uid
                    for a in g2.acciones_legales(P1))
            )
            _pasar_respuestas(g2)

    def _check_dorian_etb_baraja_y_pone_tope_mas_uno(self, def_id):
        # Caso 1: k = 2 -> baraja 2 de la mano y pone 3 del tope en la mano (sin contar como Robar)
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 2)
        dorian = colocar_onyria(g, P0, def_id, Zone.MANO)
        m1 = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        m2 = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        m3 = colocar_onyria(g, P0, ORO_SIN, Zone.MANO)
        robos_antes = sum(1 for e in g.state.log.events if e.tipo == "robar")

        g.aplicar(Action.jugar(dorian.uid))
        _pasar_respuestas(g)
        pend = g.elecciones[0]
        self.assertEqual(pend.minimo, 0)
        self.assertEqual(pend.maximo, 3)
        _elegir_cartas(g, (m1.uid, m2.uid))

        # Quedaba m3 (1) + 2+1 = 3 del tope => 4 cartas en mano
        self.assertEqual(len(g.state.jugadores[P0].mano), 4)
        self.assertIn(m3.uid, [c.uid for c in g.state.jugadores[P0].mano])
        robos_despues = sum(1 for e in g.state.log.events if e.tipo == "robar")
        self.assertEqual(robos_despues, robos_antes)

        # Caso 2 (AMB-458): k = 0 eligiendo 0 cartas -> pone 0 + 1 = 1 carta del tope
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 6)
        _oros(g2, P0, 2)
        dorian2 = colocar_onyria(g2, P0, def_id, Zone.MANO)
        m_keep = colocar_onyria(g2, P0, ORO_SIN, Zone.MANO)
        tope_esperado = g2.state.jugadores[P0].castillo[0]

        g2.aplicar(Action.jugar(dorian2.uid))
        _pasar_respuestas(g2)
        _elegir_cartas(g2, ())

        self.assertEqual(len(g2.state.jugadores[P0].mano), 2)
        self.assertIn(m_keep.uid, [c.uid for c in g2.state.jugadores[P0].mano])
        self.assertIn(tope_esperado.uid, [c.uid for c in g2.state.jugadores[P0].mano])

        # Caso 3 (AMB-458): mano vacía al entrar -> sin elección, pone 0 + 1 = 1 del tope
        g3 = partida_onyria()
        _vigilia(g3, P0)
        _relleno_castillos(g3, 5)
        _oros(g3, P0, 2)
        dorian3 = colocar_onyria(g3, P0, def_id, Zone.MANO)
        tope3 = g3.state.jugadores[P0].castillo[0]

        g3.aplicar(Action.jugar(dorian3.uid))
        _pasar_respuestas(g3)

        self.assertEqual(g3.elecciones, [])
        self.assertEqual([c.uid for c in g3.state.jugadores[P0].mano], [tope3.uid])

        # Caso 4: prohibicion_poner_en_mano bloquea mover_tope_castillo_a_mano
        g4 = partida_onyria()
        _vigilia(g4, P0)
        _relleno_castillos(g4, 5)
        _oros(g4, P0, 2)
        from types import SimpleNamespace
        _registrar_def_sintetica(g4, 99015, "TotemNoManoTest", CardType.TOTEM, 1, {})
        g4.restricciones_declaradas[99015] = [
            SimpleNamespace(
                clave="restr:test_no_poner_en_mano",
                texto="No puedes poner cartas en tu mano.",
                objetivo="jugador",
                alcance="oponente",
                prohibe="poner_en_mano",
                negacion="",
                condiciones=(),
            )
        ]
        colocar_onyria(g4, P1, 99015, Zone.LINEA_APOYO)
        dorian4 = colocar_onyria(g4, P0, def_id, Zone.MANO)
        g4.aplicar(Action.jugar(dorian4.uid))
        _pasar_respuestas(g4)
        self.assertEqual(len(g4.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g4.state.jugadores[P0].castillo), 5)

    def test_c3084_inmunidades_condicionales_con_armas(self):
        self._check_dorian_inmunidades_condicionales(3084)

    def test_c3084_etb_baraja_mano_y_pone_tope_mas_uno_amb458(self):
        self._check_dorian_etb_baraja_y_pone_tope_mas_uno(3084)

    def test_c3183_inmunidades_condicionales_con_armas(self):
        self._check_dorian_inmunidades_condicionales(3183)

    def test_c3183_etb_baraja_mano_y_pone_tope_mas_uno_amb458(self):
        self._check_dorian_etb_baraja_y_pone_tope_mas_uno(3183)

    # ------------------------------------------------------------------
    # #3126 / #3225 Roderick Usher
    # ------------------------------------------------------------------

    def _check_roderick_etb(self, def_id):
        for en_mesa, en_cementerio, modo in (
            (False, False, None),
            (True, False, "cambiar_portador"),
            (False, True, "subir_cementerio"),
            (True, True, "cambiar_portador"),
            (True, True, "subir_cementerio"),
            (True, True, "declinar"),
        ):
            with self.subTest(ficha=def_id, mesa=en_mesa,
                              cementerio=en_cementerio, modo=modo):
                g = partida_onyria()
                _vigilia(g, P0)
                _relleno_castillos(g, 8)
                _oros(g, P0, 1)
                oro = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
                rival = colocar_onyria(g, P1, ALIADO_C3, Zone.CEMENTERIO)
                arma = recuperar = portador = None
                if en_mesa:
                    portador = colocar_onyria(g, P0, ALIADO_C3,
                                              Zone.LINEA_DEFENSA)
                    arma = colocar_onyria(g, P0, ARMA_C1, Zone.LINEA_DEFENSA)
                    _neutralizar(g, portador)
                    _neutralizar(g, arma)
                    portador.armas.append(arma.uid)
                if en_cementerio:
                    recuperar = colocar_onyria(g, P0, ARMA_C1, Zone.CEMENTERIO)
                r = colocar_onyria(g, P0, def_id, Zone.MANO)
                self.assertTrue(bool(r.texto_flags & K.KW_IMBLOQUEABLE))
                self.assertIn(Action.jugar(r.uid), g.acciones_legales())
                g.aplicar(Action.jugar(r.uid))
                _pasar_respuestas(g)
                if modo is None:
                    self.assertFalse(g.elecciones, "No ofrecer un efecto con 0%")
                else:
                    _responder_opcional(g, aceptar=modo != "declinar")
                    if en_mesa and en_cementerio and modo != "declinar":
                        self.assertEqual(
                            {a.eleccion for a in g.acciones_legales()},
                            {"cambiar_portador", "subir_cementerio"},
                        )
                        _elegir_opcion(g, modo)
                    self.assertFalse(g.elecciones)
                self.assertIs(r.zona, Zone.LINEA_DEFENSA)
                self.assertIs(oro.zona, Zone.CEMENTERIO)
                self.assertIs(rival.zona, Zone.CEMENTERIO)
                if arma is not None:
                    self.assertEqual(arma.uid in r.armas, modo == "cambiar_portador")
                    self.assertEqual(arma.uid in portador.armas,
                                     modo != "cambiar_portador")
                if recuperar is not None:
                    self.assertIs(recuperar.zona, Zone.MANO if modo == "subir_cementerio"
                                  else Zone.CEMENTERIO)

    def _check_roderick_jugar_armas_fase_final(self, def_id):
        for turno_de in (P0, P1):
            g = partida_onyria()
            _fase_final(g, turno_de=turno_de, activo=P0)
            _relleno_castillos(g, 8)
            _oros(g, P0, 1)

            colocar_onyria(g, P0, def_id, Zone.LINEA_DEFENSA)
            arma = colocar_onyria(g, P0, ARMA_C1, Zone.MANO)
            _neutralizar(g, arma)
            self.assertTrue(
                g.puede_jugar_carta(P0, arma)[0],
                f"Debería permitir jugar Arma en Fase Final con turno_de={turno_de}",
            )

    def test_c3126_imbloqueable_y_etb_cambiar_portador_o_subir(self):
        self._check_roderick_etb(3126)

    def test_c3126_continua_jugar_armas_en_fase_final(self):
        self._check_roderick_jugar_armas_fase_final(3126)

    def test_c3225_imbloqueable_y_etb_cambiar_portador_o_subir(self):
        self._check_roderick_etb(3225)

    def test_c3225_continua_jugar_armas_en_fase_final(self):
        self._check_roderick_jugar_armas_fase_final(3225)

    def test_c3126_y_c3225_no_sustituyen_un_objetivo_caducado(self):
        for def_id in (3126, 3225):
            with self.subTest(ficha=def_id):
                g = partida_onyria()
                _vigilia(g, P0)
                _relleno_castillos(g)
                _oros(g, P0)
                _oros(g, P1)
                r = colocar_onyria(g, P0, def_id, Zone.MANO)
                objetivo = colocar_onyria(g, P0, ARMA_C1, Zone.CEMENTERIO)
                alternativa = colocar_onyria(g, P0, ALIADO_C3, Zone.CEMENTERIO)
                red = colocar_onyria(g, P1, 3385, Zone.MANO)
                g.aplicar(Action.jugar(r.uid))
                self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
                _pasar_respuestas(g)
                _responder_opcional(g)
                self.assertEqual(set(g.elecciones[0].candidatos),
                                 {objetivo.uid, alternativa.uid})
                g.aplicar(Action.elegir_cartas((objetivo.uid,)))
                self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
                self.assertTrue(any(a.uid == red.uid for a in g.acciones_legales(P1)))

                # Fixture: la misma instancia reaparece como copia nueva
                # entre los pasos A/E; el evento no reemplaza el objetivo.
                copia = objetivo.identidad_copia
                g.state.mover(objetivo, Zone.DESTIERRO, razon="fixture_objetivo")
                g.state.mover(objetivo, Zone.CEMENTERIO, razon="fixture_objetivo")
                self.assertNotEqual(objetivo.identidad_copia, copia)
                _pasar_respuestas(g)
                self.assertIs(objetivo.zona, Zone.CEMENTERIO)
                self.assertIs(alternativa.zona, Zone.CEMENTERIO)
                self.assertFalse(g.elecciones)

    # ------------------------------------------------------------------
    # #3273 Endimión
    # ------------------------------------------------------------------

    def test_c3273_limite_copias_y_tasa_poner_oro_turno_oponente(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 4)

        colocar_onyria(g, P0, 3273, Zone.LINEA_DEFENSA)
        e2 = colocar_onyria(g, P0, 3273, Zone.MANO)
        # No puede controlar más copias
        self.assertFalse(
            any(a.tipo is ActionType.JUGAR_CARTA and a.uid == e2.uid
                for a in g.acciones_legales(P0))
        )

        # Con solo 1 Aliado (Endimión) en turno oponente -> sin tasa
        _vigilia(g, P1, turno=3)
        g.state.tp = TP.PONER_ORO
        oro_p1 = colocar_onyria(g, P1, ORO_SIN, Zone.MANO)
        self.assertTrue(
            any(a.tipo is ActionType.PONER_ORO and a.uid == oro_p1.uid
                for a in g.acciones_legales(P1))
        )

        # Con 2 Aliados de P0 y turno de P1 -> poner Oro cuesta 1 Oro adicional
        aliado2 = colocar_onyria(g, P0, ALIADO_HEROE, Zone.LINEA_DEFENSA)
        _neutralizar(g, aliado2)
        # P1 tiene 0 Oros en reserva -> NO puede poner Oro
        self.assertFalse(
            any(a.tipo is ActionType.PONER_ORO and a.uid == oro_p1.uid
                for a in g.acciones_legales(P1))
        )
        # Con 1 Oro en reserva de P1 -> sí puede, y paga 1 Oro
        _oros(g, P1, 1)
        g.aplicar(Action.oro(oro_p1.uid))
        _pasar_respuestas(g)
        self.assertIs(oro_p1.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P1].oro_pagado), 1)

    def test_c3273_activada_aliado_heroe_gana_fuerza_por_oro_pagado_rival(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)

        endimion = colocar_onyria(g, P0, 3273, Zone.LINEA_DEFENSA)
        heroe = colocar_onyria(g, P0, ALIADO_HEROE, Zone.LINEA_DEFENSA)
        faerie = colocar_onyria(g, P0, ALIADO_FAERIE, Zone.LINEA_DEFENSA)
        _neutralizar(g, heroe)
        _neutralizar(g, faerie)

        # 3 Oros reales en el Oro Pagado del oponente
        for _ in range(3):
            colocar_onyria(g, P1, ORO_SIN, Zone.ORO_PAGADO)

        f_antes = g.fuerza_efectiva(heroe)
        _activar(g, endimion, subclave="endimion_heroe_fuerza_oro_pagado_rival")
        # Candidatos deben incluir héroes (endimion y heroe), NO faerie
        pend = g.elecciones[0]
        self.assertIn(heroe.uid, pend.candidatos)
        self.assertNotIn(faerie.uid, pend.candidatos)
        _elegir_cartas(g, (heroe.uid,))
        self.assertEqual(g.fuerza_efectiva(heroe), f_antes + 3)
        # Una vez por turno
        self.assertEqual(activaciones_onyria(g, endimion), [])

    # ------------------------------------------------------------------
    # #3335 El Rey y el Verdugo
    # ------------------------------------------------------------------

    def test_c3335_imbloqueable_reduccion_mostrar_minimo_0_y_etb_baraja_armas_destierro(self):
        # FAQ Imperio: las dos Armas deben estar en la MISMA zona; la
        # mezcla Mano/CEM no paga coste 0. Mantener ETB separado y no contar
        # Armas de Destierro para descuento.
        from myl.engine import GameError
        for jugador in (P0,P1):
            for zonas in ((Zone.MANO,Zone.MANO),(Zone.CEMENTERIO,Zone.CEMENTERIO),
                          (Zone.MANO,Zone.CEMENTERIO)):
                g=partida_onyria();_vigilia(g,jugador);_relleno_castillos(g,8)
                rey=colocar_onyria(g,jugador,3335,Zone.MANO)
                self.assertTrue(bool(rey.texto_flags & K.KW_IMBLOQUEABLE))
                armas=[colocar_onyria(g,jugador,ARMA_C1,z) for z in zonas]
                arma_dest1=colocar_onyria(g,jugador,ARMA_C1,Zone.DESTIERRO)
                arma_dest2=colocar_onyria(g,jugador,ARMA_C1,Zone.DESTIERRO)
                totem_dest=colocar_onyria(g,jugador,TOTEM_C2,Zone.DESTIERRO)
                _neutralizar(g,armas[0])
                legal=[a for a in g.acciones_legales(jugador)
                       if a.tipo is ActionType.JUGAR_CARTA and a.uid==rey.uid]
                if zonas[0] is not zonas[1]:
                    self.assertEqual(legal,[])
                    with self.assertRaises(GameError):g.aplicar(Action.jugar(rey.uid))
                    self.assertIs(rey.zona,Zone.MANO)
                    self.assertEqual([c.zona for c in armas],list(zonas))
                    self.assertIs(arma_dest1.zona,Zone.DESTIERRO)
                    self.assertIs(arma_dest2.zona,Zone.DESTIERRO)
                    continue
                self.assertTrue(legal)
                mano_antes=len(g.state.jugadores[jugador].mano)
                g.aplicar(legal[0])
                self.assertTrue(g.elecciones)
                pend=g.elecciones[0]
                self.assertEqual((pend.minimo,pend.maximo),(2,2))
                self.assertEqual(set(pend.candidatos),{a.uid for a in armas})
                self.assertNotIn(arma_dest1.uid,pend.candidatos)
                self.assertNotIn(arma_dest2.uid,pend.candidatos)
                _elegir_cartas(g,tuple(a.uid for a in armas))
                self.assertIs(rey.zona,Zone.LINEA_DEFENSA)
                self.assertEqual(len(g.state.jugadores[jugador].oro_pagado),0)
                self.assertEqual([a.zona for a in armas],list(zonas))
                self.assertIs(arma_dest1.zona,Zone.CASTILLO)
                self.assertIs(arma_dest2.zona,Zone.CASTILLO)
                self.assertIs(totem_dest.zona,Zone.DESTIERRO)
                self.assertEqual(len(g.state.jugadores[jugador].mano),mano_antes)

    # ------------------------------------------------------------------
    # #3375 Imentet
    # ------------------------------------------------------------------

    def test_c3375_etb_roba_dos(self):
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        _oros(g, P0, 2)
        imentet = colocar_onyria(g, P0, 3375, Zone.MANO)
        g.aplicar(Action.jugar(imentet.uid))
        _pasar_respuestas(g)
        self.assertIs(imentet.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c3375_activada_botar_faeries_o_destruir_o_desterrar_no_oro(self):
        # Opción 1: Botar 2 por cada Aliado Faerie que controles (2 Faeries -> 4)
        g = partida_onyria()
        _vigilia(g, P0)
        _relleno_castillos(g, 10)
        imentet = colocar_onyria(g, P0, 3375, Zone.LINEA_DEFENSA)
        f2 = colocar_onyria(g, P0, ALIADO_FAERIE, Zone.LINEA_DEFENSA)
        _neutralizar(g, f2)
        cem_antes = len(g.state.jugadores[P1].cementerio)
        _activar(g, imentet, opcion="botar")
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem_antes + 4)

        # Opción 2: Destruir carta oponente que no sea Oro
        g2 = partida_onyria()
        _vigilia(g2, P0)
        _relleno_castillos(g2, 8)
        imentet2 = colocar_onyria(g2, P0, 3375, Zone.LINEA_DEFENSA)
        blanco = colocar_onyria(g2, P1, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g2, blanco)
        _activar(g2, imentet2, opcion="destruir")
        if g2.elecciones:
            _elegir_cartas(g2, (blanco.uid,))
        self.assertIs(blanco.zona, Zone.CEMENTERIO)

        # Opción 3: Desterrar carta oponente que no sea Oro
        g3 = partida_onyria()
        _vigilia(g3, P0)
        _relleno_castillos(g3, 8)
        imentet3 = colocar_onyria(g3, P0, 3375, Zone.LINEA_DEFENSA)
        blanco3 = colocar_onyria(g3, P1, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g3, blanco3)
        _activar(g3, imentet3, opcion="desterrar")
        if g3.elecciones:
            _elegir_cartas(g3, (blanco3.uid,))
        self.assertIs(blanco3.zona, Zone.DESTIERRO)

    def test_c3375_continua_demas_aliados_faerie_imbloqueables(self):
        g = partida_onyria()
        _vigilia(g, P0)
        imentet = colocar_onyria(g, P0, 3375, Zone.LINEA_DEFENSA)
        otro_faerie = colocar_onyria(g, P0, ALIADO_FAERIE, Zone.LINEA_DEFENSA)
        no_faerie = colocar_onyria(g, P0, ALIADO_HEROE, Zone.LINEA_DEFENSA)
        _neutralizar(g, otro_faerie)
        _neutralizar(g, no_faerie)

        self.assertTrue(_tiene_kw(g, otro_faerie, K.KW_IMBLOQUEABLE))
        self.assertFalse(_tiene_kw(g, imentet, K.KW_IMBLOQUEABLE))
        self.assertFalse(_tiene_kw(g, no_faerie, K.KW_IMBLOQUEABLE))


if __name__ == "__main__":
    unittest.main()
