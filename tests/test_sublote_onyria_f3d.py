"""Sublote F3-D de Onyria: 12 diseños únicos (18 fichas con variantes).

Cubre:
* 3008 / 3168 Dr. Frankenstein (Aliado)
* 3028 Cuervo Nocturno (Talismán) — D1
* 3061 Dr. Moreau (Aliado)
* 3102 / 3201 Mina Harker (Aliado)
* 3105 Lucy (Aliado)
* 3106 Primer Shoggoth (Aliado)
* 3107 / 3206 Lenore (Aliado)
* 3116 / 3215 Leng (Tótem)
* 3137 / 3236 Vathek (Aliado)
* 3152 / 3251 Jauría (Talismán) — D3
* 3313 Cruzar el Bosque (Talismán) — D2
* 3378 Animita (Oro)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ALIADO_C1 = 3022          # Sombrerero Loco (Aliado coste 1)
ALIADO_C2 = 3005          # Peter Pan (Aliado coste 2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado coste 3)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
TALISMAN_C1 = 3384        # Ciempiés SP (Talismán coste 1, anula <= 3)
TALISMAN_SHEUT = 3382     # Sheut (Talismán coste 1, anula <= 1 o cancela)
TALISMAN_C2 = 3111        # Danza del Cuchillo (Talismán coste 2)
TALISMAN_C3 = 3284        # Escorpión de Seth (Talismán coste 3)

FICHAS_F3D = (
    3008, 3168,
    3028,
    3061,
    3102, 3201,
    3105, 3204,
    3106, 3205,
    3107, 3206,
    3116, 3215,
    3137, 3236,
    3152, 3251,
    3313,
    3378,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _colocar_aliado_listo(g, jugador, def_id, zona=Zone.LINEA_DEFENSA, turno_entrada=1):
    c = colocar_onyria(g, jugador, def_id, zona)
    c.turno_entrada_juego = turno_entrada
    return c


def _decl_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    return decls[idx] if isinstance(idx, int) and 0 <= idx < len(decls) else {}


def _clave_de(g, fuente, acc):
    return _decl_de(g, fuente, acc).get("clave")


def _activar(g, jugador, fuente, clave, *, seleccion=None):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave
    ]
    if seleccion is not None:
        sel_t = tuple(seleccion)
        acts = [a for a in acts if tuple(a.uids or ()) == sel_t]
    assert acts, f"No se encontró activada {clave!r} para {fuente.uid}"
    g.aplicar(acts[0])


def _cerrar_ventanas(g, max_pasos=30):
    for _ in range(max_pasos):
        if not g.elecciones:
            break
        pend = g.elecciones[0]
        if pend.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _elegir_si(g):
    pend = g.elecciones[0]
    if pend.tipo.name == "CARTAS":
        g.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        return
    if pend.tipo.name == "SI_NO":
        g.aplicar(Action.eleccion(True))
        return
    for op in pend.opciones:
        if op in (True, "si", "sí"):
            g.aplicar(Action.elegir_opcion(op))
            return
    g.aplicar(Action.elegir_opcion(pend.opciones[0]))


def _rellenar_castillo(g, jugador, n, def_id=ALIADO_C1):
    out = []
    for _ in range(n):
        c = colocar_onyria(g, jugador, def_id, Zone.CASTILLO)
        _neutralizar(g, c)
        out.append(c)
    return out


class TestSubloteOnyriaF3D(unittest.TestCase):
    """Pruebas por cláusula del Sublote F3-D de Onyria."""

    def test_f3d_catalogo_y_metadatos(self):
        for num in FICHAS_F3D:
            ent = entrada_de_onyria(num)
            self.assertTrue(ent.get("completo"), f"#{num} debe tener completo=True")
            self.assertTrue(ent.get("completo_carta"), f"#{num} debe tener completo_carta=True")

    # ------------------------------------------------------------------
    # #3008 / #3168 Dr. Frankenstein (Aliado)
    # ------------------------------------------------------------------
    def _verificar_frankenstein_etb(self, num):
        g = partida_onyria(seed=30081 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 5)
        frank = colocar_onyria(g, P0, num, Zone.MANO)
        _oros(g, P0, 5)
        # Imbloqueable impreso
        self.assertTrue(C.keywords_con_auras(g, frank, registrar=False) & K.KW_IMBLOQUEABLE)
        g.aplicar(Action.jugar(frank.uid))
        _cerrar_ventanas(g)
        self.assertEqual(frank.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def _verificar_frankenstein_salida(self, num):
        g = partida_onyria(seed=30082 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 5)
        frank = _colocar_aliado_listo(g, P0, num)
        E.destruir(g, P1, carta=frank.uid)
        _cerrar_ventanas(g)
        self.assertEqual(frank.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def _verificar_frankenstein_activada_repartir(self, num):
        g = partida_onyria(seed=30083 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 4)
        _rellenar_castillo(g, P1, 4)
        frank = _colocar_aliado_listo(g, P0, num)
        c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.CEMENTERIO)
        objetivo_mesa = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, objetivo_mesa)

        _activar(g, P0, frank, "activada:dr_frankenstein_reparte_y_destierra")
        _cerrar_ventanas(g)
        # Paso 1: repartir (1o elegir cartas para barajar, 2o para desterrar)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([c1.uid]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS" and "barajar" in g.elecciones[0].clave:
            g.aplicar(Action.elegir_cartas([c1.uid]))
        g.aplicar(Action.elegir_cartas([c2.uid]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS" and "desterrar" in g.elecciones[0].clave and c2.uid in g.elecciones[0].candidatos:
            g.aplicar(Action.elegir_cartas([c2.uid]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS" and objetivo_mesa.uid in g.elecciones[0].candidatos:
            # Paso 2: desterrar hasta 1 aliado en juego
            g.aplicar(Action.elegir_cartas([objetivo_mesa.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(c1.zona, Zone.CASTILLO)
        self.assertEqual(c2.zona, Zone.DESTIERRO)
        self.assertEqual(objetivo_mesa.zona, Zone.DESTIERRO)
        # 1/turno: no vuelve a ofrecerse este turno
        acts_rest = [a for a in activaciones_onyria(g, frank, P0)
                     if _clave_de(g, frank, a) == "activada:dr_frankenstein_reparte_y_destierra"]
        self.assertEqual(acts_rest, [])

    def _verificar_frankenstein_destierro_baraja(self, num):
        g = partida_onyria(seed=30084 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 3)
        frank = colocar_onyria(g, P0, num, Zone.DESTIERRO)
        _activar(g, P0, frank, "activada:dr_frankenstein_baraja_desde_destierro")
        _cerrar_ventanas(g)
        self.assertEqual(frank.zona, Zone.CASTILLO)

    def test_c3008_imbloqueable_y_etb_roba_dos(self):
        self._verificar_frankenstein_etb(3008)

    def test_c3008_salida_roba_dos(self):
        self._verificar_frankenstein_salida(3008)

    def test_c3008_activada_repartir_y_desterrar_aliado(self):
        self._verificar_frankenstein_activada_repartir(3008)

    def test_c3008_activada_destierro_baraja(self):
        self._verificar_frankenstein_destierro_baraja(3008)

    def test_c3168_imbloqueable_y_etb_roba_dos(self):
        self._verificar_frankenstein_etb(3168)

    def test_c3168_salida_roba_dos(self):
        self._verificar_frankenstein_salida(3168)

    def test_c3168_activada_repartir_y_desterrar_aliado(self):
        self._verificar_frankenstein_activada_repartir(3168)

    def test_c3168_activada_destierro_baraja(self):
        self._verificar_frankenstein_destierro_baraja(3168)

    # ------------------------------------------------------------------
    # #3028 Cuervo Nocturno (Talismán) — D1
    # ------------------------------------------------------------------
    def test_c3028_no_anulable_y_destierra_seis_tope_rival(self):
        g = partida_onyria(seed=30281)
        _vigilia(g, P0)
        _rellenar_castillo(g, P1, 8)
        cuervo = colocar_onyria(g, P0, 3028, Zone.MANO)
        anulador = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        _oros(g, P0, 5)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(cuervo.uid))
        # P1 no puede anular a Cuervo Nocturno (inmunidad: anular)
        if g.elecciones:
            resp_anular = [a for a in g.acciones_legales()
                           if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador.uid]
            self.assertEqual(resp_anular, [])
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)

    def test_c3028_exhumar_en_cementerio_si_ataco_turno_anterior(self):
        g = partida_onyria(seed=30282)
        _vigilia(g, P0, turno=3)
        _rellenar_castillo(g, P1, 8)
        cuervo = colocar_onyria(g, P0, 3028, Zone.CEMENTERIO)
        _oros(g, P0, 5)

        # Sin haber atacado en turno anterior -> NO tiene Exhumar
        self.assertFalse(g._tiene_exhumar(cuervo))
        jugar_ex = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == cuervo.uid and a.via_exhumar]
        self.assertEqual(jugar_ex, [])

        # Registrando ataque en turno anterior de P0 -> SÍ tiene Exhumar en Cementerio
        g.state.jugadores[P0].ataco_turno_anterior = True
        self.assertTrue(g._tiene_exhumar(cuervo))
        jugar_ex = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == cuervo.uid and a.via_exhumar]
        self.assertTrue(jugar_ex)
        g.aplicar(jugar_ex[0])
        _cerrar_ventanas(g)
        self.assertEqual(cuervo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 6)

    def test_c3028_d1_activada_mano_coste_fondo_y_cancelacion(self):
        # Caso 1: resolución normal (pone Cuervo + otra carta en fondo y roba 2)
        g = partida_onyria(seed=30283)
        _vigilia(g, P0)
        tope_cast = _rellenar_castillo(g, P0, 4)
        cuervo = colocar_onyria(g, P0, 3028, Zone.MANO)
        otra = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, otra)

        _activar(g, P0, cuervo, "activada:cuervo_nocturno_fondo_y_roba")
        # Orden de las 2 cartas al fondo del Castillo
        for uid_ord in (cuervo.uid, otra.uid):
            if g.elecciones and g.elecciones[0].tipo.name == "ORDEN":
                g.aplicar(Action.elegir_orden(uid_ord))
        _cerrar_ventanas(g)
        # Ambas fueron al fondo del Castillo y P0 robó 2 del tope
        self.assertEqual(cuervo.zona, Zone.CASTILLO)
        self.assertEqual(otra.zona, Zone.CASTILLO)
        cast_uids = [c.uid for c in list(g.state.jugadores[P0].castillo)]
        self.assertEqual(cast_uids[-2:], [cuervo.uid, otra.uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual({c.uid for c in g.state.jugadores[P0].mano},
                         {tope_cast[0].uid, tope_cast[1].uid})

        # Caso 2 (D1): si se cancela la habilidad, las cartas YA fueron al fondo y NO se roba
        g2 = partida_onyria(seed=30284)
        _vigilia(g2, P0)
        _rellenar_castillo(g2, P0, 4)
        cuervo2 = colocar_onyria(g2, P0, 3028, Zone.MANO)
        otra2 = colocar_onyria(g2, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g2, otra2)
        sheut = colocar_onyria(g2, P1, TALISMAN_SHEUT, Zone.MANO)
        _oros(g2, P1, 3)

        _activar(g2, P0, cuervo2, "activada:cuervo_nocturno_fondo_y_roba")
        for uid_ord in (cuervo2.uid, otra2.uid):
            if g2.elecciones and g2.elecciones[0].tipo.name == "ORDEN":
                g2.aplicar(Action.elegir_orden(uid_ord))
        # En Paso D, P1 cancela con Sheut
        self.assertTrue(g2.elecciones)
        resp_sheut = [a for a in g2.acciones_legales()
                      if a.tipo is ActionType.JUGAR_CARTA and a.uid == sheut.uid]
        self.assertTrue(resp_sheut)
        g2.aplicar(resp_sheut[0])
        if g2.elecciones and g2.elecciones[0].tipo.name == "OPCION":
            g2.aplicar(Action.elegir_opcion("cancelar"))
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([g2.elecciones[0].candidatos[0]]))
        _cerrar_ventanas(g2)
        self.assertEqual(cuervo2.zona, Zone.CASTILLO)
        self.assertEqual(otra2.zona, Zone.CASTILLO)
        self.assertEqual(len(g2.state.jugadores[P0].mano), 0)

    # ------------------------------------------------------------------
    # #3061 Dr. Moreau (Aliado)
    # ------------------------------------------------------------------
    def test_c3061_activada_destierro_paga_oro_y_baraja(self):
        g = partida_onyria(seed=30611)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 3)
        moreau = colocar_onyria(g, P0, 3061, Zone.DESTIERRO)
        # Sin Oro no se puede activar
        self.assertEqual(activaciones_onyria(g, moreau, P0), [])
        _oros(g, P0, 1)
        _activar(g, P0, moreau, "activada:dr_moreau_baraja_desde_destierro")
        _cerrar_ventanas(g)
        self.assertEqual(moreau.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c3061_etb_descarta_talisman_mira_y_descarta_rival(self):
        g = partida_onyria(seed=30612)
        _vigilia(g, P0)
        moreau = colocar_onyria(g, P0, 3061, Zone.MANO)
        tal_p0 = colocar_onyria(g, P0, TALISMAN_C2, Zone.MANO)
        tal_p1 = colocar_onyria(g, P1, TALISMAN_C3, Zone.MANO)
        ali_p1 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        _neutralizar(g, ali_p1)
        _oros(g, P0, 5)

        g.aplicar(Action.jugar(moreau.uid))
        _cerrar_ventanas(g)
        # Disparo opcional ETB: aceptar
        self.assertTrue(g.elecciones)
        _elegir_si(g)
        _cerrar_ventanas(g)
        self.assertEqual(tal_p0.zona, Zone.CEMENTERIO)
        self.assertEqual(tal_p1.zona, Zone.CEMENTERIO)
        self.assertEqual(ali_p1.zona, Zone.MANO)

    def test_c3061_salida_a_destierro_por_aliado(self):
        g = partida_onyria(seed=30613)
        _vigilia(g, P0)
        moreau = _colocar_aliado_listo(g, P0, 3061)
        fuente_aliado = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, fuente_aliado)
        tal_p0 = colocar_onyria(g, P0, TALISMAN_C2, Zone.MANO)
        tal_p1 = colocar_onyria(g, P1, TALISMAN_C3, Zone.MANO)

        E.desterrar(g, P1, carta=moreau.uid, fuente=fuente_aliado, zonas=("en juego",), a="rival")
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        _elegir_si(g)
        _cerrar_ventanas(g)
        self.assertEqual(moreau.zona, Zone.DESTIERRO)
        self.assertEqual(tal_p0.zona, Zone.CEMENTERIO)
        self.assertEqual(tal_p1.zona, Zone.CEMENTERIO)

    def test_c3061_movida_desde_cementerio_a_destierro_por_aliado(self):
        g = partida_onyria(seed=30614)
        _vigilia(g, P0)
        moreau = colocar_onyria(g, P0, 3061, Zone.CEMENTERIO)
        fuente_aliado = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, fuente_aliado)
        tal_p0 = colocar_onyria(g, P0, TALISMAN_C2, Zone.MANO)
        tal_p1 = colocar_onyria(g, P1, TALISMAN_C3, Zone.MANO)

        E.desterrar(g, P1, carta=moreau.uid, fuente=fuente_aliado, zonas=("cementerio",), a="rival")
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones)
        _elegir_si(g)
        _cerrar_ventanas(g)
        self.assertEqual(moreau.zona, Zone.DESTIERRO)
        self.assertEqual(tal_p0.zona, Zone.CEMENTERIO)
        self.assertEqual(tal_p1.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # #3102 / #3201 Mina Harker (Aliado)
    # ------------------------------------------------------------------
    def _verificar_mina_cementerio(self, num):
        g = partida_onyria(seed=31021 + num)
        _vigilia(g, P0)
        mina = colocar_onyria(g, P0, num, Zone.CEMENTERIO)
        ali_cem = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        tal_cem = colocar_onyria(g, P0, TALISMAN_C2, Zone.CEMENTERIO)
        _oros(g, P0, 1)

        _activar(g, P0, mina, "activada:mina_harker_cementerio_sube_no_talisman")
        _cerrar_ventanas(g)
        self.assertEqual(mina.zona, Zone.DESTIERRO)
        self.assertEqual(ali_cem.zona, Zone.MANO)
        self.assertEqual(tal_cem.zona, Zone.CEMENTERIO)

    def _verificar_mina_repartir(self, num):
        g = partida_onyria(seed=31022 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 3)
        _rellenar_castillo(g, P1, 3)
        mina = _colocar_aliado_listo(g, P0, num)
        # 2 Aliados en Destierros (1 propio + 1 rival) -> hasta 2 cartas
        colocar_onyria(g, P0, ALIADO_C1, Zone.DESTIERRO)
        colocar_onyria(g, P1, ALIADO_C2, Zone.DESTIERRO)
        colocar_onyria(g, P1, TALISMAN_C2, Zone.DESTIERRO)  # no Aliado, no cuenta
        c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.CEMENTERIO)
        c3 = colocar_onyria(g, P1, TOTEM_C2, Zone.CEMENTERIO)

        _activar(g, P0, mina, "activada:mina_harker_reparte_por_aliados_destierro")
        _cerrar_ventanas(g)
        g.aplicar(Action.elegir_cartas([c1.uid]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS" and "barajar" in g.elecciones[0].clave:
            g.aplicar(Action.elegir_cartas([c1.uid]))
        g.aplicar(Action.elegir_cartas([c2.uid]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS" and "desterrar" in g.elecciones[0].clave:
            g.aplicar(Action.elegir_cartas([c2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(c1.zona, Zone.CASTILLO)
        self.assertEqual(c2.zona, Zone.DESTIERRO)
        self.assertEqual(c3.zona, Zone.CEMENTERIO)

    def test_c3102_cementerio_sube_no_talisman(self):
        self._verificar_mina_cementerio(3102)

    def test_c3102_reparte_por_aliados_en_destierros(self):
        self._verificar_mina_repartir(3102)

    def test_c3201_cementerio_sube_no_talisman(self):
        self._verificar_mina_cementerio(3201)

    def test_c3201_reparte_por_aliados_en_destierros(self):
        self._verificar_mina_repartir(3201)

    # ------------------------------------------------------------------
    # #3105 / #3204 Lucy (Aliado)
    # ------------------------------------------------------------------
    def _verificar_lucy_etb(self, num):
        # Caso negativo: 7 cartas en destierro rival -> NO dispara
        g_neg = partida_onyria(seed=31051 + num)
        _vigilia(g_neg, P0)
        for _ in range(7):
            colocar_onyria(g_neg, P1, ALIADO_C1, Zone.DESTIERRO)
        oro_p1 = colocar_onyria(g_neg, P1, 3378, Zone.RESERVA_ORO)
        lucy_neg = colocar_onyria(g_neg, P0, num, Zone.MANO)
        _oros(g_neg, P0, 5)
        g_neg.aplicar(Action.jugar(lucy_neg.uid))
        _cerrar_ventanas(g_neg)
        self.assertFalse(C.silenciada(g_neg, oro_p1))

        # Caso positivo con 3 Oros rivales: exige elegir exactamente 2 (no admite 0 ni 1)
        g = partida_onyria(seed=31052 + num)
        _vigilia(g, P0)
        for _ in range(8):
            colocar_onyria(g, P1, ALIADO_C1, Zone.DESTIERRO)
        o1 = colocar_onyria(g, P1, 3378, Zone.RESERVA_ORO)
        o2 = colocar_onyria(g, P1, 3378, Zone.ORO_PAGADO)
        o3 = colocar_onyria(g, P1, 3378, Zone.RESERVA_ORO)
        lucy = colocar_onyria(g, P0, num, Zone.MANO)
        _oros(g, P0, 5)
        g.aplicar(Action.jugar(lucy.uid))
        _cerrar_ventanas(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        pend = g.elecciones[0]
        self.assertEqual((pend.minimo, pend.maximo), (2, 2))
        g.aplicar(Action.elegir_cartas([o1.uid, o2.uid]))
        _cerrar_ventanas(g)
        self.assertTrue(C.silenciada(g, o1))
        self.assertTrue(C.silenciada(g, o2))
        self.assertFalse(C.silenciada(g, o3))

        # En la medida de lo posible: si el rival solo controla 1 Oro, lo convierte igualmente
        g1 = partida_onyria(seed=31055 + num)
        _vigilia(g1, P0)
        for _ in range(8):
            colocar_onyria(g1, P1, ALIADO_C1, Zone.DESTIERRO)
        o_unico = colocar_onyria(g1, P1, 3378, Zone.RESERVA_ORO)
        lucy1 = colocar_onyria(g1, P0, num, Zone.MANO)
        _oros(g1, P0, 5)
        g1.aplicar(Action.jugar(lucy1.uid))
        _cerrar_ventanas(g1)
        self.assertTrue(C.silenciada(g1, o_unico))

    def _verificar_lucy_no_cancelable(self, num):
        g = partida_onyria(seed=31053 + num)
        _vigilia(g, P0)
        for _ in range(8):
            colocar_onyria(g, P1, ALIADO_C1, Zone.DESTIERRO)
        o1 = colocar_onyria(g, P1, 3378, Zone.RESERVA_ORO)
        lucy = colocar_onyria(g, P0, num, Zone.MANO)
        sheut = colocar_onyria(g, P1, TALISMAN_SHEUT, Zone.MANO)
        _oros(g, P0, 5)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(lucy.uid))
        # Paso D de la jugada de Lucy: no responder
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([o1.uid]))
        # En el Paso D del ETB de Lucy, Sheut NO puede cancelar esa habilidad
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            resp_sheut = [a for a in g.acciones_legales()
                          if a.tipo is ActionType.JUGAR_CARTA and a.uid == sheut.uid]
            self.assertEqual(resp_sheut, [])
        _cerrar_ventanas(g)
        self.assertTrue(C.silenciada(g, o1))

    def _verificar_lucy_activada(self, num):
        g = partida_onyria(seed=31054 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P1, 4)
        lucy = _colocar_aliado_listo(g, P0, num)
        _activar(g, P0, lucy, "activada:lucy_rival_destierra_tope")
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)
        # 1/turno
        self.assertEqual(activaciones_onyria(g, lucy, P0), [])

    def test_c3105_etb_convierte_dos_oros_con_ocho_en_destierro_rival(self):
        self._verificar_lucy_etb(3105)

    def test_c3105_etb_no_puede_ser_cancelada(self):
        self._verificar_lucy_no_cancelable(3105)

    def test_c3105_activada_en_tu_turno_rival_destierra_tope(self):
        self._verificar_lucy_activada(3105)

    def test_c3204_etb_convierte_dos_oros_con_ocho_en_destierro_rival(self):
        self._verificar_lucy_etb(3204)

    def test_c3204_etb_no_puede_ser_cancelada(self):
        self._verificar_lucy_no_cancelable(3204)

    def test_c3204_activada_en_tu_turno_rival_destierra_tope(self):
        self._verificar_lucy_activada(3204)

    # ------------------------------------------------------------------
    # #3106 / #3205 Primer Shoggoth (Aliado)
    # ------------------------------------------------------------------
    def _verificar_primer_shoggoth(self, num):
        g = partida_onyria(seed=31061 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 5)
        _rellenar_castillo(g, P1, 5)
        sh1 = _colocar_aliado_listo(g, P0, num)
        sh2 = _colocar_aliado_listo(g, P0, num)
        sh3 = _colocar_aliado_listo(g, P0, num)
        self.assertTrue(g._tiene_exhumar(sh1))
        sac1 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        sac2 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        sac3 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, sac1)
        _neutralizar(g, sac2)
        _neutralizar(g, sac3)
        cem1 = colocar_onyria(g, P0, ALIADO_C2, Zone.CEMENTERIO)
        cem2 = colocar_onyria(g, P0, ALIADO_C2, Zone.CEMENTERIO)

        # Primera activación (sh1 destruye sac1 -> elige Castillo rival -> baraja 2 del cementerio)
        _activar(g, P0, sh1, "activada:primer_shoggoth_destruye_aliado_destierra_y_baraja",
                 seleccion=(sac1.uid,))
        _cerrar_ventanas(g)
        g.aplicar(Action.elegir_opcion("rival"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(sac1.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertEqual(cem1.zona, Zone.CASTILLO)
        self.assertEqual(cem2.zona, Zone.CASTILLO)

        # Segunda activación con otra copia (sh2 destruye sac2 -> elige Castillo propio)
        _activar(g, P0, sh2, "activada:primer_shoggoth_destruye_aliado_destierra_y_baraja",
                 seleccion=(sac2.uid,))
        _cerrar_ventanas(g)
        g.aplicar(Action.elegir_opcion("propio"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([]))
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)

        # Tercera copia (sh3) bloqueada por limite_por_nombre=2
        self.assertEqual(activaciones_onyria(g, sh3, P0), [])

    def test_c3106_exhumar_y_activada_destruye_otro_aliado_limite_nombre_2(self):
        self._verificar_primer_shoggoth(3106)

    def test_c3205_exhumar_y_activada_destruye_otro_aliado_limite_nombre_2(self):
        self._verificar_primer_shoggoth(3205)

    # ------------------------------------------------------------------
    # #3107 / #3206 Lenore (Aliado)
    # ------------------------------------------------------------------
    def _verificar_lenore_etb(self, num):
        g = partida_onyria(seed=31071 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 3)
        ali_propio = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, ali_propio)
        # Con Lenore en mesa + ali_propio => 2 aliados propios -> hasta 2 cartas rival <=2
        r1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        r2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        r3 = _colocar_aliado_listo(g, P1, ALIADO_C3)  # coste 3: no elegible
        _neutralizar(g, r1)
        _neutralizar(g, r2)
        _neutralizar(g, r3)
        cem = [colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO) for _ in range(4)]

        lenore = colocar_onyria(g, P0, num, Zone.MANO)
        self.assertTrue(g._tiene_exhumar(lenore))
        _oros(g, P0, 5)
        g.aplicar(Action.jugar(lenore.uid))
        _cerrar_ventanas(g)
        # Paso 1: desterrar hasta 2 rivales de coste <= 2 (elegimos 2 -> habilita barajar hasta 4)
        self.assertTrue(g.elecciones)
        self.assertNotIn(r3.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas([r1.uid, r2.uid]))
        # Paso 2: barajar hasta 2*2=4 cartas de tu Cementerio
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].maximo, 4)
        g.aplicar(Action.elegir_cartas([c.uid for c in cem[:3]]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([c.uid for c in cem[:3]]))
        _cerrar_ventanas(g)
        self.assertEqual(r1.zona, Zone.DESTIERRO)
        self.assertEqual(r2.zona, Zone.DESTIERRO)
        self.assertEqual(r3.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(sum(1 for c in cem if c.zona is Zone.CASTILLO), 3)

    def test_c3107_exhumar_y_etb_destierra_y_baraja(self):
        self._verificar_lenore_etb(3107)

    def test_c3206_exhumar_y_etb_destierra_y_baraja(self):
        self._verificar_lenore_etb(3206)

    # ------------------------------------------------------------------
    # #3116 / #3215 Leng (Tótem)
    # ------------------------------------------------------------------
    def _verificar_leng_no_anulable(self, num):
        g = partida_onyria(seed=31161 + num)
        _vigilia(g, P0)
        leng = colocar_onyria(g, P0, num, Zone.MANO)
        anulador = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        _oros(g, P0, 5)
        _oros(g, P1, 3)
        g.aplicar(Action.jugar(leng.uid))
        if g.elecciones:
            resp = [a for a in g.acciones_legales()
                    if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador.uid]
            self.assertEqual(resp, [])
        _cerrar_ventanas(g)
        self.assertEqual(leng.zona, Zone.LINEA_APOYO)

    def _verificar_leng_coste_y_momentos(self, num):
        g = partida_onyria(seed=31162 + num)
        _vigilia(g, P0)
        leng = colocar_onyria(g, P0, num, Zone.MANO)
        coste_base = def_de_onyria(num).coste_oro
        # En turno propio: coste normal
        self.assertEqual(g.coste_efectivo(leng, jugador=P0), coste_base)
        # En turno oponente: reduce en 1
        _vigilia(g, P1)
        self.assertEqual(g.coste_efectivo(leng, jugador=P0), max(0, coste_base - 1))
        # Declara momentos_jugar: cualquier_fase
        self.assertIn("cualquier_fase", entrada_de_onyria(num).get("momentos_jugar", []))

    def _verificar_leng_etb_y_comienzo_turno(self, num):
        g = partida_onyria(seed=31163 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P1, 10)
        # 3 Oros reales en Reserva rival y 1 en Oro Pagado (solo cuentan los de Reserva)
        for _ in range(3):
            colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        colocar_onyria(g, P1, ORO_SIN, Zone.ORO_PAGADO)
        leng = colocar_onyria(g, P0, num, Zone.MANO)
        _oros(g, P0, 5)

        g.aplicar(Action.jugar(leng.uid))
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)

        # Al comienzo de tu turno vuelve a desterrar tantos como Oros en Reserva rival
        g._disparar_ventana("comienzo_turno")
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 6)

    def test_c3116_no_puede_ser_anulado(self):
        self._verificar_leng_no_anulable(3116)

    def test_c3116_cualquier_fase_y_descuento_turno_oponente(self):
        self._verificar_leng_coste_y_momentos(3116)

    def test_c3116_etb_y_comienzo_turno_destierra_por_reserva(self):
        self._verificar_leng_etb_y_comienzo_turno(3116)

    def test_c3215_no_puede_ser_anulado(self):
        self._verificar_leng_no_anulable(3215)

    def test_c3215_cualquier_fase_y_descuento_turno_oponente(self):
        self._verificar_leng_coste_y_momentos(3215)

    def test_c3215_etb_y_comienzo_turno_destierra_por_reserva(self):
        self._verificar_leng_etb_y_comienzo_turno(3215)

    # ------------------------------------------------------------------
    # #3137 / #3236 Vathek (Aliado)
    # ------------------------------------------------------------------
    def _verificar_vathek_etb(self, num):
        g = partida_onyria(seed=31371 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P1, 3)
        vathek = colocar_onyria(g, P0, num, Zone.MANO)
        ali_mano = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, ali_mano)
        r1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        r2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, r1)
        _neutralizar(g, r2)
        _oros(g, P0, 5)

        g.aplicar(Action.jugar(vathek.uid))
        _cerrar_ventanas(g)
        _elegir_si(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([r1.uid, r2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(ali_mano.zona, Zone.MANO)
        self.assertEqual(r1.zona, Zone.CASTILLO)
        self.assertEqual(r2.zona, Zone.CASTILLO)

    def _verificar_vathek_cementerio(self, num):
        g = partida_onyria(seed=31372 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 4)
        _rellenar_castillo(g, P1, 4)
        vathek = colocar_onyria(g, P0, num, Zone.CEMENTERIO)
        c1 = colocar_onyria(g, P1, ALIADO_C1, Zone.CEMENTERIO)
        c2 = colocar_onyria(g, P1, ALIADO_C2, Zone.CEMENTERIO)
        _oros(g, P0, 1)

        _activar(g, P0, vathek, "activada:vathek_cementerio_baraja_y_roba")
        _cerrar_ventanas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion("rival"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([c1.uid, c2.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(vathek.zona, Zone.DESTIERRO)
        self.assertEqual(c1.zona, Zone.CASTILLO)
        self.assertEqual(c2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c3137_etb_muestra_aliado_baraja_rivales(self):
        self._verificar_vathek_etb(3137)

    def test_c3137_cementerio_baraja_dos_y_roba_dos(self):
        self._verificar_vathek_cementerio(3137)

    def test_c3236_etb_muestra_aliado_baraja_rivales(self):
        self._verificar_vathek_etb(3236)

    def test_c3236_cementerio_baraja_dos_y_roba_dos(self):
        self._verificar_vathek_cementerio(3236)

    def test_c3137_regresion_un_cementerio_asimetrico_sin_deadlock(self):
        # Regresión seed=182: si P0 tiene 1 carta y P1 tiene 4 con n=2 (hasta=False),
        # el selector "elegir" excluye el Cementerio de P0 (< 2) para evitar deadlock.
        g = partida_onyria(seed=1820)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 4)
        _rellenar_castillo(g, P1, 4)
        solo_p0 = colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        p1_cartas = [colocar_onyria(g, P1, ALIADO_C1, Zone.CEMENTERIO) for _ in range(4)]

        E.barajar(g, P0, n=2, objetivo="cementerio", de="elegir", hasta=False)
        self.assertEqual(len(g.elecciones), 1)
        pend = g.elecciones[0]
        self.assertNotIn(solo_p0.uid, pend.candidatos)
        self.assertEqual(set(pend.candidatos), {c.uid for c in p1_cartas})
        self.assertTrue(g.acciones_legales())
        g.aplicar(Action.elegir_cartas([p1_cartas[0].uid, p1_cartas[1].uid]))
        self.assertEqual(p1_cartas[0].zona, Zone.CASTILLO)
        self.assertEqual(p1_cartas[1].zona, Zone.CASTILLO)
        self.assertEqual(solo_p0.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # #3152 / #3251 Jauría (Talismán) — D3
    # ------------------------------------------------------------------
    def _verificar_jauria_resolucion_d3(self, num):
        # Caso 1: Destruye Aliado coste 3 -> baraja 1 carta de la mano
        g = partida_onyria(seed=31521 + num)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 3)
        jauria = colocar_onyria(g, P0, num, Zone.MANO)
        en_mano = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, en_mano)
        objetivo_c3 = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, objetivo_c3)
        _oros(g, P0, 5)

        g.aplicar(Action.jugar(jauria.uid))
        g.aplicar(Action.elegir_opcion("destruir"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([objetivo_c3.uid]))
        _cerrar_ventanas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([en_mano.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(objetivo_c3.zona, Zone.CEMENTERIO)
        self.assertEqual(en_mano.zona, Zone.CASTILLO)

        # Caso 2 (D3): objetivo coste 3 Indestructible -> NO fue destruido -> NO baraja mano
        g2 = partida_onyria(seed=31522 + num)
        _vigilia(g2, P0)
        _rellenar_castillo(g2, P0, 3)
        jauria2 = colocar_onyria(g2, P0, num, Zone.MANO)
        en_mano2 = colocar_onyria(g2, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g2, en_mano2)
        indestr = _colocar_aliado_listo(g2, P1, ALIADO_C3)
        _neutralizar(g2, indestr)
        E.conceder_keyword(g2, P1, carta=indestr.uid, keyword="indestructible", duracion="turno")
        _oros(g2, P0, 5)

        g2.aplicar(Action.jugar(jauria2.uid))
        g2.aplicar(Action.elegir_opcion("destruir"))
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([indestr.uid]))
        _cerrar_ventanas(g2)
        self.assertEqual(indestr.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(en_mano2.zona, Zone.MANO)

        # Caso 3: Destierra Aliado coste 2 -> coste < 3 -> NO baraja mano
        g3 = partida_onyria(seed=31523 + num)
        _vigilia(g3, P0)
        _rellenar_castillo(g3, P0, 3)
        jauria3 = colocar_onyria(g3, P0, num, Zone.MANO)
        en_mano3 = colocar_onyria(g3, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g3, en_mano3)
        objetivo_c2 = _colocar_aliado_listo(g3, P1, ALIADO_C2)
        _neutralizar(g3, objetivo_c2)
        _oros(g3, P0, 5)

        g3.aplicar(Action.jugar(jauria3.uid))
        g3.aplicar(Action.elegir_opcion("desterrar"))
        if g3.elecciones and g3.elecciones[0].tipo.name == "CARTAS":
            g3.aplicar(Action.elegir_cartas([objetivo_c2.uid]))
        _cerrar_ventanas(g3)
        self.assertEqual(objetivo_c2.zona, Zone.DESTIERRO)
        self.assertEqual(en_mano3.zona, Zone.MANO)

    def _verificar_jauria_cementerio(self, num):
        g = partida_onyria(seed=31524 + num)
        _vigilia(g, P0)
        arma = colocar_onyria(g, P0, ARMA_C1, Zone.CASTILLO)
        totem = colocar_onyria(g, P0, TOTEM_C2, Zone.CASTILLO)
        _rellenar_castillo(g, P0, 2)
        jauria = colocar_onyria(g, P0, num, Zone.CEMENTERIO)
        _oros(g, P0, 1)

        _activar(g, P0, jauria, "activada:jauria_cementerio_busca_arma_o_totem")
        _cerrar_ventanas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertIn(arma.uid, g.elecciones[0].candidatos)
            self.assertIn(totem.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([arma.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(jauria.zona, Zone.DESTIERRO)
        self.assertEqual(arma.zona, Zone.MANO)

    def test_c3152_modos_destruir_desterrar_y_d3(self):
        self._verificar_jauria_resolucion_d3(3152)

    def test_c3152_cementerio_busca_arma_o_totem(self):
        self._verificar_jauria_cementerio(3152)

    def test_c3251_modos_destruir_desterrar_y_d3(self):
        self._verificar_jauria_resolucion_d3(3251)

    def test_c3251_cementerio_busca_arma_o_totem(self):
        self._verificar_jauria_cementerio(3251)

    # ------------------------------------------------------------------
    # #3313 Cruzar el Bosque (Talismán) — D2
    # ------------------------------------------------------------------
    def test_c3313_d2_mano_a_destierro_y_destierro_a_castillo_y_modos(self):
        # 1) Jugado desde Mano -> modo subir_rival + roba 2 -> va a Destierro
        g = partida_onyria(seed=33131)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 6)
        cruzar = colocar_onyria(g, P0, 3313, Zone.MANO)
        obj_p1 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, obj_p1)
        _oros(g, P0, 5)

        g.aplicar(Action.jugar(cruzar.uid))
        g.aplicar(Action.elegir_opcion("subir_rival"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([obj_p1.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(obj_p1.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(cruzar.zona, Zone.DESTIERRO)

        # 2) Jugado desde Destierro -> modo destruir_dos (ambos jugadores <=1) + roba 2 -> Baraja al Castillo
        c_p0 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        c_p1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, c_p0)
        _neutralizar(g, c_p1)
        _oros(g, P0, 5)
        jugar_dest = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.JUGAR_CARTA and a.uid == cruzar.uid and a.via_destierro]
        self.assertTrue(jugar_dest, "Cruzar el Bosque debe poder jugarse desde el Destierro")
        g.aplicar(jugar_dest[0])
        g.aplicar(Action.elegir_opcion("destruir_dos"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([c_p0.uid, c_p1.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(c_p0.zona, Zone.CEMENTERIO)
        self.assertEqual(c_p1.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 4)
        self.assertEqual(cruzar.zona, Zone.CASTILLO)

    def test_c3313_d2_anulado_desde_mano_y_desde_destierro(self):
        # Anulado desde Mano -> va a Destierro igualmente
        g = partida_onyria(seed=33132)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 4)
        cruzar = colocar_onyria(g, P0, 3313, Zone.MANO)
        anulador = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        _oros(g, P0, 5)
        _oros(g, P1, 3)

        g.aplicar(Action.jugar(cruzar.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion("destruir_dos"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([]))
        resp = [a for a in g.acciones_legales()
                if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador.uid]
        self.assertTrue(resp)
        g.aplicar(resp[0])
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([cruzar.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(cruzar.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

        # Anulado desde Destierro -> se Baraja en el Castillo igualmente
        anulador2 = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)
        _oros(g, P0, 5)
        _oros(g, P1, 3)
        jugar_dest = [a for a in g.acciones_legales()
                      if a.tipo is ActionType.JUGAR_CARTA and a.uid == cruzar.uid and a.via_destierro]
        self.assertTrue(jugar_dest)
        g.aplicar(jugar_dest[0])
        if g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion("destruir_dos"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([]))
        resp2 = [a for a in g.acciones_legales()
                 if a.tipo is ActionType.JUGAR_CARTA and a.uid == anulador2.uid]
        self.assertTrue(resp2)
        g.aplicar(resp2[0])
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([cruzar.uid]))
        _cerrar_ventanas(g)
        self.assertEqual(cruzar.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    # ------------------------------------------------------------------
    # #3378 Animita (Oro)
    # ------------------------------------------------------------------
    def test_c3378_etb_cada_jugador_bota_tres_y_robas_uno(self):
        g = partida_onyria(seed=33781)
        _vigilia(g, P0)
        _rellenar_castillo(g, P0, 6)
        _rellenar_castillo(g, P1, 6)
        animita = colocar_onyria(g, P0, 3378, Zone.MANO)

        g.aplicar(Action.oro(animita.uid))
        _cerrar_ventanas(g)
        self.assertEqual(animita.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c3378_activada_vigilia_concede_exhumar_no_talisman(self):
        g = partida_onyria(seed=33782)
        _vigilia(g, P0)
        animita = colocar_onyria(g, P0, 3378, Zone.RESERVA_ORO)
        ali_cem = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        tal_cem = colocar_onyria(g, P0, TALISMAN_C2, Zone.CEMENTERIO)
        _neutralizar(g, ali_cem)

        self.assertFalse(g._tiene_exhumar(ali_cem))
        _activar(g, P0, animita, "activada:animita_concede_exhumar")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertIn(ali_cem.uid, g.elecciones[0].candidatos)
            self.assertNotIn(tal_cem.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([ali_cem.uid]))
        _cerrar_ventanas(g)
        self.assertTrue(g._tiene_exhumar(ali_cem))
        self.assertFalse(g._tiene_exhumar(tal_cem))
        # 1/turno
        self.assertEqual(activaciones_onyria(g, animita, P0), [])


if __name__ == "__main__":
    unittest.main()
