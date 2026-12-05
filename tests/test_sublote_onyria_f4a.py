"""Sublote F4-A de Onyria: 9 diseños nuevos + 2 variantes Foil de F3-D (16 fichas).

Cubre:
* 3204 Lucy (variante Foil de #3105)
* 3205 Primer Shoggoth (variante Foil de #3106)
* 3004 / 3164 Ángel Vengador (Aliado, base + Legendaria)
* 3005 / 3165 Peter Pan (Aliado, base + Legendaria)
* 3039 / 3078 Las Aventuras de Sherlock Holmes (Oro, SP + base)
* 3142 / 3241 Lady Madeline (Aliado, base + Foil) — F4A-1 / AMB-453
* 3145 / 3244 Mung (Aliado, base + Foil)
* 3262 Pipin el Breve (Aliado)
* 3326 Siete Enanos (Aliado — sin_limite_copias)
* 3351 Don Quijote (Aliado)
* 3366 La Mancha (Tótem)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as EF  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.cards import CardDef, CardType, Deck  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    DB_ONYRIA, activaciones_onyria, colocar_onyria,
    def_de_onyria, entrada_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ORO_INICIAL = 3296        # Salmón del Saber (Oro Inicial)
ALIADO_C0 = 3040          # Devil Owl (Aliado coste 0)
ALIADO_C1 = 3022          # Sombrerero Loco (Aliado coste 1)
ALIADO_C2 = 3006          # Dhampir (Aliado coste 2, Furia, fuerza 4)
ALIADO_C2_B = 3007        # Alicia (Aliado coste 2, fuerza 2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado Caballero coste 3)
ALIADO_C4 = 3003          # Padre Dagon (Aliado coste 4)
ALIADO_EXHUMAR = 3001     # El Monstruo (Aliado coste 3, Exhumar)
ALIADO_IMBL = 3008        # Dr. Frankenstein (Aliado Sacerdote Imbloqueable)
ALIADO_CAB = 3044         # Nemo (Aliado Caballero coste 1)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
ARMA_C1_B = 3031          # Garfio Pirata (Arma coste 1)
TALISMAN_C1 = 3384        # Ciempiés SP (Talismán coste 1)

FICHAS_F4A = (
    3204, 3205,
    3004, 3164,
    3005, 3165,
    3039, 3078,
    3142, 3241,
    3145, 3244,
    3262,
    3326,
    3351,
    3366,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _relleno_castillos(g, n=5):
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
    g.primer_turno = False


def _pasar_respuestas(g, max_pasos=20):
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _aceptar_opcional(g):
    _pasar_respuestas(g)
    if g.elecciones and g.elecciones[0].candidatos == (-1,):
        g.aplicar(Action.elegir_cartas([-1]))
        _pasar_respuestas(g)
    elif g.elecciones and g.elecciones[0].tipo.name == "OPCION" and "si" in g.elecciones[0].opciones:
        g.aplicar(Action.elegir_opcion("si"))
        _pasar_respuestas(g)


def _elegir_cartas_fin(g, uids):
    g.aplicar(Action.elegir_cartas(uids))
    _pasar_respuestas(g)
    if g.elecciones and g.elecciones[0].tipo.name == "CARTAS" and g.elecciones[0].eleccion_uids:
        g.aplicar(Action.elegir_cartas(uids))
        _pasar_respuestas(g)


def _clave_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    if isinstance(idx, int) and 0 <= idx < len(decls):
        return decls[idx].get("clave") or ""
    return ""


def _opcion_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    if isinstance(idx, int) and 0 <= idx < len(decls):
        d = decls[idx]
        return d.get("opcion") or d.get("opcion_id") or d.get("id")
    return None


def _buscar_activacion(g, fuente, *, clave=None, opcion=None):
    for acc in activaciones_onyria(g, fuente):
        if clave and _clave_de(g, fuente, acc) != clave:
            continue
        if opcion is not None and _opcion_de(g, fuente, acc) != opcion:
            continue
        return acc
    return None


class TestCatalogoF4A(unittest.TestCase):
    def test_f4a_todas_completas(self):
        for num in FICHAS_F4A:
            e = entrada_de_onyria(num)
            self.assertTrue(e.get("completo"), f"#{num} completo != True")
            self.assertTrue(e.get("completo_carta"), f"#{num} completo_carta != True")

    def test_motor_extensiones_data_only(self):
        # _con_imbloqueable fallback sin instancia/game (búsqueda en Castillo / unitario)
        d_imbl = def_de_onyria(ALIADO_IMBL)
        d_no_imbl = def_de_onyria(ALIADO_C1)
        d_cab = def_de_onyria(ALIADO_CAB)
        d_arma1 = def_de_onyria(ARMA_C1)
        d_arma3 = CardDef(
            id=999999, numero="9999", nombre="Arma Cara", slug="arma-cara",
            tipo=CardType.ARMA, raza="Sin Raza", raza_slug="noraza",
            rareza="Comun", coste_oro=3, fuerza=None, habilidad="",
            sabores="", palabras_clave=(), ilustrador="",
        )
        flt = F.filtro_por_nombre("aliado_imbloqueable_o_caballero_o_arma_coste_2_o_menos")
        ctx = F.Contexto()
        self.assertTrue(flt(d_imbl, ctx))
        self.assertTrue(flt(d_cab, ctx))
        self.assertTrue(flt(d_arma1, ctx))
        self.assertFalse(flt(d_no_imbl, ctx))
        self.assertFalse(flt(d_arma3, ctx))

        # barajar cementerio cualquier_cantidad rechaza tipos inválidos
        g = partida_onyria(seed=101)
        with self.assertRaises(EF.ErrorDeEfecto):
            EF.barajar(g, P0, objetivo="cementerio", cualquier_cantidad="si")  # type: ignore[arg-type]
        with self.assertRaises(EF.ErrorDeEfecto):
            EF.buscar_castillo(g, P0, n=1, mismo_nombre_fuente="si")  # type: ignore[arg-type]


# ===================================================================
# 1. #3204 Lucy (variante Foil de #3105)
# ===================================================================
class TestC3204LucyFoil(unittest.TestCase):
    def test_c3204_etb_convierte_oros_con_8_destierro(self):
        g = partida_onyria(seed=201)
        _vigilia(g)
        _relleno_castillos(g)
        _oros(g, P0, 4)
        for _ in range(8):
            colocar_onyria(g, P1, ORO_SIN, Zone.DESTIERRO)
        o1 = colocar_onyria(g, P1, 3039, Zone.RESERVA_ORO)
        o2 = colocar_onyria(g, P1, 3078, Zone.RESERVA_ORO)
        lucy = colocar_onyria(g, P0, 3204, Zone.MANO)
        g.aplicar(Action.jugar(lucy.uid))
        _pasar_respuestas(g)
        # Seleccionar los 2 Oros oponentes si abrió elección
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([o1.uid, o2.uid]))
            _pasar_respuestas(g)
        self.assertTrue(C.silenciada(g, o1))
        self.assertTrue(C.silenciada(g, o2))

    def test_c3204_restriccion_etb_no_cancelable(self):
        g = partida_onyria(seed=202)
        _vigilia(g)
        lucy = colocar_onyria(g, P0, 3204, Zone.LINEA_DEFENSA)
        restrs = C.restricciones_activas(g)
        self.assertTrue(any(r.clave == "restr:lucy_etb_no_cancelable" for r in restrs))

    def test_c3204_activada_rival_destierra_tope(self):
        g = partida_onyria(seed=203)
        _vigilia(g)
        tope_p1 = colocar_onyria(g, P1, ALIADO_C1, Zone.CASTILLO)
        lucy = colocar_onyria(g, P0, 3204, Zone.LINEA_DEFENSA)
        acc = _buscar_activacion(g, lucy, clave="activada:lucy_rival_destierra_tope")
        self.assertIsNotNone(acc)
        g.aplicar(acc)
        _pasar_respuestas(g)
        self.assertEqual(tope_p1.zona, Zone.DESTIERRO)
        # 1/turno
        self.assertIsNone(_buscar_activacion(g, lucy, clave="activada:lucy_rival_destierra_tope"))


# ===================================================================
# 2. #3205 Primer Shoggoth (variante Foil de #3106)
# ===================================================================
class TestC3205PrimerShoggothFoil(unittest.TestCase):
    def test_c3205_activada_destruye_destierra_y_baraja(self):
        g = partida_onyria(seed=205)
        _vigilia(g)
        _relleno_castillos(g, 5)
        shog = colocar_onyria(g, P0, 3205, Zone.LINEA_DEFENSA)
        sacr = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        cem1 = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        self.assertTrue(bool(shog.texto_flags & K.KW_EXHUMAR))

        acc = _buscar_activacion(g, shog)
        self.assertIsNotNone(acc)
        g.aplicar(acc)
        _pasar_respuestas(g)
        # Elegir castillo rival
        if g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion("rival"))
            _pasar_respuestas(g)
        # Barajar hasta 2 de tu Cementerio (elegir cem1)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            _elegir_cartas_fin(g, [cem1.uid])
        self.assertEqual(sacr.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertEqual(cem1.zona, Zone.CASTILLO)


# ===================================================================
# 3. #3004 / #3164 Ángel Vengador
# ===================================================================
class TestC3004AngelVengador(unittest.TestCase):
    def _verificar_restriccion(self, num: int):
        g = partida_onyria(seed=301 + num)
        _vigilia(g)
        av = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        restrs = C.restricciones_activas(g)
        self.assertTrue(any(r.clave == "restr:angel_vengador_no_cancelable" for r in restrs))

    def _verificar_etb(self, num: int):
        g = partida_onyria(seed=302 + num)
        _vigilia(g)
        _oros(g, P0, 5)
        ali = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        tal = colocar_onyria(g, P0, TALISMAN_C1, Zone.CASTILLO)
        tot = colocar_onyria(g, P0, TOTEM_C2, Zone.CASTILLO)
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        av = colocar_onyria(g, P0, num, Zone.MANO)
        g.aplicar(Action.jugar(av.uid))
        _pasar_respuestas(g)
        _aceptar_opcional(g)
        # Tres búsquedas en secuencia: Aliado, Talismán, Tótem
        for esperado in (ali, tal, tot):
            self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
            self.assertIn(esperado.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([esperado.uid]))
            _pasar_respuestas(g)
        self.assertEqual(ali.zona, Zone.MANO)
        self.assertEqual(tal.zona, Zone.MANO)
        self.assertEqual(tot.zona, Zone.MANO)

    def _verificar_activada(self, num: int):
        g = partida_onyria(seed=303 + num)
        _vigilia(g)
        av = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        # Cartas oponentes: 2 de coste <= 3 y 1 de coste 4 (no elegible)
        op1 = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        op2 = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        op_c4 = colocar_onyria(g, P1, ALIADO_C4, Zone.LINEA_DEFENSA)
        # Cartas propias en Cementerio (4 cartas -> elegir 3 con cualquier_cantidad)
        cems = [colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO) for _ in range(4)]

        acc = _buscar_activacion(g, av, clave="activada:angel_vengador_baraja_rival_y_cementerio")
        self.assertIsNotNone(acc)
        g.aplicar(acc)
        _pasar_respuestas(g)
        # 1) Barajar hasta 2 cartas oponentes coste <= 3
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        cands1 = set(g.elecciones[0].candidatos)
        self.assertIn(op1.uid, cands1)
        self.assertIn(op2.uid, cands1)
        self.assertNotIn(op_c4.uid, cands1)
        g.aplicar(Action.elegir_cartas([op1.uid, op2.uid]))
        _pasar_respuestas(g)
        # 2) Barajar cualquier cantidad de tu Cementerio (elegir 3 de 4)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        self.assertEqual(g.elecciones[0].minimo, 0)
        self.assertEqual(g.elecciones[0].maximo, 4)
        _elegir_cartas_fin(g, [cems[0].uid, cems[1].uid, cems[2].uid])
        self.assertEqual(op1.zona, Zone.CASTILLO)
        self.assertEqual(op2.zona, Zone.CASTILLO)
        self.assertEqual(op_c4.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(sum(1 for c in cems if c.zona != Zone.CEMENTERIO), 3)
        self.assertEqual(cems[3].zona, Zone.CEMENTERIO)
        # 1/turno agotada
        self.assertIsNone(_buscar_activacion(g, av))

    def test_c3004_restriccion_no_cancelable(self):
        self._verificar_restriccion(3004)

    def test_c3004_etb_busca_trio(self):
        self._verificar_etb(3004)

    def test_c3004_activada_baraja_oponente_y_cementerio(self):
        self._verificar_activada(3004)

    def test_c3164_restriccion_no_cancelable(self):
        self._verificar_restriccion(3164)

    def test_c3164_etb_busca_trio(self):
        self._verificar_etb(3164)

    def test_c3164_activada_baraja_oponente_y_cementerio(self):
        self._verificar_activada(3164)


# ===================================================================
# 4. #3005 / #3165 Peter Pan
# ===================================================================
class TestC3005PeterPan(unittest.TestCase):
    def _verificar_etb(self, num: int):
        g = partida_onyria(seed=401 + num)
        _vigilia(g)
        _oros(g, P0, 4)
        _relleno_castillos(g, 5)
        pp = colocar_onyria(g, P0, num, Zone.MANO)
        g.aplicar(Action.jugar(pp.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "OPCION")
        self.assertEqual(set(g.elecciones[0].opciones), {"robar_0", "robar_1", "robar_2"})
        g.aplicar(Action.elegir_opcion("robar_2"))
        _pasar_respuestas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        # Protección de jugador activa hasta próximo turno (efectos oponentes de botar no afectan a P0)
        self.assertTrue(any(p["jugador"] == P0 for p in g.state.protecciones_jugador))
        fuente_p1 = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        castillo_antes = len(g.state.jugadores[P0].castillo)
        EF.aplicar_programa(g, [{"v": "botar", "params": {"n": 2, "a": "rival"}}], P1, fuente=fuente_p1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_antes)

    def _verificar_activada(self, num: int):
        # Opción 1: generar Oro para jugar Aliados coste >= 2
        g = partida_onyria(seed=402 + num)
        _vigilia(g)
        pp = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        acc_oro = _buscar_activacion(g, pp, opcion="generar_oro_aliado_2")
        self.assertIsNotNone(acc_oro)
        g.aplicar(acc_oro)
        _pasar_respuestas(g)
        # Puede pagar Aliado coste 2 con 1 oro físico + 1 oro virtual de Peter Pan
        _oros(g, P0, 1)
        ali_c2 = colocar_onyria(g, P0, ALIADO_C2, Zone.MANO)
        ali_c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        # Aliado coste 2 es jugable (1 físico + 1 virtual), Aliado coste 1 NO puede usar el virtual
        g.aplicar(Action.jugar(ali_c2.uid))
        _pasar_respuestas(g)
        self.assertEqual(ali_c2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(ali_c1.zona, Zone.MANO)
        # 1/turno agotada
        self.assertIsNone(_buscar_activacion(g, pp))

        # Opción 2: buscar Aliado en Castillo a mano
        g2 = partida_onyria(seed=403 + num)
        _vigilia(g2)
        pp2 = colocar_onyria(g2, P0, num, Zone.LINEA_DEFENSA)
        ali_cast = colocar_onyria(g2, P0, ALIADO_C1, Zone.CASTILLO)
        colocar_onyria(g2, P0, ORO_SIN, Zone.CASTILLO)
        acc_bus = _buscar_activacion(g2, pp2, opcion="buscar_aliado")
        self.assertIsNotNone(acc_bus)
        g2.aplicar(acc_bus)
        _pasar_respuestas(g2)
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([ali_cast.uid]))
            _pasar_respuestas(g2)
        self.assertEqual(ali_cast.zona, Zone.MANO)

    def _verificar_continua(self, num: int):
        g = partida_onyria(seed=404 + num)
        _vigilia(g)
        ali_op = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)  # fuerza base 4
        ali_pr = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)  # fuerza base 4
        self.assertEqual(g.fuerza_efectiva(ali_op), 4)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(ali_op), 2)
        self.assertEqual(g.fuerza_efectiva(ali_pr), 4)

    def test_c3005_etb_robar_hasta_2_y_proteger(self):
        self._verificar_etb(3005)

    def test_c3005_activada_modal_oro_o_buscar(self):
        self._verificar_activada(3005)

    def test_c3005_continua_penaliza_aliados_oponentes(self):
        self._verificar_continua(3005)

    def test_c3165_etb_robar_hasta_2_y_proteger(self):
        self._verificar_etb(3165)

    def test_c3165_activada_modal_oro_o_buscar(self):
        self._verificar_activada(3165)

    def test_c3165_continua_penaliza_aliados_oponentes(self):
        self._verificar_continua(3165)


# ===================================================================
# 5. #3039 / #3078 Las Aventuras de Sherlock Holmes
# ===================================================================
class TestC3039SherlockOro(unittest.TestCase):
    def _verificar_etb(self, num: int, otra_copia: int):
        g = partida_onyria(seed=501 + num)
        _vigilia(g)
        copia_cast = colocar_onyria(g, P0, otra_copia, Zone.CASTILLO)
        otro_oro = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        oro_mano = colocar_onyria(g, P0, num, Zone.MANO)
        g.aplicar(Action.oro(oro_mano.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        self.assertIn(copia_cast.uid, g.elecciones[0].candidatos)
        self.assertNotIn(otro_oro.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas([copia_cast.uid]))
        _pasar_respuestas(g)
        self.assertEqual(copia_cast.zona, Zone.MANO)

    def _verificar_continua_oro_pagado(self, num: int, otra_copia: int):
        g = partida_onyria(seed=502 + num)
        _vigilia(g)
        ali_p0 = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)  # fuerza base 4
        # 1 sola copia en Oro Pagado: excluye_fuente=True -> +0
        s1 = colocar_onyria(g, P0, num, Zone.ORO_PAGADO)
        self.assertEqual(g.fuerza_efectiva(ali_p0), 4)
        # 2da copia en Oro Pagado: cada una ve 1 "otra" copia -> +1 + +1 = +2 -> 6
        s2 = colocar_onyria(g, P0, otra_copia, Zone.ORO_PAGADO)
        self.assertEqual(g.fuerza_efectiva(ali_p0), 6)
        # Mover s1 a Reserva: s1 ve 1 otra en Oro Pagado (+1), s2 ve 0 otras en Oro Pagado (+0) -> 5
        g.state.mover(s1, Zone.RESERVA_ORO)
        self.assertEqual(g.fuerza_efectiva(ali_p0), 5)
        self.assertEqual(s2.zona, Zone.ORO_PAGADO)

    def _verificar_continua_reserva(self, num: int, otra_copia: int):
        g = partida_onyria(seed=503 + num)
        _vigilia(g)
        ali_op = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)  # fuerza base 4
        # 1 copia en Reserva: excluye_fuente=False -> -1 -> 3
        colocar_onyria(g, P0, num, Zone.RESERVA_ORO)
        self.assertEqual(g.fuerza_efectiva(ali_op), 3)
        # 2da copia en Reserva: cada copia en juego cuenta 2 en Reserva -> -2 -2 = -4 -> 0
        colocar_onyria(g, P0, otra_copia, Zone.RESERVA_ORO)
        self.assertEqual(g.fuerza_efectiva(ali_op), 0)

    def test_c3039_etb_busca_copia(self):
        self._verificar_etb(3039, 3078)

    def test_c3039_continua_bono_oro_pagado(self):
        self._verificar_continua_oro_pagado(3039, 3078)

    def test_c3039_continua_penaliza_reserva(self):
        self._verificar_continua_reserva(3039, 3078)

    def test_c3078_etb_busca_copia(self):
        self._verificar_etb(3078, 3039)

    def test_c3078_continua_bono_oro_pagado(self):
        self._verificar_continua_oro_pagado(3078, 3039)

    def test_c3078_continua_penaliza_reserva(self):
        self._verificar_continua_reserva(3078, 3039)


# ===================================================================
# 6. #3142 / #3241 Lady Madeline (F4A-1 / AMB-453)
# ===================================================================
class TestC3142LadyMadeline(unittest.TestCase):
    def _verificar_etb(self, num: int):
        g = partida_onyria(seed=601 + num)
        _vigilia(g)
        _oros(g, P0, 4)
        # Tope del Castillo: Talismán, Oro, Aliado, otro Oro
        tal = colocar_onyria(g, P0, TALISMAN_C1, Zone.CASTILLO)
        oro = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        ali = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        extra = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        lm = colocar_onyria(g, P0, num, Zone.MANO)
        self.assertTrue(bool(lm.texto_flags & K.KW_IMBLOQUEABLE))
        g.aplicar(Action.jugar(lm.uid))
        _pasar_respuestas(g)
        self.assertEqual(oro.zona, Zone.MANO)
        self.assertEqual(ali.zona, Zone.MANO)
        self.assertEqual(tal.zona, Zone.CASTILLO)
        self.assertEqual(extra.zona, Zone.CASTILLO)

    def _verificar_salida_desterrada(self, num: int):
        g = partida_onyria(seed=602 + num)
        _vigilia(g)
        _oros(g, P0, 2)
        _relleno_castillos(g, 5)
        lm = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        EF.desterrar(g, P1, carta=lm.uid, a="rival")
        _pasar_respuestas(g)
        _aceptar_opcional(g)
        self.assertEqual(lm.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def _verificar_movida_desterrada_desde_otras_zonas(self, num: int):
        # F4A-1 / AMB-453: dispara también al ser Desterrada desde Cementerio / Mano / Castillo
        for zona_origen in (Zone.CEMENTERIO, Zone.MANO, Zone.CASTILLO):
            g = partida_onyria(seed=603 + num)
            _vigilia(g)
            _oros(g, P0, 2)
            _relleno_castillos(g, 5)
            lm = colocar_onyria(g, P0, num, zona_origen)
            if zona_origen is Zone.CASTILLO:
                # Colocar Lady Madeline en el tope del Castillo (izquierda del deque)
                g.state.jugadores[P0].castillo.remove(lm)
                g.state.jugadores[P0].castillo.appendleft(lm)
                EF.desterrar_tope(g, P1, n=1, a="rival")
            else:
                EF.desterrar(g, P1, carta=lm.uid, a="rival", zonas=(zona_origen,))
            _pasar_respuestas(g)
            _aceptar_opcional(g)
            self.assertEqual(lm.zona, Zone.DESTIERRO, f"origen={zona_origen}")
            self.assertEqual(len(g.state.jugadores[P0].mano), 2, f"origen={zona_origen}")
            self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1, f"origen={zona_origen}")

    def test_c3142_etb_muestra_oro_y_aliado(self):
        self._verificar_etb(3142)

    def test_c3142_salida_desterrada_roba_dos(self):
        self._verificar_salida_desterrada(3142)

    def test_c3142_movida_desterrada_cualquier_zona(self):
        self._verificar_movida_desterrada_desde_otras_zonas(3142)

    def test_c3241_etb_muestra_oro_y_aliado(self):
        self._verificar_etb(3241)

    def test_c3241_salida_desterrada_roba_dos(self):
        self._verificar_salida_desterrada(3241)

    def test_c3241_movida_desterrada_cualquier_zona(self):
        self._verificar_movida_desterrada_desde_otras_zonas(3241)


# ===================================================================
# 7. #3145 / #3244 Mung
# ===================================================================
class TestC3145Mung(unittest.TestCase):
    def _verificar_continua(self, num: int):
        g = partida_onyria(seed=701 + num)
        _vigilia(g)
        mung = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)  # fuerza base 0, Furia, Exhumar
        self.assertTrue(bool(mung.texto_flags & K.KW_FURIA))
        self.assertTrue(bool(mung.texto_flags & K.KW_EXHUMAR))
        # Solo Mung: excluye_fuente=True -> 0
        self.assertEqual(g.fuerza_efectiva(mung), 0)
        # Otro Aliado con Exhumar -> +2
        colocar_onyria(g, P0, ALIADO_EXHUMAR, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(mung), 2)
        # Otro Aliado normal (con habilidad y sin Exhumar) -> no suma
        otro_normal = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(mung), 2)
        # Si otro_normal pierde su habilidad -> ahora cuenta como sin habilidad -> +2 (total 4)
        EF.perder_habilidad(g, P1, carta=otro_normal.uid, duracion="turno")
        self.assertEqual(g.fuerza_efectiva(mung), 4)

    def _verificar_activada_cementerio(self, num: int):
        g = partida_onyria(seed=702 + num)
        _vigilia(g)
        _oros(g, P0, 1)
        ali_cast = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        mung = colocar_onyria(g, P0, num, Zone.CEMENTERIO)
        acc = _buscar_activacion(g, mung, clave="activada:mung_cementerio_busca_aliado")
        self.assertIsNotNone(acc)
        g.aplicar(acc)
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([ali_cast.uid]))
            _pasar_respuestas(g)
        self.assertEqual(mung.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)
        self.assertEqual(ali_cast.zona, Zone.MANO)

    def test_c3145_continua_fuerza_exhumar_o_sin_hab(self):
        self._verificar_continua(3145)

    def test_c3145_activada_cementerio_busca_aliado(self):
        self._verificar_activada_cementerio(3145)

    def test_c3244_continua_fuerza_exhumar_o_sin_hab(self):
        self._verificar_continua(3244)

    def test_c3244_activada_cementerio_busca_aliado(self):
        self._verificar_activada_cementerio(3244)


# ===================================================================
# 8. #3262 Pipin el Breve
# ===================================================================
class TestC3262PipinElBreve(unittest.TestCase):
    def test_c3262_etb_busca_imbloqueable_caballero_o_arma_coste_2(self):
        g = partida_onyria(seed=801)
        _vigilia(g)
        _oros(g, P0, 3)
        otra_pipin = colocar_onyria(g, P0, 3262, Zone.CASTILLO)
        imbl = colocar_onyria(g, P0, ALIADO_IMBL, Zone.CASTILLO)
        cab = colocar_onyria(g, P0, ALIADO_CAB, Zone.CASTILLO)
        arma = colocar_onyria(g, P0, ARMA_C1, Zone.CASTILLO)
        no_valido = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        pipin = colocar_onyria(g, P0, 3262, Zone.MANO)
        self.assertTrue(bool(pipin.texto_flags & K.KW_IMBLOQUEABLE))

        g.aplicar(Action.jugar(pipin.uid))
        _pasar_respuestas(g)
        _aceptar_opcional(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        cands = set(g.elecciones[0].candidatos)
        self.assertNotIn(otra_pipin.uid, cands)
        self.assertNotIn(no_valido.uid, cands)
        self.assertIn(imbl.uid, cands)
        self.assertIn(cab.uid, cands)
        self.assertIn(arma.uid, cands)
        g.aplicar(Action.elegir_cartas([imbl.uid]))
        _pasar_respuestas(g)
        self.assertEqual(imbl.zona, Zone.MANO)

    def test_c3262_continua_fuerza_por_armas_cementerio(self):
        g = partida_onyria(seed=802)
        _vigilia(g)
        pipin = colocar_onyria(g, P0, 3262, Zone.LINEA_DEFENSA)  # fuerza base 2
        self.assertEqual(g.fuerza_efectiva(pipin), 2)
        colocar_onyria(g, P0, ARMA_C1, Zone.CEMENTERIO)
        colocar_onyria(g, P0, ARMA_C1_B, Zone.CEMENTERIO)
        colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)  # no Arma -> no cuenta
        colocar_onyria(g, P1, ARMA_C1, Zone.CEMENTERIO)    # Cementerio rival -> no cuenta
        self.assertEqual(g.fuerza_efectiva(pipin), 4)


# ===================================================================
# 9. #3326 Siete Enanos
# ===================================================================
class TestC3326SieteEnanos(unittest.TestCase):
    def test_c3326_sin_limite_copias_deck_validar(self):
        d_enanos = def_de_onyria(3326)
        self.assertTrue(d_enanos.sin_limite_copias)
        d_oro = def_de_onyria(ORO_INICIAL)
        # Construir mazo legal de 50 cartas con 7 copias de Siete Enanos (> 3 copias)
        cartas_mazo = [d_enanos.id] * 7 + [d_oro.id]
        # Rellenar hasta 50 con cartas distintas (max 3 de cada una)
        conteo_nombre = {d_enanos.nombre: 7, d_oro.nombre: 1}
        for d in DB_ONYRIA.all():
            if len(cartas_mazo) >= Deck.TAMANO:
                break
            if d.es_unica or d.nombre in conteo_nombre:
                continue
            if d.tipo is CardType.ALIADO and d.raza_slug != d_enanos.raza_slug:
                continue
            n_agregar = min(3, Deck.TAMANO - len(cartas_mazo))
            cartas_mazo.extend([d.id] * n_agregar)
            conteo_nombre[d.nombre] = n_agregar
        deck = Deck(cartas_mazo, DB_ONYRIA, nombre="siete_enanos_test")
        errores = deck.validar(racial=False)
        self.assertEqual(errores, [], f"Deck con 7 Siete Enanos debería ser legal: {errores}")
        # Control negativo: 4 copias de una carta normal sí falla
        d_normal = def_de_onyria(ALIADO_C1)
        self.assertFalse(d_normal.sin_limite_copias)
        malo = [d_normal.id] * 4 + cartas_mazo[4:]
        errores_malo = Deck(malo, DB_ONYRIA, nombre="malo").validar(racial=False)
        self.assertTrue(any("4 copias" in err for err in errores_malo))

    def test_c3326_etb_busca_aliado(self):
        g = partida_onyria(seed=901)
        _vigilia(g)
        _oros(g, P0, 3)
        ali_cast = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        se = colocar_onyria(g, P0, 3326, Zone.MANO)
        g.aplicar(Action.jugar(se.uid))
        _pasar_respuestas(g)
        _aceptar_opcional(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        g.aplicar(Action.elegir_cartas([ali_cast.uid]))
        _pasar_respuestas(g)
        self.assertEqual(ali_cast.zona, Zone.MANO)

    def test_c3326_continuas_fuerza_por_aliados_coste_2(self):
        g = partida_onyria(seed=902)
        _vigilia(g)
        se = colocar_onyria(g, P0, 3326, Zone.LINEA_DEFENSA)       # coste 1, fuerza base 2
        op = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)  # coste 2, fuerza base 4
        # 0 Aliados propios coste 2 -> sin cambios
        self.assertEqual(g.fuerza_efectiva(se), 2)
        self.assertEqual(g.fuerza_efectiva(op), 4)
        # Agregar 2 Aliados propios de coste 2 -> +2 propios, -2 oponentes
        a1 = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)    # base 4 -> 6
        a2 = colocar_onyria(g, P0, ALIADO_C2_B, Zone.LINEA_DEFENSA)  # base 2 -> 4
        # Agregar 1 Aliado coste 1 -> no suma
        from plantilla_onyria import neutralizar_onyria
        c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, g.db.get(c1.def_id))
        self.assertEqual(g.fuerza_efectiva(se), 4)
        self.assertEqual(g.fuerza_efectiva(a1), 6)
        self.assertEqual(g.fuerza_efectiva(a2), 4)
        self.assertEqual(g.fuerza_efectiva(op), 2)


# ===================================================================
# 10. #3351 Don Quijote
# ===================================================================
class TestC3351DonQuijote(unittest.TestCase):
    def test_c3351_etb_busca_dos_no_talisman(self):
        g = partida_onyria(seed=1001)
        _vigilia(g)
        _oros(g, P0, 4)
        ali = colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        oro = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        tal = colocar_onyria(g, P0, TALISMAN_C1, Zone.CASTILLO)
        dq = colocar_onyria(g, P0, 3351, Zone.MANO)
        self.assertTrue(bool(dq.texto_flags & K.KW_EXHUMAR))
        self.assertTrue(bool(dq.texto_flags & K.KW_INDESTERRABLE))
        g.aplicar(Action.jugar(dq.uid))
        _pasar_respuestas(g)
        _aceptar_opcional(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        cands = set(g.elecciones[0].candidatos)
        self.assertIn(ali.uid, cands)
        self.assertIn(oro.uid, cands)
        self.assertNotIn(tal.uid, cands)
        g.aplicar(Action.elegir_cartas([ali.uid, oro.uid]))
        _pasar_respuestas(g)
        self.assertEqual(ali.zona, Zone.MANO)
        self.assertEqual(oro.zona, Zone.MANO)

    def test_c3351_activada_oro_coste_3_y_roba_dos(self):
        g = partida_onyria(seed=1002)
        _vigilia(g)
        _relleno_castillos(g, 5)
        dq = colocar_onyria(g, P0, 3351, Zone.LINEA_DEFENSA)
        acc = _buscar_activacion(g, dq, clave="activada:don_quijote_oro_coste_3_y_roba_dos")
        self.assertIsNotNone(acc)
        g.aplicar(acc)
        _pasar_respuestas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        # Puede pagar carta coste 3 con 2 oros físicos + 1 oro virtual de Don Quijote
        _oros(g, P0, 2)
        ali_c3 = colocar_onyria(g, P0, ALIADO_C3, Zone.MANO)
        g.aplicar(Action.jugar(ali_c3.uid))
        _pasar_respuestas(g)
        self.assertEqual(ali_c3.zona, Zone.LINEA_DEFENSA)
        # 1/turno agotada
        self.assertIsNone(_buscar_activacion(g, dq))


# ===================================================================
# 11. #3366 La Mancha
# ===================================================================
class TestC3366LaMancha(unittest.TestCase):
    def test_c3366_activada_modal_barajar_suma_3_o_buscar(self):
        # Opción 1: Barajar cualquier cantidad de cartas oponentes suma <= 3 (incluidos Oros coste 0)
        g = partida_onyria(seed=1101)
        _vigilia(g)
        lm = colocar_onyria(g, P0, 3366, Zone.LINEA_APOYO)
        self.assertTrue(bool(lm.texto_flags & K.KW_INDESTRUCTIBLE))
        self.assertTrue(bool(lm.texto_flags & K.KW_INDESTERRABLE))
        op_oro = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)         # coste 0
        op_c1 = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)      # coste 1
        op_c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.LINEA_DEFENSA)      # coste 2
        op_c4 = colocar_onyria(g, P1, ALIADO_C4, Zone.LINEA_DEFENSA)      # coste 4 (no elegible)

        acc_bar = _buscar_activacion(g, lm, opcion="barajar_oponentes_suma_3")
        self.assertIsNotNone(acc_bar)
        g.aplicar(acc_bar)
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        cands = set(g.elecciones[0].candidatos)
        self.assertIn(op_oro.uid, cands)
        self.assertIn(op_c1.uid, cands)
        self.assertIn(op_c2.uid, cands)
        # Seleccionar coste 4 (> suma_coste_max=3) es rechazado por el validador
        from myl.engine.game import GameError
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas([op_c4.uid]))
        # Elegir Oro (0) + Aliado coste 1 (1) + Aliado coste 2 (2) = suma 3
        _elegir_cartas_fin(g, [op_oro.uid, op_c1.uid, op_c2.uid])
        self.assertEqual(op_oro.zona, Zone.CASTILLO)
        self.assertEqual(op_c1.zona, Zone.CASTILLO)
        self.assertEqual(op_c2.zona, Zone.CASTILLO)
        self.assertEqual(op_c4.zona, Zone.LINEA_DEFENSA)

        # Opción 2: Buscar 1 carta cualquiera en tu Castillo a mano
        g2 = partida_onyria(seed=1102)
        _vigilia(g2)
        lm2 = colocar_onyria(g2, P0, 3366, Zone.LINEA_APOYO)
        tal_cast = colocar_onyria(g2, P0, TALISMAN_C1, Zone.CASTILLO)
        acc_bus = _buscar_activacion(g2, lm2, opcion="buscar_carta")
        self.assertIsNotNone(acc_bus)
        g2.aplicar(acc_bus)
        _pasar_respuestas(g2)
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([tal_cast.uid]))
            _pasar_respuestas(g2)
        self.assertEqual(tal_cast.zona, Zone.MANO)

    def test_c3366_fase_final_baraja_agrupa_roba(self):
        g = partida_onyria(seed=1103)
        _vigilia(g)
        _relleno_castillos(g, 5)
        lm = colocar_onyria(g, P0, 3366, Zone.LINEA_APOYO)
        cems = [colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO) for _ in range(4)]
        oro_pag = colocar_onyria(g, P0, ORO_SIN, Zone.ORO_PAGADO)
        # Disparar Fase Final propia
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.disparar_evento_lote("fase_final", [lm])
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertEqual(g.elecciones[0].maximo, 3)
            g.aplicar(Action.elegir_cartas([cems[0].uid, cems[1].uid, cems[2].uid]))
            _pasar_respuestas(g)
        self.assertEqual(sum(1 for c in cems if c.zona != Zone.CEMENTERIO), 3)
        self.assertEqual(cems[3].zona, Zone.CEMENTERIO)
        self.assertEqual(oro_pag.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)


if __name__ == "__main__":
    unittest.main()
