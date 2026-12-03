"""F4 #251 La Ira de Dios (Talismán, coste 1).

Texto (BD, `CardDb`):
«Cuando se resuelva, Barájalo en tu Castillo.
Redirige un efecto que fuera a afectar a una carta a otro objetivo válido del
mismo controlador y tu oponente Destierra una carta de su mano.
Cuando lo Botes, puedes Desterrarlo para subir un Aliado de tu Cementerio a tu
mano.»

Un test por cláusula:

* entrada del catálogo con el texto impreso;
* al resolverse se Baraja en el Castillo de su controlador;
* redirige un efecto que iba a afectar a una carta hacia OTRA carta válida del
  mismo controlador, y el oponente Destierra una carta de su Mano (elige él);
* no se ofrece sin un objetivo alternativo válido del mismo controlador;
* no se ofrece sin una carta interactuable en la Mano del oponente que pueda
  Desterrar;
* al ser Botada desde el Castillo puede Desterrarse para subir un Aliado del
  Cementerio propio a la Mano; sin Aliado en el Cementerio no se ofrece.

Interpretación conservadora registrada en AMB-130:
* «otro objetivo válido» = otra carta en juego del MISMO controlador que el
  objetivo original y que la ranura del efecto respondido habría aceptado;
* «tu oponente Destierra» lo elige el oponente (no el controlador de La Ira);
* «Cuando lo Botes» cubre cualquier causa de Botar desde el Castillo (efecto,
  daño o coste), no solo el daño.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, def_de,
    definicion_libre, partida, relleno,
)

P0, P1 = 0, 1
IRA = 251


# ---------------------------------------------------------------------------
# Escena
# ---------------------------------------------------------------------------
def _destructor(g, coste=1):
    """Talismán fixture que Destruye un Aliado oponente (efecto respondible)."""
    d = definicion_libre(g, CardType.TALISMAN, coste=coste)
    g.habilidades[d.id] = {
        "nombre": "Fixture destructor",
        "texto": "Destruye un Aliado oponente.",
        "resolucion_talisman": {
            "objetivos_declaracion": [{
                "clave": "aliado", "clase": "carta",
                "zonas": ["linea_defensa", "linea_ataque"],
                "de": "rival", "filtro": "aliado", "n": 1, "minimo": 1}],
            "programa": [{"v": "destruir",
                          "params": {"carta": {"ref": "aliado"}}}],
        },
    }
    return d


def _montar(seed, *, aliados=2, mano_p0=2, ventana="siempre"):
    """P0 juega el efecto; P1 (controlador de La Ira) responde."""
    g = partida(seed)
    g.modo_ventana_respuesta = ventana
    d_dest = _destructor(g)
    d_aliado = definicion_libre(g, CardType.ALIADO)
    mios = [colocar(g, P1, d_aliado.numero, Zone.LINEA_DEFENSA)
            for _ in range(aliados)]
    efecto = colocar(g, P0, d_dest.numero, Zone.MANO)
    ira = colocar(g, P1, IRA, Zone.MANO)
    extras = [colocar(g, P0, d_dest.numero, Zone.MANO)
              for _ in range(mano_p0)]
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    for _ in range(def_de(d_dest.numero).coste_oro or 0):
        g.state.oro_de_prueba(P0)
    g.state.oro_de_prueba(P1)          # coste 1 de La Ira
    return g, efecto, ira, mios, extras


def _declarar_destructor(g, efecto, objetivo):
    g.aplicar(Action.jugar(efecto.uid))
    if g.elecciones and g.elecciones[0].parametro == "objetivo":
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))


def _resolver(g, elegir=(), limite=20):
    """Cierra ventanas y elecciones; ``elegir`` son UID preferidos."""
    elegir = list(elegir)
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            pref = [u for u in elegir if u in e.candidatos][:e.maximo]
            if len(pref) < e.minimo:
                pref += [u for u in e.candidatos if u not in pref][
                    :e.minimo - len(pref)]
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


def _respuestas(g, jugador):
    return g.respuestas_legales(jugador, g.en_curso[-1])


def _uids(cartas):
    return [c.uid for c in cartas]


def _botar_ira(g, jugador=P0, *, aliado=True):
    """Bota La Ira del tope del Castillo con el camino real del motor."""
    relleno(g, jugador, Zone.CASTILLO, 5)
    ira = colocar(g, jugador, IRA, Zone.CASTILLO)
    castillo = g.state.jugadores[jugador].castillo
    castillo.remove(ira)
    castillo.appendleft(ira)
    subible = (colocar(g, jugador, definicion_libre(
        g, CardType.ALIADO).numero, Zone.CEMENTERIO) if aliado else None)
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.botar_castillo(jugador, 1, es_dano=False, causante=1 - jugador)
    g.despachar_botadas(list(g.state.ultimas_botadas), causante=1 - jugador,
                        razon="coste_botar")
    return ira, subible


class IraDeDios251(PlantillaCartas):
    # ------------------------------------------------------------------
    # Catálogo
    # ------------------------------------------------------------------
    def test_c251_entrada_del_catalogo(self):
        e = self.assert_entrada(IRA, completo_carta=True)
        self.assertEqual(e["texto"], def_de(IRA).habilidad)
        res = e["resolucion_talisman"]
        self.assertEqual(res["destino_final"], "barajar_castillo")
        self.assertEqual(res["respuesta"],
                         {"categoria": "redirigir", "evento": "afectar_carta"})
        ranuras = res["objetivos_declaracion"]
        self.assertEqual([r["clase"] for r in ranuras],
                         ["accion_prevenible", "objetivo_redirigido"])
        self.assertEqual(ranuras[1]["de_objeto"], "objeto")
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["redirigir", "desterrar"])
        self.assertEqual(res["programa"][1]["params"],
                         {"n": 1, "zonas": ["mano"], "a": "rival"})
        movida = e["programa"][0]
        self.assertEqual(movida["evento"], "movida")
        self.assertEqual(movida["cuando"],
                         {"de": ["Castillo"], "causa": "botada"})
        self.assertEqual(movida["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(movida["pasos"][1]["v"], "subir")

    # ------------------------------------------------------------------
    # «Cuando se resuelva, Barájalo en tu Castillo»
    # ------------------------------------------------------------------
    def test_c251_al_resolverse_se_baraja_en_su_castillo(self):
        g, efecto, ira, mios, _extras = _montar(2510)
        _declarar_destructor(g, efecto, mios[0])
        self.assertIn(ira.uid, _uids(_respuestas(g, P1)))
        g.aplicar(Action.jugar(ira.uid))
        _resolver(g)
        self.assertIs(ira.zona, Zone.CASTILLO)
        self.assertIn(ira.uid, _uids(g.state.jugadores[P1].castillo))
        self.assertNotIn(ira.uid, _uids(g.state.jugadores[P1].cementerio))

    # ------------------------------------------------------------------
    # Redirección + Destierro del oponente
    # ------------------------------------------------------------------
    def test_c251_redirige_y_el_oponente_destierra_de_su_mano(self):
        g, efecto, ira, mios, extras = _montar(2511, mano_p0=2)
        original, alternativo = mios[0], mios[1]
        _declarar_destructor(g, efecto, original)
        self.assertIn(ira.uid, _uids(_respuestas(g, P1)))
        g.aplicar(Action.jugar(ira.uid))
        # El oponente (P0) elige cuál Destierra: pedimos la segunda extra.
        _resolver(g, elegir=[extras[1].uid])
        self.assertIs(original.zona, Zone.LINEA_DEFENSA)
        self.assertIs(alternativo.zona, Zone.CEMENTERIO)
        self.assertIs(extras[0].zona, Zone.MANO)
        self.assertIs(extras[1].zona, Zone.DESTIERRO)
        self.assertEqual(_uids(g.state.jugadores[P0].destierro),
                         [extras[1].uid])
        self.assertTrue([e for e in g.state.log.events
                         if e.tipo == "redireccion_aplicada"])

    def test_c251_redirige_sin_destierro_si_el_oponente_no_tiene_mano(self):
        # La carta del efecto en curso (jugandose) no es una carta que pueda
        # Desterrarse: sin otra carta en la Mano rival, la respuesta no se
        # ofrece.
        g, efecto, ira, mios, _extras = _montar(2512, mano_p0=0)
        _declarar_destructor(g, efecto, mios[0])
        self.assertNotIn(ira.uid, _uids(_respuestas(g, P1)))
        _resolver(g)
        self.assertIs(mios[0].zona, Zone.CEMENTERIO)
        self.assertIs(mios[1].zona, Zone.LINEA_DEFENSA)

    def test_c251_no_se_ofrece_sin_objetivo_alternativo_valido(self):
        g, efecto, ira, mios, _extras = _montar(2513, aliados=1, mano_p0=2)
        _declarar_destructor(g, efecto, mios[0])
        self.assertNotIn(ira.uid, _uids(_respuestas(g, P1)))
        _resolver(g)
        self.assertIs(mios[0].zona, Zone.CEMENTERIO)

    def test_c251_no_redirige_a_una_carta_de_otro_controlador(self):
        # La alternativa del mismo controlador no existe: la única otra carta
        # en juego es del controlador del efecto (P0), no del original (P1).
        g, efecto, ira, mios, _extras = _montar(2514, aliados=1, mano_p0=2)
        ajeno = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                        Zone.LINEA_DEFENSA)
        _declarar_destructor(g, efecto, mios[0])
        self.assertNotIn(ira.uid, _uids(_respuestas(g, P1)))
        _resolver(g)
        self.assertIs(mios[0].zona, Zone.CEMENTERIO)
        self.assertIs(ajeno.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # «Cuando lo Botes, puedes Desterrarlo para subir un Aliado…»
    # ------------------------------------------------------------------
    def test_c251_cuando_lo_botes_desterrarlo_para_subir_aliado(self):
        g = partida(2515)
        ira, subible = _botar_ira(g, P0, aliado=True)
        self.assertEqual(len(g.elecciones), 1)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        _resolver(g)
        self.assertIs(ira.zona, Zone.DESTIERRO)
        self.assertIs(subible.zona, Zone.MANO)

    def test_c251_cuando_lo_botes_es_opcional(self):
        g = partida(2516)
        ira, subible = _botar_ira(g, P0, aliado=True)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas(()))
        _resolver(g)
        self.assertIs(ira.zona, Zone.CEMENTERIO)
        self.assertIs(subible.zona, Zone.CEMENTERIO)

    def test_c251_cuando_lo_botes_sin_aliado_en_cementerio_no_se_ofrece(self):
        g = partida(2517)
        ira, subible = _botar_ira(g, P0, aliado=False)
        self.assertIsNone(subible)
        self.assertEqual(g.elecciones, [])
        self.assertIs(ira.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
