"""Lote 130 de la edicion Dracula: #1064 URIAS y #1230 OFRENDA A LOS ABUELOS.

Clausulas de #1064 URIAS:
1. Furia.
2. Cuando uno de tus Aliados haga dano, puedes Barajar un Aliado que controles
   para convertir hasta una carta de coste 2 o menos y hasta una carta de un
   Cementerio en Aliados de Fuerza 2 sin habilidad y gana su control.

Clausulas de #1230 OFRENDA A LOS ABUELOS:
1. En respuesta a que tu oponente fuera a buscar cartas en tu Castillo o por
   segunda vez en su Castillo este turno, juegalo sin pagar su coste.
2. Busca hasta dos cartas con distinto nombre en un Castillo y Destierralas.
3. O preven que tu oponente busque cartas en tu Castillo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
URIAS = 1064
OFRENDA = 1230
ALIADO = 1152        # Duque Godofredo: Aliado de coste 2
ALIADO_1 = 1039      # Rey de los Locolicos: Aliado de coste 1
ALIADO_4 = 1116      # Monjas de Budapest: Aliado de coste 4 (Fuerza 2)
UPIR = 1192          # Aliado con activada «Bota tres»


def base(seed: int):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def viva(g, jugador, numero, zona):
    """Carta con su caja de texto real (la carta bajo prueba)."""
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador, n, numero=ALIADO):
    return [poner(g, jugador, numero, Zone.CASTILLO) for _ in range(n)]


def atacar(g, atacante, bloqueador=None):
    """Declara el ataque (y bloqueo) y resuelve el paso de dano de C4."""
    atacante.turno_entrada_juego = g.state.turno - 1
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([atacante.uid])
    g.state.tp = TP.DECLARAR_BLOQUEO
    if bloqueador is None:
        g._declarar_bloqueo([])
    else:
        bloqueador.turno_entrada_juego = g.state.turno - 1
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
    g._asignar_dano()


def aceptar_disparo(g, aceptar=True):
    """Resuelve la declaracion de disparadores pendientes."""
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(
        tuple(e.candidatos) if aceptar else ()))


def elegir_opcion(g, clave):
    g.aplicar(Action.elegir_opcion(clave))


def buscar(g, jugador, **params):
    """Busqueda por la ruta REAL de los programas (despacha observadores)."""
    base_params = {"n": 1, "destino": "mano", "filtro": "aliado"}
    base_params.update(params)
    return E.aplicar(g, ["buscar"], jugador, **base_params)


def fuerza_efectiva(g, inst):
    return g.state.definicion_efectiva(inst).fuerza


class Urias1064(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1064_entrada_del_catalogo(self):
        e = self.assert_entrada(URIAS, completo_carta=True)
        self.assertIn("Furia", def_de_dracula(URIAS).palabras_clave)
        (disparo,) = e["programa"]
        self.assertEqual(disparo["evento"], "dano_aliado")
        self.assertEqual(disparo["cuando"],
                         {"jugador": "propio", "tipos": ["aliado"]})
        self.assertTrue(disparo["opcional"])
        self.assertEqual(disparo["coste"],
                         {"tipo": "accion", "accion": "barajar", "n": 1,
                          "solo_en_juego": True, "filtro": "aliado"})
        self.assertEqual(disparo["pasos"][0]["op"], "pagar_coste_disparador")
        mesa, cementerio = disparo["objetivos_declaracion"]
        self.assertEqual(mesa, {"clave":"urias_mesa","clase":"carta",
            "zonas":["linea_defensa","linea_ataque","linea_apoyo"],
            "de":"cualquiera","filtro":"coste_2_o_menos","n":1,"minimo":0})
        self.assertEqual(cementerio, {"clave":"urias_cem","clase":"carta",
            "zonas":["cementerio"],"de":"cualquiera","n":1,"minimo":0})
        self.assertEqual(disparo["pasos"][1:], [
            {"v":"poner_en_juego","params":{"carta":{"ref":"urias_mesa"}}},
            {"v":"poner_en_juego","params":{"carta":{"ref":"urias_cem"}}}])

    # --- clausula 2: dano de combate ----------------------------------
    def test_c1064_dano_de_combate_dispara(self):
        g = base(130001)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P1, 6)
        atacar(g, atacante)
        (declaracion,) = g.elecciones
        self.assertEqual(declaracion.parametro, "declaracion_disparadores")
        aceptar_disparo(g)
        self.assertTrue(eventos_dracula(g, "dano_aliado_dispara"))

    def test_c1064_baraja_un_aliado_y_convierte_las_dos_ramas(self):
        g = base(130002)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        en_juego = poner(g, P0, 1177, Zone.LINEA_APOYO) # Tótem C1 legal
        cementerio = poner(g, P0, ALIADO_4, Zone.CEMENTERIO)
        castillo(g, P1, 6)
        atacar(g, atacante)
        aceptar_disparo(g)
        self.assertTrue(g.elecciones[0].clave.endswith(":urias_mesa"))
        g.aplicar(Action.elegir_cartas((en_juego.uid,)))
        self.assertTrue(g.elecciones[0].clave.endswith(":urias_cem"))
        g.aplicar(Action.elegir_cartas((cementerio.uid,)))
        self.assertIn(barajado.uid,g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((barajado.uid,)))
        responder_dracula(g)
        self.assertIs(barajado.zona, Zone.CASTILLO)
        for carta in (en_juego, cementerio):
            self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
            self.assertIs(g.state.tipo_efectivo(carta), CardType.ALIADO)
            self.assertEqual(fuerza_efectiva(g, carta), 2)
            self.assertEqual(g.state.definicion_efectiva(carta).habilidad, "")
            self.assertEqual(carta.controller, P0)

    def test_c1064_solo_una_carta_de_cada_rama(self):
        g = base(130003)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        c1 = poner(g, P0, ALIADO_4, Zone.CEMENTERIO)
        c2 = poner(g, P1, ALIADO_4, Zone.CEMENTERIO)
        castillo(g, P1, 6)
        atacar(g, atacante)
        responder_dracula(g, elegir=[barajado.uid, c1.uid, c2.uid])
        convertidas = [c for c in (c1, c2)
                       if g.state.definicion_efectiva(c).fuerza == 2
                       and g.state.tipo_efectivo(c) is CardType.ALIADO
                       and c.zona is Zone.LINEA_DEFENSA]
        self.assertEqual(len(convertidas), 1)

    def test_c1064_la_carta_en_juego_de_coste_alto_no_es_candidata(self):
        g = base(130004)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        caro = poner(g, P0, ALIADO_4, Zone.LINEA_DEFENSA)
        caro3 = poner(g, P0, 1163, Zone.LINEA_APOYO)
        castillo(g, P1, 6)
        atacar(g, atacante)
        aceptar_disparo(g)
        (conversion,) = g.elecciones
        self.assertEqual(conversion.parametro, "objetivo")
        self.assertTrue(conversion.clave.endswith(":urias_mesa"))
        self.assertNotIn(caro.uid, conversion.candidatos)
        self.assertNotIn(caro3.uid, conversion.candidatos)
        self.assertIn(atacante.uid, conversion.candidatos)
        g.aplicar(Action.elegir_cartas(()))
        if g.elecciones and g.elecciones[0].clave.endswith(":urias_cem"):
            g.aplicar(Action.elegir_cartas(()))
        self.assertIn(barajado.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((barajado.uid,)))
        responder_dracula(g)
        self.assertIs(barajado.zona, Zone.CASTILLO)
        self.assertEqual(g.state.definicion_efectiva(caro).fuerza,
                         def_de_dracula(ALIADO_4).fuerza)
        self.assertIs(caro3.zona, Zone.LINEA_APOYO)

    def test_c1064_una_carta_rival_en_juego_es_candidata(self):
        g = base(130006)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, 1177, Zone.LINEA_APOYO)
        castillo(g, P1, 6)
        atacar(g, atacante)
        aceptar_disparo(g)
        (conversion,) = g.elecciones
        self.assertIn(rival.uid, conversion.candidatos)
        self.assertIn(atacante.uid, conversion.candidatos)
        self.assertEqual(rival.controller, P1)
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        if g.elecciones and g.elecciones[0].clave.endswith(":urias_cem"):
            g.aplicar(Action.elegir_cartas(()))
        coste=g.elecciones[0]
        self.assertIn(barajado.uid,coste.candidatos)
        self.assertNotIn(rival.uid,coste.candidatos)
        g.aplicar(Action.elegir_cartas((barajado.uid,)))
        responder_dracula(g)
        self.assertIs(barajado.zona,Zone.CASTILLO)
        self.assertIs(rival.zona,Zone.LINEA_DEFENSA)
        self.assertEqual(rival.owner,P1)
        self.assertEqual(rival.controller,P0)
        self.assertEqual(g.state.definicion_efectiva(rival).fuerza,2)
        self.assertFalse(g.state.definicion_efectiva(rival).habilidad)

    def test_c1064_gana_el_control_de_la_carta_del_cementerio_rival(self):
        g = base(130005)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO_4, Zone.CEMENTERIO)
        castillo(g, P1, 6)
        atacar(g, atacante)
        responder_dracula(g, elegir=[barajado.uid, rival.uid])
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(rival.owner, P1)
        self.assertEqual(rival.controller, P0)
        self.assertEqual(fuerza_efectiva(g, rival), 2)

    def test_c1064_el_disparo_usado_no_repite_en_el_turno(self):
        g = base(130024)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        a1 = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        a2 = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        castillo(g, P1, 12)
        atacar(g, a1)
        aceptar_disparo(g)
        while g.elecciones and g.elecciones[0].parametro=="objetivo":
            g.aplicar(Action.elegir_cartas(()))
        self.assertIn(barajado.uid,g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((barajado.uid,)))
        responder_dracula(g)
        self.assertIs(barajado.zona,Zone.CASTILLO)
        self.assertEqual(len(eventos_dracula(g, "dano_aliado_dispara")), 1)
        a2.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a2.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        self.assertEqual(len(eventos_dracula(g, "dano_aliado_dispara")), 1)

    # --- clausula 2: dano de un efecto --------------------------------
    def test_c1064_dano_de_un_efecto_con_origen_aliado_dispara(self):
        g = base(130010)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        upir = poner(g, P0, UPIR, Zone.LINEA_DEFENSA)
        castillo(g, P1, 6)
        E.botar(g, P0, 1, a="rival", fuente=upir)
        (declaracion,) = g.elecciones
        self.assertEqual(declaracion.parametro, "declaracion_disparadores")
        aceptar_disparo(g)
        self.assertTrue(eventos_dracula(g, "dano_aliado_dispara"))

    def test_c1064_dano_de_un_talisman_no_dispara(self):
        g = base(130011)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        talisman = poner(g, P0, 1171, Zone.MANO)   # Mala Flecha
        castillo(g, P1, 6)
        E.botar(g, P0, 1, a="rival", fuente=talisman)
        self.assertFalse(eventos_dracula(g, "dano_aliado_dispara"))

    # --- clausula 2: invalidos y limites ------------------------------
    def test_c1064_dano_del_rival_no_dispara(self):
        g = base(130020)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P0, 6)
        rival.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([rival.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        self.assertFalse(eventos_dracula(g, "dano_aliado_dispara"))

    def test_c1064_sin_dano_no_dispara(self):
        g = base(130021)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        castillo(g, P1, 6)
        atacar(g, atacante, bloqueador)
        # Fuerzas iguales: ambos destruidos y ningun Castillo recibe dano.
        self.assertFalse(eventos_dracula(g, "dano_aliado_dispara"))
        self.assertIs(atacante.zona, Zone.CEMENTERIO)

    def test_c1064_se_puede_declinar(self):
        g = base(130022)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        barajado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        castillo(g, P1, 6)
        atacar(g, atacante)
        aceptar_disparo(g, aceptar=False)
        self.assertIs(barajado.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(eventos_dracula(g, "coste_accion"))

    def test_c1064_sin_aliado_que_barajar_no_hay_efecto(self):
        g = base(130023)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        atacante = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        cementerio = poner(g, P0, ALIADO_4, Zone.CEMENTERIO)
        castillo(g, P1, 6)
        atacar(g, atacante)
        # Sin coste no se convierte nada: la carta del Cementerio sigue igual.
        aceptar_disparo(g, aceptar=False)
        self.assertIs(cementerio.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.definicion_efectiva(cementerio).fuerza,
                         def_de_dracula(ALIADO_4).fuerza)
        self.assertFalse(eventos_dracula(g, "coste_accion"))


class OfrendaAbuelos1230(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1230_entrada_del_catalogo(self):
        e = self.assert_entrada(OFRENDA, completo_carta=True)
        (disparo,) = e["programa"]
        self.assertEqual(disparo["evento"], "buscar")
        self.assertEqual(disparo["cuando"], {"jugador": "rival"})
        self.assertEqual(disparo["desde_zonas"], ["Mano"])
        self.assertEqual(disparo["condiciones"],
                         [{"tipo": "alguna", "condiciones": [
                             {"tipo": "busqueda_en", "castillo": "propio"},
                             {"tipo": "busqueda_en", "castillo": "buscador",
                              "n": 2}]}])
        self.assertEqual(disparo["pasos"][0]["v"], "jugar")
        self.assertEqual(disparo["pasos"][0]["params"]["carta"], "fuente")
        self.assertTrue(disparo["pasos"][0]["params"]["sin_coste"])
        modos = [m["id"] for m in
                 e["resolucion_talisman"]["modos_declaracion"]]
        self.assertEqual(modos, ["buscar_propio", "buscar_rival", "prevenir"])

    def test_c1230_busqueda_rival_en_mi_castillo_lo_juega_gratis(self):
        g = base(130100)
        ofrenda = viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 2)
        castillo(g, P0, 2)
        buscar(g, P1, castillo="rival")
        self.assertTrue(eventos_dracula(g, "buscar_dispara"))
        (modo,) = g.elecciones
        self.assertEqual(modo.clave, "talisman_modo:0:%d" % ofrenda.uid)
        elegir_opcion(g, "prevenir")
        responder_dracula(g)
        self.assertTrue(eventos_dracula(g, "jugada_sin_coste"))
        self.assertIs(ofrenda.zona, Zone.CEMENTERIO)

    def test_c1230_la_primera_busqueda_rival_en_su_castillo_no_dispara(self):
        g = base(130101)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 3)
        buscar(g, P1, castillo="propio")
        responder_dracula(g)
        self.assertFalse(eventos_dracula(g, "buscar_dispara"))

    def test_c1230_la_segunda_busqueda_rival_en_su_castillo_dispara(self):
        g = base(130102)
        ofrenda = viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 4)
        buscar(g, P1, castillo="propio")
        responder_dracula(g)
        self.assertIs(ofrenda.zona, Zone.MANO)
        buscar(g, P1, castillo="propio")
        self.assertTrue(eventos_dracula(g, "buscar_dispara"))
        responder_dracula(g, opcion="prevenir")

    def test_c1230_mi_propia_busqueda_no_dispara(self):
        g = base(130103)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P0, 3)
        buscar(g, P0, castillo="propio")
        responder_dracula(g)
        self.assertFalse(eventos_dracula(g, "buscar_dispara"))

    def test_c1230_el_contador_se_reinicia_cada_turno(self):
        g = base(130104)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 4)
        buscar(g, P1, castillo="propio")
        responder_dracula(g)
        g._avanzar_turno()
        self.assertEqual(g.state.busquedas_este_turno, [])
        buscar(g, P1, castillo="propio")
        responder_dracula(g)
        self.assertFalse(eventos_dracula(g, "buscar_dispara"))

    # --- clausula 2: buscar y desterrar -------------------------------
    def test_c1230_buscar_mode_destierra_hasta_dos_distinto_nombre(self):
        g = base(130110)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 2)
        a = poner(g, P0, ALIADO_1, Zone.CASTILLO)
        b = poner(g, P0, ALIADO_4, Zone.CASTILLO)
        buscar(g, P1, castillo="rival")
        elegir_opcion(g, "buscar_propio")
        responder_dracula(g, elegir=[a.uid, b.uid])
        self.assertEqual({c.uid for c in g.state.jugadores[P0].destierro},
                         {a.uid, b.uid})
        self.assertEqual(list(g.state.jugadores[P0].castillo), [])

    def test_c1230_buscar_mode_admite_el_castillo_rival(self):
        g = base(130111)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 3)
        buscar(g, P1, castillo="rival")
        elegir_opcion(g, "buscar_rival")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)

    def test_c1230_buscar_mode_exige_nombres_distintos(self):
        g = base(130112)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 2)
        a = poner(g, P0, ALIADO_1, Zone.CASTILLO)
        b = poner(g, P0, ALIADO_1, Zone.CASTILLO)   # mismo nombre
        buscar(g, P1, castillo="rival")
        elegir_opcion(g, "buscar_propio")
        (eleccion,) = g.elecciones
        self.assertEqual(len(eleccion.candidatos), 2)
        # «con distinto nombre»: con dos copias del mismo nombre solo cabe una.
        self.assertEqual(eleccion.maximo, 1)
        responder_dracula(g, elegir=[a.uid])
        self.assertEqual(len(g.state.jugadores[P0].destierro), 1)

    def test_c1230_buscar_mode_puede_no_desterrar(self):
        g = base(130113)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 2)
        a = poner(g, P0, ALIADO_1, Zone.CASTILLO)
        buscar(g, P1, castillo="rival")
        elegir_opcion(g, "buscar_propio")
        (eleccion,) = g.elecciones
        self.assertEqual(eleccion.minimo, 0)
        responder_dracula(g, vaciar=True)
        self.assertEqual(g.state.jugadores[P0].destierro, [])
        self.assertIn(a.uid, [c.uid for c in g.state.jugadores[P0].castillo])

    # --- clausula 3: prevenir la busqueda -----------------------------
    def test_c1230_prevenir_omite_la_busqueda_en_curso(self):
        g = base(130120)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 2)
        cartas = castillo(g, P0, 3)
        buscar(g, P1, castillo="rival")
        elegir_opcion(g, "prevenir")
        responder_dracula(g)
        self.assertTrue(eventos_dracula(g, "busqueda_prevenida"))
        self.assertEqual([c.uid for c in g.state.jugadores[P0].castillo],
                         [c.uid for c in cartas])
        self.assertEqual(g.state.jugadores[P0].destierro, [])
        self.assertEqual(g.state.jugadores[P1].mano, [])

    def test_c1230_prevenir_es_de_un_solo_uso(self):
        g = base(130121)
        viva(g, P0, OFRENDA, Zone.MANO)
        castillo(g, P1, 4)
        castillo(g, P0, 3)
        buscar(g, P1, castillo="rival")
        elegir_opcion(g, "prevenir")
        responder_dracula(g)
        (prevencion,) = g.state.prevenciones_busqueda
        self.assertEqual(prevencion["usadas"], 1)
        buscar(g, P1, castillo="rival")
        responder_dracula(g)
        self.assertEqual(len(eventos_dracula(g, "busqueda_prevenida")), 1)

    def test_c1230_prevenir_no_cubre_mi_propia_busqueda(self):
        g = base(130122)
        castillo(g, P0, 3)
        E.prevenir_busqueda(g, P0)
        buscar(g, P0, castillo="propio", filtro=None)
        responder_dracula(g)
        self.assertFalse(eventos_dracula(g, "busqueda_prevenida"))


if __name__ == "__main__":
    unittest.main()
