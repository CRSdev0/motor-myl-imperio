"""Lote 31 de la edicion Dracula: #1115 Ileana.

Clausulas:
* Indestructible (impresa);
* en Guerra de Talismanes, una vez por turno, tu oponente Bota una carta por
  cada Aliado en tu Linea de Defensa;
* en tu Fase Final, puedes Desterrar hasta dos cartas de los Cementerios.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
ILEANA = 1115
ALIADO = 1152
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def con_cementerio(g, jugador=0, n=1, excluir=()):
    return relleno_dracula(g, jugador, Zone.CEMENTERIO, n, excluir=excluir)


class Ileana1115(PlantillaDracula):
    def test_c1115_entrada_del_catalogo(self):
        e = self.assert_entrada(1115, completo_carta=True)
        self.assertTrue(
            def_de_dracula(ILEANA).texto_flags & KW_INDESTRUCTIBLE)
        guerra, final = e["activadas"]
        self.assertEqual(guerra["momentos"], ["guerra"])
        self.assertTrue(guerra["una_vez_por_turno"])
        botar = guerra["programa"][0]
        self.assertEqual(botar["v"], "botar")
        self.assertEqual(botar["params"]["n"],
                         {"tipo": "conteo", "zona": "en_juego",
                          "a": "propio", "filtro": "aliado_en_linea_defensa"})
        self.assertEqual(final["momentos"], ["fase_final_propia"])
        desterrar = final["programa"][0]
        self.assertEqual(desterrar["v"], "desterrar")
        (ranura,) = final["objetivos_declaracion"]
        self.assertEqual(ranura, {"clave": "ileana1115_final_cem",
            "clase": "carta", "zonas": ["cementerio"], "de": "cualquiera",
            "movimiento_cementerio": "desterrar", "n": 2, "minimo": 0})
        self.assertEqual(desterrar["params"], {"carta": {"ref": ranura["clave"]}})
        self.assertNotIn("coste", final)
        self.assertNotIn("una_vez_por_turno", final)

    def test_c1115_guerra_bota_por_aliado_en_defensa(self):
        g = partida_dracula(111501)
        ileana = colocar_dracula(g, P0, ILEANA, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO, Zone.LINEA_ATAQUE)
        con_castillo(g, P1, 5)
        g.state.tp = TP.GUERRA_TALISMANES
        activar_dracula(g, ileana, 0)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)

    def test_c1115_fase_final_destierra_dos_de_los_cementerios(self):
        g = partida_dracula(111502)
        ileana = colocar_dracula(g, P0, ILEANA, Zone.LINEA_DEFENSA)
        propio = con_cementerio(g, P0, 1, excluir=(ILEANA,))
        rival = con_cementerio(g, P1, 1)
        g.state.tp = TP.FASE_FINAL_LIBRE
        activar_dracula(
            g, ileana, 1, elegir=[propio[0].uid, rival[0].uid])
        self.assertIs(propio[0].zona, Zone.DESTIERRO)
        self.assertIs(rival[0].zona, Zone.DESTIERRO)

    def test_c1115_final_captura_ambos_antes_D_sin_redireccion(self):
        from myl.engine import Action
        from plantilla_dracula import activaciones_dracula
        for j in (P0,P1):
            with self.subTest(j=j):
                g=partida_dracula(111503+j)
                g.state.turno_de=g.state.activo=j
                g.state.inactivo=1-j
                g.modo_ventana_respuesta="siempre"
                src=colocar_dracula(g,j,ILEANA,Zone.LINEA_DEFENSA)
                g.registrar_habilidades_de(src)
                a,b=con_cementerio(g,j,2,excluir=(ILEANA,))
                c=con_cementerio(g,1-j,1)[0]
                g.state.tp=TP.FASE_FINAL_LIBRE
                legal=[x for x in activaciones_dracula(g,src,j) if x.objetivo==1]
                self.assertEqual(len(legal),1)
                g.aplicar(legal[0])
                e=g.elecciones[0]
                self.assertEqual((e.tipo.value,e.jugador,e.minimo,e.maximo),("cartas",j,0,2))
                acc=Action.elegir_cartas((a.uid,c.uid))
                g.aplicar(acc)
                if g.elecciones and g.elecciones[0] is e:
                    self.assertEqual(set(e.eleccion_uids),{a.uid,c.uid})
                    g.aplicar(acc)
                self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
                m=g._marco_por_id(g.elecciones[0].marco)
                self.assertEqual(m.controlador,j)
                self.assertEqual({x["uid"] for x in m.objetivos},{a.uid,c.uid})
                g.state.mover(a,Zone.DESTIERRO,razon="fixture_expira_1115")
                g.state.mover(a,Zone.CEMENTERIO,razon="fixture_recopia_1115")
                responder_dracula(g)
                self.assertIs(a.zona,Zone.CEMENTERIO)
                self.assertIs(b.zona,Zone.CEMENTERIO)
                self.assertIs(c.zona,Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
