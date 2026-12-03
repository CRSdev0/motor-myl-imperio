"""Contrato de la tercera etapa: Subir como coste de activación.

La suite prueba la consulta/pago común y la continuación de una habilidad
activada después de las salidas generadas por el coste. No conecta cartas del
catálogo; las declaraciones de activación son fixtures explícitos.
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
from myl.engine.costes import (
    Coste, CosteNoPagable, coste_activacion_declarado, pagar_accion,
    puede_pagar_accion,
)
from myl.engine.game import GameError
from myl.engine.efectos import EFECTOS
from myl.engine.elecciones import EleccionPendiente, TipoEleccion
from myl.engine.timing import TP
from myl.engine.triggers import Disparador


DB = CardDb.load()


def nueva(seed: int = 7311) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 13, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = 0
    g.state.activo = 0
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


def def_tipo(tipo: CardType, coste: int | None = None):
    return next(
        d for d in DB.by_type(tipo)
        if coste is None or d.coste_oro == coste
    )


def en_zona(
    g: Game, zona: Zone, tipo: CardType = CardType.ALIADO, *,
    owner: int = 0, controller: int | None = None, coste: int | None = None,
    definicion=None,
) -> CardInst:
    d = definicion or def_tipo(tipo, coste)
    if controller is None and zona.en_juego:
        controller = owner
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=controller, zona=zona, texto_flags=d.texto_flags,
    )
    tenedor = controller if zona.en_juego and controller is not None else owner
    g.state.jugadores[tenedor].zona(zona).append(inst)
    return inst


def foto(g: Game):
    st = g.state
    zonas = tuple(
        (j.indice, z, tuple(c.uid for c in j.zona(z)))
        for j in st.jugadores for z in Zone
    )
    oro = tuple(
        (j.indice, j.oro_virtual, tuple(c.uid for c in j.reserva_oro),
         tuple(c.uid for c in j.oro_pagado))
        for j in st.jugadores
    )
    log = tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events)
    return zonas, oro, log, tuple(g.elecciones), g.rng.getstate()


def set_activada(g: Game, fuente: CardInst, coste: dict, programa=None):
    g.habilidades[fuente.def_id] = {
        "activadas": [{
            "clave": "fixture:subir",
            "coste": coste,
            "una_vez_por_turno": True,
            "programa": list(programa or [{"v": "_test_coste_subir_post"}]),
        }],
    }


class CosteSubir(unittest.TestCase):
    @staticmethod
    def foto_con_creditos(g):
        p = g.state.jugadores[0]
        return (
            foto(g),
            tuple((c.identificador, c.cantidad, c.restriccion,
                   c.duracion, c.turno_generacion, c.jugador_generacion)
                  for c in p.creditos_oro_virtual),
            g.state.rng.getstate(),
        )

    def test_33_seleccion_subir_invalida_se_rechaza_antes_de_elegir_creditos(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        en_zona(g, Zone.LINEA_ATAQUE)
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
        })
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        p.creditos_oro_virtual[-1].turno_generacion -= 1

        antes = (
            foto(g),
            tuple((c.identificador, c.cantidad, c.restriccion,
                   c.duracion, c.turno_generacion, c.jugador_generacion)
                  for c in p.creditos_oro_virtual),
            g.state.rng.getstate(),
        )

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(999999,),
            ))

        despues = (
            foto(g),
            tuple((c.identificador, c.cantidad, c.restriccion,
                   c.duracion, c.turno_generacion, c.jugador_generacion)
                  for c in p.creditos_oro_virtual),
            g.state.rng.getstate(),
        )
        self.assertEqual(despues, antes)
        self.assertFalse(g.elecciones)
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)

    def test_34_rechaza_toda_seleccion_de_subir_invalida_antes_de_elegir_oro(self):
        casos = (
            "inexistente", "duplicada", "bool", "float", "string",
            "cantidad", "fuera_de_alcance", "protegida", "filtro",
            "portador_y_arma", "ausente_ambigua",
        )
        for indice, caso in enumerate(casos):
            with self.subTest(caso=caso):
                g = nueva(seed=7330 + indice)
                fuente = en_zona(g, Zone.LINEA_DEFENSA)
                primera = en_zona(g, Zone.LINEA_ATAQUE)
                seleccion = (primera.uid,)
                n = 1
                coste = {
                    "tipo": "accion", "accion": "subir", "n": n,
                    "oro": 1,
                }

                if caso == "inexistente":
                    seleccion = (999999,)
                elif caso in ("duplicada", "cantidad", "ausente_ambigua"):
                    segunda = en_zona(g, Zone.LINEA_APOYO)
                    if caso == "duplicada":
                        n, seleccion = 2, (primera.uid, primera.uid)
                    elif caso == "cantidad":
                        seleccion = (primera.uid, segunda.uid)
                    else:
                        seleccion = None
                    coste["n"] = n
                elif caso == "bool":
                    seleccion = (True,)
                elif caso == "float":
                    seleccion = (float(primera.uid),)
                elif caso == "string":
                    seleccion = (str(primera.uid),)
                elif caso == "fuera_de_alcance":
                    ajena = en_zona(
                        g, Zone.LINEA_APOYO, owner=1, controller=1,
                    )
                    seleccion = (ajena.uid,)
                elif caso == "protegida":
                    protegida = en_zona(g, Zone.LINEA_APOYO)
                    protegida.jugandose = True
                    seleccion = (protegida.uid,)
                elif caso == "filtro":
                    coste["filtro"] = "Tótems"
                elif caso == "portador_y_arma":
                    portador = primera
                    arma = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA)
                    portador.armas.append(arma.uid)
                    n, seleccion = 2, (portador.uid, arma.uid)
                    coste["n"] = n

                set_activada(g, fuente, coste)
                p = g.state.jugadores[0]
                g.state.generar_oro_virtual(0, 1)
                g.state.generar_oro_virtual(0, 1)
                p.creditos_oro_virtual[-1].turno_generacion -= 1
                antes = self.foto_con_creditos(g)

                with self.assertRaises(GameError):
                    g.aplicar(Action.habilidad(
                        fuente.uid, seleccion=seleccion,
                    ))

                self.assertEqual(self.foto_con_creditos(g), antes)
                self.assertFalse(g.elecciones)
                self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
                self.assertFalse(any(
                    e.tipo == "seleccion_creditos_oro_pendiente"
                    for e in g.state.log.events
                ))

    def test_35_seleccion_valida_espera_creditos_y_confirma_pago_una_vez(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        carta = en_zona(g, Zone.LINEA_ATAQUE)
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        p.creditos_oro_virtual[-1].turno_generacion -= 1
        ejecuciones = []
        clave = "_test_coste_subir_oro_eleccion_post"

        def posterior(game, jugador, **params):
            ejecuciones.append((jugador, params.get("fuente").uid))
            return {"hecho": True}

        EFECTOS[clave] = posterior
        try:
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
            }, [{"v": clave}])
            creditos_antes = tuple(
                (c.identificador, c.cantidad) for c in p.creditos_oro_virtual
            )
            eventos_antes = len(g.state.log.events)

            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(carta.uid,),
            ))

            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(carta.zona, Zone.LINEA_ATAQUE)
            self.assertEqual(tuple(
                (c.identificador, c.cantidad) for c in p.creditos_oro_virtual
            ), creditos_antes)
            self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
            self.assertFalse(g.state.log.of_type("habilidad_activada"))
            self.assertGreater(len(g.state.log.events), eventos_antes)

            g.aplicar(g.acciones_legales()[0])

            self.assertFalse(g.elecciones)
            self.assertEqual(carta.zona, Zone.MANO)
            self.assertEqual(sum(c.cantidad for c in p.creditos_oro_virtual), 1)
            self.assertEqual(ejecuciones, [(0, fuente.uid)])
            self.assertEqual(len(g.state.log.of_type("habilidad_activada")), 1)
            self.assertIn("fixture:subir", fuente.habilidades_usadas)
        finally:
            EFECTOS.pop(clave, None)

    def test_36_seleccion_revalidada_tras_esperar_creditos(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        carta = en_zona(g, Zone.LINEA_ATAQUE)
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        p.creditos_oro_virtual[-1].turno_generacion -= 1
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
        })

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(carta.uid,)))
        self.assertEqual(len(g.elecciones), 1)
        carta.jugandose = True
        oro_antes = tuple(c.cantidad for c in p.creditos_oro_virtual)

        with self.assertRaises(GameError):
            g.aplicar(g.acciones_legales()[0])

        self.assertFalse(g.elecciones)
        self.assertEqual(carta.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(tuple(c.cantidad for c in p.creditos_oro_virtual), oro_antes)
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertFalse(g.state.log.of_type("habilidad_activada"))
        self.assertTrue(g.state.log.of_type("eleccion_resuelta"))

    def test_37_oro_insuficiente_no_abre_eleccion_de_creditos(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        carta = en_zona(g, Zone.LINEA_ATAQUE)
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        p.creditos_oro_virtual[-1].turno_generacion -= 1
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 3,
        })
        antes = self.foto_con_creditos(g)

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(carta.uid,),
            ))

        self.assertEqual(self.foto_con_creditos(g), antes)
        self.assertFalse(g.elecciones)
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)

    def test_38_oro_fisico_necesario_no_puede_contarse_tambien_como_subir(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        candidata = en_zona(g, Zone.LINEA_ATAQUE)
        oro_fisico = g.state.oro_de_prueba(0)
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 2,
        })
        antes = self.foto_con_creditos(g)

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(oro_fisico.uid,),
            ))

        self.assertEqual(self.foto_con_creditos(g), antes)
        self.assertEqual(candidata.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(oro_fisico.zona, Zone.RESERVA_ORO)
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertFalse(g.elecciones)

    def test_39_oro_elegible_despues_de_protegido_no_se_cuenta_dos_veces(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA, CardType.TOTEM)
        protegidos = [
            en_zona(g, Zone.RESERVA_ORO, CardType.ORO) for _ in range(2)
        ]
        elegido = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        for inst in protegidos:
            inst.jugandose = True
        for inst in (fuente, *protegidos, elegido):
            g.state.identidad_copia(inst)
        coste = Coste(
            oro=1, accion="subir", n=1,
            seleccion=(elegido.uid,),
        )
        antes = self.foto_con_creditos(g)
        for _ in range(2):
            pagable, _motivo = puede_pagar_accion(g, 0, coste)
            self.assertFalse(pagable)
            self.assertEqual(self.foto_con_creditos(g), antes)
        fuente.jugandose = True
        self.assertFalse(puede_pagar_accion(g, 0, Coste(
            oro=1, accion="subir", n=1,
        ))[0])

        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
        })
        before_activation = self.foto_con_creditos(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(elegido.uid,)))
        self.assertEqual(self.foto_con_creditos(g), before_activation)
        self.assertEqual(elegido.zona, Zone.RESERVA_ORO)
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in protegidos))
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertFalse(g.state.log.of_type("coste_pagado"))
        self.assertFalse(g.state.log.of_type("habilidad_activada"))

    def test_40_activacion_subir_rechaza_oro_compartido_con_coste(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA, CardType.TOTEM)
        protegido = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        elegido = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        protegido.jugandose = True
        for inst in (fuente, protegido, elegido):
            g.state.identidad_copia(inst)
        ejecuciones = []
        self.addCleanup(EFECTOS.pop, "_test_coste_subir_post", None)
        EFECTOS["_test_coste_subir_post"] = (
            lambda *_a, **_kw: ejecuciones.append("ejecutado") or {}
        )
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
        })
        antes = self.foto_con_creditos(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(elegido.uid,)))
        self.assertEqual(self.foto_con_creditos(g), antes)
        self.assertEqual(ejecuciones, [])
        self.assertEqual(elegido.zona, Zone.RESERVA_ORO)
        self.assertEqual(protegido.zona, Zone.RESERVA_ORO)
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertFalse(g.state.log.of_type("coste_pagado"))
        self.assertFalse(g.state.log.of_type("habilidad_activada"))

    def test_01_paga_una_carta_y_autoelige_la_unica(self):
        g = nueva()
        carta = en_zona(g, Zone.LINEA_DEFENSA)
        puede, motivo = puede_pagar_accion(g, 0, Coste(accion="subir", n=1))
        self.assertTrue(puede, motivo)
        pago = pagar_accion(g, 0, Coste(accion="subir", n=1))
        self.assertEqual(pago.cartas, [carta.uid])
        self.assertEqual(carta.zona, Zone.MANO)
        self.assertEqual(pago.estado, "pagado")

    def test_02_varias_cartas_pago_completo_y_escasez(self):
        g = nueva()
        primera = en_zona(g, Zone.LINEA_DEFENSA)
        segunda = en_zona(g, Zone.LINEA_ATAQUE)
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=2,
                        seleccion=(primera.uid, segunda.uid)),
        )
        self.assertCountEqual(pago.cartas, [primera.uid, segunda.uid])
        self.assertEqual((primera.zona, segunda.zona), (Zone.MANO, Zone.MANO))

        g = nueva()
        en_zona(g, Zone.LINEA_DEFENSA)
        antes = foto(g)
        self.assertFalse(puede_pagar_accion(g, 0, Coste(accion="subir", n=2))[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, Coste(oro=1, accion="subir", n=2))
        self.assertEqual(foto(g), antes)

    def test_03_seleccion_explicita_valida_con_alternativas(self):
        g = nueva()
        primera = en_zona(g, Zone.LINEA_DEFENSA)
        elegida = en_zona(g, Zone.LINEA_ATAQUE)
        coste = Coste(accion="subir", n=1, seleccion=(elegida.uid,))
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        pago = pagar_accion(g, 0, coste)
        self.assertEqual(pago.cartas, [elegida.uid])
        self.assertEqual(elegida.zona, Zone.MANO)
        self.assertEqual(primera.zona, Zone.LINEA_DEFENSA)

    def test_04_consulta_de_existencia_y_pago_ambiguo_sin_seleccion(self):
        g = nueva()
        en_zona(g, Zone.LINEA_DEFENSA)
        en_zona(g, Zone.LINEA_ATAQUE)
        en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        coste = Coste(oro=1, accion="subir", n=1)
        puede, motivo = puede_pagar_accion(g, 0, coste)
        self.assertTrue(puede, motivo)
        antes = foto(g)
        with self.assertRaisesRegex(CosteNoPagable, "selección"):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)

    def test_05_uids_estrictas_y_selecciones_invalidas_son_atomicas(self):
        entradas = (True, 1.0, "1", (1, 1), (987654321,), ())
        for valor in entradas:
            with self.subTest(seleccion=valor):
                g = nueva()
                c = en_zona(g, Zone.LINEA_DEFENSA)
                if valor == ():
                    coste = Coste(oro=1, accion="subir", n=1, seleccion=valor)
                elif valor == (987654321,):
                    coste = Coste(oro=1, accion="subir", n=1, seleccion=valor)
                elif valor == (1, 1):
                    coste = Coste(oro=1, accion="subir", n=1,
                                  seleccion=(c.uid, c.uid))
                elif valor == "1":
                    coste = Coste(oro=1, accion="subir", n=1,
                                  seleccion=("1",))
                elif valor == 1.0:
                    coste = Coste(oro=1, accion="subir", n=1,
                                  seleccion=(1.0,))
                else:
                    coste = Coste(oro=1, accion="subir", n=1,
                                  seleccion=(True,))
                antes = foto(g)
                self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(g, 0, coste)
                self.assertEqual(foto(g), antes)
                self.assertEqual(c.zona, Zone.LINEA_DEFENSA)

    def test_06_filtro_de_tipo_y_coste_se_aplica_completo(self):
        g = nueva()
        coste_1 = en_zona(g, Zone.LINEA_DEFENSA, coste=1)
        coste_2 = en_zona(g, Zone.LINEA_DEFENSA, coste=2)
        coste_3 = en_zona(g, Zone.LINEA_ATAQUE, coste=3)
        coste_4 = en_zona(g, Zone.LINEA_ATAQUE, coste=4)
        filtro = {"tipo": "Aliado", "coste_min": 2, "coste_max": 3}
        self.assertTrue(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=2, filtro=filtro,
                        seleccion=(coste_2.uid, coste_3.uid)),
        )[0])
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=1, filtro=filtro,
                        seleccion=(coste_1.uid,)),
        )[0])
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=1, filtro=filtro,
                        seleccion=(coste_4.uid,)),
        )[0])
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=1, filtro="totem",
                        seleccion=(en_zona(g, Zone.LINEA_APOYO, CardType.TOTEM).uid,)),
        )
        self.assertEqual(len(pago.cartas), 1)

    def test_07_controlador_paga_y_destino_sigue_al_dueno(self):
        g = nueva()
        carta = en_zona(
            g, Zone.LINEA_DEFENSA, owner=1, controller=0,
        )
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=1, seleccion=(carta.uid,)),
        )
        self.assertEqual(pago.cartas, [carta.uid])
        self.assertEqual(carta.zona, Zone.MANO)
        self.assertIn(carta, g.state.jugadores[1].mano)
        self.assertNotIn(carta, g.state.jugadores[0].mano)

    def test_08_cartas_jugandose_no_son_recursos(self):
        g = nueva()
        protegida = en_zona(g, Zone.LINEA_DEFENSA)
        disponible = en_zona(g, Zone.LINEA_ATAQUE)
        protegida.jugandose = True
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=2),
        )[0])
        self.assertTrue(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=1,
                        seleccion=(disponible.uid,)),
        )[0])
        antes = foto(g)
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(oro=1, accion="subir", n=1,
                        seleccion=(protegida.uid,)),
        )[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, Coste(oro=1, accion="subir", n=1,
                                    seleccion=(protegida.uid,)))
        self.assertEqual(foto(g), antes)

    def test_09_proteccion_de_salida_impide_pagar(self):
        g = nueva()
        protegida = en_zona(g, Zone.LINEA_DEFENSA)
        protegida.no_puede_salir_hasta_turno = g.state.turno + 1
        antes = foto(g)
        coste = Coste(oro=1, accion="subir", n=1,
                      seleccion=(protegida.uid,))
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)

    def test_10_veto_por_efectos_no_se_extiende_a_coste(self):
        g = nueva()
        carta = en_zona(g, Zone.LINEA_DEFENSA)
        g.prohibicion_poner_en_mano = lambda _jugador: (object(), "solo efectos")
        self.assertFalse(g.puede_subir(carta))
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=1, seleccion=(carta.uid,)),
        )
        self.assertEqual(pago.cartas, [carta.uid])
        self.assertEqual(carta.zona, Zone.MANO)

    def test_11_oro_fisico_y_virtual_se_validan_antes_de_cobrarse(self):
        g = nueva()
        p = g.state.jugadores[0]
        p.oro_virtual = 1
        oro = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        carta = en_zona(g, Zone.LINEA_DEFENSA)
        invalido = Coste(oro=2, accion="subir", n=1,
                         seleccion=(carta.uid + 9999,))
        antes = foto(g)
        self.assertFalse(puede_pagar_accion(g, 0, invalido)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, invalido)
        self.assertEqual(foto(g), antes)
        self.assertIn(oro, p.reserva_oro)

        pago = pagar_accion(
            g, 0, Coste(oro=2, accion="subir", n=1,
                        seleccion=(carta.uid,)),
        )
        self.assertEqual(pago.cartas, [carta.uid])
        self.assertEqual(p.oro_virtual, 0)
        self.assertEqual(carta.zona, Zone.MANO)
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)

        g = nueva()
        oro_que_se_quiere_contar_dos_veces = en_zona(
            g, Zone.RESERVA_ORO, CardType.ORO,
        )
        mixto = Coste(
            oro=1, accion="subir", n=1,
            seleccion=(oro_que_se_quiere_contar_dos_veces.uid,),
        )
        antes = foto(g)
        self.assertFalse(puede_pagar_accion(g, 0, mixto)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, mixto)
        self.assertEqual(foto(g), antes)

        g = nueva()
        primero = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        elegido = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        pago = pagar_accion(
            g, 0, Coste(oro=1, accion="subir", n=1,
                        seleccion=(elegido.uid,)),
        )
        self.assertEqual(pago.cartas, [elegido.uid])
        self.assertEqual(primero.zona, Zone.ORO_PAGADO)
        self.assertEqual(elegido.zona, Zone.MANO)

        g = nueva()
        g.state.jugadores[0].oro_virtual = 1
        oro_fisico = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        pago = pagar_accion(
            g, 0, Coste(oro=1, accion="subir", n=1,
                        seleccion=(oro_fisico.uid,)),
        )
        self.assertEqual(pago.cartas, [oro_fisico.uid])
        self.assertEqual(oro_fisico.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)

    def test_12_cero_no_mueve_y_oro_independiente_sigue_pagandose(self):
        g = nueva()
        p = g.state.jugadores[0]
        oro = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        before = foto(g)
        pago_vacio = pagar_accion(g, 0, Coste(accion="subir", n=0))
        self.assertEqual(pago_vacio.cartas, [])
        despues_vacio = foto(g)
        # El intento válido deja su registro de coste, pero no cambia cartas,
        # Oro, elecciones ni el estado del RNG.
        self.assertEqual(despues_vacio[:2], before[:2])
        self.assertEqual(despues_vacio[3:], before[3:])
        pago_oro = pagar_accion(g, 0, Coste(oro=1, accion="subir", n=0))
        self.assertEqual(pago_oro.cartas, [])
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(p.reserva_oro, [])

        g = nueva()
        carta = en_zona(g, Zone.LINEA_DEFENSA)
        oro = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        coste = Coste(oro=1, accion="subir", n=0,
                      seleccion=(carta.uid,))
        antes = foto(g)
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), antes)
        self.assertEqual((carta.zona, oro.zona),
                         (Zone.LINEA_DEFENSA, Zone.RESERVA_ORO))

    def test_13_portador_y_arma_no_son_dos_recursos(self):
        g = nueva()
        portador = en_zona(g, Zone.LINEA_DEFENSA)
        arma = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA)
        portador.armas.append(arma.uid)
        coste = Coste(oro=1, accion="subir", n=2,
                      seleccion=(portador.uid, arma.uid))
        before = foto(g)
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(foto(g), before)

    def test_14_existencia_usa_maximo_compatible_de_varios_arrastres(self):
        g = nueva()
        p1 = en_zona(g, Zone.LINEA_DEFENSA)
        a1 = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA)
        p2 = en_zona(g, Zone.LINEA_ATAQUE)
        a2 = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA)
        independiente = en_zona(g, Zone.LINEA_DEFENSA)
        p1.armas.append(a1.uid)
        p2.armas.append(a2.uid)
        self.assertTrue(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=3),
        )[0])
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=4),
        )[0])
        seleccion = (p1.uid, p2.uid, independiente.uid)
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=3, seleccion=seleccion),
        )
        self.assertCountEqual(pago.cartas, seleccion)
        self.assertTrue(all(c.zona is Zone.MANO for c in (p1, a1, p2, a2, independiente)))
        uids_esperados = {p1.uid, a1.uid, p2.uid, a2.uid, independiente.uid}
        moves = [e for e in g.state.log.events if e.tipo == "mover"
                 and e.datos.get("carta") in uids_esperados]
        uids_movidos = [e.datos["carta"] for e in moves]
        self.assertEqual(len(uids_movidos), 5)
        self.assertEqual(set(uids_movidos), uids_esperados)

    def test_14b_autoselecciona_la_unica_combinacion_compatible(self):
        g = nueva()
        portador = en_zona(g, Zone.LINEA_DEFENSA)
        primera_arma = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA)
        segunda_arma = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA)
        portador.armas.extend((primera_arma.uid, segunda_arma.uid))
        coste = Coste(accion="subir", n=2)
        set_activada(g, portador, {"tipo": "accion", "accion": "subir", "n": 2})

        puede, motivo = puede_pagar_accion(g, 0, coste)
        self.assertTrue(puede, motivo)
        acciones = [
            accion for accion in g.acciones_legales()
            if accion.tipo.value == "activar_habilidad"
            and accion.uid == portador.uid
        ]
        self.assertEqual(len(acciones), 1)
        self.assertEqual(acciones[0].uids, ())
        pago = pagar_accion(g, 0, coste)
        self.assertCountEqual(pago.cartas, [primera_arma.uid, segunda_arma.uid])
        self.assertEqual(portador.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(primera_arma.zona, Zone.MANO)
        self.assertEqual(segunda_arma.zona, Zone.MANO)

    def test_15_subir_arma_directamente_la_desvincula(self):
        g = nueva()
        portador = en_zona(g, Zone.LINEA_DEFENSA)
        arma = en_zona(g, Zone.LINEA_APOYO, CardType.ARMA, owner=1, controller=0)
        portador.armas.append(arma.uid)
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=1, seleccion=(arma.uid,)),
        )
        self.assertEqual(pago.cartas, [arma.uid])
        self.assertEqual(arma.zona, Zone.MANO)
        self.assertIn(arma, g.state.jugadores[1].mano)
        self.assertEqual(portador.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn(arma.uid, portador.armas)

    def test_16_origen_por_defecto_y_cementerio_explicito(self):
        g = nueva()
        tumba = en_zona(g, Zone.CEMENTERIO)
        tumba_rival = en_zona(g, Zone.CEMENTERIO, owner=1)
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=1),
        )[0])
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=1, zona=Zone.CEMENTERIO),
        )[0])
        with self.assertRaises(CosteNoPagable):
            coste_activacion_declarado({
                "tipo": "accion", "accion": "subir", "n": 1,
                "zona": "cementerio", "autoriza_cementerio": 1,
            })
        with self.assertRaises(CosteNoPagable):
            coste_activacion_declarado({
                "tipo": "accion", "accion": "subir", "n": 1,
                "zona": Zone.LINEA_DEFENSA, "autoriza_cementerio": True,
            })
        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(
                accion="subir", n=1, zona=Zone.CEMENTERIO,
                autoriza_cementerio=True, seleccion=(tumba_rival.uid,),
            ),
        )[0])
        coste_explicito = Coste(
            accion="subir", n=1, zona=Zone.CEMENTERIO,
            autoriza_cementerio=True, seleccion=(tumba.uid,),
        )
        self.assertTrue(puede_pagar_accion(g, 0, coste_explicito)[0])
        pago = pagar_accion(g, 0, coste_explicito)
        self.assertEqual(pago.cartas, [tumba.uid])
        self.assertEqual(tumba.zona, Zone.MANO)

        declaracion_sin_autorizacion = {
            "tipo": "accion", "accion": "subir", "n": 1,
            "zona": "cementerio",
        }
        with self.assertRaises(CosteNoPagable):
            coste_activacion_declarado(declaracion_sin_autorizacion)
        declaracion_autorizada = {
            **declaracion_sin_autorizacion, "autoriza_cementerio": True,
        }
        tumba_autorizada = en_zona(g, Zone.CEMENTERIO)
        coste_declarado = coste_activacion_declarado(
            declaracion_autorizada, seleccion=(tumba_autorizada.uid,),
        )
        self.assertTrue(puede_pagar_accion(g, 0, coste_declarado)[0])

        salidas = []
        clave_salida = "_test_coste_subir_cementerio_no_salida"

        def salida(game, jugador, **params):
            salidas.append(params.get("carta"))
            return {"hecho": True}

        EFECTOS[clave_salida] = salida
        try:
            g.registro.registrar(
                tumba_autorizada.uid,
                Disparador("salida", "salida:cementerio_coste", [clave_salida]),
            )
            pago = pagar_accion(g, 0, coste_declarado)
            self.assertEqual(pago.cartas, [tumba_autorizada.uid])
            self.assertEqual(tumba_autorizada.zona, Zone.MANO)
            self.assertEqual(salidas, [])
        finally:
            EFECTOS.pop(clave_salida, None)

    def test_17_las_cinco_zonas_en_juego_son_origenes_por_defecto(self):
        g = nueva()
        cartas = [
            en_zona(g, Zone.LINEA_DEFENSA),
            en_zona(g, Zone.LINEA_ATAQUE),
            en_zona(g, Zone.LINEA_APOYO, CardType.TOTEM),
            en_zona(g, Zone.RESERVA_ORO, CardType.ORO),
            en_zona(g, Zone.ORO_PAGADO, CardType.ORO),
        ]
        seleccion = tuple(c.uid for c in cartas)
        self.assertTrue(puede_pagar_accion(
            g, 0, Coste(accion="subir", n=5, seleccion=seleccion),
        )[0])
        pago = pagar_accion(
            g, 0, Coste(accion="subir", n=5, seleccion=seleccion),
        )
        self.assertCountEqual(pago.cartas, seleccion)
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

    def test_18_consultas_repetidas_son_puras(self):
        g = nueva()
        en_zona(g, Zone.LINEA_DEFENSA)
        en_zona(g, Zone.LINEA_ATAQUE)
        p = g.state.jugadores[0]
        p.oro_virtual = 1
        coste = Coste(oro=1, accion="subir", n=1)
        antes = foto(g)
        respuestas = [puede_pagar_accion(g, 0, coste) for _ in range(5)]
        self.assertTrue(all(r[0] for r in respuestas), respuestas)
        self.assertEqual(foto(g), antes)

    def test_19_activacion_espera_salida_con_eleccion_y_ejecuta_una_vez(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        pagar = en_zona(g, Zone.LINEA_ATAQUE)
        g.state.jugadores[0].oro_virtual = 1
        efectos = []
        clave = "_test_coste_subir_post_18"

        def efecto_post(game, jugador, **params):
            efectos.append((jugador, params.get("fuente").uid))
            return {"hecho": True}

        def salida(game, jugador, **params):
            pend = EleccionPendiente(
                clave="coste_subir_salida_18", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="elige",
                opciones=("a", "b"), parametro="opcion",
            )
            game.elecciones.append(pend)
            return {"pendientes": [pend]}

        EFECTOS[clave] = efecto_post
        EFECTOS["_test_coste_subir_salida_18"] = salida
        try:
            g.registro.registrar(
                pagar.uid,
                Disparador("salida", "salida:coste18", ["_test_coste_subir_salida_18"]),
            )
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1,
                "oro": 1,
            }, [{"v": clave}])
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(pagar.uid,)))
            self.assertEqual(pagar.zona, Zone.MANO)
            self.assertEqual(efectos, [])
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
            self.assertIn("fixture:subir", fuente.habilidades_usadas)
            puede, motivo = g.puede_activar_habilidad(
                fuente, "fixture:subir",
            )
            self.assertFalse(puede, motivo)
            pagos_oro_antes = sum(
                e.tipo == "coste_pagado" for e in g.state.log.events
            )
            g.aplicar(Action.elegir_opcion("a"))
            self.assertEqual(efectos, [(0, fuente.uid)])
            self.assertEqual(g.elecciones, [])
            self.assertIn("fixture:subir", fuente.habilidades_usadas)
            self.assertEqual(
                sum(e.tipo == "coste_pagado" for e in g.state.log.events),
                pagos_oro_antes,
            )
        finally:
            EFECTOS.pop(clave, None)
            EFECTOS.pop("_test_coste_subir_salida_18", None)

    def test_19b_una_vez_por_turno_bloquea_reentrada_durante_pago(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        pagar_primera = en_zona(g, Zone.LINEA_ATAQUE)
        pagar_segunda = en_zona(g, Zone.LINEA_APOYO)
        ejecuciones = []
        rechazos = []
        consultas = []
        clave_post = "_test_coste_subir_reentrada_post"
        clave_salida = "_test_coste_subir_reentrada_salida"

        def efecto_post(game, jugador, **params):
            ejecuciones.append((jugador, params.get("fuente").uid))
            return {"hecho": True}

        def salida(game, jugador, **params):
            consultas.append(game.puede_activar_habilidad(
                fuente, "fixture:subir",
            ))
            try:
                # Reentrada por la API real, dentro del despacho de salida del
                # primer pago. Un rechazo de esta acción se maneja aquí como
                # parte del programa de salida y no aborta la salida de B.
                game.aplicar(Action.habilidad(
                    fuente.uid, seleccion=(pagar_segunda.uid,),
                ))
            except GameError as exc:
                rechazos.append(str(exc))
            return {"hecho": True}

        EFECTOS[clave_post] = efecto_post
        EFECTOS[clave_salida] = salida
        try:
            g.registro.registrar(
                pagar_primera.uid,
                Disparador("salida", "salida:coste_subir_reentrada", [clave_salida]),
            )
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1,
            }, [{"v": clave_post}])

            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(pagar_primera.uid,),
            ))

            self.assertEqual(
                (len(rechazos), pagar_segunda.zona, len(ejecuciones)),
                (1, Zone.LINEA_APOYO, 1),
            )
            self.assertIn("Ya se utilizó", rechazos[0])
            self.assertEqual(len(consultas), 1)
            self.assertFalse(consultas[0][0], consultas[0][1])
            self.assertEqual(ejecuciones, [(0, fuente.uid)])
            self.assertFalse(g.elecciones)
        finally:
            EFECTOS.pop(clave_post, None)
            EFECTOS.pop(clave_salida, None)

    def test_19c_asignacion_de_creditos_precede_al_compromiso_y_a_la_reentrada(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        pagar_primera = en_zona(g, Zone.LINEA_ATAQUE)
        pagar_segunda = en_zona(g, Zone.LINEA_APOYO)
        p = g.state.jugadores[0]
        g.state.generar_oro_virtual(0, 1)
        g.state.generar_oro_virtual(0, 1)
        libre_actual, libre_anterior = p.creditos_oro_virtual
        libre_anterior.turno_generacion -= 1
        ejecuciones = []
        rechazos = []
        clave_post = "_test_coste_subir_creditos_post"
        clave_salida = "_test_coste_subir_creditos_salida"

        def efecto_post(game, jugador, **params):
            ejecuciones.append((jugador, params.get("fuente").uid))
            return {"hecho": True}

        def salida(game, jugador, **params):
            try:
                game.aplicar(Action.habilidad(
                    fuente.uid, seleccion=(pagar_segunda.uid,),
                ))
            except GameError as exc:
                rechazos.append(str(exc))
            return {"hecho": True}

        EFECTOS[clave_post] = efecto_post
        EFECTOS[clave_salida] = salida
        try:
            g.registro.registrar(
                pagar_primera.uid,
                Disparador("salida", "salida:coste_subir_creditos", [clave_salida]),
            )
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "oro": 1, "n": 1,
            }, [{"v": clave_post}])
            prefijo_accion_activacion = (
                f"activar_habilidad uid={fuente.uid} "
                f"uids=[{pagar_primera.uid}]"
            )
            activaciones_antes = sum(
                str(e.datos.get("acc", "")).startswith(
                    prefijo_accion_activacion
                )
                for e in g.state.log.of_type("accion")
            )

            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(pagar_primera.uid,),
            ))

            self.assertEqual(len(g.elecciones), 1)
            self.assertIs(g.elecciones[0].tipo, TipoEleccion.OPCION)
            self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
            self.assertEqual(sum(
                str(e.datos.get("acc", "")).startswith(
                    prefijo_accion_activacion
                )
                for e in g.state.log.of_type("accion")
            ), activaciones_antes)
            self.assertEqual(pagar_primera.zona, Zone.LINEA_ATAQUE)
            self.assertEqual(pagar_segunda.zona, Zone.LINEA_APOYO)
            opcion = g.acciones_legales()[0]
            g.aplicar(opcion)

            self.assertEqual(pagar_primera.zona, Zone.MANO)
            self.assertEqual(pagar_segunda.zona, Zone.LINEA_APOYO)
            self.assertEqual(len(rechazos), 1)
            self.assertIn("Ya se utilizó", rechazos[0])
            self.assertEqual(ejecuciones, [(0, fuente.uid)])
            self.assertEqual(libre_actual.cantidad + libre_anterior.cantidad, 1)
            self.assertEqual(sum(
                str(e.datos.get("acc", "")).startswith(
                    prefijo_accion_activacion
                )
                for e in g.state.log.of_type("accion")
            ), activaciones_antes + 1)
            self.assertFalse(g.elecciones)
        finally:
            EFECTOS.pop(clave_post, None)
            EFECTOS.pop(clave_salida, None)

    def test_20_habilidades_de_salida_anidadas_terminan_antes_del_efecto(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        pagar = en_zona(g, Zone.LINEA_ATAQUE)
        orden = []

        def primera(game, jugador, **params):
            orden.append("salida_1")
            e = EleccionPendiente(
                clave="coste_subir_anidada_1", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="1", opciones=("seguir",),
            )
            game.elecciones.append(e)
            return {"pendientes": [e]}

        def segunda(game, jugador, **params):
            orden.append("salida_2")
            e = EleccionPendiente(
                clave="coste_subir_anidada_2", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="2", opciones=("seguir",),
            )
            game.elecciones.append(e)
            return {"pendientes": [e]}

        def efecto_post(game, jugador, **params):
            orden.append("efecto")
            return {"hecho": True}

        EFECTOS["_test_coste_subir_19_a"] = primera
        EFECTOS["_test_coste_subir_19_b"] = segunda
        EFECTOS["_test_coste_subir_19_post"] = efecto_post
        try:
            g.registro.registrar(
                pagar.uid,
                Disparador("salida", "salida:coste19:a",
                           ["_test_coste_subir_19_a"]),
            )
            g.registro.registrar(
                pagar.uid,
                Disparador("salida", "salida:coste19:b",
                           ["_test_coste_subir_19_b"]),
            )
            set_activada(g, fuente, {"tipo": "accion", "accion": "subir"},
                         [{"v": "_test_coste_subir_19_post"}])
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(pagar.uid,)))
            # ECL-015 Q1: dos salidas simultaneas del mismo controlador se ordenan.
            while g.elecciones and g.elecciones[0].tipo.value == "orden":
                e = g.elecciones[0]
                g.aplicar(Action.elegir_orden(
                    next(u for u in e.candidatos if u not in e.eleccion_uids)))
            self.assertEqual(orden, ["salida_1"])
            g.aplicar(Action.elegir_opcion("seguir"))
            self.assertEqual(orden, ["salida_1", "salida_2"])
            self.assertEqual(g.elecciones[0].clave, "coste_subir_anidada_2")
            g.aplicar(Action.elegir_opcion("seguir"))
            self.assertEqual(orden, ["salida_1", "salida_2", "efecto"])
        finally:
            for nombre in ("_test_coste_subir_19_a", "_test_coste_subir_19_b",
                           "_test_coste_subir_19_post"):
                EFECTOS.pop(nombre, None)

    def test_21_aborto_error_y_derrota_no_cancelan_pago_ni_ejecutan_efecto(self):
        for modo in ("aborto", "error", "derrota"):
            with self.subTest(modo=modo):
                g = nueva()
                fuente = en_zona(g, Zone.LINEA_DEFENSA)
                pagar = en_zona(g, Zone.LINEA_ATAQUE)
                ejecutado = []

                def salida(game, jugador, **params):
                    if modo == "aborto":
                        return {"abortar": True}
                    if modo == "error":
                        return {"errores": {"salida": "fallo de prueba"}}
                    game.state.registrar_perdida(1, "derrota_en_salida_coste")
                    return {"hecho": True}

                def efecto_post(game, jugador, **params):
                    ejecutado.append(True)
                    return {"hecho": True}

                sufijo = f"_test_coste_subir_20_{modo}"
                EFECTOS[sufijo] = salida
                EFECTOS[sufijo + "_post"] = efecto_post
                try:
                    g.registro.registrar(
                        pagar.uid,
                        Disparador("salida", "salida:coste20", [sufijo]),
                    )
                    set_activada(
                        g, fuente, {"tipo": "accion", "accion": "subir"},
                        [{"v": sufijo + "_post"}],
                    )
                    g.aplicar(Action.habilidad(fuente.uid,
                                               seleccion=(pagar.uid,)))
                    self.assertEqual(pagar.zona, Zone.MANO)
                    self.assertEqual(ejecutado, [])
                    self.assertIn("fixture:subir", fuente.habilidades_usadas)
                    self.assertFalse(g.puede_activar_habilidad(
                        fuente, "fixture:subir",
                    )[0])
                    if modo == "derrota":
                        self.assertIsNotNone(g.state.ganador)
                    else:
                        self.assertTrue(any(
                            e.tipo == "coste_subir_resolucion"
                            for e in g.state.log.events
                        ))
                finally:
                    EFECTOS.pop(sufijo, None)
                    EFECTOS.pop(sufijo + "_post", None)

    def test_22_acciones_legales_exponen_uid_cuando_hay_alternativas(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        primera = en_zona(g, Zone.LINEA_ATAQUE)
        segunda = en_zona(g, Zone.LINEA_APOYO, CardType.TOTEM)
        efectos = []
        clave = "_test_coste_subir_acciones_legales"
        EFECTOS[clave] = lambda game, jugador, **params: (
            efectos.append((jugador, params.get("fuente").uid)) or {"hecho": True}
        )
        try:
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1,
            }, [{"v": clave}])
            acciones = [a for a in g.acciones_legales(0)
                        if a.tipo.value == "activar_habilidad"
                        and a.uid == fuente.uid]
            self.assertCountEqual(
                [a.uids for a in acciones],
                [(fuente.uid,), (primera.uid,), (segunda.uid,)],
            )
            accion = next(a for a in acciones if a.uids == (segunda.uid,))
            g.aplicar(accion)
            self.assertEqual(segunda.zona, Zone.MANO)
            self.assertEqual(primera.zona, Zone.LINEA_ATAQUE)
            self.assertEqual(efectos, [(0, fuente.uid)])
        finally:
            EFECTOS.pop(clave, None)

    def test_23_la_fuente_puede_ser_el_recurso_y_su_efecto_resuelve(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        efectos = []
        clave = "_test_coste_subir_fuente"

        def efecto(game, jugador, **params):
            efectos.append((jugador, params.get("fuente")))
            return {"hecho": True}

        EFECTOS[clave] = efecto
        try:
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1,
            }, [{"v": clave}])
            accion = next(
                a for a in g.acciones_legales(0)
                if a.tipo.value == "activar_habilidad" and a.uid == fuente.uid
            )
            g.aplicar(accion)
            self.assertEqual(fuente.zona, Zone.MANO)
            self.assertEqual(len(efectos), 1)
            self.assertIs(efectos[0][1], fuente)
            self.assertFalse(fuente.habilidades_usadas)
            g.state.mover(fuente, Zone.LINEA_DEFENSA, razon="nueva_copia_test")
            self.assertTrue(g.puede_activar_habilidad(
                fuente, "fixture:subir",
            )[0])
        finally:
            EFECTOS.pop(clave, None)

    def test_24_fallo_tardio_de_salida_no_recobra_ni_ejecuta_efecto(self):
        for modo in ("aborto", "error", "derrota"):
            with self.subTest(modo=modo):
                g = nueva()
                fuente = en_zona(g, Zone.LINEA_DEFENSA)
                pagar = en_zona(g, Zone.LINEA_ATAQUE)
                opcion = en_zona(g, Zone.LINEA_APOYO)
                g.state.jugadores[0].oro_virtual = 1
                efecto_post = []
                sufijo = f"_test_coste_subir_tardio_{modo}"

                def reanudar(game):
                    if modo == "aborto":
                        return {"abortar": True}
                    if modo == "error":
                        return {"errores": {"salida": "fallo tardío"}}
                    game.state.registrar_perdida(1, "derrota_en_salida_tardia")
                    return {"hecho": {"derrota": True}}

                def salida(game, jugador, **params):
                    pend = EleccionPendiente(
                        clave=sufijo, jugador=jugador,
                        tipo=TipoEleccion.CARTAS, prompt="elige",
                        candidatos=(opcion.uid,), n=1, maximo=1,
                        al_resolver=reanudar,
                    )
                    game.elecciones.append(pend)
                    return {"pendientes": [pend]}

                def posterior(game, jugador, **params):
                    efecto_post.append(True)
                    return {"hecho": True}

                EFECTOS[sufijo] = salida
                EFECTOS[sufijo + "_post"] = posterior
                try:
                    g.registro.registrar(
                        pagar.uid,
                        Disparador("salida", f"salida:{sufijo}", [sufijo]),
                    )
                    set_activada(g, fuente, {
                        "tipo": "accion", "accion": "subir", "n": 1,
                        "oro": 1,
                    }, [{"v": sufijo + "_post"}])
                    g.aplicar(Action.habilidad(
                        fuente.uid, seleccion=(pagar.uid,),
                    ))
                    self.assertEqual(pagar.zona, Zone.MANO)
                    self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
                    self.assertEqual(efecto_post, [])
                    self.assertEqual(len(g.elecciones), 1)
                    self.assertIn("fixture:subir", fuente.habilidades_usadas)
                    pagos_oro = sum(
                        e.tipo == "coste_pagado" for e in g.state.log.events
                    )
                    g.aplicar(Action.elegir_cartas((opcion.uid,)))
                    self.assertEqual(efecto_post, [])
                    self.assertEqual(g.elecciones, [])
                    self.assertEqual(
                        sum(e.tipo == "coste_pagado" for e in g.state.log.events),
                        pagos_oro,
                    )
                    self.assertIn("fixture:subir", fuente.habilidades_usadas)
                    resultado = [
                        e for e in g.state.log.events
                        if e.tipo == "coste_subir_resolucion"
                        and e.datos.get("clave") == "fixture:subir"
                    ]
                    self.assertEqual(resultado[-1].datos["estado"], {
                        "aborto": "pagado_abortado",
                        "error": "pagado_fallido",
                        "derrota": "pagado_derrota",
                    }[modo])
                finally:
                    EFECTOS.pop(sufijo, None)
                    EFECTOS.pop(sufijo + "_post", None)

    def test_25_seleccion_invalida_no_compromete_y_luego_admite_pago_valido(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        primera = en_zona(g, Zone.LINEA_ATAQUE)
        segunda = en_zona(g, Zone.LINEA_APOYO)
        g.state.jugadores[0].oro_virtual = 1
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
        })

        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(primera.uid + 100000,),
            ))
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 1)
        self.assertEqual((primera.zona, segunda.zona), (
            Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
        ))
        self.assertFalse(any(
            e.tipo == "coste_pagado" for e in g.state.log.events
        ))

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(primera.uid,)))
        self.assertIn("fixture:subir", fuente.habilidades_usadas)
        self.assertEqual(primera.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(segunda.zona, Zone.LINEA_APOYO)

    def test_26_pago_ambiguo_sin_uid_no_compromete(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        primera = en_zona(g, Zone.LINEA_ATAQUE)
        segunda = en_zona(g, Zone.LINEA_APOYO)
        set_activada(g, fuente, {"tipo": "accion", "accion": "subir", "n": 1})

        puede, motivo = g.puede_activar_habilidad(fuente, "fixture:subir")
        self.assertTrue(puede, motivo)  # Existe selección legal.
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid))
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertEqual((primera.zona, segunda.zona), (
            Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
        ))

        g.aplicar(Action.habilidad(fuente.uid, seleccion=(segunda.uid,)))
        self.assertEqual(segunda.zona, Zone.MANO)

    def test_27_oro_insuficiente_no_compromete_ni_mueve(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        pagar = en_zona(g, Zone.LINEA_ATAQUE)
        g.state.jugadores[0].oro_virtual = 1
        set_activada(g, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 2,
        })

        before = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid, seleccion=(pagar.uid,)))
        self.assertNotIn("fixture:subir", fuente.habilidades_usadas)
        self.assertEqual(foto(g)[:2], before[:2])
        self.assertEqual(foto(g)[3:], before[3:])
        self.assertEqual(pagar.zona, Zone.LINEA_ATAQUE)

        g.state.jugadores[0].oro_virtual = 2
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(pagar.uid,)))
        self.assertEqual(g.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(pagar.zona, Zone.MANO)
        self.assertIn("fixture:subir", fuente.habilidades_usadas)

    def test_28_la_fuente_que_reingresa_mientras_suspende_no_recibe_marca_tardia(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        efecto = []
        clave_salida = "_test_coste_subir_reentrada_copia_salida"
        clave_post = "_test_coste_subir_reentrada_copia_post"

        def salida(game, jugador, **params):
            game.state.mover(fuente, Zone.CEMENTERIO, razon="reentrada_test")
            game.state.mover(
                fuente, Zone.LINEA_DEFENSA, controlador=0,
                razon="reentrada_test",
            )
            pendiente = EleccionPendiente(
                clave="coste_subir_copia_reentrada", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="elige",
                opciones=("seguir",), parametro="opcion",
            )
            game.elecciones.append(pendiente)
            return {"pendientes": [pendiente]}

        def posterior(game, jugador, **params):
            efecto.append((jugador, params.get("fuente").uid))
            return {"hecho": True}

        EFECTOS[clave_salida] = salida
        EFECTOS[clave_post] = posterior
        try:
            g.registro.registrar(
                fuente.uid,
                Disparador(
                    "salida", "salida:coste_subir_copia_reentrada",
                    [clave_salida],
                ),
            )
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1,
            }, [{"v": clave_post}])

            g.aplicar(Action.habilidad(fuente.uid, seleccion=(fuente.uid,)))
            self.assertEqual(fuente.zona, Zone.LINEA_DEFENSA)
            self.assertFalse(fuente.habilidades_usadas)
            self.assertTrue(g.puede_activar_habilidad(
                fuente, "fixture:subir",
            )[0])
            self.assertEqual(efecto, [])
            self.assertEqual(len(g.elecciones), 1)

            g.aplicar(Action.elegir_opcion("seguir"))
            self.assertEqual(efecto, [(0, fuente.uid)])
            self.assertFalse(fuente.habilidades_usadas)
            self.assertTrue(g.puede_activar_habilidad(
                fuente, "fixture:subir",
            )[0])
        finally:
            EFECTOS.pop(clave_salida, None)
            EFECTOS.pop(clave_post, None)

    def test_29_marca_acotada_a_clave_y_copia_y_no_limita_habilidades_libres(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        otra_copia = en_zona(g, Zone.LINEA_APOYO)
        pagar = en_zona(g, Zone.LINEA_ATAQUE)
        ejecutadas = []
        post = "_test_coste_subir_otra_habilidad_post"
        otra = "_test_coste_subir_otra_habilidad_libre"
        salida = "_test_coste_subir_otra_habilidad_salida"

        def efecto(game, jugador, **params):
            ejecutadas.append(params.get("fuente").uid)
            return {"hecho": True}

        def reentrada(game, jugador, **params):
            game.aplicar(Action.habilidad(fuente.uid, objetivo=1))
            game.aplicar(Action.habilidad(fuente.uid, objetivo=1))
            game.aplicar(Action.habilidad(otra_copia.uid, objetivo=1))
            return {"hecho": True}

        EFECTOS[post] = efecto
        EFECTOS[otra] = efecto
        EFECTOS[salida] = reentrada
        try:
            g.habilidades[fuente.def_id] = {
                "activadas": [
                    {
                        "clave": "fixture:una_vez",
                        "una_vez_por_turno": True,
                        "coste": {
                            "tipo": "accion", "accion": "subir", "n": 1,
                        },
                        "programa": [{"v": post}],
                    },
                    {
                        "clave": "fixture:sin_limite",
                        "una_vez_por_turno": False,
                        "programa": [{"v": otra}],
                    },
                ],
            }
            g.registro.registrar(
                pagar.uid,
                Disparador("salida", "salida:otra_habilidad", [salida]),
            )

            g.aplicar(Action.habilidad(
                fuente.uid, objetivo=0, seleccion=(pagar.uid,),
            ))
            self.assertEqual(ejecutadas, [
                fuente.uid, fuente.uid, otra_copia.uid, fuente.uid,
            ])
            self.assertIn("fixture:una_vez", fuente.habilidades_usadas)
            self.assertNotIn("fixture:sin_limite", fuente.habilidades_usadas)
            self.assertFalse(otra_copia.habilidades_usadas)
        finally:
            EFECTOS.pop(post, None)
            EFECTOS.pop(otra, None)
            EFECTOS.pop(salida, None)

    def test_30_habilidad_sin_limite_se_puede_activar_repetidamente(self):
        g = nueva()
        fuente = en_zona(g, Zone.LINEA_DEFENSA)
        ejecuciones = []
        clave = "_test_coste_subir_sin_limite"
        EFECTOS[clave] = lambda game, jugador, **params: (
            ejecuciones.append(params.get("fuente").uid) or {"hecho": True}
        )
        try:
            g.habilidades[fuente.def_id] = {
                "activadas": [{
                    "clave": "fixture:sin_limite_directa",
                    "una_vez_por_turno": False,
                    "programa": [{"v": clave}],
                }],
            }
            g.aplicar(Action.habilidad(fuente.uid))
            g.aplicar(Action.habilidad(fuente.uid))
            self.assertEqual(ejecuciones, [fuente.uid, fuente.uid])
            self.assertFalse(fuente.habilidades_usadas)
        finally:
            EFECTOS.pop(clave, None)

    def test_31_copias_independientes_reanudan_sin_contaminar_usos(self):
        g = nueva()
        primera_fuente = en_zona(g, Zone.LINEA_DEFENSA)
        segunda_fuente = en_zona(g, Zone.LINEA_ATAQUE)
        primera_candidata = en_zona(g, Zone.LINEA_APOYO)
        segunda_candidata = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        posteriores = []
        clave_salida = "_test_coste_subir_independiente_salida"
        clave_post = "_test_coste_subir_independiente_post"

        def salida(game, jugador, **params):
            pendiente = EleccionPendiente(
                clave="coste_subir_independiente", jugador=jugador,
                tipo=TipoEleccion.OPCION, prompt="elige",
                opciones=("seguir",), parametro="opcion",
            )
            game.elecciones.append(pendiente)
            return {"pendientes": [pendiente]}

        def posterior(game, jugador, **params):
            posteriores.append(params.get("fuente").uid)
            return {"hecho": True}

        EFECTOS[clave_salida] = salida
        EFECTOS[clave_post] = posterior
        try:
            set_activada(g, primera_fuente, {
                "tipo": "accion", "accion": "subir", "n": 1,
            }, [{"v": clave_post}])
            g.registro.registrar(
                primera_candidata.uid,
                Disparador("salida", "salida:independiente", [clave_salida]),
            )
            g.aplicar(Action.habilidad(
                primera_fuente.uid, seleccion=(primera_candidata.uid,),
            ))
            self.assertIn("fixture:subir", primera_fuente.habilidades_usadas)
            self.assertFalse(segunda_fuente.habilidades_usadas)
            g.aplicar(Action.elegir_opcion("seguir"))
            self.assertEqual(posteriores, [primera_fuente.uid])

            g.aplicar(Action.habilidad(
                segunda_fuente.uid, seleccion=(segunda_candidata.uid,),
            ))
            self.assertEqual(posteriores, [
                primera_fuente.uid, segunda_fuente.uid,
            ])
            self.assertIn("fixture:subir", primera_fuente.habilidades_usadas)
            self.assertIn("fixture:subir", segunda_fuente.habilidades_usadas)
            self.assertFalse(g.elecciones)
        finally:
            EFECTOS.pop(clave_salida, None)
            EFECTOS.pop(clave_post, None)

    def test_32_oro_fuente_recompromete_antes_de_salidas_de_subir(self):
        g = nueva()
        fuente = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        segundo_oro = en_zona(g, Zone.RESERVA_ORO, CardType.ORO)
        pagar_primera = en_zona(g, Zone.LINEA_ATAQUE)
        pagar_segunda = en_zona(g, Zone.LINEA_APOYO)
        ejecuciones = []
        rechazos = []
        clave_post = "_test_coste_subir_oro_fuente_post"
        clave_salida = "_test_coste_subir_oro_fuente_salida"

        def efecto_post(game, jugador, **params):
            ejecuciones.append(params.get("fuente").uid)
            return {"hecho": True}

        def salida(game, jugador, **params):
            try:
                game.aplicar(Action.habilidad(
                    fuente.uid, seleccion=(pagar_segunda.uid,),
                ))
            except GameError as exc:
                rechazos.append(str(exc))
            return {"hecho": True}

        EFECTOS[clave_post] = efecto_post
        EFECTOS[clave_salida] = salida
        try:
            g.registro.registrar(
                pagar_primera.uid,
                Disparador("salida", "salida:coste_subir_oro_fuente", [clave_salida]),
            )
            set_activada(g, fuente, {
                "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
            }, [{"v": clave_post}])

            g.aplicar(Action.habilidad(
                fuente.uid, seleccion=(pagar_primera.uid,),
            ))

            self.assertEqual(fuente.zona, Zone.ORO_PAGADO)
            self.assertEqual(segundo_oro.zona, Zone.RESERVA_ORO)
            self.assertEqual(pagar_segunda.zona, Zone.LINEA_APOYO)
            self.assertEqual((len(rechazos), ejecuciones), (
                1, [fuente.uid],
            ))
            self.assertIn("Ya se utilizó", rechazos[0])
            self.assertIn("fixture:subir", fuente.habilidades_usadas)
        finally:
            EFECTOS.pop(clave_post, None)
            EFECTOS.pop(clave_salida, None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
