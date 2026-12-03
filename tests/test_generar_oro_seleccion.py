"""Segunda etapa de Generar Oro: asignación explícita por lote."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.costes import (
    Coste, CosteNoPagable, pagar_accion, puede_pagar_accion,
)
from myl.engine.game import GameError
from myl.engine.elecciones import TipoEleccion
from myl.engine.timing import TP


DB = CardDb.load()


def nueva(seed: int = 81231) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 17, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = g.state.activo = 0
    g.state.inactivo = 1
    g.state.turno = max(2, g.state.turno)
    g.state.tp = TP.VIGILIA_LIBRE
    for p in g.state.jugadores:
        p.reserva_oro.clear()
        p.oro_pagado.clear()
        p.linea_defensa.clear()
        p.linea_ataque.clear()
        p.linea_apoyo.clear()
        p.cementerio.clear()
        p.oro_virtual = 0
    return g


def en_zona(g: Game, zona: Zone, tipo: CardType, jugador: int = 0) -> CardInst:
    d = next(x for x in DB.by_type(tipo)
             if x.numero.lstrip("0") not in ("1", "15", "28"))
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


class TestSeleccionCreditosOro(unittest.TestCase):
    @staticmethod
    def foto(g: Game):
        st = g.state
        return (
            tuple(
                (p.indice, z, tuple(c.uid for c in p.zona(z)))
                for p in st.jugadores for z in Zone
            ),
            tuple(
                (p.indice, tuple(
                    (c.identificador, c.cantidad, c.restriccion,
                     c.duracion, c.turno_generacion, c.jugador_generacion)
                    for c in p.creditos_oro_virtual
                )) for p in st.jugadores
            ),
            tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events),
            tuple(g.elecciones), g.rng.getstate(), st.rng.getstate(),
        )

    def test_pago_explicito_reparte_y_conserva_el_lote_no_elegido(self):
        g = nueva()
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 2)
        g.state.generar_oro_virtual(0, 1, filtro="Aliados")
        libre, aliado = p.creditos_oro_virtual

        pagar_accion(
            g, 0,
            Coste(
                oro=2, n=0,
                seleccion_oro_virtual=((libre.identificador, 1),
                                       (aliado.identificador, 1)),
            ),
            filtro_oro="Aliados",
        )

        self.assertEqual(
            [(c.identificador, c.cantidad) for c in p.creditos_oro_virtual],
            [(libre.identificador, 1)],
        )
        self.assertEqual(p.n_oro_disponible, 0)

    def test_pago_virtual_tiene_prioridad_y_deja_intactos_creditos_incompatibles(self):
        g = nueva()
        p = g.state.jugadores[0]
        p.reserva_oro.clear()
        fisico = g.state.oro_de_prueba(0)
        g.state.generar_oro_virtual(0, 2, filtro="Aliados")
        g.state.generar_oro_virtual(0, 1, filtro="Tótems")
        aliados, totems = p.creditos_oro_virtual
        p.creditos_oro_virtual[0].turno_generacion -= 1

        pagar_accion(
            g, 0, Coste(
                oro=2, n=0,
                seleccion_oro_virtual=((aliados.identificador, 2),),
            ), filtro_oro="Aliados",
        )

        self.assertEqual(aliados.cantidad, 0)
        self.assertEqual(totems.cantidad, 1)
        self.assertEqual(fisico.zona, Zone.RESERVA_ORO)

    def test_selecciones_invalidas_son_estrictas_y_no_mutan(self):
        for clase in ("bool_id", "float_id", "string_id", "bool_n", "float_n",
                      "string_n", "duplicado", "inexistente", "ajeno",
                      "incompatible", "vacio"):
            with self.subTest(clase=clase):
                g = nueva()
                p = g.state.jugadores[0]
                g.state.generar_oro_virtual(0, 2, filtro="Aliados")
                aliado = p.creditos_oro_virtual[-1]
                if clase == "ajeno":
                    g.state.generar_oro_virtual(1, 1)
                    g.state.generar_oro_virtual(1, 1)
                    ajeno = g.state.jugadores[1].creditos_oro_virtual[1]
                else:
                    g.state.generar_oro_virtual(0, 1, filtro="Tótems")
                    g.state.generar_oro_virtual(1, 1)
                    ajeno = g.state.jugadores[1].creditos_oro_virtual[0]
                aid = aliado.identificador
                incompatible_id = p.creditos_oro_virtual[-1].identificador
                seleccion = {
                    "bool_id": ((True, 1),),
                    "float_id": ((float(aid), 1),),
                    "string_id": ((str(aid), 1),),
                    "bool_n": ((aid, True),),
                    "float_n": ((aid, 1.0),),
                    "string_n": ((aid, "1"),),
                    "duplicado": ((aid, 1), (aid, 1)),
                    "inexistente": ((999999, 1),),
                    "ajeno": ((ajeno.identificador, 1),),
                    "incompatible": ((incompatible_id, 1),),
                    "vacio": (),
                }[clase]
                coste = Coste(
                    oro=1, n=0, seleccion_oro_virtual=seleccion,
                )
                antes = self.foto(g)

                self.assertFalse(puede_pagar_accion(
                    g, 0, coste, filtro_oro="Aliados",
                )[0])
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(g, 0, coste, filtro_oro="Aliados")

                self.assertEqual(self.foto(g), antes)

    def test_cantidad_asignada_debe_ser_exacta_y_no_exceder_saldo(self):
        g = nueva()
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 2)
        credito = p.creditos_oro_virtual[-1]
        for seleccion in (
            ((credito.identificador, 2),),  # costo 1: sobra un crédito
            ((credito.identificador, 1), (999999, 1)),
            ((credito.identificador, 1), (credito.identificador + 1, 1)),
        ):
            before = self.foto(g)
            with self.assertRaises(CosteNoPagable):
                pagar_accion(
                    g, 0, Coste(oro=1, n=0,
                                seleccion_oro_virtual=seleccion),
                )
            self.assertEqual(self.foto(g), before)

    def test_pago_cero_admite_seleccion_vacia_y_rechaza_no_vacia(self):
        g = nueva()
        p = g.state.jugadores[0]
        before = self.foto(g)
        pagar_accion(
            g, 0, Coste(oro=0, n=0, seleccion_oro_virtual=()),
        )
        self.assertEqual(self.foto(g), before)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(
                g, 0, Coste(oro=0, n=0,
                            seleccion_oro_virtual=((1, 1),)),
            )
        self.assertEqual(self.foto(g), before)

    def test_plan_obsoleto_valida_todo_antes_de_descontar(self):
        g = nueva()
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        primera, segunda = p.creditos_oro_virtual
        asignacion = ((primera.identificador, 1), (segunda.identificador, 1))
        plan = p.planificar_consumo_oro_virtual(2, seleccion=asignacion)
        segunda.cantidad = 0
        before = self.foto(g)

        with self.assertRaises(ValueError):
            p.consumir_plan_oro_virtual(plan.asignaciones)

        self.assertEqual(self.foto(g), before)
        self.assertEqual(primera.cantidad, 1)

    def test_subir_mixto_revalida_la_asignacion_de_creditos(self):
        g = nueva()
        p = g.state.jugadores[0]
        p.reserva_oro.clear()
        carta = en_zona(g, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        elegido, otro = p.creditos_oro_virtual
        otro.turno_generacion -= 1
        coste = Coste(
            oro=1, accion="subir", n=1, seleccion=(carta.uid,),
            seleccion_oro_virtual=((otro.identificador, 1),),
        )

        pago = pagar_accion(g, 0, coste)

        self.assertEqual(pago.cartas, [carta.uid])
        self.assertEqual(carta.zona, Zone.MANO)
        self.assertEqual(elegido.cantidad, 1)
        self.assertEqual(p.oro_virtual, 1)

    def test_consulta_repetida_es_pura_con_y_sin_asignacion(self):
        g = nueva()
        p = g.state.jugadores[0]
        p.reserva_oro.clear()
        p.mano.clear()
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1, filtro="Aliados")
        primero, segundo = p.creditos_oro_virtual
        segundo.turno_generacion -= 1
        coste = Coste(oro=1, n=0)
        antes = self.foto(g)

        for _ in range(3):
            self.assertTrue(puede_pagar_accion(
                g, 0, coste, filtro_oro="Aliados",
            )[0])
            self.assertTrue(puede_pagar_accion(
                g, 0, Coste(
                    oro=1, n=0,
                    seleccion_oro_virtual=((segundo.identificador, 1),),
                ), filtro_oro="Aliados",
            )[0])
            self.assertEqual(self.foto(g), antes)

    def test_consulta_mixta_no_confunde_creditos_ambiguos_con_pago_completo(self):
        g = nueva()
        p = g.state.jugadores[0]
        p.reserva_oro.clear()
        p.mano.clear()
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        p.creditos_oro_virtual[-1].turno_generacion -= 1
        coste = Coste(oro=1, accion="descartar", n=1, zona=Zone.MANO)
        antes = self.foto(g)

        pagable, _motivo = puede_pagar_accion(g, 0, coste)

        self.assertFalse(pagable)
        self.assertEqual(self.foto(g), antes)

        en_zona(g, Zone.MANO, CardType.ALIADO)
        antes = self.foto(g)
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        self.assertEqual(self.foto(g), antes)

    def test_jugada_espera_asignacion_completa_antes_de_declarar_o_pagar(self):
        g = nueva()
        p = g.state.jugadores[0]
        carta = en_zona(g, Zone.MANO, CardType.ALIADO)
        g.state.generar_oro_virtual(0, 2)
        g.state.generar_oro_virtual(0, 2, filtro="Aliados")
        antes = tuple((c.identificador, c.cantidad) for c in p.creditos_oro_virtual)

        g.aplicar(Action.jugar(carta.uid))

        self.assertEqual(len(g.elecciones), 1)
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.OPCION)
        self.assertEqual(carta.zona, Zone.MANO)
        self.assertFalse(carta.jugandose)
        self.assertEqual(
            tuple((c.identificador, c.cantidad) for c in p.creditos_oro_virtual),
            antes,
        )
        opciones = g.acciones_legales()
        self.assertEqual(len(opciones), 2)
        g.aplicar(opciones[0])

        self.assertEqual(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(p.oro_virtual, 1)
        self.assertFalse(g.elecciones)

    def test_accion_jugar_transporta_asignacion_explicita_de_creditos(self):
        g = nueva()
        p = g.state.jugadores[0]
        carta = en_zona(g, Zone.MANO, CardType.ALIADO)
        importe = g.coste_efectivo(carta, jugador=0)
        g.state.generar_oro_virtual(0, importe)
        g.state.generar_oro_virtual(0, importe, filtro="Aliados")
        libre, aliado = p.creditos_oro_virtual

        g.aplicar(Action.jugar(
            carta.uid,
            seleccion_oro_virtual=((aliado.identificador, importe),),
        ))

        self.assertEqual(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(libre.cantidad, importe)
        self.assertEqual(aliado.cantidad, 0)
        self.assertFalse(g.elecciones)

    def test_seleccion_invalida_en_accion_activada_no_registra_nada(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA, CardType.TOTEM)
        g.state.generar_oro_virtual(0, 1)
        g.habilidades[fuente.def_id] = {
            "activadas": [{
                "clave": "fixture:seleccion_credito_invalida",
                "una_vez_por_turno": True,
                "coste": {"tipo": "oro", "n": 1},
                "programa": [],
            }],
        }
        antes = self.foto(g)

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(
                fuente.uid, seleccion_oro_virtual=((999999, 1),),
            ))

        self.assertEqual(self.foto(g), antes)
        self.assertFalse(fuente.habilidades_usadas)

    def test_action_habilidad_transporta_asignacion_explicita(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_APOYO, CardType.TOTEM)
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        credito, = p.creditos_oro_virtual
        fisico = g.state.oro_de_prueba(0)
        g.habilidades[fuente.def_id] = {
            "activadas": [{
                "clave": "fixture:seleccion_credito_habilidad",
                "coste": {"tipo": "oro", "n": 1},
                "programa": [],
            }],
        }

        g.aplicar(Action.habilidad(
            fuente.uid,
            seleccion_oro_virtual=((credito.identificador, 1),),
        ))

        self.assertEqual(credito.cantidad, 0)
        self.assertEqual(fisico.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.log.of_type("habilidad_activada")), 1)


if __name__ == "__main__":
    unittest.main()
