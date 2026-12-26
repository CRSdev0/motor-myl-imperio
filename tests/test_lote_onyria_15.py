"""Lote 15 de Onyria (F2): nivel medio.

* 3147 El Horla.
* 3264 Cristalino Amarillo.
* 3270 Vlad Tepes.
* 3271 Ilunga Mbili.
* 3333 Alicia en Wonderland.
* 3349 Nefertiti de Corazones.
* 3353 Aventuras de Sancho (parcial: falta el limite de entradas en juego).
* 3364 Dorotea.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
HORLA = 3147
HORLA_FOIL = 3246
CRISTALINO = 3264
VLAD = 3270
ILUNGA = 3271
ALICIA_W = 3333
NEFERTITI = 3349
SANCHO = 3353
DOROTEA = 3364
ALIADO = 3052          # Nodens, 2/2 sin programa
ALIADO_1 = 3128        # Tormenta Feroz, coste 1
ALIADO_2 = 3005        # Peter Pan, coste 2
GUERRERO = 3023        # Hook, Guerrero de coste 1
ARMA = 3012            # Estaca, Arma de coste 1
ORO = 3306             # Oro real de Onyria (se neutraliza si hace falta)


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class LoteOnyria15(unittest.TestCase):
    # ------------------------------------------------------------ 3147 / 3246
    def _montar_horla(self, num):
        g = partida_onyria(1)
        horla = colocar_onyria(g, P0, num, Zone.MANO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        relleno_onyria(g, P0, Zone.CASTILLO, 4)
        _activo(g, P0)
        return g, horla, aliado

    def _probar_horla_trigger(self, num):
        g, horla, aliado = self._montar_horla(num)
        oro = g.state.jugadores[P0].oro_virtual
        E.desterrar(g, P0, n=1, a="rival", filtro="aliado", fuente=aliado)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        jugar = g.elecciones[0]
        self.assertEqual(jugar.parametro, "carta_jugar")
        g.aplicar(Action.elegir_cartas((jugar.candidatos[0],)))
        self.assertIs(horla.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, oro)

    def _probar_horla_etb(self, num):
        for lado, dueno in (("castillo_propio", P0), ("castillo_rival", P1)):
            with self.subTest(lado=lado):
                g, horla, _aliado = self._montar_horla(num)
                relleno_onyria(g, P1, Zone.CASTILLO, 4)
                objetivo=colocar_onyria(g, dueno, ALIADO, Zone.CASTILLO)
                testigo=colocar_onyria(g, 1-dueno, ALIADO, Zone.CASTILLO)
                jugar_onyria(g, horla)
                e=g.elecciones[0]
                self.assertEqual(e.parametro,"modo")
                self.assertEqual(set(e.opciones),{"castillo_propio","castillo_rival"})
                self.assertFalse(e.privada)
                g.aplicar(Action.elegir_opcion(lado))
                while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
                    g.aplicar(Action.no_responder())
                e=g.elecciones[0]
                self.assertEqual(e.parametro,"seleccion")
                self.assertTrue(e.privada)
                self.assertEqual(e.dueno_castillo,dueno)
                self.assertIn(objetivo.uid,e.candidatos)
                self.assertNotIn(testigo.uid,e.candidatos)
                g.aplicar(Action.elegir_cartas((objetivo.uid,)))
                self.assertIs(objetivo.zona,Zone.DESTIERRO)
                self.assertIs(testigo.zona,Zone.CASTILLO)
                self.assertEqual(len(g.state.jugadores[dueno].zona(Zone.DESTIERRO)),1)

    def test_c3147_observa_destierro_por_aliado_y_juega_gratis(self):
        e = entrada_de_onyria(HORLA)
        self.assertTrue(e["completo_carta"])
        self._probar_horla_trigger(HORLA)

    def test_c3147_etb_busca_en_castillo_y_destierra(self):
        self._probar_horla_etb(HORLA)

    def test_c3246_observa_destierro_por_aliado_y_juega_gratis(self):
        self._probar_horla_trigger(HORLA_FOIL)

    def test_c3246_etb_busca_en_castillo_y_destierra(self):
        self._probar_horla_etb(HORLA_FOIL)

    def test_c3147_no_dispara_si_la_fuente_no_es_aliado(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, HORLA, Zone.MANO)
        colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P0, 3306, Zone.RESERVA_ORO)
        _activo(g, P0)
        E.desterrar(g, P0, n=1, a="rival", filtro="aliado", fuente=oro)
        self.assertEqual(g.elecciones, [])

    # ------------------------------------------------------------ 3264
    def test_c3264_vigilia_con_cuatro_oros_baraja_dos_y_roba_dos(self):
        g = partida_onyria(1)
        cristalino = colocar_onyria(g, P0, CRISTALINO, Zone.LINEA_DEFENSA)
        cementerio = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                      for _ in range(3)]
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _oro(g, P0, 4)
        _activo(g)
        activar_onyria(g, cristalino, 0, *[c.uid for c in cementerio[:2]])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 4)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertFalse(activaciones_onyria(g, cristalino, P0))

    def test_c3264_sin_cuatro_oros_no_se_ofrece(self):
        g = partida_onyria(1)
        cristalino = colocar_onyria(g, P0, CRISTALINO, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        _activo(g)
        self.assertEqual(activaciones_onyria(g, cristalino, P0), [])

    # ------------------------------------------------------------ 3270
    def _resolver_mirada(self, g, elegido=None):
        for _ in range(30):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if e.tipo.value == "orden":
                pend = [u for u in e.candidatos if u not in e.eleccion_uids]
                g.aplicar(Action.elegir_orden(pend[0]))
            elif e.parametro == "carta_jugar":
                if elegido is None:
                    return
                g.aplicar(Action.elegir_cartas((elegido,)))
            else:
                return

    def _montar_vlad(self, cartas):
        g = partida_onyria(1)
        vlad = colocar_onyria(g, P0, VLAD, Zone.MANO)
        puestas = [colocar_onyria(g, P0, n, Zone.CASTILLO) for n in cartas]
        for _ in range(6 - len(puestas)):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        castillo = g.state.jugadores[P0].castillo
        for c in reversed(puestas):
            castillo.remove(c)
            castillo.appendleft(c)
        _activo(g, P0)
        jugar_onyria(g, vlad)
        return g, vlad, puestas

    def test_c3270_indestructible_y_juega_guerrero_barato(self):
        e = entrada_de_onyria(VLAD)
        self.assertTrue(e["completo_carta"])
        g, vlad, puestas = self._montar_vlad([GUERRERO])
        self.assertTrue(C.keywords_con_auras(g, vlad) & KW_INDESTRUCTIBLE)
        self._resolver_mirada(g, elegido=puestas[0].uid)
        self.assertIs(puestas[0].zona, Zone.LINEA_DEFENSA)
        eventos = [ev.tipo for ev in g.state.log.events]
        self.assertIn("barajar_mostradas", eventos)

    def test_c3270_no_ofrece_aliado_no_guerrero(self):
        g, vlad, puestas = self._montar_vlad([ALIADO_1])
        self._resolver_mirada(g)
        self.assertFalse([x for x in g.elecciones
                          if x.parametro == "carta_jugar"])
        self.assertIs(puestas[0].zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 3271
    def test_c3271_etb_juega_guerrero_barato_y_bota_dos(self):
        g = partida_onyria(1)
        ilunga = colocar_onyria(g, P0, ILUNGA, Zone.MANO)
        heroe = colocar_onyria(g, P0, GUERRERO, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        for _ in range(4):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, ilunga)
        responder_onyria(g, elegir=[heroe.uid])
        self.assertIs(heroe.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(heroe.controller, P0)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    # ------------------------------------------------------------ 3333
    def test_c3333_etb_muestra_dos_aliados_de_distinto_coste(self):
        g = partida_onyria(1)
        alicia = colocar_onyria(g, P0, ALICIA_W, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, alicia)
        responder_onyria(g, opcion="Nodens")
        self.assertIs(a.zona, Zone.MANO)
        self.assertIs(b.zona, Zone.MANO)

    def test_c3333_etb_nombra_carta_y_la_silencia(self):
        g = partida_onyria(1)
        alicia = colocar_onyria(g, P0, ALICIA_W, Zone.MANO)
        nodens = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        a = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, alicia)
        responder_onyria(g, opcion="Nodens")
        self.assertTrue(C.silenciada(g, nodens))
        self.assertIs(a.zona, Zone.MANO)
        self.assertIs(b.zona, Zone.MANO)

    # ------------------------------------------------------------ 3349
    def test_c3349_activada_destruye_carta_de_coste_tres_y_baraja_tres(self):
        # Modos de activada explícitos, no una elección tardía de E.
        # La carta recién destruida no integra el lote CEM ya declarado.
        from myl.engine.marcos import MarcoHabilidad
        for jugador in (P0, P1):
            for modo in ("destruir", "barajar"):
                with self.subTest(jugador=jugador, modo=modo):
                    rival=1-jugador
                    g=partida_onyria(1)
                    g.modo_ventana_respuesta="siempre"
                    nefertiti=colocar_onyria(g,jugador,NEFERTITI,Zone.LINEA_DEFENSA)
                    victima=colocar_onyria(g,rival,ALIADO_2,Zone.LINEA_DEFENSA)
                    cementerios=[colocar_onyria(g,jugador,ALIADO,Zone.CEMENTERIO) for _ in range(2)]
                    ajenas=[colocar_onyria(g,rival,ALIADO,Zone.CEMENTERIO) for _ in range(2)]
                    elegidas=cementerios+ajenas[:1]
                    uids_cem={c.uid for c in elegidas}
                    _activo(g,jugador)
                    declaradas=g._activadas_de(nefertiti)
                    acciones=activaciones_onyria(g,nefertiti,jugador)
                    opciones={declaradas[a.objetivo or 0].get("opcion"):a for a in acciones}
                    self.assertIn("barajar",opciones);self.assertIn("destruir",opciones)
                    g.aplicar(opciones[modo])
                    d=False
                    for _ in range(40):
                        self.assertTrue(g.elecciones)
                        pending=g.elecciones[0]
                        if pending.tipo.value=="respuesta":
                            m=g._marco_por_id(pending.marco)
                            if isinstance(m,MarcoHabilidad) and m.fuente==nefertiti.uid:
                                self.assertEqual({q["uid"] for q in m.objetivos},uids_cem|{victima.uid})
                                self.assertIs(victima.zona,Zone.LINEA_DEFENSA)
                                self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in elegidas))
                                d=True;break
                            g.aplicar(Action.no_responder())
                        elif pending.tipo.value=="cartas":
                            if victima.uid in pending.candidatos:
                                g.aplicar(Action.elegir_cartas((victima.uid,)))
                            else:
                                self.assertTrue(uids_cem<=set(pending.candidatos))
                                g.aplicar(Action.elegir_cartas(tuple(sorted(uids_cem))))
                        else:
                            self.fail(f"selector de activada inesperado {pending.tipo}")
                    self.assertTrue(d,"no llegó a D de Nefertiti")
                    # El disparador opcional de entrada al CEM se prueba de
                    # manera separada abajo; declinar aquí aísla esta activada.
                    responder_onyria(g,aceptar=False)
                    self.assertIs(victima.zona,Zone.CEMENTERIO if modo=="destruir" else Zone.CASTILLO)
                    self.assertTrue(all(c.zona is Zone.CASTILLO for c in elegidas))
                    self.assertIs(ajenas[1].zona,Zone.CEMENTERIO)
                    self.assertEqual(sum(len(p.castillo) for p in g.state.jugadores),3 if modo=="destruir" else 4)
                    self.assertFalse(activaciones_onyria(g,nefertiti,jugador))

    def test_c3349_dispara_dos_veces_al_cementerio_rival(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, NEFERTITI, Zone.LINEA_DEFENSA)
        p1 = g.state.jugadores[P1]
        for _ in range(4):
            c = colocar_onyria(g, P1, ALIADO, Zone.MANO)
            g.state.mover(c, Zone.CEMENTERIO, razon="prueba_cementerio")
        g.despachar_cementerio_pendientes()
        responder_onyria(g, aceptar=False)
        self.assertEqual(len(p1.zona(Zone.DESTIERRO)), 0)
        # Con aceptacion, dos copias del disparador desterrarian hasta 2.
        g2 = partida_onyria(1)
        colocar_onyria(g2, P0, NEFERTITI, Zone.LINEA_DEFENSA)
        p1 = g2.state.jugadores[P1]
        for _ in range(4):
            c = colocar_onyria(g2, P1, ALIADO, Zone.MANO)
            g2.state.mover(c, Zone.CEMENTERIO, razon="prueba_cementerio")
        g2.despachar_cementerio_pendientes()
        responder_onyria(g2)
        self.assertGreater(len(p1.zona(Zone.DESTIERRO)), 0)
        self.assertLessEqual(len(p1.zona(Zone.DESTIERRO)), 4)

    # ------------------------------------------------------------ 3353
    def test_c3353_reduce_por_carta_de_coste_uno_o_mas(self):
        g = partida_onyria(1)
        sancho = colocar_onyria(g, P0, SANCHO, Zone.MANO)
        base = def_de_onyria(SANCHO).coste_oro
        self.assertEqual(g.coste_efectivo(sancho, jugador=P0), base)
        colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(sancho, jugador=P0), base - 2)

    def test_c3353_baraja_las_cartas_que_no_son_oro(self):
        g = partida_onyria(1)
        sancho = colocar_onyria(g, P0, SANCHO, Zone.MANO)
        objetivo = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        _oro(g, P0, def_de_onyria(SANCHO).coste_oro or 0)
        _activo(g)
        jugar_onyria(g, sancho)
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c3353_limita_entradas_no_oro_hasta_proximo_turno(self):
        e = entrada_de_onyria(SANCHO)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        sancho = colocar_onyria(g, P0, SANCHO, Zone.MANO)
        _oro(g, P0, def_de_onyria(SANCHO).coste_oro or 0)
        _activo(g)
        jugar_onyria(g, sancho)
        aliados = [colocar_onyria(g, P0, ALIADO_2, Zone.MANO)
                   for _ in range(3)]
        for aliado in aliados:
            neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        jugar_onyria(g, aliados[0])
        jugar_onyria(g, aliados[1])
        with self.assertRaises(GameError):
            jugar_onyria(g, aliados[2])

    # ------------------------------------------------------------ 3364
    def test_c3364_etb_y_salida_reparten_cementerios_y_roban_dos(self):
        g = partida_onyria(1)
        dorotea = colocar_onyria(g, P0, DOROTEA, Zone.MANO)
        en_cem = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                  for _ in range(4)]
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, dorotea)
        responder_onyria(g, elegir=[c.uid for c in en_cem[:2]])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        _activo(g)
        g.desterrar_varias([dorotea])
        responder_onyria(g, elegir=[en_cem[2].uid])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 4)

    def test_c3364_salida_repite_el_reparto_y_roba_dos(self):
        g = partida_onyria(1)
        dorotea = colocar_onyria(g, P0, DOROTEA, Zone.LINEA_APOYO)
        en_cem = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                  for _ in range(2)]
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        g.desterrar_varias([dorotea])
        responder_onyria(g, elegir=[en_cem[0].uid])
        self.assertIs(dorotea.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)

    def test_c3364_cementerio_paga_oro_y_desterrar_esta_y_otra(self):
        g = partida_onyria(1)
        dorotea = colocar_onyria(g, P0, DOROTEA, Zone.CEMENTERIO)
        otra = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        subir = colocar_onyria(g, P0, ALIADO_2, Zone.CEMENTERIO)
        _oro(g, P0, 1)
        _activo(g)
        g.aplicar(Action.habilidad(dorotea.uid, objetivo=0,
                                   seleccion=[otra.uid]))
        responder_onyria(g, elegir=[subir.uid])
        self.assertIs(dorotea.zona, Zone.DESTIERRO)
        self.assertIs(otra.zona, Zone.DESTIERRO)
        self.assertIs(subir.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 1)


if __name__ == "__main__":
    unittest.main()
