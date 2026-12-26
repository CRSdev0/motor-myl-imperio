"""Lote 109 de la edicion Dracula: #1187 ROMUALDITO.

Clausulas:
1. Al comienzo de la Vigilia propia, si no tienes (otros) Oros en Reserva,
   Destierra dos cartas del tope de un Castillo (a eleccion) y hasta una
   carta de un Cementerio (a eleccion).
2. Puede convertirse a si mismo en un Oro sin habilidad para prevenir que un
   Aliado sea Destruido, cambie de controlador o sea convertido por un efecto
   oponente (ranura `accion_prevenible` acotada con `verbos`).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula,
    colocar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.game import Game, GameError  # noqa: E402

P0, P1 = 0, 1
ROM = 1187
ALIADO = 1152
ORO_REAL = 1014


def def_limpia(g, tipo, coste=1):
    """Definicion de Dracula de ese tipo y coste que no esta en la mesa."""
    usadas = {c.def_id for p in g.state.jugadores for z in Zone
              for c in p.zona(z)}
    for d in g.db.by_type(tipo):
        if d.id not in usadas and d.coste_oro == coste:
            return d
    raise AssertionError(f"sin definicion limpia de {tipo}")


def talisman_fixture(g, dueno, programa):
    """Talisman de P1 que aplica ``programa`` a un Aliado (efecto oponente)."""
    d = def_limpia(g, CardType.TALISMAN)
    t = colocar_dracula(g, dueno, d.numero, Zone.MANO)
    g.habilidades[d.id] = {
        "nombre": "Fixture del lote 109",
        "resolucion_talisman": {
            "objetivos_declaracion": [{
                "clave": "carta", "clase": "carta", "zonas": ["en_juego"],
                "de": "cualquiera", "filtro": "aliado", "n": 1, "minimo": 1,
            }],
            "programa": programa,
        },
    }
    for _ in range(int(d.coste_oro or 0)):
        g.state.oro_de_prueba(dueno)
    return t


def acciones_de(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


def montar_vigilia(seed, *, otros_oros=0, castillos=(10, 10),
                   cementerios=(2, 2)):
    g = partida_dracula(seed)
    rom = colocar_dracula(g, P0, ROM, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(rom)
    for _ in range(otros_oros):
        colocar_dracula(g, P0, ORO_REAL, Zone.RESERVA_ORO)
    relleno_dracula(g, P0, Zone.CASTILLO, castillos[0])
    relleno_dracula(g, P1, Zone.CASTILLO, castillos[1])
    relleno_dracula(g, P0, Zone.CEMENTERIO, cementerios[0])
    relleno_dracula(g, P1, Zone.CEMENTERIO, cementerios[1])
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g, rom


def disparar_vigilia(g, *, opcion="propio", elegir=(), vaciar=False):
    g.state.tp = TP.INICIO_DE_VIGILIA
    g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
    responder_dracula(g, opcion=opcion, elegir=elegir, vaciar=vaciar)


def montar_respuesta(seed):
    g = partida_dracula(seed)
    rom = colocar_dracula(g, P0, ROM, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(rom)
    victima = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    return g, rom, victima


def abrir_efecto(g, victima, programa):
    t = talisman_fixture(g, P1, programa)
    g.aplicar(Action.jugar(t.uid, victima.uid))
    return t


def prevenir(g, rom, victima):
    acts = acciones_de(g, P0, rom.uid)
    if not acts:
        return False
    g.aplicar(acts[0])
    responder_dracula(g, elegir=[victima.uid])
    responder_dracula(g)
    return True


DESTRUIR = [{"v": "destruir", "params": {"carta": {"ref": "carta"}}}]
CONVERTIR = [{"v": "convertir", "params": {
    "carta": {"ref": "carta"}, "a": "oro", "sin_habilidad": True,
    "duracion": "permanente"}}]
GANAR_CONTROL = [{"v": "ganar_control", "params": {"carta": {"ref": "carta"}}}]
MODIFICAR_FUERZA = [{"v": "modificar_fuerza", "params": {
    "carta": {"ref": "carta"}, "n": 3, "signo": "pierde",
    "duracion": "permanente"}}]
PERDER_HABILIDAD = [{"v": "perder_habilidad", "params": {
    "carta": {"ref": "carta"}, "duracion": "fin_de_turno"}}]


class Romualdito1187(PlantillaDracula):
    # ------------------------------------------------------------------
    # Catalogo
    # ------------------------------------------------------------------
    def test_c1187_entrada_del_catalogo(self):
        e = self.assert_entrada(ROM, completo_carta=True)
        (trig,) = e["programa"]
        self.assertEqual((trig["evento"], trig["turno"]),
                         ("comienzo_vigilia", "ambos"))
        cond = trig["condiciones"][0]
        self.assertEqual(cond["zona"], "reserva_oro")
        self.assertTrue(cond["negar"])
        self.assertTrue(cond["excluir_fuente"])
        modos=trig["modos_declaracion"]
        self.assertEqual([o["id"] for o in modos], ["propio","rival"])
        for m,lado in zip(modos,("controlador","rival")):
            (ranura,)=m["objetivos_declaracion"]
            self.assertEqual((ranura["zonas"],ranura["de"],ranura["n"],ranura["minimo"]),
                             (["cementerio"],"cualquiera",1,0))
            castillo,cem=m["pasos"]
            self.assertEqual(castillo,{"v":"desterrar","params":{
                "n":2,"zonas":["tope_castillo"],"a":lado}})
            self.assertEqual(cem,{"v":"desterrar","params":{"carta":{"ref":ranura["clave"]}}})
        (act,) = e["activadas"]
        self.assertEqual(act["respuesta"], {"categoria": "prevenir"})
        (ranura,) = act["objetivos_declaracion"]
        self.assertEqual((ranura["clase"], ranura["de"], ranura["filtro"]),
                         ("accion_prevenible", "cualquiera", "aliado"))
        self.assertEqual(ranura["verbos"],
                         ["destruir", "convertir", "ganar_control",
                          "intercambiar_control"])
        self.assertEqual(act["coste"]["tipo"], "accion")
        self.assertEqual(act["coste"]["accion"], "convertir_oro_sin_habilidad")
        self.assertEqual(act["coste"]["fuente"], True)
        self.assertEqual(act["programa"], [{"v": "prevenir", "params": {"carta": {"ref": "aliado"}}}])

    # ------------------------------------------------------------------
    # Clausula 1: Vigilia
    # ------------------------------------------------------------------
    def test_c1187_vigilia_destierra_dos_del_castillo_propio_y_una_del_cementerio(self):
        g, rom = montar_vigilia(118701)
        cem_rival = list(g.state.jugadores[P1].cementerio)
        disparar_vigilia(g, opcion="propio", elegir=[cem_rival[0].uid])
        self.assertEqual(len(g.state.jugadores[P0].castillo), 8)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 1)
        self.assertIn(cem_rival[0].uid,
                      [c.uid for c in g.state.jugadores[P1].destierro])

    def test_c1187_vigilia_destierra_del_castillo_rival(self):
        g, rom = montar_vigilia(118702)
        disparar_vigilia(g, opcion="rival", vaciar=True)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 10)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 8)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)

    def test_c1187_vigilia_con_otro_oro_no_dispara(self):
        g, rom = montar_vigilia(118703, otros_oros=1)
        disparar_vigilia(g, opcion="propio")
        self.assertEqual(len(g.state.jugadores[P0].castillo), 10)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)
        self.assertEqual(g.state.jugadores[P0].destierro, [])

    def test_c1187_vigilia_excluye_la_propia_fuente(self):
        # Solo Romualdito en la Reserva: el `excluir_fuente` hace que la
        # condicion «no tienes Oros» se cumpla.
        g, rom = montar_vigilia(118704)
        self.assertEqual([c.uid for c in
                          g.state.jugadores[P0].reserva_oro], [rom.uid])
        disparar_vigilia(g, opcion="propio", vaciar=True)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 8)

    def test_c1187_vigilia_hasta_una_del_cementerio_puede_elegir_cero(self):
        g, rom = montar_vigilia(118705)
        disparar_vigilia(g, opcion="propio", vaciar=True)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 8)
        # Solo las dos del tope del Castillo; ningun Cementerio se toca.
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)
        self.assertEqual(g.state.jugadores[P1].destierro, [])
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 2)

    def test_c1187_vigilia_sin_cartas_en_los_cementerios_no_rompe(self):
        g, rom = montar_vigilia(118706, cementerios=(0, 0))
        disparar_vigilia(g, opcion="propio", vaciar=True)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 8)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)

    # ------------------------------------------------------------------
    # Clausula 2: prevencion
    # ------------------------------------------------------------------
    def test_c1187_respuesta_destruir_previene_y_se_convierte(self):
        g, rom, victima = montar_respuesta(118711)
        abrir_efecto(g, victima, DESTRUIR)
        self.assertTrue(prevenir(g, rom, victima))
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertIs(rom.zona, Zone.RESERVA_ORO)
        self.assertTrue(C.silenciada(g, rom))
        self.assertEqual(
            len([e for e in g.state.log.events
                 if getattr(e, "tipo", "") == "accion_prevenida"]), 1)

    def test_c1187_respuesta_convertir_previene(self):
        g, rom, victima = montar_respuesta(118712)
        abrir_efecto(g, victima, CONVERTIR)
        self.assertTrue(prevenir(g, rom, victima))
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ALIADO)

    def test_c1187_respuesta_cambio_de_control_previene(self):
        g, rom, victima = montar_respuesta(118713)
        abrir_efecto(g, victima, GANAR_CONTROL)
        self.assertTrue(prevenir(g, rom, victima))
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(victima.controller, P0)

    def test_c1187_no_se_ofrece_ante_modificar_fuerza(self):
        g, rom, victima = montar_respuesta(118714)
        abrir_efecto(g, victima, MODIFICAR_FUERZA)
        self.assertFalse(acciones_de(g, P0, rom.uid))

    def test_c1187_no_se_ofrece_ante_perder_habilidad(self):
        g, rom, victima = montar_respuesta(118715)
        abrir_efecto(g, victima, PERDER_HABILIDAD)
        self.assertFalse(acciones_de(g, P0, rom.uid))

    def test_c1187_no_se_ofrece_ante_un_efecto_propio(self):
        g, rom, victima = montar_respuesta(118716)
        # P0 es quien controla el efecto: la respuesta solo cubre al oponente.
        t = talisman_fixture(g, P0, DESTRUIR)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.aplicar(Action.jugar(t.uid, victima.uid))
        self.assertFalse(acciones_de(g, P0, rom.uid))
        responder_dracula(g)

    def test_c1187_no_se_ofrece_desde_la_mano(self):
        g = partida_dracula(118717)
        rom = colocar_dracula(g, P0, ROM, Zone.MANO)
        g.registrar_habilidades_de(rom)
        victima = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        abrir_efecto(g, victima, DESTRUIR)
        self.assertFalse(acciones_de(g, P0, rom.uid))
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1187_tras_usarse_no_activa_ni_dispara(self):
        g, rom, victima = montar_respuesta(118718)
        abrir_efecto(g, victima, DESTRUIR)
        self.assertTrue(prevenir(g, rom, victima))
        self.assertEqual(activaciones_dracula(g, rom, P0), [])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        self.assertEqual(g.elecciones, [])

    # ------------------------------------------------------------------
    # Nucleo nuevo: `verbos` de la ranura `accion_prevenible`
    # ------------------------------------------------------------------
    def test_c1187_el_motor_reconoce_los_verbos_de_cambio_de_control(self):
        self.assertIn("ganar_control", Game._VERBOS_AFECTAN_CARTA)
        self.assertIn("intercambiar_control", Game._VERBOS_AFECTAN_CARTA)
        self.assertIn("verbos", Game._CAMPOS_RANURA_PREVENIBLE)

    def test_c1187_verbos_debe_ser_lista_no_vacia_de_verbos_conocidos(self):
        g = partida_dracula(118719)
        base = {
            "clave": "aliado", "clase": "accion_prevenible", "de": "cualquiera",
            "filtro": "aliado", "n": 1,
        }
        for verbos in ([], "destruir", ["no_existe"], [1], None):
            with self.subTest(verbos=verbos):
                r = dict(base)
                if verbos is not None:
                    r["verbos"] = verbos
                if verbos is None:
                    # Sin `verbos` la ranura sigue normalizando como siempre.
                    (ok,) = [g._normalizar_ranura_prevenible(
                        r, 0, "aliado", {"categoria": "prevenir"})]
                    self.assertIsNone(ok["verbos"])
                    continue
                with self.assertRaises(GameError):
                    g._normalizar_ranura_prevenible(
                        r, 0, "aliado", {"categoria": "prevenir"})

    def test_c1187_verbos_acota_la_oferta_frente_a_destruir(self):
        # El mismo efecto de `modificar_fuerza` no se ofrece, pero el de
        # `destruir` si: la lista `verbos` es selectiva, no un veto global.
        g, rom, victima = montar_respuesta(118720)
        abrir_efecto(g, victima, MODIFICAR_FUERZA)
        self.assertFalse(acciones_de(g, P0, rom.uid))
        responder_dracula(g)
        abrir_efecto(g, victima, DESTRUIR)
        self.assertTrue(acciones_de(g, P0, rom.uid))


if __name__ == "__main__":
    unittest.main()
