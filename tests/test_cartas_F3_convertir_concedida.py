"""F3 etapa 7B (conversion con habilidad concedida): #143 Puerta del Firmamento.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``). La clausula
de buscar Tótem / generar Oro ya estaba conectada y probada en
``test_cartas_A7.py``; aqui se prueba la segunda activada: «Una vez por turno,
puedes convertir un Tótem en un Aliado de Fuerza igual a su coste y con la
habilidad “Furia”, por el turno». Con ella #143 queda completa.

Criterios: ECL-008 D4/D5 (la Fuerza se fija al resolver y dura el turno; «por el
turno» termina en el paso c de la Fase Final, U2), CP-071/CP-072/CP-074/CP-075.

#151, #152, #288 y #289 NO se conectan: #151 necesita «No puede salir del
juego» como continua (solo existe el marcador de instancia), #152 la
reduccion del dano al Castillo (D.DANO) y pagar «Descarta ... para convertir»
(D.COSTEDECL), #288 una continua que actua desde el Cementerio (D.CONTCEM) y
#289 «Cuando se resuelva, convierte ...» (etapa 7C). Se prueban a nivel de
motor en ``test_convertir_concedida.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, eventos, partida,
    relleno,
)
from test_cartas_F3_silenciar import activar, pasar  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def totem_de_coste(g, jugador, coste):
    """Tótem real sin programa de catalogo y con ese coste, en la Linea de Apoyo."""
    usados = g.__dict__.setdefault("_defs_usadas_test", set())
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

    for d in DB.by_type(CardType.TOTEM):
        if (not _limpia(d) or d.id in usados
                or (d.coste_oro or 0) != coste or d.texto_flags):
            continue
        usados.add(d.id)
        return colocar(g, jugador, d.numero, Zone.LINEA_APOYO)
    raise AssertionError(f"no hay Totem de coste {coste}")


class PuertaDelFirmamento143(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        puerta = colocar(g, 0, 143, Zone.LINEA_APOYO)
        relleno(g, 0, Zone.CASTILLO, 6)
        relleno(g, 1, Zone.CASTILLO, 6)
        return g, puerta

    def _convertir(self, g, puerta, totem):
        """Activa la segunda activada y elige ``totem`` como objetivo."""
        acc = activar(g, puerta, 1)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertIn(totem.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((totem.uid,)))
        pasar(g)

    def test_c143_entrada_de_las_dos_activadas_y_la_habilidad_concedida(self):
        e = self.assert_entrada(143, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(e["concedidas"]["furia"]["keywords"], ["Furia"])

    def test_c143_convierte_un_totem_en_un_aliado_de_fuerza_igual_a_su_coste(self):
        g, puerta = self._montar(1440)
        tot = totem_de_coste(g, 1, 2)          # «un Totem»: tambien el oponente
        self._convertir(g, puerta, tot)
        self.assertIs(g.state.tipo_efectivo(tot), CardType.ALIADO)
        self.assertIs(tot.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(tot), 2)
        self.assertEqual(tot.controller, 1)
        self.assertIs(DB.get(tot.def_id).tipo, CardType.TOTEM)   # CardDef intacto
        self.assertEqual(eventos(g, "etb_efecto"), [])
        self.assertTrue(cp(g, "CP-071"))
        self.assertTrue(cp(g, "CP-072"))
        # F3 etapa 9 (trazabilidad): el aviso de CP-076 no tenia prueba.
        self.assertEqual(len(cp(g, "CP-076")), 1)
        self.assertTrue(cp(g, "CP-076")[0].datos["solo_auditoria"])

    def test_c143_el_aviso_cp076_solo_se_emite_con_fuerza_igual_al_coste(self):
        """CP-076 canoniza «Fuerza igual a su coste»; una Fuerza fija o impresa
        (CP-072) no lo emite, y las consultas tampoco."""
        from myl.engine import efectos as E
        g, puerta = self._montar(1446)
        tot = totem_de_coste(g, 0, 2)
        activar(g, puerta, 1)
        g.acciones_legales()
        self.assertEqual(cp(g, "CP-076"), [])
        E.convertir(g, 0, carta=tot.uid, a="aliado", fuerza=2)
        self.assertTrue(cp(g, "CP-072"))
        self.assertEqual(cp(g, "CP-076"), [])
        tot2 = totem_de_coste(g, 0, 1)
        E.convertir(g, 0, carta=tot2.uid, a="aliado", fuerza="coste")
        self.assertEqual(len(cp(g, "CP-076")), 1)

    def test_c143_la_fuerza_es_el_coste_en_juego_de_cp044(self):
        """ECL-023 U3: impreso + modificadores continuos (#013 Asmodeus)."""
        g, puerta = self._montar(1441)
        asm = colocar(g, 0, 13, Zone.LINEA_DEFENSA)   # tus cartas +1 coste
        tot = totem_de_coste(g, 0, 1)
        self.assertEqual(g.coste_en_juego(tot), 2)
        self._convertir(g, puerta, tot)
        self.assertEqual(g.fuerza_efectiva(tot), 2)
        # Se fija al resolver, no se recalcula.
        g.state.mover(asm, Zone.CEMENTERIO, razon="fixture")
        self.assertEqual(g.fuerza_efectiva(tot), 2)

    def test_c143_las_modificaciones_de_b1_no_cuentan_como_coste(self):
        """ECL-023 U3: sin reducciones ni aumentos de B1 (solo al jugar)."""
        g, puerta = self._montar(1442)
        tot = totem_de_coste(g, 0, 2)
        tot.coste_mod = -1
        self._convertir(g, puerta, tot)
        self.assertIs(g.state.tipo_efectivo(tot), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(tot), 2)

    def test_c143_el_aliado_gana_furia_por_el_turno(self):
        g, puerta = self._montar(1443)
        tot = totem_de_coste(g, 0, 1)
        self.assertFalse(keywords_efectivas(tot) & KW_FURIA)
        self._convertir(g, puerta, tot)
        self.assertTrue(keywords_efectivas(tot) & KW_FURIA)
        self.assertEqual(eventos(g, "habilidad_concedida")[0].datos["keywords"],
                         ["Furia"])
        self.assertTrue(cp(g, "CP-075"))

    def test_c143_al_terminar_el_turno_vuelve_a_ser_totem_sin_furia(self):
        g, puerta = self._montar(1444)
        tot = totem_de_coste(g, 0, 2)
        self._convertir(g, puerta, tot)
        g.state.expirar_efectos_fin_turno()       # paso c de la Fase Final (U2)
        self.assertIs(g.state.tipo_efectivo(tot), CardType.TOTEM)
        self.assertIs(tot.zona, Zone.LINEA_APOYO)
        self.assertFalse(keywords_efectivas(tot) & KW_FURIA)
        self.assertEqual(g.fuerza_efectiva(tot), 0)
        self.assertTrue(cp(g, "CP-074"))

    def test_c143_no_expira_antes_de_la_fase_final(self):
        g, puerta = self._montar(1445)
        tot = totem_de_coste(g, 0, 2)
        self._convertir(g, puerta, tot)
        g.state.expirar_efectos_comienzo_turno(0)
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertIs(g.state.tipo_efectivo(tot), CardType.ALIADO)

    def test_c143_una_vez_por_turno(self):
        g, puerta = self._montar(1446)
        a = totem_de_coste(g, 0, 2)
        totem_de_coste(g, 1, 1)
        self._convertir(g, puerta, a)
        self.assertEqual(activar(g, puerta, 1), [])
        # La otra activada es independiente («una vez por turno» cada una).
        self.assertTrue(activar(g, puerta, 0))

    def test_c143_la_propia_puerta_es_un_totem_y_puede_convertirse(self):
        g, puerta = self._montar(1447)
        acc = activar(g, puerta, 1)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])            # unico candidato: se fija en el Paso A
        pasar(g)
        self.assertIs(g.state.tipo_efectivo(puerta), CardType.ALIADO)

    def test_c143_no_ofrece_aliados_ni_cartas_que_no_sean_totem(self):
        g, puerta = self._montar(1448)
        al = relleno(g, 1, Zone.LINEA_DEFENSA, 1)[0]
        tot = totem_de_coste(g, 1, 2)
        g.aplicar(activar(g, puerta, 1)[0])
        candidatos = g.elecciones[0].candidatos
        self.assertIn(tot.uid, candidatos)
        self.assertNotIn(al.uid, candidatos)

    def test_c143_la_puerta_convertida_conserva_su_caja_de_texto_y_gana_furia(self):
        """Convertir no pierde la habilidad (08_glosario.md:141)."""
        g, puerta = self._montar(1449)
        g.aplicar(activar(g, puerta, 1)[0])
        pasar(g)
        self.assertFalse(C.silenciada(g, puerta))
        self.assertEqual(g.entrada_concedida(puerta)["activadas"], [])
        self.assertTrue(keywords_efectivas(puerta) & KW_FURIA)


if __name__ == "__main__":
    unittest.main()
