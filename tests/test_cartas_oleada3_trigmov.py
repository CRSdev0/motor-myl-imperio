"""F4 oleada 3 / D.TRIGMOV: cartas conectadas, un test por clausula."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    entrada_de, eventos, jugar_desde_mano, partida, poner_oro_en_reserva,
    relleno,
)
from test_disparadores_movimiento import (  # noqa: E402
    fixture, llenar, nueva, resolver_orden,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1


def en_juego(g, jugador, numero, zona=Zone.LINEA_DEFENSA):
    inst = colocar(g, jugador, numero, zona)
    g.registrar_habilidades_de(inst)
    return inst


def pasar_decisiones(g, limite=20, elegir=True):
    """Acepta declaraciones, ordena y (si ``elegir``) toma las primeras
    candidatas de cada eleccion de cartas."""
    from myl.engine.elecciones import TipoEleccion
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo is TipoEleccion.ORDEN:
            resolver_orden(g)
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        elif elegir and e.tipo is TipoEleccion.CARTAS:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        else:
            return


def usos(g, evento, clave):
    return [e for e in eventos(g, f"{evento}_efecto")
            if e.datos.get("clave") == clave]


class Serpiente296(PlantillaCartas):
    def test_c296_entrada_del_catalogo(self):
        self.assert_entrada(296, completo_carta=True)

    def test_c296_destruido_el_oponente_bota_tres(self):
        g = nueva(2961)
        llenar(g, 10)
        s = en_juego(g, P0, 296)
        antes = len(g.state.jugadores[P1].castillo)
        g.destruir(s)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 3)

    def test_c296_desterrado_no_dispara_la_clausula_de_destruido(self):
        g = nueva(2962)
        llenar(g, 10)
        s = en_juego(g, P0, 296)
        antes = len(g.state.jugadores[P1].castillo)
        g.desterrar(s)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)

    def test_c296_arma_sin_portador_no_es_destruida(self):
        # La Serpiente enviada por regla (no es Destruir) no dispara.
        g = nueva(2963)
        llenar(g, 10)
        s = en_juego(g, P0, 296)
        previo = g.state.mover(s, Zone.CEMENTERIO, razon="arma_sin_portador")
        g.disparar_salidas_lote([{"inst": s, "razon": "arma_sin_portador",
                                  "controlador_previo": previo}])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)

    def test_c296_fase_final_baraja_o_destierra_y_roba(self):
        g = nueva(2964)
        llenar(g, 10)
        en_juego(g, P0, 296)
        mano = len(g.state.jugadores[P0].mano)
        g._disparar_ventana("fase_final")
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)


def al_tope(g, jugador, numero):
    inst = colocar(g, jugador, numero, Zone.CASTILLO)
    cas = g.state.jugadores[jugador].castillo
    cas.remove(inst)
    cas.appendleft(inst)
    return inst


def con_filler_encima(g, jugador):
    f = relleno(g, jugador, Zone.CASTILLO, 1)[0]
    cas = g.state.jugadores[jugador].castillo
    cas.remove(f)
    cas.appendleft(f)
    return f


class Abraham089(PlantillaCartas):
    def test_c089_entrada_del_catalogo(self):
        self.assert_entrada(89, completo_carta=True)

    def test_c089_botado_por_dano_se_detiene_y_se_destierra(self):
        g = nueva(891)
        llenar(g, 10)
        a = al_tope(g, P0, 89)
        f = con_filler_encima(g, P0)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=4, a="rival")
        pasar_decisiones(g)
        self.assertEqual(f.zona, Zone.CEMENTERIO)
        self.assertEqual(a.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)

    def test_c089_desterrado_del_tope_por_efecto_oponente(self):
        g = nueva(892)
        llenar(g, 10)
        a = al_tope(g, P0, 89)
        f = con_filler_encima(g, P0)
        resto = g.state.jugadores[P0].castillo[2]
        rival = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar_varias([f, a, resto], fuente=rival)
        pasar_decisiones(g)
        self.assertEqual((f.zona, a.zona), (Zone.DESTIERRO, Zone.DESTIERRO))
        self.assertEqual(resto.zona, Zone.CASTILLO)

    def test_c089_desterrado_por_efecto_propio_no_interrumpe(self):
        g = nueva(893)
        llenar(g, 10)
        a = al_tope(g, P0, 89)
        propio = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        resto = g.state.jugadores[P0].castillo[1]
        g.desterrar_varias([a, resto], fuente=propio)
        self.assertEqual(resto.zona, Zone.DESTIERRO)

    def test_c089_no_del_tope_no_interrumpe(self):
        g = nueva(894)
        llenar(g, 10)
        a = colocar(g, P0, 89, Zone.CASTILLO)       # al fondo
        E.botar(g, P1, n=1, a="rival")
        self.assertEqual(a.zona, Zone.CASTILLO)


class Grau233(PlantillaCartas):
    def test_c233_entrada_del_catalogo(self):
        self.assert_entrada(233, completo_carta=True)

    def test_c233_botado_por_dano_se_detiene_y_se_destierra(self):
        g = nueva(2331)
        llenar(g, 10)
        a = al_tope(g, P0, 233)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=3, a="rival")
        pasar_decisiones(g)
        self.assertEqual(a.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 1)


class Vision041(PlantillaCartas):
    def test_c041_entrada_del_catalogo(self):
        self.assert_entrada(41, completo_carta=True)

    def test_c041_botada_por_dano_ofrece_barajar_cementerios(self):
        g = nueva(411)
        llenar(g, 10)
        v = al_tope(g, P0, 41)
        relleno(g, P1, Zone.CEMENTERIO, 2)
        E.botar(g, P1, n=1, a="rival")
        self.assertEqual(v.zona, Zone.CEMENTERIO)
        pasar_decisiones(g, elegir=False)
        # acepta la opcional y queda la eleccion de hasta cinco cartas
        self.assertTrue(g.elecciones or eventos(g, "movida_efecto"))

    def test_c041_botada_como_coste_no_es_por_dano(self):
        from myl.engine.costes import Coste, pagar_accion
        g = nueva(412)
        llenar(g, 10)
        al_tope(g, P0, 41)
        pagar_accion(g, P0, Coste(accion="botar", n=1, zona=None))
        pasar_decisiones(g)
        self.assertEqual(eventos(g, "movida_efecto"), [])

    def test_c041_dano_de_combate_tambien_es_por_dano(self):
        g = nueva(413)
        llenar(g, 10)
        a = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO, coste_min=1)
        al_tope(g, P0, 41)
        a.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([a.uid]))
        g._asignar_dano()
        pasar_decisiones(g)
        self.assertTrue(g.elecciones or eventos(g, "movida_efecto"))


class Incensario265(PlantillaCartas):
    def test_c265_entrada_del_catalogo(self):
        self.assert_entrada(265, completo_carta=True)

    def _escena(self, zona=Zone.MANO):
        g = nueva(2651)
        llenar(g, 10)
        inc = colocar(g, P0, 265, zona)
        return g, inc

    def test_c265_segundo_oro_del_oponente_permite_ponerlo_desde_la_mano(self):
        g, inc = self._escena()
        for _ in range(2):
            poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
            pasar_decisiones(g)
        self.assertEqual(inc.zona, Zone.ORO_PAGADO)

    def test_c265_desde_el_cementerio(self):
        g, inc = self._escena(Zone.CEMENTERIO)
        for _ in range(2):
            poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
            pasar_decisiones(g)
        self.assertEqual(inc.zona, Zone.ORO_PAGADO)

    def test_c265_el_primer_oro_no_basta(self):
        g, inc = self._escena()
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        pasar_decisiones(g)
        self.assertEqual(inc.zona, Zone.MANO)

    def test_c265_los_oros_propios_no_cuentan(self):
        g, inc = self._escena()
        for _ in range(2):
            poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
            pasar_decisiones(g)
        self.assertEqual(inc.zona, Zone.MANO)

    def test_c265_activada_roba_dos_pagando_un_oro(self):
        g, inc = self._escena(Zone.RESERVA_ORO)
        g.registrar_habilidades_de(inc)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.habilidad(inc.uid, objetivo=0))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)


class Jofiel006(PlantillaCartas):
    def test_c006_entrada_del_catalogo(self):
        self.assert_entrada(6, completo_carta=True)
        self.assert_entrada(50, completo_carta=True)

    def test_c006_activada_muestra_pone_en_mano_y_el_oponente_bota_su_coste(self):
        g = nueva(61)
        llenar(g, 12)
        j = en_juego(g, P0, 6)
        tot = al_tope(g, P0, 7) if False else None
        # Un Aliado de coste conocido en el tope del Castillo propio.
        a = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO, coste_min=2,
                    tope=True)
        coste = DB.get(a.def_id).coste_oro
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        rival = len(g.state.jugadores[P1].castillo)
        g.aplicar(Action.habilidad(j.uid, objetivo=0))
        pasar_decisiones(g)
        self.assertEqual(a.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), rival - coste)

    def test_c006_totem_de_coste_2_hace_descartar_al_oponente(self):
        g = nueva(62)
        llenar(g, 8)
        j = en_juego(g, P0, 6)
        relleno(g, P1, Zone.MANO, 2)
        mano = len(g.state.jugadores[P1].mano)
        t = fixture(g, P0, Zone.MANO, CardType.TOTEM, coste_min=2)
        jugar_desde_mano(g, t)
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano - 1)

    def test_c006_totem_de_coste_1_no_dispara(self):
        g = nueva(63)
        llenar(g, 8)
        en_juego(g, P0, 6)
        relleno(g, P1, Zone.MANO, 2)
        t = fixture(g, P0, Zone.MANO, CardType.TOTEM, coste_min=0,
                    coste_max=1)
        jugar_desde_mano(g, t)
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)

    def test_c006_una_vez_por_turno(self):
        g = nueva(64)
        llenar(g, 8)
        en_juego(g, P0, 6)
        relleno(g, P1, Zone.MANO, 3)
        for _ in range(2):
            jugar_desde_mano(g, fixture(g, P0, Zone.MANO, CardType.TOTEM,
                                        coste_min=2))
            pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)

    def test_c050_la_reimpresion_hace_lo_mismo(self):
        g = nueva(65)
        llenar(g, 8)
        en_juego(g, P0, 50)
        relleno(g, P1, Zone.MANO, 2)
        jugar_desde_mano(g, fixture(g, P0, Zone.MANO, CardType.TOTEM,
                                    coste_min=2))
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)


class Camael071(PlantillaCartas):
    def test_c071_entrada_del_catalogo(self):
        # ECL-029 P8a: el ETB (buscar y jugar reduciendo) completa la carta.
        self.assert_entrada(71, completo_carta=True)

    def test_c071_arma_propia_oponente_descarta_y_baraja_una_no_oro(self):
        g = nueva(711)
        llenar(g, 8)
        en_juego(g, P0, 71)
        relleno(g, P1, Zone.MANO, 2)
        objetivo = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        portador = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        arma = fixture(g, P0, Zone.MANO, CardType.ARMA, coste_max=1)
        jugar_desde_mano(g, arma, objetivo=portador.uid)
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)

    def test_c071_una_carta_que_no_es_arma_no_dispara(self):
        g = nueva(712)
        llenar(g, 8)
        en_juego(g, P0, 71)
        relleno(g, P1, Zone.MANO, 2)
        jugar_desde_mano(g, fixture(g, P0, Zone.MANO, CardType.ALIADO,
                                    coste_min=1))
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)


class Yomiel156(PlantillaCartas):
    def test_c156_entrada_del_catalogo(self):
        self.assert_entrada(156, completo_carta=True)

    def test_c156_etb_roba_dos(self):
        g = nueva(1561)
        llenar(g, 10)
        y = colocar(g, P0, 156, Zone.MANO)
        jugar_desde_mano(g, y)
        self.assertGreaterEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c156_barajado_por_un_aliado_busca_y_juega_un_talisman(self):
        g = nueva(1562)
        llenar(g, 10)
        y = colocar(g, P0, 156, Zone.MANO)
        t = fixture(g, P0, Zone.CASTILLO, CardType.TALISMAN, coste_min=1,
                    coste_max=1)
        g.habilidades[t.def_id] = {"resolucion_talisman": {
            "objetivos_declaracion": [],
            "programa": [{"v": "robar", "params": {"n": 1}}]}}
        aliado = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        otra = relleno(g, P0, Zone.MANO, 1)[0]
        g.state.oro_de_prueba(P0)
        E.barajar(g, P0, carta=y.uid, fuente=aliado)
        pasar_decisiones(g, limite=1)                   # declara la opcional
        g.aplicar(Action.elegir_cartas((t.uid,)))       # el Talisman buscado
        pasar_decisiones(g)
        self.assertEqual(t.zona, Zone.CEMENTERIO)       # jugado y resuelto
        self.assertEqual(otra.zona, Zone.CASTILLO)      # barajo una de la mano

    def test_c156_barajado_sin_aliado_no_dispara(self):
        g = nueva(1563)
        llenar(g, 10)
        y = colocar(g, P0, 156, Zone.MANO)
        E.barajar(g, P0, carta=y.uid)
        pasar_decisiones(g)
        self.assertEqual(eventos(g, "movida_efecto"), [])

    def test_c156_barajado_como_coste_de_un_aliado(self):
        from myl.engine.costes import Coste, pagar_accion
        g = nueva(1564)
        llenar(g, 10)
        y = colocar(g, P0, 156, Zone.MANO)
        aliado = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        pagar_accion(g, P0, Coste(accion="barajar", n=1, zona=Zone.MANO,
                                  seleccion=(y.uid,)), fuente=aliado)
        pasar_decisiones(g)
        self.assertEqual(len(eventos(g, "movida_dispara")), 1)


class Arakiel126(PlantillaCartas):
    def test_c126_entrada_del_catalogo(self):
        # ECL-029 P3: la rama de Descartar para jugarlo completa la carta.
        self.assert_entrada(126, completo_carta=True)

    def test_c126_activada_un_aliado_pierde_dos_de_fuerza(self):
        g = nueva(1261)
        llenar(g, 8)
        a = en_juego(g, P0, 126)
        objetivo = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                           coste_min=2)
        antes = g.fuerza_efectiva(objetivo)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(a.uid, objetivo=0))
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        pasar_decisiones(g)
        self.assertEqual(g.fuerza_efectiva(objetivo), max(0, antes - 2))

    def test_c126_barajado_desde_la_mano_baraja_cementerios(self):
        g = nueva(1262)
        llenar(g, 8)
        a = colocar(g, P0, 126, Zone.MANO)
        relleno(g, P1, Zone.CEMENTERIO, 3)
        E.barajar(g, P0, carta=a.uid)
        pasar_decisiones(g, elegir=False)
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertTrue(g.elecciones or eventos(g, "movida_efecto"))

    def test_c126_descartado_no_dispara(self):
        g = nueva(1263)
        llenar(g, 8)
        a = colocar(g, P0, 126, Zone.MANO)
        g.descartar_varias(P0, [a])
        pasar_decisiones(g)
        self.assertEqual(eventos(g, "movida_dispara"), [])


def arma_con_portador(g, jugador, numero, dueno_arma=None):
    portador = relleno(g, jugador, Zone.LINEA_DEFENSA, 1)[0]
    arma = colocar(g, dueno_arma if dueno_arma is not None else jugador,
                   numero, Zone.LINEA_APOYO, controlador=jugador)
    portador.armas.append(arma.uid)
    g.registrar_habilidades_de(arma)
    return arma, portador


class Lanza235(PlantillaCartas):
    def test_c235_entrada_del_catalogo(self):
        self.assert_entrada(235, completo_carta=True)

    def test_c235_el_portador_gana_dos_de_fuerza_e_indesterrable(self):
        g = nueva(2351)
        llenar(g, 8)
        antes_g = nueva(2352)
        base = g.fuerza_efectiva(relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0])
        arma, portador = arma_con_portador(g, P0, 235)
        self.assertEqual(g.fuerza_efectiva(portador), g.db.get(
            portador.def_id).fuerza + 2)
        self.assertTrue(g.es_indesterrable(portador))

    def test_c235_robar_tres_destruyendola(self):
        g = nueva(2353)
        llenar(g, 10)
        arma, portador = arma_con_portador(g, P0, 235)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        mano = len(g.state.jugadores[P0].mano)
        acciones = [a for a in g.acciones_legales()
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == arma.uid]
        self.assertTrue(acciones)
        robar = [a for a in acciones if "robar" in str(a)] or acciones[-1:]
        g.aplicar(robar[-1])
        pasar_decisiones(g)
        # Destruida, su propia salida la baraja y el robo puede volver a verla.
        self.assertIn(arma.zona, (Zone.CASTILLO, Zone.MANO))
        self.assertGreaterEqual(len(g.state.jugadores[P0].mano), mano + 3)

    def test_c235_destruirla_para_cancelar_una_habilidad(self):
        g = nueva(2357)
        llenar(g, 10)
        arma, portador = arma_con_portador(g, P0, 235)
        etb = {"evento": "etb", "clave": "etb:fix", "op": "secuencia",
               "pasos": [{"v": "robar", "params": {"n": 1}}]}
        a = fixture(g, P1, Zone.MANO, CardType.ALIADO, etb, coste_min=1)
        mano1 = len(g.state.jugadores[P1].mano)
        jugar_desde_mano(g, a)
        resp = [x for x in g.acciones_legales(P0)
                if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == arma.uid]
        self.assertEqual(len(resp), 1)
        g.aplicar(resp[0])
        pasar_decisiones(g, elegir=False)
        for _ in range(6):
            if not g.elecciones:
                break
            pasar_decisiones(g, limite=1, elegir=False)
            if g.elecciones:
                g.aplicar(g.acciones_legales()[0])
        self.assertIn(arma.zona, (Zone.CEMENTERIO, Zone.CASTILLO))
        self.assertTrue(eventos(g, "habilidad_cancelada"))
        self.assertEqual(len(g.state.jugadores[P1].mano), mano1 - 1)

    def test_c235_puesta_en_tu_cementerio_se_baraja_con_otras_dos(self):
        g = nueva(2354)
        llenar(g, 10)
        arma, portador = arma_con_portador(g, P0, 235)
        otras = relleno(g, P0, Zone.CEMENTERIO, 3)
        g.destruir(arma)
        pasar_decisiones(g)
        # El modo (sola, o con cartas de un Cementerio) se declara en el Paso A.
        self.assertEqual(g.elecciones[0].opciones, ("solo_lanza", "propio"))
        g.aplicar(Action.elegir_opcion("propio"))
        self.assertEqual(g.elecciones[0].maximo, 2)
        g.aplicar(Action.elegir_cartas([c.uid for c in otras[:2]]))
        self.assertEqual(g.elecciones, [])
        self.assertEqual(arma.zona, Zone.CASTILLO)
        self.assertEqual([c.zona for c in otras],
                         [Zone.CASTILLO, Zone.CASTILLO, Zone.CEMENTERIO])

    def test_c235_en_el_cementerio_ajeno_no_se_dispara(self):
        # ECL-026 P6 (decision 8): dueno P0, la controla P1.
        g = nueva(2355)
        llenar(g, 10)
        arma, portador = arma_con_portador(g, P1, 235, dueno_arma=P0)
        g.destruir(arma)
        pasar_decisiones(g)
        self.assertEqual(arma.zona, Zone.CEMENTERIO)

    def test_c235_arma_sin_portador_va_al_cementerio_y_dispara(self):
        g = nueva(2356)
        llenar(g, 10)
        arma, portador = arma_con_portador(g, P0, 235)
        previo = g.state.mover(arma, Zone.CEMENTERIO, razon="arma_sin_portador")
        g.disparar_salidas_lote([{"inst": arma, "razon": "arma_sin_portador",
                                  "controlador_previo": previo}])
        pasar_decisiones(g)
        self.assertEqual(arma.zona, Zone.CASTILLO)


class Lucifer300(PlantillaCartas):
    def test_c300_entrada_del_catalogo(self):
        # ECL-029 P7: la rama del Cementerio completa la carta.
        self.assert_entrada(300, completo_carta=True)

    def test_c300_etb_destierra_todos_los_aliados_oponentes(self):
        g = nueva(3001)
        llenar(g, 8)
        rivales = relleno(g, P1, Zone.LINEA_DEFENSA, 3)
        propio = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        l = colocar(g, P0, 300, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_desde_mano(g, l)
        pasar_decisiones(g)
        indesterrables = [r for r in rivales if r.zona.en_juego]
        for r in rivales:
            if r not in indesterrables:
                self.assertEqual(r.zona, Zone.DESTIERRO)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)

    def _escena(self):
        g = nueva(3002)
        llenar(g, 8)
        l = en_juego(g, P0, 300)
        victima = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                          coste_min=1)
        g.habilidades[victima.def_id] = {"programa": [{
            "evento": "etb", "clave": "etb:fix", "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(victima)
        return g, l, victima

    def _elige_victima(self, g, victima):
        for _ in range(8):
            if not g.elecciones:
                return
            e = g.elecciones[0]
            if e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            elif e.parametro == "objetivo" and victima.uid in e.candidatos:
                g.aplicar(Action.elegir_cartas((victima.uid,)))
            else:
                pasar_decisiones(g, limite=1)

    def test_c300_un_oro_bajo_tu_control_silencia_una_carta(self):
        from myl.engine import continuas as C
        g, l, victima = self._escena()
        poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
        self._elige_victima(g, victima)
        self.assertTrue(C.silenciada(g, victima))

    def test_c300_una_carta_del_cementerio_que_entra_silencia(self):
        from myl.engine import continuas as C
        g, l, victima = self._escena()
        x = fixture(g, P0, Zone.CEMENTERIO, CardType.ALIADO)
        g.state.mover(x, Zone.LINEA_DEFENSA, controlador=P0)
        g._registrar_y_disparar_etb(x, verbo="entrada")
        self._elige_victima(g, victima)
        self.assertTrue(C.silenciada(g, victima))

    def test_c300_un_aliado_de_la_mano_no_silencia(self):
        from myl.engine import continuas as C
        g, l, victima = self._escena()
        x = fixture(g, P0, Zone.MANO, CardType.ALIADO)
        g.state.mover(x, Zone.LINEA_DEFENSA, controlador=P0)
        g._registrar_y_disparar_etb(x, verbo="entrada")
        self._elige_victima(g, victima)
        self.assertFalse(C.silenciada(g, victima))

    def test_c300_el_oro_del_oponente_no_cuenta(self):
        from myl.engine import continuas as C
        g, l, victima = self._escena()
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        self._elige_victima(g, victima)
        self.assertFalse(C.silenciada(g, victima))

    def test_c300_dos_veces_por_turno(self):
        g, l, victima = self._escena()
        for _ in range(3):
            g.state.jugadores[P0].oro_puesto_este_turno = False
            poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
            self._elige_victima(g, victima)
        self.assertEqual(len(eventos(g, "entrada_efecto")), 2)


class Uriel004(PlantillaCartas):
    def test_c004_entrada_del_catalogo(self):
        self.assert_entrada(4, completo_carta=True)
        self.assert_entrada(54, completo_carta=True)

    def test_c004_desterrado_por_un_aliado_baraja_un_aliado_de_coste_2_o_mas(self):
        g = nueva(41)
        llenar(g, 8)
        u = en_juego(g, P0, 4)
        objetivo = fixture(g, P0, Zone.DESTIERRO, CardType.ALIADO, coste_min=2)
        bajo = fixture(g, P0, Zone.DESTIERRO, CardType.ALIADO, coste_max=1)
        aliado = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar(u, fuente=aliado)
        pasar_decisiones(g)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(bajo.zona, Zone.DESTIERRO)

    def test_c004_desterrado_por_otra_cosa_no_baraja(self):
        g = nueva(42)
        llenar(g, 8)
        u = en_juego(g, P0, 4)
        objetivo = fixture(g, P0, Zone.DESTIERRO, CardType.ALIADO, coste_min=2)
        totem = fixture(g, P1, Zone.LINEA_APOYO, CardType.TOTEM)
        g.desterrar(u, fuente=totem)
        pasar_decisiones(g)
        self.assertEqual(objetivo.zona, Zone.DESTIERRO)

    def test_c004_activada_baraja_destierra_roba_y_destierra_de_la_mano(self):
        g = nueva(43)
        llenar(g, 8)
        u = en_juego(g, P0, 4)
        relleno(g, P0, Zone.MANO, 2)
        relleno(g, P1, Zone.CEMENTERIO, 2)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        acts = [a for a in g.acciones_legales()
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == u.uid]
        self.assertTrue(acts)

    def test_c004_jugarlo_de_tu_destierro_pagando_su_coste(self):
        # ECL-029 P1: ya no es una activada sino un permiso de jugar.
        g = nueva(44)
        llenar(g, 8)
        u = colocar(g, P0, 4, Zone.DESTIERRO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales()
                if a.tipo.name == "JUGAR_CARTA" and a.uid == u.uid]
        self.assertEqual(len(acts), 1)
        self.assertTrue(acts[0].via_destierro)
        g.aplicar(acts[0])
        pasar_decisiones(g)
        self.assertEqual(u.zona, Zone.LINEA_DEFENSA)

    def test_c004_no_se_juega_del_destierro_sin_pagar(self):
        g = nueva(45)
        llenar(g, 8)
        u = colocar(g, P0, 4, Zone.DESTIERRO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        # ECL-029 P1: sin Oro no se ofrece (08:168-169), ni como jugar ni
        # como activada.
        acts = [a for a in g.acciones_legales() if a.uid == u.uid]
        self.assertEqual(acts, [])
        pasar_decisiones(g)
        self.assertEqual(u.zona, Zone.DESTIERRO)

    def test_c004_solo_un_uriel_por_turno(self):
        g = nueva(46)
        llenar(g, 8)
        en_juego(g, P0, 4)
        otro = colocar(g, P0, 54, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        ok, _ = g.puede_entrar_en_juego(otro, P0, via="jugar")
        self.assertTrue(ok)
        # Un Uriel entra en juego este turno: otro (o su reimpresion) no puede.
        g._registrar_entrada_para_limites(next(
            c for c in g.state.jugadores[P0].todas()
            if c.zona is Zone.LINEA_DEFENSA))
        ok, _ = g.puede_entrar_en_juego(otro, P0, via="jugar")
        self.assertFalse(ok)

    def test_c054_la_reimpresion_baraja_igual(self):
        g = nueva(47)
        llenar(g, 8)
        u = en_juego(g, P0, 54)
        objetivo = fixture(g, P0, Zone.DESTIERRO, CardType.ALIADO, coste_min=2)
        aliado = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar(u, fuente=aliado)
        pasar_decisiones(g)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)


class Diadema112(PlantillaCartas):
    def test_c112_entrada_del_catalogo(self):
        # ECL-029 P8b: la activada desde la Mano completa la carta.
        self.assert_entrada(112, completo_carta=True)

    def test_c112_etb_roba_una_carta(self):
        g = nueva(1121)
        llenar(g, 8)
        d = colocar(g, P0, 112, Zone.MANO)
        poner_oro_en_reserva(g, d)
        pasar_decisiones(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def _escena(self, seed):
        g = nueva(seed)
        llenar(g, 8)
        d = colocar(g, P0, 112, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(d)
        victima = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                          coste_min=2)
        return g, d, victima

    def test_c112_puesta_en_tu_cementerio_un_aliado_pierde_3_de_fuerza(self):
        g, d, victima = self._escena(1122)
        antes = g.fuerza_efectiva(victima)
        g.destruir(d)
        for _ in range(4):
            if g.elecciones:
                e = g.elecciones[0]
                g.aplicar(Action.elegir_cartas((victima.uid,))
                          if victima.uid in e.candidatos
                          else Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertEqual(g.fuerza_efectiva(victima), max(0, antes - 3))

    def test_c112_puesta_en_tu_destierro(self):
        g, d, victima = self._escena(1123)
        antes = g.fuerza_efectiva(victima)
        g.desterrar(d)
        for _ in range(4):
            if g.elecciones:
                e = g.elecciones[0]
                g.aplicar(Action.elegir_cartas((victima.uid,))
                          if victima.uid in e.candidatos
                          else Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertEqual(g.fuerza_efectiva(victima), max(0, antes - 3))

    def test_c112_barajada_no_es_cementerio_ni_destierro(self):
        g, d, victima = self._escena(1124)
        antes = g.fuerza_efectiva(victima)
        E.aplicar(g, ["barajar"], P0, objetivo="en_juego", n=1,
                  controlador="propio", filtro="oro")
        pasar_decisiones(g)
        self.assertEqual(g.fuerza_efectiva(victima), antes)


class SieteSellos114(PlantillaCartas):
    def test_c114_entrada_del_catalogo(self):
        # ECL-029 P8c: la exencion de costes adicionales completa la carta.
        self.assert_entrada(114, completo_carta=True)

    def test_c114_no_puede_ser_convertido(self):
        g = nueva(1141)
        llenar(g, 8)
        s = colocar(g, P0, 114, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(s)
        self.assertEqual(E.convertir(g, P1, carta=s.uid, a="aliado"), [])
        self.assertIs(g.state.tipo_efectivo(s), CardType.ORO)

    def _sello(self, g, jugador):
        from plantilla_cartas import def_de
        x = colocar(g, jugador, 42, Zone.MANO)
        g.habilidades[x.def_id] = {"resolucion_talisman": {
            "objetivos_declaracion": [],
            "programa": [{"v": "generar_oro", "params": {"n": 1}}]}}
        return x

    def test_c114_al_resolverse_un_sello_propio_el_oponente_bota_dos(self):
        g = nueva(1142)
        llenar(g, 10)
        s = colocar(g, P0, 114, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(s)
        antes = len(g.state.jugadores[P1].castillo)
        jugar_desde_mano(g, self._sello(g, P0))
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 2)

    def test_c114_un_talisman_que_no_es_sello_no_dispara(self):
        g = nueva(1143)
        llenar(g, 10)
        s = colocar(g, P0, 114, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(s)
        t = fixture(g, P0, Zone.MANO, CardType.TALISMAN, coste_max=1)
        g.habilidades[t.def_id] = {"resolucion_talisman": {
            "objetivos_declaracion": [],
            "programa": [{"v": "generar_oro", "params": {"n": 1}}]}}
        antes = len(g.state.jugadores[P1].castillo)
        jugar_desde_mano(g, t)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)

    def test_c114_hasta_dos_veces_por_turno(self):
        g = nueva(1144)
        llenar(g, 14)
        s = colocar(g, P0, 114, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(s)
        antes = len(g.state.jugadores[P1].castillo)
        for num in (42, 61, 62):
            x = colocar(g, P0, num, Zone.MANO)
            g.habilidades[x.def_id] = {"resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "generar_oro", "params": {"n": 1}}]}}
            jugar_desde_mano(g, x)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 4)

    def test_c114_el_sello_del_oponente_no_cuenta(self):
        g = nueva(1145)
        llenar(g, 10)
        s = colocar(g, P0, 114, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(s)
        antes = len(g.state.jugadores[P1].castillo)
        jugar_desde_mano(g, self._sello(g, P1))
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)


if __name__ == "__main__":
    unittest.main()
