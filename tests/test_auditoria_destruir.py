"""Auditoria reglamentaria del verbo genérico Destruir y sus rutas."""

from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.costes import Coste, CosteNoPagable, puede_pagar_accion, pagar_accion
from myl.engine.efectos import destruir, destruir_en
from myl.engine.triggers import Disparador
from myl.engine.timing import TP


DB = CardDb.load()
ZONAS_DESTRUIBLES = (
    Zone.LINEA_DEFENSA,
    Zone.LINEA_ATAQUE,
    Zone.LINEA_APOYO,
    Zone.RESERVA_ORO,
    Zone.ORO_PAGADO,
)


def nueva(seed: int = 7301) -> Game:
    # Pool ANTERIOR a F4 D.COSTE: el fixture mide el barrido de destruccion y
    # la derrota, no la composicion de mazos. Congelar el pool lo mantiene
    # determinista tras el cambio de `construir_mazo` (objetivo 5).
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A", excluir_pendientes=True),
         construir_mazo(DB, seed=seed + 1, nombre="B",
                        excluir_pendientes=True)],
        DB, seed=seed * 13, nombres=("A", "B"),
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
    clave = numero.lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == clave)


def por_tipo(tipo: CardType, *, indestructible: bool | None = None):
    candidatos = DB.by_type(tipo)
    if indestructible is not None:
        from myl.engine.keywords import KW_INDESTRUCTIBLE
        candidatos = [d for d in candidatos
                      if bool(d.texto_flags & KW_INDESTRUCTIBLE) is indestructible]
    return candidatos[0]


def en_zona(g: Game, dueno: int, zona: Zone, *, numero: str | None = None,
            controlador: int | None = None) -> CardInst:
    if numero is not None:
        d = por_numero(numero)
    elif zona in (Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        d = por_tipo(CardType.ORO)
    elif zona is Zone.LINEA_APOYO:
        d = por_tipo(CardType.TOTEM)
    elif zona is Zone.LINEA_ATAQUE:
        d = por_tipo(CardType.ALIADO)
    else:
        d = por_tipo(CardType.ALIADO)
    ctrl = (dueno if zona.en_juego else None) if controlador is None else controlador
    c = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=dueno,
        controller=ctrl, zona=zona, texto_flags=d.texto_flags,
    )
    tenedor = ctrl if zona.en_juego and ctrl is not None else dueno
    g.state.jugadores[tenedor].zona(zona).append(c)
    return c


def equipar_prueba(g: Game, *, dueno_portador: int = 0,
                   dueno_arma: int = 0) -> tuple[CardInst, CardInst]:
    portador = en_zona(g, dueno_portador, Zone.LINEA_DEFENSA, controlador=0)
    arma = en_zona(g, dueno_arma, Zone.LINEA_APOYO, numero="0172",
                   controlador=0)
    portador.armas.append(arma.uid)
    return portador, arma


def uids(zona) -> list[int]:
    return [c.uid for c in zona]


def total_uids(g: Game) -> list[int]:
    return [c.uid for j in g.state.jugadores for c in j.todas()]


