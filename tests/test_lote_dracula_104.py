"""Lote 104 de la edicion Dracula: #1233 CHESTNUT HILL.

Clausulas:
1.Cuando una carta que controles fuera a salir del juego por un efecto
  oponente, hasta dos veces por turno, puedes lanzar 1d6.
2. Si sale par, prevén que esa carta salga del juego.
3. Si sale impar, el oponente Destierra las dos primeras de su Castillo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
CHESTNUT = 1233
ALIADO = 1152


class _DadosFijos:
    """Fija randint; el resto del azar no se usa en estas pruebas."""

    def __init__(self, valores):
        self.valores = list(valores)

    def randint(self, a, b):
        return self.valores.pop(0)


def fixture(g, jugador, verbo="destruir", filtro="aliado", de="rival"):
    t = colocar_dracula(g, jugador, 1169, Zone.MANO)
    # Doble de prueba de una salida, no el texto impreso de Trempulcahue.
    g.habilidades[t.def_id].pop("coste_jugada", None)
    g.habilidades.setdefault(t.def_id, {
        "nombre": "fixture", "texto": ""})["resolucion_talisman"] = {
        "objetivos_declaracion": [{
            "clave": "objetivo", "clase": "carta",
            "zonas": ["linea_defensa", "linea_ataque", "linea_apoyo"],
            "de": de, "filtro": filtro, "n": 1, "minimo": 1}],
        "programa": [{"v": verbo, "params": {
            "carta": {"ref": "objetivo"}}}],
    }
    for _ in range(2):
        g.state.oro_de_prueba(jugador)
    return t


def montar(seed, dados, *, rival_castillo=10, filtro="aliado",
           victima_num=ALIADO):
    g = partida_dracula(seed)
    totem = colocar_dracula(g, P0, CHESTNUT, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(totem)
    victima = colocar_dracula(g, P0, victima_num, Zone.LINEA_DEFENSA)
    relleno_dracula(g, P0, Zone.CASTILLO, 4)
    relleno_dracula(g, P1, Zone.CASTILLO, rival_castillo)
    t = fixture(g, P1, filtro=filtro)
    g.rng._r = _DadosFijos(dados)
    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    return g, totem, victima, t


def ofertas(g, totem, jugador=P0):
    if not g.elecciones or not g.elecciones[0].clave.startswith("prevencion_paso_c:"):
        return []
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ELEGIR_OPCION"
            and f" #{totem.uid}: proteger " in a.eleccion]


def jugar_fixture(g, totem, victima, t):
    """P1 juega el Talisman fixture y, si se ofrece, P0 responde."""
    g.aplicar(Action.jugar(t.uid))
    acc = ofertas(g, totem)
    if acc:
        g.aplicar(acc[0])
        responder_dracula(g, elegir=[victima.uid])
    else:
        responder_dracula(g)


class ChestnutHill1233(PlantillaDracula):
    def test_c1233_entrada_del_catalogo(self):
        e = self.assert_entrada(CHESTNUT, completo_carta=False)
        (act,) = e["activadas"]
        self.assertEqual(act["veces_por_turno"], 2)
        self.assertEqual(act["respuesta"],
                         {"categoria": "prevenir",
                          "evento": "salir_del_juego", "paso_c": True})
        (ranura,) = act["objetivos_declaracion"]
        self.assertEqual(ranura["clase"], "accion_prevenible")
        self.assertEqual(ranura["evento"], "salir_del_juego")
        self.assertEqual(ranura["de"], "propio")
        self.assertEqual(ranura["origen"], "oponente")
        dados, condicional = act["programa"]
        self.assertEqual(dados["v"], "tirar_dados")
        self.assertEqual(dados["params"]["n"], 1)
        self.assertEqual(dados["params"]["caras"], 6)
        self.assertEqual(condicional["condicion"],
                         {"tipo": "dados_paridad", "paridad": "par"})
        self.assertEqual(condicional["entonces"][0]["v"], "prevenir")
        self.assertEqual(condicional["si_no"][0]["v"], "desterrar")
        self.assertEqual(condicional["si_no"][0]["params"]["n"], 2)
        self.assertEqual(condicional["si_no"][0]["params"]["a"], "rival")

    def test_c1233_par_previene_la_salida(self):
        g, totem, victima, t = montar(1049001, [4])
        castillo_antes = [c.uid for c in g.state.jugadores[P1].castillo]
        jugar_fixture(g, totem, victima, t)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g._dados_ultimo, (4,))
        prevenidas = [e.datos.get("objeto") for e in
                      eventos_dracula(g, "accion_prevenida")]
        self.assertIn(victima.uid, prevenidas)
        self.assertEqual([c.uid for c in g.state.jugadores[P1].castillo],
                         castillo_antes)

    def test_c1233_impar_no_previene_y_destierra_dos(self):
        g, totem, victima, t = montar(1049002, [3])
        tope = [c.uid for c in list(g.state.jugadores[P1].castillo)[:2]]
        jugar_fixture(g, totem, victima, t)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(g._dados_ultimo, (3,))
        self.assertEqual(eventos_dracula(g, "accion_prevenida"), [])
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro],
                         tope)

    def test_c1233_impar_con_menos_de_dos_cartas(self):
        g, totem, victima, t = montar(1049003, [5], rival_castillo=1)
        jugar_fixture(g, totem, victima, t)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(list(g.state.jugadores[P1].castillo), [])

    def test_c1233_dos_usos_por_turno(self):
        g, totem, victima, t = montar(1049004, [4, 4])
        jugar_fixture(g, totem, victima, t)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        segundo = fixture(g, P1)
        jugar_fixture(g, totem, victima, segundo)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        # Tercera ventana: ya no hay oferta y la victima sale.
        tercero = fixture(g, P1)
        play = [c for c in g.state.jugadores[P1].mano if c.uid == tercero.uid]
        self.assertEqual(len(play), 1)
        g.aplicar(Action.jugar(tercero.uid))
        self.assertEqual(ofertas(g, totem), [])
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1233_reinicia_al_siguiente_turno(self):
        g, totem, victima, t = montar(1049005, [4, 4, 4])
        jugar_fixture(g, totem, victima, t)
        jugar_fixture(g, totem, victima, fixture(g, P1))
        self.assertEqual(ofertas(g, totem), [])
        g.state.turno += 1
        nuevo = fixture(g, P1)
        g.aplicar(Action.jugar(nuevo.uid))
        self.assertTrue(ofertas(g, totem))
        responder_dracula(g, elegir=[victima.uid])

    def test_c1233_no_se_ofrece_fuera_de_ventana(self):
        g, totem, victima, t = montar(1049006, [4])
        self.assertEqual(ofertas(g, totem), [])

    def test_c1233_no_previene_efectos_propios(self):
        g, totem, victima, _t = montar(1049007, [4])
        propio = fixture(g, P0, de="propio")
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.aplicar(Action.jugar(propio.uid))
        self.assertEqual(ofertas(g, totem), [])
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1233_no_se_ofrece_por_una_carta_del_rival(self):
        g, totem, victima, _t = montar(1049008, [4])
        del_rival = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        propio_rival = fixture(g, P1, de="propio")
        g.aplicar(Action.jugar(propio_rival.uid))
        self.assertEqual(ofertas(g, totem), [])
        responder_dracula(g)
        self.assertIs(del_rival.zona, Zone.CEMENTERIO)

    def test_c1233_previene_su_propia_salida(self):
        g, totem, _victima, t = montar(
            1049009, [2], filtro="totem")
        jugar_fixture(g, totem, totem, t)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_c1233_dos_copias_antes_de_d_con_flecha_acida_real(self):
        """FAQ oficial del 26-10-2026: las dos se declaran sin conocer dados."""
        for indice, (dados, sale, n_exilio) in enumerate((
            ([3, 4], False, 2), ([4, 3], False, 2),
            ([2, 6], False, 0), ([3, 5], True, 4),
        )):
            with self.subTest(dados=dados):
                g = partida_dracula(123300 + indice)
                copias = [
                    colocar_dracula(g, P0, CHESTNUT, Zone.MANO)
                    for _ in range(2)
                ]
                # Rey de los Loñólicos tiene Fuerza 1; el Duque se da +1 a sí mismo.
                victima = colocar_dracula(g, P0, 1039, Zone.LINEA_DEFENSA)
                relleno_dracula(g, P0, Zone.CASTILLO, 4)
                relleno_dracula(g, P1, Zone.CASTILLO, 10)
                for totem in copias:
                    jugar_dracula(g, totem)
                    responder_dracula(g)
                    self.assertIs(totem.zona, Zone.LINEA_APOYO)
                flecha = colocar_dracula(g, P1, 1160, Zone.MANO)
                tope = [c.uid for c in g.state.jugadores[P1].castillo]
                g.rng._r = _DadosFijos(dados)
                jugar_dracula(g, flecha)
                self.assertTrue(g.elecciones[0].clave.startswith("prevencion_paso_c:"))
                marco_flecha = g._marco_jugada(flecha.uid)
                self.assertFalse(
                    {a.uid for a in g.respuestas_legales(P0, marco_flecha)}
                    & {c.uid for c in copias})
                # Con ambas opciones, se puede escoger cuál declarar primero.
                primera, segunda = copias[::-1] if indice % 2 else copias
                self.assertTrue(ofertas(g, primera))
                self.assertTrue(ofertas(g, segunda))
                g.aplicar(ofertas(g, primera)[0])
                self.assertEqual(g.rng._r.valores, dados)
                self.assertFalse(ofertas(g, primera))
                g.aplicar(ofertas(g, segunda)[0])
                responder_dracula(g)
                self.assertFalse(g.elecciones)
                self.assertFalse(g.en_curso)
                self.assertEqual(g.rng._r.valores, [])
                self.assertEqual(
                    [e.datos["dados"][0] for e in eventos_dracula(g, "tirar_dados")],
                    dados)
                self.assertIs(victima.zona,
                              Zone.CEMENTERIO if sale else Zone.LINEA_DEFENSA)
                self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro],
                                 tope[:n_exilio])
                self.assertEqual([c.uid for c in g.state.jugadores[P1].mano],
                                 [tope[n_exilio]] if sale else [])
                self.assertEqual(len(eventos_dracula(g, "accion_prevenida")),
                                 0 if sale else 1)

    def test_c1233_declinar_todas_no_consume_dado_ni_uso(self):
        g, primera, victima, t = montar(1049011, [4])
        segunda = colocar_dracula(g, P0, CHESTNUT, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(segunda)
        g.aplicar(Action.jugar(t.uid))
        self.assertTrue(ofertas(g, primera))
        self.assertTrue(ofertas(g, segunda))
        g.aplicar(Action.elegir_opcion("terminar_declaraciones"))
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(g.rng._r.valores, [4])
        self.assertFalse(primera.habilidades_usadas)
        self.assertFalse(segunda.habilidades_usadas)

    def test_c1233_la_oferta_no_lanza_el_dado(self):
        g, totem, victima, t = montar(1049010, [4])
        g.aplicar(Action.jugar(t.uid))
        eventos_antes = len(g.st.log.events)
        for _ in range(3):
            ofertas(g, totem)
        self.assertIsNone(getattr(g, "_dados_ultimo", None))
        self.assertEqual(len(g.st.log.events), eventos_antes)
        self.assertEqual(g.rng._r.valores, [4])
        responder_dracula(g, elegir=[victima.uid])


if __name__ == "__main__":
    unittest.main()
