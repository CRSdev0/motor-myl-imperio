"""F4 D.MOSTRAR / D.RESP: #301 Escritura Sagrada (Oro).

Texto (BD, `CardDb`):
«Cuando entra en juego, juega mostrando las primeras dos cartas de tu Castillo
y puedes jugar cartas de coste 1 o más de ahí pagando su coste, por el turno.
Si muestras Oros, puedes ponerlos en el fondo de tu Castillo.
Puedes subirlo a tu mano o convertirlo en un Oro sin habilidad para prevenir
recibir daño.»

Un test por cláusula:

* entrada del catálogo con el texto EXACTO de la base;
* el ETB revela públicamente las DOS primeras cartas del Castillo propio sin
  moverlas ni barajar;
* esas cartas se pueden jugar desde el Castillo pagando su coste durante el
  turno (`Action.jugar(..., via_castillo=True)`), y no las de coste 0;
* los Oros mostrados se pueden poner (opcional, 0..N) en el fondo del Castillo;
* activada de RESPUESTA con dos modos: subir esta carta a la Mano o convertirla
  en un Oro sin habilidad, y en ambos casos prevenir el próximo daño recibido;
* la activada solo se ofrece en el Paso D de un daño de combate del oponente
  (no fuera de ventana, no contra un efecto propio);
* el permiso caduca al terminar el turno y sin Castillo no hay permiso.

Interpretación de IA (EDE), no ruling oficial. Las decisiones conservadoras
están registradas en `AMBIGUEDADES_Y_DEFAULTS.md` (AMB-128).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, TP, Zone, colocar,
    def_de, definicion_libre, eventos, partida,
    poner_oro_en_reserva, relleno,
)

from myl.engine import GameError  # noqa: E402
from myl.engine.actions import ActionType  # noqa: E402

P0, P1 = 0, 1
ESCRITURA = 301

ACTIVADA_SUBIR = "activada:escritura_sagrada_subir_para_prevenir"
ACTIVADA_CONVERTIR = "activada:escritura_sagrada_convertir_para_prevenir"


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def montar(seed: int, *, castillo=10) -> object:
    """Partida real, turno de P0 en Vigilia Libre, Castillo en los dos lados."""
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    if castillo:
        relleno(g, P0, Zone.CASTILLO, castillo)
        relleno(g, P1, Zone.CASTILLO, castillo)
    return g


def al_tope(g, jugador: int, cartas) -> list:
    """Mueve ``cartas`` al tope del Castillo conservando su orden."""
    p = g.state.jugadores[jugador]
    for c in cartas:
        p.castillo.remove(c)
    for c in reversed(list(cartas)):
        p.castillo.appendleft(c)
    return list(cartas)


def poner_en(g, jugador: int, tipo, zona=Zone.CASTILLO, **kw):
    d = definicion_libre(g, tipo, **kw)
    return colocar(g, jugador, d.numero, zona)


def entrar_escritura(g, jugador: int = P0):
    """Pone el Oro #301 desde la Mano por la ruta real (dispara su ETB)."""
    escritura = colocar(g, jugador, ESCRITURA, Zone.MANO)
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = g.rival(jugador)
    g.state.tp = TP.VIGILIA_LIBRE
    poner_oro_en_reserva(g, escritura)
    return escritura


