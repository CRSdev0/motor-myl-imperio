"""Lote 89 de Libertadores: Patria Vieja."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores89(unittest.TestCase):
    def test_c2206_vigilia_mira_tope_y_pone_oro_en_reserva(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        objetivo = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(activaciones_libertadores(g, patria))
        self.assertTrue(activaciones_libertadores(g, patria))
        g.aplicar(activaciones_libertadores(g, patria)[0])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.RESERVA_ORO)

    def test_c2206_no_se_ofrece_si_ya_puso_oro(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        oro = colocar_libertadores(g, P0, 2035, Zone.MANO)
        poner_oro_libertadores(g, oro)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_libertadores(g, patria), [])

    def test_c2206_no_toma_oro_fuera_del_tope(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        fuera = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        if activaciones_libertadores(g, patria):
            g.aplicar(activaciones_libertadores(g, patria)[0])
            responder_libertadores(g)
        self.assertIs(fuera.zona, Zone.CASTILLO)

    def test_c2206_aliados_coste_1_o_mas_mas_fuerza(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        caro = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        barato = colocar_libertadores(g, P0, 2090, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(caro), 3)
        self.assertEqual(g.fuerza_efectiva(barato), 1)

    def test_c2206_bloqueador_no_es_destruido(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        bloqueador = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        atacante = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g._declarar_ataque([atacante.uid])
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
        plan = g._plan_dano_combate(registrar=False)
        destruidos = {c.uid for c in plan["plan_destruir"]}
        self.assertNotIn(bloqueador.uid, destruidos)
        self.assertTrue(C.no_destruido_al_bloquear(g, bloqueador))

    def test_c2206_configuracion(self):
        e = entrada_de_libertadores(2206)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["activadas"][0]["momentos"], ["vigilia_propia"])
        # El contrato es Mirar exactamente las seis primeras, no el antiguo
        # parametro estructural tope. Se conserva el ID histórico de la prueba.
        self.assertEqual(e["activadas"][0]["programa"][0]["v"], "mirar_patria_vieja")
        from myl.engine import Action, ActionType
        from myl.engine.marcos import MarcoHabilidad
        from myl.engine.vista_jugador import proyectar_asiento

        for j in (0,1):
            with self.subTest(asiento=j):
                r=1-j
                g=partida_libertadores(1)
                g.state.turno_de=g.state.activo=g.state.prioridad=j
                g.state.inactivo=r
                g.state.tp=TP.VIGILIA_LIBRE
                g.modo_ventana_respuesta="siempre"
                patria=colocar_libertadores(g,j,2206,Zone.RESERVA_ORO)
                contra=colocar_libertadores(g,r,2257,Zone.LINEA_DEFENSA)
                secreto=colocar_libertadores(g,r,2001,Zone.MANO)
                uno=colocar_libertadores(g,j,2082,Zone.CASTILLO)
                relleno=[colocar_libertadores(g,j,2001,Zone.CASTILLO) for _ in range(4)]
                seis=colocar_libertadores(g,j,2125,Zone.CASTILLO)
                siete=colocar_libertadores(g,j,2081,Zone.CASTILLO)
                ocho=colocar_libertadores(g,j,2001,Zone.CASTILLO)
                original=[uno,*relleno,seis,siete,ocho]
                self.assertEqual(list(g.state.jugadores[j].castillo),original)
                acts=activaciones_libertadores(g,patria,jugador=j)
                self.assertTrue(acts)
                g.aplicar(acts[0])
                vieron_D=False
                for _ in range(15):
                    self.assertTrue(g.elecciones)
                    p=g.elecciones[0]
                    if p.tipo.value!="respuesta":break
                    m=g._marco_por_id(p.marco)
                    self.assertIsInstance(m,MarcoHabilidad)
                    self.assertEqual(m.fuente,patria.uid)
                    self.assertFalse(g.puede_cancelar_marco(m,contra)[0])
                    if g.quien_decide()==r:
                        self.assertFalse(any(a.uid==contra.uid and a.tipo is ActionType.ACTIVAR_HABILIDAD for a in g.acciones_legales(r)))
                        vieron_D=True
                    g.aplicar(Action.no_responder())
                self.assertTrue(vieron_D)
                self.assertEqual(p.clave,f"patria_mirar_oro:{j}")
                self.assertEqual(p.jugador,j);self.assertTrue(p.privada)
                self.assertEqual((p.minimo,p.maximo),(1,1))
                self.assertEqual(set(p.candidatos),{uno.uid,seis.uid})
                self.assertNotIn(siete.uid,p.candidatos)
                self.assertNotIn(secreto.uid,proyectar_asiento(g,j).por_uid)
                self.assertTrue(all(c.uid not in proyectar_asiento(g,r).por_uid for c in original))
                miradas=[ev["uid"] for ev in g.eventos_para(j) if ev.get("tipo")=="mirar_carta"]
                self.assertEqual(miradas,[c.uid for c in original[:6]])
                self.assertFalse(any(ev.get("tipo")=="mirar_carta" for ev in g.eventos_para(r)))
                a=Action.elegir_cartas((seis.uid,))
                self.assertIn(a,g.acciones_legales(j))
                g.aplicar(a)
                # Conserva orden original; no cambiar ni mover cartas ajenas
                # para hacer pasar el test. El Oro elegido y nada más sale.
                responder_libertadores(g,elegir=[seis.uid])
                self.assertIs(seis.zona,Zone.RESERVA_ORO)
                self.assertEqual(list(g.state.jugadores[j].castillo),[c for c in original if c is not seis])
                self.assertIs(secreto.zona,Zone.MANO)
                self.assertNotIn(secreto.uid,proyectar_asiento(g,j).por_uid)
        self.assertEqual(e["continuas"][0]["filtro"], {"coste_min": 1})
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_cancelado")


if __name__ == "__main__":
    unittest.main()
