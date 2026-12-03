"""Auditoría de Mirar con textos reales, separada de tests/run_all.py.

Ejecutar: python tests/auditoria_mirar_cartas.py

FragmentosGenericos comprueba las operaciones disponibles. ConexionDeCartas
ejercita los disparadores y activaciones reales de #025, #046, #064, #262 y
#285, incluidas las elecciones, privacidad, barajado y Castillos cortos. Las
pruebas de estas cláusulas no certifican completas las cartas que conservan
otras habilidades pendientes.
"""
from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, Game, Zone
from myl.engine.cards import CardInst, CardType
from myl.engine.efectos import aplicar_programa, barajar, mirar
from myl.engine.timing import TP

DB = CardDb.load()


def carta(numero: int):
    return next(d for d in DB.all() if d.numero == str(numero).zfill(3))


def nueva() -> Game:
    g = Game([construir_mazo(DB, seed=711, nombre="A"),
              construir_mazo(DB, seed=712, nombre="B")], DB, seed=713)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for z in Zone:
            p.zona(z).clear()
    g.elecciones.clear()
    g.state.activo = g.state.turno_de = 0
    g.state.inactivo = 1
    g.state.tp = TP.PONER_ORO
    g.state.log.clear()
    return g


def poner(g: Game, jugador: int, numero: int, zona: Zone) -> CardInst:
    d = carta(numero)
    c = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                 controller=jugador if zona.en_juego else None,
                 zona=zona, texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(c)
    return c


def castillo(g: Game, jugador: int, numeros: list[int]) -> list[CardInst]:
    return [poner(g, jugador, n, Zone.CASTILLO) for n in numeros]


def ordenar(g: Game, cartas: list[CardInst]) -> None:
    for c in cartas:
        g.aplicar(Action.elegir_orden(c.uid))


def texto(numero: int) -> str:
    return " ".join(carta(numero).habilidad.split()).lower()


