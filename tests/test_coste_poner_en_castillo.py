"""Contrato de poner_en_castillo como coste de una habilidad activada.

Las habilidades de esta suite son fixtures locales; no conectan cartas del
catálogo ni declaran que el verbo completo esté cerrado.
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine import continuas as C
from myl.engine.costes import (
    Coste, CosteNoPagable, coste_activacion_declarado, pagar_accion,
    puede_pagar_accion,
)
from myl.engine.efectos import EFECTOS
from myl.engine.game import GameError
from myl.engine.state import ErrorDeInvariante
from myl.engine.timing import TP
from myl.engine.triggers import Disparador


DB = CardDb.load()
POST = "_test_coste_poner_en_castillo_post"
SALIDA = "_test_coste_poner_en_castillo_salida"


def nueva(seed: int = 18371) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 13, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    st = g.state
    st.turno_de = 0
    st.activo = 0
    st.inactivo = 1
    st.turno = max(2, st.turno)
    st.tp = TP.VIGILIA_LIBRE
    for jugador in st.jugadores:
        for zona in Zone:
            jugador.zona(zona).clear()
        jugador.creditos_oro_virtual.clear()
    g.elecciones.clear()
    st.log.clear()
    return g


def def_tipo(tipo: CardType, coste: int | None = None):
    return next(
        carta for carta in DB.by_type(tipo)
        if coste is None or carta.coste_oro == coste
    )


def carta(
    g: Game, tipo: CardType = CardType.ALIADO, *, owner: int = 0,
    controller: int | None = None, zona: Zone = Zone.LINEA_DEFENSA,
    coste: int | None = None,
) -> CardInst:
    if controller is None and zona.en_juego:
        controller = owner
    d = def_tipo(tipo, coste)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=controller, zona=zona, texto_flags=d.texto_flags,
    )
    tenedor = controller if zona.en_juego and controller is not None else owner
    g.state.jugadores[tenedor].zona(zona).append(inst)
    return inst


def set_activada(g: Game, fuente: CardInst, coste: dict, *, programa=None,
                 clave: str = "fixture:poner_en_castillo") -> None:
    g.habilidades[fuente.def_id] = {
        "activadas": [{
            "clave": clave,
            "coste": coste,
            "una_vez_por_turno": True,
            "programa": list(programa or [{"v": POST}]),
        }],
    }


def foto(g: Game):
    st = g.state
    return (
        tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        tuple((c.uid, c.identidad_copia, tuple(c.habilidades_usadas.items()))
              for j in st.jugadores for z in Zone for c in j.zona(z)),
        tuple((j.indice, tuple(c.identificador for c in j.creditos_oro_virtual),
               tuple((c.uid, c.identidad_copia) for c in j.reserva_oro),
               tuple(c.uid for c in j.oro_pagado)) for j in st.jugadores),
        tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events),
        tuple(g.elecciones), st.rng.getstate(),
    )


class CostePonerEnCastillo(unittest.TestCase):
    def setUp(self):
        self.addCleanup(EFECTOS.pop, POST, None)
        self.addCleanup(EFECTOS.pop, SALIDA, None)

    def test_01_declaracion_canonica_exige_posicion_y_acepta_topes_validos(self):
        coste = coste_activacion_declarado({
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "posicion": "tope",
        })
        self.assertEqual(coste.accion, "poner_en_castillo")
        self.assertEqual(coste.posicion, "tope")
        self.assertEqual(
            coste_activacion_declarado({
                "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
                "posicion": "fondo",
            }).posicion,
            "fondo",
        )
        with self.assertRaises(CosteNoPagable):
            coste_activacion_declarado({
                "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            })

    def test_02_paga_al_castillo_del_dueno_y_no_baraja(self):
        g = nueva()
        objetivo = carta(g, owner=1, controller=0)
        previo = carta(g, CardType.ALIADO, owner=1, zona=Zone.CASTILLO)
        coste = Coste(
            accion="poner_en_castillo", n=1, posicion="tope",
            seleccion=(objetivo.uid,),
        )
        pagable, motivo = puede_pagar_accion(g, 0, coste)
        self.assertTrue(pagable, motivo)
        pagado = pagar_accion(g, 0, coste)
        self.assertEqual(pagado.cartas, [objetivo.uid])
        self.assertEqual([c.uid for c in g.state.jugadores[1].castillo],
                         [objetivo.uid, previo.uid])
        self.assertFalse(g.state.log.of_type("barajar_castillo"))
        self.assertEqual(pagado.estado, "pagado")

    def test_03_fondo_conserva_la_posicion_de_la_operacion(self):
        g = nueva()
        objetivo = carta(g)
        previo = carta(g, CardType.ALIADO, zona=Zone.CASTILLO)
        resultado = pagar_accion(g, 0, Coste(
            accion="poner_en_castillo", n=1, posicion="fondo",
            seleccion=(objetivo.uid,),
        ))
        self.assertEqual(resultado.estado, "pagado")
        self.assertEqual([c.uid for c in g.state.jugadores[0].castillo],
                         [previo.uid, objetivo.uid])

    def test_04_pago_ambiguo_exige_seleccion_y_consulta_sigue_pura(self):
        g = nueva()
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        coste = Coste(accion="poner_en_castillo", n=1, posicion="tope")
        antes = foto(g)
        for _ in range(2):
            pagable, motivo = puede_pagar_accion(g, 0, coste)
            self.assertTrue(pagable, motivo)
            self.assertIn("elegir", motivo.lower())
        self.assertEqual(foto(g), antes)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)
        self.assertNotEqual(a.uid, b.uid)

    def test_05_seleccion_invalida_no_cobra_oro_ni_mueve(self):
        g = nueva()
        objetivo = carta(g)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        antes = foto(g)
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=1,
            posicion="tope", seleccion=(999999,),
        )
        pagable, _ = puede_pagar_accion(g, 0, coste)
        self.assertFalse(pagable)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)
        self.assertIn(objetivo.uid, [c.uid for c in g.state.jugadores[0].linea_defensa])
        self.assertIn(oro.uid, [c.uid for c in g.state.jugadores[0].reserva_oro])

    def test_06_cero_no_mueve_ni_abre_orden_y_admite_oro(self):
        g = nueva()
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        antes_rng = g.rng.getstate()
        res = pagar_accion(g, 0, Coste(
            oro=1, accion="poner_en_castillo", n=0, posicion="fondo",
        ))
        self.assertEqual(res.estado, "pagado")
        self.assertEqual(g.rng.getstate(), antes_rng)
        self.assertEqual(g.state.jugadores[0].oro_pagado[0].uid, oro.uid)
        self.assertFalse(g.elecciones)
        antes = foto(g)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, Coste(
                oro=0, accion="poner_en_castillo", n=0, posicion="tope",
                seleccion=(123,),
            ))
        self.assertEqual(foto(g), antes)

    def test_07_cantidad_posicion_y_origen_invalidos_se_rechazan(self):
        g = nueva()
        cantidades_invalidas = (
            Coste(accion="poner_en_castillo", n=True, posicion="tope"),
            Coste(accion="poner_en_castillo", n=1.5, posicion="tope"),
            Coste(accion="poner_en_castillo", n=-1, posicion="tope"),
        )
        for coste in cantidades_invalidas:
            with self.subTest(coste=coste):
                antes = foto(g)
                with self.assertRaises((TypeError, ValueError)):
                    puede_pagar_accion(g, 0, coste)
                with self.assertRaises((CosteNoPagable, TypeError, ValueError)):
                    pagar_accion(g, 0, coste)
                self.assertEqual(foto(g), antes)

        configuraciones_invalidas = (
            Coste(accion="poner_en_castillo", n=1, posicion="Tope"),
            Coste(accion="poner_en_castillo", n=1, posicion="tope", zona=Zone.MANO),
            Coste(accion="poner_en_castillo", n=1, posicion="tope", zona=Zone.CEMENTERIO),
            Coste(accion="poner_en_castillo", n=1, posicion="tope", zona=Zone.CASTILLO),
        )
        for coste in configuraciones_invalidas:
            with self.subTest(coste=coste):
                antes = foto(g)
                pagable, _ = puede_pagar_accion(g, 0, coste)
                self.assertFalse(pagable)
                with self.assertRaises((CosteNoPagable, TypeError, ValueError)):
                    pagar_accion(g, 0, coste)
                self.assertEqual(foto(g), antes)

    def test_08_rechaza_seleccion_estricta_duplicada_y_fuera_de_alcance(self):
        g = nueva()
        a = carta(g)
        rival = carta(g, owner=1, controller=1)
        casos = (
            (a.uid, a.uid), (True,), (float(a.uid),), (str(a.uid),),
            (rival.uid,), (999999,),
        )
        for seleccion in casos:
            with self.subTest(seleccion=seleccion):
                antes = foto(g)
                coste = Coste(
                    accion="poner_en_castillo", n=1, posicion="fondo",
                    seleccion=seleccion,
                )
                self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(g, 0, coste)
                self.assertEqual(foto(g), antes)

    def test_09_filtro_tipo_y_coste_reutiliza_el_selector_comun(self):
        g = nueva()
        bajo = carta(g, CardType.ALIADO, coste=1)
        legal = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE, coste=3)
        coste = Coste(
            accion="poner_en_castillo", n=1, posicion="tope",
            filtro={"tipo": CardType.ALIADO, "coste_min": 2,
                    "coste_max": 3},
            seleccion=(legal.uid,),
        )
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        pagado = pagar_accion(g, 0, coste)
        self.assertEqual(pagado.cartas, [legal.uid])
        self.assertIn(bajo, g.state.jugadores[0].linea_defensa)

    def test_10_excluye_carta_siendose_jugada_y_movimiento_bloqueado(self):
        g = nueva()
        jugandose = carta(g)
        jugandose.jugandose = True
        self.assertFalse(puede_pagar_accion(g, 0, Coste(
            accion="poner_en_castillo", n=1, posicion="tope",
            seleccion=(jugandose.uid,),
        ))[0])

        protegida = carta(g, zona=Zone.LINEA_ATAQUE)
        protegida.no_puede_salir_hasta_turno = g.state.turno + 1
        self.assertFalse(puede_pagar_accion(g, 0, Coste(
            accion="poner_en_castillo", n=1, posicion="tope",
            seleccion=(protegida.uid,),
        ))[0])

    def test_11_portador_y_arma_no_se_cuentan_como_dos_costes(self):
        g = nueva()
        portador = carta(g, CardType.ALIADO)
        arma = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE)
        portador.armas.append(arma.uid)
        coste = Coste(
            accion="poner_en_castillo", n=2, posicion="tope",
            seleccion=(portador.uid, arma.uid),
        )
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)

    def test_12_unico_objetivo_con_armas_arrastra_y_separa_una_sola_vez(self):
        g = nueva()
        portador = carta(g, CardType.ALIADO)
        arma_a = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE)
        arma_b = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA)
        # El escenario necesita DOS Armas anexadas para probar que el
        # arrastre las separa una sola vez. La capacidad 2 es una concesion
        # legitima del fixture (B2), no una forma de saltarse el limite por
        # defecto: sin esta declaracion el portador solo admitiria una.
        g.continuas_declaradas[portador.def_id] = [C._Declaracion(
            clave="fixture:capacidad_dos_para_el_coste",
            texto="El portador puede portar dos Armas.",
            ambito="fuente",
            efectos=[{"tipo": "capacidad_armas", "n": 2}],
            condiciones=[],
        )]
        portador.armas.extend((arma_a.uid, arma_b.uid))
        coste = Coste(
            accion="poner_en_castillo", n=1, posicion="fondo",
            seleccion=(portador.uid,),
        )
        pago = pagar_accion(g, 0, coste)
        self.assertEqual(pago.cartas, [portador.uid])
        self.assertEqual(pago.estado, "pendiente_decision")
        self.assertEqual(set(pago.resolucion_poner_en_castillo["arrastradas"]),
                         {arma_a.uid, arma_b.uid})
        self.assertEqual(len(g.elecciones), 1)
        self.assertTrue(g.elecciones[0].privada)
        for uid in (portador.uid, arma_a.uid, arma_b.uid):
            g.aplicar(Action.elegir_orden(uid))
        self.assertFalse(g.elecciones)
        self.assertEqual(set(c.uid for c in g.state.jugadores[0].castillo),
                         {portador.uid, arma_a.uid, arma_b.uid})
        movimientos = [e for e in g.state.log.events if e.tipo == "mover"
                       and e.datos.get("carta") in
                       {portador.uid, arma_a.uid, arma_b.uid}]
        self.assertEqual(len(movimientos), 3)

    def test_13_arma_directa_se_desvincula_y_no_mueve_al_portador(self):
        g = nueva()
        portador = carta(g, CardType.ALIADO)
        arma = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE)
        portador.armas.append(arma.uid)
        pago = pagar_accion(g, 0, Coste(
            accion="poner_en_castillo", n=1, posicion="tope",
            seleccion=(arma.uid,),
        ))
        self.assertEqual(pago.cartas, [arma.uid])
        self.assertEqual(portador.armas, [])
        self.assertEqual(portador.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(arma.zona, Zone.CASTILLO)

    def test_14_oro_fisico_y_virtual_se_validan_y_cobran_en_paquete(self):
        g = nueva()
        objetivo = carta(g)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        g.state.generar_oro_virtual(0, 1)
        res = pagar_accion(g, 0, Coste(
            oro=2, accion="poner_en_castillo", n=1, posicion="fondo",
            seleccion=(objetivo.uid,),
        ))
        self.assertEqual(res.estado, "pagado")
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
        self.assertEqual([c.uid for c in g.state.jugadores[0].oro_pagado], [oro.uid])
        self.assertEqual(objetivo.zona, Zone.CASTILLO)

    def test_15_oro_fisico_consumido_no_cuenta_como_carta_del_paquete(self):
        g = nueva()
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=1, posicion="tope",
            seleccion=(oro.uid,),
        )
        antes = foto(g)
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)

    def test_16_orden_pendiente_no_cobra_ni_compromete_habilidad(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g, CardType.ALIADO)
        b = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE)
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        antes_oro = tuple(c.uid for c in g.state.jugadores[0].reserva_oro)
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.state.jugadores[0].reserva_oro, [oro])
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        self.assertEqual(antes_oro, (oro.uid,))
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))
        self.assertFalse(g.elecciones)
        self.assertNotIn(oro.uid, [c.uid for c in g.state.jugadores[0].reserva_oro])
        self.assertEqual([c.uid for c in g.state.jugadores[0].castillo][:2],
                         [b.uid, a.uid])

    def test_17_activacion_unica_ejecuta_efecto_una_vez_despues_del_pago(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        objetivo = carta(g, CardType.ALIADO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "posicion": "fondo", "filtro": CardType.ALIADO,
        })
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(objetivo.uid,)))
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(objetivo.zona, Zone.CASTILLO)

    def test_18_proteccion_adquirida_mientras_espera_rechaza_sin_cobro(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertTrue(g.elecciones)
        b.no_puede_salir_hasta_turno = g.state.turno + 1
        before = tuple(c.uid for c in g.state.jugadores[0].reserva_oro)
        g.aplicar(Action.elegir_orden(a.uid))
        g.aplicar(Action.elegir_orden(b.uid))
        self.assertEqual(before, (oro.uid,))
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro), before)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)

    def test_19_habilidad_de_salida_espera_antes_del_programa_exterior(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        objetivo = carta(g)
        segunda = carta(g, zona=Zone.LINEA_ATAQUE)
        ejecuciones = []
        reentradas = []
        def salida(game, jugador, **params):
            try:
                game.aplicar(Action.habilidad(
                    fuente.uid, seleccion=(segunda.uid,),
                ))
            except GameError:
                reentradas.append("rechazada")
            from myl.engine.elecciones import EleccionPendiente, TipoEleccion
            pend = EleccionPendiente(
                clave="coste_poner_salida", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="resolver salida",
                opciones=("ok",), parametro="respuesta",
            )
            game.elecciones.append(pend)
            return {"pendientes": [pend], "hecho": {}, "errores": {}}
        EFECTOS[SALIDA] = salida
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append(jugador) or {}
        )
        g.registro.registrar(objetivo.uid, Disparador(
            "salida", "fixture:salida_poner", [SALIDA], abre_ventana=False,
        ))
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "posicion": "fondo", "filtro": CardType.ALIADO,
        })
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(objetivo.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(reentradas, ["rechazada"])
        self.assertEqual(segunda.zona, Zone.LINEA_ATAQUE)
        self.assertIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        g.aplicar(Action.elegir_opcion("ok"))
        self.assertFalse(g.elecciones)
        self.assertEqual(ejecuciones, [0])

    def test_20_unica_seleccion_se_autoselecciona_sin_rng(self):
        g = nueva()
        unica = carta(g)
        coste = Coste(accion="poner_en_castillo", n=1, posicion="tope")
        antes = foto(g)
        self.assertEqual(puede_pagar_accion(g, 0, coste), (True, ""))
        self.assertEqual(foto(g), antes)
        pago = pagar_accion(g, 0, coste)
        self.assertEqual(pago.cartas, [unica.uid])
        self.assertEqual(unica.zona, Zone.CASTILLO)

    def test_21_eleccion_de_creditos_revalida_y_paga_una_sola_vez(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        objetivo = carta(g)
        objetivo_b = carta(g, zona=Zone.LINEA_ATAQUE)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "fondo", "filtro": CardType.ALIADO,
        })
        g.state.generar_oro_virtual(0, 1, duracion="fin_turno")
        g.state.generar_oro_virtual(
            0, 1, duracion="comienzo_proximo_turno",
        )
        creditos = g.state.jugadores[0].creditos_oro_virtual
        opciones_antes = tuple(c.cantidad for c in creditos)

        g.aplicar(Action.habilidad(
            fuente.uid, seleccion=(objetivo_b.uid, objetivo.uid),
        ))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(tuple(c.cantidad for c in creditos), opciones_antes)
        self.assertEqual(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        pendiente = g.elecciones[0]
        self.assertGreaterEqual(len(pendiente.opciones), 2)

        g.aplicar(Action.elegir_opcion(pendiente.opciones[0]))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(tuple(c.cantidad for c in creditos), opciones_antes)
        self.assertEqual(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(objetivo_b.zona, Zone.LINEA_ATAQUE)
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        g.aplicar(Action.elegir_orden(objetivo_b.uid))
        g.aplicar(Action.elegir_orden(objetivo.uid))
        self.assertFalse(g.elecciones)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(objetivo_b.zona, Zone.CASTILLO)
        self.assertEqual(sum(c.cantidad for c in creditos), 1)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)

    def test_22_fuente_pagada_se_limpia_y_no_recibe_uso_de_la_copia_anterior(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "posicion": "tope", "filtro": CardType.TOTEM,
        })
        copia_inicial = fuente.identidad_copia

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(fuente.uid,)))
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(fuente.zona, Zone.CASTILLO)
        self.assertNotEqual(fuente.identidad_copia, copia_inicial)
        self.assertFalse(fuente.habilidades_usadas)

        g.state.mover(
            fuente, Zone.LINEA_APOYO, controlador=0,
            razon="reentrada_fuente_coste_poner_test",
        )
        self.assertFalse(fuente.habilidades_usadas)
        self.assertTrue(g.puede_activar_habilidad(
            fuente, "fixture:poner_en_castillo",
        )[0])

    def test_23_seleccion_ausente_ambigua_rechaza_antes_de_elegir_creditos(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        carta(g)
        carta(g, zona=Zone.LINEA_ATAQUE)
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "oro": 1, "posicion": "fondo", "filtro": CardType.ALIADO,
        })
        g.state.generar_oro_virtual(0, 1, duracion="fin_turno")
        g.state.generar_oro_virtual(
            0, 1, duracion="comienzo_proximo_turno",
        )
        antes = foto(g)

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid))

        self.assertEqual(foto(g), antes)
        self.assertFalse(fuente.habilidades_usadas)

    def test_24_aborto_error_y_derrota_de_salida_no_revierten_coste(self):
        for modo in ("aborto", "error", "derrota"):
            with self.subTest(modo=modo):
                g = nueva()
                fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
                objetivo = carta(g)
                oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
                ejecuciones = []
                clave = f"_test_coste_poner_salida_{modo}"

                def salida(game, jugador, **params):
                    if modo == "aborto":
                        return {"abortar": True}
                    if modo == "error":
                        return {"errores": {"salida": "fallo de prueba"}}
                    game.state.registrar_perdida(1, "derrota_en_salida_coste_poner")
                    return {"hecho": True}

                EFECTOS[clave] = salida
                EFECTOS[clave + "_post"] = lambda game, jugador, **p: (
                    ejecuciones.append(jugador) or {}
                )
                self.addCleanup(EFECTOS.pop, clave, None)
                self.addCleanup(EFECTOS.pop, clave + "_post", None)
                g.registro.registrar(objetivo.uid, Disparador(
                    "salida", f"salida:coste_poner_{modo}", [clave],
                ))
                set_activada(g, fuente, {
                    "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
                    "oro": 1, "posicion": "tope",
                    "filtro": CardType.ALIADO,
                }, programa=[{"v": clave + "_post"}])

                g.aplicar(Action.habilidad(
                    fuente.uid, seleccion=(objetivo.uid,),
                ))

                self.assertEqual(objetivo.zona, Zone.CASTILLO)
                self.assertEqual(oro.zona, Zone.ORO_PAGADO)
                self.assertEqual(ejecuciones, [])
                self.assertIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
                if modo == "derrota":
                    self.assertIsNotNone(g.state.ganador)
                estados = [e.datos.get("estado") for e in
                           g.state.log.of_type("coste_poner_en_castillo_resolucion")]
                self.assertIn(
                    {"aborto": "pagado_abortado", "error": "pagado_fallido",
                     "derrota": "pagado_derrota"}[modo],
                    estados,
                )

    def test_25_varias_salidas_esperan_en_orden_antes_del_efecto(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        objetivo = carta(g)
        orden = []

        def salida_a(game, jugador, **params):
            from myl.engine.elecciones import EleccionPendiente, TipoEleccion
            orden.append("salida_a")
            pend = EleccionPendiente(
                clave="coste_poner_a", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="A", opciones=("seguir",),
            )
            game.elecciones.append(pend)
            return {"pendientes": [pend]}

        def salida_b(game, jugador, **params):
            from myl.engine.elecciones import EleccionPendiente, TipoEleccion
            orden.append("salida_b")
            pend = EleccionPendiente(
                clave="coste_poner_b", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="B", opciones=("seguir",),
            )
            game.elecciones.append(pend)
            return {"pendientes": [pend]}

        EFECTOS["_test_coste_poner_a"] = salida_a
        EFECTOS["_test_coste_poner_b"] = salida_b
        EFECTOS[POST] = lambda game, jugador, **params: (
            orden.append("efecto") or {}
        )
        for nombre in ("_test_coste_poner_a", "_test_coste_poner_b"):
            self.addCleanup(EFECTOS.pop, nombre, None)
        g.registro.registrar(objetivo.uid, Disparador(
            "salida", "salida:coste_poner_a", ["_test_coste_poner_a"],
        ))
        g.registro.registrar(objetivo.uid, Disparador(
            "salida", "salida:coste_poner_b", ["_test_coste_poner_b"],
        ))
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "posicion": "fondo", "filtro": CardType.ALIADO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(objetivo.uid,)))
        # ECL-015 Q1: dos salidas simultaneas del mismo controlador se ordenan.
        while g.elecciones and g.elecciones[0].tipo.value == "orden":
            e = g.elecciones[0]
            g.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        self.assertEqual(orden, ["salida_a"])
        self.assertEqual(objetivo.zona, Zone.CASTILLO)
        self.assertIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        g.aplicar(Action.elegir_opcion("seguir"))
        self.assertEqual(orden, ["salida_a", "salida_b"])
        self.assertEqual(g.elecciones[0].clave, "coste_poner_b")
        g.aplicar(Action.elegir_opcion("seguir"))
        self.assertEqual(orden, ["salida_a", "salida_b", "efecto"])
        self.assertFalse(g.elecciones)

    def test_26_por_defecto_acepta_las_cinco_zonas_en_juego(self):
        origenes = (
            Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
            Zone.RESERVA_ORO, Zone.ORO_PAGADO,
        )
        for indice, origen in enumerate(origenes):
            with self.subTest(origen=origen):
                g = nueva(seed=18371 + indice * 29)
                tipo = CardType.ORO if origen in (
                    Zone.RESERVA_ORO, Zone.ORO_PAGADO,
                ) else CardType.ALIADO
                objetivo = carta(g, tipo, zona=origen)
                coste = Coste(
                    accion="poner_en_castillo", n=1, posicion="fondo",
                    seleccion=(objetivo.uid,),
                )
                self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
                pago = pagar_accion(g, 0, coste)
                self.assertEqual(pago.estado, "pagado")
                self.assertEqual(objetivo.zona, Zone.CASTILLO)

    def _iniciar_activacion_con_orden_pendiente(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        identidad_inicial = g.state.identidad_copia(fuente)
        g.aplicar(Action.habilidad(
            fuente.uid, seleccion=(a.uid, b.uid),
        ))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertEqual(ejecuciones, [])
        return g, fuente, a, b, oro, ejecuciones, identidad_inicial

    def test_27_fuente_fuera_de_juego_durante_orden_rechaza_antes_del_pago(self):
        g, fuente, a, b, oro, ejecuciones, identidad = (
            self._iniciar_activacion_con_orden_pendiente()
        )
        g.state.mover(fuente, Zone.CEMENTERIO,
                      razon="fuente_sale_mientras_espera_orden")

        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(fuente.zona, Zone.CEMENTERIO)
        self.assertNotEqual(g.state.identidad_copia(fuente), identidad)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        self.assertFalse(g.state.jugadores[0].oro_pagado)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

    def test_37_fuente_oro_fisico_con_cantidad_cero_no_recibe_marca_tardia(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 0,
            "oro": 1, "posicion": "tope",
        })
        identidad_inicial = g.state.identidad_copia(fuente)

        g.aplicar(Action.habilidad(fuente.uid))

        self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
        self.assertNotEqual(g.state.identidad_copia(fuente), identidad_inicial)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)
        self.assertEqual(len(g.state.log.of_type("habilidad_activada")), 1)

    def test_38_perder_autorizacion_del_jugador_durante_orden_rechaza(self):
        g, fuente, a, b, oro, ejecuciones, _ = (
            self._iniciar_activacion_con_orden_pendiente()
        )
        g.state.activo = 1

        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertFalse(g.elecciones)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_28_fuente_reingresada_con_misma_uid_no_recibe_compromiso_tardio(self):
        g, fuente, a, b, oro, ejecuciones, identidad = (
            self._iniciar_activacion_con_orden_pendiente()
        )
        g.state.mover(fuente, Zone.CEMENTERIO,
                      razon="fuente_sale_mientras_espera_orden")
        g.state.mover(fuente, Zone.LINEA_APOYO, controlador=0,
                      razon="fuente_reingresa_mientras_espera_orden")
        identidad_nueva = g.state.identidad_copia(fuente)
        self.assertNotEqual(identidad_nueva, identidad)

        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(fuente.uid, g.state.jugadores[0].find(fuente.uid).uid)
        self.assertEqual(g.state.identidad_copia(fuente), identidad_nueva)
        self.assertEqual(fuente.zona, Zone.LINEA_APOYO)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        self.assertFalse(g.state.jugadores[0].oro_pagado)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_29_fuente_que_pierde_control_durante_orden_rechaza_sin_pago(self):
        g, fuente, a, b, oro, ejecuciones, _identidad = (
            self._iniciar_activacion_con_orden_pendiente()
        )
        fuente.controller = 1
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(fuente.controller, 1)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_30_prohibicion_de_activacion_adquirida_durante_orden_rechaza(self):
        g = nueva()
        oro_pago = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append(jugador) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(len(g.elecciones), 1)

        bandido_def = next(
            d for d in DB.all()
            if str(d.numero).lstrip("0").zfill(3) == "127"
        )
        bandido = CardInst(
            uid=g.state.nuevo_uid(), def_id=bandido_def.id,
            owner=0, controller=0, zona=Zone.LINEA_DEFENSA,
            texto_flags=bandido_def.texto_flags,
        )
        g.state.jugadores[0].linea_defensa.append(bandido)
        g.registrar_habilidades_de(bandido)
        from myl.engine.continuas import restricciones_activas
        self.assertTrue(restricciones_activas(g))

        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro_pago.uid, fuente.uid))
        self.assertFalse(g.state.jugadores[0].oro_pagado)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_31_habilidad_que_deja_de_estar_disponible_no_se_compromete(self):
        g, fuente, a, b, oro, ejecuciones, _identidad = (
            self._iniciar_activacion_con_orden_pendiente()
        )
        g.habilidades[fuente.def_id]["activadas"].clear()
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_52_condicion_de_activacion_se_revalida_antes_de_pagar(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        testigo = carta(g)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append(jugador) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        g.habilidades[fuente.def_id]["activadas"][0]["condiciones"] = [{
            "tipo": "controlas_al_menos", "de": "aliado", "n": 3,
        }]

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(len(g.elecciones), 1)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(g.state.log.of_type("coste_accion"), [])

        # El testigo independiente deja de cumplir la condición; los dos
        # objetivos explícitos conservan origen, filtro e identidad.
        g.state.mover(
            testigo, Zone.CEMENTERIO,
            razon="condicion_de_activacion_deja_de_cumplirse",
        )
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertFalse(g.elecciones)
        self.assertEqual((a.zona, b.zona),
                         (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

    def test_32_limite_comprometido_durante_orden_rechaza_sin_reescribirlo(self):
        g, fuente, a, b, oro, ejecuciones, _identidad = (
            self._iniciar_activacion_con_orden_pendiente()
        )
        clave = "fixture:poner_en_castillo"
        g.marcar_habilidad_usada(fuente, clave)
        uso_externo = fuente.habilidades_usadas[clave]
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        self.assertEqual(fuente.habilidades_usadas[clave], uso_externo)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_33_contexto_de_fuente_se_conserva_entre_creditos_y_orden(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "fondo", "filtro": CardType.ALIADO,
        })
        g.state.generar_oro_virtual(0, 1, duracion="fin_turno")
        g.state.generar_oro_virtual(
            0, 1, duracion="comienzo_proximo_turno",
        )
        creditos = g.state.jugadores[0].creditos_oro_virtual

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        g.aplicar(Action.elegir_opcion(g.elecciones[0].opciones[0]))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(sum(c.cantidad for c in creditos), 2)
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)

        identidad = g.state.identidad_copia(fuente)
        g.state.mover(fuente, Zone.CEMENTERIO,
                      razon="fuente_cambia_durante_orden_tras_creditos")
        g.state.mover(fuente, Zone.LINEA_APOYO, controlador=0,
                      razon="fuente_reingresa_durante_orden_tras_creditos")
        self.assertNotEqual(g.state.identidad_copia(fuente), identidad)
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(sum(c.cantidad for c in creditos), 2)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])
        self.assertFalse(g.elecciones)

    def test_34_fuente_como_recurso_del_lote_se_mueve_tras_compromiso(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        objetivo = carta(g, CardType.TOTEM, zona=Zone.LINEA_ATAQUE)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "fondo", "filtro": CardType.TOTEM,
        })
        identidad_inicial = g.state.identidad_copia(fuente)

        g.aplicar(Action.habilidad(
            fuente.uid, seleccion=(fuente.uid, objetivo.uid),
        ))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[0].reserva_oro),
                         (oro.uid,))
        g.aplicar(Action.elegir_orden(fuente.uid))
        g.aplicar(Action.elegir_orden(objetivo.uid))

        self.assertEqual(fuente.zona, Zone.CASTILLO)
        self.assertNotEqual(g.state.identidad_copia(fuente), identidad_inicial)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)

    def test_35_fuente_oro_fisico_puede_pagarse_y_comprometerse(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        pago_oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        identidad_inicial = g.state.identidad_copia(fuente)

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(len(g.elecciones), 1)
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
        self.assertNotEqual(g.state.identidad_copia(fuente), identidad_inicial)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(pago_oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.CASTILLO)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)

    def test_36_cambio_de_copia_durante_creditos_cierra_antes_de_orden(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append(jugador) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        g.state.generar_oro_virtual(0, 1, duracion="fin_turno")
        g.state.generar_oro_virtual(
            0, 1, duracion="comienzo_proximo_turno",
        )
        creditos = g.state.jugadores[0].creditos_oro_virtual
        identidad = g.state.identidad_copia(fuente)

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        g.state.mover(fuente, Zone.CEMENTERIO,
                      razon="fuente_cambia_durante_creditos")
        g.state.mover(fuente, Zone.LINEA_APOYO, controlador=0,
                      razon="fuente_reingresa_durante_creditos")
        self.assertNotEqual(g.state.identidad_copia(fuente), identidad)

        try:
            g.aplicar(Action.elegir_opcion(g.elecciones[0].opciones[0]))
        except GameError:
            # La selección de créditos ya se consumió; la activación suspendida
            # se rechaza porque su fuente ya es otra copia.
            pass

        self.assertFalse(g.elecciones)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(sum(c.cantidad for c in creditos), 2)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

    def test_39_oro_fisico_protegido_durante_orden_rechaza_paquete_completo(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        oro_fisico = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append(jugador) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 2, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        g.state.generar_oro_virtual(0, 1)

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(len(g.state.jugadores[0].creditos_oro_virtual), 1)
        self.assertEqual(g.state.jugadores[0].creditos_oro_virtual[0].cantidad, 1)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

        oro_fisico.jugandose = True
        error_movimiento = None
        try:
            self._confirmar_orden_dos(g, a, b)
        except ErrorDeInvariante as exc:
            error_movimiento = exc

        # El recurso se volvió inválido antes del compromiso: se rechaza todo
        # el paquete, sin debitar el crédito ni ejecutar movimientos parciales.
        observado = {
            "error_movimiento": type(error_movimiento).__name__
            if error_movimiento else None,
            "credito": g.state.jugadores[0].creditos_oro_virtual[0].cantidad,
            "oro": oro_fisico.zona,
            "aliados": (a.zona, b.zona),
            "uso_comprometido": bool(fuente.habilidades_usadas),
            "efecto": tuple(ejecuciones),
            "costes_pagados": len(g.state.log.of_type("coste_pagado")),
            "costes_accion": len(g.state.log.of_type("coste_accion")),
            "activaciones": len(g.state.log.of_type("habilidad_activada")),
            "elecciones": len(g.elecciones),
        }
        esperado = {
            "error_movimiento": None,
            "credito": 1,
            "oro": Zone.RESERVA_ORO,
            "aliados": (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE),
            "uso_comprometido": False,
            "efecto": (),
            "costes_pagados": 0,
            "costes_accion": 0,
            "activaciones": 0,
            "elecciones": 0,
        }
        self.assertEqual(observado, esperado)

    def _crear_orden_pendiente_con_oro(
        self, *, importe: int, cantidad_fisica: int, cantidad_virtual: int = 0,
    ):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        oros = [
            carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
            for _ in range(cantidad_fisica)
        ]
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append(jugador) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": importe, "posicion": "tope",
            "filtro": CardType.ALIADO,
        })
        for _ in range(cantidad_virtual):
            g.state.generar_oro_virtual(0, 1)
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))
        self.assertEqual(len(g.elecciones), 1)
        return g, fuente, a, b, oros, ejecuciones

    def _confirmar_orden_dos(self, g: Game, a: CardInst, b: CardInst) -> None:
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))

    def test_40_oro_protegido_antes_del_pago_no_cuenta_y_consulta_es_pura(self):
        g = nueva()
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro.jugandose = True
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=2, posicion="tope",
            seleccion=(a.uid, b.uid),
        )

        antes = foto(g)
        pagable, _motivo = puede_pagar_accion(g, 0, coste)
        self.assertFalse(pagable)
        self.assertEqual(foto(g), antes)
        self.assertFalse(g.puede_pagar(0, 1))
        estado_pagable, _ = g.estado_pago_oro(0, 1)
        self.assertFalse(estado_pagable)
        self.assertEqual(foto(g), antes)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)

    def test_41_oro_fisico_protegido_durante_espera_no_compromete_activacion(self):
        g, fuente, a, b, oros, ejecuciones = (
            self._crear_orden_pendiente_con_oro(importe=1, cantidad_fisica=1)
        )
        oros[0].jugandose = True

        self._confirmar_orden_dos(g, a, b)

        self.assertFalse(g.elecciones)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(oros[0].zona, Zone.RESERVA_ORO)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_pagado"), [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

    def test_42_oro_fisico_posterior_protegido_no_deja_pago_parcial(self):
        g, fuente, a, b, oros, ejecuciones = (
            self._crear_orden_pendiente_con_oro(importe=2, cantidad_fisica=2)
        )
        oros[1].jugandose = True

        self._confirmar_orden_dos(g, a, b)

        self.assertFalse(g.elecciones)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual([o.zona for o in oros], [Zone.RESERVA_ORO] * 2)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_pagado"), [])
        self.assertEqual(g.state.log.of_type("coste_accion"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

    def test_43_oro_legal_distinto_no_reemplaza_recurso_planificado(self):
        g, fuente, a, b, oros, ejecuciones = (
            self._crear_orden_pendiente_con_oro(importe=1, cantidad_fisica=2)
        )
        oros[0].jugandose = True

        self._confirmar_orden_dos(g, a, b)

        self.assertFalse(g.elecciones)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_ATAQUE)
        self.assertEqual([o.zona for o in oros], [Zone.RESERVA_ORO] * 2)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(g.state.log.of_type("coste_pagado"), [])
        self.assertEqual(g.state.log.of_type("habilidad_activada"), [])

    def test_44_oro_virtual_completo_ignora_oro_fisico_protegido_ajeno_al_pago(self):
        g, fuente, a, b, oros, ejecuciones = (
            self._crear_orden_pendiente_con_oro(
                importe=1, cantidad_fisica=1, cantidad_virtual=1,
            )
        )
        credito = g.state.jugadores[0].creditos_oro_virtual[0]
        oros[0].jugandose = True

        self._confirmar_orden_dos(g, a, b)

        self.assertFalse(g.elecciones)
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.CASTILLO)
        self.assertEqual(oros[0].zona, Zone.RESERVA_ORO)
        self.assertTrue(oros[0].jugandose)
        self.assertEqual(credito.cantidad, 0)
        self.assertTrue(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [0])
        self.assertEqual(len(g.state.log.of_type("coste_pagado")), 1)
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)
        self.assertEqual(len(g.state.log.of_type("habilidad_activada")), 1)

    def test_45_n_cero_con_oro_virtual_sigue_pagando_sin_tocar_oro_protegido(self):
        g = nueva()
        oro_protegido = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro_protegido.jugandose = True
        g.state.generar_oro_virtual(0, 1)
        credito = g.state.jugadores[0].creditos_oro_virtual[0]

        resultado = pagar_accion(g, 0, Coste(
            oro=1, accion="poner_en_castillo", n=0, posicion="fondo",
        ))

        self.assertEqual(resultado.estado, "pagado")
        self.assertEqual(credito.cantidad, 0)
        self.assertEqual(oro_protegido.zona, Zone.RESERVA_ORO)
        self.assertTrue(oro_protegido.jugandose)
        self.assertEqual(g.state.log.of_type("coste_accion")[0].datos["n"], 0)

    def test_46_pagar_coste_directo_valida_oro_antes_de_consumir_creditos(self):
        g = nueva()
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro.jugandose = True
        g.state.generar_oro_virtual(0, 1)
        credito = g.state.jugadores[0].creditos_oro_virtual[0]
        eventos = list(g.state.log.events)

        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, Coste(
                oro=2, accion="poner_en_castillo", n=0, posicion="tope",
            ))
        self.assertEqual(credito.cantidad, 1)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(g.state.log.events, eventos)

        pagado = g._pagar_coste(0, 2, -1, "coste_directo")

        self.assertFalse(pagado)
        self.assertEqual(credito.cantidad, 1)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(g.state.log.events, eventos)

    def test_47_oro_fisico_incoherente_de_zona_o_control_no_cuenta(self):
        for cambio in ("zona", "controlador", "ausente", "tipo", "duplicada"):
            with self.subTest(cambio=cambio):
                g = nueva()
                tipo = CardType.ALIADO if cambio == "tipo" else CardType.ORO
                oro = carta(g, tipo, zona=Zone.RESERVA_ORO)
                coste = Coste(oro=1)
                if cambio == "zona":
                    oro.zona = Zone.MANO
                elif cambio == "controlador":
                    oro.controller = 1
                elif cambio == "duplicada":
                    g.state.jugadores[0].linea_defensa.append(oro)
                elif cambio == "ausente":
                    g.state.jugadores[0].reserva_oro.remove(oro)

                antes = foto(g)
                pagable, _ = puede_pagar_accion(g, 0, coste)
                self.assertFalse(pagable)
                self.assertEqual(foto(g), antes)
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(g, 0, coste)
                self.assertEqual(foto(g), antes)

    def test_48_consulta_no_cuenta_el_oro_elegible_dos_veces(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        protegidos = [
            carta(g, CardType.ORO, zona=Zone.RESERVA_ORO) for _ in range(2)
        ]
        elegido = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        for inst in protegidos:
            inst.jugandose = True
        for inst in (fuente, *protegidos, elegido):
            g.state.identidad_copia(inst)
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=1,
            posicion="fondo", filtro=CardType.ORO,
            seleccion=(elegido.uid,),
        )
        antes = foto(g)
        uso_antes = tuple(fuente.habilidades_usadas)
        for _ in range(2):
            pagable, _motivo = puede_pagar_accion(g, 0, coste)
            self.assertFalse(pagable)
            self.assertEqual(foto(g), antes)
            self.assertEqual(tuple(fuente.habilidades_usadas), uso_antes)
        sin_seleccion = Coste(
            oro=1, accion="poner_en_castillo", n=1,
            posicion="fondo", filtro=CardType.ORO,
        )
        self.assertFalse(puede_pagar_accion(g, 0, sin_seleccion)[0])

    def test_49_activacion_rechaza_un_oro_contado_para_dos_componentes(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        protegido = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        elegido = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        protegido.jugandose = True
        for inst in (fuente, protegido, elegido):
            g.state.identidad_copia(inst)
        ejecuciones = []
        EFECTOS[POST] = lambda *_a, **_kw: ejecuciones.append("ejecutado") or {}
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "oro": 1, "posicion": "fondo", "filtro": CardType.ORO,
        })
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=1,
            posicion="fondo", filtro=CardType.ORO,
            seleccion=(elegido.uid,),
        )
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(elegido.uid,)))
        self.assertEqual(foto(g), antes)
        self.assertEqual(ejecuciones, [])
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        self.assertFalse(g.state.log.of_type("coste_pagado"))
        self.assertFalse(g.state.log.of_type("habilidad_activada"))

    def test_53_fuente_oro_perezosa_paga_coste_poner_n_cero(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        self.assertIsNone(fuente.identidad_copia)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 0,
            "oro": 1, "posicion": "tope",
        })

        g.aplicar(Action.habilidad(fuente.uid))

        self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)
        self.assertEqual(len(g.state.log.of_type("habilidad_activada")), 1)

    def test_54_fuente_oro_perezosa_paga_coste_poner_una_carta(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        aliado = carta(g, CardType.ALIADO)
        self.assertIsNone(fuente.identidad_copia)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "oro": 1, "posicion": "fondo", "filtro": CardType.ALIADO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(aliado.uid,)))

        self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
        self.assertEqual(aliado.zona, Zone.CASTILLO)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])
        self.assertEqual(len(g.state.log.of_type("coste_accion")), 1)

    def test_55_varios_objetivos_inicializan_fuente_y_oro_antes_del_orden(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        self.assertIsNone(fuente.identidad_copia)
        self.assertIsNone(oro.identidad_copia)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 2, "posicion": "tope", "filtro": CardType.ALIADO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))

        self.assertEqual(len(g.elecciones), 1)
        self.assertIsNotNone(fuente.identidad_copia)
        self.assertIsNotNone(oro.identidad_copia)
        self.assertEqual(fuente.zona, Zone.RESERVA_ORO)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        self.assertFalse(g.state.log.of_type("coste_accion"))
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))
        self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.CASTILLO)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])

    def test_56_paquete_mixto_virtual_fisico_captura_ambos_antes_del_orden(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        g.state.generar_oro_virtual(0, 1)
        self.assertIsNone(fuente.identidad_copia)
        self.assertIsNone(oro.identidad_copia)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 3, "posicion": "fondo", "filtro": CardType.ALIADO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))

        self.assertEqual(len(g.elecciones), 1)
        self.assertIsNotNone(fuente.identidad_copia)
        self.assertIsNotNone(oro.identidad_copia)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 1)
        self.assertEqual((fuente.zona, oro.zona),
                         (Zone.RESERVA_ORO, Zone.RESERVA_ORO))
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))
        self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])

    def test_57_eleccion_de_creditos_seguida_de_orden_con_fuente_perezosa(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        self.assertIsNone(fuente.identidad_copia)
        g.state.generar_oro_virtual(0, 1, duracion="fin_turno")
        g.state.generar_oro_virtual(
            0, 1, duracion="comienzo_proximo_turno",
        )
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))

        self.assertEqual(len(g.elecciones), 1)
        self.assertIsNotNone(fuente.identidad_copia)
        creditos = g.state.jugadores[0].creditos_oro_virtual
        self.assertEqual(sum(c.cantidad for c in creditos), 2)
        self.assertFalse(g.state.log.of_type("coste_accion"))
        g.aplicar(Action.elegir_opcion(g.elecciones[0].opciones[0]))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(fuente.zona, Zone.RESERVA_ORO)
        self.assertEqual(sum(c.cantidad for c in creditos), 2)
        self.assertFalse(g.state.log.of_type("coste_accion"))
        g.aplicar(Action.elegir_orden(b.uid))
        g.aplicar(Action.elegir_orden(a.uid))
        self.assertEqual(fuente.zona, Zone.RESERVA_ORO)
        self.assertEqual(sum(c.cantidad for c in creditos), 1)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])

    def test_58_consulta_pura_no_materializa_identidad_de_fuente_oro(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        self.assertIsNone(fuente.identidad_copia)
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=0, posicion="tope",
        )
        antes = foto(g)
        self.assertEqual(puede_pagar_accion(g, 0, coste), (True, ""))
        self.assertEqual(foto(g), antes)
        self.assertIsNone(fuente.identidad_copia)

    def test_59_rechazo_inicial_no_materializa_fuente_oro_perezosa(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        self.assertIsNone(fuente.identidad_copia)
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO,
        })
        antes = foto(g)

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(999999,)))

        self.assertEqual(foto(g), antes)
        self.assertIsNone(fuente.identidad_copia)

    def test_60_oro_no_fuente_con_identidad_perezosa_se_fija_antes_de_orden(self):
        g = nueva()
        fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        oro_a = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro_b = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        a = carta(g)
        b = carta(g, zona=Zone.LINEA_ATAQUE)
        self.assertIsNone(oro_a.identidad_copia)
        self.assertIsNone(oro_b.identidad_copia)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 2,
            "oro": 2, "posicion": "tope", "filtro": CardType.ALIADO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(a.uid, b.uid)))

        self.assertEqual(len(g.elecciones), 1)
        self.assertIsNotNone(oro_a.identidad_copia)
        self.assertIsNotNone(oro_b.identidad_copia)
        identidad_b = oro_b.identidad_copia
        g.state.mover(oro_b, Zone.CEMENTERIO, razon="oro_sale_en_orden")
        g.state.mover(oro_b, Zone.RESERVA_ORO, controlador=0,
                      razon="oro_reingresa_en_orden")
        self.assertNotEqual(oro_b.identidad_copia, identidad_b)

        g.aplicar(Action.elegir_orden(b.uid))
        self.assertEqual(len(g.elecciones), 1)
        g.aplicar(Action.elegir_orden(a.uid))

        self.assertFalse(g.elecciones)
        self.assertEqual((a.zona, b.zona),
                         (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))
        self.assertEqual((oro_a.zona, oro_b.zona),
                         (Zone.RESERVA_ORO, Zone.RESERVA_ORO))
        self.assertFalse(g.state.log.of_type("coste_accion"))
        self.assertFalse(g.state.log.of_type("habilidad_activada"))
        self.assertNotIn("fixture:poner_en_castillo", fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [])

    def test_61_fuente_oro_perezosa_como_carta_del_coste_no_recibe_marca_tardia(self):
        g = nueva()
        fuente = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        self.assertIsNone(fuente.identidad_copia)
        g.state.generar_oro_virtual(0, 1)
        ejecuciones = []
        EFECTOS[POST] = lambda game, jugador, **p: (
            ejecuciones.append((jugador, p.get("carta_fuente"))) or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "oro": 1, "posicion": "fondo", "filtro": CardType.ORO,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(fuente.uid,)))

        self.assertEqual(fuente.zona, Zone.CASTILLO)
        self.assertFalse(fuente.habilidades_usadas)
        self.assertEqual(ejecuciones, [(0, fuente.uid)])

    def test_50_paquete_fisico_virtual_y_mixto_es_disjunto(self):
        # Los Oros protegidos pueden preceder a los elegibles sin alterar cuál
        # recurso concreto se excluye de la acción del coste.
        g = nueva()
        protegidos = [
            carta(g, CardType.ORO, zona=Zone.RESERVA_ORO) for _ in range(2)
        ]
        oro_pago = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        objetivo = carta(g, CardType.ALIADO)
        for inst in (*protegidos, oro_pago, objetivo):
            g.state.identidad_copia(inst)
        for inst in protegidos:
            inst.jugandose = True
        coste = Coste(
            oro=1, accion="poner_en_castillo", n=1, posicion="fondo",
            filtro=CardType.ALIADO, seleccion=(objetivo.uid,),
        )
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        pagado = pagar_accion(g, 0, coste)
        self.assertEqual(pagado.estado, "pagado")
        self.assertEqual(oro_pago.zona, Zone.ORO_PAGADO)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in protegidos))

        # Si el Oro virtual cubre todo, el Oro físico elegible puede ser la
        # propia carta del coste porque no participa del pago numérico.
        g = nueva()
        protegido = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        objetivo_oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        protegido.jugandose = True
        for inst in (protegido, objetivo_oro):
            g.state.identidad_copia(inst)
        g.state.generar_oro_virtual(0, 1)
        coste_virtual = Coste(
            oro=1, accion="poner_en_castillo", n=1, posicion="tope",
            filtro=CardType.ORO, seleccion=(objetivo_oro.uid,),
        )
        self.assertTrue(puede_pagar_accion(g, 0, coste_virtual)[0])
        pagar_accion(g, 0, coste_virtual)
        self.assertEqual(objetivo_oro.zona, Zone.CASTILLO)
        self.assertEqual(protegido.zona, Zone.RESERVA_ORO)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)

        # Con pago parcialmente virtual, solo el Oro físico restante queda
        # excluido; el objetivo independiente se mueve normalmente.
        g = nueva()
        protegido = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        oro_pago = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        objetivo = carta(g, CardType.ALIADO)
        protegido.jugandose = True
        for inst in (protegido, oro_pago, objetivo):
            g.state.identidad_copia(inst)
        g.state.generar_oro_virtual(0, 1)
        coste_mixto = Coste(
            oro=2, accion="poner_en_castillo", n=1, posicion="fondo",
            filtro=CardType.ALIADO, seleccion=(objetivo.uid,),
        )
        self.assertTrue(puede_pagar_accion(g, 0, coste_mixto)[0])
        pagar_accion(g, 0, coste_mixto)
        self.assertEqual(oro_pago.zona, Zone.ORO_PAGADO)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(protegido.zona, Zone.RESERVA_ORO)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)

    def test_51_activacion_rechaza_paquete_de_cartas_invalido_sin_compromiso(self):
        for caso in ("duplicada", "protegida", "insuficiente"):
            with self.subTest(caso=caso):
                g = nueva()
                fuente = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
                oro = carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
                primera = carta(g)
                segunda = carta(g, zona=Zone.LINEA_ATAQUE)
                for inst in (fuente, oro, primera, segunda):
                    g.state.identidad_copia(inst)

                if caso == "duplicada":
                    cantidad = 2
                    seleccion = (primera.uid, primera.uid)
                    candidatos = [primera, segunda]
                elif caso == "protegida":
                    cantidad = 1
                    primera.jugandose = True
                    seleccion = (primera.uid,)
                    candidatos = [primera, segunda]
                else:
                    cantidad = 2
                    seleccion = (primera.uid,)
                    candidatos = [primera]

                set_activada(g, fuente, {
                    "tipo": "accion", "accion": "poner_en_castillo",
                    "oro": 1, "n": cantidad, "posicion": "tope",
                    "filtro": CardType.ALIADO,
                })
                ejecuciones = []
                EFECTOS[POST] = (
                    lambda *_a, **_kw: ejecuciones.append("ejecutado") or {}
                )
                antes = foto(g)
                usos_antes = tuple(fuente.habilidades_usadas)

                with self.assertRaises(GameError):
                    g.aplicar(Action.habilidad(fuente.uid, seleccion=seleccion))

                self.assertEqual(foto(g), antes)
                self.assertEqual(tuple(fuente.habilidades_usadas), usos_antes)
                self.assertEqual(ejecuciones, [])
                self.assertFalse(g.state.log.of_type("coste_pagado"))
                self.assertFalse(g.state.log.of_type("habilidad_activada"))
                self.assertTrue(all(
                    inst.zona in {Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE}
                    for inst in candidatos
                ))
                self.assertEqual(oro.zona, Zone.RESERVA_ORO)


if __name__ == "__main__":
    unittest.main(verbosity=2)
