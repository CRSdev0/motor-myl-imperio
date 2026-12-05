"""Lote 06 de Onyria (F1): cartas base y simples.

* 3136 / 3235 Ismael
* 3139 / 3238 Arthur Gordon Pym
* 3148 / 3247 Cae la Casa Usher
* 3261 Cerbero
* 3289 Hacha Solar
* 3024 Allan Quatermain
* 3042 Dinosaurio Megalosaurus
* 3072 Gatling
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
from myl.engine.cards import modificador_dano_combate  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE,
)
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3020          # Jabberwocky, Aliado Dragón 2/3
BESTIA = 3082          # Dinosaurio Allosaurus, Aliado Bestia
ORO = 3296             # Salmón del Saber (Oro)
DINOSAURIO = 3082      # Dinosaurio Allosaurus


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


class LoteOnyria06(unittest.TestCase):
    # ------------------------------------------------------------ 3136 / 3235
    def _ismael_fuerza_bloqueo(self, numero):
        g = partida_onyria(1)
        ismael = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        ismael.turno_entrada_juego = 0
        bloqueador = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g, tp=TP.DECLARAR_ATAQUE)
        g.aplicar(Action.atacar([ismael.uid]))
        responder_onyria(g, elegir=[bloqueador.uid])
        self.assertEqual(g.bloqueos.get(bloqueador.uid), ismael.uid)
        self.assertEqual(g.fuerza_efectiva(bloqueador), 2)
        self.assertTrue(C.silenciada(g, bloqueador))

    def _ismael_declina(self, numero):
        g = partida_onyria(1)
        ismael = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        ismael.turno_entrada_juego = 0
        bloqueador = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g, tp=TP.DECLARAR_ATAQUE)
        g.aplicar(Action.atacar([ismael.uid]))
        responder_onyria(g, aceptar=False)
        self.assertEqual(g.bloqueos, {})

    def test_c3136_elige_bloqueador_y_lo_debilitа(self):
        self._ismael_fuerza_bloqueo(3136)

    def test_c3136_puede_declinar_el_bloqueo(self):
        self._ismael_declina(3136)

    def test_c3235_elige_bloqueador_y_lo_debilita(self):
        self._ismael_fuerza_bloqueo(3235)

    def test_c3235_puede_declinar_el_bloqueo(self):
        self._ismael_declina(3235)

    # ------------------------------------------------------------ 3139 / 3238
    def _montar_pym(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["momentos_jugar"], ["bloqueo"])
        g = partida_onyria(1)
        pym = colocar_onyria(g, P0, numero, Zone.MANO)
        atacante = colocar_onyria(g, P1, 3128, Zone.LINEA_ATAQUE)
        bloqueador = colocar_onyria(g, P0, 3023, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3128))
        neutralizar_onyria(g, def_de_onyria(3023))
        _activo(g, P0, tp=TP.DECLARAR_BLOQUEO)
        jugar_onyria(g, pym)
        self.assertIs(pym.zona, Zone.LINEA_DEFENSA)
        return g, pym, atacante, bloqueador

    def _probar_pym_bloqueo(self, numero):
        g, pym, atacante, bloqueador = self._montar_pym(numero)
        g.bloqueos = {bloqueador.uid: atacante.uid}
        g.disparar_evento_lote("bloqueo", [pym])
        self.assertEqual(modificador_dano_combate(atacante), "anula")
        self.assertEqual(g.dano_de_combate(atacante, 3, bloqueado=True), 0)

    def _probar_pym_limite(self, numero):
        g, _pym, _atacante, _bloqueador = self._montar_pym(numero)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.LINEA_ATAQUE)
        movidas = E.agrupar(g, P0, n=6, tipo="aliado")
        self.assertEqual(len(movidas), 5)
        self.assertEqual(E.agrupar(g, P0, n=1, tipo="aliado"), [])

    def test_c3139_bloquea_anula_dano(self):
        self._probar_pym_bloqueo(3139)

    def test_c3139_limita_agrupar_cinco(self):
        self._probar_pym_limite(3139)

    def test_c3238_bloquea_anula_dano(self):
        self._probar_pym_bloqueo(3238)

    def test_c3238_limita_agrupar_cinco(self):
        self._probar_pym_limite(3238)

    # ------------------------------------------------------------ 3148 / 3247
    def _cae_baraja_y_roba(self, numero):
        g = partida_onyria(1)
        cae = colocar_onyria(g, P0, numero, Zone.MANO)
        cementerio = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                      for _ in range(3)]
        for c in cementerio:
            neutralizar_onyria(g, def_de_onyria(ALIADO))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _oro(g, P0, 1)
        _activo(g)
        g.aplicar(Action.jugar(cae.uid))
        responder_onyria(g, opcion="barajar_robar",
                         elegir=[c.uid for c in cementerio])
        self.assertIs(cae.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def _cae_sin_dano(self, numero):
        g = partida_onyria(1)
        cae = colocar_onyria(g, P0, numero, Zone.MANO)
        aliados = [colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
                   for _ in range(3)]
        for a in aliados:
            neutralizar_onyria(g, def_de_onyria(ALIADO))
        _oro(g, P0, 1)
        _activo(g)
        g.aplicar(Action.jugar(cae.uid))
        responder_onyria(g, opcion="no_dano",
                         elegir=[a.uid for a in aliados])
        for a in aliados:
            self.assertTrue(any(
                ef.clave == "dano_combate" and ef.datos.get("modo") == "anula"
                for ef in a.efectos_temporales))

    def test_c3148_baraja_tres_del_cementerio_y_roba_dos(self):
        self._cae_baraja_y_roba(3148)

    def test_c3148_tres_aliados_no_hacen_dano(self):
        self._cae_sin_dano(3148)

    def test_c3247_baraja_tres_del_cementerio_y_roba_dos(self):
        self._cae_baraja_y_roba(3247)

    def test_c3247_tres_aliados_no_hacen_dano(self):
        self._cae_sin_dano(3247)

    # ------------------------------------------------------------ 3261
    def test_c3261_busca_bestia_y_da_2_de_fuerza(self):
        g = partida_onyria(1)
        cerbero = colocar_onyria(g, P0, 3261, Zone.LINEA_DEFENSA)
        bestia = colocar_onyria(g, P0, BESTIA, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(BESTIA))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        objetivo = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        base = g.fuerza_efectiva(objetivo)
        _activo(g)
        activar_onyria(g, cerbero, 0, bestia.uid, objetivo.uid)
        self.assertIs(bestia.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(objetivo), base + 2)

    def test_c3261_busca_bestia_y_quita_2_de_fuerza(self):
        g = partida_onyria(1)
        cerbero = colocar_onyria(g, P0, 3261, Zone.LINEA_DEFENSA)
        bestia = colocar_onyria(g, P0, BESTIA, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(BESTIA))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        base = g.fuerza_efectiva(objetivo)
        _activo(g)
        activar_onyria(g, cerbero, 1, bestia.uid, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), base - 2)

    def test_c3261_desterrarlo_del_cementerio_silencia(self):
        g = partida_onyria(1)
        cerbero = colocar_onyria(g, P0, 3261, Zone.CEMENTERIO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        accion = activaciones_onyria(g, cerbero, P0)[0]
        g.aplicar(accion)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(cerbero.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c3261_primera_habilidad_una_vez_por_turno(self):
        g = partida_onyria(1)
        cerbero = colocar_onyria(g, P0, 3261, Zone.LINEA_DEFENSA)
        bestia = colocar_onyria(g, P0, BESTIA, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(BESTIA))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        objetivo = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        activar_onyria(g, cerbero, 0, bestia.uid, objetivo.uid)
        self.assertEqual(activaciones_onyria(g, cerbero, P0), [])

    # ------------------------------------------------------------ 3289
    def test_c3289_portador_gana_3_e_indestructible(self):
        g = partida_onyria(1)
        hacha = colocar_onyria(g, P0, 3289, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        aliado.armas.append(hacha.uid)
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(aliado),
                         g2.fuerza_efectiva(base) + 3)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_INDESTRUCTIBLE)

    def test_c3289_vigilia_busca_oro_y_lo_paga(self):
        g = partida_onyria(1)
        hacha = colocar_onyria(g, P0, 3289, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P0, ORO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, hacha, 0, oro.uid)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c3289_una_vez_por_turno(self):
        g = partida_onyria(1)
        hacha = colocar_onyria(g, P0, 3289, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ORO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, hacha, 0)
        self.assertEqual(activaciones_onyria(g, hacha, P0), [])

    # ------------------------------------------------------------ 3024
    def test_c3024_destruye_carta_no_oro_sin_habilidad(self):
        g = partida_onyria(1)
        allan = colocar_onyria(g, P0, 3024, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        activar_onyria(g, allan, 0, objetivo.uid)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    def test_c3024_oponente_paga_para_afectarle(self):
        g = partida_onyria(1)
        allan = colocar_onyria(g, P0, 3024, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        self.assertEqual(g.recargo_por_afectar(P1, (allan.uid,)), 1)
        self.assertEqual(g.recargo_por_afectar(P1, (otro.uid,)), 0)

    def test_c3024_oponente_paga_para_jugar_sin_coste(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3024, Zone.LINEA_DEFENSA)
        carta = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(
            carta, P1, sin_pagar_coste=True), 1)
        self.assertEqual(g.coste_adicional_total(
            carta, P1, sin_pagar_coste=False), 0)

    def test_c3024_una_vez_por_turno(self):
        g = partida_onyria(1)
        allan = colocar_onyria(g, P0, 3024, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        activar_onyria(g, allan, 0, objetivo.uid)
        self.assertEqual(activaciones_onyria(g, allan, P0), [])

    # ------------------------------------------------------------ 3042
    def test_c3042_reduce_coste_con_cuatro_o_menos_en_mano(self):
        g = partida_onyria(1)
        mega = colocar_onyria(g, P0, 3042, Zone.MANO)
        self.assertEqual(g.coste_efectivo(mega), 1)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        self.assertEqual(g.coste_efectivo(mega), 2)

    def test_c3042_reduce_coste_si_controla_dinosaurio(self):
        g = partida_onyria(1)
        mega = colocar_onyria(g, P0, 3042, Zone.MANO)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        colocar_onyria(g, P0, DINOSAURIO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(mega), 1)

    def test_c3042_dispara_cuando_otra_carta_da_fuerza(self):
        e = entrada_de_onyria(3042)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3042, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        fuente = colocar_onyria(g, P0, 3128, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        neutralizar_onyria(g, def_de_onyria(3128))
        base = g.fuerza_efectiva(aliado)
        E.modificar_fuerza(g, P0, carta=aliado.uid, n=1, signo="gana",
                           duracion="turno", fuente=fuente)
        responder_onyria(g)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 3)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)

    def test_c3042_no_dispara_si_la_fuente_es_megalosaurus(self):
        g = partida_onyria(2)
        mega = colocar_onyria(g, P0, 3042, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        base = g.fuerza_efectiva(aliado)
        E.modificar_fuerza(g, P0, carta=aliado.uid, n=1, signo="gana",
                           duracion="turno", fuente=mega)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g.fuerza_efectiva(aliado), base + 1)
        self.assertFalse(C.keywords_con_auras(g, aliado) & KW_FURIA)

    # ------------------------------------------------------------ 3072
    def test_c3072_portador_gana_3_e_imbloqueable(self):
        g = partida_onyria(1)
        gatling = colocar_onyria(g, P0, 3072, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        aliado.armas.append(gatling.uid)
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(aliado),
                         g2.fuerza_efectiva(base) + 3)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_IMBLOQUEABLE)

    def test_c3072_silencia_una_carta_y_roba(self):
        g = partida_onyria(1)
        gatling = colocar_onyria(g, P0, 3072, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, gatling, 0, objetivo.uid)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3072_limite_de_atacantes_por_oros(self):
        e = entrada_de_onyria(3072)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3072, Zone.LINEA_DEFENSA)
        self.assertEqual(C.limite_atacantes(g, P0), 0)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        self.assertEqual(C.limite_atacantes(g, P0), 2)


if __name__ == "__main__":
    unittest.main()
