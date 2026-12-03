"""Auditoría de costes adicionales de Buscar pagados en resolución.

Usa declaraciones pasivas sintéticas: no conecta ni altera cartas del catálogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.costes import Coste, puede_pagar_accion  # noqa: E402
from myl.engine.efectos import aplicar_programa, buscar_castillo  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 70201) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 11, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    for player in game.state.jugadores:
        player.ha_perdido = False
    return game


def poner(game: Game, numero: str, jugador: int, zona: Zone) -> CardInst:
    definicion = next(
        d for d in DB.all()
        if d.numero.lstrip("0") == str(numero).lstrip("0")
    )
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def fuente_sintetica(game: Game, jugador: int, *, ordinal: int = 0) -> CardInst:
    """Carta pública sin restricción de catálogo que no sea la sintética."""
    ya_usados = set(game.restricciones_declaradas)
    candidatas = [d for d in DB.all() if d.id not in ya_usados]
    definicion = candidatas[ordinal]
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador, zona=Zone.ORO_PAGADO,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].oro_pagado.append(inst)
    return inst


def imponer_oro(
    game: Game, fuente: CardInst, n: int, *,
    origenes=('*',), alcance: str = "controlador", tipo: str = "oro",
    clave: str = "restr:test_coste_buscar", condiciones=(),
) -> None:
    decl = _Declaracion(
        clave=clave, texto=f"Para Buscar, paga {n} Oro",
        condiciones=list(condiciones), objetivo="", prohibe="",
    )
    decl.alcance = alcance
    decl.costes_adicionales = [{
        "accion": "buscar", "pagador": "controlador",
        "origenes": list(origenes),
        "coste": {"tipo": tipo, "n": n},
    }]
    game.restricciones_declaradas.setdefault(fuente.def_id, []).append(decl)


def resolver_opcion(game: Game, opcion: str) -> None:
    game.aplicar(Action.elegir_opcion(opcion))


def snapshot(game: Game) -> tuple:
    zonas = tuple(
        tuple(c.uid for c in player.zona(zone))
        for player in game.state.jugadores for zone in Zone
    )
    return (
        zonas, len(game.state.log), repr(game.rng.getstate()),
        repr(game.state.rng.getstate()), len(game.elecciones),
    )


def eventos(game: Game, tipo: str) -> list:
    return game.state.log.of_type(tipo)


class AuditoriaCostesAdicionalesBuscar(unittest.TestCase):
    def test_sin_coste_adicional_conserva_busqueda_normal(self):
        game = nueva()
        candidata = poner(game, "53", 0, Zone.CASTILLO)

        resultado = aplicar_programa(
            game, [{"v": "buscar", "params": {"n": 1}}], 0,
        )

        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(game.elecciones[0].candidatos, (candidata.uid,))
        self.assertEqual(eventos(game, "coste_pagado"), [])

    def test_pago_de_oro_precede_a_inspeccion_y_a_la_eleccion(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        evaluaciones = []
        evaluada_despues_del_pago = []

        def filtro(definicion, contexto):
            evaluaciones.append(definicion.id)
            evaluada_despues_del_pago.append(
                bool(eventos(game, "buscar_coste_adicional_pagado"))
            )
            return True

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "filtro": filtro,
        }}], 0, fuente=fuente)

        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertEqual(evaluaciones, [])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(eventos(game, "buscar_resuelto"), [])
        self.assertEqual(eventos(game, "mostrar_carta"), [])

        resolver_opcion(game, "pagar")

        self.assertTrue(evaluaciones)
        self.assertEqual(set(evaluaciones), {candidata.def_id})
        self.assertTrue(all(evaluada_despues_del_pago))
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].candidatos, (candidata.uid,))
        game.aplicar(Action.elegir_cartas((candidata.uid,)))
        pagos = eventos(game, "coste_pagado")
        self.assertEqual(len(pagos), 1)
        resueltas = [i for i, e in enumerate(game.state.log.events)
                     if e.tipo == "eleccion_resuelta"]
        self.assertEqual(len(resueltas), 2)
        self.assertLess(
            next(i for i, e in enumerate(game.state.log.events)
                 if e.tipo == "coste_pagado"), resueltas[1],
        )

    def test_coste_buscar_elige_creditos_completos_antes_de_inspeccionar(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        game.state.generar_oro_virtual(0, 1)
        game.state.generar_oro_virtual(0, 1)
        game.state.jugadores[0].creditos_oro_virtual[1].turno_generacion -= 1
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        evaluaciones: list[int] = []

        def filtro(definicion, contexto):
            evaluaciones.append(definicion.id)
            return True

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "filtro": filtro,
        }}], 0, fuente=fuente)
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))

        resolver_opcion(game, "pagar")

        self.assertEqual(len(game.elecciones), 1)
        self.assertIn("asignación completa", game.elecciones[0].prompt)
        self.assertEqual(len(game.elecciones[0].opciones), 2)
        self.assertEqual(evaluaciones, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(eventos(game, "coste_pagado"), [])
        self.assertIs(candidata.zona, Zone.CASTILLO)

        game.aplicar(game.acciones_legales()[0])

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].candidatos, (candidata.uid,))
        self.assertEqual(set(evaluaciones), {candidata.def_id})
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "coste_pagado")), 1)
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_pagado")), 1)

        game.aplicar(Action.elegir_cartas((candidata.uid,)))
        self.assertIs(candidata.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "coste_pagado")), 1)
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_pagado")), 1)

    def test_rechazo_voluntario_no_interviene_y_el_programa_exterior_sigue(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 1, Zone.CASTILLO)
        a_robar = poner(game, "56", 0, Zone.CASTILLO)
        evaluaciones = []

        def filtro(definicion, contexto):
            evaluaciones.append(definicion.id)
            return True

        aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "filtro": filtro, "castillo": "rival",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0, fuente=fuente)
        resolver_opcion(game, "no_pagar")

        self.assertEqual(evaluaciones, [])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(eventos(game, "barajar_castillo"), [])
        self.assertEqual(eventos(game, "buscar_resuelto"), [])
        self.assertEqual(eventos(game, "buscar_no_realizado")[0].datos["motivo"],
                         "rechazado")
        robadas = eventos(game, "robar")
        self.assertEqual(len(robadas), 1)
        self.assertIs(a_robar.zona, Zone.MANO)

    def test_impagable_no_cobra_parcialmente_ni_busca(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 2)
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 1, Zone.CASTILLO)
        exterior = poner(game, "56", 0, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "buscar", "params": {"n": 1, "castillo": "rival"}},
            {"v": "robar", "params": {"n": 1}},
        ], 0, fuente=fuente)

        self.assertEqual(len(game.elecciones), 0)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(eventos(game, "coste_pagado"), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])
        self.assertEqual(eventos(game, "buscar_no_realizado")[0].datos["motivo"],
                         "impagable")
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(exterior.zona, Zone.MANO)

    def test_busqueda_privada_fallada_despues_de_pagar_baraja_una_vez(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0)
        resolver_opcion(game, "pagar")
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas(()))

        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(eventos(game, "buscar_resuelto")[-1].datos["fallo_voluntario"],
                         True)

    def test_busqueda_pagada_sin_candidatas_cierra_y_baraja(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        oro = game.state.oro_de_prueba(0)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0)
        resolver_opcion(game, "pagar")

        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(game.elecciones), 0)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(eventos(game, "buscar_resuelto")[-1].datos["movidas"], [])

    def test_origen_alternativo_cobra_solo_el_coste_del_elegido(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1, origenes=("castillo_propio",))
        oro = game.state.oro_de_prueba(0)
        en_castillo = poner(game, "53", 0, Zone.CASTILLO)
        en_cementerio = poner(game, "56", 0, Zone.CEMENTERIO)

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "origenes": ["castillo_propio", "cementerio_propio"],
        }}], 0)
        resolver_opcion(game, "cementerio_propio")

        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(en_castillo.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "coste_pagado")), 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].candidatos, (en_cementerio.uid,))

    def test_imposiciones_de_oro_se_suman_y_no_hay_pago_parcial(self):
        game = nueva()
        fuente1 = fuente_sintetica(game, 0, ordinal=0)
        fuente2 = fuente_sintetica(game, 0, ordinal=1)
        imponer_oro(game, fuente1, 1, clave="restr:oro_1")
        imponer_oro(game, fuente2, 2, clave="restr:oro_2")
        oro1 = game.state.oro_de_prueba(0)
        oro2 = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0)

        self.assertEqual(len(game.elecciones), 0)
        self.assertIs(oro1.zona, Zone.RESERVA_ORO)
        self.assertIs(oro2.zona, Zone.RESERVA_ORO)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(eventos(game, "coste_pagado"), [])
        self.assertEqual(eventos(game, "buscar_no_realizado")[0].datos["coste_oro"], 3)

    def test_reanudacion_de_busqueda_no_cobra_otra_vez_y_exterior_una_vez(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        poner(game, "56", 0, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "buscar", "params": {"n": 1}},
            {"v": "robar", "params": {"n": 1}},
        ], 0, fuente=fuente)
        resolver_opcion(game, "pagar")
        self.assertEqual(len(eventos(game, "coste_pagado")), 1)
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertEqual(len(eventos(game, "coste_pagado")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_controlador_paga_aunque_se_elija_castillo_rival(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        oro_controlador = game.state.oro_de_prueba(0)
        oro_dueno = game.state.oro_de_prueba(1)
        candidata = poner(game, "53", 1, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "origenes": ["castillo_propio", "castillo_rival"],
        }}], 0, fuente=fuente)
        resolver_opcion(game, "castillo_rival")
        resolver_opcion(game, "pagar")

        self.assertIs(oro_controlador.zona, Zone.ORO_PAGADO)
        self.assertIs(oro_dueno.zona, Zone.RESERVA_ORO)
        self.assertEqual(game.elecciones[0].candidatos, (candidata.uid,))

    def test_cero_no_consulta_costes_no_interviene_ni_consume_rng(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        oro = game.state.oro_de_prueba(0)
        poner(game, "53", 0, Zone.CASTILLO)
        antes = snapshot(game)

        resultado = buscar_castillo(game, 0, 0, fuente=fuente)

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(snapshot(game), antes)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_prohibicion_de_mano_y_mano_ajena_se_revalidan_tras_pago(self):
        game = nueva()
        fuente_coste = fuente_sintetica(game, 0)
        imponer_oro(game, fuente_coste, 1)
        oro = game.state.oro_de_prueba(0)
        fuente_veto = poner(game, "266", 1, Zone.RESERVA_ORO)
        veto = _Declaracion(
            clave="restr:test_bloquea_mano", texto="no puede poner en mano",
            objetivo="oponente", prohibe="poner_en_mano",
        )
        veto.alcance = "oponente"
        game.restricciones_declaradas.setdefault(fuente_veto.def_id, []).append(veto)
        candidata = poner(game, "53", 1, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "castillo": "rival", "permitir_mano_ajena": True,
        }}], 0, fuente=fuente_coste)
        resolver_opcion(game, "pagar")
        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "busqueda_bloqueada")), 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)

    def test_consulta_de_pagabilidad_es_pura_y_no_cambia_uid(self):
        game = nueva()
        game.state.oro_de_prueba(0)
        game.state.oro_de_prueba(0)
        antes = snapshot(game)
        siguiente_uid = game.state._next_uid

        pagable, motivo = puede_pagar_accion(game, 0, Coste(oro=2))

        self.assertTrue(pagable)
        self.assertEqual(motivo, "")
        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.state._next_uid, siguiente_uid)

    def test_tipo_de_coste_no_soportado_no_se_ignora(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1, tipo="descartar")
        poner(game, "53", 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0)

        self.assertEqual(len(game.elecciones), 0)
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_no_soportado")), 1)
        self.assertEqual(eventos(game, "buscar_resuelto"), [])

    def test_alcance_declarado_no_aplica_a_otro_origen(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1, origenes=("castillo_propio",))
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CEMENTERIO)

        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio",
            seleccion=(candidata.uid,),
        )

        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(eventos(game, "coste_pagado"), [])
        self.assertEqual(resultado["movidas"], [candidata.uid])
        self.assertIs(candidata.zona, Zone.MANO)

    def test_origen_alternativo_se_elige_antes_de_inspeccionar_o_cobrar(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1, origenes=("castillo_propio",))
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        # ECL-011 P5: el origen publico solo se ofrece con candidata al declarar.
        poner(game, "53", 0, Zone.CEMENTERIO)
        evaluadas_despues_pago = []

        def filtro(definicion, contexto):
            evaluadas_despues_pago.append(
                bool(eventos(game, "buscar_coste_adicional_pagado"))
            )
            return True

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "filtro": filtro,
            "origenes": ["castillo_propio", "cementerio_propio"],
        }}], 0, fuente=fuente)

        self.assertEqual(game.elecciones[0].opciones,
                         ("castillo_propio", "cementerio_propio"))
        # la poda del Cementerio publico (ECL-011 P5) evalua el filtro ANTES de
        # cualquier cobro; se descarta ese registro y se vigila lo posterior.
        self.assertFalse(any(evaluadas_despues_pago))
        evaluadas_despues_pago.clear()
        resolver_opcion(game, "castillo_propio")
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertFalse(any(evaluadas_despues_pago))
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

        resolver_opcion(game, "pagar")

        self.assertTrue(evaluadas_despues_pago)
        self.assertTrue(all(evaluadas_despues_pago))
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(game.elecciones[0].candidatos, (candidata.uid,))

    def test_continua_condicional_puede_imponer_coste_pasivo(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        decl = _Declaracion(
            clave="continua:test_coste_buscar",
            texto="Para Buscar paga un Oro",
            condiciones=[{
                "tipo": "en_zona", "zonas": (Zone.ORO_PAGADO,),
            }],
        )
        decl.alcance = "controlador"
        decl.costes_adicionales = [{
            "accion": "buscar", "pagador": "controlador",
            "origenes": ["castillo"],
            "coste": {"tipo": "oro", "n": 1},
        }]
        game.continuas_declaradas[fuente.def_id] = [decl]
        game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0)

        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertIs(candidata.zona, Zone.CASTILLO)

    def test_falta_de_origen_explicito_no_omite_el_coste(self):
        game = nueva()
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente, 1)
        fuente_decl = game.restricciones_declaradas[fuente.def_id][0]
        fuente_decl.costes_adicionales[0].pop("origenes")
        poner(game, "53", 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0)

        self.assertEqual(game.elecciones, [])
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_no_soportado")), 1)
        self.assertEqual(eventos(game, "buscar_no_realizado")[0].datos["motivo"],
                         "coste_no_soportado")
        self.assertEqual(eventos(game, "buscar_resuelto"), [])

    def test_causa_privada_del_efecto_no_se_expone_en_pago_publico(self):
        game = nueva()
        fuente_regla = fuente_sintetica(game, 0)
        imponer_oro(game, fuente_regla, 1)
        game.state.oro_de_prueba(0)
        fuente_privada = poner(game, "53", 0, Zone.MANO)
        poner(game, "56", 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {"n": 1}}], 0,
                         fuente=fuente_privada)
        resolver_opcion(game, "pagar")

        pago_publico = next(
            e for e in game.eventos_publicos()
            if e["tipo"] == "buscar_coste_adicional_pagado"
        )
        causa_privada = next(
            e for e in game.eventos_para(0)
            if e["tipo"] == "buscar_coste_causa_privada"
        )
        vista_rival = game.eventos_para(1)
        self.assertNotIn("fuente_causal_uid", pago_publico)
        self.assertEqual(causa_privada["fuente_causal_uid"], fuente_privada.uid)
        self.assertNotIn("buscar_coste_causa_privada",
                         [e["tipo"] for e in vista_rival])


if __name__ == "__main__":
    unittest.main(verbosity=2)
