"""Auditoría de cartas conectadas al verbo botar en el catálogo 6b."""

from __future__ import annotations

import json
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import (
    Action,
    ActionType,
    CardDb,
    CardInst,
    CardType,
    Game,
    GameError,
    Zone,
)
from myl.engine.timing import TP


from myl.engine.catalogo import cargar_catalogo  # noqa: E402

DB = CardDb.load()
PROGRAMAS = cargar_catalogo()


def nueva(seed: int = 901) -> Game:
    # Pool ANTERIOR a F4 D.COSTE (sin las 14 cartas «Reduce su coste»): este
    # fixture comprueba el ORDEN del tope y el conteo de Botar, no la
    # composicion de mazos. Congelar el pool lo mantiene determinista tras el
    # cambio de `construir_mazo` (auditoria 4b7af04, objetivo 5).
    g = Game(
        [
            construir_mazo(DB, seed=seed, nombre="A", excluir_pendientes=True),
            construir_mazo(DB, seed=seed + 1, nombre="B",
                           excluir_pendientes=True),
        ],
        DB,
        seed=seed * 13,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.turno = max(2, g.state.turno)
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def por_numero(numero: str):
    normalizado = numero.lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == normalizado)


def en_zona(g: Game, jugador: int, numero: str, zona: Zone) -> CardInst:
    d = por_numero(numero)
    inst = CardInst(
        uid=g.state.nuevo_uid(),
        def_id=d.id,
        owner=jugador,
        controller=jugador if zona.en_juego else None,
        zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def castillo_ordenado(g: Game, jugador: int, cantidad: int) -> list[CardInst]:
    """Prepara cartas seguras y distinguibles para comprobar el orden del tope."""
    p = g.state.jugadores[jugador]
    p.castillo.clear()
    d = por_numero("0007")
    cartas = []
    for _ in range(cantidad):
        inst = CardInst(
            uid=g.state.nuevo_uid(),
            def_id=d.id,
            owner=jugador,
            controller=None,
            zona=Zone.CASTILLO,
            texto_flags=d.texto_flags,
        )
        p.castillo.append(inst)
        cartas.append(inst)
    return cartas


def uids(zona) -> list[int]:
    return [c.uid for c in zona]


class CartasBotarNivel1(unittest.TestCase):
    def assert_destino_y_dueno(self, g: Game, jugador: int,
                               cartas: list[CardInst],
                               destino: Zone = Zone.CEMENTERIO) -> None:
        dueno = g.state.jugadores[jugador]
        rival = g.state.jugadores[g.state.rival(jugador)]
        destino_cartas = dueno.zona(destino)
        for carta in cartas:
            self.assertIs(carta.zona, destino)
            self.assertEqual(carta.owner, jugador)
            self.assertIn(carta, destino_cartas)
            self.assertNotIn(carta, rival.todas())

    def assert_programa_botar(self, numero: str, evento: str, cantidad: int,
                              destinatario: str, texto: str) -> None:
        claves = {
            "0172": "salida:garras_demonio_oponente_bota_dos",
            "0257": "salida:carcosa_oponente_bota_cuatro",
            "0170": "etb:daga_bandido_cada_jugador_bota_tres",
            "0009": "descarte:satanas_cada_jugador_bota_tres",
            "0027": "descarte:satanas_cada_jugador_bota_tres",
        }
        definicion = por_numero(numero)
        entrada = PROGRAMAS["cartas"][numero]
        self.assertEqual(entrada["nombre"], definicion.nombre)
        self.assertIn(
            texto.casefold(),
            " ".join((definicion.habilidad or "").split()).casefold(),
        )
        if numero in ("0257", "0009", "0027", "0172"):
            # F4 oleada 1: Carcosa esta completa; su clausula de salida es la
            # que verifica este test (el resto, en test_cartas_oleada1_turno).
            # ECL-027 P3: Satanas #009/#027 tambien esta completa
            # (F4_ecl027.json); su disparada de Descarte es la que se verifica
            # aqui (el resto, en test_ecl027).
            programa = next(p for p in entrada["programa"]
                            if p["evento"] == evento)
        elif numero == "0170":
            # F4 lote J + complemento 2026-11-07: #170 tiene conectadas sus
            # clausulas (aura, recargo y recuperacion del Oro Botado, tambien
            # del rival); el ETB de Botar sigue siendo la clausula que verifica
            # este test. El dictamen resolvio AMB-168 y la marco completa.
            self.assertEqual(entrada["texto"], definicion.habilidad)
            self.assertIs(entrada["completo_carta"], True)
            self.assertTrue(entrada.get("pendiente"))
            programa = entrada["programa"][0]
        else:
            self.assertEqual(entrada["texto"], texto)
            self.assertIs(entrada["completo"], True)
            self.assertIs(entrada["completo_carta"], False)
            self.assertTrue(entrada.get("pendiente"))
            programa = entrada["programa"][0]
        self.assertEqual(programa["evento"], evento)
        self.assertEqual(programa["clave"], claves[numero])
        self.assertEqual(programa["op"], "secuencia")
        paso = programa["pasos"][0]
        self.assertEqual(paso["v"], "botar")
        self.assertEqual(paso["params"], {"n": cantidad, "a": destinatario})

    def salida(self, g: Game, inst: CardInst) -> None:
        controlador_previo = g.state.mover(
            inst, Zone.CEMENTERIO, razon="destruida_en_prueba"
        )
        g.disparar_salida_del_juego(
            inst, "destruida", controlador_previo=controlador_previo
        )

    def test_catalogo_textos_y_declaraciones(self) -> None:
        casos = (
            ("0172", "salida", 2, "rival",
             "Cuando salga del juego, tu oponente Bota dos cartas de su Castillo."),
            ("0257", "salida", 4, "rival",
             "Cuando salga del juego, tu oponente Bota cuatro cartas."),
            ("0170", "etb", 3, "cada_jugador",
             "Cuando entra en juego, cada jugador Bota tres cartas."),
            ("0009", "descarte", 3, "cada_jugador",
             "Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas."),
            ("0027", "descarte", 3, "cada_jugador",
             "Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas."),
        )
        for numero, evento, cantidad, destinatario, texto in casos:
            with self.subTest(numero=numero):
                self.assert_programa_botar(
                    numero, evento, cantidad, destinatario, texto
                )
        for numero in ("0009", "0027"):
            self.assertEqual(
                PROGRAMAS["cartas"][numero]["programa"][0]["desde_zonas"],
                ["Mano"],
            )

        ur = PROGRAMAS["cartas"]["0182"]
        declaracion = next(a for a in ur["activadas"]
                           if a["clave"] == "activada:ur_nammu_botar_aliados")
        self.assertEqual(ur["nombre"], por_numero("0182").nombre)
        self.assertEqual(declaracion["clave"], "activada:ur_nammu_botar_aliados")
        self.assertIs(declaracion["una_vez_por_turno"], True)
        self.assertEqual(declaracion["tp"], "VIGILIA_LIBRE")
        self.assertEqual(
            declaracion["programa"][0]["params"],
            {
                "n": {"tipo": "conteo", "filtro": "aliado", "a": "propio"},
                "a": "rival",
            },
        )
        # F4 oleada 1: las dos continuas ya estan conectadas y la carta esta
        # completa (tests en test_cartas_oleada1_continuas.py).
        self.assertIs(PROGRAMAS["cartas"]["0281"]["completo_carta"], True)
        self.assertEqual(len(PROGRAMAS["cartas"]["0281"]["continuas"]), 2)

    def test_garras_demonio_salida_bota_dos(self) -> None:
        g = nueva(172)
        castillo_p0 = castillo_ordenado(g, 0, 6)
        castillo_p1 = castillo_ordenado(g, 1, 8)
        portador = en_zona(g, 0, "0009", Zone.LINEA_DEFENSA)
        arma = en_zona(g, 0, "0172", Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        g._registrar_y_disparar_etb(arma)
        cementerio_antes = uids(g.state.jugadores[1].cementerio)

        self.salida(g, arma)

        eventos = [e for e in g.state.log.events if e.tipo == "salida_dispara"]
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].datos["carta"], arma.uid)
        self.assertFalse(eventos[0].datos["suprimida"])
        self.assertEqual(uids(g.state.jugadores[1].castillo), uids(castillo_p1[2:]))
        self.assertEqual(
            uids(g.state.jugadores[1].cementerio),
            cementerio_antes + uids(castillo_p1[:2]),
        )
        self.assertEqual(uids(g.state.jugadores[0].castillo), uids(castillo_p0))
        self.assert_destino_y_dueno(g, 1, castillo_p1[:2])
        bota = [e for e in g.state.log.events if e.tipo == "botar_castillo"][-1]
        self.assertEqual((bota.datos["pedido"], bota.datos["botado"]), (2, 2))

    def test_carcosa_salida_bota_cuatro(self) -> None:
        g = nueva(257)
        castillo_p0 = castillo_ordenado(g, 0, 6)
        castillo_p1 = castillo_ordenado(g, 1, 9)
        carcosa = en_zona(g, 0, "0257", Zone.LINEA_APOYO)
        g._registrar_y_disparar_etb(carcosa)

        self.salida(g, carcosa)

        salida_evento = [e for e in g.state.log.events if e.tipo == "salida_dispara"]
        self.assertEqual(len(salida_evento), 1)
        self.assertFalse(salida_evento[0].datos["suprimida"])
        self.assertEqual(uids(g.state.jugadores[1].castillo), uids(castillo_p1[4:]))
        self.assert_destino_y_dueno(g, 1, castillo_p1[:4])
        self.assertEqual(uids(g.state.jugadores[0].castillo), uids(castillo_p0))
        bota = [e for e in g.state.log.events if e.tipo == "botar_castillo"][-1]
        self.assertEqual((bota.datos["pedido"], bota.datos["botado"]), (4, 4))

    def test_daga_bandido_etb_cada_jugador(self) -> None:
        g = nueva(170)
        castillos = [castillo_ordenado(g, j, 8) for j in (0, 1)]
        portador = en_zona(g, 0, "0009", Zone.LINEA_DEFENSA)
        daga = en_zona(g, 0, "0170", Zone.LINEA_APOYO)
        portador.armas.append(daga.uid)
        g._registrar_y_disparar_etb(daga)

        self.assertTrue(any(
            e.tipo == "etb_dispara" and e.datos.get("carta") == daga.uid
            for e in g.state.log.events
        ))
        self.assertEqual(
            len([e for e in g.state.log.events if e.tipo == "etb_dispara"
                 and e.datos.get("carta") == daga.uid]),
            1,
        )
        self.assertEqual(
            [e.jugador for e in g.state.log.events if e.tipo == "botar_castillo"],
            [0, 1] * 3,  # Una carta por jugador en cada ronda (FAQ).
        )
        for jugador in (0, 1):
            self.assertEqual(
                uids(g.state.jugadores[jugador].castillo),
                uids(castillos[jugador][3:]),
            )
            self.assert_destino_y_dueno(g, jugador, castillos[jugador][:3])

    def test_satanas_descarte_cada_jugador(self) -> None:
        g = nueva(9)
        castillos = [castillo_ordenado(g, j, 8) for j in (0, 1)]
        for carta in list(g.state.jugadores[0].mano):
            g.state.mover(carta, Zone.CEMENTERIO, razon="preparar_satanas")
        satanas = en_zona(g, 0, "0009", Zone.MANO)
        aliado = next(d for d in DB.by_type(CardType.ALIADO)
                      if d.numero.lstrip("0") not in {"9", "27"})
        fuente = en_zona(g, 0, aliado.numero, Zone.LINEA_DEFENSA)

        # Usa la ruta normal: el descarte real mueve primero la carta y luego
        # despacha la habilidad que Satanás conserva al salir de Mano.
        from myl.engine.efectos import descartar

        self.assertEqual(descartar(g, 0, 1, fuente=fuente), [satanas.uid])
        self.assertIs(satanas.zona, Zone.CEMENTERIO)

        descarte = [e for e in g.state.log.events
                    if e.tipo == "descarte_dispara"
                    and e.datos.get("carta") == satanas.uid]
        self.assertEqual(len(descarte), 1)
        self.assertFalse(descarte[0].datos["suprimida"])
        for jugador in (0, 1):
            self.assertEqual(
                uids(g.state.jugadores[jugador].castillo),
                uids(castillos[jugador][3:]),
            )
            self.assert_destino_y_dueno(g, jugador, castillos[jugador][:3])

    def test_ur_nammu_activada_conteo_aliados(self) -> None:
        g = nueva(182)
        castillo_p1 = castillo_ordenado(g, 1, 8)
        ur = en_zona(g, 0, "0182", Zone.LINEA_DEFENSA)
        aliados = [
            en_zona(g, 0, por_numero("0009").numero.zfill(4), Zone.LINEA_DEFENSA),
            en_zona(g, 0, por_numero("0027").numero.zfill(4), Zone.LINEA_DEFENSA),
        ]
        self.assertEqual(len(g.state.jugadores[0].aliados_en_juego()), 3)

        accion = Action(ActionType.ACTIVAR_HABILIDAD, uid=ur.uid, objetivo=1)
        self.assertIn(accion, g.acciones_legales())
        g.aplicar(accion)

        self.assertEqual(uids(g.state.jugadores[1].castillo), uids(castillo_p1[3:]))
        self.assert_destino_y_dueno(g, 1, castillo_p1[:3])
        calculo = [e for e in g.state.log.events if e.tipo == "botar_calculo"][-1]
        self.assertEqual(calculo.datos["resultado"], 3)
        self.assertEqual(
            len([e for e in g.state.log.events if e.tipo == "botar_calculo"]), 1
        )
        self.assertEqual(
            [e.datos.get("clave") for e in g.state.log.events
             if e.tipo == "habilidad_activada" and e.datos.get("carta") == ur.uid],
            ["activada:ur_nammu_botar_aliados"],
        )
        self.assertNotIn(accion, g.acciones_legales())
        with self.assertRaises(GameError):
            g.aplicar(accion)
        self.assertEqual(uids(g.state.jugadores[1].castillo), uids(castillo_p1[3:]))
        self.assertEqual(len(aliados), 2)

    def test_invariantes_y_derrota(self) -> None:
        g = nueva(777)
        castillo_p1 = castillo_ordenado(g, 1, 3)
        castillo_p0 = castillo_ordenado(g, 0, 5)

        from myl.engine.efectos import botar

        resultado = botar(g, 0, n=3, a="rival")

        self.assertEqual(resultado, uids(castillo_p1))
        self.assert_destino_y_dueno(g, 1, castillo_p1)
        self.assertEqual(g.state.ganador, 0)
        fin = [e for e in g.state.log.events if e.tipo == "fin"][-1]
        self.assertEqual(fin.datos["perdedor"], 1)
        self.assertEqual(fin.datos["motivo"], "castillo_vacio_al_botar")
        self.assertEqual(uids(g.state.jugadores[0].castillo), uids(castillo_p0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