class AuditoriaDestruir(unittest.TestCase):
    def test_destruir_desde_las_cinco_zonas_en_juego(self) -> None:
        g = nueva()
        objetivos = [en_zona(g, 0, z) for z in ZONAS_DESTRUIBLES]
        antes = total_uids(g)
        for carta in objetivos:
            with self.subTest(zona=carta.zona):
                self.assertTrue(g.destruir(carta))
                self.assertIs(carta.zona, Zone.CEMENTERIO)
                self.assertIsNone(carta.controller)
                self.assertIn(carta, g.state.jugadores[carta.owner].cementerio)
        self.assertCountEqual(total_uids(g), antes)
        self.assertEqual(len(total_uids(g)), len(set(total_uids(g))))

    def test_destruir_rechaza_fuera_de_juego(self) -> None:
        g = nueva()
        objetivos = [
            en_zona(g, 0, z)
            for z in (Zone.MANO, Zone.CASTILLO, Zone.CEMENTERIO, Zone.DESTIERRO)
        ]
        antes = [c.zona for c in objetivos]
        for carta in objetivos:
            with self.subTest(zona=carta.zona):
                self.assertFalse(g.destruir(carta))
        self.assertEqual([c.zona for c in objetivos], antes)

    def test_control_rival_termina_en_cementerio_del_dueno_sin_controlador(self) -> None:
        g = nueva()
        carta = en_zona(g, 0, Zone.LINEA_DEFENSA, controlador=1)
        self.assertTrue(g.destruir(carta))
        self.assertIn(carta, g.state.jugadores[0].cementerio)
        self.assertNotIn(carta, g.state.jugadores[1].cementerio)
        self.assertIsNone(carta.controller)

    def test_indestructible_sigue_siendo_objetivo_legal_de_un_efecto(self) -> None:
        g = nueva()
        ind = en_zona(g, 0, Zone.LINEA_DEFENSA,
                      numero=por_tipo(CardType.ALIADO, indestructible=True).numero)
        normal = en_zona(g, 0, Zone.LINEA_DEFENSA,
                         numero=por_tipo(CardType.ALIADO, indestructible=False).numero)
        destruir(g, 0, n=1, a="propio")
        self.assertEqual(len(g.elecciones), 1)
        self.assertIn(ind.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas([ind.uid]))
        self.assertIs(ind.zona, Zone.LINEA_DEFENSA)
        self.assertIs(normal.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(
            e.tipo == "destruccion_prevenida"
            and e.datos.get("carta") == ind.uid
            and e.datos.get("motivo") == "indestructible"
            for e in g.state.log.events
        ))

    def test_coste_destruir_no_toma_mano_y_zona_expresa_se_valida(self) -> None:
        g = nueva()
        p = g.state.jugadores[0]
        # El Oro inicial es un candidato legítimo; se retira para aislar Mano.
        for carta in list(p.reserva_oro):
            g.state.mover(carta, Zone.CEMENTERIO, razon="preparar_prueba")
        en_mano = en_zona(g, 0, Zone.MANO)
        implicito = Coste(accion="destruir", n=1)
        puede, motivo = puede_pagar_accion(g, 0, implicito)
        self.assertFalse(puede, motivo)
        explicito = Coste(accion="destruir", n=1, zona=Zone.MANO)
        puede, motivo = puede_pagar_accion(g, 0, explicito)
        self.assertFalse(puede, motivo)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, implicito)
        self.assertIs(en_mano.zona, Zone.MANO)

    def test_coste_impagable_por_indestructible_impresa_o_aura_es_puro(self) -> None:
        g = nueva()
        p = g.state.jugadores[0]
        ind = en_zona(g, 0, Zone.LINEA_DEFENSA,
                      numero=por_tipo(CardType.ALIADO, indestructible=True).numero)
        enoc = en_zona(g, 0, Zone.ORO_PAGADO, numero="0045")
        aliado = en_zona(g, 0, Zone.LINEA_DEFENSA,
                         numero=por_tipo(CardType.ALIADO, indestructible=False).numero)
        self.assertTrue(g.es_indestructible(ind))
        self.assertTrue(g.es_indestructible(aliado))
        for oro in list(p.reserva_oro):
            g.state.mover(oro, Zone.CEMENTERIO, razon="aislar_recursos")
        # El Oro Pagado que otorga el aura sigue siendo el único recurso
        # destruible; los dos Aliados protegidos no completan un coste de 2.
        puede, motivo = puede_pagar_accion(
            g, 0, Coste(accion="destruir", n=2),
        )
        self.assertFalse(puede, motivo)
        usos = dict(aliado.habilidades_usadas)
        reserva_antes = uids(p.reserva_oro)
        pagado_antes = uids(p.oro_pagado)
        coste_impreso = Coste(oro=1, accion="destruir", n=1,
                              seleccion=(ind.uid,))
        self.assertFalse(puede_pagar_accion(g, 0, coste_impreso)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste_impreso)
        coste_aura = Coste(oro=1, accion="destruir", n=1,
                           seleccion=(aliado.uid,))
        self.assertFalse(puede_pagar_accion(g, 0, coste_aura)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste_aura)
        self.assertEqual(uids(p.reserva_oro), reserva_antes)
        self.assertEqual(uids(p.oro_pagado), pagado_antes)
        self.assertEqual(aliado.habilidades_usadas, usos)
        self.assertIs(enoc.zona, Zone.ORO_PAGADO)

    def test_coste_con_varias_candidatas_exige_seleccion_y_usa_uid_elegido(self) -> None:
        g = nueva()
        primera = en_zona(g, 0, Zone.LINEA_DEFENSA)
        elegida = en_zona(g, 0, Zone.LINEA_ATAQUE)
        antes_log = len(g.state.log.events)
        antes_uids = total_uids(g)
        with self.assertRaisesRegex(CosteNoPagable, "selecci[oó]n"):
            pagar_accion(g, 0, Coste(accion="destruir", n=1))
        self.assertEqual(total_uids(g), antes_uids)
        self.assertEqual(len(g.state.log.events), antes_log)

        coste = Coste(accion="destruir", n=1, seleccion=(elegida.uid,))
        puede, motivo = puede_pagar_accion(g, 0, coste)
        self.assertTrue(puede, motivo)
        with patch("myl.engine.rng.Rng.choice",
                   side_effect=AssertionError("destruir coste no usa azar")):
            pago = pagar_accion(g, 0, coste)
        self.assertEqual(pago.cartas, [elegida.uid])
        self.assertIs(elegida.zona, Zone.CEMENTERIO)
        self.assertIs(primera.zona, Zone.LINEA_DEFENSA)

    def test_coste_seleccionado_no_puede_pagar_dos_veces_un_arrastre(self) -> None:
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA)
        arma = en_zona(g, 0, Zone.LINEA_APOYO, numero="0172")
        portador.armas.append(arma.uid)
        p = g.state.jugadores[0]
        reserva_antes = uids(p.reserva_oro)
        pagado_antes = uids(p.oro_pagado)
        coste = Coste(oro=1, accion="destruir", n=2,
                      seleccion=(portador.uid, arma.uid))
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        antes = total_uids(g)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(total_uids(g), antes)
        self.assertEqual(uids(p.reserva_oro), reserva_antes)
        self.assertEqual(uids(p.oro_pagado), pagado_antes)
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_pagabilidad_sin_seleccion_requiere_recursos_compatibles(self) -> None:
        """Regresión: cuatro candidatas ligadas no implican coste 3 pagable."""
        g = nueva()
        for oro in list(g.state.jugadores[0].reserva_oro):
            g.state.mover(oro, Zone.CEMENTERIO, razon="preparar_prueba")
        equipar_prueba(g)
        equipar_prueba(g)

        puede, motivo = puede_pagar_accion(
            g, 0, Coste(accion="destruir", n=3),
        )
        self.assertFalse(puede, motivo)

        puede, motivo = puede_pagar_accion(
            g, 0, Coste(accion="destruir", n=2),
        )
        self.assertTrue(puede, motivo)
        antes_uids = total_uids(g)
        antes_log = len(g.state.log.events)
        with self.assertRaisesRegex(CosteNoPagable, "selecci[oó]n"):
            pagar_accion(g, 0, Coste(accion="destruir", n=2))
        self.assertEqual(total_uids(g), antes_uids)
        self.assertEqual(len(g.state.log.events), antes_log)

        en_zona(g, 0, Zone.LINEA_DEFENSA)
        puede, motivo = puede_pagar_accion(
            g, 0, Coste(accion="destruir", n=3),
        )
        self.assertTrue(puede, motivo)
        puede, motivo = puede_pagar_accion(
            g, 0, Coste(accion="destruir", n=4),
        )
        self.assertFalse(puede, motivo)

    def test_coste_puede_usar_armas_sin_destruir_el_portador(self) -> None:
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA)
        arma_a = en_zona(g, 0, Zone.LINEA_APOYO, numero="0172")
        arma_b = en_zona(g, 0, Zone.LINEA_APOYO, numero="0172")
        portador.armas.extend((arma_a.uid, arma_b.uid))
        coste = Coste(accion="destruir", n=2,
                      seleccion=(arma_a.uid, arma_b.uid))

        puede, motivo = puede_pagar_accion(g, 0, coste)
        self.assertTrue(puede, motivo)
        pago = pagar_accion(g, 0, coste)
        self.assertCountEqual(pago.cartas, [arma_a.uid, arma_b.uid])
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma_a.zona, Zone.CEMENTERIO)
        self.assertIs(arma_b.zona, Zone.CEMENTERIO)

    def test_coste_destruir_usa_controlador_aunque_arma_tenga_otro_dueno(self) -> None:
        g = nueva()
        portador, arma = equipar_prueba(g, dueno_portador=0, dueno_arma=1)
        coste = Coste(accion="destruir", n=1, seleccion=(arma.uid,))

        puede, motivo = puede_pagar_accion(g, 0, coste)
        self.assertTrue(puede, motivo)
        pago = pagar_accion(g, 0, coste)
        self.assertEqual(pago.cartas, [arma.uid])
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[1].cementerio)
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)

    def test_consultar_pagabilidad_es_repetible_y_no_muta_estado_ni_rng(self) -> None:
        g = nueva()
        equipar_prueba(g)
        equipar_prueba(g)
        jugador = g.state.jugadores[0]
        jugador.oro_virtual = 2
        coste = Coste(oro=1, accion="destruir", n=2)
        oro_antes = (
            uids(jugador.reserva_oro), uids(jugador.oro_pagado),
            jugador.oro_virtual,
        )
        zonas_antes = [
            (j.indice, zona, tuple(c.uid for c in j.zona(zona)))
            for j in g.state.jugadores for zona in Zone
        ]
        eventos_antes = [
            (e.tipo, e.jugador, dict(e.datos)) for e in g.state.log.events
        ]
        elecciones_antes = len(g.elecciones)
        rng_antes = g.rng.getstate()

        resultados = [puede_pagar_accion(g, 0, coste) for _ in range(5)]

        self.assertTrue(all(puede for puede, _ in resultados), resultados)
        self.assertEqual(zonas_antes, [
            (j.indice, zona, tuple(c.uid for c in j.zona(zona)))
            for j in g.state.jugadores for zona in Zone
        ])
        self.assertEqual(eventos_antes, [
            (e.tipo, e.jugador, dict(e.datos)) for e in g.state.log.events
        ])
        self.assertEqual(len(g.elecciones), elecciones_antes)
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertEqual(oro_antes, (
            uids(jugador.reserva_oro), uids(jugador.oro_pagado),
            jugador.oro_virtual,
        ))

    def test_candidata_movida_a_mano_antes_de_resolver_no_se_destruye(self) -> None:
        g = nueva()
        elegida = en_zona(g, 0, Zone.LINEA_DEFENSA)
        reserva = en_zona(g, 0, Zone.LINEA_APOYO)
        destruir(g, 0, n=1, a="propio")
        self.assertEqual(len(g.elecciones), 1)
        g.state.mover(elegida, Zone.MANO, razon="candidata_movida_antes_de_resolver")
        g.aplicar(Action.elegir_cartas([elegida.uid]))
        self.assertIs(elegida.zona, Zone.MANO)
        self.assertIs(reserva.zona, Zone.LINEA_APOYO)

    def test_cantidades_cero_negativas_y_mas_objetivos_disponibles(self) -> None:
        g = nueva()
        objetivo = en_zona(g, 0, Zone.LINEA_DEFENSA)
        antes_log = len(g.state.log.events)
        antes_uids = total_uids(g)
        with patch("myl.engine.rng.Rng.choice",
                   side_effect=AssertionError("RNG inesperado")):
            self.assertEqual(destruir(g, 0, n=0, a="propio", al_azar=True), [])
            self.assertEqual(
                destruir_en(g, 0, a="propio", n=0), []
            )
        self.assertFalse(g.elecciones)
        self.assertEqual(total_uids(g), antes_uids)
        self.assertEqual(len(g.state.log.events), antes_log)
        with self.assertRaises(ValueError):
            destruir(g, 0, n=-1, a="propio")
        with self.assertRaises(ValueError):
            destruir_en(g, 0, a="propio", n=-1)
        self.assertEqual(len(g.state.log.events), antes_log)
        with self.assertRaises(ValueError):
            puede_pagar_accion(g, 0, Coste(accion="destruir", n=-1))
        with self.assertRaises(ValueError):
            pagar_accion(g, 0, Coste(accion="destruir", n=-1))
        self.assertEqual(len(g.state.log.events), antes_log)
        with patch("myl.engine.rng.Rng.choice",
                   side_effect=AssertionError("coste 0 no usa azar")):
            self.assertTrue(
                puede_pagar_accion(g, 0, Coste(oro=1, accion="destruir", n=0))[0]
            )
            coste_vacio = pagar_accion(g, 0, Coste(accion="destruir", n=0))
        self.assertEqual(coste_vacio.cartas, [])
        self.assertFalse(g.elecciones)
        destruidas = destruir(g, 0, n=3, a="propio",
                              filtro=lambda d, _ctx: d.id == objetivo.def_id)
        self.assertEqual(destruidas, [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    def test_fuente_del_efecto_se_conserva_para_inmunidad_paraguas(self) -> None:
        g = nueva()
        fuente_def = next(d for d in DB.by_type(CardType.ALIADO)
                          if d.coste_oro == 1)
        fuente = en_zona(g, 0, Zone.LINEA_DEFENSA, numero=fuente_def.numero)
        azufre = en_zona(g, 1, Zone.LINEA_APOYO, numero="0174")
        resultado = destruir(
            g, 0, n=1, a="rival",
            filtro=lambda d, _ctx: d.id == azufre.def_id,
            fuente=fuente,
        )
        self.assertEqual(resultado, [])
        self.assertIs(azufre.zona, Zone.LINEA_APOYO)
        self.assertTrue(any(
            e.tipo == "destruccion_prevenida"
            and e.datos.get("carta") == azufre.uid
            and e.datos.get("motivo") == "inmunidad"
            and e.datos.get("fuente") == fuente.uid
            for e in g.state.log.events
        ))

    def test_barrido_mixto_respeta_indestructible(self) -> None:
        g = nueva()
        normal = en_zona(g, 0, Zone.LINEA_DEFENSA,
                         numero=por_tipo(CardType.ALIADO, indestructible=False).numero)
        ind = en_zona(g, 1, Zone.LINEA_DEFENSA,
                      numero=por_tipo(CardType.ALIADO, indestructible=True).numero)
        resultado = destruir_en(
            g, 0, a="todos", filtro=lambda d, _ctx: d.tipo is CardType.ALIADO,
        )
        self.assertIn(normal.uid, resultado)
        self.assertNotIn(ind.uid, resultado)
        self.assertIs(normal.zona, Zone.CEMENTERIO)
        self.assertIs(ind.zona, Zone.LINEA_DEFENSA)

    def test_arrastre_respeta_dueno_y_notifica_salida_sin_destruir_arma(self) -> None:
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA, controlador=0)
        arma = en_zona(g, 1, Zone.LINEA_APOYO, numero="0172", controlador=0)
        portador.armas.append(arma.uid)
        g.registrar_habilidades_de(arma)
        antes = total_uids(g)
        castle_p0_antes = len(g.state.jugadores[0].castillo)
        castle_p1_antes = len(g.state.jugadores[1].castillo)
        self.assertTrue(g.destruir(portador))
        self.assertIs(portador.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[1].cementerio)
        self.assertIsNone(arma.controller)
        salidas = [e for e in g.state.log.events
                   if e.tipo == "salida_dispara" and e.datos.get("carta") == arma.uid]
        self.assertEqual(len(salidas), 1)
        # ECL-015 Q2 (CP-056): la salida la controla quien controlaba Garras
        # (P0); «tu oponente» es P1, el dueno de la carta.
        self.assertEqual(len(g.state.jugadores[0].castillo), castle_p0_antes)
        self.assertEqual(len(g.state.jugadores[1].castillo), castle_p1_antes - 2)
        self.assertFalse(any(
            e.tipo == "carta_destruida" and e.datos.get("carta") == arma.uid
            for e in g.state.log.events
        ))
        self.assertCountEqual(total_uids(g), antes)
        self.assertEqual(len(total_uids(g)), len(set(total_uids(g))))

    def test_carcosa_dispara_salida_automaticamente_en_las_tres_rutas(self) -> None:
        rutas = ("game", "efecto", "destruir_en")
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                g = nueva(257 + len(ruta))
                castillo_propietario = uids(g.state.jugadores[0].castillo)
                castillo_rival = uids(g.state.jugadores[1].castillo)
                carcosa = en_zona(g, 0, Zone.LINEA_APOYO, numero="0257")
                antes = total_uids(g)
                self.assertEqual(g.registrar_habilidades_de(carcosa), 4)  # F4: etb, 2 comienzo_turno, salida
                if ruta == "game":
                    self.assertTrue(g.destruir(carcosa))
                elif ruta == "efecto":
                    destruir(g, 0, n=1, a="propio",
                             filtro=lambda d, _ctx: d.id == carcosa.def_id)
                else:
                    destruir_en(g, 0, a="propio",
                                filtro=lambda d, _ctx: d.id == carcosa.def_id)
                eventos = [e for e in g.state.log.events
                           if e.tipo == "salida_dispara"
                           and e.datos.get("carta") == carcosa.uid]
                self.assertEqual(len(eventos), 1)
                self.assertFalse(eventos[0].datos["suprimida"])
                self.assertIs(carcosa.zona, Zone.CEMENTERIO)
                self.assertEqual(
                    uids(g.state.jugadores[0].castillo), castillo_propietario,
                )
                self.assertEqual(
                    uids(g.state.jugadores[1].castillo), castillo_rival[4:],
                )
                self.assertEqual(
                    uids(g.state.jugadores[1].cementerio)[-4:], castillo_rival[:4],
                )
                self.assertCountEqual(total_uids(g), antes)
                self.assertEqual(len(total_uids(g)), len(set(total_uids(g))))

    def test_destruccion_prevenida_no_notifica_salida(self) -> None:
        from myl.engine.keywords import KW_INDESTRUCTIBLE
        g = nueva()
        ind = en_zona(
            g, 0, Zone.LINEA_DEFENSA,
            numero=por_tipo(CardType.ALIADO, indestructible=True).numero,
        )
        g.registro.registrar(ind.uid, Disparador(
            evento="salida", clave="test:salida", verbos=[],
        ))
        self.assertTrue(ind.texto_flags & KW_INDESTRUCTIBLE)
        self.assertFalse(g.destruir(ind))
        self.assertFalse(any(
            e.tipo == "salida_dispara" and e.datos.get("carta") == ind.uid
            for e in g.state.log.events
        ))

    def test_combate_notifica_una_salida_y_conserva_diferencia_de_fuerza(self) -> None:
        g = nueva()
        from myl.engine.keywords import KW_INDESTRUCTIBLE
        atacante_def = next(d for d in DB.by_type(CardType.ALIADO)
                            if d.fuerza is not None and d.fuerza >= 4
                            and not d.texto_flags & KW_INDESTRUCTIBLE)
        atacante = en_zona(g, 0, Zone.LINEA_ATAQUE, numero=atacante_def.numero)
        bloqueador_def = next(d for d in DB.by_type(CardType.ALIADO)
                              if d.fuerza is not None and 1 <= d.fuerza < atacante_def.fuerza
                              and not d.texto_flags & KW_INDESTRUCTIBLE)
        bloqueador = en_zona(g, 1, Zone.LINEA_DEFENSA, numero=bloqueador_def.numero)
        g.registro.registrar(bloqueador.uid, Disparador(
            evento="salida", clave="test:salida_combate", verbos=[],
        ))
        g.atacantes = [atacante.uid]
        g.bloqueos = {bloqueador.uid: atacante.uid}
        f_a = g.fuerza_efectiva(atacante)
        f_b = g.fuerza_efectiva(bloqueador)
        castle_antes = len(g.state.jugadores[1].castillo)
        antes = total_uids(g)
        g._asignar_dano()
        self.assertIs(bloqueador.zona, Zone.CEMENTERIO)
        self.assertIs(atacante.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(len(g.state.jugadores[1].castillo), castle_antes - (f_a - f_b))
        self.assertCountEqual(total_uids(g), antes)
        salidas = [e for e in g.state.log.events
                   if e.tipo == "salida_dispara"
                   and e.datos.get("carta") == bloqueador.uid]
        self.assertEqual(len(salidas), 1)

    def test_barrido_completa_todos_los_movimientos_antes_de_salidas_y_corta_tras_derrota(self) -> None:
        from myl.engine.efectos import aplicar_programa
        g = nueva(992)
        p0, p1 = g.state.jugadores
        # El efecto de Carcosa vacía el Castillo de P0 y determina la partida.
        for carta in list(p0.castillo)[4:]:
            g.state.mover(carta, Zone.MANO, razon="preparar_derrota")
        carcosa = en_zona(g, 1, Zone.LINEA_APOYO, numero="0257")
        otra = en_zona(g, 1, Zone.LINEA_DEFENSA,
                       numero=por_tipo(CardType.ALIADO, indestructible=False).numero)
        g.registrar_habilidades_de(carcosa)
        antes = total_uids(g)
        vistas_al_notificar: list[tuple[Zone, Zone]] = []
        dispatch_original = g._preparar_salidas_lote

        def observar(items):
            if any(it["inst"].uid == carcosa.uid for it in items):
                vistas_al_notificar.append((carcosa.zona, otra.zona))
            return dispatch_original(items)

        g._preparar_salidas_lote = observar
        mano_p1_antes = uids(p1.mano)
        res = aplicar_programa(g, [
            {"op": "destruir_en", "params": {
                "a": "rival",
                "filtro": lambda d, _ctx: d.id in {carcosa.def_id, otra.def_id},
            }},
            {"v": "robar", "params": {"n": 1, "a": "propio"}},
        ], 0)
        self.assertIsNotNone(g.state.ganador)
        self.assertEqual(g.state.ganador, 1)
        self.assertEqual(vistas_al_notificar, [(Zone.CEMENTERIO, Zone.CEMENTERIO)])
        self.assertIs(carcosa.zona, Zone.CEMENTERIO)
        self.assertIs(otra.zona, Zone.CEMENTERIO)
        self.assertEqual(uids(p1.mano), mano_p1_antes)
        self.assertFalse(any(e.tipo == "robo" and e.jugador == 1
                             for e in g.state.log.events))
        self.assertEqual(
            set(res["hechos"][0].get("destruir_en", [])),
            {carcosa.uid, otra.uid},
        )
        self.assertCountEqual(total_uids(g), antes)



class DestruirCartaPuntual(unittest.TestCase):
    """F1 etapa 3: `destruir(carta=UID)` reutiliza `Game.destruir_varias`."""

    def test_destruye_solo_la_carta_y_no_abre_eleccion(self):
        g = nueva(7390)
        a = en_zona(g, 1, Zone.LINEA_DEFENSA)
        b = en_zona(g, 1, Zone.LINEA_DEFENSA)
        self.assertEqual(destruir(g, 0, carta=a.uid), [a.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)

    def test_respeta_indestructible_inmunidad_y_notifica_la_prevencion(self):
        from myl.engine.keywords import KW_INDESTRUCTIBLE
        g = nueva(7391)
        a = en_zona(g, 1, Zone.LINEA_DEFENSA)
        a.texto_flags |= KW_INDESTRUCTIBLE
        self.assertEqual(destruir(g, 0, carta=a.uid), [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.state.log.of_type("destruccion_prevenida"))

    def test_alcance_a_filtro_zona_y_carta_jugandose(self):
        g = nueva(7392)
        propia = en_zona(g, 0, Zone.LINEA_DEFENSA)
        rival = en_zona(g, 1, Zone.LINEA_DEFENSA)
        cementerio = en_zona(g, 1, Zone.CEMENTERIO)
        self.assertEqual(destruir(g, 0, carta=propia.uid), [])      # a="rival"
        self.assertEqual(destruir(g, 0, carta=cementerio.uid), [])  # no es mesa
        self.assertEqual(destruir(g, 0, carta=rival.uid,
                                  filtro=lambda d, _c: False), [])
        rival.jugandose = True
        self.assertEqual(destruir(g, 0, carta=rival.uid), [])
        rival.jugandose = False
        self.assertEqual(destruir(g, 0, carta=rival.uid), [rival.uid])

    def test_n_distinto_de_uno_se_rechaza(self):
        g = nueva(7393)
        a = en_zona(g, 1, Zone.LINEA_DEFENSA)
        with self.assertRaises(ValueError):
            destruir(g, 0, n=2, carta=a.uid)
        self.assertEqual(destruir(g, 0, n=0, carta=a.uid), [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main(verbosity=2)
