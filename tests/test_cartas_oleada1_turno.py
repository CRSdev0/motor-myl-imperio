"""F4 oleada 1 (turno / limites / zonas): #072 Remiel y #257 Carcosa.

Un test por clausula (``test_cNNN_*``). Las cartas usan el catalogo real
(``datos/programas/oleada1_turno.json``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de, definicion_libre, entrada_de,
    eventos, jugar_desde_mano, partida, relleno, uids,
)


def responder(g, elegir=None, opcion=None, limite=12):
    """Contesta elecciones pendientes: `elegir` = {uid preferidos}."""
    elegir = set(elegir or ())
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            clave = opcion if opcion in e.opciones else e.opciones[0]
            g.aplicar(Action.elegir_opcion(clave))
        elif e.tipo.value == "orden":
            g.aplicar(Action.elegir_orden(
                [c for c in e.candidatos if c not in e.eleccion_uids][0]))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            pref = [u for u in e.candidatos if u in elegir][:e.maximo]
            if len(pref) < e.minimo:
                pref = list(e.candidatos[:e.minimo])
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


def def_de_id(def_id):
    from plantilla_cartas import DB
    return DB.get(def_id)


def montar_turno(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 14)
    return g


class Remiel072(PlantillaCartas):
    def test_c072_entrada_del_catalogo(self):
        e = self.assert_entrada(72, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["ataque", "descarte"])
        self.assertIs(e["programa"][1]["una_vez_por_turno"], True)

    def test_c072_furia(self):
        g = montar_turno(1)
        r = colocar(g, 0, 72, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_con_furia(r))

    def test_c072_imbloqueable(self):
        g = montar_turno(2)
        r = colocar(g, 0, 72, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_imbloqueable(r))

    def test_c072_ataque_el_oponente_descarta_una_carta(self):
        g = montar_turno(3)
        r = colocar(g, 0, 72, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(r)
        mano = relleno(g, 1, Zone.MANO, 3)
        g.disparar_ataque(r)
        e = g.elecciones[0]
        self.assertEqual(e.jugador, 1)                  # elige el oponente
        g.aplicar(Action.elegir_cartas((mano[1].uid,)))
        self.assertIs(mano[1].zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].mano), 2)

    # ECL-012 Q6: «busca en tu Castillo o Cementerio un Aliado y un Arma» es UNA
    # sola busqueda en UNA zona elegida (Castillo o Cementerio) para las dos
    # cartas; no se pueden combinar zonas ('y/o' si lo permitiria).
    def _remiel_listo(self, seed, castillo=(), cementerio=()):
        """Remiel en juego; Castillo/Cementerio propios con las cartas dadas.

        Cada zona es una tupla de ``"A"`` (Aliado sin programa) o numeros de
        Arma (187, 188). Las listas devueltas conservan ese orden.
        """
        g = montar_turno(seed)
        g.state.jugadores[0].castillo.clear()
        relleno(g, 0, Zone.CASTILLO, 6)            # fondo de Aliados
        r = colocar(g, 0, 72, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(r)
        # Aliados de relleno distintos para cada zona.
        usados = []

        def poner(zona, spec):
            if spec == "A":
                c = relleno(g, 0, zona, 1, excluir_numeros=usados)[0]
                usados.append(int(def_de_id(c.def_id).numero))
                return c
            return colocar(g, 0, spec, zona)

        cs = [poner(Zone.CASTILLO, n) for n in castillo]
        ct = [poner(Zone.CEMENTERIO, n) for n in cementerio]
        return g, cs, ct

    def _descartar(self, g):
        mano = relleno(g, 1, Zone.MANO, 2)
        g.descartar_varias(1, [mano[0]], origen="efecto")

    def test_c072_descarte_una_sola_busqueda_en_una_zona_elegida_castillo(self):
        g, (al_c, ar_c), (al_t, ar_t) = self._remiel_listo(
            4, castillo=("A", 187), cementerio=("A", 188))
        self._descartar(g)
        o = g.elecciones[0]
        self.assertEqual(o.tipo.value, "opcion")
        self.assertEqual(set(o.opciones), {"castillo_propio", "cementerio_propio"})
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        e = g.elecciones[0]
        # Solo se ofrecen cartas del Castillo: no se combinan zonas.
        self.assertTrue({al_c.uid, ar_c.uid} <= set(e.candidatos))
        self.assertFalse({al_t.uid, ar_t.uid} & set(e.candidatos))
        g.aplicar(Action.elegir_cartas((al_c.uid, ar_c.uid)))
        self.assertFalse(g.elecciones)
        self.assertIs(al_c.zona, Zone.MANO)
        self.assertIs(ar_c.zona, Zone.MANO)
        self.assertIs(al_t.zona, Zone.CEMENTERIO)
        self.assertIs(ar_t.zona, Zone.CEMENTERIO)
        # CP-045: una aplicacion efectiva, solo auditoria.
        cp045 = [x for x in eventos(g, "criterio_provisional_aplicado")
                 if x.datos.get("criterio") == "CP-045"]
        self.assertEqual(len(cp045), 1)
        self.assertIs(cp045[0].datos.get("solo_auditoria"), True)
        # UNA busqueda: un solo resultado y un solo barajado del Castillo.
        self.assertEqual(len(eventos(g, "buscar_resuelto")), 1)
        self.assertEqual(
            len([x for x in eventos(g, "barajar_castillo") if x.jugador == 0
                 and x.datos.get("razon") == "buscar"]), 1)

    def test_c072_descarte_una_sola_busqueda_en_una_zona_elegida_cementerio(self):
        g, (al_c, ar_c), (al_t, ar_t) = self._remiel_listo(
            5, castillo=("A", 187), cementerio=("A", 188))
        self._descartar(g)
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos) & {al_c.uid, ar_c.uid}, set())
        self.assertEqual(e.minimo, 2)               # zona publica: obligatoria
        g.aplicar(Action.elegir_cartas((al_t.uid, ar_t.uid)))
        self.assertIs(al_t.zona, Zone.MANO)
        self.assertIs(ar_t.zona, Zone.MANO)
        self.assertIs(al_c.zona, Zone.CASTILLO)
        self.assertIs(ar_c.zona, Zone.CASTILLO)

    def test_c072_descarte_a_lo_sumo_un_aliado_y_un_arma(self):
        # Dos Aliados y ninguna Arma: solo uno (en la medida de lo posible).
        g, _, (al1, al2) = self._remiel_listo(6, cementerio=("A", "A"))
        self._descartar(g)
        g.aplicar(Action.elegir_opcion("cementerio_propio"))
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 1))
        g.aplicar(Action.elegir_cartas((al1.uid,)))
        self.assertIs(al1.zona, Zone.MANO)
        self.assertIs(al2.zona, Zone.CEMENTERIO)

    def test_c072_descarte_en_el_castillo_puede_fallar_y_baraja(self):
        g, (al_c, ar_c), _ = self._remiel_listo(7, castillo=("A", 187))
        self._descartar(g)
        # Cementerio sin candidatas: el origen publico se poda (ECL-011 P5,
        # integrado con CP-045) y el Castillo queda como unico origen, sin
        # eleccion de opcion.
        self.assertEqual(g.elecciones[0].tipo.name, "CARTAS")
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(al_c.zona, Zone.CASTILLO)
        self.assertIs(ar_c.zona, Zone.CASTILLO)
        self.assertEqual(
            len([x for x in eventos(g, "barajar_castillo") if x.jugador == 0
                 and x.datos.get("razon") == "buscar"]), 1)

    def test_c072_descarte_una_vez_por_turno(self):
        g, (al_c, ar_c), _ = self._remiel_listo(8, castillo=("A", 187))
        mano = relleno(g, 1, Zone.MANO, 3)
        g.descartar_varias(1, [mano[0]], origen="efecto")
        responder(g, {al_c.uid, ar_c.uid}, "castillo_propio")
        self.assertIs(al_c.zona, Zone.MANO)
        self.assertIs(ar_c.zona, Zone.MANO)
        # Segundo descarte en el mismo turno: no vuelve a disparar.
        otro = relleno(g, 0, Zone.CASTILLO, 1)[0]
        g.descartar_varias(1, [mano[1]], origen="efecto")
        self.assertFalse(g.elecciones)
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(g, "descarte_limite")), 1)
        # Turno siguiente: vuelve a estar disponible.
        g.state.turno += 2
        g.descartar_varias(1, [mano[2]], origen="efecto")
        self.assertTrue(g.elecciones)

    def test_c072_descarte_dispara_con_descartes_de_cualquier_jugador(self):
        g, (al_c, ar_c), _ = self._remiel_listo(9, castillo=("A", 187))
        propia = relleno(g, 0, Zone.MANO, 1)[0]
        g.descartar_varias(0, [propia], origen="efecto")
        responder(g, {al_c.uid, ar_c.uid}, "castillo_propio")
        self.assertIs(al_c.zona, Zone.MANO)
        self.assertIs(ar_c.zona, Zone.MANO)


class Carcosa257(PlantillaCartas):
    def test_c257_entrada_del_catalogo(self):
        e = self.assert_entrada(257, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_turno", "comienzo_turno", "salida"])

    def _jugar(self, g):
        c = colocar(g, 0, 257, Zone.MANO)
        jugar_desde_mano(g, c)
        # El Oro de prueba (def_id -1) no tiene definicion: los filtros de
        # Desterrar no pueden leerlo. Se retira una vez pagado el coste.
        for p in g.state.jugadores:
            for z in Zone:
                for x in [x for x in p.zona(z) if x.def_id < 0]:
                    p.zona(z).remove(x)
        return c

    def test_c257_etb_modo_destierra_carta_que_no_sea_oro(self):
        g = montar_turno(6)
        # Usa una impresion real; el centinela virtual se retiraba al jugar
        # y ya no es candidato junto al Talisman de la otra rama.
        d = definicion_libre(g, CardType.ALIADO, coste=1)
        objetivo = colocar(g, 1, d.numero, Zone.LINEA_DEFENSA)
        oro = relleno(g, 1, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        # Para probar un selector de dos modos debe existir un Talisman en Mano.
        colocar(g, 1, 18, Zone.MANO)
        robo = len(g.state.jugadores[0].mano)
        self._jugar(g)
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        # Escoge el modo (Paso A) y despues la carta.
        e = g.elecciones[0]
        self.assertEqual(set(e.opciones), {"desterrar_no_oro",
                                           "mirar_mano_y_desterrar_talisman"})
        g.aplicar(Action.elegir_opcion("desterrar_no_oro"))
        responder(g, {objetivo.uid})
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].mano), robo + 1)  # Roba una

    def test_c257_etb_modo_mira_la_mano_y_destierra_un_talisman(self):
        g = montar_turno(7)
        tal = colocar(g, 1, 18, Zone.MANO)               # Talisman
        ali = relleno(g, 1, Zone.MANO, 2)
        robo = len(g.state.jugadores[0].mano)
        self._jugar(g)
        g.aplicar(Action.elegir_opcion("mirar_mano_y_desterrar_talisman"))
        responder(g, {tal.uid})
        self.assertIs(tal.zona, Zone.DESTIERRO)
        self.assertTrue(all(a.zona is Zone.MANO for a in ali))
        self.assertEqual(len(g.state.jugadores[0].mano), robo + 1)

    def test_c257_etb_la_eleccion_del_talisman_es_del_controlador(self):
        g = montar_turno(8)
        t1 = colocar(g, 1, 18, Zone.MANO)
        t2 = colocar(g, 1, 20, Zone.MANO)
        self._jugar(g)
        g.aplicar(Action.elegir_opcion("mirar_mano_y_desterrar_talisman"))
        e = g.elecciones[0]
        self.assertEqual(e.jugador, 0)
        self.assertEqual(set(e.candidatos), {t1.uid, t2.uid})

    def test_c257_comienzo_del_turno_oponente_repite_el_efecto(self):
        g = montar_turno(9)
        c = colocar(g, 0, 257, Zone.LINEA_APOYO)
        objetivo = colocar(g, 1, -1, Zone.LINEA_DEFENSA)
        robo = len(g.state.jugadores[0].mano)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()                       # termina J0, empieza J1
        self.assertEqual(g.state.turno_de, 1)
        g.aplicar(Action.elegir_opcion("desterrar_no_oro"))
        responder(g, {objetivo.uid})
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), robo + 2)  # fase + efecto
        self.assertIsNotNone(c)

    def test_c257_comienzo_de_tu_turno_el_oponente_bota_cuatro(self):
        g = montar_turno(10)
        colocar(g, 0, 257, Zone.LINEA_APOYO)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.INICIO_FASE_FINAL
        antes = len(g.state.jugadores[1].castillo)
        g.auto_avanzar()                       # empieza el turno de J0
        self.assertEqual(g.state.turno_de, 0)
        self.assertEqual(len(g.state.jugadores[1].castillo), antes - 1 - 4)

    def test_c257_no_bota_en_el_turno_del_oponente(self):
        g = montar_turno(11)
        colocar(g, 0, 257, Zone.LINEA_APOYO)
        antes = len(g.state.jugadores[1].castillo)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()                       # empieza J1: solo su clausula 1
        self.assertEqual(len(g.state.jugadores[1].castillo), antes)

    def test_c257_al_salir_del_juego_el_oponente_bota_cuatro(self):
        g = montar_turno(12)
        c = colocar(g, 0, 257, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(c)
        antes = len(g.state.jugadores[1].castillo)
        from myl.engine.efectos import destruir
        destruir(g, 1, carta=c.uid)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].castillo), antes - 4)


if __name__ == "__main__":
    unittest.main()
