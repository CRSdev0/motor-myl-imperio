"""Avisos seguros cuando una resolución aplica criterios provisionales."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardInst, CardType, GameError, Zone  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, EFECTOS, aplicar_programa, buscar_castillo, descartar,
    poner_en_juego, poner_en_castillo, robar,
)
from myl.engine.costes import (  # noqa: E402
    Coste, CosteNoPagable, pagar_accion, puede_pagar_accion,
)
from tests.test_poner_en_juego_disparadores import (  # noqa: E402
    aplicar_entrada, declarar, definicion, definicion_sin_programa,
    etb, nueva as nuevo_juego, observa, ordenar, poner, token_para,
)
from tests.test_poner_en_juego_etapa5 import (  # noqa: E402
    agregar_etb, crear as crear_etapa5, nueva as nuevo_juego_etapa5,
    prohibir_portar,
)
from tests.test_cartas_ajenas_buscar_descartar import (  # noqa: E402
    nueva as nuevo_juego_ajenas, definicion as definicion_por_numero,
    poner as poner_ajena,
)


TIPO_AVISO = "criterio_provisional_aplicado"
VERSION = "2026-10-04"
VERSION_MAESTRO = "2026-10-05"


def avisos(game):
    return game.state.log.of_type(TIPO_AVISO)


def assert_aviso(test, event, criterio, escenario, destinatarios,
                 version=VERSION):
    test.assertEqual(event.tipo, TIPO_AVISO)
    test.assertEqual(event.datos.get("criterio"), criterio)
    test.assertEqual(event.datos.get("version_documental"), version)
    test.assertEqual(event.datos.get("escenario"), escenario)
    test.assertEqual(
        event.datos.get("mensaje"),
        f"Criterio provisional aplicado — {criterio}",
    )
    test.assertIsNone(event.jugador)
    test.assertEqual(event.destinatarios_privados, tuple(destinatarios))
    test.assertFalse(event.datos.get("publica"))
    test.assertEqual(event.datos.get("destinatarios"), list(destinatarios))
    for campo_privado in ("carta", "uid", "nombre", "clave", "fuente",
                          "habilidad", "controlador", "objetivo"):
        test.assertNotIn(campo_privado, event.datos)


def assert_audiencia_aviso(test, game, autorizados, cantidad=1):
    autorizados = set(autorizados)
    test.assertFalse([
        evento for evento in game.eventos_publicos()
        if evento["tipo"] == TIPO_AVISO
    ])
    for jugador in range(len(game.state.jugadores)):
        visibles = [
            evento for evento in game.eventos_para(jugador)
            if evento["tipo"] == TIPO_AVISO
        ]
        test.assertEqual(len(visibles), cantidad if jugador in autorizados else 0)


def programa_opcion(clave: str, n: int = 1):
    return {
        "op": "elegir_entre", "clave": clave,
        "opciones": [
            {"clave": "aceptar", "pasos": [
                {"v": "generar_oro", "params": {"n": n}},
            ]},
            {"clave": "omitir", "pasos": []},
        ],
    }


class AvisosCriteriosProvisionales(unittest.TestCase):
    def test_trono_d7_2_consultas_no_emiten_avisos(self):
        """D14 fija un default, pero su lectura no es un punto de emisión.

        La Fuerza y la inmunidad se consultan de forma pura. Un aviso desde esas
        consultas filtraría su repetición y etiquetaría cálculos como decisiones.
        La protección de Trono aún tampoco está conectada a una ruta efectiva de
        bloqueo, por lo que aquí solo se comprueba el comportamiento consultivo.
        """
        from myl.engine import continuas

        game = nuevo_juego(99150)
        trono = next(
            d for d in game.db.all()
            if str(d.numero).lstrip("0") == "26"
        )
        poner(game, trono, 0, Zone.RESERVA_ORO)
        aliado = next(
            d for d in game.db.all()
            if d.tipo is CardType.ALIADO and d.raza_slug and d.fuerza is not None
        )
        cartas = [
            poner(game, aliado, 0, Zone.LINEA_DEFENSA)
            for _ in range(4)
        ]

        def snapshot():
            zonas = tuple(
                (jugador, zona, tuple(c.uid for c in game.state.jugadores[jugador].zona(zona)))
                for jugador in range(len(game.state.jugadores))
                for zona in Zone
            )
            copias = tuple(
                (c.uid, getattr(c, "identidad_copia", None))
                for jugador in game.state.jugadores
                for zona in Zone
                for c in jugador.zona(zona)
            )
            return zonas, copias, tuple(game.state.log.events), game.rng.getstate()

        before_force = snapshot()
        fuerza = game.fuerza_efectiva(cartas[0])
        self.assertEqual(fuerza, game.db.get(aliado.id).fuerza + 1)
        self.assertEqual(snapshot(), before_force)
        before_immunity = snapshot()
        self.assertFalse(continuas.es_inmune_fuera_del_juego(game, cartas[0]))
        self.assertEqual(snapshot(), before_immunity)
        game.state.mover(cartas[0], Zone.LINEA_ATAQUE,
                         razon="fixture_d7_2_consulta")
        before_attack_query = snapshot()
        self.assertTrue(continuas.es_inmune_fuera_del_juego(game, cartas[0]))
        self.assertEqual(snapshot(), before_attack_query)
        game.state.mover(cartas[0], Zone.LINEA_DEFENSA,
                         razon="fixture_d7_2_consulta_fin")
        before_defense_query = snapshot()
        self.assertFalse(continuas.es_inmune_fuera_del_juego(game, cartas[0]))
        self.assertEqual(snapshot(), before_defense_query)

        self.assertEqual(avisos(game), [])
        assert_audiencia_aviso(self, game, ())

    def test_cp001_opcional_avisado_al_confirmar_no_al_preparar_y_sin_repetir(self):
        game = nuevo_juego(99101)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declaracion = observa(
            programa_opcion("modo_cp001", n=3),
            clave="opcional_cp001", tipos="Aliado",
        )
        declaracion["opcional"] = True
        declarar(game, fuente, [declaracion])

        aplicar_entrada(game, [entrante])
        pendiente = game.elecciones[0]
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_cartas((pendiente.candidatos[0],)))

        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-001", "CP-03", (0,))
        assert_audiencia_aviso(self, game, (0,))
        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        game.aplicar(Action.elegir_opcion("aceptar"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(len(avisos(game)), 1)

    def test_cp001_aviso_privado_para_p1_como_jugador_activo(self):
        game = nuevo_juego_etapa5()
        game.state.turno_de = game.state.activo = 1
        game.state.inactivo = 0
        fuente = crear_etapa5(game, CardType.TOTEM, 1, Zone.LINEA_APOYO)
        entrante = crear_etapa5(game, CardType.ALIADO, 1, Zone.MANO)
        declaracion = observa(
            programa_opcion("modo_cp001_p1", n=3),
            clave="opcional_cp001_p1", tipos="Aliado",
        )
        declaracion["opcional"] = True
        declarar(game, fuente, [declaracion])

        aplicar_entrada(game, [entrante], jugador=1)
        self.assertFalse(avisos(game))
        pendiente = game.elecciones[0]
        game.aplicar(Action.elegir_cartas((pendiente.candidatos[0],)))

        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-001", "CP-03", (1,))
        assert_audiencia_aviso(self, game, (1,))
        auditoria = avisos(game)[0].auditoria_interna
        self.assertEqual(auditoria.get("partida_id"), game.partida_id)
        self.assertTrue(auditoria.get("referencia_resolucion"))
        game.aplicar(Action.elegir_opcion("aceptar"))
        self.assertEqual(game.state.jugadores[1].oro_virtual, 3)
        self.assertEqual(len(avisos(game)), 1)

    def test_cp001_bloque_mixto_avisa_solo_tras_declaracion_valida(self):
        game = nuevo_juego(99102)
        obligatoria = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        opcional = poner(game, definicion(
            CardType.TOTEM, excluir=(obligatoria.def_id,)), 0,
            Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declarar(game, obligatoria, [observa(
            {"v": "generar_oro", "params": {"n": 1}},
            clave="obligatoria_cp001", tipos="Aliado",
        )])
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="opcional_mixta_cp001", tipos="Aliado",
        )
        declaracion["opcional"] = True
        declarar(game, opcional, [declaracion])

        aplicar_entrada(game, [entrante])
        pendiente = game.elecciones[0]
        requerida = token_para(pendiente, "obligatoria_cp001")
        alternativa = token_para(pendiente, "opcional_mixta_cp001")
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_cartas((requerida, alternativa)))

        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-001", "CP-05", (0,))
        assert_audiencia_aviso(self, game, (0,))
        orden = game.elecciones[0]
        for uid in tuple(orden.candidatos):
            game.aplicar(Action.elegir_orden(uid))
        self.assertEqual(len(avisos(game)), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)

    def test_cp001_codigos_de_omision_y_subconjunto_opcional(self):
        # Una opcional única omitida usa el escenario CP-04.
        game = nuevo_juego(99106)
        observadora = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        opcional = observa({"v": "generar_oro", "params": {"n": 7}},
                           clave="opcional_omitida_aviso", tipos="Aliado")
        opcional["opcional"] = True
        declarar(game, observadora, [opcional])
        aplicar_entrada(game, [entrante])
        game.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-001", "CP-04", (0,))
        assert_audiencia_aviso(self, game, (0,))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

        # En un bloque mixto, omitir todas las opcionales conserva la tarea
        # obligatoria y corresponde a CP-06.
        game = nuevo_juego(99107)
        obligatoria = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        opcional = poner(game, definicion(
            CardType.TOTEM, excluir=(obligatoria.def_id,)), 0,
            Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declarar(game, obligatoria, [observa(
            {"v": "generar_oro", "params": {"n": 1}},
            clave="obligatoria_cp06", tipos="Aliado",
        )])
        opcion = observa({"v": "generar_oro", "params": {"n": 7}},
                         clave="opcional_cp06", tipos="Aliado")
        opcion["opcional"] = True
        declarar(game, opcional, [opcion])
        aplicar_entrada(game, [entrante])
        pendiente = game.elecciones[0]
        token_obligatoria = token_para(pendiente, "obligatoria_cp06")
        game.aplicar(Action.elegir_cartas((token_obligatoria,)))
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_cartas((token_obligatoria,)))
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-001", "CP-06", (0,))
        assert_audiencia_aviso(self, game, (0,))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

        # Dos opcionales sin obligatorias usan el código estable del registro.
        game = nuevo_juego(99108)
        fuentes = [
            poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO),
            poner(game, definicion(
                CardType.TOTEM, excluir=(
                    next(c.def_id for c in game.state.jugadores[0].linea_apoyo),
                ),
            ), 0, Zone.LINEA_APOYO),
        ]
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        for indice, fuente in enumerate(fuentes):
            opcion = observa({"v": "generar_oro", "params": {"n": 2}},
                             clave=f"opcional_multiple_{indice}",
                             tipos="Aliado")
            opcion["opcional"] = True
            declarar(game, fuente, [opcion])
        aplicar_entrada(game, [entrante])
        pendiente = game.elecciones[0]
        token = pendiente.candidatos[0]
        game.aplicar(Action.elegir_cartas((token,)))
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_cartas((token,)))
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-001",
                     "CP001-DECLARACION-OPCIONALES", (0,))
        assert_audiencia_aviso(self, game, (0,))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)

    def test_cp001_tarea_que_pierde_legalidad_antes_de_a_se_descarta_y_avisa(self):
        game = nuevo_juego(99103)
        recurso = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        fuentes = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.CEMENTERIO),
            poner(game, definicion_sin_programa(game, CardType.TOTEM),
                  0, Zone.CEMENTERIO),
        ]
        claves = ("coste_primero_aviso", "coste_segundo_aviso")
        for fuente, clave, oro in zip(fuentes, claves, (2, 5)):
            declaracion = etb(
                fuente, {"op": "pagar_coste_disparador"},
                {"v": "generar_oro", "params": {"n": oro}}, clave=clave,
            )
            declaracion["coste"] = {
                "tipo": "accion", "accion": "descartar", "n": 1,
            }
            declaracion["una_vez_por_turno"] = True
            declarar(game, fuente, [declaracion])

        rng = game.rng.getstate()
        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "n": 2, "desde": "cementerio",
            "seleccion": tuple(f.uid for f in fuentes),
        }}], 0)
        orden = game.elecciones[0]
        primero = token_para(orden, claves[0])
        segundo = token_para(orden, claves[1])
        game.aplicar(Action.elegir_orden(primero))
        game.aplicar(Action.elegir_orden(segundo))

        avisos_cp001 = [e for e in avisos(game)
                        if e.datos.get("criterio") == "CP-001"]
        encontrados = [e.datos.get("escenario") for e in avisos_cp001]
        self.assertCountEqual(encontrados, ["CP-22", "CP001-PRE-A"])
        for event in avisos_cp001:
            assert_aviso(
                self, event, "CP-001", event.datos["escenario"], (0,),
            )
        avisos_cp020 = [e for e in avisos(game)
                        if e.datos.get("criterio") == "CP-020"]
        self.assertEqual(len(avisos_cp020), 1)
        assert_aviso(self, avisos_cp020[0], "CP-020",
                     "PONER-JUEGO-LOTE-ANTES-DE-ETB", (0,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,), cantidad=3)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertIn(claves[0], fuentes[0].habilidades_usadas)
        self.assertNotIn(claves[1], fuentes[1].habilidades_usadas)
        self.assertEqual(game.rng.getstate(), rng)

    def test_cp001_condicion_ordinaria_que_cambia_no_se_etiqueta_como_criterio(self):
        """El aviso PRE-A corresponde a pérdida de coste, no a toda revalidación."""
        game = nuevo_juego(99109)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        mover_clave = "_test_aviso_mover_aliado_condicion"
        previo = EFECTOS.get(mover_clave)

        def mover_aliado(g, _jugador, *, objetivo_uid, **_kwargs):
            objetivo = g._buscar_instancia(objetivo_uid)
            g.state.mover(
                objetivo, Zone.CEMENTERIO,
                razon="fixture_condicion_cambia_antes_de_A",
            )
            return {"movidas": [objetivo_uid]}

        EFECTOS[mover_clave] = mover_aliado
        try:
            primera = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
            segunda = poner(game, definicion(
                CardType.TOTEM, excluir=(primera.def_id,)), 0,
                Zone.LINEA_APOYO)
            declarar(game, primera, [observa(
                {"v": mover_clave, "params": {"objetivo_uid": entrante.uid}},
                clave="quita_condicion", tipos="Aliado",
            )])
            dependiente = observa(
                {"v": "generar_oro", "params": {"n": 9}},
                clave="pierde_condicion", tipos="Aliado",
            )
            dependiente["condiciones"] = [{
                "tipo": "controlas_al_menos", "de": "aliado", "n": 1,
            }]
            declarar(game, segunda, [dependiente])

            poner_en_juego(
                game, 0, n=1, desde="mano", seleccion=(entrante.uid,),
            )
            orden = game.elecciones[0]
            game.aplicar(Action.elegir_orden(
                token_para(orden, "quita_condicion"),
            ))
            game.aplicar(Action.elegir_orden(
                token_para(game.elecciones[0], "pierde_condicion"),
            ))

            self.assertIs(entrante.zona, Zone.CEMENTERIO)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
            self.assertFalse(avisos(game))
        finally:
            if previo is None:
                EFECTOS.pop(mover_clave, None)
            else:
                EFECTOS[mover_clave] = previo

    def test_cp001_uso_capturado_se_avisa_aunque_la_fuente_salga_y_suspenda(self):
        game = nuevo_juego(99104)
        clave_mover = "_test_aviso_cp001_mover_fuente"
        previo = EFECTOS.get(clave_mover)

        def mover_fuente(g, _j, *, objetivo_uid, **_kwargs):
            inst = g._buscar_instancia(objetivo_uid)
            g.state.mover(inst, Zone.CEMENTERIO,
                          razon="fixture_cp001_fuente_sale")
            return {"movidas": [objetivo_uid]}

        EFECTOS[clave_mover] = mover_fuente
        try:
            mover = poner(game, definicion(CardType.TOTEM), 0,
                          Zone.LINEA_APOYO)
            observadora = poner(game, definicion(
                CardType.TOTEM, excluir=(mover.def_id,)), 0,
                Zone.LINEA_APOYO)
            entrante = poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO)
            identidad = game.state.identidad_copia(observadora)
            declarar(game, mover, [observa({"v": clave_mover, "params": {
                "objetivo_uid": observadora.uid,
            }}, clave="mueve_antes_del_aviso", tipos="Aliado")])
            tarea = observa(programa_opcion("despues_de_salida", n=4),
                            clave="capturada_tras_salida", tipos="Aliado")
            tarea["una_vez_por_turno"] = True
            declarar(game, observadora, [tarea])

            aplicar_entrada(game, [entrante])
            orden = game.elecciones[0]
            mover_token = token_para(orden, "mueve_antes_del_aviso")
            capturada_token = token_para(orden, "capturada_tras_salida")
            game.aplicar(Action.elegir_orden(mover_token))
            game.aplicar(Action.elegir_orden(capturada_token))

            self.assertIs(observadora.zona, Zone.CEMENTERIO)
            self.assertTrue(game._disparador_ya_usado_en_copia(
                identidad, "capturada_tras_salida",
            ))
            self.assertEqual(len(avisos(game)), 1)
            assert_aviso(self, avisos(game)[0], "CP-001", "CP-22", (0,))
            assert_audiencia_aviso(self, game, (0,))
            self.assertEqual(game.elecciones[0].tipo.value, "opcion")
            game.aplicar(Action.elegir_opcion("aceptar"))
            self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
            self.assertEqual(len(avisos(game)), 1)
        finally:
            if previo is None:
                EFECTOS.pop(clave_mover, None)
            else:
                EFECTOS[clave_mover] = previo

    def test_cp002_competencia_avisa_tras_validar_y_no_repite_al_reanudar_etb(self):
        game = nuevo_juego_etapa5()
        portador = crear_etapa5(game, CardType.ALIADO, 0,
                                Zone.LINEA_DEFENSA)
        w1 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        w2 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        agregar_etb(game, w1, [programa_opcion("arma_ganadora", n=6)])

        resultado = aplicar_programa(game, [{"v": "poner_en_juego",
            "n": 2, "desde": "mano", "seleccion": (w1.uid, w2.uid),
            "portador": portador.uid,
        }], 0)
        self.assertEqual(resultado["pendientes"][0].parametro,
                         "arma_portador")
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_cartas((w1.uid,)))

        self.assertEqual(w1.zona, Zone.LINEA_APOYO)
        self.assertEqual(w2.zona, Zone.CEMENTERIO)
        self.assertEqual(portador.armas, [w1.uid])
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-002", "P5-32", (0,))
        assert_audiencia_aviso(self, game, (0,))
        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        game.aplicar(Action.elegir_opcion("aceptar"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 6)
        self.assertEqual(len(avisos(game)), 1)

    def test_cp002_aviso_privado_para_p1_que_resuelve_la_competencia(self):
        game = nuevo_juego_etapa5()
        game.state.turno_de = game.state.activo = 1
        game.state.inactivo = 0
        portador = crear_etapa5(game, CardType.ALIADO, 1,
                                Zone.LINEA_DEFENSA)
        w1 = crear_etapa5(game, CardType.ARMA, 1, Zone.MANO)
        w2 = crear_etapa5(game, CardType.ARMA, 1, Zone.MANO)

        resultado = aplicar_programa(game, [{"v": "poner_en_juego",
            "n": 2, "desde": "mano", "seleccion": (w2.uid, w1.uid),
            "portador": portador.uid,
        }], 1)
        self.assertEqual(resultado["pendientes"][0].parametro,
                         "arma_portador")
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_cartas((w2.uid,)))

        self.assertIs(w2.zona, Zone.LINEA_APOYO)
        self.assertIs(w1.zona, Zone.CEMENTERIO)
        self.assertEqual(portador.armas, [w2.uid])
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-002", "P5-32", (1,))
        assert_audiencia_aviso(self, game, (1,))
        auditoria = avisos(game)[0].auditoria_interna
        self.assertEqual(auditoria.get("partida_id"), game.partida_id)
        self.assertTrue(auditoria.get("referencia_resolucion"))

    def test_cp002_plan_obsoleto_no_avisa_como_criterio_aplicado(self):
        game = nuevo_juego_etapa5()
        portador = crear_etapa5(game, CardType.ALIADO, 0,
                                Zone.LINEA_DEFENSA)
        w1 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        w2 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        rng = game.rng.getstate()
        aplicar_programa(game, [{"v": "poner_en_juego", "n": 2,
            "desde": "mano", "seleccion": (w1.uid, w2.uid),
            "portador": portador.uid,
        }], 0)
        identidad = game.state.identidad_copia(w2)
        game.state.mover(w2, Zone.CEMENTERIO, razon="fixture_obsoleto")
        game.state.mover(w2, Zone.MANO, razon="fixture_reentrada")
        self.assertNotEqual(w2.identidad_copia, identidad)

        with self.assertRaises((GameError, ErrorDeEfecto)):
            game.aplicar(Action.elegir_cartas((w1.uid,)))

        self.assertFalse(avisos(game))
        self.assertEqual(w1.zona, Zone.MANO)
        self.assertEqual(w2.zona, Zone.MANO)
        self.assertEqual(portador.armas, [])
        self.assertEqual(game.rng.getstate(), rng)

    def test_cp003_lote_manifiesta_decision_sin_revelar_identidades(self):
        game = nuevo_juego_etapa5()
        jugador = 1
        aliado = crear_etapa5(game, CardType.ALIADO, jugador, Zone.MANO)
        arma = crear_etapa5(game, CardType.ARMA, jugador, Zone.MANO)
        rng = game.rng.getstate()
        nombre_arma = game.state.nombre_de(arma)

        aplicar_programa(game, [{"v": "poner_en_juego",
            "n": 2, "desde": "mano",
            "seleccion": (aliado.uid, arma.uid),
            "portador": aliado.uid,
        }, {"v": "generar_oro", "n": 5}], jugador)

        self.assertEqual(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(arma.zona, Zone.MANO)
        self.assertEqual((aliado.owner, aliado.controller), (jugador, jugador))
        self.assertEqual(arma.owner, jugador)
        self.assertIsNone(arma.controller)
        self.assertEqual(game.state.jugadores[jugador].oro_virtual, 5)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertFalse(game.elecciones)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-003", "P5-33", (jugador,))
        self.assertFalse([e for e in game.eventos_publicos()
                          if e["tipo"] == TIPO_AVISO])
        self.assertFalse([e for e in game.eventos_para(1 - jugador)
                          if e["tipo"] == TIPO_AVISO])
        eventos_tenedor = [e for e in game.eventos_para(jugador)
                           if e["tipo"] == TIPO_AVISO]
        self.assertEqual(len(eventos_tenedor), 1)
        self.assertNotIn(str(arma.uid), repr(eventos_tenedor))
        self.assertNotIn(nombre_arma, repr(eventos_tenedor))

    def test_cp003_aviso_privado_en_lote_p_w_no_delata_la_mano(self):
        """El código P5-33 también identifica un hecho privado aunque no nombre W."""
        for jugador in (0, 1):
            for portador_explicito in (False, True):
                for orden in (("aliado", "arma"), ("arma", "aliado")):
                    with self.subTest(jugador=jugador,
                                      portador_explicito=portador_explicito,
                                      orden=orden):
                        game = nuevo_juego_etapa5()
                        aliado = crear_etapa5(
                            game, CardType.ALIADO, jugador, Zone.MANO,
                        )
                        arma = crear_etapa5(
                            game, CardType.ARMA, jugador, Zone.MANO,
                        )
                        seleccion = tuple(
                            aliado.uid if nombre == "aliado" else arma.uid
                            for nombre in orden
                        )
                        parametros = {
                            "n": 2,
                            "desde": "mano",
                            "seleccion": seleccion,
                        }
                        if portador_explicito:
                            parametros["portador"] = aliado.uid

                        aplicar_programa(game, [{
                            "v": "poner_en_juego",
                            **parametros,
                        }], jugador)

                        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
                        self.assertIs(arma.zona, Zone.MANO)
                        internos = avisos(game)
                        self.assertEqual(len(internos), 1)
                        self.assertEqual(internos[0].datos.get("criterio"),
                                         "CP-003")
                        self.assertEqual(internos[0].datos.get("escenario"),
                                         "P5-33")
                        assert_aviso(self, internos[0], "CP-003", "P5-33",
                                     (jugador,))

                        # Una notificación pública con solo el código P5-33 ya
                        # permitiría inferir que un Arma no salió de una Mano.
                        publicos = [
                            e for e in game.eventos_publicos()
                            if e["tipo"] == TIPO_AVISO
                        ]
                        vista_rival = [
                            e for e in game.eventos_para(1 - jugador)
                            if e["tipo"] == TIPO_AVISO
                        ]
                        vista_tenedor = [
                            e for e in game.eventos_para(jugador)
                            if e["tipo"] == TIPO_AVISO
                        ]
                        self.assertFalse(publicos)
                        self.assertFalse(vista_rival)
                        self.assertEqual(len(vista_tenedor), 1)

    def test_cp003_lote_que_afecta_ambas_manos_separa_las_audiencias(self):
        """Un aviso privado no puede compartir la audiencia de dos Manos."""
        for actor in (0, 1):
            for orden in (("p", "w0", "w1"), ("w1", "p", "w0")):
                with self.subTest(actor=actor, orden=orden):
                    game = nuevo_juego_etapa5()
                    aliado = crear_etapa5(
                        game, CardType.ALIADO, actor, Zone.MANO,
                        tenedor=actor,
                    )
                    armas = {
                        "w0": crear_etapa5(
                            game, CardType.ARMA, 0, Zone.MANO, tenedor=0,
                        ),
                        "w1": crear_etapa5(
                            game, CardType.ARMA, 1, Zone.MANO, tenedor=1,
                        ),
                    }
                    objetivos = {"p": aliado, **armas}

                    poner_en_juego(
                        game, actor, n=3, desde=Zone.MANO,
                        alcance="ambos",
                        seleccion=tuple(objetivos[k].uid for k in orden),
                    )

                    self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
                    self.assertIs(armas["w0"].zona, Zone.MANO)
                    self.assertIs(armas["w1"].zona, Zone.MANO)
                    eventos_cp = avisos(game)
                    # Un aviso por tenedor/contexto, nunca un mismo evento
                    # cuya audiencia compartida revele la otra Mano.
                    self.assertEqual(len(eventos_cp), 2)
                    self.assertEqual(
                        [e.destinatarios_privados for e in eventos_cp],
                        [(0,), (1,)],
                    )
                    for evento, tenedor in zip(eventos_cp, (0, 1)):
                        assert_aviso(
                            self, evento, "CP-003", "P5-33", (tenedor,),
                        )

                    for tenedor in (0, 1):
                        vista_local = game.eventos_para(tenedor)
                        self.assertEqual(
                            [e["tick"] for e in vista_local],
                            list(range(1, len(vista_local) + 1)),
                        )
                        locales = [
                            e for e in vista_local
                            if e["tipo"] == TIPO_AVISO
                        ]
                        self.assertEqual(len(locales), 1)
                        self.assertEqual(locales[0]["destinatarios"], [tenedor])
                    self.assertFalse([
                        e for e in game.eventos_publicos()
                        if e["tipo"] == TIPO_AVISO
                    ])
                    self.assertNotIn("CP-003", repr(game.eventos_publicos()))
                    vista_publica = game.eventos_publicos()
                    self.assertEqual(
                        [e["tick"] for e in vista_publica],
                        list(range(1, len(vista_publica) + 1)),
                    )

    def test_cp003_multiples_armas_de_una_mano_no_cuentan_ni_duplican(self):
        game = nuevo_juego_etapa5()
        aliado = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        armas = [
            crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
            for _ in range(3)
        ]
        poner_en_juego(
            game, 0, n=4, desde=Zone.MANO, alcance="propio",
            seleccion=(aliado.uid, *(arma.uid for arma in armas)),
        )

        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(all(arma.zona is Zone.MANO for arma in armas))
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-003", "P5-33", (0,))
        assert_audiencia_aviso(self, game, (0,))
        self.assertNotIn("cantidad", avisos(game)[0].datos)
        self.assertNotIn("cartas", avisos(game)[0].datos)

    def test_cp003_contexto_local_no_cambia_al_agregar_la_mano_rival(self):
        def ejecutar(dos_manos):
            game = nuevo_juego_etapa5()
            aliado = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
            arma_local = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
            uids = [aliado.uid, arma_local.uid]
            if dos_manos:
                arma_rival = crear_etapa5(
                    game, CardType.ARMA, 1, Zone.MANO, tenedor=1,
                )
                uids.append(arma_rival.uid)
            poner_en_juego(
                game, 0, n=len(uids), desde=Zone.MANO,
                alcance="ambos" if dos_manos else "propio",
                seleccion=tuple(uids),
            )
            return game

        solo = ejecutar(False)
        cruzada = ejecutar(True)
        aviso_solo = [
            e for e in solo.eventos_para(0) if e["tipo"] == TIPO_AVISO
        ]
        aviso_cruzada = [
            e for e in cruzada.eventos_para(0) if e["tipo"] == TIPO_AVISO
        ]
        self.assertEqual(len(aviso_solo), 1)
        self.assertEqual(len(aviso_cruzada), 1)
        self.assertEqual(aviso_solo, aviso_cruzada)
        self.assertEqual(aviso_cruzada[0]["destinatarios"], [0])
        # El jugador 0 no puede inferir que se agregó una resolución privada
        # en la Mano rival: solo su aviso local existe en su proyección.
        avisos_rival = [
            e for e in cruzada.eventos_para(1) if e["tipo"] == TIPO_AVISO
        ]
        self.assertEqual(len(avisos_rival), 1)
        self.assertEqual(avisos_rival[0]["destinatarios"], [1])
        self.assertFalse([
            e for e in cruzada.eventos_publicos()
            if e["tipo"] == TIPO_AVISO
        ])

    def test_cp003_dos_manos_con_etb_suspendido_no_duplica_ni_mezcla_audiencias(self):
        game = nuevo_juego_etapa5()
        aliado = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        arma0 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        arma1 = crear_etapa5(game, CardType.ARMA, 1, Zone.MANO, tenedor=1)
        agregar_etb(game, aliado, [programa_opcion("aviso_dos_manos", 1)])

        aplicar_programa(game, [{
            "v": "poner_en_juego", "params": {
                "n": 3, "desde": "mano", "alcance": "ambos",
                "seleccion": (aliado.uid, arma0.uid, arma1.uid),
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(avisos(game)), 2)
        for event, tenedor in zip(avisos(game), (0, 1)):
            assert_aviso(self, event, "CP-003", "P5-33", (tenedor,))
        assert_audiencia_aviso(self, game, (0, 1))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)  # ECL-017 Q1: el exterior corre antes que el ETB
        game.aplicar(Action.elegir_opcion("aceptar"))
        self.assertEqual(len(avisos(game)), 2)
        assert_audiencia_aviso(self, game, (0, 1))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 6)

    def test_cp003_aplicaciones_anidadas_conservan_el_tenedor_de_cada_contexto(self):
        game = nuevo_juego_etapa5()
        p0 = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        w0 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        p1 = poner(
            game,
            definicion_sin_programa(
                game, CardType.ALIADO, excluir=(p0.def_id,),
            ),
            1, Zone.MANO, tenedor=1,
        )
        w1 = crear_etapa5(game, CardType.ARMA, 1, Zone.MANO, tenedor=1)
        # El Aliado exterior entra antes del ETB anidado y sería un Portador
        # válido para W1. Mantén aislado el escenario CP-003: ningún Portador
        # debe quedar disponible cuando la segunda aplicación se resuelva.
        prohibir_portar(game, p0)
        agregar_etb(game, p0, [{
            "v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano_rival",
                "seleccion": (p1.uid, w1.uid),
            },
        }])

        aplicar_programa(game, [{
            "v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": (p0.uid, w0.uid),
            },
        }, {"v": "generar_oro", "params": {"n": 3}}], 0)

        self.assertIs(p0.zona, Zone.LINEA_DEFENSA)
        self.assertIs(w0.zona, Zone.MANO)
        self.assertIs(p1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(p1.controller, 0)
        self.assertIs(w1.zona, Zone.MANO)
        self.assertEqual(len(avisos(game)), 2)
        self.assertEqual(
            [e.destinatarios_privados for e in avisos(game)], [(0,), (1,)],
        )
        assert_audiencia_aviso(self, game, (0, 1))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)

    def test_cp003_aplicaciones_independientes_y_revelacion_no_amplian_audiencia(self):
        game = nuevo_juego_etapa5()
        cartas = {}
        for tenedor in (0, 1):
            cartas[tenedor] = (
                crear_etapa5(game, CardType.ALIADO, tenedor, Zone.MANO,
                             tenedor=tenedor),
                crear_etapa5(game, CardType.ARMA, tenedor, Zone.MANO,
                             tenedor=tenedor),
            )

        for tenedor in (0, 1):
            aliado, arma = cartas[tenedor]
            poner_en_juego(
                game, tenedor, n=2, desde=Zone.MANO,
                seleccion=(aliado.uid, arma.uid),
            )

        self.assertEqual(len(avisos(game)), 2)
        self.assertEqual(
            [e.destinatarios_privados for e in avisos(game)], [(0,), (1,)],
        )
        assert_audiencia_aviso(self, game, (0, 1))
        for _, arma in cartas.values():
            game.state.mover(
                arma, Zone.CEMENTERIO, razon="revelacion_posterior_cp003",
            )
        game.state.log.add("control_tick_despues_revelacion_cp003")
        assert_audiencia_aviso(self, game, (0, 1))
        for jugador in (0, 1):
            vista = game.eventos_para(jugador)
            self.assertEqual([e["tick"] for e in vista],
                             list(range(1, len(vista) + 1)))
            propios = [e for e in vista if e["tipo"] == TIPO_AVISO]
            self.assertEqual(len(propios), 1)
            self.assertEqual(propios[0]["destinatarios"], [jugador])

    def test_cp003_audiencia_sigue_al_tenedor_fisico_no_a_owner_ni_actor(self):
        game = nuevo_juego_etapa5()
        tenedor = 0
        actor_destinatario = 1
        aliado = crear_etapa5(
            game, CardType.ALIADO, 0, Zone.MANO, tenedor=tenedor,
        )
        # Owner es el actor/destinatario, pero la carta está físicamente en
        # la Mano rival. La audiencia del aviso debe seguir al tenedor.
        arma = crear_etapa5(
            game, CardType.ARMA, actor_destinatario, Zone.MANO,
            tenedor=tenedor,
        )

        aplicar_programa(game, [{
            "v": "poner_en_juego",
            "n": 2,
            "desde": "mano_rival",
            "seleccion": (aliado.uid, arma.uid),
            "portador": aliado.uid,
        }], actor_destinatario)

        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual((aliado.owner, aliado.controller),
                         (0, actor_destinatario))
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(arma.owner, actor_destinatario)
        self.assertIsNone(arma.controller)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-003", "P5-33", (tenedor,))
        assert_audiencia_aviso(self, game, (tenedor,))

    def test_aviso_privado_no_se_publica_tras_revelacion_y_no_deja_huecos_tick(self):
        game = nuevo_juego_etapa5()
        aliado = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        arma = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        aplicar_programa(game, [{
            "v": "poner_en_juego", "n": 2, "desde": "mano",
            "seleccion": (aliado.uid, arma.uid), "portador": aliado.uid,
        }], 0)
        self.assertEqual(len(avisos(game)), 1)
        game.state.mover(arma, Zone.CEMENTERIO,
                         razon="fixture_revelacion_posterior_aviso")
        game.state.log.add("control_publico_despues_aviso")

        assert_audiencia_aviso(self, game, (0,))
        publicos = game.eventos_publicos()
        self.assertTrue(publicos)
        self.assertEqual([e["tick"] for e in publicos],
                         list(range(1, len(publicos) + 1)))
        self.assertFalse([e for e in publicos if e["tipo"] == TIPO_AVISO])
        self.assertIn("control_publico_despues_aviso",
                      [e["tipo"] for e in publicos])

    def test_helper_exige_audiencia_y_no_ofrece_aviso_publico_generico(self):
        game = nuevo_juego_etapa5()
        eventos_antes = tuple(game.state.log.events)
        with self.assertRaises(TypeError):
            game.state.log.registrar_criterio_provisional_aplicado(
                "CP-003", VERSION, "P5-33",
            )
        with self.assertRaises(ValueError):
            game.state.log.registrar_criterio_provisional_aplicado(
                "CP-003", VERSION, "P5-33", destinatarios=(),
            )
        self.assertEqual(tuple(game.state.log.events), eventos_antes)

    def test_cp003_eventos_independientes_y_arma_sola_sin_aviso(self):
        game = nuevo_juego_etapa5()
        p1 = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        w1 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)
        p2 = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        w2 = crear_etapa5(game, CardType.ARMA, 0, Zone.MANO)

        poner_en_juego(game, 0, carta=w1, desde="mano")
        self.assertFalse(avisos(game))
        poner_en_juego(game, 0, n=2, desde="mano",
                       seleccion=(p1.uid, w1.uid), portador=p1.uid)
        self.assertEqual(len(avisos(game)), 1)
        game.state.mover(p1, Zone.CEMENTERIO,
                         razon="fixture_siguiente_aplicacion")
        poner_en_juego(game, 0, n=2, desde="mano",
                       seleccion=(p2.uid, w2.uid), portador=p2.uid)
        self.assertEqual(len(avisos(game)), 2)
        self.assertEqual([e.datos["escenario"] for e in avisos(game)],
                         ["P5-33", "P5-33"])
        for event in avisos(game):
            assert_aviso(self, event, "CP-003", "P5-33", (0,))
        assert_audiencia_aviso(self, game, (0,), cantidad=2)

    def test_aplicaciones_anidadas_mantienen_dos_avisos_cp003_y_no_repiten(self):
        game = nuevo_juego_etapa5()
        p1 = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        w1 = poner(game, definicion_sin_programa(
            game, CardType.ARMA), 0, Zone.MANO)
        p2 = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(p1.def_id,)), 0, Zone.MANO)
        w2 = poner(game, definicion_sin_programa(
            game, CardType.ARMA), 0, Zone.MANO)
        prohibir_portar(game, p1)
        agregar_etb(game, p1, [{"v": "poner_en_juego", "params": {
            "n": 2, "desde": "mano", "seleccion": (p2.uid, w2.uid),
            "portador": p2.uid,
        }}])
        agregar_etb(game, p2, [programa_opcion("eleccion_anidada_cp003", 1)])

        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": (p1.uid, w1.uid),
                "portador": p1.uid,
            }},
            {"v": "generar_oro", "params": {"n": 9}},
        ], 0)

        self.assertEqual(p1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(w1.zona, Zone.MANO)
        self.assertEqual(p2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(w2.zona, Zone.MANO)
        self.assertEqual(len(avisos(game)), 2)
        self.assertEqual([e.datos["criterio"] for e in avisos(game)],
                         ["CP-003", "CP-003"])
        for event in avisos(game):
            assert_aviso(self, event, "CP-003", "P5-33", (0,))
        assert_audiencia_aviso(self, game, (0,), cantidad=2)
        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        game.aplicar(Action.elegir_opcion("aceptar"))
        self.assertEqual(len(avisos(game)), 2)
        assert_audiencia_aviso(self, game, (0,), cantidad=2)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 10)

    def test_consultas_preparacion_y_rutas_ordinarias_no_emiten_avisos(self):
        game = nuevo_juego(99105)
        self.assertEqual(puede_pagar_accion(game, 0, Coste()), (True, ""))
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

        observadora = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        tarea = observa({"v": "generar_oro", "params": {"n": 1}},
                        clave="sin_criterio", tipos="Aliado")
        tarea["opcional"] = False
        declarar(game, observadora, [tarea])

        contexto = game._preparar_etb_lote((entrante,))
        game._preparar_declaracion_bloque(contexto, 0)
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)
        aplicar_entrada(game, [entrante])
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_eleccion_opcional_invalida_no_emite_aviso(self):
        game = nuevo_juego(99109)
        observadora = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        opcion = observa({"v": "generar_oro", "params": {"n": 4}},
                         clave="eleccion_invalida", tipos="Aliado")
        opcion["opcional"] = True
        declarar(game, observadora, [opcion])
        aplicar_entrada(game, [entrante])
        pendiente = game.elecciones[0]
        eventos_antes = tuple(game.state.log.events)
        rng_antes = game.rng.getstate()

        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((999999,)))

        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)
        self.assertIs(game.elecciones[0], pendiente)
        self.assertEqual(tuple(game.state.log.events), eventos_antes)
        self.assertEqual(game.rng.getstate(), rng_antes)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

    def test_evento_no_cambia_rng_pago_movimiento_ni_consulta_fallida(self):
        game = nuevo_juego_etapa5()
        aliado = crear_etapa5(game, CardType.ALIADO, 0, Zone.MANO)
        rng = game.rng.getstate()
        total_oro = game.state.jugadores[0].oro_virtual

        aplicar_programa(game, [{"v": "poner_en_juego",
            "carta": aliado.uid, "desde": "mano"},
            {"v": "generar_oro", "n": 2}], 0)

        self.assertEqual(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.state.jugadores[0].oro_virtual, total_oro + 2)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertEqual(len([e for e in game.state.log.events
                              if e.tipo == "mover"
                              and e.datos.get("carta") == aliado.uid]), 1)
        self.assertFalse(avisos(game))

    def test_cp005_buscar_castillo_ajeno_sin_destino_no_mueve_y_avisa_privado(self):
        game = nuevo_juego_ajenas(99110)
        buscada = poner_ajena(game, "053", 1, Zone.CASTILLO)
        poner_ajena(game, "056", 1, Zone.CASTILLO)

        resultado = buscar_castillo(
            game, 0, 1, castillo="rival", seleccion=(buscada.uid,),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertIs(buscada.zona, Zone.CASTILLO)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-005", "BUSCAR-AJENO-CASTILLO-MANO-IMPLICITA",
                     (0,), version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp005_eleccion_suspendida_avisa_al_buscardor_y_control_local(self):
        for jugador in (0, 1):
            with self.subTest(jugador=jugador):
                game = nuevo_juego_ajenas(99116 + jugador)
                rival = 1 - jugador
                buscada = poner_ajena(game, "053", rival, Zone.CASTILLO)
                poner_ajena(game, "056", rival, Zone.CASTILLO)
                resultado = aplicar_programa(game, [
                    {"v": "buscar", "params": {
                        "n": 1, "castillo": "rival",
                    }},
                    {"v": "generar_oro", "params": {"n": 2}},
                ], jugador)
                self.assertEqual(len(resultado["pendientes"]), 1)
                self.assertFalse(avisos(game))
                pendiente = game.elecciones[0]
                self.assertIn(buscada.uid, pendiente.candidatos)

                game.aplicar(Action.elegir_cartas((buscada.uid,)))

                self.assertEqual(game.state.jugadores[jugador].oro_virtual, 2)
                self.assertIs(buscada.zona, Zone.CASTILLO)
                self.assertEqual(len(avisos(game)), 1)
                assert_aviso(
                    self, avisos(game)[0], "CP-005",
                    "BUSCAR-AJENO-CASTILLO-MANO-IMPLICITA", (jugador,),
                    version=VERSION_MAESTRO,
                )
                assert_audiencia_aviso(self, game, (jugador,))

    def test_cp005_control_castillo_propio_y_rechazo_tecnico_no_avisan(self):
        game = nuevo_juego_ajenas(99118)
        carta = poner_ajena(game, "053", 0, Zone.CASTILLO)
        buscar_castillo(
            game, 0, 1, castillo="propio", seleccion=(carta.uid,),
        )
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

        game = nuevo_juego_ajenas(99119)
        poner_ajena(game, "053", 1, Zone.CASTILLO)
        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(
                game, 0, 1, castillo="rival", seleccion=(999999,),
            )
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_cp006_buscar_ajeno_con_permiso_mueve_y_avisa_solo_al_buscardor(self):
        game = nuevo_juego_ajenas(99111)
        buscada = poner_ajena(game, "053", 1, Zone.CASTILLO)
        poner_ajena(game, "056", 1, Zone.CASTILLO)

        resultado = buscar_castillo(
            game, 0, 1, castillo="rival", destino="mano",
            seleccion=(buscada.uid,), permitir_mano_ajena=True,
        )

        self.assertEqual(resultado["movidas"], [buscada.uid])
        self.assertIs(buscada.zona, Zone.MANO)
        self.assertIn(buscada, game.state.jugadores[0].mano)
        self.assertEqual(buscada.owner, 1)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-006", "BUSCAR-AJENO-CASTILLO-MANO-EXPLICITA",
                     (0,), version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp006_continuacion_mueve_y_ejecuta_el_exterior_una_vez(self):
        game = nuevo_juego_ajenas(99120)
        buscada = poner_ajena(game, "053", 1, Zone.CASTILLO)
        poner_ajena(game, "056", 1, Zone.CASTILLO)
        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "castillo": "rival", "destino": "mano",
                "permitir_mano_ajena": True,
            }},
            {"v": "generar_oro", "params": {"n": 3}},
        ], 0)
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertFalse(avisos(game))

        game.aplicar(Action.elegir_cartas((buscada.uid,)))

        self.assertIn(buscada, game.state.jugadores[0].mano)
        self.assertEqual((buscada.owner, buscada.controller), (1, None))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-006",
                     "BUSCAR-AJENO-CASTILLO-MANO-EXPLICITA", (0,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp007_descarte_ajeno_se_avisara_al_tenedor_fisico(self):
        game = nuevo_juego_ajenas(99112)
        carta = poner_ajena(game, "053", 1, Zone.MANO)
        game.state.jugadores[1].mano.remove(carta)
        game.state.jugadores[0].mano.append(carta)
        game.state.log.clear()

        movidas = descartar(game, 0, 1)

        self.assertEqual(movidas, [carta.uid])
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        self.assertIn(carta, game.state.jugadores[1].cementerio)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-007", "DESCARTE-AJENO-MANO-FISICA",
                     (0,), version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp007_descarte_propietario_local_no_usa_el_criterio(self):
        game = nuevo_juego_ajenas(99121)
        propia = poner_ajena(game, "053", 0, Zone.MANO)
        descartar(game, 0, 1)
        self.assertIs(propia.zona, Zone.CEMENTERIO)
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_cp007_rechazo_tecnico_no_usa_el_criterio(self):
        game = nuevo_juego_ajenas(99122)
        carta = poner_ajena(game, "053", 1, Zone.MANO)
        game.state.jugadores[1].mano.remove(carta)
        game.state.jugadores[0].mano.append(carta)
        copia_falsa = CardInst(
            uid=carta.uid, def_id=carta.def_id, owner=carta.owner,
            controller=carta.controller, zona=carta.zona,
            texto_flags=carta.texto_flags,
        )
        log_antes = tuple(game.state.log.events)
        rng_antes = game.rng.getstate()
        with self.assertRaises(GameError):
            game.descartar_varias(0, [copia_falsa])
        self.assertIs(carta.zona, Zone.MANO)
        self.assertEqual(tuple(game.state.log.events), log_antes)
        self.assertEqual(game.rng.getstate(), rng_antes)
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_cp008_robar_omite_el_talisman_causal_y_avisa_al_controlador(self):
        game = nuevo_juego(99113)
        talisman = poner(game, definicion_sin_programa(
            game, CardType.TALISMAN), 0, Zone.CASTILLO)
        robable = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.CASTILLO)
        talisman.jugandose = True

        resultado = aplicar_programa(
            game, [{"v": "robar", "params": {"n": 1}}], 0,
            fuente=talisman,
        )

        self.assertEqual(resultado["hechos"][0]["robar"], [robable.uid])
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertIs(robable.zona, Zone.MANO)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-008", "TALISMAN-ROBAR-CASTILLO-PROPIO",
                     (0,), version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp008_buscar_talisman_causal_avisa_solo_al_completar_eleccion(self):
        game = nuevo_juego(99114)
        talisman = poner(game, definicion_sin_programa(
            game, CardType.TALISMAN), 0, Zone.CASTILLO)
        candidatas = [
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.CASTILLO),
            poner(game, definicion_sin_programa(
                game, CardType.TOTEM), 0, Zone.CASTILLO),
        ]
        talisman.jugandose = True

        aplicar_programa(game, [
            {"v": "buscar", "params": {"n": 1, "castillo": "propio"}},
            {"v": "generar_oro", "params": {"n": 4}},
        ], 0, fuente=talisman)

        self.assertFalse(avisos(game))
        pendiente = game.elecciones[0]
        self.assertNotIn(talisman.uid, pendiente.candidatos)
        game.aplicar(Action.elegir_cartas((candidatas[0].uid,)))

        # CP-039 extendido a Buscar (decisión del usuario 2026-10-06): con el
        # Talismán protegido en el Castillo, el barajado es en huecos y deja
        # un aviso interno (solo auditoría) además del CP-008 del buscador.
        cp008 = [e for e in avisos(game) if e.datos["criterio"] == "CP-008"]
        cp039 = [e for e in avisos(game) if e.datos["criterio"] == "CP-039"]
        self.assertEqual(len(avisos(game)), 2)
        self.assertEqual(len(cp039), 1)
        self.assertEqual(cp039[0].datos["escenario"],
                         "BUSCAR-BARAJA-EN-HUECOS-CON-PROTEGIDA")
        assert_aviso(self, cp008[0], "CP-008", "TALISMAN-BUSCAR-CASTILLO-PROPIO",
                     (0,), version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,), cantidad=1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)

    def test_cp008_protegida_ajena_al_talisman_no_genera_aviso(self):
        game = nuevo_juego(99115)
        protegida = poner(game, definicion_sin_programa(
            game, CardType.TOTEM), 0, Zone.CASTILLO)
        robable = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.CASTILLO)
        protegida.jugandose = True

        robadas = robar(game, 0, 1)

        self.assertEqual(robadas, [robable.uid])
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_cp009_botar_y_desterrar_omiten_protegida_al_pagar(self):
        for accion in ("botar", "desterrar"):
            with self.subTest(accion=accion):
                game = nuevo_juego(99123)
                protegida = poner(game, definicion_sin_programa(
                    game, CardType.TALISMAN), 0, Zone.CASTILLO)
                usada = poner(game, definicion_sin_programa(
                    game, CardType.ALIADO), 0, Zone.CASTILLO)
                protegida.jugandose = True
                coste = Coste(accion=accion, n=1, zona=Zone.CASTILLO)
                estado_antes = game.rng.getstate()
                log_antes = tuple(game.state.log.events)
                castillo_antes = tuple(game.state.jugadores[0].castillo)

                self.assertEqual(puede_pagar_accion(game, 0, coste), (True, ""))
                self.assertFalse(avisos(game))
                self.assertEqual(game.rng.getstate(), estado_antes)
                self.assertEqual(tuple(game.state.log.events), log_antes)
                self.assertEqual(tuple(game.state.jugadores[0].castillo), castillo_antes)

                pagar_accion(game, 0, coste)

                destino = Zone.CEMENTERIO if accion == "botar" else Zone.DESTIERRO
                self.assertIs(usada.zona, destino)
                self.assertIs(protegida.zona, Zone.CASTILLO)
                self.assertEqual(len(avisos(game)), 1)
                assert_aviso(self, avisos(game)[0], "CP-009",
                             "COSTE-CASTILLO-OMITE-PROTEGIDA", (0,),
                             version=VERSION_MAESTRO)
                assert_audiencia_aviso(self, game, (0,))
                self.assertEqual(game.rng.getstate(), estado_antes)

    def test_cp009_sin_pago_o_sin_protegida_antes_del_recurso_no_avisa(self):
        game = nuevo_juego(99124)
        protegida = poner(game, definicion_sin_programa(
            game, CardType.TALISMAN), 0, Zone.CASTILLO)
        protegida.jugandose = True
        coste_insuficiente = Coste(accion="botar", n=1, zona=Zone.CASTILLO)
        self.assertEqual(puede_pagar_accion(game, 0, coste_insuficiente)[0], False)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(game, 0, coste_insuficiente)
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

        game = nuevo_juego(99125)
        usada = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.CASTILLO)
        protegida = poner(game, definicion_sin_programa(
            game, CardType.TALISMAN), 0, Zone.CASTILLO)
        protegida.jugandose = True
        pagar_accion(game, 0, Coste(accion="botar", n=1, zona=Zone.CASTILLO))
        self.assertIs(usada.zona, Zone.CEMENTERIO)
        self.assertIs(protegida.zona, Zone.CASTILLO)
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_cp009_varias_protegidas_un_aviso_privado_por_pago(self):
        game = nuevo_juego(99126)
        protegidas = [
            poner(game, definicion_sin_programa(game, CardType.TALISMAN),
                  0, Zone.CASTILLO),
            poner(game, definicion_sin_programa(game, CardType.TOTEM),
                  0, Zone.CASTILLO),
        ]
        for carta in protegidas:
            carta.jugandose = True
        usadas = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.CASTILLO),
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.CASTILLO),
        ]

        pagar_accion(
            game, 0, Coste(accion="botar", n=2, zona=Zone.CASTILLO),
        )

        self.assertTrue(all(c.zona is Zone.CASTILLO for c in protegidas))
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in usadas))
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-009",
                     "COSTE-CASTILLO-OMITE-PROTEGIDA", (0,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp009_aplicaciones_independientes_avisan_por_separado(self):
        game = nuevo_juego(99127)
        for _ in range(2):
            protegida = poner(game, definicion_sin_programa(
                game, CardType.TALISMAN), 0, Zone.CASTILLO)
            recurso = poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.CASTILLO)
            protegida.jugandose = True
            pagar_accion(
                game, 0,
                Coste(accion="botar", n=1, zona=Zone.CASTILLO),
            )
            self.assertIs(recurso.zona, Zone.CEMENTERIO)

        self.assertEqual(len(avisos(game)), 2)
        self.assertTrue(all(
            evento.datos.get("escenario")
            == "COSTE-CASTILLO-OMITE-PROTEGIDA"
            for evento in avisos(game)
        ))
        assert_audiencia_aviso(self, game, (0,), cantidad=2)

    def test_cp009_audiencia_privada_tambien_es_del_pagador_p1(self):
        game = nuevo_juego(99143)
        protegida = poner(game, definicion_sin_programa(
            game, CardType.TALISMAN), 1, Zone.CASTILLO)
        recurso = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 1, Zone.CASTILLO)
        protegida.jugandose = True
        pagar_accion(game, 1, Coste(
            accion="botar", n=1, zona=Zone.CASTILLO,
        ))
        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-009",
                     "COSTE-CASTILLO-OMITE-PROTEGIDA", (1,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (1,))

    def test_cp013_orden_directo_avisa_al_actor_solo_tras_mover(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                game = nuevo_juego(99128 + actor)
                game.state.turno_de = actor
                primera = poner(game, definicion_sin_programa(
                    game, CardType.ALIADO), game.state.rival(actor),
                    Zone.MANO, tenedor=actor)
                segunda = poner(game, definicion_sin_programa(
                    game, CardType.TOTEM), game.state.rival(actor),
                    Zone.MANO, tenedor=actor)

                resultado = poner_en_castillo(
                    game, actor, n=2, origen="mano", a="propio",
                    posicion="tope",
                )

                self.assertEqual(resultado["estado"], "pendiente_orden")
                self.assertEqual(game.elecciones[0].jugador, actor)
                self.assertFalse(avisos(game))
                game.aplicar(Action.elegir_orden(segunda.uid))
                self.assertFalse(avisos(game))
                game.aplicar(Action.elegir_orden(primera.uid))

                self.assertEqual(
                    list(game.state.jugadores[game.state.rival(actor)].castillo)[:2],
                    [segunda, primera],
                )
                self.assertEqual(len(avisos(game)), 1)
                assert_aviso(self, avisos(game)[0], "CP-013",
                             "PONER-CASTILLO-ORDEN-ACTOR", (actor,),
                             version=VERSION_MAESTRO)
                assert_audiencia_aviso(self, game, (actor,))

    def test_cp014_arma_arrastrada_va_al_mismo_extremo_y_avisa_al_actor(self):
        game = nuevo_juego(99129)
        portador = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        arma = poner(game, definicion_sin_programa(
            game, CardType.ARMA), 0, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)

        resultado = poner_en_castillo(
            game, 0, portador, "fondo", actor=0,
        )

        self.assertEqual(resultado["estado"], "pendiente_orden")
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_orden(portador.uid))
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_orden(arma.uid))

        self.assertEqual(list(game.state.jugadores[0].castillo)[-2:],
                         [portador, arma])
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-014",
                     "PONER-CASTILLO-ARRASTRE-MISMO-EXTREMO", (0,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp014_destinos_por_dueno_no_cambian_audiencia_del_actor(self):
        game = nuevo_juego(99144)
        portador = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 1, Zone.LINEA_DEFENSA,
            tenedor=0, controller=0,
        )
        arma = poner(game, definicion_sin_programa(
            game, CardType.ARMA), 0, Zone.LINEA_DEFENSA,
            tenedor=0, controller=0,
        )
        portador.armas.append(arma.uid)
        resultado = poner_en_castillo(
            game, 0, portador, "tope", actor=0,
        )
        self.assertIn(portador.uid, resultado["movidas"])
        self.assertIn(arma.uid, resultado["arrastradas"])
        self.assertIn(portador, game.state.jugadores[1].castillo)
        self.assertIn(arma, game.state.jugadores[0].castillo)
        self.assertEqual(len([e for e in avisos(game)
                              if e.datos.get("criterio") == "CP-014"]), 1)
        assert_audiencia_aviso(self, game, (0,))

    def test_cp015_intercalacion_avisa_al_elector_del_bloque(self):
        game = nuevo_juego(99130)
        portador = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 1, Zone.LINEA_DEFENSA,
            tenedor=0, controller=0)
        arma = poner(game, definicion_sin_programa(
            game, CardType.ARMA), 1, Zone.LINEA_DEFENSA,
            tenedor=0, controller=0)
        portador.armas.append(arma.uid)

        resultado = poner_en_castillo(
            game, 0, portador, "tope", actor=0,
        )

        self.assertEqual(resultado["estado"], "pendiente_orden")
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_orden(arma.uid))
        self.assertFalse(avisos(game))
        game.aplicar(Action.elegir_orden(portador.uid))

        self.assertEqual(list(game.state.jugadores[1].castillo)[:2],
                         [arma, portador])
        avisos_cp = [e for e in avisos(game)
                     if e.datos.get("criterio") == "CP-015"]
        self.assertEqual(len(avisos_cp), 1)
        assert_aviso(self, avisos_cp[0], "CP-015",
                     "PONER-CASTILLO-INTERCALACION-ARMAS", (1,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0, 1))

    def test_cp013_control_sin_decision_de_orden_no_avisa(self):
        game = nuevo_juego(99131)
        propia = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        resultado = poner_en_castillo(
            game, 0, propia, "tope",
        )
        self.assertEqual(resultado["movidas"], [propia.uid])
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

    def test_cp016_eleccion_de_credito_se_avisa_tras_debito_y_es_privada(self):
        game = nuevo_juego(99132)
        pagador = game.state.jugadores[0]
        game.state.generar_oro_virtual(0, 1)
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        libre, aliados = pagador.creditos_oro_virtual
        coste = Coste(
            oro=1,
            seleccion_oro_virtual=((libre.identificador, 1),),
        )
        log_antes = tuple(game.state.log.events)
        saldo_antes = tuple((c.identificador, c.cantidad)
                            for c in pagador.creditos_oro_virtual)
        rng_antes = game.rng.getstate()

        primera = puede_pagar_accion(
            game, 0, Coste(oro=1), filtro_oro="Aliados",
        )
        segunda = puede_pagar_accion(
            game, 0, Coste(oro=1), filtro_oro="Aliados",
        )

        self.assertTrue(primera[0])
        self.assertTrue(segunda[0])
        self.assertFalse(avisos(game))
        self.assertEqual(tuple(game.state.log.events), log_antes)
        self.assertEqual(tuple((c.identificador, c.cantidad)
                               for c in pagador.creditos_oro_virtual),
                         saldo_antes)
        self.assertEqual(game.rng.getstate(), rng_antes)

        pagar_accion(game, 0, coste, filtro_oro="Aliados")

        self.assertFalse(any(c.identificador == libre.identificador
                             for c in pagador.creditos_oro_virtual))
        self.assertEqual(aliados.cantidad, 1)
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-016",
                     "ORO-VIRTUAL-SELECCION-CREDITOS-COMPATIBLES", (0,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,))
        self.assertEqual(game.rng.getstate(), rng_antes)

    def test_cp016_sin_alternativa_y_rechazo_no_avisan(self):
        game = nuevo_juego(99133)
        game.state.generar_oro_virtual(0, 1)
        game.state.generar_oro_virtual(0, 1, filtro="Tótems")
        libre = game.state.jugadores[0].creditos_oro_virtual[0]
        consulta = puede_pagar_accion(
            game, 0, Coste(oro=1), filtro_oro="Aliados",
        )
        self.assertTrue(consulta[0])
        pagar_accion(
            game, 0,
            Coste(oro=1, seleccion_oro_virtual=((libre.identificador, 1),)),
            filtro_oro="Aliados",
        )
        self.assertFalse(avisos(game))
        assert_audiencia_aviso(self, game, (), cantidad=0)

        invalido = nuevo_juego(99134)
        invalido.state.generar_oro_virtual(0, 1)
        saldo = tuple((c.identificador, c.cantidad)
                      for c in invalido.state.jugadores[0].creditos_oro_virtual)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(
                invalido, 0,
                Coste(oro=1, seleccion_oro_virtual=((999999, 1),)),
                filtro_oro="Aliados",
            )
        self.assertEqual(tuple((c.identificador, c.cantidad)
                               for c in invalido.state.jugadores[0].creditos_oro_virtual),
                         saldo)
        self.assertFalse(avisos(invalido))
        assert_audiencia_aviso(self, invalido, (), cantidad=0)

    def test_cp016_dos_pagos_independientes_generan_dos_avisos(self):
        game = nuevo_juego(99135)
        game.state.generar_oro_virtual(0, 2)
        game.state.generar_oro_virtual(0, 2, filtro="Aliados")
        libres, restringidos = game.state.jugadores[0].creditos_oro_virtual
        for _ in range(2):
            pagar_accion(
                game, 0,
                Coste(oro=1,
                      seleccion_oro_virtual=((libres.identificador, 1),)),
                filtro_oro="Aliados",
            )
        eventos_cp = [e for e in avisos(game)
                      if e.datos.get("criterio") == "CP-016"]
        self.assertEqual(restringidos.cantidad, 2)
        self.assertEqual(len(eventos_cp), 2)
        for event in eventos_cp:
            assert_aviso(self, event, "CP-016",
                         "ORO-VIRTUAL-SELECCION-CREDITOS-COMPATIBLES", (0,),
                         version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,), cantidad=2)

    def test_cp016_audiencia_privada_sigue_al_pagador_p1(self):
        game = nuevo_juego(99145)
        game.state.generar_oro_virtual(1, 1)
        game.state.generar_oro_virtual(1, 1, filtro="Aliados")
        libre, _aliados = game.state.jugadores[1].creditos_oro_virtual
        pagar_accion(
            game, 1,
            Coste(oro=1,
                  seleccion_oro_virtual=((libre.identificador, 1),)),
            filtro_oro="Aliados",
        )
        self.assertEqual(len(avisos(game)), 1)
        assert_aviso(self, avisos(game)[0], "CP-016",
                     "ORO-VIRTUAL-SELECCION-CREDITOS-COMPATIBLES", (1,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (1,))

    def test_cp020_lote_completo_precede_etb_y_no_duplica_al_reanudar(self):
        for jugador in (0, 1):
            with self.subTest(jugador=jugador):
                game = nuevo_juego(99136 + jugador)
                game.state.turno_de = jugador
                game.state.activo = jugador
                game.state.inactivo = game.state.rival(jugador)
                primera = poner(
                    game, definicion_sin_programa(game, CardType.ALIADO),
                    jugador, Zone.MANO,
                )
                segunda = poner(
                    game, definicion_sin_programa(
                        game, CardType.ALIADO,
                        excluir=(primera.def_id,),
                    ), jugador, Zone.MANO,
                )
                declarar(game, primera, [etb(
                    primera,
                    programa_opcion(f"cp020:{jugador}", n=1),
                )])

                resultado = aplicar_entrada(game, [primera, segunda],
                                            jugador=jugador)

                self.assertEqual(primera.zona, Zone.LINEA_DEFENSA)
                self.assertEqual(segunda.zona, Zone.LINEA_DEFENSA)
                self.assertEqual(resultado["estado"], "pendiente_de_entrada")
                eventos_cp = [e for e in avisos(game)
                              if e.datos.get("criterio") == "CP-020"]
                self.assertEqual(len(eventos_cp), 1)
                assert_aviso(self, eventos_cp[0], "CP-020",
                             "PONER-JUEGO-LOTE-ANTES-DE-ETB", (jugador,),
                             version=VERSION_MAESTRO)
                assert_audiencia_aviso(self, game, (jugador,))
                game.aplicar(Action.elegir_opcion("aceptar"))
                self.assertEqual(len([e for e in avisos(game)
                                      if e.datos.get("criterio") == "CP-020"]),
                                 1)
                self.assertEqual(game.state.jugadores[jugador].oro_virtual, 1)

    def test_cp020_control_no_avisa_lote_incompleto_y_no_usa_azar(self):
        game = nuevo_juego(99138)
        primera = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        segunda = poner(game, definicion_sin_programa(
            game, CardType.TOTEM), 0, Zone.MANO)
        veto = poner(game, definicion_sin_programa(
            game, CardType.ALIADO,
            excluir=(primera.def_id, segunda.def_id)), 0,
            Zone.LINEA_DEFENSA)
        game.restricciones_declaradas[veto.def_id] = [type(
            "R", (), {
                "clave": "fixture:cp020:veto", "texto": "veto",
                "objetivo": "poner_en_juego_por_efectos",
                "prohibe": "poner_en_juego_por_efectos",
                "alcance": "ambos", "condiciones": (),
            },
        )()]
        rng = game.rng.getstate()
        resultado = aplicar_entrada(game, [primera, segunda])
        self.assertEqual(resultado["movidas"], [])
        self.assertFalse(avisos(game))
        self.assertEqual(game.rng.getstate(), rng)

    def test_cp021_continua_nueva_respeta_lote_y_bloquea_entrada_posterior(self):
        game = nuevo_juego(99139)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        companera = poner(game, definicion_sin_programa(
            game, CardType.TOTEM,
            excluir=(entrante.def_id,)), 0, Zone.MANO)
        posterior = poner(game, definicion_sin_programa(
            game, CardType.ALIADO,
            excluir=(entrante.def_id, companera.def_id)), 0, Zone.MANO)
        veto = type("R", (), {
            "clave": "fixture:cp021:veto", "texto": "veto",
            "objetivo": "poner_en_juego_por_efectos",
            "prohibe": "poner_en_juego_por_efectos",
            "alcance": "ambos", "condiciones": (),
        })()
        game.restricciones_declaradas[entrante.def_id] = [veto]
        declarar(game, entrante, [etb(
            entrante,
            {"v": "poner_en_juego", "carta": posterior.uid,
             "desde": "mano"},
        )])
        rng = game.rng.getstate()

        resultado = aplicar_entrada(game, [entrante, companera])

        self.assertEqual(entrante.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(companera.zona, Zone.LINEA_APOYO)
        self.assertEqual(posterior.zona, Zone.MANO)
        self.assertEqual(resultado["estado"], "puesta")
        self.assertEqual(len(game.state.log.of_type(
            "poner_en_juego_bloqueado")), 1)
        cp020 = [e for e in avisos(game)
                 if e.datos.get("criterio") == "CP-020"]
        cp021 = [e for e in avisos(game)
                 if e.datos.get("criterio") == "CP-021"]
        self.assertEqual(len(cp020), 1)
        self.assertEqual(len(cp021), 1)
        assert_aviso(self, cp021[0], "CP-021",
                     "PONER-JUEGO-CONTINUA-LOTE-NO-RETROACTIVA", (0,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (0,), cantidad=2)
        self.assertEqual(game.rng.getstate(), rng)

    def test_cp021_audiencia_privada_tambien_es_del_controlador_p1(self):
        game = nuevo_juego(99146)
        game.state.turno_de = 1
        game.state.activo = 1
        game.state.inactivo = 0
        primera = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 1, Zone.MANO)
        segunda = poner(game, definicion_sin_programa(
            game, CardType.TOTEM, excluir=(primera.def_id,)), 1, Zone.MANO)
        veto = type("R", (), {
            "clave": "fixture:cp021:p1", "texto": "veto",
            "objetivo": "poner_en_juego_por_efectos",
            "prohibe": "poner_en_juego_por_efectos",
            "alcance": "ambos", "condiciones": (),
        })()
        game.restricciones_declaradas[primera.def_id] = [veto]

        resultado = aplicar_entrada(game, [primera, segunda], jugador=1)

        self.assertEqual(resultado["movidas"], [primera.uid, segunda.uid])
        cp021 = [e for e in avisos(game)
                 if e.datos.get("criterio") == "CP-021"]
        self.assertEqual(len(cp021), 1)
        assert_aviso(self, cp021[0], "CP-021",
                     "PONER-JUEGO-CONTINUA-LOTE-NO-RETROACTIVA", (1,),
                     version=VERSION_MAESTRO)
        assert_audiencia_aviso(self, game, (1,), cantidad=2)

    def test_cp022_etb_capturado_resuelve_tras_salida_y_control_no_avisa(self):
        clave = "_fixture_cp022_mover_fuente"
        previo = EFECTOS.get(clave)

        def mover_fuente(g, _jugador, *, objetivo_uid, **_kw):
            fuente = g._buscar_instancia(objetivo_uid)
            g.state.mover(fuente, Zone.CEMENTERIO,
                          razon="fixture_cp022_salida")
            if _kw.get("reingresar"):
                g.state.mover(fuente, Zone.LINEA_DEFENSA,
                              razon="fixture_cp022_reingreso",
                              controlador=_kw.get("controlador_reingreso", 1))
            return {"movidas": [objetivo_uid]}

        EFECTOS[clave] = mover_fuente
        try:
            for actor in (0, 1):
                with self.subTest(actor=actor):
                    game = nuevo_juego(99140 + actor)
                    game.state.turno_de = actor
                    game.state.activo = actor
                    game.state.inactivo = game.state.rival(actor)
                    quien_mueve = poner(game, definicion_sin_programa(
                        game, CardType.TOTEM), actor, Zone.MANO)
                    fuente_capturada = poner(game, definicion_sin_programa(
                        game, CardType.ALIADO), actor, Zone.MANO)
                    declarar(game, quien_mueve, [etb(
                        quien_mueve,
                        {"v": clave, "params": {
                            "objetivo_uid": fuente_capturada.uid,
                            "reingresar": True,
                            "controlador_reingreso": game.state.rival(actor),
                        }},
                    )])
                    declarar(game, fuente_capturada, [etb(
                        fuente_capturada,
                        programa_opcion(f"cp022:{actor}", n=3),
                    )])

                    aplicar_entrada(
                        game, [quien_mueve, fuente_capturada], jugador=actor,
                    )
                    ordenar(game, f"UID {quien_mueve.uid}",
                            f"UID {fuente_capturada.uid}")

                    self.assertEqual(fuente_capturada.zona, Zone.LINEA_DEFENSA)
                    self.assertEqual(fuente_capturada.controller,
                                     game.state.rival(actor))
                    self.assertEqual(game.state.jugadores[actor].oro_virtual, 0)
                    cp022 = [e for e in avisos(game)
                             if e.datos.get("criterio") == "CP-022"]
                    self.assertEqual(len(cp022), 1)
                    assert_aviso(self, cp022[0], "CP-022",
                                 "ETB-CAPTURADO-RESUELVE-TRAS-SALIDA", (actor,),
                                 version=VERSION_MAESTRO)
                    assert_audiencia_aviso(self, game, (actor,), cantidad=2)
                    self.assertEqual(game.elecciones[0].tipo.value, "opcion")
                    game.aplicar(Action.elegir_opcion("aceptar"))
                    self.assertEqual(game.state.jugadores[actor].oro_virtual, 3)
                    self.assertEqual(len([e for e in avisos(game)
                                          if e.datos.get("criterio") == "CP-022"]),
                                     1)

            game = nuevo_juego(99141)
            quien_mueve = poner(game, definicion_sin_programa(
                game, CardType.TOTEM), 0, Zone.MANO)
            fuente_capturada = poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO)
            declarar(game, quien_mueve, [etb(
                quien_mueve,
                {"v": clave, "params": {
                    "objetivo_uid": fuente_capturada.uid,
                }},
            )])
            declarar(game, fuente_capturada, [etb(
                fuente_capturada,
                {"v": "generar_oro", "params": {"n": 3}},
            )])
            aplicar_entrada(game, [quien_mueve, fuente_capturada])
            ordenar(game, f"UID {fuente_capturada.uid}",
                    f"UID {quien_mueve.uid}")
            self.assertEqual(fuente_capturada.zona, Zone.CEMENTERIO)
            self.assertFalse(any(e.datos.get("criterio") == "CP-022"
                                 for e in avisos(game)))
        finally:
            if previo is None:
                EFECTOS.pop(clave, None)
            else:
                EFECTOS[clave] = previo

    def test_cp023_botar_usa_fuerza_lki_y_solo_avisa_en_esa_rama(self):
        clave = "_fixture_cp023_aumentar_y_sacar"
        previo = EFECTOS.get(clave)

        def aumentar_y_sacar(g, _jugador, *, objetivo_uid, **_kw):
            fuente = g._buscar_instancia(objetivo_uid)
            fuente.fuerza_mod += 5 - g.fuerza_efectiva(fuente)
            g.state.mover(fuente, Zone.CEMENTERIO,
                          razon="fixture_cp023_salida")
            return {"movidas": [objetivo_uid]}

        EFECTOS[clave] = aumentar_y_sacar
        try:
            for actor in (0, 1):
                for sale_antes in (True, False):
                    with self.subTest(actor=actor, sale_antes=sale_antes):
                        game = nuevo_juego(99142 + actor * 3 + int(sale_antes))
                        game.state.turno_de = actor
                        game.state.activo = actor
                        game.state.inactivo = game.state.rival(actor)
                        # Aliado sin programa de Fuerza impresa 5 (antes era
                        # Miguel #001, ahora conectado en F4).
                        from plantilla_cartas import candidatas_fixture

                        d_fuente = candidatas_fixture(
                            CardType.ALIADO, g=game, fuerza=5)[0]
                        fuente = poner(game, d_fuente, actor, Zone.MANO)
                        modificador = poner(game, definicion_sin_programa(
                            game, CardType.TOTEM), actor, Zone.MANO)
                        for _ in range(5):
                            poner(game, definicion_sin_programa(
                                game, CardType.ALIADO), actor, Zone.CASTILLO)
                        declarar(game, modificador, [etb(
                            modificador,
                            {"v": clave, "params": {
                                "objetivo_uid": fuente.uid,
                            }},
                        )])
                        declarar(game, fuente, [etb(
                            fuente,
                            {"v": "botar", "params": {
                                "n": {"tipo": "fuerza_fuente"},
                            }},
                        )])
                        aplicar_entrada(
                            game, [modificador, fuente], jugador=actor,
                        )
                        orden = (
                            (f"UID {modificador.uid}", f"UID {fuente.uid}")
                            if sale_antes else
                            (f"UID {fuente.uid}", f"UID {modificador.uid}")
                        )
                        ordenar(game, *orden)
                        calculos = [e for e in game.state.log.events
                                    if e.tipo == "botar_calculo"
                                    and e.datos.get("calculo") == "fuerza_fuente"]
                        self.assertEqual(calculos[0].datos.get("resultado"), 5)
                        if sale_antes:
                            self.assertEqual(fuente.zona, Zone.CEMENTERIO)
                            cp023 = [e for e in avisos(game)
                                     if e.datos.get("criterio") == "CP-023"]
                            self.assertEqual(len(cp023), 1)
                            assert_aviso(
                                self, cp023[0], "CP-023",
                                "ETB-FUERZA-ULTIMA-EXISTENCIA-COPIA-ORIGINAL",
                                (actor,), version=VERSION_MAESTRO,
                            )
                            assert_audiencia_aviso(self, game, (actor,),
                                                   cantidad=3)
                        else:
                            self.assertEqual(fuente.zona, Zone.LINEA_DEFENSA)
                            self.assertFalse(any(
                                e.datos.get("criterio") == "CP-023"
                                for e in avisos(game)
                            ))
        finally:
            if previo is None:
                EFECTOS.pop(clave, None)
            else:
                EFECTOS[clave] = previo


if __name__ == "__main__":
    unittest.main()
