"""Auditoria de cartas ajenas en Mano por Buscar y su descarte posterior."""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.continuas import _Declaracion
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion
from myl.engine.efectos import aplicar_programa, buscar_castillo, descartar
from myl.engine.state import ErrorDeInvariante
from myl.engine.timing import TP


DB = CardDb.load()


def nueva(seed: int = 64021) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 17, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for jugador in g.state.jugadores:
        for zona in Zone:
            jugador.zona(zona).clear()
    g.elecciones.clear()
    g.state.log.clear()
    g.state.ganador = None
    for jugador in g.state.jugadores:
        jugador.ha_perdido = False
    return g


def definicion(numero: str):
    normalizado = numero.lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == normalizado)


def poner(g: Game, numero: str, dueno: int, zona: Zone) -> CardInst:
    d = definicion(numero)
    c = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=dueno,
        controller=dueno if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    g.state.jugadores[dueno].zona(zona).append(c)
    return c


def buscar_a_mano(g: Game, carta: CardInst, *, jugador: int = 0,
                  filtro=None) -> None:
    """Crea una carta ajena en la Mano real usando la API del verbo Buscar."""
    buscar_castillo(
        g, jugador, 1, destino="mano", castillo="rival", filtro=filtro,
        seleccion=(carta.uid,), permitir_mano_ajena=True,
    )


def contar_uid(g: Game, uid: int) -> list[tuple[int, Zone]]:
    return [(p.indice, z) for p in g.state.jugadores for z in Zone
            for c in p.zona(z) if c.uid == uid]


