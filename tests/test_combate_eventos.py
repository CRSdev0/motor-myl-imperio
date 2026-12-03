"""F4 oleada 3 / D.COMBATE: eventos de bloqueo y daño de combate, y cancelar ataque.

Cubre:

* `bloqueo` se dispara al declarar el bloqueo (C2), por el mismo coordinador
  APNAP que `ataque`.
* `dano_combate` se dispara en C4.d solo si el Aliado aportó daño real: un daño
  suprimido del todo no dispara (CP-091/EDE-003).
* Las Armas del portador son observadoras de `ataque`/`bloqueo`/`dano_combate`
  («cuando el portador …», #108/#256).
* `cancelar_ataque` devuelve al Aliado a la Línea de Defensa, deshace sus
  bloqueos y respeta la restricción `cancelar_ataque` (#162).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, candidatas_fixture, colocar,
    definicion_libre, eventos, jugar_desde_mano, neutralizar,
    poner_oro_en_reserva, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1

ROBAR = {"v": "robar", "params": {"n": 1}}


def preparar(g, atacante, bloqueador=None):
    atacante.turno_entrada_juego = g.state.turno - 1
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([atacante.uid])
    g.state.tp = TP.DECLARAR_BLOQUEO
    if bloqueador is not None:
        bloqueador.turno_entrada_juego = g.state.turno - 1
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
    else:
        g._declarar_bloqueo([])


class EventosDeCombate(PlantillaCartas):
    def test_bloqueo_dispara_al_declarar_el_bloqueo(self):
        g = partida(501)
        atq = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        bloq = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        g.habilidades[bloq.def_id] = {"programa": [
            {"evento": "bloqueo", "clave": "t:bloqueo", "op": "secuencia",
             "pasos": [ROBAR]}]}
        g.registrar_habilidades_de(bloq)
        mano = len(g.state.jugadores[P1].mano)
        preparar(g, atq, bloq)
        responder(g)
        self.assertTrue(eventos(g, "bloqueo_dispara"))
        self.assertEqual(len(g.state.jugadores[P1].mano), mano + 1)

    def test_dano_combate_dispara_solo_con_dano_real(self):
        g = partida(502)
        atq = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        g.habilidades[atq.def_id] = {"programa": [
            {"evento": "dano_combate", "clave": "t:dano", "op": "secuencia",
             "pasos": [ROBAR]}]}
        g.registrar_habilidades_de(atq)
        mano = len(g.state.jugadores[P0].mano)
        preparar(g, atq)
        g._asignar_dano()
        responder(g)
        self.assertTrue(eventos(g, "dano_combate_dispara"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_dano_suprimido_no_dispara(self):
        g = partida(503)
        atq = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        g.habilidades[atq.def_id] = {"programa": [
            {"evento": "dano_combate", "clave": "t:dano", "op": "secuencia",
             "pasos": [ROBAR]}]}
        g.registrar_habilidades_de(atq)
        g.state.suprimir_dano(P1, via="combate", hasta="fin_turno")
        mano = len(g.state.jugadores[P0].mano)
        preparar(g, atq)
        g._asignar_dano()
        responder(g)
        self.assertEqual(eventos(g, "dano_combate_dispara"), [])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)


class CancelarAtaque(PlantillaCartas):
    def _flor(self, g):
        flor = colocar(g, P0, 217, Zone.RESERVA_ORO)
        colocar(g, P0, 218, Zone.MANO)          # Oro para pagar el coste
        return flor

    def _ataque_doble(self, g):
        a1 = colocar(g, P1, 77, Zone.LINEA_DEFENSA)   # coste 1
        a2 = colocar(g, P1, 118, Zone.LINEA_DEFENSA)  # coste 0
        for a in (a1, a2):
            a.turno_entrada_juego = g.state.turno - 1
        relleno(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a1.uid, a2.uid])
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        return a1, a2

    def test_c217_descarta_un_oro_y_cancela_dos_ataques(self):
        g = partida(511)
        flor = self._flor(g)
        a1, a2 = self._ataque_doble(g)
        acts = [a for a in g.acciones_legales(P0) if a.uid == flor.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        g.aplicar(Action.elegir_cartas((a1.uid, a2.uid)))
        self.assertEqual(g.atacantes, [])
        self.assertIs(a1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(g, "ataque_cancelado")), 2)

    def test_c162_su_ataque_no_puede_cancelarse(self):
        g = partida(512)
        antipas = colocar(g, P0, 162, Zone.LINEA_DEFENSA)
        antipas.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 5)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([antipas.uid])
        self.assertEqual(E.cancelar_ataque(g, P1, carta=antipas.uid), [])
        self.assertEqual(g.atacantes, [antipas.uid])
        self.assertTrue(eventos(g, "ataque_no_cancelado"))


class C118Furfur(PlantillaCartas):
    def test_c118_hace_dano_baraja_roba_y_descarta(self):
        g = partida(521)
        f = colocar(g, P0, 118, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(f)
        f.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 8)
        relleno(g, P0, Zone.CASTILLO, 8)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([f.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g)
        self.assertTrue(eventos(g, "dano_combate_dispara"))
        # Barajado -> robado (puede ser otra carta) -> descartado: Furfur ya no
        # esta en la mesa; el destino final depende de lo que robe/descarte.
        self.assertNotIn(f.zona, (Zone.LINEA_ATAQUE, Zone.LINEA_DEFENSA))
        self.assertTrue(any(e.datos.get("razon") == "barajada"
                            for e in eventos(g, "mover")))
        self.assertTrue(any(e.datos.get("razon") == "descartada"
                            for e in eventos(g, "mover")))


class C108LanzaDelJuramento(PlantillaCartas):
    def _jugar_lanza(self, g, *, con_oro_rival=True,
                     con_oro_propio=False, zona_oro=Zone.ORO_PAGADO):
        """Juega la Lanza por la ruta real y resuelve su ETB.

        Devuelve ``(lanza, oro_rival, victima, d_oro, oro_propio)``. El Oro
        rival y la victima son las dos ranuras que el jugador declara en el
        Paso A.
        """
        portador = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        lanza = colocar(g, P0, 108, Zone.MANO)
        d_oro = definicion_libre(g, CardType.ORO, excluir=(191, 210))
        oro_rival = (colocar(g, P1, d_oro.numero, zona_oro)
                     if con_oro_rival else None)
        oro_propio = (colocar(g, P0, d_oro.numero, zona_oro)
                      if con_oro_propio else None)
        victima = colocar(g, P1, 158, Zone.LINEA_DEFENSA)   # Cush: activada
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(lanza.uid, portador.uid))
        self._responder_etb(g, oro_rival, victima)
        return lanza, oro_rival, victima, d_oro, oro_propio

    def _responder_etb(self, g, oro_rival, victima):
        """Contesta las dos ranuras del ETB en el orden declarado."""
        for _ in range(12):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
                continue
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
                continue
            if e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
                continue
            if "oro_rival" in e.clave:
                self.slot_oro_candidatos = set(e.candidatos)
                elegir = (oro_rival.uid,) if oro_rival is not None else ()
            elif "carta_no_activa" in e.clave:
                elegir = (victima.uid,)
            else:
                elegir = tuple(e.candidatos[:e.minimo])
            g.aplicar(Action.elegir_cartas(tuple(elegir)))
        raise AssertionError("ETB de la Lanza sin resolver")

    def test_c108_etb_oro_oponente_no_agrupable_hasta_tu_proximo_turno(self):
        g = partida(533)
        _lanza, oro_rival, _victima, _d, propio = self._jugar_lanza(
            g, con_oro_propio=True)
        # «un Oro oponente»: la ranura SOLO admite Oros del rival.
        self.assertEqual(self.slot_oro_candidatos, {oro_rival.uid})
        self.assertFalse(g.state.puede_agruparse(oro_rival)[0])
        self.assertTrue(g.state.puede_agruparse(propio)[0],
                        "la clausula no alcanza a los Oros propios")
        # Ventana: hasta el comienzo de MI proximo turno.
        g.state.turno += 2
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(g.state.puede_agruparse(oro_rival)[0])

    def test_c108_etb_una_carta_no_puede_activar_sin_perder_su_habilidad(self):
        g = partida(534)
        _lanza, _oro, victima, _d, _p = self._jugar_lanza(g)
        self.assertFalse(C.puede_activar_habilidades(g, victima)[0])
        self.assertTrue(C.silenciada(g, victima) is False,
                        "no es un silencio: la caja de texto sigue ahi")
        g.state.turno += 2
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(C.puede_activar_habilidades(g, victima)[0])

    def test_c108_etb_sin_oro_oponente_aplica_la_parte_de_la_carta(self):
        g = partida(535)
        _lanza, _oro, victima, _d, _p = self._jugar_lanza(
            g, con_oro_rival=False)
        self.assertFalse(C.puede_activar_habilidades(g, victima)[0])
        self.assertEqual(
            [e for e in eventos(g, "no_agrupable_aplicado")], [])

    def test_c108_portador_gana_furia_y_4_de_fuerza(self):
        g = partida(531)
        lanza = colocar(g, P0, 108, Zone.LINEA_APOYO)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        port.armas.append(lanza.uid)
        self.assertEqual(g.fuerza_efectiva(port),
                         g.db.get(port.def_id).fuerza + 4)
        self.assertTrue(C.keywords_con_auras(g, port) & KW_FURIA)

    def test_c108_al_hacer_dano_juega_una_carta_de_coste_2_o_menos_gratis(self):
        g = partida(532)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        lanza = colocar(g, P0, 108, Zone.LINEA_APOYO)
        port.armas.append(lanza.uid)
        g.registrar_habilidades_de(lanza)
        barato = colocar(g, P0, 77, Zone.MANO)     # Aliado de coste 1
        port.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
        relleno(g, P0, Zone.CASTILLO, 10)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([port.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g, elegir=[barato.uid])
        self.assertTrue(eventos(g, "dano_combate_dispara"))
        self.assertIn(barato.zona, (Zone.LINEA_DEFENSA, Zone.LINEA_APOYO))



    def test_c256_portador_gana_2_y_furia(self):
        g = partida(541)
        canon = colocar(g, P0, 256, Zone.LINEA_APOYO)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        port.armas.append(canon.uid)
        self.assertEqual(g.fuerza_efectiva(port),
                         g.db.get(port.def_id).fuerza + 2)
        self.assertTrue(C.keywords_con_auras(g, port) & KW_FURIA)

    def test_c256_al_atacar_elige_el_bloqueador_oponente(self):
        g = partida(542)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        canon = colocar(g, P0, 256, Zone.LINEA_APOYO)
        port.armas.append(canon.uid)
        g.registrar_habilidades_de(canon)
        bloq = colocar(g, P1, 77, Zone.LINEA_DEFENSA)   # Fuerza 2
        bloq.turno_entrada_juego = g.state.turno - 1
        port.turno_entrada_juego = g.state.turno - 1
        relleno(g, P0, Zone.CASTILLO, 10)
        relleno(g, P1, Zone.CASTILLO, 10)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([port.uid])
        responder(g, elegir=[bloq.uid])
        self.assertEqual(g.bloqueos.get(bloq.uid), port.uid)
        self.assertTrue(eventos(g, "bloqueo_forzado"))


class C274JugandoConElDemonio(PlantillaCartas):
    def test_c274_tus_aliados_ganan_imbloqueable_fuerza_y_no_se_cancelan(self):
        g = partida(551)
        a1 = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        a2 = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        base1 = g.fuerza_efectiva(a1)
        t = colocar(g, P0, 274, Zone.MANO)
        jugar_desde_mano(g, t)
        responder(g)
        self.assertEqual(g.fuerza_efectiva(a1), base1 + 1)
        self.assertTrue(C.keywords_con_auras(g, a1) & KW_IMBLOQUEABLE)
        from myl.engine.cards import estado_temporal
        self.assertTrue(estado_temporal(a1, "no_cancelar_ataque"))
        # Un ataque cancelable normal; el de estos Aliados no.
        a1.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 5)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a1.uid])
        self.assertEqual(E.cancelar_ataque(g, P1, carta=a1.uid), [])
        self.assertEqual(g.atacantes, [a1.uid])


class C217FlorDeLis(PlantillaCartas):
    def test_c217_etb_muestra_un_oro_y_baraja_el_resto(self):
        g = partida(891)
        flor = colocar(g, P0, 217, Zone.MANO)
        relleno(g, P0, Zone.CASTILLO, 8)
        poner_oro_en_reserva(g, flor)
        responder(g)
        self.assertIs(flor.zona, Zone.RESERVA_ORO)
        self.assertTrue(eventos(g, "mostrar_carta"))

    def test_c217_activa_descarta_un_oro_y_cancela_ataques(self):
        # La activada se prueba en test_combate_eventos (C217FlorDeLis).
        e = self.assert_entrada(217, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)


class C241ArdorCelestial(PlantillaCartas):
    def test_c241_entrada_del_catalogo(self):
        e = self.assert_entrada(241, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["elige"], {"min": 1, "max": 2})
        ids = [m["id"] for m in e["resolucion_talisman"]["modos_declaracion"]]
        self.assertEqual(ids, ["cancelar_ataques", "desterrar",
                               "barajar_desterrar"])

    def test_c241_modo_desterrar_una_carta_de_coste_2_o_menos(self):
        g = partida(611)
        t = colocar(g, P0, 241, Zone.MANO)
        objetivo = colocar(g, P1, 77, Zone.LINEA_DEFENSA)   # coste 1
        relleno(g, P0, Zone.CASTILLO, 6)
        relleno(g, P1, Zone.CASTILLO, 6)
        jugar_desde_mano(g, t)
        responder(g, opcion="desterrar", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c241_modo_barajar_y_desterrar_y_robar(self):
        g = partida(612)
        t = colocar(g, P0, 241, Zone.MANO)
        relleno(g, P0, Zone.CASTILLO, 6)
        relleno(g, P1, Zone.CASTILLO, 6)
        jugar_desde_mano(g, t)
        cementerio = relleno(g, P0, Zone.CEMENTERIO, 3)
        responder(g, opcion="barajar_desterrar",
                  elegir=[c.uid for c in cementerio])
        self.assertTrue(eventos(g, "robar"))
        self.assertLess(len(g.state.jugadores[P0].cementerio), 3)

    def test_c241_modo_cancelar_los_ataques_oponentes(self):
        g = partida(613)
        a1 = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        a2 = colocar(g, P1, 118, Zone.LINEA_DEFENSA)
        for a in (a1, a2):
            a.turno_entrada_juego = g.state.turno - 1
        relleno(g, P0, Zone.CASTILLO, 5)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a1.uid, a2.uid])
        self.assertEqual(
            E.cancelar_ataque(g, P0, todos=True, a="rival"),
            [a1.uid, a2.uid])
        self.assertEqual(g.atacantes, [])


class C032Cain(PlantillaCartas):
    def test_c032_entrada_del_catalogo(self):
        self.assert_entrada(32, completo_carta=True)

    def test_c032_al_hacer_dano_baraja_y_busca_dos(self):
        g = partida(861)
        cain = colocar(g, P0, 32, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(cain)
        a = colocar(g, P0, 248, Zone.CASTILLO)   # coste 2
        b = colocar(g, P0, 130, Zone.CASTILLO)   # coste 2
        relleno(g, P0, Zone.CASTILLO, 8)
        relleno(g, P1, Zone.CASTILLO, 8)
        cain.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([cain.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g, elegir=[a.uid, b.uid])
        self.assertTrue(eventos(g, "dano_combate_dispara"))
        self.assertEqual(len(eventos(g, "buscar_resuelto")), 2)


class C052Beleth(PlantillaCartas):
    def test_c052_entrada_del_catalogo(self):
        self.assert_entrada(52, completo_carta=True)

    def test_c052_demas_guerreros_ganan_1(self):
        from myl.engine import CardInst
        from plantilla_cartas import CardType

        g = partida(862)
        d = next((x for x in g.db.all()
                  if x.tipo is CardType.ALIADO and x.raza == "Guerrero"
                  and x.id not in g.habilidades), None)
        if d is None:
            # El pool "Guerrero sin entrada" se agota al conectar el catalogo:
            # se acepta un Guerrero conectado y se neutraliza en ESTA partida.
            d = next(x for x in candidatas_fixture(CardType.ALIADO, g=g)
                     if x.raza == "Guerrero")
            neutralizar(g, d)
        inst = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=P0,
                        controller=P0, zona=Zone.LINEA_DEFENSA)
        g.state.jugadores[P0].zona(Zone.LINEA_DEFENSA).append(inst)
        base = g.fuerza_efectiva(inst)
        colocar(g, P0, 52, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(inst), base + 1)

    def test_c052_al_hacer_dano_busca_dos_de_coste_1(self):
        g = partida(864)
        b = colocar(g, P0, 52, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(b)
        a = colocar(g, P0, 77, Zone.CASTILLO)    # coste 1
        c = colocar(g, P0, 158, Zone.CASTILLO)   # coste 1
        relleno(g, P0, Zone.CASTILLO, 8)
        relleno(g, P1, Zone.CASTILLO, 8)
        b.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([b.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g, elegir=[a.uid, c.uid])
        self.assertEqual(len(eventos(g, "buscar_resuelto")), 2)


class C148DemoniosDelAbismo(PlantillaCartas):
    def test_c148_con_siete_aliados_gana_imbloqueable(self):
        g = partida(871)
        demo = colocar(g, P0, 148, Zone.LINEA_DEFENSA)
        for _ in range(7):
            colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_imbloqueable(demo))

    def test_c148_al_hacer_dano_se_destierra(self):
        g = partida(872)
        demo = colocar(g, P0, 148, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(demo)
        relleno(g, P1, Zone.CASTILLO, 8)
        relleno(g, P0, Zone.CASTILLO, 8)
        demo.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([demo.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g)
        self.assertIs(demo.zona, Zone.DESTIERRO)


class C177Lahmu(PlantillaCartas):
    def test_c177_al_hacer_dano_se_destruye_y_destierra_una(self):
        g = partida(881)
        la = colocar(g, P0, 177, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(la)
        c = relleno(g, P1, Zone.CEMENTERIO, 1)[0]
        relleno(g, P1, Zone.CASTILLO, 8)
        relleno(g, P0, Zone.CASTILLO, 8)
        la.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([la.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g, opcion="1", elegir=[c.uid])
        self.assertIs(la.zona, Zone.CEMENTERIO)
        self.assertIs(c.zona, Zone.DESTIERRO)


    def test_dos_disparadas_de_dano_combate_se_ordenan(self):
        """Regresión REG-001: dos `dano_combate` simultáneos pedían una
        etiqueta de orden que no existía en el mapa de verbos
        (KeyError 'dano_combate')."""
        g = partida(891)
        a1 = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        a2 = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        for i, a in enumerate((a1, a2)):
            g.habilidades[a.def_id] = {"programa": [
                {"evento": "dano_combate", "clave": f"t:dano{i}",
                 "op": "secuencia", "pasos": [ROBAR]}]}
            g.registrar_habilidades_de(a)
            a.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
        relleno(g, P0, Zone.CASTILLO, 10)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a1.uid, a2.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        ordenes = [e for e in g.elecciones
                   if "orden_disparadores_dano_combate" in str(e.parametro)]
        self.assertTrue(ordenes, [e.parametro for e in g.elecciones])
        responder(g)


if __name__ == "__main__":
    unittest.main()
