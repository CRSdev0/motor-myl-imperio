"""Lote 94 de la edicion Dracula: #1072 RENFIELD, EL HERALDO.

Clausulas:
1. Furia (palabra clave impresa).
2. Cuando entra en juego o haga dano, busca en tu Castillo o Cementerio una
   carta Dracula y ponla en tu mano.
3. Tu Aliado de menor Fuerza hace dano de combate al Destierro.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
RENFIELD = 1072
CONDE = 1009          # «El Conde Drácula»: nombre con la raiz Dracula
ALIADO_1 = 1039       # Aliado de Fuerza 1
ALIADO_2 = 1152       # Aliado de Fuerza 2
ALIADO_3 = 1040       # Aliado de Fuerza 3


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    renfield = colocar_dracula(g, P0, RENFIELD, Zone.MANO)
    g.registrar_habilidades_de(renfield)
    return g, renfield


class RenfieldElHeraldo1072(PlantillaDracula):
    def test_c1072_entrada_del_catalogo(self):
        e = self.assert_entrada(RENFIELD, completo_carta=True)
        self.assertTrue(def_de_dracula(RENFIELD).texto_flags & KW_FURIA)
        etb, dano = e["programa"]
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "dano_combate"])
        for entrada in (etb, dano):
            castillo, cementerio = entrada["modos_declaracion"]
            self.assertEqual([castillo["id"],cementerio["id"]],
                             ["castillo_propio","cementerio_propio"])
            self.assertEqual(castillo["condicion"], {"tipo":"castillo_buscable"})
            self.assertNotIn("objetivos_declaracion", castillo)
            self.assertEqual(castillo["pasos"], [{"v":"buscar","params":{
                "n":1,"destino":"mano","origen":"castillo_propio","filtro":"nombre_dracula"}}])
            (ranura,) = cementerio["objetivos_declaracion"]
            self.assertEqual(ranura, {"clave":"renfield_dracula","clase":"carta",
                "zonas":["cementerio"],"de":"propio","filtro":"nombre_dracula","n":1,"minimo":1})
            self.assertEqual(cementerio["pasos"], [{"v":"buscar","params":{
                "n":1,"destino":"mano","origen":"cementerio_propio","filtro":"nombre_dracula",
                "carta":{"ref":"renfield_dracula"}}}])
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliado_menor_fuerza")
        self.assertEqual(cont["efectos"],
                         [{"tipo": "dano_combate", "destino": "destierro"}])

    def test_c1072_etb_busca_dracula_en_el_castillo(self):
        g, renfield = montar(1072001)
        drac = colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        jugar_dracula(g, renfield)
        responder_dracula(g, opcion="castillo_propio", elegir=[drac.uid])
        self.assertIs(drac.zona, Zone.MANO)
        self.assertIn(drac.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c1072_etb_busca_dracula_en_el_cementerio(self):
        g, renfield = montar(1072002)
        drac = colocar_dracula(g, P0, CONDE, Zone.CEMENTERIO)
        jugar_dracula(g, renfield)
        responder_dracula(g, opcion="cementerio_propio", elegir=[drac.uid])
        self.assertIs(drac.zona, Zone.MANO)
        self.assertIn(drac.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c1072_solo_busca_cartas_llamadas_dracula(self):
        g, renfield = montar(1072003)
        otro = colocar_dracula(g, P0, ALIADO_2, Zone.CASTILLO)
        drac = colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        jugar_dracula(g, renfield)
        responder_dracula(g, opcion="castillo_propio", elegir=[drac.uid])
        self.assertIs(drac.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.CASTILLO)

    def test_c1072_al_hacer_dano_busca_dracula(self):
        g = partida_dracula(1072004)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_ATAQUE)
        g.registrar_habilidades_de(renfield)
        drac = colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        g.disparar_evento_lote("dano_combate", [renfield])
        responder_dracula(g, opcion="castillo_propio", elegir=[drac.uid])
        self.assertIs(drac.zona, Zone.MANO)

    def test_c1072_solo_el_aliado_de_menor_fuerza_hace_dano_al_destierro(self):
        g = partida_dracula(1072005)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        f1 = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        f3 = poner(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(f1), 1)
        self.assertEqual(g.fuerza_efectiva(renfield), 2)
        self.assertEqual(g.fuerza_efectiva(f3), 3)
        self.assertEqual(C.destino_dano_combate(g, f1), "destierro")
        self.assertEqual(C.destino_dano_combate(g, renfield), "cementerio")
        self.assertEqual(C.destino_dano_combate(g, f3), "cementerio")

    def test_c1072_usa_la_fuerza_efectiva(self):
        g = partida_dracula(1072006)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        f1 = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        f3 = poner(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        f3.fuerza_mod = -2
        self.assertEqual(g.fuerza_efectiva(f3), 1)
        self.assertEqual(C.destino_dano_combate(g, f1), "destierro")
        self.assertEqual(C.destino_dano_combate(g, f3), "destierro")
        self.assertEqual(C.destino_dano_combate(g, renfield), "cementerio")

    def test_c1072_en_empate_todos_los_minimos_hacen_dano_al_destierro(self):
        g = partida_dracula(1072007)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        otro = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        f3 = poner(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(C.destino_dano_combate(g, renfield), "destierro")
        self.assertEqual(C.destino_dano_combate(g, otro), "destierro")
        self.assertEqual(C.destino_dano_combate(g, f3), "cementerio")

    def test_c1072_renfield_puede_ser_el_menor(self):
        g = partida_dracula(1072008)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        f3 = poner(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(C.destino_dano_combate(g, renfield), "destierro")
        self.assertEqual(C.destino_dano_combate(g, f3), "cementerio")

    def test_c1072_al_salir_renfield_cesa_el_efecto(self):
        g = partida_dracula(1072009)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        otro = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        self.assertEqual(C.destino_dano_combate(g, otro), "destierro")
        g.state.mover(renfield, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(C.destino_dano_combate(g, otro), "cementerio")

    def _combate(self, seed, *, bloqueador=None, suprimir=False):
        g = partida_dracula(seed)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        renfield.turno_entrada_juego = 0
        drac = colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        if suprimir:
            g.state.suprimir_dano(P1, via="combate", hasta="fin_turno")
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([renfield.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        if bloqueador is None:
            g._declarar_bloqueo([])
        else:
            bloqueador.turno_entrada_juego = 0
            g._declarar_bloqueo([(bloqueador.uid, renfield.uid)])
        g._asignar_dano()
        return g, renfield, drac

    def test_c1072_el_dano_de_combate_real_dispara_la_busqueda(self):
        g, renfield, drac = self._combate(1072010)
        self.assertIn(drac.uid, g.elecciones[0].candidatos)
        responder_dracula(g, opcion="castillo_propio", elegir=[drac.uid])
        self.assertIs(drac.zona, Zone.MANO)

    def test_c1072_sin_dano_no_dispara(self):
        g = partida_dracula(1072011)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        renfield.turno_entrada_juego = 0
        colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        bloqueador = poner(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        bloqueador.turno_entrada_juego = 0
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([renfield.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([(bloqueador.uid, renfield.uid)])
        g._asignar_dano()
        self.assertIs(renfield.zona, Zone.CEMENTERIO)
        self.assertEqual(g.elecciones, [])

    def test_c1072_dano_suprimido_no_dispara(self):
        g, renfield, drac = self._combate(1072012, suprimir=True)
        self.assertEqual(g.elecciones, [])
        self.assertIs(drac.zona, Zone.CASTILLO)

    def test_c1072_el_minimo_rival_no_se_alcanza(self):
        g = partida_dracula(1072013)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        propio = poner(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        self.assertEqual(C.destino_dano_combate(g, renfield), "destierro")
        self.assertEqual(C.destino_dano_combate(g, propio), "cementerio")
        self.assertEqual(C.destino_dano_combate(g, rival), "cementerio")

    def test_c1072_fuera_del_juego_no_se_alcanza(self):
        g = partida_dracula(1072014)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        cementerio = poner(g, P0, ALIADO_1, Zone.CEMENTERIO)
        self.assertEqual(C.destino_dano_combate(g, cementerio), "cementerio")

    def test_c1072_sin_candidatas_no_abre_ventana(self):
        g, renfield = montar(1072015)
        jugar_dracula(g, renfield)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g.state.jugadores[P0].mano, [])

    def _preparar_origen_publico(self, j, *, dracula_castillo=False, dos_cem=False):
        from myl.engine import Action
        from myl.engine.marcos import MarcoJugada
        g=partida_dracula(1072016+j+10*dracula_castillo+20*dos_cem)
        renfield=colocar_dracula(g,j,RENFIELD,Zone.MANO)
        g.registrar_habilidades_de(renfield)
        # A real, nonempty Castle. All filler names are explicitly non-Dracula.
        restos=[poner(g,j,ALIADO_2,Zone.CASTILLO) for _ in range(4)]
        poner(g,1-j,ALIADO_3,Zone.CASTILLO)
        drac=colocar_dracula(g,j,CONDE,Zone.CEMENTERIO)
        otro=colocar_dracula(g,j,CONDE,Zone.CEMENTERIO) if dos_cem else None
        ca=colocar_dracula(g,j,CONDE,Zone.CASTILLO) if dracula_castillo else None
        g.modo_ventana_respuesta="siempre"
        jugar_dracula(g,renfield)
        # Pass the play frame only, not the search effect's D.
        for _ in range(8):
            if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":break
            m=g._marco_por_id(g.elecciones[0].marco)
            self.assertIsInstance(m,MarcoJugada)
            self.assertEqual(m.uid,renfield.uid)
            g.aplicar(Action.no_responder())
        self.assertFalse(g.state.terminada)
        self.assertIs(renfield.zona,Zone.LINEA_DEFENSA)
        (origen,)=g.elecciones
        self.assertEqual((origen.tipo.value,origen.parametro,origen.jugador),("opcion","modo",j))
        self.assertFalse(origen.privada)
        self.assertEqual(origen.opciones,("castillo_propio","cementerio_propio"))
        return g,renfield,drac,otro,ca,restos

    def _comprobar_D_renfield(self,g,renfield,j,origen,capturas):
        from myl.engine.marcos import MarcoHabilidad
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        m=g._marco_por_id(g.elecciones[0].marco)
        self.assertIsInstance(m,MarcoHabilidad)
        self.assertEqual((m.fuente,m.controlador,m.clave),
                         (renfield.uid,j,"etb:renfield_busca_dracula"))
        self.assertFalse(m.en_e)
        self.assertEqual({x["uid"] for x in m.objetivos},set(capturas))
        (p,)=g._pasos_previstos(m)
        self.assertEqual((p["v"],p["params"]["origen"]),("buscar",origen))
        return m

    def _cerrar_D_renfield(self,g,m):
        from myl.engine import Action
        for _ in range(8):
            if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":break
            self.assertIs(g._marco_por_id(g.elecciones[0].marco),m)
            g.aplicar(Action.no_responder())

    def test_c1072_castillo_sin_dracula_y_cementerio_con_candidata(self):
        from myl.engine import Action
        for j in (P0,P1):
            with self.subTest(j=j):
                g,renfield,drac,_,_,restos=self._preparar_origen_publico(j)
                self.assertEqual(len(g.state.jugadores[j].castillo),4)
                mark=len(g.log.events)
                g.aplicar(Action.elegir_opcion("castillo_propio"))
                m=self._comprobar_D_renfield(g,renfield,j,"castillo_propio",())
                self._cerrar_D_renfield(g,m)
                self.assertEqual(g.elecciones,[])
                self.assertIs(drac.zona,Zone.CEMENTERIO)
                self.assertEqual(g.state.jugadores[j].mano,[])
                self.assertTrue(all(x.zona is Zone.CASTILLO for x in restos))
                self.assertFalse(g.state.terminada)
                ev=g.log.events[mark:]
                buscar=[e for e in ev if e.tipo=="buscar_resuelto" and e.jugador==j]
                self.assertEqual(len(buscar),1)
                self.assertEqual(buscar[0].datos["origen"],"castillo_propio")
                self.assertEqual(buscar[0].datos["movidas"],[])
                self.assertFalse(buscar[0].datos["fallo_voluntario"])
                self.assertEqual(buscar[0].datos["motivo"],"sin_candidatas")
                self.assertEqual(sum(e.tipo=="barajar_castillo" and e.jugador==j and e.datos.get("razon")=="buscar" for e in ev),1)

    def test_c1072_fallar_voluntario_privado_no_redirige_a_cementerio(self):
        from myl.engine import Action
        for j in (P0,P1):
            with self.subTest(j=j):
                g,renfield,drac,_,ca,restos=self._preparar_origen_publico(j,dracula_castillo=True)
                mark=len(g.log.events)
                g.aplicar(Action.elegir_opcion("castillo_propio"))
                m=self._comprobar_D_renfield(g,renfield,j,"castillo_propio",())
                self._cerrar_D_renfield(g,m)
                (e,)=g.elecciones
                self.assertEqual((e.tipo.value,e.jugador,e.minimo,e.maximo),("cartas",j,0,1))
                self.assertTrue(e.privada)
                self.assertIn(ca.uid,e.candidatos)
                self.assertNotIn(drac.uid,e.candidatos)
                g.aplicar(Action.elegir_cartas(()))
                self.assertEqual(g.elecciones,[])
                self.assertIs(ca.zona,Zone.CASTILLO)
                self.assertIs(drac.zona,Zone.CEMENTERIO)
                self.assertEqual(g.state.jugadores[j].mano,[])
                ev=g.log.events[mark:]
                buscar=[x for x in ev if x.tipo=="buscar_resuelto" and x.jugador==j]
                self.assertEqual(len(buscar),1)
                self.assertEqual(buscar[0].datos["origen"],"castillo_propio")
                self.assertEqual(buscar[0].datos["movidas"],[])
                self.assertTrue(buscar[0].datos["fallo_voluntario"])
                self.assertEqual(sum(x.tipo=="barajar_castillo" and x.jugador==j and x.datos.get("razon")=="buscar" for x in ev),1)

    def test_c1072_cementerio_recopia_no_redirige_a_castillo_ni_otro_cem(self):
        from myl.engine import Action
        for j in (P0,P1):
            with self.subTest(j=j):
                g,renfield,drac,otro,ca,restos=self._preparar_origen_publico(j,dracula_castillo=True,dos_cem=True)
                g.aplicar(Action.elegir_opcion("cementerio_propio"))
                e=g.elecciones[0]
                self.assertEqual((e.tipo.value,e.jugador,e.minimo,e.maximo),("cartas",j,1,1))
                self.assertFalse(e.privada)
                self.assertEqual(set(e.candidatos),{drac.uid,otro.uid})
                self.assertNotIn(ca.uid,e.candidatos)
                accion=Action.elegir_cartas((drac.uid,))
                g.aplicar(accion)
                if g.elecciones and g.elecciones[0] is e:
                    self.assertEqual(set(e.eleccion_uids),{drac.uid})
                    g.aplicar(accion)
                m=self._comprobar_D_renfield(g,renfield,j,"cementerio_propio",(drac.uid,))
                old=m.objetivos[0]["identidad_copia"]
                g.state.mover(drac,Zone.DESTIERRO,razon="fixture_renfield_vence")
                g.state.mover(drac,Zone.CEMENTERIO,razon="fixture_renfield_recopia")
                self.assertNotEqual(old,g.state.identidad_copia(drac))
                mark=len(g.log.events)
                self._cerrar_D_renfield(g,m)
                self.assertEqual(g.elecciones,[])
                self.assertIs(drac.zona,Zone.CEMENTERIO)
                self.assertIs(otro.zona,Zone.CEMENTERIO)
                self.assertIs(ca.zona,Zone.CASTILLO)
                self.assertEqual(g.state.jugadores[j].mano,[])
                self.assertFalse(any(x.tipo=="barajar_castillo" and x.jugador==j for x in g.log.events[mark:]))

    def test_c1072_dano_directo_no_dispara(self):
        g = partida_dracula(1072017)
        renfield = colocar_dracula(g, P0, RENFIELD, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(renfield)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        from myl.engine import efectos as E

        E.botar(g, P0, n=1, a="rival", fuente=renfield)
        self.assertEqual(g.elecciones, [])


if __name__ == "__main__":
    unittest.main()