class CartasAjenasBuscarDescartar(unittest.TestCase):
    def test_destino_implicito_ajeno_no_mueve_baraja_y_reanuda_una_vez(self):
        g = nueva()
        buscada = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        robables = [poner(g, "057", 0, Zone.CASTILLO),
                    poner(g, "058", 0, Zone.CASTILLO)]

        aplicar_programa(g, [
            {"v": "buscar", "params": {
                "n": 1, "castillo": "rival", "destino": "mano",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(g.elecciones), 1)
        self.assertFalse(g.state.log.of_type("robar"))
        self.assertIn(buscada, g.state.jugadores[1].castillo)

        g.aplicar(Action.elegir_cartas((buscada.uid,)))

        self.assertFalse(g.elecciones)
        self.assertIs(buscada.zona, Zone.CASTILLO)
        self.assertNotIn(buscada, g.state.jugadores[0].mano)
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(len(g.state.log.of_type("robar")), 1)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertIn(g.state.jugadores[0].mano[0], robables)

    def test_destino_implicito_con_seleccion_explicita_cierra_sin_error(self):
        g = nueva()
        buscada = poner(g, "053", 1, Zone.CASTILLO)
        resto = poner(g, "056", 1, Zone.CASTILLO)

        resultado = buscar_castillo(
            g, 0, 1, castillo="rival", seleccion=(buscada.uid,),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertIs(buscada.zona, Zone.CASTILLO)
        self.assertIs(resto.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 1)

    def test_mano_ajena_explicita_mueve_por_la_ruta_comun_sin_cambiar_owner(self):
        g = nueva()
        buscada = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)

        buscar_a_mano(g, buscada)

        self.assertIs(buscada.zona, Zone.MANO)
        self.assertIsNone(buscada.controller)
        self.assertEqual(buscada.owner, 1)
        self.assertIn(buscada, g.state.jugadores[0].mano)
        self.assertNotIn(buscada, g.state.jugadores[1].mano)
        self.assertIs(g.state.jugadores[0].find(buscada.uid), buscada)
        self.assertIsNone(g.state.jugadores[1].find(buscada.uid))
        self.assertEqual(contar_uid(g, buscada.uid), [(0, Zone.MANO)])
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 1)

    def test_autorizacion_explicita_se_conserva_al_elegir_origen_y_reanudar(self):
        g = nueva()
        en_castillo = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        # ECL-011 P5: un origen publico solo se ofrece si tiene candidata.
        poner(g, "056", 1, Zone.CEMENTERIO)
        own_draw = [poner(g, "057", 0, Zone.CASTILLO),
                    poner(g, "058", 0, Zone.CASTILLO)]

        aplicar_programa(g, [
            {"v": "buscar", "params": {
                "n": 1, "origenes": ("castillo_rival", "cementerio_rival"),
                "destino": "mano", "permitir_mano_ajena": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(g.elecciones[0].opciones,
                         ("castillo_rival", "cementerio_rival"))
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.elecciones[0].jugador_programa, 0)
        self.assertFalse(g.state.log.of_type("robar"))

        g.aplicar(Action.elegir_cartas((en_castillo.uid,)))

        self.assertIn(en_castillo, g.state.jugadores[0].mano)
        self.assertEqual(en_castillo.owner, 1)
        self.assertEqual(len(g.state.log.of_type("robar")), 1)
        self.assertIn(g.state.jugadores[0].mano[-1], own_draw)
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 1)

    def test_busqueda_filtrada_demuestra_y_la_no_filtrada_no_expone_identidad(self):
        g = nueva()
        aliado = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        aplicar_programa(g, [{"v": "buscar", "params": {
            "n": 1, "castillo": "rival", "destino": "mano",
            "filtro": lambda d, _ctx: d.tipo is CardType.ALIADO,
            "permitir_mano_ajena": True,
        }}], 0)
        g.aplicar(Action.elegir_cartas((aliado.uid,)))
        mostrar = g.state.log.of_type("mostrar_carta")
        self.assertTrue(any(e.datos.get("uid") == aliado.uid for e in mostrar))
        self.assertIn(aliado, g.state.jugadores[0].mano)

        h = nueva()
        oculta = poner(h, "053", 1, Zone.CASTILLO)
        poner(h, "056", 1, Zone.CASTILLO)
        aplicar_programa(h, [{"v": "buscar", "params": {
            "n": 1, "castillo": "rival", "destino": "mano",
            "permitir_mano_ajena": True,
        }}], 0)
        for vista in (h.eventos_publicos(), h.eventos_para(1)):
            self.assertNotIn(str(oculta.uid), repr(vista))
        h.aplicar(Action.elegir_cartas((oculta.uid,)))
        self.assertNotIn(str(oculta.uid), repr(h.eventos_publicos()))
        self.assertIn(str(oculta.uid), repr(h.eventos_para(0)))

    def test_prohibicion_de_mano_conserva_carta_y_cierra_castillo(self):
        g = nueva()
        fuente = poner(g, "266", 1, Zone.RESERVA_ORO)
        declaracion = _Declaracion(
            clave="restr:ajenas_bloquea_mano", texto="no puede poner en mano",
            objetivo="oponente", prohibe="poner_en_mano",
        )
        declaracion.alcance = "oponente"
        g.restricciones_declaradas.setdefault(fuente.def_id, []).append(declaracion)
        buscada = poner(g, "053", 1, Zone.CASTILLO)
        resto = poner(g, "056", 1, Zone.CASTILLO)

        aplicar_programa(g, [{"v": "buscar", "params": {
            "n": 1, "castillo": "rival", "destino": "mano",
            "permitir_mano_ajena": True,
        }}], 0)
        g.aplicar(Action.elegir_cartas((buscada.uid,)))

        self.assertIs(buscada.zona, Zone.CASTILLO)
        self.assertIs(resto.zona, Zone.CASTILLO)
        self.assertNotIn(buscada, g.state.jugadores[0].mano)
        self.assertEqual(len(g.state.log.of_type("busqueda_bloqueada")), 1)
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 1)

    def test_fallo_voluntario_en_castillo_rival_sigue_permitido(self):
        g = nueva()
        cartas = [poner(g, numero, 1, Zone.CASTILLO) for numero in ("053", "056")]
        buscar_castillo(g, 0, 2, castillo="rival")

        g.aplicar(Action.elegir_cartas(()))

        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 1)
        self.assertNotIn(str(cartas[0].uid), repr(g.eventos_publicos()))

    def test_ultima_carta_ajena_declara_derrota_y_corta_barajado_y_resto(self):
        g = nueva()
        ultima = poner(g, "053", 1, Zone.CASTILLO)
        own_draw = poner(g, "056", 0, Zone.CASTILLO)

        aplicar_programa(g, [
            {"v": "buscar", "params": {
                "n": 1, "castillo": "rival", "destino": "mano",
                "permitir_mano_ajena": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        g.aplicar(Action.elegir_cartas((ultima.uid,)))

        self.assertEqual(g.state.ganador, 0)
        self.assertIs(ultima.zona, Zone.MANO)
        self.assertEqual(ultima.owner, 1)
        self.assertEqual(contar_uid(g, ultima.uid), [(0, Zone.MANO)])
        self.assertEqual(len(g.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(g.state.log.of_type("robar")), 0)
        self.assertIs(own_draw.zona, Zone.CASTILLO)

    def test_movimiento_normal_posterior_a_mano_ajena_vuelve_al_dueno(self):
        g = nueva()
        buscada = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        buscar_a_mano(g, buscada)

        g.state.mover(buscada, Zone.CEMENTERIO, razon="prueba_movimiento_normal")

        self.assertIn(buscada, g.state.jugadores[1].cementerio)
        self.assertNotIn(buscada, g.state.jugadores[0].cementerio)
        self.assertEqual(buscada.owner, 1)
        self.assertIsNone(buscada.controller)
        self.assertEqual(contar_uid(g, buscada.uid), [(1, Zone.CEMENTERIO)])

    def test_excepcion_de_destinatario_se_restringe_a_la_mano(self):
        g = nueva()
        buscada = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        buscar_a_mano(g, buscada)
        antes = (tuple(tuple(c.uid for c in p.todas()) for p in g.state.jugadores),
                 len(g.state.log.events))

        with self.assertRaises(ErrorDeInvariante):
            g.state.mover(buscada, Zone.CEMENTERIO, destinatario_mano=0)

        despues = (tuple(tuple(c.uid for c in p.todas()) for p in g.state.jugadores),
                   len(g.state.log.events))
        self.assertEqual(despues, antes)

    def test_efecto_descarta_desde_mano_fisica_al_cementerio_del_dueno(self):
        g = nueva()
        ajena = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        buscar_a_mano(g, ajena)

        movidas = descartar(g, 0, 1)

        self.assertEqual(movidas, [ajena.uid])
        self.assertIn(ajena, g.state.jugadores[1].cementerio)
        self.assertEqual(g.state.log.of_type("carta_descartada")[-1].jugador, 0)
        self.assertEqual(g.state.log.of_type("carta_descartada")[-1].datos["origen"],
                         "efecto")
        self.assertEqual(contar_uid(g, ajena.uid), [(1, Zone.CEMENTERIO)])

    def test_coste_selecciona_y_descarta_carta_ajena_con_filtro_y_consulta_pura(self):
        g = nueva()
        oro = g.state.oro_de_prueba(0)
        satanas = poner(g, "009", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        buscar_a_mano(g, satanas)
        fuente = poner(g, "053", 0, Zone.LINEA_DEFENSA)
        coste = Coste(oro=1, accion="descartar", n=1, filtro="aliado",
                      seleccion=(satanas.uid,))
        antes = (tuple(tuple(c.uid for c in p.todas()) for p in g.state.jugadores),
                 len(g.state.log.events), g.rng.getstate(),
                 g.state.rng.getstate())

        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        actual = (tuple(tuple(c.uid for c in p.todas()) for p in g.state.jugadores),
                  len(g.state.log.events), g.rng.getstate(),
                  g.state.rng.getstate())
        self.assertEqual(actual, antes)
        pagado = pagar_accion(g, 0, coste, fuente=fuente)

        self.assertEqual(pagado.cartas, [satanas.uid])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIn(satanas, g.state.jugadores[1].cementerio)
        evento = g.state.log.of_type("carta_descartada")[-1]
        self.assertEqual(evento.jugador, 0)
        self.assertEqual(evento.datos["origen"], "coste")
        self.assertEqual(evento.datos["fuente_uid"], fuente.uid)
        self.assertIs(DB.get(fuente.def_id).tipo, CardType.ALIADO)
        self.assertEqual(evento.datos["fuente_tipo"], DB.get(fuente.def_id).tipo.value)
        self.assertEqual(contar_uid(g, satanas.uid), [(1, Zone.CEMENTERIO)])

    def test_coste_insuficiente_de_carta_ajena_no_cobra_oro_ni_mueve_parcialmente(self):
        g = nueva()
        oro = g.state.oro_de_prueba(0)
        ajena = poner(g, "053", 1, Zone.CASTILLO)
        poner(g, "056", 1, Zone.CASTILLO)
        buscar_a_mano(g, ajena)
        coste = Coste(oro=1, accion="descartar", n=2,
                      seleccion=(ajena.uid,))
        antes = (tuple(tuple(c.uid for c in p.todas()) for p in g.state.jugadores),
                 len(g.state.log.events), g.rng.getstate(),
                 g.state.rng.getstate())

        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)

        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(ajena.zona, Zone.MANO)
        despues = (tuple(tuple(c.uid for c in p.todas()) for p in g.state.jugadores),
                   len(g.state.log.events), g.rng.getstate(),
                   g.state.rng.getstate())
        self.assertEqual(despues, antes)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_mano_mixta_y_limite_descartan_exceso_exactamente(self):
        g = nueva()
        propias = [poner(g, "009", 0, Zone.MANO) for _ in range(7)]
        ajenas = [poner(g, numero, 1, Zone.CASTILLO)
                  for numero in ("053", "056", "057")]
        poner(g, "058", 1, Zone.CASTILLO)
        for carta in ajenas:
            buscar_a_mano(g, carta)
        self.assertEqual(len(g.state.jugadores[0].mano), 10)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DESCARTE_POR_LIMITE
        antes_eventos = len(g.state.log.of_type("carta_descartada"))

        g.aplicar(Action.descartar((ajenas[1].uid, ajenas[2].uid)))

        self.assertEqual(len(g.state.jugadores[0].mano), 8)
        self.assertTrue(all(c.zona is Zone.MANO for c in propias))
        self.assertEqual(ajenas[0].zona, Zone.MANO)
        self.assertEqual(ajenas[1].zona, Zone.CEMENTERIO)
        self.assertEqual(ajenas[2].zona, Zone.CEMENTERIO)
        self.assertIn(ajenas[1], g.state.jugadores[1].cementerio)
        self.assertIn(ajenas[2], g.state.jugadores[1].cementerio)
        nuevos = g.state.log.of_type("carta_descartada")[antes_eventos:]
        self.assertEqual(len(nuevos), 1)
        self.assertEqual(nuevos[0].jugador, 0)
        self.assertEqual(nuevos[0].datos["origen"], "exceso_mano")
        self.assertEqual(contar_uid(g, ajenas[1].uid), [(1, Zone.CEMENTERIO)])
        self.assertEqual(contar_uid(g, ajenas[2].uid), [(1, Zone.CEMENTERIO)])

    def test_mano_exclusivamente_ajena_reduce_exceso_hasta_limite(self):
        g = nueva()
        ajenas = [poner(g, numero, 1, Zone.CASTILLO)
                  for numero in ("053", "056", "057", "058", "059",
                                 "060", "061", "062", "063")]
        poner(g, "064", 1, Zone.CASTILLO)
        for carta in ajenas:
            buscar_a_mano(g, carta)
        self.assertEqual(len(g.state.jugadores[0].mano), 9)
        self.assertTrue(all(c.owner == 1 and c.controller is None for c in ajenas))
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DESCARTE_POR_LIMITE

        g.aplicar(Action.descartar((ajenas[-1].uid,)))

        self.assertEqual(len(g.state.jugadores[0].mano), 8)
        self.assertEqual(ajenas[-1].zona, Zone.CEMENTERIO)
        self.assertIn(ajenas[-1], g.state.jugadores[1].cementerio)
        self.assertTrue(all(c.zona is Zone.MANO for c in ajenas[:-1]))
        self.assertEqual(contar_uid(g, ajenas[-1].uid), [(1, Zone.CEMENTERIO)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
