"""F4 (#105) Conocimiento Prohibido: «Exhumar. Busca un Talismán en tu
Castillo de coste 3 o menos y un Talismán en el Castillo oponente. Juega uno
sin pagar su coste y Destierra el otro.»

Un test por cláusula:

* entrada del catálogo con el texto EXACTO de la base y Exhumar impreso;
* el modo de juego se declara en el Paso A (`modos_declaracion` + `elige 1`) y
  solo se ofrecen los lados que tienen candidata;
* la búsqueda propia filtra Talismán de coste 3 o menos (el filtro rechaza
  coste 4) y la oponente busca un Talismán de cualquier coste;
* se juega el Talismán elegido SIN pagar su coste impreso (coste 0), tanto si
  es el propio como si es el del oponente (resuelve bajo el controlador);
* el otro Talismán se Destierra;
* si solo hay un lado, se juega el único encontrado y no se Destierra nada;
  sin candidatas en ninguno de los dos lados la carta no se puede jugar;
* el Talismán jugado gratis paga los recargos B2 vigentes (coste adicional);
* Exhumar permite jugarla desde el Cementerio y, tras resolver, va al
  Destierro.

Interpretación de IA (EDE), no ruling oficial. AMB-124.
"""

from __future__ import annotations

import os
import sys
import unittest
from dataclasses import replace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de, entrada_de,
    definicion_libre, eventos, neutralizar, partida, relleno,
)

from myl.engine import condiciones as COND  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.filtros import Contexto, filtro_por_nombre  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
CONOCIMIENTO = 105

MODO_PROPIO = "jugar_propio"
MODO_RIVAL = "jugar_rival"

#: Resolución inerte del Talismán que se juega (fixture del motor).
RESOLUCION_FIXTURE = {
    "objetivos_declaracion": [],
    "programa": [{"v": "generar_oro", "params": {"n": 1}}],
}


def talisman_jugable(g, coste):
    """Definición de Talismán de ese coste con una resolución inerte."""
    d = definicion_libre(g, CardType.TALISMAN, coste=coste)
    neutralizar(g, d)
    g.habilidades[d.id] = {
        "nombre": d.nombre,
        "texto": "",
        "resolucion_talisman": dict(RESOLUCION_FIXTURE),
        "completo": False,
        "completo_carta": False,
    }
    return d


def montar(seed=10500):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 4)
    relleno(g, P1, Zone.CASTILLO, 4)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def escena(seed, *, propio=True, rival=True, surcharge=False):
    """#105 en la Mano, 4 Oros de prueba y Talismanes en los Castillos."""
    g = montar(seed)
    p = colocar(g, P0, talisman_jugable(g, 3).numero, Zone.CASTILLO) \
        if propio else None
    r = colocar(g, P1, talisman_jugable(g, 1).numero, Zone.CASTILLO) \
        if rival else None
    if p is not None and surcharge:
        p.coste_adicional = 1
    c = colocar(g, P0, CONOCIMIENTO, Zone.MANO)
    for _ in range(4):
        g.state.oro_de_prueba(P0)
    return g, c, p, r


def pagos(g, uid):
    return [e.datos for e in eventos(g, "coste_pagado")
            if e.datos.get("carta") == uid]


def jugada(g, uid):
    return next(e.datos for e in eventos(g, "carta_jugada")
                if e.datos.get("carta") == uid)


