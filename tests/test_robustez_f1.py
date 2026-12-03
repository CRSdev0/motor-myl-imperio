"""F1 Etapa 7: robustez con Talismanes, anular, cancelar y Paso D.

Juega partidas COMPLETAS (bot sesgado a jugar cartas, activar habilidades y
contestar ventanas con respuestas) con mazos que incluyen fixtures inyectados
en `game.habilidades` sobre definiciones reales sin programa (el catálogo
`datos/programas_6b.json` y `completo_carta` no se tocan):

  - Talismanes ordinarios, con objetivos (barajar), anuladores (`anular`) y
    canceladores (`cancelar`, fuente `cualquiera`);
  - Aliados con ETB de fixture (libre, con coste de Descartar, dos ETB y con
    elección), Tótems con activadas libres y con activada de respuesta
    `cancelar`.

En AMBOS modos de ventana (`solo_si_hay_respuesta` y `siempre`). Criterio de
cierre de la etapa: 0 bucles ni excepciones, invariante de 50 cartas por
jugador, auditor sin hallazgos, y `jugandose` / `en_curso` / elecciones
limpios al terminar cada partida. Además se exige COBERTURA: en cada modo se
anulan jugadas, se cancelan disparadas y activadas, se abren ventanas de
disparadas y se resuelven objetivos (un 0 de cobertura no prueba nada).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
import unittest
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import ActionType, CardDb, CardType, Deck, Game, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.game import _cargar_programas  # noqa: E402

DB = CardDb.load()
ZONAS = list(Zone)
RAZAS = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote",
         "eterno", "bestia", "dragon", "faerie"]
ROBAR = {"v": "robar", "params": {"n": 1}}
N_PARTIDAS = int(os.environ.get("ROBUSTEZ_PARTIDAS", "100"))
PASOS_MAX = 2500


#: Cartas del fixture, FIJADAS por numero. Antes se tomaban «las primeras sin
#: programa», y al conectar #033/#158/#205/#247/#248/#267 el conjunto cambio y se
#: perdio el escenario de regresion de R19 (semilla 10, Miguel + Vision de Enoc).
#: El fixture inyecta sus propias habilidades, asi que fijarlas no depende de que
#: esas cartas sigan sin programa: solo hace el mazo reproducible.
_LIBRES_FIJOS = {
    CardType.ALIADO: ("002", "003", "030", "033"),
    CardType.TOTEM: ("110", "200"),
}


def _libres(tipo, n, ya):
    """``n`` definiciones FIJAS de ``tipo`` para el fixture, fuera de ``ya``."""
    sal = []
    for numero in _LIBRES_FIJOS[tipo][:n]:
        d = next(x for x in DB.all()
                 if x.numero.lstrip("0") == numero.lstrip("0"))
        if d.id in ya:
            continue
        sal.append(d)
        ya.add(d.id)
    return sal


def _por_nombre(nombre, tipo):
    return next(d for d in DB.all() if d.nombre == nombre and d.tipo is tipo)


def _talisman(programa, objetivos=None, respuesta=None, **extra):
    res = {"objetivos_declaracion": objetivos or [], "programa": programa}
    if respuesta:
        res["respuesta"] = respuesta
    res.update(extra)
    return {"nombre": "Fixture robustez F1", "resolucion_talisman": res,
            "completo": False, "completo_carta": False}


def _etb(*declaraciones):
    return {"nombre": "Fixture robustez F1", "programa": list(declaraciones),
            "completo": False, "completo_carta": False}


def _decl(clave, pasos, coste=None, una_vez=True):
    d = {"evento": "etb", "clave": clave, "op": "secuencia",
         "pasos": list(pasos)}
    if coste:
        d["coste"] = coste
    if una_vez:
        d["una_vez_por_turno"] = True
    return d


DESCARTAR = {"tipo": "accion", "accion": "descartar", "n": 1}


def construir_fixtures():
    """``(defs_por_clave, habilidades_por_def_id)`` deterministas."""
    ya: set[int] = set()
    al = _libres(CardType.ALIADO, 4, ya)
    tot = _libres(CardType.TOTEM, 2, ya)
    sello = _por_nombre("Primer Sello", CardType.TALISMAN)
    enoc = _por_nombre("Visión de Enoc", CardType.TALISMAN)
    anfibios = _por_nombre("Invocar Anfibios", CardType.TALISMAN)
    expulsar = _por_nombre("Expulsar del Edén", CardType.TALISMAN)
    xanadu = _por_nombre("Xanadú", CardType.TOTEM)
    modo = {"op": "elegir_entre", "clave": "modo", "opciones": [
        {"clave": "x", "pasos": [ROBAR]},
        {"clave": "y", "pasos": [ROBAR, ROBAR]}]}
    habilidades = {
        al[0].id: _etb(_decl("r:libre", [ROBAR], una_vez=False)),
        al[1].id: _etb(_decl("r:coste", [{"op": "pagar_coste_disparador"},
                                         ROBAR], coste=DESCARTAR)),
        al[2].id: _etb(_decl("r:uno", [ROBAR]),
                       _decl("r:dos", [{"v": "generar_oro",
                                        "params": {"n": 1}}])),
        al[3].id: _etb(_decl("r:modo", [modo]),
                       _decl("r:oro", [{"v": "generar_oro",
                                        "params": {"n": 1}}])),
        sello.id: _talisman([ROBAR]),
        expulsar.id: _talisman(
            [{"v": "barajar", "params": {"carta": {"ref": "o1"}}}, ROBAR],
            objetivos=[{"clave": "o1", "clase": "carta", "zonas": ["en_juego"],
                        "de": "rival", "filtro": "coste_2_o_menos", "n": 1,
                        "minimo": 1}]),
        enoc.id: _talisman(
            [{"v": "anular", "params": {"carta": {"ref": "a"}}}],
            objetivos=[{"clave": "a", "clase": "jugada_en_curso",
                        "de": "rival", "filtro": None}],
            respuesta={"categoria": "anular"}),
        anfibios.id: _talisman(
            [{"v": "cancelar", "params": {"carta": {"ref": "h"}}}],
            objetivos=[{"clave": "h", "clase": "habilidad_en_curso",
                        "de": "rival", "filtro": None,
                        "zonas_fuente": "cualquiera"}],
            respuesta={"categoria": "cancelar"}),
        xanadu.id: {"activadas": [{
            "clave": "r:xan", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"], "programa": [ROBAR]}]},
        tot[0].id: {"activadas": [{
            "clave": "r:resp", "una_vez_por_turno": True,
            "respuesta": {"categoria": "cancelar"},
            "programa": [{"v": "cancelar", "params": {}}]}]},
        tot[1].id: {"activadas": [{
            "clave": "r:coste", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"],
            "coste": {"tipo": "oro", "n": 1},
            "programa": [ROBAR]}]},
    }
    defs = [al[0], al[1], al[2], al[3], sello, expulsar, enoc, anfibios,
            xanadu, tot[0], tot[1]]
    return defs, habilidades


FIXTURE_DEFS, FIXTURE_HAB = construir_fixtures()


def mazo_con_fixtures(seed, i):
    r = RAZAS[(seed + i) % len(RAZAS)]
    base = construir_mazo(DB, seed=seed * 7 + i, nombre=f"p{i}", raza=r,
                          racial=r is not None)
    main = list(base.main)
    rng = random.Random(seed * 31 + i)
    candidatos = [k for k, did in enumerate(main)
                  if DB.get(did).tipo is not CardType.ORO]
    rng.shuffle(candidatos)
    # 2 copias de cada fixture (22 cartas de las 50), el resto, del mazo real
    pos = iter(candidatos)
    for d in FIXTURE_DEFS:
        for _ in range(2):
            main[next(pos)] = d.id
    return Deck(main, DB, nombre=f"r{i}")


def partida(seed, modo):
    g = Game([mazo_con_fixtures(seed, 0), mazo_con_fixtures(seed, 1)], DB,
             seed=seed, nombres=("A", "B"), partida_id=f"robustez-f1-{seed}")
    g.modo_ventana_respuesta = modo
    for def_id, hab in FIXTURE_HAB.items():
        g.habilidades[def_id] = {k: (list(v) if isinstance(v, list) else v)
                                 for k, v in hab.items()}
    return g


def jugar(seed, modo):
    """Devuelve ``(g, error | None)``."""
    g = partida(seed, modo)
    rng = random.Random(seed)
    guardia = 0
    while g.pendientes_mul:
        guardia += 1
        if guardia > 20:
            return g, "bucle en el mulligan"
        acc = g.acciones_legales()
        g.aplicar(acc[-1] if (len(acc) > 1 and rng.random() < 0.3) else acc[0])

    preferidas = (ActionType.JUGAR_CARTA, ActionType.ACTIVAR_HABILIDAD)
    pasos = 0
    while g.st.ganador is None:
        pasos += 1
        if pasos > PASOS_MAX:
            return g, "la partida no termina (bucle)"
        if g.elecciones:
            e = g.elecciones[0]
            acc = g.acciones_legales(g.quien_decide())
            if not acc:
                return g, f"elección sin acciones: {e.tipo}"
            if e.tipo is TipoEleccion.RESPUESTA:
                resp = [a for a in acc if a.tipo in preferidas]
                accion = (rng.choice(resp) if resp and rng.random() < 0.8
                          else acc[0])
            else:
                accion = rng.choice(acc) if rng.random() < 0.5 else acc[0]
            g.aplicar(accion)
            continue
        g.auto_avanzar()
        if g.st.ganador is not None:
            break
        acc = g.acciones_legales(g.quien_decide())
        if not acc:
            return g, "sin acciones legales"
        jug = [a for a in acc if a.tipo in preferidas]
        accion = (rng.choice(jug) if jug and rng.random() < 0.7
                  else rng.choice(acc))
        g.aplicar(accion)
    return g, None


def revisar(g):
    """Invariantes de cierre; devuelve la lista de problemas."""
    problemas = []
    for p in g.st.jugadores:
        # Por DUENO: una carta ajena jugada por #094 vive en las zonas de su
        # controlador (ECL-021).
        total = sum(1 for q in g.st.jugadores for z in ZONAS
                    for c in q.zona(z) if c.owner == p.indice)
        if total != 50:
            problemas.append(f"P{p.indice}: {total} cartas (deben ser 50)")
        for z in ZONAS:
            for c in p.zona(z):
                if c.jugandose and g.st.ganador is None:
                    # Con la partida terminada a mitad de una resolucion, la
                    # carta queda congelada en `jugandose`: no es una fuga.
                    problemas.append(f"uid {c.uid} sigue `jugandose` en {z.value}")
    if g.en_curso:
        problemas.append(f"en_curso no vacío: {g.en_curso}")
    if g._marcos_disparada:
        problemas.append(f"marcos de disparada sin cerrar: {g._marcos_disparada}")
    if g._saltar_disparada is not None:
        problemas.append("salto de disparada cancelada sin cerrar")
    if g.elecciones and g.st.ganador is None:
        problemas.append(f"elecciones pendientes: {g.elecciones}")
    aud = Auditor()
    aud.revisar(g.log.events)
    problemas.extend(str(h) for h in aud.hallazgos[:3])
    return problemas


def correr_modo(modo, n=N_PARTIDAS, base=0):
    cobertura = Counter()
    fallos = []
    for k in range(n):
        seed = base + k
        g, error = jugar(seed, modo)
        problemas = [error] if error else revisar(g)
        if problemas:
            fallos.append((seed, problemas[:3]))
        for e in g.log.events:
            if e.tipo in ("jugada_anulada", "habilidad_cancelada",
                          "anulacion_fallida", "cancelacion_fallida",
                          "objetivo_no_vigente", "etb_dispara",
                          "habilidad_activada"):
                cobertura[e.tipo] += 1
            if e.tipo == "eleccion_resuelta" and str(
                    e.datos.get("clave", "")).startswith("respuesta:"):
                cobertura["respuestas_en_ventana"] += 1
        # Talismanes jugados (todos los tipos de fixture)
        cobertura["cartas_jugadas"] += sum(
            1 for e in g.log.events if e.tipo == "carta_jugada")
    return cobertura, fallos


#: Cobertura minima que exige el cierre de la etapa. Si la suite se ejecuta
#: troceada, el runner agrega los contadores de todos los shards antes de
#: comprobarlo (ver ``tests/run_all.py``).
COBERTURA_MINIMA = ("jugada_anulada", "habilidad_cancelada", "etb_dispara",
                    "respuestas_en_ventana")


def _parsear_shard(shard: str | None) -> tuple[int, int]:
    if not shard:
        return 0, 1
    try:
        k_txt, n_txt = shard.split("/")
        k, n = int(k_txt), int(n_txt)
    except (TypeError, ValueError) as exc:
        raise SystemExit(f"--shard debe ser k/n, recibido {shard!r}") from exc
    if n < 1 or not (0 <= k < n):
        raise SystemExit(f"--shard fuera de rango: {shard!r}")
    return k, n


def _rango_shard(shard: str | None, total: int) -> tuple[int, int, int, int]:
    """``(k, n, inicio, fin)`` con rangos contiguos y balanceados."""
    k, n = _parsear_shard(shard)
    base, resto = divmod(total, n)
    inicio = sum(base + (1 if i < resto else 0) for i in range(k))
    fin = inicio + base + (1 if k < resto else 0)
    return k, n, inicio, fin


def _main_cli(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description="Robustez F1, opcionalmente troceada por semillas")
    ap.add_argument("--shard", help="ejecuta solo el shard k/n (p. ej. 1/4)")
    ap.add_argument("--partidas", type=int, default=None,
                    help="partidas totales (se reparten entre los shards)")
    ap.add_argument("--json", help="escribe cobertura y fallos en este JSON")
    ap.add_argument("--exigir-cobertura", action="store_true",
                    help="falla si este shard no cubre todas las claves")
    args, _resto = ap.parse_known_args(argv)

    total = args.partidas if args.partidas is not None else N_PARTIDAS
    k, n, inicio, fin = _rango_shard(args.shard, total)
    t0 = time.perf_counter()
    cobertura: Counter = Counter()
    fallos: list[dict] = []
    for modo in ("solo_si_hay_respuesta", "siempre"):
        c, f = correr_modo(modo, n=fin - inicio, base=inicio)
        cobertura.update(c)
        for seed, problemas in f:
            fallos.append({"modo": modo, "seed": seed,
                           "problemas": problemas})
    dt = time.perf_counter() - t0
    partidas = 2 * (fin - inicio)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({
                "shard": f"{k}/{n}", "inicio": inicio, "fin": fin,
                "partidas": partidas, "segundos": round(dt, 3),
                "cobertura": dict(cobertura), "fallos": fallos,
            }, fh, ensure_ascii=False, indent=1)

    print(f"[shard {k}/{n}] semillas {inicio}..{fin - 1} x 2 modos: "
          f"{partidas} partidas en {dt:.1f}s "
          f"({1000 * dt / max(1, partidas):.1f} ms/partida)")
    print(f"  cobertura: {dict(cobertura)}")
    if fallos:
        print(f"  FALLOS: {len(fallos)}; primero: {fallos[0]}")
        return 1
    if args.exigir_cobertura:
        faltan = [c for c in COBERTURA_MINIMA if cobertura[c] <= 0]
        if faltan:
            print(f"  FALTA COBERTURA: {faltan}")
            return 1
    print("  OK")
    return 0


class RobustezF1(unittest.TestCase):
    def _modo(self, modo):
        t0 = time.perf_counter()
        cobertura, fallos = correr_modo(modo)
        dt = time.perf_counter() - t0
        print(f"  [{modo}] {N_PARTIDAS} partidas en {dt:.1f}s "
              f"({1000 * dt / max(1, N_PARTIDAS):.1f} ms/partida)")
        self.assertEqual(fallos, [], f"{modo}: {fallos[:3]}")
        for clave in COBERTURA_MINIMA:
            self.assertGreater(
                cobertura[clave], 0,
                f"{modo}: sin cobertura de {clave}: {dict(cobertura)}")
        return cobertura

    def test_modo_por_defecto_solo_si_hay_respuesta(self):
        self._modo("solo_si_hay_respuesta")

    def test_modo_siempre(self):
        self._modo("siempre")

    def test_reduccion_anulada_no_es_bug_de_cobro(self):
        """R19: una jugada con coste reducido por un efecto (CP-088) y despues
        Anulada declara la reduccion en su propio `carta_jugada`. Sin esa
        marca, el auditor la tomaba por un cobro incorrecto cuando la
        respuesta del oponente emitia otro `carta_jugada` en medio.

        Antes se dependia de una partida completa con semilla 10 (Miguel +
        Vision de Enoc), pero al conectar cartas nuevas la trayectoria cambia y
        el escenario desaparecia. Ahora se monta de forma DETERMINISTA con los
        helpers de `test_miguel` (Miguel reduce un Talisman de coste 1 a 0 y
        Vision de Enoc lo anula).
        """
        from tests import test_anular as A
        from tests import test_miguel as M

        g, _miguel = M.escena(5307)
        M.talisman(g, 1)                    # coste impreso 1, B1 = 0 con Miguel
        anul = A.anulador(g, 1, filtro="test_miguel_talisman_coste_0")
        M.activar(g, "mano")
        A.no_responder(g)
        A.no_responder(g)                   # ventana de Miguel
        M.cerrar(g, responder=anul)
        marcas = [e for e in g.log.events
                  if e.tipo == "carta_jugada"
                  and e.datos.get("anulada")
                  and e.datos.get("reduccion_efecto")]
        self.assertTrue(
            marcas,
            "la jugada reducida y Anulada debe declarar `reduccion_efecto`",
        )
        # La escena es dirigida (no un mazo de 50), asi que solo se exige que
        # el auditor no vea un R19: la invariante de tamano no aplica aqui.
        self.assertEqual([f for f in revisar(g) if "R19" in str(f)], [])

    def test_determinismo_misma_semilla_mismo_log(self):
        for modo in ("solo_si_hay_respuesta", "siempre"):
            a, ea = jugar(7, modo)
            b, eb = jugar(7, modo)
            self.assertIsNone(ea)
            self.assertIsNone(eb)
            self.assertEqual([(e.tipo, e.jugador) for e in a.log.events],
                             [(e.tipo, e.jugador) for e in b.log.events])


if __name__ == "__main__":
    _CLI = ("--shard", "--partidas", "--json", "--exigir-cobertura")
    if any(a in _CLI or a.split("=", 1)[0] in _CLI for a in sys.argv[1:]):
        sys.exit(_main_cli(sys.argv[1:]))
    unittest.main()
