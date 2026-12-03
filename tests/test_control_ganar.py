"""F4 D.CONTROL: verbo `ganar_control` y #224 Abu Simbel.

Un test por cláusula de la entrega:

* cambiar el controlador conserva dueño y zona equivalente;
* un Aliado en la Línea de Ataque pasa a Defensa y sale del combate;
* las Armas del portador siguen al nuevo controlador;
* el cambio de control reinicia los usos «una vez por turno» (copia nueva);
* Abu Simbel devuelve cada carta a su dueño al entrar;
* Abu Simbel impide ganar el control de cartas ajenas;
* Abu Simbel impide que sus Aliados pierdan su habilidad (y no protege a los
  del rival).

Interpretación de IA (ECL-010 E.CONTROL), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, definicion_libre,
    partida, relleno,
)

from myl.engine import efectos as E  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.actions import ActionType  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
ABU_SIMBEL = 224
ORO = 146            # Cuerno de Tit?n: Oro sin entrada en el cat?logo
ALIADO = 77          # Aliado de relleno
ARMA = 108           # Lanza del Juramento (Arma real)


def montar(seed=730):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    return g


class GanarControl(PlantillaCartas):
    def test_cambia_controlador_conserva_dueno_y_zona(self):
        g = montar(731)
        a = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(E.ganar_control(g, P0, carta=a.uid), [a.uid])
        self.assertEqual(a.controller, P0)
        self.assertEqual(a.owner, P1)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIn("control_cambiado",
                      [e.tipo for e in g.state.log.events])

    def test_desde_la_linea_de_ataque_pasa_a_defensa_y_sale_del_combate(self):
        g = montar(732)
        a = colocar(g, P1, ALIADO, Zone.LINEA_ATAQUE)
        g.atacantes.append(a.uid)
        self.assertEqual(E.ganar_control(g, P0, carta=a.uid), [a.uid])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn(a.uid, g.atacantes)
        self.assertEqual(a.controller, P0)

    def test_las_armas_siguen_al_portador(self):
        g = montar(733)
        a = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar(g, P1, ARMA, Zone.LINEA_DEFENSA)
        a.armas.append(arma.uid)
        self.assertEqual(E.ganar_control(g, P0, carta=a.uid), [a.uid])
        self.assertEqual(arma.controller, P0)
        self.assertEqual(arma.owner, P1)
        self.assertIs(arma.zona, Zone.LINEA_DEFENSA)

    def test_reinicia_los_usos_por_turno(self):
        g = montar(734)
        a = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        a.habilidades_usadas["activada:x"] = (g.state.turno, a.zona.value)
        E.ganar_control(g, P0, carta=a.uid)
        self.assertEqual(a.habilidades_usadas, {})

    def test_no_hay_cambio_si_ya_lo_controla_el_mismo_jugador(self):
        g = montar(735)
        a = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(E.ganar_control(g, P0, carta=a.uid), [])
        self.assertEqual(a.controller, P0)


class Hervidero209(PlantillaCartas):
    def test_c209_entrada_del_catalogo(self):
        e = self.assert_entrada(209, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["clave"], "etb:hervidero_intercambia_oro")
        self.assertEqual(etb["condiciones"][0]["tipo"], "fuente_entro_desde")
        self.assertEqual(etb["pasos"][0]["v"], "intercambiar_control")

    def test_c209_intercambia_su_control_con_un_oro_oponente(self):
        g = montar(741)
        rival_oro = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        propio = colocar(g, P0, 209, Zone.MANO)
        g._poner_oro(P0, propio.uid)
        responder(g, elegir=[rival_oro.uid])
        self.assertEqual(propio.controller, P1)
        self.assertEqual(rival_oro.controller, P0)
        self.assertEqual(propio.owner, P0)
        self.assertEqual(rival_oro.owner, P1)
        self.assertIs(propio.zona, Zone.RESERVA_ORO)
        self.assertIs(rival_oro.zona, Zone.RESERVA_ORO)
        self.assertIn("intercambio_control",
                      [e.tipo for e in g.state.log.events])

    def test_c209_no_se_dispara_si_no_entro_desde_la_mano(self):
        g = montar(742)
        propio = colocar(g, P0, 209, Zone.RESERVA_ORO)
        propio.origen_entrada = Zone.CEMENTERIO
        g._registrar_y_disparar_etb(propio)
        self.assertFalse(g.elecciones)

    def test_intercambio_directo_entre_dos_oros(self):
        g = montar(743)
        a = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        b = colocar(g, P1, 209, Zone.ORO_PAGADO)
        self.assertEqual(
            E.intercambiar_control(g, P0, carta=b.uid, otra=a.uid),
            [b.uid, a.uid])
        self.assertEqual(a.controller, P1)
        self.assertEqual(b.controller, P0)
        self.assertIs(a.zona, Zone.RESERVA_ORO)
        self.assertIs(b.zona, Zone.ORO_PAGADO)

    def test_intercambio_atomico_si_una_mitad_esta_prohibida(self):
        g = montar(744)
        colocar(g, P1, ABU_SIMBEL, Zone.RESERVA_ORO)   # prohíbe ganar ajenas
        a = colocar(g, P0, 209, Zone.RESERVA_ORO)
        b = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        self.assertEqual(E.intercambiar_control(g, P0, carta=b.uid, otra=a.uid), [])
        self.assertEqual(a.controller, P0)
        self.assertEqual(b.controller, P1)
        self.assertIn("control_denegado",
                      [e.tipo for e in g.state.log.events])

    def test_intercambio_sin_efecto_si_controlan_el_mismo_jugador(self):
        g = montar(745)
        a = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        b = colocar(g, P0, 209, Zone.RESERVA_ORO)
        self.assertEqual(E.intercambiar_control(g, P0, carta=b.uid, otra=a.uid), [])


class Corromper137(PlantillaCartas):
    def _jugar(self, g, propio, rival, seed=750):
        t = colocar(g, P0, 137, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        responder(g, elegir=[propio.uid, rival.uid])
        return t

    def test_c137_entrada_del_catalogo(self):
        e = self.assert_entrada(137, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([r["clave"] for r in res["objetivos_declaracion"]],
                         ["propio", "rival"])
        cond = res["programa"][0]["condicion"]
        self.assertEqual(cond["t"], "fuerza_comparada")
        self.assertEqual(res["programa"][0]["entonces"][-1]["v"],
                         "ganar_control")

    def test_c137_gana_control_si_tiene_mas_fuerza(self):
        g = montar(751)
        propio = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # fuerza 5
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)    # fuerza 2
        self._jugar(g, propio, rival)
        self.assertEqual(rival.controller, P0)
        self.assertEqual(rival.owner, P1)
        self.assertTrue(C.silenciada(g, rival))
        self.assertTrue(C.keywords_con_auras(g, rival) & KW_FURIA)
        self.assertEqual(g.fuerza_efectiva(propio), 5)
        self.assertTrue(g.state.devoluciones_control)

    def test_c137_el_control_vuelve_en_el_paso_c(self):
        g = montar(752)
        propio = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        self._jugar(g, propio, rival)
        self.assertEqual(rival.controller, P0)
        g._concluir_efectos_de_turno()
        self.assertEqual(rival.controller, P1)
        self.assertEqual(g.state.devoluciones_control, [])
        self.assertTrue(C.keywords_con_auras(g, rival) & KW_FURIA,
                        "Furia dura mientras la carta esté en juego")

    def test_c137_si_no_tiene_mas_fuerza_gana_fuerza_igual(self):
        g = montar(753)
        propio = colocar(g, P0, 77, Zone.LINEA_DEFENSA)   # fuerza 2
        rival = colocar(g, P1, 33, Zone.LINEA_DEFENSA)    # fuerza 5
        self._jugar(g, propio, rival)
        self.assertEqual(rival.controller, P1)
        self.assertEqual(g.fuerza_efectiva(propio), 2 + 5)
        self.assertFalse(g.state.devoluciones_control)

    def test_c137_empate_va_por_la_rama_si_no(self):
        g = montar(754)
        propio = colocar(g, P0, 267, Zone.LINEA_DEFENSA)  # fuerza 2
        rival = colocar(g, P1, 267, Zone.LINEA_DEFENSA)   # fuerza 2
        self._jugar(g, propio, rival)
        self.assertEqual(rival.controller, P1)
        self.assertEqual(g.fuerza_efectiva(propio), 4)

    def test_c137_sin_aliado_oponente_no_se_ofrece(self):
        g = montar(755)
        colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        t = colocar(g, P0, 137, Zone.MANO)
        g.state.oro_de_prueba(P0)
        self.assertFalse([
            a for a in g.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA and a.uid == t.uid])


class Hacha187(PlantillaCartas):
    def test_c187_entrada_del_catalogo(self):
        e = self.assert_entrada(187, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 2}])
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["perder_habilidad", "cambiar_control"])

    def test_c187_el_portador_gana_2_de_fuerza(self):
        g = montar(800)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        hacha = colocar(g, P0, 187, Zone.LINEA_DEFENSA)
        portador.armas.append(hacha.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 2 + 2)

    def test_c187_no_puede_perder_su_habilidad(self):
        g = montar(801)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        hacha = colocar(g, P0, 187, Zone.LINEA_DEFENSA)
        portador.armas.append(hacha.uid)
        self.assertEqual(E.perder_habilidad(g, P1, carta=hacha.uid), [])
        self.assertFalse(C.silenciada(g, hacha))

    def test_c187_sus_aliados_no_cambian_de_controlador(self):
        g = montar(802)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        hacha = colocar(g, P0, 187, Zone.LINEA_DEFENSA)
        portador.armas.append(hacha.uid)
        self.assertEqual(E.ganar_control(g, P1, carta=portador.uid), [])
        self.assertEqual(portador.controller, P0)

    def test_c187_activa_baraja_un_aliado_de_coste_2_y_roba(self):
        g = montar(803)
        portador = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        hacha = colocar(g, P0, 187, Zone.LINEA_DEFENSA)
        portador.armas.append(hacha.uid)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)   # coste 1
        mano_antes = len(g.state.jugadores[P0].mano)
        acc = [a for a in activaciones(g, hacha) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[rival.uid])
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)


class Paladin298(PlantillaCartas):
    def test_c298_entrada_del_catalogo(self):
        e = self.assert_entrada(298, completo_carta=True)
        self.assertEqual(e["activadas"][0]["coste"]["solo_en_juego"], True)
        self.assertEqual(len(e["restricciones"]), 2)

    def test_c298_sus_aliados_no_cambian_si_controla_armas(self):
        g = montar(810)
        paladin = colocar(g, P0, 298, Zone.LINEA_DEFENSA)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, 108, Zone.LINEA_DEFENSA)
        aliado.armas.append(arma.uid)
        self.assertEqual(E.ganar_control(g, P1, carta=aliado.uid), [])
        self.assertEqual(aliado.controller, P0)

    def test_c298_activa_baraja_un_arma_y_busca_un_aliado(self):
        g = montar(811)
        paladin = colocar(g, P0, 298, Zone.LINEA_DEFENSA)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, 108, Zone.LINEA_DEFENSA)
        aliado.armas.append(arma.uid)
        buscado = colocar(g, P0, 158, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].mano)
        acc = [a for a in activaciones(g, paladin) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[buscado.uid])
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertIn(buscado.uid,
                      [c.uid for c in g.state.jugadores[P0].mano])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)


class Bestia117(PlantillaCartas):
    def test_c117_entrada_del_catalogo(self):
        e = self.assert_entrada(117, completo_carta=True)
        self.assertEqual(e["activadas"][0]["zona"], "mano")
        self.assertEqual(e["restricciones"][0]["zona"], "cementerio")
        self.assertEqual(e["restricciones"][0]["fuentes_bloqueadas"],
                         "talisman_oponente")

    def test_c117_descarta_para_dar_furia_a_un_aliado_de_coste_1(self):
        g = montar(820)
        bestia = colocar(g, P0, 117, Zone.MANO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, bestia) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[aliado.uid])
        self.assertIs(bestia.zona, Zone.CEMENTERIO)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)

    def test_c117_no_da_furia_a_un_aliado_de_coste_0(self):
        # Regresión (auditoría 4b7af04): el filtro era «coste 1 o menos» y
        # permitía Aliados de coste 0; el texto dice «un Aliado de coste 1».
        g = montar(823)
        bestia = colocar(g, P0, 117, Zone.MANO)
        d0 = definicion_libre(g, CardType.ALIADO, coste=0)
        aliado0 = colocar(g, P0, d0.numero, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [a for a in activaciones(g, bestia) if a.objetivo in (0, None)],
            [])
        # Con un Aliado de coste 1 sí se ofrece, y el de coste 0 no es candidato.
        d1 = definicion_libre(g, CardType.ALIADO, coste=1)
        aliado1 = colocar(g, P0, d1.numero, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, bestia) if a.objetivo in (0, None)]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        if g.elecciones:
            e = g.elecciones[0]
            self.assertIn(aliado1.uid, e.candidatos)
            self.assertNotIn(aliado0.uid, e.candidatos)
            g.aplicar(Action.elegir_cartas((aliado1.uid,)))
        responder(g)
        self.assertTrue(C.keywords_con_auras(g, aliado1) & KW_FURIA)
        self.assertFalse(C.keywords_con_auras(g, aliado0) & KW_FURIA)

    def test_c117_en_cementerio_protege_solo_de_talismanes_oponentes(self):
        g = montar(821)
        colocar(g, P0, 117, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        talisman = colocar(g, P1, 241, Zone.MANO)
        self.assertEqual(E.perder_habilidad(
            g, P1, carta=aliado.uid, fuente=talisman), [])
        self.assertFalse(C.silenciada(g, aliado))

    def test_c117_un_efecto_que_no_es_talisman_si_lo_silencia(self):
        g = montar(822)
        colocar(g, P0, 117, Zone.CEMENTERIO)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        fuente = colocar(g, P1, 33, Zone.LINEA_DEFENSA)
        self.assertEqual(E.perder_habilidad(
            g, P1, carta=aliado.uid, fuente=fuente), [aliado.uid])
        self.assertTrue(C.silenciada(g, aliado))


class PecadoOriginal273(PlantillaCartas):
    def test_c273_entrada_del_catalogo(self):
        e = self.assert_entrada(273, completo_carta=True)
        self.assertIn("resolucion_talisman", e)
        trig = e["programa"][0]
        self.assertEqual(trig["desde_zonas"], ["cementerio"])
        self.assertEqual(trig["veces_por_turno"], 3)

    def test_c273_talisman_baraja_y_busca_dos(self):
        g = montar(830)
        t = colocar(g, P0, 273, Zone.MANO)
        en_juego_rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 8)
        buscados = list(g.state.jugadores[P0].castillo)[:2]
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion="1",
                  elegir=[en_juego_rival.uid, *[c.uid for c in buscados]])
        self.assertIs(en_juego_rival.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)
        self.assertTrue(all(c.uid in [x.uid for x in g.state.jugadores[P0].mano]
                            for c in buscados))

    def test_c273_desde_cementerio_destierra_el_tope_al_entrar_un_aliado(self):
        g = montar(831)
        colocar(g, P0, 273, Zone.CEMENTERIO)
        relleno(g, P1, Zone.CASTILLO, 8)
        tope = list(g.state.jugadores[P1].castillo)[0]
        aliado = colocar(g, P1, 77, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(aliado.uid))
        responder(g)
        self.assertIs(tope.zona, Zone.DESTIERRO)

    def _entra_aliado_rival(self, g, seed):
        g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        a = colocar(g, P1, 77, Zone.MANO)
        g.aplicar(Action.jugar(a.uid))
        responder(g)

    def test_c273_no_dispara_con_un_aliado_propio(self):
        g = montar(832)
        colocar(g, P0, 273, Zone.CEMENTERIO)
        relleno(g, P0, Zone.CASTILLO, 8)
        tope = list(g.state.jugadores[P0].castillo)[0]
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        a = colocar(g, P0, 77, Zone.MANO)
        g.aplicar(Action.jugar(a.uid))
        responder(g)
        self.assertIs(tope.zona, Zone.CASTILLO)

    def test_c273_como_mucho_tres_veces_por_turno(self):
        g = montar(833)
        colocar(g, P0, 273, Zone.CEMENTERIO)
        relleno(g, P1, Zone.CASTILLO, 8)
        for _ in range(5):
            self._entra_aliado_rival(g, 0)
        desterradas = [c for c in g.state.jugadores[P1].destierro]
        self.assertEqual(len(desterradas), 3)


class ArmaSola(PlantillaCartas):
    def test_gana_control_de_un_arma_con_portador_valido(self):
        g = montar(790)
        portador_rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P1, 108, Zone.LINEA_APOYO)
        portador_rival.armas.append(arma.uid)
        portador_propio = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.ganar_control(g, P0, carta=arma.uid,
                            portador=portador_propio.uid),
            [arma.uid])
        self.assertEqual(arma.controller, P0)
        # MD-PA E08: un Arma permanece en la Linea de Apoyo; no viaja a la
        # zona del portador (Defensa).
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador_propio.armas)
        self.assertNotIn(arma.uid, portador_rival.armas)

    def test_sin_portador_el_arma_sola_no_cambia_de_control(self):
        g = montar(791)
        portador_rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P1, 108, Zone.LINEA_DEFENSA)
        portador_rival.armas.append(arma.uid)
        self.assertEqual(E.ganar_control(g, P0, carta=arma.uid), [])
        self.assertEqual(arma.controller, P1)
        self.assertIn(arma.uid, portador_rival.armas)
        self.assertIn("control_sin_portador",
                      [e.tipo for e in g.state.log.events])


class Belcebu010(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        bel = colocar(g, P0, 10, Zone.LINEA_DEFENSA)
        relleno(g, P0, Zone.CASTILLO, 5)
        relleno(g, P1, Zone.CASTILLO, 5)
        presa = colocar(g, P1, 77, Zone.LINEA_DEFENSA)   # coste 1
        return g, bel, presa

    def test_c010_entrada_del_catalogo(self):
        e = self.assert_entrada(10, completo_carta=True)
        self.assertEqual(e["activadas"][0]["coste"]["accion"],
                         "desterrar_castillo")
        self.assertEqual(e["modificadores_coste"][0]["aplica"], "en_juego")

    def test_c010_sus_aliados_cuestan_un_oro_mas_en_juego(self):
        g = montar(780)
        colocar(g, P0, 10, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(propio), 2)
        self.assertEqual(g.coste_en_juego(rival), 1)

    def test_c010_activa_desterra_el_fondo_y_gana_el_control(self):
        g, bel, presa = self._montar(781)
        fondo = list(g.state.jugadores[P1].castillo)[-3:]
        acc = Action.habilidad(bel.uid, seleccion=tuple(c.uid for c in fondo))
        g.aplicar(acc)
        responder(g, elegir=[presa.uid])
        self.assertTrue(all(c.zona is Zone.DESTIERRO for c in fondo))
        self.assertEqual(presa.controller, P0)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        responder(g)
        self.assertIs(presa.zona, Zone.CASTILLO)
        self.assertEqual(presa.owner, P1)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)

    def test_c010_sin_seleccion_de_castillo_no_paga(self):
        g, bel, presa = self._montar(782)
        fondo = list(g.state.jugadores[P1].castillo)[-3:]
        with self.assertRaises(Exception):
            g.aplicar(Action.habilidad(bel.uid))
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in fondo))
        self.assertEqual(presa.controller, P1)


class Gabriel002(PlantillaCartas):
    def test_c002_entrada_del_catalogo(self):
        e = self.assert_entrada(2, completo_carta=True)
        claves = [a["clave"] for a in e["activadas"]]
        self.assertEqual(claves, [
            "activada:gabriel_gana_control",
            "activada:gabriel_barajar_o_robar",
            "activada:gabriel_anular",
        ])
        self.assertEqual(e["activadas"][2]["grupo_limite"],
                         "gabriel_segunda")

    def test_c002_gana_control_y_lo_baraja_al_comienzo_del_proximo_turno(self):
        g = montar(770)
        gab = colocar(g, P0, 2, Zone.LINEA_DEFENSA)
        presa = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, gab) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[presa.uid])
        self.assertEqual(presa.controller, P0)
        g.state.turno = 2
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_TURNO
        g.auto_avanzar()
        self.assertIsNone(presa.controller)
        self.assertEqual(presa.owner, P1)
        self.assertIs(presa.zona, Zone.CASTILLO)


    def test_c002_segunda_activada_baraja_una_carta(self):
        g = montar(772)
        gab = colocar(g, P0, 2, Zone.LINEA_DEFENSA)
        presa = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, gab) if a.objetivo == 1]
        g.aplicar(acc[0])
        responder(g, elegir=[presa.uid])
        self.assertIs(presa.zona, Zone.CASTILLO)
        self.assertIn("grupo:gabriel_segunda", gab.habilidades_usadas)

    def test_c002_segunda_activada_roba_hasta_dos(self):
        g = montar(773)
        gab = colocar(g, P0, 2, Zone.LINEA_DEFENSA)
        mano_antes = len(g.state.jugadores[P0].mano)
        acc = [a for a in activaciones(g, gab) if a.objetivo == 2]
        g.aplicar(acc[0])
        responder(g, opcion="2")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        self.assertIn("grupo:gabriel_segunda", gab.habilidades_usadas)

    def test_c002_segunda_activada_anula_una_carta_pagando_un_oro(self):
        g = montar(775)
        gab = colocar(g, P0, 2, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)                 # 1 Oro para Anular
        t = colocar(g, P1, 97, Zone.MANO)         # Talismán de coste 2
        g.state.oro_de_prueba(P1)
        g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        mano_p1 = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(t.uid))
        acc = [a for a in g.acciones_legales()
               if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == gab.uid]
        self.assertTrue(acc, [a.tipo.name for a in g.acciones_legales()])
        g.aplicar(acc[0])
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_p1 - 1)
        self.assertIn("grupo:gabriel_segunda", gab.habilidades_usadas)

    def test_c002_el_limite_se_comparte_entre_modos(self):
        g = montar(774)
        gab = colocar(g, P0, 2, Zone.LINEA_DEFENSA)
        presa = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, gab) if a.objetivo == 1]
        g.aplicar(acc[0])
        responder(g, elegir=[presa.uid])
        self.assertFalse(g.puede_activar_habilidad(
            gab, "activada:gabriel_barajar_o_robar")[0])

    def test_c002_el_diferido_no_alcanza_una_copia_que_salio(self):
        g = montar(771)
        gab = colocar(g, P0, 2, Zone.LINEA_DEFENSA)
        presa = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, gab) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[presa.uid])
        g.state.mover(presa, Zone.CEMENTERIO, razon="test_copia_nueva")
        g.state.turno = 2
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_TURNO
        g.auto_avanzar()
        self.assertIs(presa.zona, Zone.CEMENTERIO)
        self.assertIn("retardado_vencido",
                      [e.tipo for e in g.state.log.events])


class Leviathan011(PlantillaCartas):
    def test_c011_entrada_del_catalogo(self):
        e = self.assert_entrada(11, completo_carta=True)
        self.assertEqual(
            [r["prohibe"] for r in e["restricciones"]],
            ["ser_barajado", "recibir_dano_combate"])
        self.assertEqual(e["activadas"][0]["clave"],
                         "activada:leviathan_roba_oro")

    def test_c011_no_puede_ser_barajado(self):
        g = montar(760)
        lev = colocar(g, P0, 11, Zone.LINEA_DEFENSA)
        self.assertEqual(E.barajar(g, P1, carta=lev.uid), [])
        self.assertIs(lev.zona, Zone.LINEA_DEFENSA)

    def test_c011_no_recibe_dano_de_combate_pero_si_directo(self):
        g = montar(761)
        colocar(g, P0, 11, Zone.LINEA_DEFENSA)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P0, 5, via="directo"), 5)

    def test_c011_activa_roba_un_oro_y_lo_baraja_en_la_fase_final(self):
        g = montar(762)
        lev = colocar(g, P0, 11, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        rival = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        acc = [a for a in activaciones(g, lev) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g, elegir=[rival.uid])
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertEqual(rival.controller, P0)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        responder(g)
        self.assertIsNone(rival.controller)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual(rival.owner, P1)


class AbuSimbel224(PlantillaCartas):
    def test_c224_entrada_del_catalogo(self):
        e = self.assert_entrada(ABU_SIMBEL, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["v"], "ganar_control")
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["perder_habilidad", "ganar_control"])

    def test_c224_etb_devuelve_cada_carta_a_su_dueno(self):
        g = montar(736)
        a = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        E.ganar_control(g, P0, carta=a.uid)
        self.assertEqual(a.controller, P0)
        oro = colocar(g, P0, ABU_SIMBEL, Zone.MANO)
        g._poner_oro(P0, oro.uid)
        self.assertEqual(a.controller, P1, "el ETB debe devolverlo a su dueño")
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_c224_impide_ganar_el_control_de_cartas_ajenas(self):
        g = montar(737)
        colocar(g, P0, ABU_SIMBEL, Zone.RESERVA_ORO)
        a = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(E.ganar_control(g, P0, carta=a.uid), [])
        self.assertEqual(a.controller, P1)
        self.assertIn("control_denegado",
                      [e.tipo for e in g.state.log.events])

    def test_c224_permite_recuperar_el_control_de_una_carta_propia(self):
        g = montar(738)
        colocar(g, P0, ABU_SIMBEL, Zone.RESERVA_ORO)
        a = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        a.controller = P1          # simulamos que se la robaron antes
        self.assertEqual(E.ganar_control(g, P0, carta=a.uid), [a.uid])
        self.assertEqual(a.controller, P0)

    def test_c224_sus_aliados_no_pueden_perder_la_habilidad(self):
        g = montar(739)
        colocar(g, P0, ABU_SIMBEL, Zone.RESERVA_ORO)
        a = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(E.perder_habilidad(g, P1, carta=a.uid), [])
        self.assertFalse(C.silenciada(g, a))
        self.assertIn("perder_habilidad_denegada",
                      [e.tipo for e in g.state.log.events])

    def test_c224_no_protege_a_los_aliados_del_rival(self):
        g = montar(740)
        colocar(g, P0, ABU_SIMBEL, Zone.RESERVA_ORO)
        a = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(E.perder_habilidad(g, P0, carta=a.uid), [a.uid])
        self.assertTrue(C.silenciada(g, a))


if __name__ == "__main__":
    unittest.main()