class FragmentosGenericos(unittest.TestCase):
    def assert_privado(self, g: Game, cartas: list[CardInst]) -> None:
        for j in (None, 1):
            vista = g.eventos_publicos() if j is None else g.eventos_para(j)
            self.assertFalse(any(e["tipo"].startswith("mirar_") for e in vista))
        # Comprueba recepción del payload independientemente del error de
        # clasificación que se exige corregir en la prueba siguiente.
        vistos = [e["uid"] for e in g.eventos_para(0)
                  if "posicion" in e and "zona_origen" in e and "uid" in e]
        self.assertEqual(vistos, [c.uid for c in cartas])

    def test_tipo_evento_privado_no_se_confunde_con_tipo_de_carta(self):
        g = nueva()
        c = poner(g, 0, 53, Zone.CASTILLO)
        mirar(g, 0, n=1)
        recibido = next(e for e in g.eventos_para(0) if e.get("uid") == c.uid)
        self.assertEqual(recibido["tipo"], "mirar_carta",
                         "el tipo impreso de carta sobrescribe el nombre del evento en la vista")
        self.assertEqual(recibido["tipo_carta"], "Aliado")
        exportado = next(e for e in json.loads(g.log.to_json_para(0))
                         if e.get("uid") == c.uid)
        self.assertEqual(exportado["tipo"], "mirar_carta")
        self.assertEqual(exportado["tipo_carta"], "Aliado")
        self.assertNotIn(c.nombre if hasattr(c, "nombre") else carta(53).nombre,
                         json.dumps(g.eventos_publicos(), ensure_ascii=False))

    def test_025_fragmento_mirar_tres_sin_barajar(self):
        self.assertIn("mira tres cartas del tope de tu castillo", texto(25))
        g = nueva()
        mazo = castillo(g, 0, [53, 234, 56, 277, 64])
        rng = g.rng.getstate()
        mirar(g, 0, n=3)
        self.assert_privado(g, mazo[:3])
        ordenar(g, [mazo[2], mazo[0], mazo[1]])
        self.assertEqual(list(g.state.jugadores[0].castillo),
                         [mazo[2], mazo[0], mazo[1], *mazo[3:]])
        self.assertEqual(g.rng.getstate(), rng)
        self.assertFalse(g.log.of_type("mover", "barajar_castillo"))
        # Esta prueba no ejecuta el ETB ni el envío a Mano/fondo de #025.

    def test_046_fragmentos_mirar_y_barajar_explicito(self):
        self.assertIn("mira las primeras tres cartas de tu castillo", texto(46))
        self.assertIn("baraja el resto", texto(46))
        g = nueva()
        mazo = castillo(g, 0, [53, 234, 56, 277, 64])
        aplicar_programa(g, [{"v": "mirar", "n": 3},
                             {"v": "barajar", "objetivo": "castillo"}], 0)
        self.assertFalse(g.log.of_type("barajar_castillo"))
        ordenar(g, list(reversed(mazo[:3])))
        self.assertEqual(len(g.log.of_type("barajar_castillo")), 1)
        self.assertEqual({c.uid for c in g.state.jugadores[0].castillo},
                         {c.uid for c in mazo})
        self.assert_privado(g, mazo[:3])
        # El fragmento solo verifica Mirar + Barajar; la conexión real de #046
        # y la selección de Mano se comprueban más abajo.

    def test_285_seis_al_tope_de_cualquiera_de_los_castillos(self):
        self.assertIn("mirar seis cartas del tope de un castillo", texto(285))
        self.assertIn("en el tope y/o fondo", texto(285))
        for dueno in (0, 1):
            with self.subTest(dueno_castillo=dueno):
                g = nueva()
                mazo = castillo(g, dueno, [53, 234, 56, 277, 64, 25, 46, 285])
                otro = castillo(g, 1 - dueno, [163, 227])
                rng = g.rng.getstate()
                mirar(g, 0, n=6, de="propio" if dueno == 0 else "rival")
                ordenar(g, list(reversed(mazo[:6])))
                self.assertEqual(list(g.state.jugadores[dueno].castillo),
                                 list(reversed(mazo[:6])) + mazo[6:])
                self.assertEqual(list(g.state.jugadores[1 - dueno].castillo), otro)
                self.assertTrue(all(c.owner == dueno and c.controller is None
                                    and c.zona is Zone.CASTILLO for c in mazo))
                self.assert_privado(g, mazo[:6])
                self.assertEqual(g.rng.getstate(), rng)
                self.assertFalse(g.log.of_type("mover", "barajar_castillo"))
        # La integración real de #285 comprueba además los repartos al fondo.

    def test_064_fragmentos_mirar_mano_y_barajar_carta_filtrada(self):
        self.assertIn("mirar la mano de tu oponente", texto(64))
        self.assertIn("barajar una carta de coste 2 o menos", texto(64))
        g = nueva()
        valida = poner(g, 1, 64, Zone.MANO)
        aliado = poner(g, 1, 53, Zone.MANO)
        resto = castillo(g, 1, [163, 227, 234])
        mirar(g, 0, zona="mano", de="rival", todas=True)
        self.assert_privado(g, [valida, aliado])
        self.assertEqual(g.state.jugadores[1].mano, [valida, aliado])
        self.assertFalse(g.log.of_type("mostrar_carta", "mover", "barajar_castillo"))
        filtro = lambda d, ctx: (d.tipo is not CardType.ALIADO
                                and d.coste_oro is not None and d.coste_oro <= 2)
        barajar(g, 0, n=1, objetivo="mano_rival", filtro=filtro)
        self.assertEqual(g.state.jugadores[1].mano, [aliado])
        self.assertEqual({c.uid for c in g.state.jugadores[1].castillo},
                         {c.uid for c in [valida, *resto]})
        self.assertEqual([e.datos["uid"] for e in g.log.of_type("mostrar_carta")],
                         [valida.uid])
        self.assertEqual(len(g.log.of_type("barajar_castillo")), 1)
        publico = json.dumps(g.eventos_publicos(), ensure_ascii=False)
        self.assertNotIn(carta(53).nombre, publico)
        # La activación real de El Abismo se comprueba en ConexionDeCartas.

    def test_cantidad_superior_a_disponibles_conserva_cartas(self):
        for n in (3, 6):
            with self.subTest(cantidad_impresa=n):
                g = nueva()
                mazo = castillo(g, 0, [53, 234])
                mirar(g, 0, n=n)
                ordenar(g, list(reversed(mazo)))
                self.assertEqual(list(g.state.jugadores[0].castillo),
                                 list(reversed(mazo)))
                self.assert_privado(g, mazo)
                self.assertFalse(g.log.of_type("mover", "barajar_castillo"))


