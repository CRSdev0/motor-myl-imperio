"""Lote 76 de Libertadores: Bernardo O'Higgins y Plaza de Armas."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, GameError, Zone  # noqa: E402
from myl.engine.marcos import MarcoJugada  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores, jugar_libertadores,
    activaciones_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores76(unittest.TestCase):
    # ------------------------------------------------------------ 2002/2168
    def test_c2002_talisman_y_totem_cuestan_un_oro_mas(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        totem = colocar_libertadores(g, P0, 2013, Zone.MANO)
        arma = colocar_libertadores(g, P0, 2031, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        self.assertEqual(g.coste_adicional_total(totem, P0), 1)
        self.assertEqual(g.coste_adicional_total(arma, P0), 0)

    def test_c2002_no_se_barajan_aliados_con_arma(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_barajado"))
        self.assertFalse(C.prohibido_por_verbo(g, otro, "ser_barajado"))

    def test_c2002_baraja_para_desterrar_coste_3(self):
        g = partida_libertadores(1)
        bernardo = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        coste = colocar_libertadores(g, P0, 2031, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, bernardo, 1,
                             elegir=[coste.uid, victima.uid])
        self.assertIs(coste.zona, Zone.CASTILLO)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c2002_configuracion(self):
        e = entrada_de_libertadores(2002)
        self.assertTrue(e["completo_carta"])
        opciones = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["cancelar", "desterrar"])
        self.assertEqual(opciones[0]["respuesta"]["categoria"], "cancelar")
        self.assertEqual(
            e["activadas"][0]["opciones"][0]["coste"]["filtro"],
            "arma_o_aliado_caballero")

    def test_c2168_costes_y_barajado(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2168, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_barajado"))

    def test_c2168_replica_la_misma_entrada(self):
        self.assertEqual(entrada_de_libertadores(2168)["activadas"],
                         entrada_de_libertadores(2002)["activadas"])
        self.assertEqual(entrada_de_libertadores(2168)["continuas"],
                         entrada_de_libertadores(2002)["continuas"])

    def test_c2168_baraja_para_desterrar(self):
        g = partida_libertadores(1)
        bernardo = colocar_libertadores(g, P0, 2168, Zone.LINEA_DEFENSA)
        coste = colocar_libertadores(g, P0, 2031, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, bernardo, 1,
                             elegir=[coste.uid, victima.uid])
        self.assertIs(coste.zona, Zone.CASTILLO)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    # ------------------------------------------------------------ 2080/2179
    def test_c2080_no_puede_ser_anulado(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2080, Zone.LINEA_APOYO)
        self.assertTrue(C.prohibido_por_verbo(g, plaza, "ser_anulado"))

    def test_c2080_inmunidad_durante_jugada_y_excepcion_caleuche(self):
        # LTD 074-157 R y reimpresion LTD170 S dicen no puede ser Anulado.
        # San Martin destierra su propia fuente para anular Totem C<=2;
        # Humberstone coste 1 (sin inmunidad) prueba la misma ruta positiva.
        # Caleuche es excepcion textual, no tratar su modo como anulacion
        # ordinaria: entra bajo control propio sin habilidad por el turno.
        for j in (P0, P1):
            rival = 1-j
            for numero, excepcion in ((2080,False),(2179,False),(2202,False),
                                       (2080,True),(2179,True)):
                with self.subTest(asiento=j, impresion=numero, caleuche=excepcion):
                    g = partida_libertadores(1)
                    g.modo_ventana_respuesta = "siempre"
                    plaza = colocar_libertadores(g, j, numero, Zone.MANO)
                    san = colocar_libertadores(g, rival, 2019, Zone.LINEA_DEFENSA)
                    caleuche = colocar_libertadores(g, rival, 2010, Zone.MANO) if excepcion else None
                    for k in (j,rival):
                        for _ in range(8):
                            colocar_libertadores(g, k, 2018, Zone.CASTILLO)
                    if caleuche is not None:
                        for _ in range(g.db.get(caleuche.def_id).coste_oro):
                            g.state.oro_de_prueba(rival)
                    self.assertEqual(g.db.get(plaza.def_id).coste_oro,1)
                    jugar_libertadores(g, plaza)
                    e=g.elecciones[0]
                    self.assertEqual(e.tipo.value,"respuesta")
                    self.assertEqual(g.quien_decide(),rival)
                    marco=g._marco_por_id(e.marco)
                    self.assertIsInstance(marco,MarcoJugada)
                    self.assertEqual(marco.uid,plaza.uid)
                    self.assertEqual(len(g.state.jugadores[j].oro_pagado),1)
                    ofertas=activaciones_libertadores(g,san,rival)
                    if numero!=2202:
                        self.assertFalse(ofertas)
                        self.assertFalse(g.puede_anular_marco(marco)[0])
                        def huella():
                            return (g.rng.getstate(),len(g.log.events),g.quien_decide(),
                                    tuple((c.uid,c.zona,c.identidad_copia) for p in g.state.jugadores
                                          for z in Zone for c in p.zona(z)),marco.anulada)
                        previo=huella()
                        with self.assertRaises(GameError):
                            g.aplicar(Action.habilidad(san.uid,0))
                        self.assertEqual(huella(),previo)
                        self.assertIs(san.zona,Zone.LINEA_DEFENSA)
                        if excepcion:
                            aa=[a for a in g.acciones_legales(rival)
                                if a.tipo is ActionType.JUGAR_CARTA and a.uid==caleuche.uid]
                            self.assertTrue(aa)
                            # Unico modo en esta respuesta: permanente no
                            # anulable. No permitir una eleccion arbitraria.
                            self.assertEqual(len(aa),1)
                            g.aplicar(aa[0])
                            responder_libertadores(g,opcion="permanente_sin_habilidad")
                            self.assertIs(caleuche.zona,Zone.CEMENTERIO)
                            self.assertEqual(g.state.definicion_efectiva(plaza).habilidad,"")
                        else:
                            responder_libertadores(g)
                            self.assertFalse(marco.anulada)
                            self.assertTrue(g.state.definicion_efectiva(plaza).habilidad)
                        self.assertIs(plaza.zona,Zone.LINEA_APOYO)
                        self.assertEqual(plaza.controller,j)
                        self.assertIs(san.zona,Zone.LINEA_DEFENSA)
                    else:
                        self.assertTrue(g.puede_anular_marco(marco)[0])
                        self.assertEqual(len(ofertas),1)
                        g.aplicar(ofertas[0])
                        responder_libertadores(g)
                        self.assertTrue(marco.anulada)
                        self.assertIs(san.zona,Zone.DESTIERRO)
                        self.assertIs(plaza.zona,Zone.CEMENTERIO)
                    self.assertEqual(len(g.state.jugadores[j].oro_pagado),1)

    def test_c2080_muestra_arma_y_genera_oro(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2080, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, plaza)
        self.assertIs(arma.zona, Zone.MANO)
        p = g.state.jugadores[P0]
        self.assertEqual(p.oro_virtual, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(
                1, "Armas", coste_impreso=2).disponible, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(
                1, "Armas", coste_impreso=1).disponible, 0)

    def test_c2080_talismanes_en_vigilia_cuestan_mas_con_aliados(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2080, Zone.LINEA_APOYO)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_adicional_total(talisman, P0), 0)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        self.assertEqual(g.coste_adicional_total(talisman, P1), 1)
        g.state.mover(aliado, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(g.coste_adicional_total(talisman, P0), 0)

    def test_c2179_no_anulado_y_recargo(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2179, Zone.LINEA_APOYO)
        self.assertTrue(C.prohibido_por_verbo(g, plaza, "ser_anulado"))
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)

    def test_c2179_configuracion(self):
        e = entrada_de_libertadores(2179)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_anulado")
        efecto = e["continuas"][0]["efectos"][0]
        self.assertEqual(efecto["tipo"], "recargo_jugar")
        self.assertEqual(efecto["fases"], ["VIGILIA"])

    def test_c2179_muestra_arma_y_genera_oro(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2179, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, plaza)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)


    def test_c2179_recargo_bilateral_condicion_y_fase(self):
        # Se mantiene la distincion de una Plaza normal LTD 170 S
        # respecto de la SP; activa recargo solo con Aliado >=1 en Vigilia.
        for j in (0,1):
            with self.subTest(j=j):
                g=partida_libertadores(1)
                f=colocar_libertadores(g,j,2179,Zone.LINEA_APOYO)
                tal1=colocar_libertadores(g,j,2011,Zone.MANO)
                tal2=colocar_libertadores(g,1-j,2011,Zone.MANO)
                arma=colocar_libertadores(g,j,2031,Zone.MANO)
                g.state.tp=TP.VIGILIA_LIBRE
                self.assertEqual(g.coste_adicional_total(tal1,j),0)
                heroe=colocar_libertadores(g,j,2018,Zone.LINEA_DEFENSA)
                self.assertEqual(g.coste_adicional_total(tal1,j),1)
                self.assertEqual(g.coste_adicional_total(tal2,1-j),1)
                self.assertEqual(g.coste_adicional_total(arma,j),0)
                g.state.tp=TP.GUERRA_TALISMANES
                self.assertEqual(g.coste_adicional_total(tal1,j),0)
                self.assertEqual(g.coste_adicional_total(tal2,1-j),0)
                g.state.tp=TP.VIGILIA_LIBRE
                g.state.mover(heroe,Zone.CEMENTERIO,razon="prueba")
                self.assertEqual(g.coste_adicional_total(tal1,j),0)
                self.assertEqual(g.coste_adicional_total(tal2,1-j),0)
                self.assertFalse(C.prohibido_por_verbo(g,f,"ser_cancelado"))

    def test_c2179_oro_virtual_restringido_y_limite_real(self):
        from plantilla_libertadores import activaciones_libertadores
        for j in (0,1):
            with self.subTest(j=j):
                g=partida_libertadores(1)
                f=colocar_libertadores(g,j,2179,Zone.LINEA_APOYO)
                arma=colocar_libertadores(g,j,2031,Zone.CASTILLO)
                for _ in range(3):
                    colocar_libertadores(g,j,2018,Zone.CASTILLO)
                g.state.turno_de=g.state.activo=j;g.state.inactivo=1-j
                g.state.tp=TP.VIGILIA_LIBRE
                activar_libertadores(g,f)
                self.assertIs(arma.zona,Zone.MANO)
                p=g.state.jugadores[j]
                self.assertEqual(p.oro_virtual,1)
                self.assertEqual(p.planificar_consumo_oro_virtual(1,"Armas",coste_impreso=2).disponible,1)
                self.assertEqual(p.planificar_consumo_oro_virtual(1,"Armas",coste_impreso=1).disponible,0)
                self.assertEqual(p.planificar_consumo_oro_virtual(1,"Aliados",coste_impreso=2).disponible,0)
                self.assertFalse(activaciones_libertadores(g,f,j))


if __name__ == "__main__":
    unittest.main()