class ConocimientoProhibido105(PlantillaCartas):
    # ------------------------------------------------------------------
    # Catálogo y palabra clave
    # ------------------------------------------------------------------
    def test_c105_entrada_del_catalogo(self):
        e = self.assert_entrada(CONOCIMIENTO, completo_carta=True)
        self.assertEqual(e["texto"], def_de(CONOCIMIENTO).habilidad)
        self.assertTrue(e["texto"].startswith("Exhumar."))
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        modos = {m["id"]: m for m in res["modos_declaracion"]}
        self.assertEqual(set(modos), {MODO_PROPIO, MODO_RIVAL})
        # El modo propio exige un Talismán de coste 3 o menos en tu Castillo.
        cond = modos[MODO_PROPIO]["condicion"]
        self.assertEqual((cond["tipo"], cond["zona"], cond["de"],
                          cond["jugador"], cond["n"]),
                         ("carta_en_zona", "castillo", "talisman",
                          "propio", 1))
        self.assertEqual(cond["filtro"], {"coste_max": 3})
        self.assertEqual(modos[MODO_RIVAL]["condicion"]["jugador"], "rival")
        propio, rival = modos[MODO_PROPIO]["programa"], modos[MODO_RIVAL]["programa"]
        self.assertEqual([p["v"] for p in propio], ["buscar", "buscar"])
        self.assertEqual(propio[0]["params"]["destino"], "jugar")
        self.assertIs(propio[0]["params"]["sin_pagar_coste_impreso"], True)
        self.assertIs(propio[0]["params"]["autorizar_jugar_desde_origen"], True)
        self.assertEqual(propio[0]["params"]["filtro"], "talisman_coste_3_o_menos")
        self.assertEqual((propio[1]["params"]["origen"],
                          propio[1]["params"]["destino"],
                          propio[1]["params"]["filtro"]),
                         ("castillo_rival", "destierro", "talisman"))
        self.assertEqual([p["v"] for p in rival], ["buscar", "buscar"])
        self.assertEqual((rival[0]["params"]["origen"],
                          rival[0]["params"]["destino"]),
                         ("castillo_rival", "jugar"))
        self.assertEqual((rival[1]["params"]["origen"],
                          rival[1]["params"]["destino"]),
                         ("castillo_propio", "destierro"))

    def test_c105_exhumar_impreso(self):
        self.assertNotEqual(def_de(CONOCIMIENTO).texto_flags & KW_EXHUMAR, 0)
        g = montar(10501)
        relleno(g, P0, Zone.CASTILLO, 4)
        relleno(g, P1, Zone.CASTILLO, 4)
        colocar(g, P0, talisman_jugable(g, 3).numero, Zone.CASTILLO)
        c = colocar(g, P0, CONOCIMIENTO, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        self.assertNotEqual(keywords_efectivas(c) & KW_EXHUMAR, 0)
        self.assertIn(Action.jugar(c.uid, via_exhumar=True),
                      g.acciones_legales(P0))

    # ------------------------------------------------------------------
    # Filtros de las dos búsquedas
    # ------------------------------------------------------------------
    def test_c105_filtro_talisman_coste_3_o_menos(self):
        filtro = filtro_por_nombre("talisman_coste_3_o_menos")
        d3 = replace(def_de(CONOCIMIENTO), coste_oro=3)
        d0 = replace(def_de(CONOCIMIENTO), coste_oro=0)
        d4 = replace(def_de(CONOCIMIENTO), coste_oro=4)
        ctx = Contexto()
        self.assertTrue(filtro(d3, ctx))
        self.assertTrue(filtro(d0, ctx))
        self.assertFalse(filtro(d4, ctx))
        # La condición de modo usa el mismo coste impreso.
        g, c, _p, _r = escena(10502)
        cond3 = {"tipo": "carta_en_zona", "zona": "castillo", "de": "talisman",
                 "jugador": "propio", "n": 1, "filtro": {"coste_max": 3}}
        cond2 = {**cond3, "filtro": {"coste_max": 2}}
        self.assertTrue(COND.evaluar(g, P0, cond3))
        self.assertFalse(COND.evaluar(g, P0, cond2))

    def test_c105_busca_talisman_propio_coste_3_y_uno_oponente(self):
        g, c, propio, rival = escena(10503)
        # El Aliado del Castillo propio nunca es candidato de la búsqueda.
        no_talisman = relleno(g, P0, Zone.CASTILLO, 1, excluir_numeros=())
        g.aplicar(Action.jugar(c.uid))
        self.assertEqual(g.elecciones[0].parametro, "_modo_talisman")
        g.aplicar(Action.elegir_opcion(MODO_PROPIO))
        busqueda_propia = g.elecciones[0]
        self.assertEqual(busqueda_propia.clave, "buscar:0:castillo_propio")
        self.assertEqual(busqueda_propia.candidatos, (propio.uid,))
        self.assertNotIn(no_talisman[0].uid, busqueda_propia.candidatos)
        g.aplicar(Action.elegir_cartas((propio.uid,)))
        busqueda_rival = g.elecciones[0]
        self.assertEqual(busqueda_rival.clave, "buscar:0:castillo_rival")
        self.assertEqual(busqueda_rival.candidatos, (rival.uid,))

    # ------------------------------------------------------------------
    # Elección en el Paso A
    # ------------------------------------------------------------------
    def test_c105_elige_cual_de_los_dos_juega(self):
        g, c, _p, _r = escena(10504)
        g.aplicar(Action.jugar(c.uid))
        self.assertEqual(g.elecciones[0].clave, f"talisman_modo:{P0}:{c.uid}")
        self.assertEqual(g.elecciones[0].opciones, (MODO_PROPIO, MODO_RIVAL))

    def test_c105_con_un_solo_lado_no_se_ofrece_la_eleccion(self):
        g, c, p, _r = escena(10505, rival=False)
        g.aplicar(Action.jugar(c.uid))
        # Solo el modo propio es aplicable: se autoselecciona sin elección.
        self.assertEqual(g.elecciones[0].clave, "buscar:0:castillo_propio")
        g.aplicar(Action.elegir_cartas((p.uid,)))
        self.assertIs(p.zona, Zone.CEMENTERIO)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P1].destierro, [])

        g, c, _p, r = escena(10506, propio=False)
        g.aplicar(Action.jugar(c.uid))
        self.assertEqual(g.elecciones[0].clave, "buscar:0:castillo_rival")
        g.aplicar(Action.elegir_cartas((r.uid,)))
        self.assertIs(r.zona, Zone.CEMENTERIO)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].destierro, [])

    def test_c105_sin_candidatas_no_se_puede_jugar(self):
        g, c, _p, _r = escena(10507, propio=False, rival=False)
        self.assertNotIn(Action.jugar(c.uid), g.acciones_legales(P0))

    # ------------------------------------------------------------------
    # Jugar uno sin pagar su coste y Destierra el otro
    # ------------------------------------------------------------------
    def test_c105_juega_el_propio_sin_pagar_su_coste(self):
        g, c, p, r = escena(10508)
        g.aplicar(Action.jugar(c.uid))
        g.aplicar(Action.elegir_opcion(MODO_PROPIO))
        g.aplicar(Action.elegir_cartas((p.uid,)))
        g.aplicar(Action.elegir_cartas((r.uid,)))

        # El propio se jugó gratis (no pagó su coste impreso 3).
        datos = jugada(g, p.uid)
        self.assertEqual(datos["coste"], 0)
        self.assertIs(datos["sin_pagar_coste"], True)
        self.assertEqual(pagos(g, p.uid), [])
        sin_coste = [e.datos for e in eventos(g, "jugada_sin_coste")
                     if e.datos.get("carta") == p.uid]
        self.assertEqual(len(sin_coste), 1)
        self.assertIs(p.zona, Zone.CEMENTERIO)
        # El otro (oponente) se Destierra.
        self.assertIs(r.zona, Zone.DESTIERRO)
        self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_c105_juega_el_oponente_sin_pagar_su_coste_y_destierra_el_propio(self):
        g, c, p, r = escena(10509)
        g.aplicar(Action.jugar(c.uid))
        g.aplicar(Action.elegir_opcion(MODO_RIVAL))
        g.aplicar(Action.elegir_cartas((r.uid,)))
        g.aplicar(Action.elegir_cartas((p.uid,)))

        datos = jugada(g, r.uid)
        self.assertEqual(datos["coste"], 0)
        self.assertIs(datos["sin_pagar_coste"], True)
        self.assertEqual(pagos(g, r.uid), [])
        # El Talismán jugado conserva su dueño y resuelve bajo el controlador.
        self.assertEqual(r.owner, P1)
        self.assertIs(r.zona, Zone.CEMENTERIO)
        self.assertIn(r.uid, [x.uid for x in g.state.jugadores[P1].cementerio])
        # El propio de coste 3 o menos es el que se Destierra.
        self.assertIs(p.zona, Zone.DESTIERRO)
        self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_c105_el_jugado_gratis_paga_los_recargos_b2(self):
        g, c, p, r = escena(10510, surcharge=True)
        g.aplicar(Action.jugar(c.uid))
        g.aplicar(Action.elegir_opcion(MODO_PROPIO))
        g.aplicar(Action.elegir_cartas((p.uid,)))
        g.aplicar(Action.elegir_cartas((r.uid,)))

        # No paga el coste impreso (3): solo el recargo B2 de 1 Oro.
        pagos_p = pagos(g, p.uid)
        self.assertEqual(len(pagos_p), 1)
        self.assertEqual(pagos_p[0]["coste"], 1)
        self.assertIn("coste adicional", pagos_p[0]["motivo"])
        self.assertEqual(jugada(g, p.uid)["coste"], 1)
        sin_coste = [e.datos for e in eventos(g, "jugada_sin_coste")
                     if e.datos.get("carta") == p.uid]
        self.assertEqual(sin_coste[0]["oro_adicional"], 1)

    # ------------------------------------------------------------------
    # Exhumar
    # ------------------------------------------------------------------
    def test_c105_exhumar_la_juega_desde_el_cementerio_y_va_al_destierro(self):
        g = montar(10511)
        relleno(g, P0, Zone.CASTILLO, 4)
        relleno(g, P1, Zone.CASTILLO, 4)
        p = colocar(g, P0, talisman_jugable(g, 3).numero, Zone.CASTILLO)
        colocar(g, P1, talisman_jugable(g, 1).numero, Zone.CASTILLO)
        c = colocar(g, P0, CONOCIMIENTO, Zone.CEMENTERIO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)

        g.aplicar(Action.jugar(c.uid, via_exhumar=True))
        g.aplicar(Action.elegir_opcion(MODO_PROPIO))
        g.aplicar(Action.elegir_cartas((p.uid,)))
        # El rival que se Destierra es el único de su Castillo.
        rival = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas((rival,)))

        self.assertIs(c.zona, Zone.DESTIERRO)
        final = [e.datos for e in eventos(g, "talisman_resolucion_finalizada")
                 if e.datos.get("carta") == c.uid]
        self.assertEqual(final[0]["origen"], "Cementerio")
        self.assertEqual(final[0]["zona_final"], "Destierro")
        self.assertIs(p.zona, Zone.CEMENTERIO)


    # ------------------------------------------------------------------
    # Integración con Talismanes jugados desde el Castillo
    # ------------------------------------------------------------------
    def test_c105_revelar_hasta_omite_la_carta_que_se_esta_jugando(self):
        """#165 desde el Castillo: su propia revelación no puede moverla.

        Es la interacción que destapó el fuzz al conectar #105: el Talismán
        jugado sigue en el tope de su Castillo mientras resuelve (DAR 6.34-36)
        y `revelar_hasta` debe omitirlo, como ya hacen Robar y Buscar.
        """
        from myl.engine.efectos import revelar_hasta

        g = montar(10512)
        g.state.jugadores[P0].castillo.clear()
        protegida = colocar(g, P0, definicion_libre(
            g, CardType.TALISMAN).numero, Zone.CASTILLO)
        protegida.jugandose = True
        siguiente = colocar(g, P0, definicion_libre(
            g, CardType.ALIADO).numero, Zone.CASTILLO)
        resultado = revelar_hasta(
            g, P0, n=1, continuar="aliado", destino="cementerio",
            destino_final="mano", motivo="fixture_revelar_hasta")
        self.assertEqual(resultado["reveladas"], [siguiente.uid])
        self.assertIs(protegida.zona, Zone.CASTILLO)
        self.assertIs(siguiente.zona, Zone.CEMENTERIO)

    def test_c105_juega_un_talisman_del_castillo_que_revela_su_propio_castillo(self):
        """#105 juega #165 desde el Castillo sin que #165 se mueva a si mismo."""
        g = montar(10513)
        g.state.jugadores[P0].castillo.clear()
        g.state.jugadores[P1].castillo.clear()
        falso = colocar(g, P0, 165, Zone.CASTILLO)
        totem = colocar(g, P0, definicion_libre(g, CardType.TOTEM).numero,
                        Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 3)
        relleno(g, P1, Zone.CASTILLO, 4)
        c = colocar(g, P0, CONOCIMIENTO, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)

        g.aplicar(Action.jugar(c.uid))
        # Solo el modo propio es aplicable: busca y juega el Falso Profeta.
        self.assertEqual(g.elecciones[0].clave, "buscar:0:castillo_propio")
        g.aplicar(Action.elegir_cartas((falso.uid,)))
        # #165 revela la siguiente carta (el Totem, que no es Aliado): a Mano.
        self.assertIs(falso.zona, Zone.CEMENTERIO)
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos(g, "mostrar_carta"))


if __name__ == "__main__":
    unittest.main()