class ConexionDeCartas(unittest.TestCase):
    def assert_etb_mirar(self, numero: int):
        g = nueva()
        fuente = poner(g, 0, numero, Zone.MANO)
        mazo = castillo(g, 0, [53, 234, 56, 277, 64])
        self.assertIn(Action.oro(fuente.uid), g.acciones_legales(0))
        g.aplicar(Action.oro(fuente.uid))
        self.assertEqual(fuente.zona, Zone.RESERVA_ORO)
        vistos = [e.datos["uid"] for e in g.log.of_type("mirar_carta")]
        self.assertEqual(vistos, [c.uid for c in mazo[:3]],
                         f"#{numero:03d}: entrar el Oro real no ejecuta Mirar tres; falta conexión ETB")

    def test_025_etb_real_verifica_destinos_y_castillo_corto(self):
        g = nueva()
        fuente = poner(g, 0, 25, Zone.MANO)
        mazo = castillo(g, 0, [53, 234, 56, 277, 64])
        rng = g.rng.getstate()
        self.assertIn(Action.oro(fuente.uid), g.acciones_legales(0))
        g.aplicar(Action.oro(fuente.uid))
        self.assertEqual(fuente.zona, Zone.RESERVA_ORO)
        self.assertEqual([e.datos["uid"] for e in g.log.of_type("mirar_carta")],
                         [c.uid for c in mazo[:3]])
        self.assertEqual(g.elecciones[0].candidatos,
                         tuple(c.uid for c in mazo[:3]))

        # Las dos decisiones de destino se toman antes de mover cualquiera de
        # las cartas miradas; cada elección posterior excluye la ya asignada.
        g.aplicar(Action.elegir_cartas([mazo[2].uid]))
        self.assertEqual(g.elecciones[0].candidatos,
                         (mazo[0].uid, mazo[1].uid))
        g.aplicar(Action.elegir_cartas([mazo[0].uid]))
        self.assertFalse(g.elecciones)
        self.assertEqual(g.state.jugadores[0].mano, [mazo[2]])
        self.assertEqual(list(g.state.jugadores[0].castillo),
                         [mazo[1], mazo[3], mazo[4], mazo[0]])
        self.assertEqual(g.rng.getstate(), rng)
        self.assertFalse(g.log.of_type("barajar_castillo"))

        # Una carta disponible se asigna a la Mano por ser la primera
        # instrucción; al vaciarse el Castillo, la derrota es inmediata.
        g1 = nueva()
        fuente1 = poner(g1, 0, 25, Zone.MANO)
        ultima = castillo(g1, 0, [53])[0]
        g1.aplicar(Action.oro(fuente1.uid))
        self.assertFalse(g1.elecciones)
        self.assertEqual(g1.state.jugadores[0].mano, [ultima])
        self.assertFalse(g1.state.jugadores[0].castillo)
        self.assertEqual(g1.state.ganador, 1)
        self.assertEqual(g1.log.of_type("fin")[-1].datos.get("motivo"),
                         "castillo_vacio_al_mirar")
        resultado = g1.log.of_type("mirar_destinos_resueltos")[-1].datos
        self.assertEqual(resultado["a_mano"], [ultima.uid])
        self.assertEqual(resultado["al_fondo"], [])

    def test_046_etb_real_debe_iniciar_mirar(self):
        self.assert_etb_mirar(46)
        g = nueva()
        fuente = poner(g, 0, 46, Zone.MANO)
        mazo = castillo(g, 0, [53, 234, 56, 277, 64])
        rng = g.rng.getstate()
        g.aplicar(Action.oro(fuente.uid))
        self.assertEqual([e.datos["uid"] for e in g.log.of_type("mirar_carta")],
                         [c.uid for c in mazo[:3]])
        self.assertEqual(g.elecciones[0].candidatos,
                         tuple(c.uid for c in mazo[:3]))
        g.aplicar(Action.elegir_cartas([mazo[1].uid]))
        self.assertEqual(g.state.jugadores[0].mano, [mazo[1]])
        self.assertEqual({c.uid for c in g.state.jugadores[0].castillo},
                         {c.uid for c in (mazo[0], mazo[2], *mazo[3:])})
        self.assertEqual(len(g.log.of_type("barajar_castillo")), 1)
        self.assertEqual(g.log.of_type("barajar_castillo")[0].datos["razon"],
                         "mirar_barajar_resto")
        self.assertNotEqual(g.rng.getstate(), rng)
        publico = json.dumps(g.eventos_publicos(), ensure_ascii=False)
        for c in (mazo[0], mazo[2]):
            self.assertNotIn(str(c.uid), publico)
            self.assertNotIn(g.state.db.get(c.def_id).nombre, publico)

        g1 = nueva()
        fuente1 = poner(g1, 0, 46, Zone.MANO)
        ultima = castillo(g1, 0, [53])[0]
        rng1 = g1.rng.getstate()
        g1.aplicar(Action.oro(fuente1.uid))
        self.assertEqual(g1.state.jugadores[0].mano, [ultima])
        self.assertEqual(g1.state.ganador, 1)
        self.assertFalse(g1.log.of_type("barajar_castillo"))
        self.assertEqual(g1.rng.getstate(), rng1)

    def test_285_activada_real_debe_ofrecerse_y_mirar(self):
        divisiones = ((0, 6), (6, 0), (3, 3), (1, 5))
        for dueno in (0, 1):
            for n_fondo, n_tope in divisiones:
                with self.subTest(dueno_castillo=dueno,
                                  fondo=n_fondo, tope=n_tope):
                    g = nueva()
                    fuente = poner(g, 0, 285, Zone.RESERVA_ORO)
                    # El ETB roba la primera carta de P0; el Castillo rival no
                    # se altera cuando se elige como objetivo.
                    mazos = [
                        castillo(g, 0, [163, 53, 234, 56, 277, 64, 25, 46]),
                        castillo(g, 1, [53, 234, 56, 277, 64, 25, 46, 285]),
                    ]
                    g._registrar_y_disparar_etb(fuente)
                    self.assertEqual(g.state.jugadores[0].mano[-1], mazos[0][0])
                    g.state.tp = TP.VIGILIA_LIBRE
                    g.log.clear()
                    # D.HIST: #285 tiene ahora dos activadas (la de Mirar es la
                    # primera, indice 0; la segunda se activa desde la Mano).
                    self.assertIn(Action.habilidad(fuente.uid, objetivo=0),
                                  g.acciones_legales(0),
                                  "#285: no ofrece la activada impresa de Mirar")
                    rng = g.rng.getstate()
                    g.aplicar(Action.habilidad(fuente.uid, objetivo=0))
                    self.assertEqual(g.elecciones[0].opciones, ("propio", "rival"))
                    g.aplicar(Action.elegir_opcion("propio" if dueno == 0 else "rival"))
                    miradas = (mazos[0][1:7] if dueno == 0 else mazos[1][:6])
                    self.assertEqual(
                        [e.datos["uid"] for e in g.log.of_type("mirar_carta")],
                        [c.uid for c in miradas],
                    )

                    al_fondo = list(miradas[:n_fondo])
                    al_tope = list(miradas[n_fondo:])
                    ordenar_fondo = list(reversed(al_fondo))
                    ordenar_tope = list(reversed(al_tope))
                    pendiente = g.elecciones[0]
                    g.aplicar(Action.elegir_cartas([c.uid for c in al_fondo]))
                    if g.elecciones and g.elecciones[0] is pendiente:
                        g.aplicar(Action.elegir_cartas(
                            list(g.elecciones[0].eleccion_uids)
                        ))
                    if n_fondo >= 2:
                        for c in ordenar_fondo:
                            g.aplicar(Action.elegir_orden(c.uid))
                    if n_tope >= 2:
                        for c in ordenar_tope:
                            g.aplicar(Action.elegir_orden(c.uid))

                    sufijo = (mazos[0][7:] if dueno == 0 else mazos[1][6:])
                    self.assertEqual(
                        list(g.state.jugadores[dueno].castillo),
                        ordenar_tope + sufijo + ordenar_fondo,
                    )
                    self.assertEqual(g.rng.getstate(), rng)
                    self.assertFalse(g.log.of_type("mover", "barajar_castillo"))
                    for j in (None, 1):
                        vista = g.eventos_publicos() if j is None else g.eventos_para(j)
                        self.assertFalse(any(e["tipo"].startswith("mirar_")
                                             for e in vista))
                    publico = json.dumps(g.eventos_publicos(), ensure_ascii=False)
                    for c in miradas:
                        self.assertNotIn(str(c.uid), publico)
                        self.assertNotIn(g.state.db.get(c.def_id).nombre, publico)

    def test_064_activada_real_debe_ofrecerse_y_mirar(self):
        g = nueva()
        fuente = poner(g, 0, 64, Zone.LINEA_APOYO)
        mano = [poner(g, 1, 22, Zone.MANO), poner(g, 1, 53, Zone.MANO)]
        castillo(g, 1, [163, 227, 234])
        g._registrar_y_disparar_etb(fuente)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertIn(Action.habilidad(fuente.uid, objetivo=0), g.acciones_legales(0),
                      "#064: no ofrece la activada impresa de Mirar")
        g.aplicar(Action.habilidad(fuente.uid))
        self.assertEqual([e.datos["uid"] for e in g.log.of_type("mirar_carta")],
                         [c.uid for c in mano])
        self.assertEqual(mano[0].zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[1].mano, [mano[1]])
        self.assertEqual(fuente.zona, Zone.LINEA_APOYO)
        publico = json.dumps(g.eventos_publicos(), ensure_ascii=False)
        self.assertNotIn(str(mano[0].uid), publico)
        self.assertNotIn(g.state.db.get(mano[0].def_id).nombre, publico)
        self.assertNotIn(Action.habilidad(fuente.uid), g.acciones_legales(0),
                         "#064 no vuelve a ofrecerse después de usarla en el turno")
        self.assertEqual(len(g.log.of_type("barajar_castillo")), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