def resolver_elecciones(g, limite: int = 30) -> None:
    """Resuelve elecciones y ventanas de respuesta sin responder."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
    raise AssertionError("eleccion sin terminar")


def abrir_ventana_dano(g, atacante: int = P0):
    """Recorre la Batalla hasta la ventana de evento del daño de combate.

    Devuelve (marco, defensor). Sin bloqueos y con dos cesiones en la Guerra.
    """
    defensor = g.rival(atacante)
    g.state.turno_de = g.state.activo = atacante
    g.state.inactivo = defensor
    g.state.tp = TP.DECLARAR_ATAQUE
    aliado = poner_en(g, atacante, CardType.ALIADO, Zone.LINEA_DEFENSA,
                      coste_min=1)
    g._declarar_ataque([aliado.uid])
    g._resolver_no_decision(TP.INICIO_GUERRA_TALISMANES)
    g.aplicar(Action.pasar())
    g.aplicar(Action.pasar())
    g._resolver_no_decision(TP.INICIO_ASIGNACION_DANO)
    g._resolver_no_decision(TP.ASIGNACION_DANO)
    if not g.elecciones:
        raise AssertionError("no se abrió la ventana de daño de combate")
    marco = g._marco_por_id(g.elecciones[0].marco)
    return marco, defensor


def activadas_de(g, carta, jugador: int, marco) -> list:
    return [a for a in g.respuestas_legales(jugador, marco)
            if a.uid == carta.uid]


def activada_modo(g, carta, jugador: int, marco, indice: int):
    acts = [a for a in activadas_de(g, carta, jugador, marco)
            if a.objetivo == indice]
    return acts[0] if acts else None


class EscrituraSagrada301(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catálogo
    # ------------------------------------------------------------------
    def test_c301_entrada_del_catalogo(self):
        # Pendiente de decisi?n del usuario: el permiso temporal de jugar
        # desde el Castillo sigue AMB-128, sin canonizar.
        e = self.assert_entrada(ESCRITURA, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        self.assertEqual(e["texto"], def_de(ESCRITURA).habilidad)
        self.assertIn("juega mostrando las primeras dos cartas", e["texto"])
        self.assertEqual(def_de(ESCRITURA).tipo, CardType.ORO)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["v"], "revelar_jugable")
        self.assertEqual(etb["params"]["n"], 2)
        self.assertEqual(etb["params"]["de"], "propio")
        self.assertEqual(etb["params"]["coste_min"], 1)
        self.assertIs(etb["params"]["oros_al_fondo"], True)
        claves = [a["clave"] for a in e["activadas"]]
        self.assertEqual(claves, [ACTIVADA_SUBIR, ACTIVADA_CONVERTIR])
        for act in e["activadas"]:
            self.assertEqual(act["respuesta"],
                             {"categoria": "prevenir", "evento": "dano_combate"})

    # ------------------------------------------------------------------
    # ETB: revela las DOS primeras del Castillo propio
    # ------------------------------------------------------------------
    def test_c301_etb_muestra_las_dos_primeras(self):
        g = montar(30101, castillo=0)
        a = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        b = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        c = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, [a, b, c])
        escritura = entrar_escritura(g)
        reveladas = [e.datos["uid"] for e in eventos(g, "mostrar_carta")]
        self.assertEqual(reveladas, [a.uid, b.uid])
        self.assertNotIn(c.uid, reveladas)
        # Las reveladas SIGUEN en el Castillo y no se baraja: no es Mostrar.
        self.assertEqual([x.uid for x in g.state.jugadores[P0].castillo],
                         [a.uid, b.uid, c.uid])
        self.assertFalse(eventos(g, "barajar_castillo"))
        self.assertIs(escritura.zona, Zone.RESERVA_ORO)
        permiso = [p for p in g.state.permisos_jugar_castillo
                   if p["uid"] == a.uid]
        self.assertEqual(len(permiso), 1)
        self.assertEqual(permiso[0]["turno"], g.state.turno)

    def test_c301_etb_sin_castillo_no_hay_permiso(self):
        g = montar(30102, castillo=0)
        escritura = entrar_escritura(g)
        self.assertEqual(eventos(g, "mostrar_carta"), [])
        self.assertEqual(g.state.permisos_jugar_castillo, [])
        self.assertIs(escritura.zona, Zone.RESERVA_ORO)

    # ------------------------------------------------------------------
    # Jugar las cartas reveladas pagando su coste
    # ------------------------------------------------------------------
    def test_c301_puede_jugar_de_ahi_pagando_su_coste(self):
        g = montar(30103, castillo=0)
        d = definicion_libre(g, CardType.ALIADO, coste_min=1)
        aliado = colocar(g, P0, d.numero, Zone.CASTILLO)
        otro = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, [aliado, otro])
        entrar_escritura(g)
        g.state.tp = TP.VIGILIA_LIBRE
        coste = g.coste_efectivo(aliado)
        self.assertGreaterEqual(coste, 1)
        for _ in range(coste):
            g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P0) if a.uid == aliado.uid]
        self.assertEqual(len(acts), 1)
        self.assertIs(acts[0].tipo, ActionType.JUGAR_CARTA)
        self.assertTrue(acts[0].via_castillo)
        g.aplicar(acts[0])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        # Se pagó su coste con Oro físico (los Oro de prueba van a Pagado).
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), coste)
        declarada = eventos(g, "jugada_declarada")[-1]
        self.assertIs(declarada.datos.get("desde_castillo"), True)
        self.assertEqual(declarada.datos["origen"], Zone.CASTILLO.value)

    def test_c301_el_permiso_sobrevive_al_paso_a_de_un_talisman_con_modos(self):
        """Regresión semilla 1310: la reentrada del modo no perdía la vía.

        #098 Clamor de los Justos es un Talismán con ``modos_declaracion`` y
        ``elige``; al jugarlo desde el Castillo por el permiso de #301, el
        Paso A reentraba en ``_jugar_carta`` sin ``via_castillo`` y rechazaba
        una jugada que el motor acababa de ofrecer.
        """
        g = montar(301031, castillo=0)
        caballero = next(d for d in DB.all()
                         if d.tipo is CardType.ALIADO
                         and d.raza.casefold() == "caballero")
        colocar(g, P0, caballero.numero, Zone.LINEA_DEFENSA)
        talisman = colocar(g, P0, 98, Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 1)
        al_tope(g, P0, [talisman])
        entrar_escritura(g)
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(6):
            g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P0) if a.uid == talisman.uid]
        self.assertEqual(len(acts), 1)
        self.assertTrue(acts[0].via_castillo)
        g.aplicar(acts[0])
        resolver_elecciones(g)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        declarada = [e for e in eventos(g, "jugada_declarada")
                     if e.datos.get("carta") == talisman.uid]
        self.assertTrue(declarada)
        self.assertIs(declarada[-1].datos.get("desde_castillo"), True)

    def test_c301_no_puede_jugar_las_de_coste_0(self):
        g = montar(30104, castillo=0)
        gratis = poner_en(g, P0, CardType.ALIADO, coste=0)
        oro = poner_en(g, P0, CardType.ORO)
        al_tope(g, P0, [gratis, oro])
        entrar_escritura(g)
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        ofrecidas = {a.uid for a in g.acciones_legales(P0)}
        self.assertNotIn(gratis.uid, ofrecidas)
        self.assertNotIn(oro.uid, ofrecidas)
        # Nada de lo revelado se habilita: no queda permiso de coste 0.
        self.assertEqual(
            [p["uid"] for p in g.state.permisos_jugar_castillo], [])

    def test_c301_permiso_caduca_al_terminar_el_turno(self):
        g = montar(30105, castillo=0)
        aliado = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        relleno(g, P0, Zone.CASTILLO, 2)
        al_tope(g, P0, [aliado])
        entrar_escritura(g)
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        self.assertIn(aliado.uid, {a.uid for a in g.acciones_legales(P0)})
        # El turno avanza: el permiso era «por el turno».
        g.state.turno += 1
        self.assertNotIn(aliado.uid, {a.uid for a in g.acciones_legales(P0)})
        with self.assertRaises(GameError):
            g._jugar_carta(P0, aliado.uid, None, via_castillo=True)

    def test_c301_el_permiso_es_dinamico_al_cambiar_el_tope(self):
        # E.ESCRITURA: las dos primeras INTERACTUABLES se muestran durante el
        # turno; al jugar una, la siguiente entra en el tope jugable.
        g = montar(301051, castillo=0)
        a = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        b = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        c = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, [a, b, c])
        entrar_escritura(g)
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(6):
            g.state.oro_de_prueba(P0)
        acts = [x for x in g.acciones_legales(P0) if x.uid == a.uid]
        self.assertTrue(acts)
        self.assertTrue(acts[0].via_castillo)
        g.aplicar(acts[0])
        resolver_elecciones(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        # C no estaba en el tope inicial; ahora si.
        self.assertIn(c.uid, {x.uid for x in g.acciones_legales(P0)})
        reveladas = [e.datos["uid"] for e in eventos(g, "mostrar_carta")]
        self.assertIn(c.uid, reveladas)

    def test_c301_al_terminar_el_turno_se_baraja_el_castillo(self):
        g = montar(301052, castillo=0)
        aliado = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        relleno(g, P0, Zone.CASTILLO, 4)
        al_tope(g, P0, [aliado])
        entrar_escritura(g)
        self.assertEqual(len(g.state.castillos_abiertos), 1)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.state.castillos_abiertos, [])
        self.assertTrue([e for e in eventos(g, "barajar_castillo")
                         if e.datos.get("razon")
                         == "escritura_sagrada_fin_turno"])

    def test_c301_un_oro_nuevo_en_el_tope_ofrece_el_fondo(self):
        g = montar(301053, castillo=0)
        a = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        b = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        oro = poner_en(g, P0, CardType.ORO)
        d = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, [a, b, oro, d])
        entrar_escritura(g)
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(6):
            g.state.oro_de_prueba(P0)
        acts = [x for x in g.acciones_legales(P0) if x.uid == a.uid]
        g.aplicar(acts[0])
        # El nuevo tope es b + oro: se abre la opcion de mandar el Oro al fondo.
        elecciones = [e for e in g.elecciones
                      if e.clave.startswith("revelar_jugable:oros_al_fondo")]
        self.assertTrue(elecciones)
        self.assertIn(oro.uid, elecciones[0].candidatos)

    # ------------------------------------------------------------------
    # Oros mostrados al fondo del Castillo
    # ------------------------------------------------------------------
    def test_c301_oros_mostrados_van_al_fondo(self):
        g = montar(30106, castillo=0)
        oro = poner_en(g, P0, CardType.ORO)
        aliado = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        tercero = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, [oro, aliado, tercero])
        entrar_escritura(g)
        self.assertTrue(g.elecciones)
        e = g.elecciones[0]
        self.assertEqual(e.clave, "revelar_jugable:oros_al_fondo:0:2")
        self.assertEqual(tuple(e.candidatos), (oro.uid,))
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas((oro.uid,)))
        self.assertEqual([x.uid for x in g.state.jugadores[P0].castillo],
                         [aliado.uid, tercero.uid, oro.uid])
        self.assertTrue(eventos(g, "castillo_al_fondo"))

    def test_c301_oros_mostrados_pueden_quedarse(self):
        g = montar(30107, castillo=0)
        oro = poner_en(g, P0, CardType.ORO)
        aliado = poner_en(g, P0, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, [oro, aliado])
        entrar_escritura(g)
        # «puedes»: elegir ninguno es legal y conserva el orden.
        g.aplicar(Action.elegir_cartas(()))
        self.assertEqual([x.uid for x in g.state.jugadores[P0].castillo],
                         [oro.uid, aliado.uid])
        self.assertFalse(eventos(g, "castillo_al_fondo"))

    # ------------------------------------------------------------------
    # Activada de respuesta: subir a la Mano o convertir en Oro sin habilidad
    # ------------------------------------------------------------------
    def test_c301_puede_subirlo_a_la_mano_para_prevenir(self):
        g = montar(30108)
        escritura = colocar(g, P1, ESCRITURA, Zone.RESERVA_ORO)
        marco, defensor = abrir_ventana_dano(g, atacante=P0)
        self.assertEqual(defensor, P1)
        acts = activadas_de(g, escritura, P1, marco)
        self.assertEqual({a.objetivo for a in acts}, {0, 1})
        claves = [d["clave"] for d in g._activadas_de(escritura)]
        self.assertEqual(claves, [ACTIVADA_SUBIR, ACTIVADA_CONVERTIR])
        antes = len(g.state.jugadores[P1].castillo)
        g.aplicar(activada_modo(g, escritura, P1, marco, 0))
        self.assertIs(escritura.zona, Zone.MANO)
        self.assertTrue(g.state.jugadores[P1].escudos_dano or
                        eventos(g, "dano_prevenido_por_escudo"))
        while g.elecciones:
            g.aplicar(Action.no_responder())
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        self.assertTrue(eventos(g, "dano_prevenido_por_escudo"))

    def test_c301_puede_convertirlo_en_oro_sin_habilidad_para_prevenir(self):
        g = montar(30109)
        escritura = colocar(g, P1, ESCRITURA, Zone.ORO_PAGADO)
        marco, _defensor = abrir_ventana_dano(g, atacante=P0)
        antes = len(g.state.jugadores[P1].castillo)
        g.aplicar(activada_modo(g, escritura, P1, marco, 1))
        # Sigue en juego, convertido en Oro sin habilidad.
        self.assertIs(escritura.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.definicion_efectiva(escritura).habilidad, "")
        while g.elecciones:
            g.aplicar(Action.no_responder())
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        self.assertTrue(eventos(g, "dano_prevenido_por_escudo"))
        # Ya sin habilidad: el motor no vuelve a ofrecer la activada.
        puede, motivo = g.puede_activar_habilidad(escritura, ACTIVADA_SUBIR)
        self.assertFalse(puede)
        self.assertIn("pierde su habilidad", motivo)

    # ------------------------------------------------------------------
    # Restricciones de ventana
    # ------------------------------------------------------------------
    def test_c301_activada_solo_se_ofrece_en_la_ventana_de_dano(self):
        g = montar(30110)
        escritura = colocar(g, P1, ESCRITURA, Zone.RESERVA_ORO)
        # En Vigilia Libre no es una acción normal: su declaración es de
        # respuesta y solo vale en el Paso D.
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse([a for a in g.acciones_legales(P1)
                          if a.uid == escritura.uid])
        # En la ventana del daño sí.
        marco, _ = abrir_ventana_dano(g, atacante=P0)
        self.assertTrue(activadas_de(g, escritura, P1, marco))

    def test_c301_no_responde_a_un_dano_propio(self):
        g = montar(30111)
        g.modo_ventana_respuesta = "siempre"
        # La misma Escritura controlada por el ATACANTE: el daño de combate lo
        # causa él y lo recibe el rival; desde el lado que no lo recibe no hay
        # nada que prevenir, así que la respuesta no se ofrece.
        escritura = colocar(g, P0, ESCRITURA, Zone.RESERVA_ORO)
        marco, _ = abrir_ventana_dano(g, atacante=P0)
        self.assertEqual(activadas_de(g, escritura, P0, marco), [])

    def test_c301_no_se_ofrece_para_una_ventana_sin_dano_de_combate(self):
        g = montar(30112)
        g.modo_ventana_respuesta = "siempre"
        escritura = colocar(g, P1, ESCRITURA, Zone.RESERVA_ORO)
        # P0 juega un Talismán fixture («Roba una carta»): su Paso D no prevé
        # ningún daño de combate, así que la respuesta de #301 no aplica.
        t = colocar(g, P0, 41, Zone.MANO)
        g.habilidades[t.def_id] = {
            "nombre": "Fixture robar",
            "texto": "Roba una carta.",
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "robar", "params": {"n": 1}}],
            },
        }
        for _ in range(def_de(41).coste_oro or 0):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(t.uid))
        self.assertTrue(g.elecciones)
        marco = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(activadas_de(g, escritura, P1, marco), [])


if __name__ == "__main__":
    unittest.main()
