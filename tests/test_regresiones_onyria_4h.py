"""Regresiones dirigidas de las 9 causas raiz de la maraton Onyria 4h (70,922 partidas).

Cubre cada familia de fallo detectada en ``PRUEBA_ONYRIA_4H_RESULTADO.json``:
- Familia A (702x): ``ganador is not None`` no dejaba limpiar ``g.elecciones``.
- Familia B (305x): coste compuesto (``botar 3`` + ``desterrar 1``) tras D17.
- Familia C (23x): disparada en Paso C con coste ``mostrar`` y >=2 candidatas +
  cierre defensivo de ``jugar_*_reanudar``.
- Familia D (19x): oferta ``sin_coste`` cuando existe ``limite_jugadas_sin_coste``.
- Familia E + H3 (8x + 1x): ``planificar_consumo_oro_virtual`` ignoraba ``accion``.
- Familia F (3x): ``permiso_activar_fuera`` en juego sobre carta rival con coste
  ``fuente_propia``.
- Familia G (3x): ``limites_entradas_no_oro`` bloqueaba Talismanes u Oros.
- Familia H1 + H2 (2x): ``puede_sin_coste_alternativo`` omitia recargos
  ``afectar``/``accion`` de Talismanes.
- Familia I (1x): ``_acciones_habilidad_activada`` omitia validar compuesto con
  exactamente ``sub.n`` candidatas de seleccion.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_onyria import (  # noqa: E402
    DB_ONYRIA, Action, Zone,
    activaciones_onyria, colocar_onyria, partida_onyria,
    relleno_onyria, responder_onyria,
)
from myl.engine.costes import CosteNoPagable, _preparar_plan_oro  # noqa: E402
from myl.engine.elecciones import EleccionPendiente, TipoEleccion  # noqa: E402
from myl.engine.oro_virtual import (  # noqa: E402
    CreditoOroVirtual, RestriccionOroVirtual, planificar_consumo_oro_virtual,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1

# Numeros globales Onyria involucrados en los patrones reales
ALLAN_QUATERMAIN = 3024
NEMO = 3044
NODENS = 3052
FORMA_DE_NIEBLA = 3071
PARIS = 3074
DR_ARMITAGE = 3144
DR_FRANKENSTEIN = 3168
HIBRIDOS = 3221
INTI = 3267
ORO_INERTE = 3300          # #3300 Flor de Lis (sin habilidades)
CUEVA_DE_MONTESINOS = 3360
NECRONOMICON = 3369
ANIMITA = 3378
SHEUT = 3382


def _llenar_castillo(g, jugador: int, n: int) -> list:
    return [
        colocar_onyria(g, jugador, ORO_INERTE, Zone.CASTILLO)
        for _ in range(n)
    ]


class TestRegresionesOnyria4H(unittest.TestCase):
    # ------------------------------------------------------------------
    # Familia A: ganador != None limpia elecciones pendientes y marcos
    # ------------------------------------------------------------------
    def test_a1_derrota_d17_en_auto_avanzar_limpia_elecciones_y_marcos(self):
        g = partida_onyria(400044)
        _llenar_castillo(g, P1, 8)
        _llenar_castillo(g, P0, 1)
        frank = colocar_onyria(g, P0, DR_FRANKENSTEIN, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g._jugar_carta(P0, frank.uid, None)
        self.assertEqual(g.state.ganador, P1)
        g.elecciones.append(EleccionPendiente(
            clave="pago_oro:declarar_entrada:P0", jugador=P0,
            tipo=TipoEleccion.CARTAS, prompt="colgada",
            candidatos=(frank.uid,), minimo=0, maximo=1, n=1,
            parametro="declaracion_disparadores", jugador_programa=P0,
        ))
        g.auto_avanzar()
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g.en_curso, [])

    def test_a2_derrota_d17_por_poner_oro_limpia_elecciones_en_aplicar(self):
        g = partida_onyria(400158)
        _llenar_castillo(g, P1, 8)
        _llenar_castillo(g, P0, 1)
        anim = colocar_onyria(g, P0, ANIMITA, Zone.MANO)
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[P0].oro_puesto_este_turno = False
        # Simula una eleccion previa remanente resuelta al final junto al turno
        g.aplicar(Action.oro(anim.uid))
        self.assertEqual(g.state.ganador, P1)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g.en_curso, [])

    # ------------------------------------------------------------------
    # Familia B: compuesto botar 3 + desterrar 1 con D17 sin RuntimeError
    # ------------------------------------------------------------------
    def test_b_compuesto_botar_3_destierra_con_d17_no_lanza(self):
        g = partida_onyria(400027)
        _llenar_castillo(g, P1, 8)
        _llenar_castillo(g, P0, 3)      # exacto para botar 3 -> derrota D17
        armitage = colocar_onyria(g, P0, DR_ARMITAGE, Zone.LINEA_DEFENSA)
        victima = colocar_onyria(g, P0, ORO_INERTE, Zone.MANO)
        acts = [
            a for a in activaciones_onyria(g, armitage, P0)
            if victima.uid in (a.uids or ())
        ]
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        self.assertEqual(g.state.ganador, P1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 0)
        self.assertIs(victima.zona, Zone.MANO)
        self.assertEqual(g.elecciones, [])

    # ------------------------------------------------------------------
    # Familia C: coste `mostrar` en disparada con >=2 candidatas + jugandose=False
    # ------------------------------------------------------------------
    def test_c1_disparada_coste_mostrar_con_multiples_armas_completa_y_limpia_jugandose(self):
        g = partida_onyria(401318)
        _llenar_castillo(g, P0, 10)
        _llenar_castillo(g, P1, 10)
        armas = [d for d in DB_ONYRIA.all() if d.tipo.name == "ARMA"]
        self.assertGreaterEqual(len(armas), 2)
        nemo = colocar_onyria(g, P1, NEMO, Zone.LINEA_DEFENSA)
        arma1 = colocar_onyria(g, P1, int(armas[0].numero), Zone.MANO)
        arma2 = colocar_onyria(g, P1, int(armas[1].numero), Zone.MANO)
        nodens = colocar_onyria(g, P0, NODENS, Zone.MANO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        decl_nemo = next(
            e for e in g.habilidades[nemo.def_id]["programa"]
            if e.get("clave") == "disparada:nemo_poner_carta_salida_como_aliado_f2"
        )
        res = g._aplicar_pago_coste_disparador(
            P1,
            coste_disparador=decl_nemo["coste"],
            fuente_uid=nemo.uid,
            clave_disparador=decl_nemo["clave"],
        )
        self.assertEqual(len(res["pendientes"]), 1)
        pend = res["pendientes"][0]
        self.assertEqual(set(pend.candidatos), {arma1.uid, arma2.uid})
        g.aplicar(Action.elegir_cartas((arma1.uid,)))
        self.assertEqual(g.elecciones, [])
        g.aplicar(Action.jugar(nodens.uid))
        responder_onyria(g)
        self.assertFalse(nodens.jugandose)
        self.assertIs(nodens.zona, Zone.LINEA_DEFENSA)

    def test_c2_cierre_defensivo_si_aborta_paso_con_jugar_carta_reanudar(self):
        g = partida_onyria(401319)
        _llenar_castillo(g, P0, 8)
        _llenar_castillo(g, P1, 8)
        carta = colocar_onyria(g, P0, DR_FRANKENSTEIN, Zone.MANO)
        marco = g._abrir_marco_jugada(carta, P0, Zone.MANO, None)
        carta.jugandose = True
        pend = EleccionPendiente(
            clave="test:cierre_defensivo", jugador=P0, tipo=TipoEleccion.OPCION,
            prompt="elige", opciones=("ok",), parametro="elegida",
            jugador_programa=P0,
            al_resolver=lambda _g: {"abortar": True, "errores": {"test": "fallo"}},
            programa_restante=[{
                "op": "jugar_carta_reanudar",
                "params": {"jugador": P0, "uid": carta.uid,
                           "origen": Zone.MANO.value, "objetivo": None, "coste": 0},
            }],
        )
        g.elecciones.append(pend)
        g.aplicar(Action.elegir_opcion("ok"))
        self.assertFalse(carta.jugandose)
        self.assertEqual(g.en_curso, [])
        self.assertNotIn(marco, g.en_curso)

    # ------------------------------------------------------------------
    # Familia D: limite_jugadas_sin_coste alinea consulta y ejecucion
    # ------------------------------------------------------------------
    def test_d_necronomicon_impide_segunda_jugada_sin_coste_alternativo(self):
        g = partida_onyria(402116)
        _llenar_castillo(g, P0, 8)
        _llenar_castillo(g, P1, 8)
        colocar_onyria(g, P1, NECRONOMICON, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, DR_FRANKENSTEIN, Zone.LINEA_DEFENSA)
        niebla1 = colocar_onyria(g, P0, FORMA_DE_NIEBLA, Zone.MANO)
        niebla2 = colocar_onyria(g, P0, FORMA_DE_NIEBLA, Zone.MANO)
        oro_sac1 = colocar_onyria(g, P0, ORO_INERTE, Zone.RESERVA_ORO)
        oro_sac2 = colocar_onyria(g, P0, ORO_INERTE, Zone.RESERVA_ORO)
        self.assertTrue(g.puede_sin_coste_alternativo(P0, niebla1)[0])
        g.aplicar(Action.jugar(niebla1.uid, sin_coste=True,
                               seleccion_coste=(oro_sac1.uid,)))
        responder_onyria(g, elegir=(objetivo.uid,))
        self.assertFalse(g.puede_sin_coste_alternativo(P0, niebla2)[0])
        alternas_n2 = [
            a for a in g.acciones_legales(P0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == niebla2.uid and a.sin_coste
        ]
        self.assertEqual(alternas_n2, [], (oro_sac2.uid, alternas_n2))

    # ------------------------------------------------------------------
    # Familia E + H3: planificar_consumo_oro_virtual filtra por `accion`
    # ------------------------------------------------------------------
    def test_e_h3_oro_virtual_activar_no_mezcla_creditos_de_jugar_carta(self):
        creditos = [
            CreditoOroVirtual(
                identificador=3, cantidad=3,
                restriccion=RestriccionOroVirtual(
                    accion="jugar_carta",
                    tipos=("Aliados", "Armas", "Talismanes", "Tótems", "Oros"),
                ),
                duracion="fin_turno", turno_generacion=1, jugador_generacion=P0,
            ),
            CreditoOroVirtual(
                identificador=4, cantidad=1,
                restriccion=RestriccionOroVirtual(),
                duracion="fin_turno", turno_generacion=1, jugador_generacion=P0,
            ),
        ]
        plan1 = planificar_consumo_oro_virtual(
            creditos, 1, tipo_carta="Talismanes", accion="activar",
        )
        self.assertFalse(plan1.requiere_eleccion)
        self.assertEqual(plan1.asignaciones, ((4, 1),))
        self.assertEqual(plan1.disponible, 1)

        g = partida_onyria(442154)
        _llenar_castillo(g, P0, 8)
        _llenar_castillo(g, P1, 8)
        p0 = g.state.jugadores[P0]
        p0.creditos_oro_virtual.extend(creditos)
        self.assertEqual(p0.oro_virtual, 4)
        hib = colocar_onyria(g, P0, HIBRIDOS, Zone.LINEA_DEFENSA)
        pagable, _ = g.estado_pago_oro(P0, 2, "Aliados", accion_oro="activar")
        self.assertFalse(pagable)
        with self.assertRaises(CosteNoPagable):
            _preparar_plan_oro(
                g, P0, g._coste_desde_alternativo({"oro": 2}),
                permitir_eleccion=True, filtro_oro="Aliados",
                accion_oro="activar",
            )
        self.assertEqual(hib.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Familia F: permiso_activar_fuera sobre rival con coste fuente_propia
    # ------------------------------------------------------------------
    def test_f_inti_no_ofrece_totem_rival_con_coste_fuente_propia(self):
        g = partida_onyria(415516)
        _llenar_castillo(g, P0, 8)
        _llenar_castillo(g, P1, 8)
        inti = colocar_onyria(g, P0, INTI, Zone.LINEA_DEFENSA)
        cueva_rival = colocar_onyria(g, P1, CUEVA_DE_MONTESINOS, Zone.LINEA_APOYO)
        paris_rival = colocar_onyria(g, P1, PARIS, Zone.LINEA_APOYO)
        acts_inti = activaciones_onyria(g, inti, P0)
        self.assertEqual(len(acts_inti), 1)
        g.aplicar(acts_inti[0])
        self.assertEqual(activaciones_onyria(g, cueva_rival, P0), [])
        clave_cueva = g._activadas_de(cueva_rival)[0]["clave"]
        self.assertFalse(
            g.puede_activar_habilidad(cueva_rival, clave_cueva, jugador=P0)[0])
        acts_paris = activaciones_onyria(g, paris_rival, P0)
        self.assertGreaterEqual(len(acts_paris), 1)

    # ------------------------------------------------------------------
    # Familia G: limites_entradas_no_oro excluye Oros y Talismanes
    # ------------------------------------------------------------------
    def test_g_limite_entradas_no_oro_no_bloquea_talisman_ni_oro(self):
        g = partida_onyria(405152)
        _llenar_castillo(g, P0, 8)
        _llenar_castillo(g, P1, 8)
        g.state.limites_entradas_no_oro.append({
            "n": 2, "base": 2, "turno_base": g.state.turno,
            "hasta_turno": g.state.turno + 2,
        })
        g.state.entradas_no_oro_por_turno[g.state.turno] = 4
        aliado = relleno_onyria(g, P0, Zone.MANO, 1)[0]
        oro = colocar_onyria(g, P0, ORO_INERTE, Zone.MANO)
        sheut = colocar_onyria(g, P0, SHEUT, Zone.MANO)
        niebla = colocar_onyria(g, P0, FORMA_DE_NIEBLA, Zone.MANO)
        blanco = colocar_onyria(g, P1, DR_FRANKENSTEIN, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_entrar_en_juego(aliado, P0, via="jugar")[0])
        self.assertTrue(g.puede_entrar_en_juego(oro, P0, via="poner")[0])
        self.assertTrue(g.puede_entrar_en_juego(sheut, P0, via="jugar")[0])
        self.assertTrue(g.puede_entrar_en_juego(niebla, P0, via="jugar")[0])
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(niebla.uid))
        responder_onyria(g, elegir=(blanco.uid,))
        self.assertIs(niebla.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Familia H1 + H2: recargo afectar en talisman con coste alternativo
    # ------------------------------------------------------------------
    def test_h_talisman_con_coste_alternativo_verifica_recargo_afectar(self):
        g = partida_onyria(434001)
        _llenar_castillo(g, P0, 8)
        _llenar_castillo(g, P1, 8)
        allan = colocar_onyria(g, P1, ALLAN_QUATERMAIN, Zone.LINEA_DEFENSA)
        niebla = colocar_onyria(g, P0, FORMA_DE_NIEBLA, Zone.MANO)
        fodder = colocar_onyria(g, P0, PARIS, Zone.LINEA_APOYO)
        # Con Allan (+1 recargo sin coste +1 recargo afectar = 2) y 0 Oros: no se ofrece
        self.assertFalse(g.puede_sin_coste_alternativo(P0, niebla)[0])
        alternas = [
            a for a in g.acciones_legales(P0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == niebla.uid and a.sin_coste
        ]
        self.assertEqual(alternas, [])
        # Con 2 Oros en Reserva: SI es pagable (destruye fodder + paga recargos)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        self.assertTrue(g.puede_sin_coste_alternativo(P0, niebla)[0])
        alternas_ok = [
            a for a in g.acciones_legales(P0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == niebla.uid and a.sin_coste
        ]
        self.assertTrue(len(alternas_ok) >= 1)
        act = next(a for a in alternas_ok if fodder.uid in (a.uids or ()))
        g.aplicar(act)
        responder_onyria(g, elegir=(allan.uid,))
        self.assertIs(niebla.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Familia I: compuesto botar 3 con exactamente sub.n=1 elegible y 2 en Castillo
    # ------------------------------------------------------------------
    def test_i_compuesto_botar_3_con_castillo_2_y_una_elegible_no_se_ofrece(self):
        g = partida_onyria(445115)
        _llenar_castillo(g, P1, 8)
        _llenar_castillo(g, P0, 2)      # faltan para botar 3
        armitage = colocar_onyria(g, P0, DR_ARMITAGE, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ORO_INERTE, Zone.MANO)
        clave = g._activadas_de(armitage)[0]["clave"]
        self.assertFalse(g.puede_activar_habilidad(armitage, clave, jugador=P0)[0])
        self.assertEqual(activaciones_onyria(g, armitage, P0), [])


if __name__ == "__main__":
    unittest.main()
