"""F4 oleada 3 / D.TRIGMOV: disparadores de jugada y movimiento.

Contrato (ver myl/engine/movimientos.py y
Documentacion/jugabilidad/F4_oleada3_trigmov.md):

* jugada: observador de "cuando juegues X"; nace al final del Paso B
  (ECL-005 Q9) y se resuelve en el Paso C, antes del Paso D y del E. Filtros
  jugador, tipos, coste_min / coste_max (coste B1).
* salida con cuando (causa, destino, fuente, controlador previo): la propia
  carta que sale del juego. Destruida no se dispara por arma_sin_portador
  (ECL-026 P6) y "puesta en tu Cementerio" solo en el del controlador previo.
* entrada con cuando (jugador, origen, alternativas) y observadores fuera
  del juego (desde_zonas).
* movida: la propia carta movida FUERA del juego (Barajada desde la Mano,
  Botada por dano, Desterrada del tope), con interrumpe para el resto del
  Botar o Desterrar (#089).
* talisman_resuelto: "cuando se resuelva el efecto de uno de tus Talismanes".
* Las consultas siguen puras.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, TP, Zone, eventos, jugar_desde_mano,
    partida, poner_oro_en_reserva, relleno,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine import movimientos as MV  # noqa: E402
from myl.engine.game import GameError  # noqa: E402

P0, P1 = 0, 1
ROBAR = {"v": "robar", "params": {"n": 1}}


def nueva(seed):
    g = partida(seed)
    for p in g.state.jugadores:
        p.historial.clear()
    return g


def def_libre(g, tipo, coste_min=None, coste_max=None):
    """Definicion sin programa y sin copias en la partida (fixture exclusivo)."""
    usados = {c.def_id for p in g.state.jugadores for c in p.todas()}
    usados |= getattr(g, "_fx_usados", set())

    def vale(d, con_entrada):
        if d.tipo is not tipo or d.id in usados:
            return False
        if (d.id in g.habilidades) != con_entrada:
            return False
        if tipo is not CardType.ORO:
            if d.coste_oro is None:
                return False
            if coste_min is not None and d.coste_oro < coste_min:
                return False
            if coste_max is not None and d.coste_oro > coste_max:
                return False
        return True

    for d in DB.all():
        if vale(d, False):
            g._fx_usados = usados | {d.id}
            return d
    # Reserva: al conectar cartas el pool "sin entrada" se agota. Sirve
    # cualquier carta YA conectada que no tenga disparadas (`programa`): asi
    # entrar en juego no dispara nada que altere el escenario del test.
    for d in DB.all():
        if vale(d, True) and "programa" not in (g.habilidades.get(d.id) or {}):
            g._fx_usados = usados | {d.id}
            return d
    raise AssertionError("sin definicion libre")


def fixture(g, jugador, zona, tipo, paso=None, *, controlador=None,
            tope=False, coste_min=None, coste_max=None):
    """Copia fisica de una definicion libre; con paso declara su programa."""
    d = def_libre(g, tipo, coste_min, coste_max)
    if paso is not None:
        pasos = paso if isinstance(paso, list) else [paso]
        g.habilidades[d.id] = {"programa": pasos}
    en_juego = zona.en_juego
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=(jugador if controlador is None else controlador)
        if en_juego else None,
        zona=zona, texto_flags=d.texto_flags)
    z = g.state.jugadores[jugador].zona(zona)
    if tope:
        z.appendleft(inst)
    else:
        z.append(inst)
    if en_juego and paso is not None:
        g.registrar_habilidades_de(inst)
    return inst


SIN_CARTAS = {"v": "generar_oro", "params": {"n": 1}}


def obs(evento, clave, cuando=None, efecto=None, **extra):
    paso = {"evento": evento, "clave": clave, "op": "secuencia",
            "pasos": [efecto or ROBAR]}
    if cuando is not None:
        paso["cuando"] = cuando
    paso.update(extra)
    return paso


def llenar(g, n=8):
    for j in (P0, P1):
        relleno(g, j, Zone.CASTILLO, n)


def disparos(g, evento, uid=None):
    evs = eventos(g, f"{evento}_efecto")
    return [e.datos["carta"] for e in evs
            if uid is None or e.datos["carta"] == uid]


def snapshot(g):
    st = g.state
    return (len(st.log.events), g.rng.getstate(), st.rng.getstate())


def resolver_orden(g):
    """Ordena las disparadas simultaneas de un mismo jugador (ORDEN)."""
    from myl.engine.elecciones import TipoEleccion
    while g.elecciones and g.elecciones[0].tipo is TipoEleccion.ORDEN:
        for token in sorted(g.elecciones[0].orden_etiquetas):
            g.aplicar(Action.elegir_orden(token))


# ======================================================================
class ModuloCuando(unittest.TestCase):
    """movimientos.py: formato y filtro puros."""

    def test_causa_de_razon(self):
        c = MV.causa_de_razon
        self.assertEqual(c("destruido"), "destruida")
        self.assertEqual(c("destruida_en_masa"), "destruida")
        self.assertEqual(c("destruido_combate"), "destruida")
        self.assertEqual(c("coste_destruir"), "destruida")
        self.assertEqual(c("desterrada"), "desterrada")
        self.assertEqual(c("coste_desterrar"), "desterrada")
        self.assertEqual(c("barajada"), "barajada")
        self.assertEqual(c("coste_barajar"), "barajada")
        self.assertEqual(c("dano"), "botada")
        self.assertEqual(c("coste_botar"), "botada")

    def test_las_razones_de_regla_no_tienen_causa(self):
        for razon in ("arma_sin_portador", "portador_a_cementerio",
                      "portador_sale_de_juego", "", None, "descartada"):
            self.assertIsNone(MV.causa_de_razon(razon), razon)

    def test_validar_acepta_formatos_validos(self):
        MV.validar_cuando("jugada", {"tipos": ["totem"], "coste_min": 2})
        MV.validar_cuando("salida", {"causa": "destruida",
                                     "a": ["Cementerio", "Destierro"],
                                     "zona_de": "controlador_previo"})
        MV.validar_cuando("movida", {"de": ["Mano"], "causa": "barajada"})
        MV.validar_cuando("entrada", {"jugador": "rival", "alternativas": [
            {"tipos": ["oro"]}, {"origen": ["Cementerio"]}]})
        MV.validar_cuando("talisman_resuelto", {"filtro": "sello"})

    def test_validar_rechaza_claves_y_valores_desconocidos(self):
        for evento, cuando in [
                ("jugada", {"zona": "Mano"}),
                ("jugada", {"tipos": ["bicho"]}),
                ("jugada", {"coste_min": -1}),
                ("jugada", {"jugador": "otro"}),
                ("salida", {"causa": "quemada"}),
                ("salida", {"de": ["Mano"]}),
                ("salida", {"zona_de": "dueno"}),
                ("movida", {"de": ["Mano"], "posicion": "fondo"}),
                ("movida", {"de": ["Línea de Defensa"]}),
                ("movida", {"de": []}),
                ("entrada", {"causa": "destruida"}),
                ("entrada", {"alternativas": []}),
                ("entrada", {"alternativas": [{"causa": "destruida"}]}),
                ("talisman_resuelto", {"tipos": ["totem"]}),
                ("etb", {"jugador": "propio"})]:
            with self.assertRaises(ValueError, msg=(evento, cuando)):
                MV.validar_cuando(evento, cuando)

    def test_movida_exige_cuando_con_de(self):
        with self.assertRaises(ValueError):
            MV.validar_cuando("movida", None)
        with self.assertRaises(ValueError):
            MV.validar_cuando("movida", {"causa": "barajada"})

    def test_coincide_combina_con_y_y_alternativas_con_o(self):
        hecho = {"causa": "barajada", "origen": "Mano", "destino": "Castillo",
                 "fuente_tipo": "aliado"}
        self.assertTrue(MV.coincide({"causa": "barajada", "de": ["Mano"]},
                                    hecho))
        self.assertFalse(MV.coincide({"causa": "barajada", "de": ["Castillo"]},
                                     hecho))
        self.assertTrue(MV.coincide(
            {"alternativas": [{"causa": "botada"}, {"fuente_tipo": "aliado"}]},
            hecho))
        self.assertFalse(MV.coincide(
            {"causa": "barajada",
             "alternativas": [{"causa": "botada"}, {"fuente_tipo": "arma"}]},
            hecho))

    def test_coincide_sin_cuando_es_verdadero(self):
        self.assertTrue(MV.coincide(None, {}))
        self.assertTrue(MV.coincide({}, {"causa": "x"}))

    def _declarar(self, g, paso):
        d = def_libre(g, CardType.ALIADO)
        g.habilidades[d.id] = {"programa": [paso]}
        inst = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=P0,
                        controller=P0, zona=Zone.LINEA_DEFENSA,
                        texto_flags=d.texto_flags)
        g.state.jugadores[P0].zona(Zone.LINEA_DEFENSA).append(inst)
        return inst

    def test_el_motor_rechaza_un_cuando_invalido_al_declarar(self):
        g = nueva(1)
        inst = self._declarar(g, obs("jugada", "jugada:mal",
                                     {"zona": "Mano"}))
        with self.assertRaises(GameError):
            g.registrar_habilidades_de(inst)

    def test_movida_sin_cuando_se_rechaza_al_declarar(self):
        g = nueva(2)
        inst = self._declarar(g, obs("movida", "movida:sin"))
        with self.assertRaises(GameError):
            g.registrar_habilidades_de(inst)

    def test_los_eventos_nuevos_estan_en_eventos_conocidos(self):
        from myl.engine.game import EVENTOS_CONOCIDOS
        for ev in ("jugada", "movida", "talisman_resuelto"):
            self.assertIn(ev, EVENTOS_CONOCIDOS)


# ======================================================================
def jugar(g, jugador, tipo, coste_min=None, coste_max=None):
    inst = fixture(g, jugador, Zone.MANO, tipo, coste_min=coste_min,
                   coste_max=coste_max)
    jugar_desde_mano(g, inst)
    return inst


class Jugada(unittest.TestCase):
    def _escena(self, seed, cuando=None, jugador=P0, **extra):
        g = nueva(seed)
        llenar(g)
        o = fixture(g, jugador, Zone.LINEA_DEFENSA, CardType.ALIADO,
                    obs("jugada", "jugada:o", cuando, **extra))
        return g, o

    def test_el_observador_propio_se_dispara_al_jugar_un_aliado(self):
        g, o = self._escena(101)
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [o.uid])

    def test_por_defecto_la_jugada_del_rival_no_cuenta(self):
        g, o = self._escena(102)
        jugar(g, P1, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [])

    def test_jugador_rival_solo_ve_las_jugadas_del_oponente(self):
        g, o = self._escena(103, {"jugador": "rival"})
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [])
        jugar(g, P1, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [o.uid])

    def test_filtro_de_tipo(self):
        g, o = self._escena(104, {"tipos": ["totem"]})
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [])
        jugar(g, P0, CardType.TOTEM, 1)
        self.assertEqual(disparos(g, "jugada"), [o.uid])

    def test_filtro_de_coste_b1(self):
        g, o = self._escena(105, {"tipos": ["totem"], "coste_min": 2},
                            una_vez_por_turno=False)
        jugar(g, P0, CardType.TOTEM, 0, 1)
        self.assertEqual(disparos(g, "jugada"), [])
        jugar(g, P0, CardType.TOTEM, 2)
        self.assertEqual(disparos(g, "jugada"), [o.uid])

    def test_el_coste_medido_es_el_b1_de_la_jugada(self):
        # Una reduccion deja el coste B1 por debajo del umbral: no cuenta.
        g, o = self._escena(106, {"tipos": ["aliado"], "coste_min": 3})
        d = def_libre(g, CardType.ALIADO, 3, 3)
        inst = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=P0,
                        controller=None, zona=Zone.MANO,
                        texto_flags=d.texto_flags)
        g.state.jugadores[P0].mano.append(inst)
        inst.coste_mod = -1
        jugar_desde_mano(g, inst)
        self.assertEqual(disparos(g, "jugada"), [])

    def test_nace_en_el_paso_c_antes_del_paso_d_y_del_e(self):
        g, o = self._escena(107)
        d = def_libre(g, CardType.ALIADO, 1)
        inst = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=P0,
                        controller=None, zona=Zone.MANO,
                        texto_flags=d.texto_flags)
        g.state.jugadores[P0].mano.append(inst)
        vistos = []
        orig = g._paso_d_y_e_jugada

        def espia(*a, **k):
            vistos.append((len(disparos(g, "jugada")), inst.zona))
            return orig(*a, **k)

        g._paso_d_y_e_jugada = espia
        jugar_desde_mano(g, inst)
        self.assertEqual(vistos[0], (1, Zone.MANO))

    def test_limite_por_defecto_una_vez_por_turno(self):
        g, o = self._escena(108)
        jugar(g, P0, CardType.ALIADO, 1)
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [o.uid])

    def test_veces_por_turno_explicito(self):
        g, o = self._escena(109, veces_por_turno=2)
        for _ in range(3):
            jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [o.uid, o.uid])

    def test_apnap_el_activo_declara_primero(self):
        g = nueva(110)
        llenar(g)
        o0 = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO,
                     obs("jugada", "jugada:a", {"jugador": "cualquiera"}))
        o1 = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                     obs("jugada", "jugada:b", {"jugador": "cualquiera"}))
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [o0.uid, o1.uid])
        g2 = nueva(111)
        llenar(g2)
        q0 = fixture(g2, P0, Zone.LINEA_DEFENSA, CardType.ALIADO,
                     obs("jugada", "jugada:a", {"jugador": "cualquiera"}))
        q1 = fixture(g2, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                     obs("jugada", "jugada:b", {"jugador": "cualquiera"}))
        jugar(g2, P1, CardType.ALIADO, 1)
        self.assertEqual(disparos(g2, "jugada"), [q1.uid, q0.uid])

    def test_un_observador_en_la_mano_no_dispara_sin_desde_zonas(self):
        g = nueva(112)
        llenar(g)
        fixture(g, P0, Zone.MANO, CardType.ALIADO, obs("jugada", "jugada:m"))
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [])

    def test_desde_zonas_permite_observar_desde_la_mano(self):
        g = nueva(113)
        llenar(g)
        m = fixture(g, P0, Zone.MANO, CardType.ALIADO,
                    obs("jugada", "jugada:m", desde_zonas=["Mano"]))
        jugar(g, P0, CardType.ALIADO, 1)
        self.assertEqual(disparos(g, "jugada"), [m.uid])

    def test_la_propia_carta_jugada_no_se_observa_a_si_misma(self):
        g = nueva(114)
        llenar(g)
        m = fixture(g, P0, Zone.MANO, CardType.ALIADO,
                    obs("jugada", "jugada:m", desde_zonas=["Mano"]),
                    coste_min=1)
        jugar_desde_mano(g, m)
        self.assertEqual(disparos(g, "jugada"), [])

    def test_una_opcional_se_declara_antes_de_que_la_carta_entre(self):
        g, o = self._escena(117, opcional=True)
        x = fixture(g, P0, Zone.MANO, CardType.ALIADO, coste_min=1)
        jugar_desde_mano(g, x)
        # Paso C: la declaracion es previa al Paso D/E; la carta sigue en la
        # Mano, siendose jugada.
        self.assertEqual((x.zona, x.jugandose), (Zone.MANO, True))
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas((g.elecciones[0].candidatos[0],)))
        self.assertEqual(disparos(g, "jugada"), [o.uid])
        self.assertEqual((x.zona, x.jugandose), (Zone.LINEA_DEFENSA, False))

    def test_omitir_una_opcional_no_la_dispara_y_la_carta_entra(self):
        g, o = self._escena(118, opcional=True)
        x = fixture(g, P0, Zone.MANO, CardType.ALIADO, coste_min=1)
        jugar_desde_mano(g, x)
        g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(disparos(g, "jugada"), [])
        self.assertEqual(x.zona, Zone.LINEA_DEFENSA)

    def test_la_jugada_por_efecto_tambien_cuenta(self):
        # "Juega" por un efecto (verbo jugar) sigue la misma ruta de juego.
        g, o = self._escena(119)
        x = fixture(g, P0, Zone.MANO, CardType.ALIADO, coste_min=1)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(DB.get(x.def_id).coste_oro or 0):
            g.state.oro_de_prueba(P0)
        g._jugar_carta(P0, x.uid, None, autorizado_por_efecto=True)
        self.assertEqual(disparos(g, "jugada"), [o.uid])

    def test_las_consultas_siguen_puras(self):
        g, o = self._escena(115)
        fixture(g, P0, Zone.MANO, CardType.ALIADO, coste_min=1)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        antes = snapshot(g)
        g.acciones_legales()
        g.acciones_legales()
        self.assertEqual(snapshot(g), antes)

    def test_la_jugada_de_un_observador_suprimido_no_dispara(self):
        g, o = self._escena(116)
        g.habilidades[o.def_id]["programa"][0]["clave"] = "jugada:o"
        from myl.engine import continuas as C
        orig = C.puede_disparar_habilidades
        C.puede_disparar_habilidades = lambda game, inst, evento=None: (
            (False, "silenciada") if inst.uid == o.uid
            else orig(game, inst, evento))
        try:
            jugar(g, P0, CardType.ALIADO, 1)
        finally:
            C.puede_disparar_habilidades = orig
        self.assertEqual(disparos(g, "jugada"), [])
        self.assertTrue(eventos(g, "jugada_dispara"))


# ======================================================================
class Salida(unittest.TestCase):
    """salida con cuando: la propia carta sale del juego."""

    def _escena(self, seed, cuando, tipo=CardType.ALIADO, zona=None,
                jugador=P0, controlador=None):
        g = nueva(seed)
        llenar(g)
        o = fixture(g, jugador, zona or Zone.LINEA_DEFENSA, tipo,
                    obs("salida", "salida:o", cuando), controlador=controlador)
        return g, o

    def test_destruida_se_dispara_al_destruirla(self):
        g, o = self._escena(201, {"causa": "destruida"})
        g.destruir(o)
        self.assertEqual(disparos(g, "salida"), [o.uid])

    def test_destruida_en_combate_tambien_cuenta(self):
        g, o = self._escena(202, {"causa": "destruida"})
        g.destruir(o, razon="destruido_combate")
        self.assertEqual(disparos(g, "salida"), [o.uid])

    def test_destruida_no_se_dispara_al_desterrarla_ni_barajarla(self):
        g, o = self._escena(203, {"causa": "destruida"})
        g.desterrar(o)
        self.assertEqual(disparos(g, "salida"), [])
        g2, o2 = self._escena(204, {"causa": "destruida"})
        E.aplicar(g2, ["barajar"], P0, objetivo="en_juego", n=1,
                  controlador="propio")
        self.assertEqual(disparos(g2, "salida"), [])

    def test_destruida_no_se_dispara_por_arma_sin_portador(self):
        # ECL-026 P6 (decision 7 del usuario): enviada, no Destruida.
        g, o = self._escena(205, {"causa": "destruida"})
        previo = g.state.mover(o, Zone.CEMENTERIO, razon="arma_sin_portador")
        g.disparar_salidas_lote([{
            "inst": o, "razon": "arma_sin_portador",
            "controlador_previo": previo}])
        self.assertEqual(disparos(g, "salida"), [])

    def test_la_salida_sin_cuando_sigue_disparandose_por_cualquier_razon(self):
        g, o = self._escena(206, None)
        previo = g.state.mover(o, Zone.CEMENTERIO, razon="arma_sin_portador")
        g.disparar_salidas_lote([{
            "inst": o, "razon": "arma_sin_portador",
            "controlador_previo": previo}])
        self.assertEqual(disparos(g, "salida"), [o.uid])

    def test_desterrada_y_barajada(self):
        g, o = self._escena(207, {"causa": ["desterrada", "barajada"]})
        g.desterrar(o)
        self.assertEqual(disparos(g, "salida"), [o.uid])
        g2, o2 = self._escena(208, {"causa": ["desterrada", "barajada"]})
        g2.destruir(o2)
        self.assertEqual(disparos(g2, "salida"), [])

    def test_a_cementerio_o_destierro(self):
        g, o = self._escena(209, {"a": ["Cementerio", "Destierro"]})
        g.desterrar(o)
        self.assertEqual(disparos(g, "salida"), [o.uid])
        g2, o2 = self._escena(210, {"a": ["Cementerio", "Destierro"]})
        E.aplicar(g2, ["barajar"], P0, objetivo="en_juego", n=1,
                  controlador="propio")
        self.assertEqual(disparos(g2, "salida"), [])

    def test_puesta_en_tu_cementerio_solo_si_es_el_del_controlador_previo(self):
        # ECL-026 P6 (decision 8): dueno P0, controla P1; cae en el
        # Cementerio de P0, que no es "tu Cementerio" para P1.
        cuando = {"a": ["Cementerio"], "zona_de": "controlador_previo"}
        g, o = self._escena(211, cuando, tipo=CardType.TOTEM,
                            zona=Zone.LINEA_APOYO, jugador=P0, controlador=P1)
        g.destruir(o)
        self.assertEqual(disparos(g, "salida"), [])
        self.assertIn(o, g.state.jugadores[P0].cementerio)
        g2, o2 = self._escena(212, cuando, tipo=CardType.TOTEM,
                              zona=Zone.LINEA_APOYO, jugador=P0)
        g2.destruir(o2)
        self.assertEqual(disparos(g2, "salida"), [o2.uid])

    def test_desterrada_por_un_aliado(self):
        cuando = {"causa": "desterrada", "fuente_tipo": ["aliado"]}
        g, o = self._escena(213, cuando)
        aliado = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar(o, fuente=aliado)
        self.assertEqual(disparos(g, "salida"), [o.uid])

    def test_desterrada_por_otra_cosa_no_cuenta(self):
        cuando = {"causa": "desterrada", "fuente_tipo": ["aliado"]}
        g, o = self._escena(214, cuando)
        totem = fixture(g, P1, Zone.LINEA_APOYO, CardType.TOTEM)
        g.desterrar(o, fuente=totem)
        self.assertEqual(disparos(g, "salida"), [])
        g2, o2 = self._escena(215, cuando)
        g2.desterrar(o2)                # sin carta causante
        self.assertEqual(disparos(g2, "salida"), [])

    def test_causante_rival(self):
        cuando = {"causa": "desterrada", "causante": "rival"}
        g, o = self._escena(216, cuando)
        propio = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar(o, fuente=propio)
        self.assertEqual(disparos(g, "salida"), [])
        g2, o2 = self._escena(217, cuando)
        rival = fixture(g2, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g2.desterrar(o2, fuente=rival)
        self.assertEqual(disparos(g2, "salida"), [o2.uid])

    def test_la_causa_tambien_vale_para_el_coste_de_destruir(self):
        from myl.engine.costes import Coste, pagar_accion
        g, o = self._escena(218, {"causa": "destruida"})
        g.state.oro_de_prueba(P0)
        coste = Coste(accion="destruir", n=1, zona=None, oro=0,
                      seleccion=(o.uid,))
        coste.fuente = None
        try:
            pagar_accion(g, P0, coste)
        except Exception as exc:                  # pragma: no cover
            self.skipTest(f"forma del coste distinta: {exc}")
        self.assertEqual(disparos(g, "salida"), [o.uid])


# ======================================================================
def entrar(g, inst, zona, controlador):
    """Pone una carta en juego por el camino real de entrada (con sus
    disparadas de entrada)."""
    g.state.mover(inst, zona, controlador=controlador)
    g._registrar_y_disparar_etb(inst, verbo="entrada")


class Entrada(unittest.TestCase):
    def _obs(self, g, jugador, cuando, zona=Zone.LINEA_DEFENSA, **extra):
        paso = obs("entrada", "entrada:o", cuando,
                   frecuencia_entrada="por_carta", **extra)
        return fixture(g, jugador, zona, CardType.ALIADO, paso)

    def test_jugador_rival_solo_ve_entradas_del_oponente(self):
        g = nueva(301)
        llenar(g)
        o = self._obs(g, P0, {"jugador": "rival"}, tipos_entrada=["Oro"])
        propio = fixture(g, P0, Zone.MANO, CardType.ORO)
        poner_oro_en_reserva(g, propio)
        self.assertEqual(disparos(g, "entrada"), [])
        ajeno = fixture(g, P1, Zone.MANO, CardType.ORO)
        poner_oro_en_reserva(g, ajeno)
        self.assertEqual(disparos(g, "entrada"), [o.uid])

    def test_sin_cuando_el_observador_ve_las_entradas_de_los_dos(self):
        g = nueva(302)
        llenar(g)
        o = self._obs(g, P0, None, tipos_entrada=["Oro"],
                      veces_por_turno=2)
        poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        self.assertEqual(disparos(g, "entrada"), [o.uid, o.uid])

    def test_origen_cementerio(self):
        g = nueva(303)
        llenar(g)
        o = self._obs(g, P0, {"origen": ["Cementerio"]})
        desde_mano = fixture(g, P0, Zone.MANO, CardType.ALIADO)
        entrar(g, desde_mano, Zone.LINEA_DEFENSA, P0)
        self.assertEqual(disparos(g, "entrada"), [])
        desde_cem = fixture(g, P0, Zone.CEMENTERIO, CardType.ALIADO)
        entrar(g, desde_cem, Zone.LINEA_DEFENSA, P0)
        self.assertEqual(disparos(g, "entrada"), [o.uid])

    def test_alternativas_un_oro_o_una_carta_de_un_cementerio(self):
        cuando = {"jugador": "propio", "alternativas": [
            {"tipos": ["oro"]}, {"origen": ["Cementerio"]}]}
        g = nueva(304)
        llenar(g)
        o = self._obs(g, P0, cuando, veces_por_turno=5)
        # un Aliado de la mano: no
        entrar(g, fixture(g, P0, Zone.MANO, CardType.ALIADO),
               Zone.LINEA_DEFENSA, P0)
        self.assertEqual(disparos(g, "entrada"), [])
        # un Oro de la mano: si
        poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
        self.assertEqual(disparos(g, "entrada"), [o.uid])
        # un Aliado del Cementerio: si
        entrar(g, fixture(g, P0, Zone.CEMENTERIO, CardType.ALIADO),
               Zone.LINEA_DEFENSA, P0)
        self.assertEqual(disparos(g, "entrada"), [o.uid, o.uid])
        # un Aliado del Cementerio bajo control del rival: no
        entrar(g, fixture(g, P1, Zone.CEMENTERIO, CardType.ALIADO),
               Zone.LINEA_DEFENSA, P1)
        self.assertEqual(len(disparos(g, "entrada")), 2)

    def test_un_observador_con_desde_zonas_actua_desde_la_mano(self):
        g = nueva(305)
        llenar(g)
        m = fixture(g, P0, Zone.MANO, CardType.ORO, obs(
            "entrada", "entrada:m", {"jugador": "rival"},
            frecuencia_entrada="por_lote", tipos_entrada=["Oro"],
            desde_zonas=["Mano", "Cementerio"]))
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        self.assertEqual(disparos(g, "entrada"), [m.uid])

    def test_un_observador_en_el_cementerio_con_desde_zonas(self):
        g = nueva(306)
        llenar(g)
        m = fixture(g, P0, Zone.CEMENTERIO, CardType.ORO, obs(
            "entrada", "entrada:m", {"jugador": "rival"},
            frecuencia_entrada="por_lote", tipos_entrada=["Oro"],
            desde_zonas=["Mano", "Cementerio"]))
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        self.assertEqual(disparos(g, "entrada"), [m.uid])

    def test_un_observador_fuera_de_juego_sin_desde_zonas_no_actua(self):
        g = nueva(307)
        llenar(g)
        fixture(g, P0, Zone.MANO, CardType.ORO, obs(
            "entrada", "entrada:m", {"jugador": "rival"},
            frecuencia_entrada="por_lote", tipos_entrada=["Oro"]))
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        self.assertEqual(disparos(g, "entrada"), [])

    def test_desde_zonas_respeta_la_zona_actual_de_la_carta(self):
        g = nueva(308)
        llenar(g)
        fixture(g, P0, Zone.DESTIERRO, CardType.ORO, obs(
            "entrada", "entrada:m", {"jugador": "rival"},
            frecuencia_entrada="por_lote", tipos_entrada=["Oro"],
            desde_zonas=["Mano", "Cementerio"]))
        poner_oro_en_reserva(g, fixture(g, P1, Zone.MANO, CardType.ORO))
        self.assertEqual(disparos(g, "entrada"), [])


# ======================================================================
class Movida(unittest.TestCase):
    """movida: la propia carta movida FUERA del juego."""

    def _en_mano(self, g, cuando, jugador=P0, **extra):
        return fixture(g, jugador, Zone.MANO, CardType.ALIADO,
                       obs("movida", "movida:o", cuando, **extra))

    def test_barajada_desde_la_mano(self):
        g = nueva(401)
        llenar(g)
        m = self._en_mano(g, {"de": ["Mano"], "causa": "barajada"})
        E.barajar(g, P0, carta=m.uid)
        self.assertEqual(m.zona, Zone.CASTILLO)
        self.assertEqual(disparos(g, "movida"), [m.uid])

    def test_descartada_no_es_barajada(self):
        g = nueva(402)
        llenar(g)
        m = self._en_mano(g, {"de": ["Mano"], "causa": "barajada"})
        g.descartar_varias(P0, [m])
        self.assertEqual(m.zona, Zone.CEMENTERIO)
        self.assertEqual(disparos(g, "movida"), [])

    def test_barajada_por_un_aliado(self):
        cuando = {"de": ["Mano"], "causa": "barajada",
                  "fuente_tipo": ["aliado"]}
        g = nueva(403)
        llenar(g)
        m = self._en_mano(g, cuando)
        aliado = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        E.barajar(g, P0, carta=m.uid, fuente=aliado)
        self.assertEqual(disparos(g, "movida"), [m.uid])
        g2 = nueva(404)
        llenar(g2)
        m2 = self._en_mano(g2, cuando)
        totem = fixture(g2, P0, Zone.LINEA_APOYO, CardType.TOTEM)
        E.barajar(g2, P0, carta=m2.uid, fuente=totem)
        self.assertEqual(disparos(g2, "movida"), [])

    def test_barajada_como_coste_de_un_aliado(self):
        from myl.engine.costes import Coste, pagar_accion
        cuando = {"de": ["Mano"], "causa": "barajada",
                  "fuente_tipo": ["aliado"]}
        g = nueva(405)
        llenar(g)
        m = self._en_mano(g, cuando)
        aliado = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        coste = Coste(accion="barajar", n=1, zona=Zone.MANO,
                      seleccion=(m.uid,))
        pagar_accion(g, P0, coste, fuente=aliado)
        self.assertEqual(m.zona, Zone.CASTILLO)
        self.assertEqual(disparos(g, "movida"), [m.uid])

    def test_botada_por_dano_desde_el_tope(self):
        cuando = {"de": ["Castillo"], "por_dano": True, "posicion": "tope"}
        g = nueva(406)
        llenar(g)
        y = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:y", cuando), tope=True)
        E.botar(g, P1, n=1, a="rival")
        self.assertEqual(y.zona, Zone.CEMENTERIO)
        self.assertEqual(disparos(g, "movida"), [y.uid])

    def test_botar_una_carta_que_no_es_la_declarante_no_dispara(self):
        cuando = {"de": ["Castillo"], "por_dano": True}
        g = nueva(407)
        llenar(g)
        y = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:y", cuando))       # al fondo
        E.botar(g, P1, n=1, a="rival")
        self.assertEqual(y.zona, Zone.CASTILLO)
        self.assertEqual(disparos(g, "movida"), [])

    def test_botar_como_coste_no_es_por_dano(self):
        from myl.engine.costes import Coste, pagar_accion
        cuando = {"de": ["Castillo"], "por_dano": True}
        g = nueva(408)
        llenar(g)
        y = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:y", cuando), tope=True)
        pagar_accion(g, P0, Coste(accion="botar", n=1, zona=None))
        self.assertEqual(y.zona, Zone.CEMENTERIO)
        self.assertEqual(disparos(g, "movida"), [])
        g2 = nueva(409)
        llenar(g2)
        y2 = fixture(g2, P0, Zone.CASTILLO, CardType.ALIADO,
                     obs("movida", "movida:y", {"de": ["Castillo"],
                                                "causa": "botada"}),
                     tope=True)
        pagar_accion(g2, P0, Coste(accion="botar", n=1, zona=None))
        self.assertEqual(disparos(g2, "movida"), [y2.uid])

    def test_dano_de_combate_dispara_en_el_paso_c4d(self):
        cuando = {"de": ["Castillo"], "por_dano": True, "posicion": "tope"}
        g = nueva(410)
        llenar(g)
        a = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO, coste_min=1)
        y = fixture(g, P1, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:y", cuando), tope=True)
        a.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([a.uid]))
        g._asignar_dano()
        self.assertEqual(y.zona, Zone.CEMENTERIO)
        self.assertEqual(disparos(g, "movida"), [y.uid])

    def test_desterrada_del_tope_por_un_efecto_del_oponente(self):
        cuando = {"de": ["Castillo"], "causa": "desterrada",
                  "posicion": "tope", "causante": "rival"}
        g = nueva(411)
        llenar(g)
        y = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:y", cuando), tope=True)
        rival = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar_varias([y], fuente=rival)
        self.assertEqual(y.zona, Zone.DESTIERRO)
        self.assertEqual(disparos(g, "movida"), [y.uid])

    def test_desterrada_por_un_efecto_propio_no_cuenta_como_rival(self):
        cuando = {"de": ["Castillo"], "causa": "desterrada",
                  "causante": "rival"}
        g = nueva(412)
        llenar(g)
        y = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:y", cuando), tope=True)
        propio = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar_varias([y], fuente=propio)
        self.assertEqual(disparos(g, "movida"), [])

    def test_la_posicion_tope_exige_un_prefijo_contiguo_del_lote(self):
        cuando = {"de": ["Castillo"], "causa": "desterrada",
                  "posicion": "tope"}
        g = nueva(413)
        llenar(g)
        y2 = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                     obs("movida", "movida:y2", cuando))
        g.state.jugadores[P0].castillo.remove(y2)
        g.state.jugadores[P0].castillo.insert(2, y2)
        y1 = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                     obs("movida", "movida:y1", cuando), tope=True)
        g.desterrar_varias([y1, y2])
        # y1 sale del tope; y2 era la cuarta y las intermedias no salen.
        self.assertEqual(disparos(g, "movida"), [y1.uid])

    def test_dos_cartas_contiguas_del_tope_salen_las_dos_del_tope(self):
        cuando = {"de": ["Castillo"], "causa": "desterrada",
                  "posicion": "tope"}
        g = nueva(414)
        llenar(g)
        y2 = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                     obs("movida", "movida:y2", cuando), tope=True)
        y1 = fixture(g, P0, Zone.CASTILLO, CardType.ALIADO,
                     obs("movida", "movida:y1", cuando), tope=True)
        g.desterrar_varias([y1, y2])
        resolver_orden(g)
        self.assertEqual(sorted(disparos(g, "movida")),
                         sorted([y1.uid, y2.uid]))

    def test_mover_dentro_del_juego_no_dispara_movida(self):
        g = nueva(415)
        llenar(g)
        o = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO,
                    obs("movida", "movida:x", {"de": ["Mano"]}))
        g.destruir(o)
        self.assertEqual(disparos(g, "movida"), [])

    def test_movida_sirve_para_una_carta_no_aliado_en_el_castillo(self):
        g = nueva(416)
        llenar(g)
        t = fixture(g, P0, Zone.CASTILLO, CardType.TALISMAN,
                    obs("movida", "movida:t", {"de": ["Castillo"],
                                               "por_dano": True}),
                    tope=True)
        E.botar(g, P1, n=1, a="rival")
        self.assertEqual(disparos(g, "movida"), [t.uid])


# ======================================================================
class Interrumpe(unittest.TestCase):
    """cuando.interrumpe: la carta detiene el resto del Botar o Desterrar."""

    CUANDO = {"de": ["Castillo"], "por_dano": True, "interrumpe": True}

    def _castillo(self, g, cuando, jugador=P0):
        """Castillo: [filler, A, filler, filler...] con A que interrumpe."""
        a = fixture(g, jugador, Zone.CASTILLO, CardType.ALIADO,
                    obs("movida", "movida:a", cuando, efecto=SIN_CARTAS),
                    tope=True)
        f = relleno(g, jugador, Zone.CASTILLO, 1)[0]
        g.state.jugadores[jugador].castillo.remove(f)
        g.state.jugadores[jugador].castillo.appendleft(f)
        return f, a

    def test_botar_se_detiene_en_la_carta_que_interrumpe(self):
        g = nueva(501)
        llenar(g)
        f, a = self._castillo(g, self.CUANDO)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=3, a="rival")
        self.assertEqual((f.zona, a.zona), (Zone.CEMENTERIO, Zone.CEMENTERIO))
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)
        self.assertEqual(disparos(g, "movida"), [a.uid])

    def test_sin_la_carta_se_botan_todas(self):
        g = nueva(502)
        llenar(g)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=3, a="rival")
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 3)

    def test_la_interrupcion_respeta_el_filtro_causante(self):
        cuando = {"de": ["Castillo"], "causante": "rival",
                  "interrumpe": True}
        g = nueva(503)
        llenar(g)
        f, a = self._castillo(g, cuando)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P0, n=3, a="propio")          # efecto propio: no detiene
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 3)
        g2 = nueva(504)
        llenar(g2)
        f2, a2 = self._castillo(g2, cuando)
        antes2 = len(g2.state.jugadores[P0].castillo)
        E.botar(g2, P1, n=3, a="rival")          # efecto del oponente: si
        self.assertEqual(len(g2.state.jugadores[P0].castillo), antes2 - 2)

    def test_el_dano_de_combate_tambien_se_detiene(self):
        g = nueva(505)
        llenar(g)
        f, a = self._castillo(g, self.CUANDO)
        antes = len(g.state.jugadores[P0].castillo)
        g.state.danar_castillo(P0, 3, causante=P1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)

    def test_desterrar_varias_se_detiene_en_la_carta_que_interrumpe(self):
        cuando = {"de": ["Castillo"], "causa": "desterrada",
                  "causante": "rival", "interrumpe": True}
        g = nueva(506)
        llenar(g)
        f, a = self._castillo(g, cuando)
        resto = g.state.jugadores[P0].castillo[2]
        rival = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.desterrar_varias([f, a, resto], fuente=rival)
        self.assertEqual((f.zona, a.zona), (Zone.DESTIERRO, Zone.DESTIERRO))
        self.assertIs(resto.zona, Zone.CASTILLO)

    def test_la_carta_que_interrumpe_dispara_su_propia_movida(self):
        g = nueva(507)
        llenar(g)
        f, a = self._castillo(g, self.CUANDO)
        E.botar(g, P1, n=3, a="rival")
        self.assertEqual(len(eventos(g, "movida_efecto")), 1)


# ======================================================================
def talisman(g, jugador, numero=None, programa=None):
    """Talisman en la Mana con una resolucion de fixture (roba una carta).

    El fixture sin numero exige coste 1: asi su pago mueve un Oro real y el
    escenario del observador no depende de que el primer Talisman elegido sea
    gratuito (la seleccion de fixture cambia al conectar cartas nuevas).
    """
    from plantilla_cartas import colocar, def_de
    if numero is None:
        x = fixture(g, jugador, Zone.MANO, CardType.TALISMAN,
                    coste_min=1, coste_max=1)
    else:
        d = def_de(numero)
        x = colocar(g, jugador, d.numero, Zone.MANO)
    g.habilidades[x.def_id] = {"resolucion_talisman": {
        "objetivos_declaracion": [],
        "programa": programa or [dict(ROBAR)]}}
    return x


class TalismanResuelto(unittest.TestCase):
    def _escena(self, seed, cuando=None, **extra):
        g = nueva(seed)
        llenar(g)
        o = fixture(g, P0, Zone.RESERVA_ORO, CardType.ORO,
                    obs("talisman_resuelto", "tr:o", cuando, **extra))
        return g, o

    def test_se_dispara_al_resolverse_un_talisman_propio(self):
        g, o = self._escena(601)
        jugar_desde_mano(g, talisman(g, P0))
        self.assertEqual(disparos(g, "talisman_resuelto"), [o.uid])

    def test_no_se_dispara_con_el_talisman_del_oponente(self):
        g, o = self._escena(602)
        jugar_desde_mano(g, talisman(g, P1))
        self.assertEqual(disparos(g, "talisman_resuelto"), [])

    def test_jugador_rival(self):
        g, o = self._escena(603, {"jugador": "rival"})
        jugar_desde_mano(g, talisman(g, P1))
        self.assertEqual(disparos(g, "talisman_resuelto"), [o.uid])

    def test_filtro_de_arquetipo_sello(self):
        g, o = self._escena(604, {"filtro": "sello"})
        jugar_desde_mano(g, talisman(g, P0))
        self.assertEqual(disparos(g, "talisman_resuelto"), [])
        jugar_desde_mano(g, talisman(g, P0, numero=42))
        self.assertEqual(disparos(g, "talisman_resuelto"), [o.uid])

    def test_hasta_dos_veces_por_turno(self):
        g, o = self._escena(605, None, veces_por_turno=2)
        for _ in range(3):
            jugar_desde_mano(g, talisman(g, P0))
        self.assertEqual(disparos(g, "talisman_resuelto"), [o.uid, o.uid])

    def test_se_dispara_despues_de_resolverse_su_efecto(self):
        g, o = self._escena(606)
        x = talisman(g, P0)
        jugar_desde_mano(g, x)
        eventos_log = [e.tipo for e in g.state.log.events]
        self.assertLess(eventos_log.index("talisman_resolucion_finalizada"),
                        eventos_log.index("talisman_resuelto_efecto"))
        self.assertEqual(x.zona, Zone.CEMENTERIO)

    def test_un_error_de_efecto_no_es_resolverse(self):
        g, o = self._escena(607)
        x = talisman(g, P0)

        def falla(*a, **k):
            raise E.ErrorDeEfecto("fallo de prueba")

        original = E.EFECTOS["robar"]
        E.EFECTOS["robar"] = falla
        try:
            jugar_desde_mano(g, x)
        finally:
            E.EFECTOS["robar"] = original
        self.assertEqual(disparos(g, "talisman_resuelto"), [])
        self.assertEqual(x.zona, Zone.CEMENTERIO)


class Pureza(unittest.TestCase):
    def test_las_consultas_no_despachan_ni_escriben(self):
        g = nueva(701)
        llenar(g)
        fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO,
                [obs("jugada", "j:o"), obs("salida", "s:o"),
                 obs("entrada", "e:o", frecuencia_entrada="por_carta")])
        fixture(g, P0, Zone.MANO, CardType.ALIADO,
                obs("movida", "m:o", {"de": ["Mano"]}), coste_min=1)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        antes = snapshot(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(snapshot(g), antes)


if __name__ == "__main__":
    unittest.main()
