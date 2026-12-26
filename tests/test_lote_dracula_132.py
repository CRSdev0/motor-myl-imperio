"""Lote 132 de la edicion Dracula: #1030 ESTACA EN EL CORAZON y
#1104 PEDRENYAL.

Clausulas de #1030 ESTACA EN EL CORAZON:
1. No puede ser Anulado.
2. No puedes jugar mas Estaca en el Corazon este turno.
3. Utiliza una habilidad activada de una carta de coste 2 o menos en un
   Cementerio o Destierro como si la controlaras.
4. Los jugadores ganan el control de las cartas en juego que no sean Oro de las
   que sean duenos.

Clausulas de #1104 PEDRENYAL:
1. El portador gana 2 de Fuerza e Indestructible.
2. Cuando el portador fuera a ser afectado por un efecto oponente, puedes
   Descartar una carta para cambiar esta Arma de portador y Robar una carta.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)
from myl.engine import Action, GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ESTACA = 1030
PEDRENYAL = 1104
VISION = 1222         # Visión de Enoc: anula un Talismán de coste 2 o menos
NO_INMUNE = 1046      # Sombra Etérea: Talismán de coste 1, sin inmunidades
ABRAHAM = 1041        # activada: un Aliado gana 1 de Fuerza e Indestructible
HYBRASIL = 1176       # Tótem 2 con activadas
COSTE_2 = 1115        # Ileana: Aliado de coste 2 con activada de Guerra
MUMA = 1005           # Aliado 3 con activadas
ALIADO = 1152         # Duque Godofredo: Aliado de coste 2
ALIADO_1 = 1039       # Rey de los Locolicos: Aliado de coste 1
ORO = 1086            # Hostias Consagradas: Oro (zona Reserva de Oro)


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


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona,
                           controlador=controlador)


def viva(g, jugador, numero, zona):
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador, n, numero=ALIADO_1):
    return [poner(g, jugador, numero, Zone.CASTILLO) for _ in range(n)]


def oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def jugar_estaca(g, carta=None):
    t = carta or viva(g, P0, ESTACA, Zone.MANO)
    oro(g, P0, 1)
    g.aplicar(Action.jugar(t.uid))
    return t


def activaciones(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


def efecto_rival_sobre(g, objetivo):
    """P1 activa a Abraham sobre ``objetivo`` y devuelve la ventana de
    respuesta que abre (o ``None``)."""
    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.turno += 1
    acts = [a for a in g.acciones_legales(P1)
            if a.tipo.name == "ACTIVAR_HABILIDAD"]
    g.aplicar(acts[0])
    while g.elecciones and g.elecciones[0].tipo.value != "respuesta":
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
    if not g.elecciones:
        return None
    return g.elecciones[0]


class EstacaEnElCorazon1030(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1030_entrada_del_catalogo(self):
        e = self.assert_entrada(ESTACA, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertEqual(e["limites"],
                         [{"tipo": "jugar_por_turno", "n": 1}])
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual(programa[0]["v"], "permitir_activar_fuera")
        self.assertEqual(programa[0]["params"]["coste_max"], 2)
        self.assertEqual(programa[1]["v"], "ganar_control")
        self.assertEqual(programa[1]["params"],
                         {"todas": True, "de": "cualquiera", "a": "dueno",
                          "filtro": "no_oro"})

    def test_c1030_no_puede_ser_anulada(self):
        g = base(132001)
        estaca = viva(g, P0, ESTACA, Zone.MANO)
        vision = viva(g, P1, VISION, Zone.MANO)
        castillo(g, P0, 6)
        castillo(g, P1, 3)
        oro(g, P0, 1)
        oro(g, P1, 2)
        g.aplicar(Action.jugar(estaca.uid))
        # «No puede ser Anulado»: con un anulador en la mano y Oro para
        # pagarlo, la ventana de respuesta ni siquiera se abre.
        self.assertEqual(g.elecciones, [])
        responder_dracula(g)
        self.assertIs(estaca.zona, Zone.CEMENTERIO)
        self.assertFalse(eventos_dracula(g, "jugada_anulada"))
        self.assertTrue(eventos_dracula(g, "permiso_activar_fuera"))

    def test_c1030_la_inmunidad_es_la_que_cierra_la_anulacion(self):
        # Control no vacuo: el MISMO montaje con un Talisman no inmune
        # (Sombra Etérea) sí abre la ventana y ofrece la anulación.
        g = base(132003)
        control = viva(g, P0, NO_INMUNE, Zone.MANO)
        vision = viva(g, P1, VISION, Zone.MANO)
        castillo(g, P0, 6)
        castillo(g, P1, 3)
        oro(g, P0, 1)
        oro(g, P1, 2)
        g.aplicar(Action.jugar(control.uid))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        marco = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(g.puede_anular_marco(marco), (True, ""))
        ofrecidas = [a for a in g.respuestas_legales(P1, marco)
                     if a.uid == vision.uid]
        self.assertEqual(len(ofrecidas), 1)
        responder_dracula(g)

    def test_c1030_una_sola_copia_por_turno(self):
        g = base(132002)
        castillo(g, P0, 8)
        oro(g, P0, 3)
        primera = viva(g, P0, ESTACA, Zone.MANO)
        segunda = viva(g, P0, ESTACA, Zone.MANO)
        g.aplicar(Action.jugar(primera.uid))
        self.assertEqual(activaciones(g, P0, segunda.uid), [])
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == segunda.uid], [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(segunda.uid))

    # --- clausula 3: activar desde Cementerio/Destierro ---------------
    def test_c1030_permite_activar_desde_tu_cementerio(self):
        g = base(132010)
        castillo(g, P0, 8)
        muerto = viva(g, P0, ABRAHAM, Zone.CEMENTERIO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        (permiso,) = g.state.permisos_activar_fuera
        self.assertEqual(permiso["usadas"], 0)
        acts = activaciones(g, P0, muerto.uid)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 3)
        self.assertTrue(g.es_indestructible(aliado))
        (permiso,) = g.state.permisos_activar_fuera
        self.assertEqual(permiso["usadas"], 1)
        self.assertEqual(eventos_dracula(g, "activacion_fuera_por_permiso"),
                         [e for e in g.state.log.events
                          if e.tipo == "activacion_fuera_por_permiso"])

    def test_c1030_el_permiso_es_de_un_solo_uso(self):
        g = base(132011)
        castillo(g, P0, 8)
        muerto = viva(g, P0, ABRAHAM, Zone.CEMENTERIO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        g.aplicar(activaciones(g, P0, muerto.uid)[0])
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(activaciones(g, P0, muerto.uid), [])

    def test_c1030_permite_activar_desde_el_cementerio_rival(self):
        g = base(132012)
        castillo(g, P0, 8)
        ajeno = viva(g, P1, ABRAHAM, Zone.CEMENTERIO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        acts = activaciones(g, P0, ajeno.uid)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 3)

    def test_c1030_permite_activar_desde_el_destierro(self):
        g = base(132013)
        castillo(g, P0, 8)
        desterrado = viva(g, P0, ABRAHAM, Zone.DESTIERRO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        self.assertEqual(len(activaciones(g, P0, desterrado.uid)), 1)

    def test_c1030_alcanza_el_coste_2_exacto(self):
        g = base(132017)
        castillo(g, P0, 8)
        limite = viva(g, P0, COSTE_2, Zone.CEMENTERIO)
        jugar_estaca(g)
        g.state.tp = TP.GUERRA_TALISMANES
        acts = activaciones(g, P0, limite.uid)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        responder_dracula(g)
        (permiso,) = g.state.permisos_activar_fuera
        self.assertEqual(permiso["usadas"], 1)

    def test_c1030_el_permiso_caduca_al_acabar_el_turno(self):
        g = base(132018)
        castillo(g, P0, 8)
        muerto = viva(g, P0, ABRAHAM, Zone.CEMENTERIO)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        self.assertIsNotNone(g._permiso_activar_fuera(P0, muerto))
        g._avanzar_turno()
        self.assertEqual(g.state.permisos_activar_fuera, [])
        self.assertIsNone(g._permiso_activar_fuera(P0, muerto))

    def test_c1030_no_alcanza_cartas_de_coste_3(self):
        g = base(132014)
        castillo(g, P0, 8)
        caro = viva(g, P0, MUMA, Zone.CEMENTERIO)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        self.assertEqual(activaciones(g, P0, caro.uid), [])

    def test_c1030_no_alcanza_la_mano(self):
        g = base(132015)
        castillo(g, P0, 8)
        en_mano = viva(g, P0, ABRAHAM, Zone.MANO)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        self.assertEqual(activaciones(g, P0, en_mano.uid), [])

    def test_c1030_sin_permiso_no_hay_activaciones_fuera(self):
        g = base(132016)
        castillo(g, P0, 8)
        muerto = viva(g, P0, HYBRASIL, Zone.CEMENTERIO)
        self.assertEqual(activaciones(g, P0, muerto.uid), [])

    # --- clausula 4: control a los dueños -----------------------------
    def test_c1030_devuelve_el_control_a_los_duenos(self):
        g = base(132020)
        castillo(g, P0, 8)
        robado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA, controlador=P0)
        propio = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        jugar_estaca(g)
        self.assertEqual(robado.owner, P1)
        self.assertEqual(robado.controller, P1)
        self.assertEqual(propio.controller, P0)

    def test_c1030_no_toca_los_oros(self):
        g = base(132021)
        castillo(g, P0, 8)
        oro_fisico = poner(g, P1, ORO, Zone.RESERVA_ORO, controlador=P0)
        jugar_estaca(g)
        self.assertIs(oro_fisico.zona, Zone.RESERVA_ORO)
        self.assertEqual(oro_fisico.controller, P0)
        self.assertFalse([e for e in eventos_dracula(g, "control_cambiado")
                          if e.datos.get("carta") == oro_fisico.uid])


class Pedrenyal1104(PlantillaDracula):
    # --- catalogo / clausula 1 ----------------------------------------
    def test_c1104_entrada_del_catalogo(self):
        e = self.assert_entrada(PEDRENYAL, completo_carta=True)
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "portador")
        self.assertIn({"tipo": "fuerza", "valor": 2}, cont["efectos"])
        self.assertIn({"tipo": "keyword", "keyword": "indestructible"},
                      cont["efectos"])
        (act,) = e["activadas"]
        self.assertEqual(act["respuesta"],
                         {"categoria": "en_respuesta",
                          "evento": "afectar_carta"})
        self.assertEqual(act["condiciones"],
                         [{"tipo": "portador_afectado"},
                          {"tipo": "hay_portador_alternativo"}])
        self.assertEqual(act["coste"]["accion"], "descartar")
        self.assertTrue(act["objetivos_declaracion"][0]["portador_alternativo"])
        self.assertEqual(
            act["programa"][0]["params"]["carta"],
            {"ref": "nuevo_portador"},
        )

    def test_c1104_el_portador_gana_dos_de_fuerza_e_indestructible(self):
        g = base(132100)
        castillo(g, P0, 8)
        arma = viva(g, P0, PEDRENYAL, Zone.MANO)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        oro(g, P0, 1)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        self.assertEqual(g.fuerza_efectiva(portador), 4)
        self.assertTrue(g.es_indestructible(portador))
        self.assertEqual(g.fuerza_efectiva(otro), 1)
        self.assertFalse(g.es_indestructible(otro))

    def test_c1104_sin_el_arma_el_portador_pierde_el_bono(self):
        g = base(132101)
        castillo(g, P0, 8)
        arma = viva(g, P0, PEDRENYAL, Zone.MANO)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        oro(g, P0, 1)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        self.assertEqual(g.fuerza_efectiva(portador), 4)
        # El Arma sale del juego por cualquier medio (p. ej. su portador sale
        # del juego y se la lleva): deja de conceder y de estar anexada.
        g.state.mover(arma, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(g.fuerza_efectiva(portador), 2)
        self.assertFalse(g.es_indestructible(portador))
        self.assertEqual(portador.armas, [])

    # --- clausula 2: reaccion ----------------------------------------
    def _montar(self, seed):
        g = base(seed)
        castillo(g, P0, 8)
        arma = viva(g, P0, PEDRENYAL, Zone.MANO)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        descartable = poner(g, P0, ALIADO, Zone.MANO)
        abraham = viva(g, P1, ABRAHAM, Zone.LINEA_DEFENSA)
        oro(g, P0, 1)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        return g, arma, portador, otro, descartable, abraham

    def test_c1104_se_ofrece_cuando_el_oponente_afecta_al_portador(self):
        g, arma, portador, otro, descartable, abraham = self._montar(132110)
        resp = efecto_rival_sobre(g, portador)
        self.assertIsNotNone(resp)
        self.assertEqual(resp.jugador, P0)
        acciones = [a for a in g.respuestas_legales(
            P0, g._marco_por_id(resp.marco)) if a.uid == arma.uid]
        self.assertEqual(len(acciones), 1)

    def test_c1104_cambia_de_portador_descarta_y_roba(self):
        g, arma, portador, otro, descartable, abraham = self._montar(132111)
        tercero = poner(g, P0, ALIADO_1, Zone.LINEA_ATAQUE)
        resp = efecto_rival_sobre(g, portador)
        accion = [a for a in g.acciones_legales(P0) if a.uid == arma.uid][0]
        g.aplicar(accion)
        (eleccion,) = g.elecciones
        self.assertEqual(set(eleccion.candidatos), {otro.uid, tercero.uid})
        # El portador es un objetivo de Paso A (FAQ Drácula, 26-10-2026);
        # el descarte aún no se paga.
        self.assertIs(descartable.zona, Zone.MANO)
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        responder_dracula(g)
        self.assertEqual(portador.armas, [])
        self.assertEqual(otro.armas, [arma.uid])
        (descarte,) = [e for e in g.state.log.events
                       if e.tipo == "carta_descartada"]
        self.assertEqual(descarte.datos["n"], 1)
        self.assertTrue([e for e in g.state.log.events if e.tipo == "robar"])

    def test_c1104_no_se_ofrece_si_el_efecto_no_afecta_al_portador(self):
        g, arma, portador, otro, descartable, abraham = self._montar(132112)
        resp = efecto_rival_sobre(g, otro)
        if resp is not None:
            self.assertEqual(
                [a for a in g.respuestas_legales(
                    P0, g._marco_por_id(resp.marco)) if a.uid == arma.uid], [])
            responder_dracula(g)
        self.assertEqual(portador.armas, [arma.uid])

    def test_c1104_no_se_ofrece_por_un_efecto_propio(self):
        g, arma, portador, otro, descartable, abraham = self._montar(132113)
        # P0 activa a un Abraham propio sobre su portador: efecto PROPIO.
        abraham_p0 = viva(g, P0, ABRAHAM, Zone.LINEA_APOYO)
        acts = [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD"
                and a.uid == abraham_p0.uid]
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        while g.elecciones and g.elecciones[0].tipo.value != "respuesta":
            g.aplicar(Action.elegir_cartas((portador.uid,)))
        if g.elecciones:
            self.assertEqual(
                [a for a in g.respuestas_legales(
                    P0, g._marco_por_id(g.elecciones[0].marco))
                 if a.uid == arma.uid], [])
            responder_dracula(g)
        self.assertEqual(portador.armas, [arma.uid])

    def test_c1104_puede_declinar_la_reaccion(self):
        g, arma, portador, otro, descartable, abraham = self._montar(132114)
        resp = efecto_rival_sobre(g, portador)
        self.assertIsNotNone(resp)
        responder_dracula(g)      # no responder
        self.assertEqual(portador.armas, [arma.uid])
        self.assertFalse(eventos_dracula(g, "carta_descartada"))

    def test_c1104_sin_otro_portador_legal_no_se_ofrece(self):
        g = base(132115)
        castillo(g, P0, 8)
        arma = viva(g, P0, PEDRENYAL, Zone.MANO)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        descartable = poner(g, P0, ALIADO_1, Zone.MANO)
        abraham = viva(g, P1, ABRAHAM, Zone.LINEA_DEFENSA)
        oro(g, P0, 1)
        g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        resp = efecto_rival_sobre(g, portador)
        ofrecidas = [a for a in g.acciones_legales(P0) if a.uid == arma.uid]
        self.assertEqual(ofrecidas, [])
        if resp is not None:
            responder_dracula(g)
        self.assertEqual(portador.armas, [arma.uid])
        self.assertFalse(eventos_dracula(g, "carta_descartada"))


if __name__ == "__main__":
    unittest.main()
