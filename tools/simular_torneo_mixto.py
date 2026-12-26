"""Piloto local: valida dos mazos mixtos y simula un duelo reproducible."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import sys

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from myl.bot.politica_piloto import elegir_accion_piloto  # noqa: E402
from myl.engine import CardDb, Game, GameError, Zone  # noqa: E402
from myl.engine.cards import Deck  # noqa: E402
from myl.engine import catalogo  # noqa: E402
from myl.engine.torneo import MAX_ALIADOS_SIN_RAZA_PRINCIPAL, PERFIL  # noqa: E402


BASES = {
    "ayd_vigilantes": "myl_vigilantes.sqlite",
    "dracula": "myl_dracula.sqlite",
    "libertadores": "myl_libertadores.sqlite",
    "onyria": "myl_onyria.sqlite",
    "titanes": "myl_titanes.sqlite",
}
ESQUEMA_MAZO = "myl-piloto-mazo-v1"
ESQUEMA_EVIDENCIA = "myl-piloto-impresiones-v1"
ESQUEMA_RESULTADO = "myl-piloto-resultado-v1"
MAX_JSON = 512 * 1024
RECHAZOS = {"habilidad_no_activada", "jugada_no_realizada"}


class EntradaInvalida(ValueError):
    pass


def _json_canonico(value) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _sha(value) -> str:
    return hashlib.sha256(_json_canonico(value).encode("ascii")).hexdigest()


def _sin_duplicados(pares):
    obj = {}
    for key, value in pares:
        if key in obj:
            raise EntradaInvalida(f"Clave JSON duplicada: {key!r}")
        obj[key] = value
    return obj


def _cargar_json(archivo: Path):
    with archivo.open("rb") as fh:
        datos = fh.read(MAX_JSON + 1)
    if len(datos) > MAX_JSON:
        raise EntradaInvalida("El archivo JSON excede 512 KiB.")
    return json.loads(datos.decode("utf-8-sig"), object_pairs_hook=_sin_duplicados)


def _es_objeto(obj, necesarias, opcionales=()):
    if type(obj) is not dict or not necesarias <= obj.keys() or obj.keys() - necesarias - set(opcionales):
        raise EntradaInvalida(f"Campos permitidos: {', '.join(sorted(necesarias | set(opcionales)))}.")


def _numero(valor):
    if type(valor) is int and 1 <= valor <= 999999:
        return str(valor)
    if type(valor) is str and re.fullmatch(r"[0-9]{1,6}", valor) and int(valor) > 0:
        return str(int(valor))
    raise EntradaInvalida("El número impreso debe ser un entero positivo de hasta seis dígitos.")


def _cargar_bases():
    partes = {slug: CardDb.load(str(RAIZ / archivo)) for slug, archivo in BASES.items()}
    db = CardDb.combinar(*partes.values())
    indice = {}
    for slug, base in partes.items():
        if base.edicion.get("slug") != slug:
            raise EntradaInvalida(f"Base de edición incorrecta: {slug}.")
        for d in base.all():
            ref = (slug, _numero(d.numero))
            if ref in indice:
                raise EntradaInvalida(f"Número impreso ambiguo en la base: {ref}.")
            indice[ref] = d.id
    return db, partes, indice


def _referencia(obj, indice):
    if type(obj.get("edicion")) is not str or obj["edicion"] not in BASES:
        raise EntradaInvalida("Edición ausente o no disponible en el piloto.")
    ref = (obj["edicion"], _numero(obj["numero"]))
    if ref not in indice:
        raise EntradaInvalida(f"Impresión desconocida: {ref[0]} #{ref[1]}.")
    return indice[ref]


def _pila(cartas, indice, clase):
    if type(cartas) is not list or len(cartas) > 50:
        raise EntradaInvalida(f"{clase} debe ser una lista de hasta 50 bloques.")
    resultado = []
    vistos = set()
    for pos, fila in enumerate(cartas, 1):
        try:
            _es_objeto(fila, {"edicion", "numero", "copias"})
            did = _referencia(fila, indice)
            n = fila["copias"]
            if type(n) is not int or not 1 <= n <= 50:
                raise EntradaInvalida("Las copias deben ser un entero de 1 a 50.")
            if did in vistos:
                raise EntradaInvalida("Impresión duplicada en esa pila; suma sus copias en una fila.")
            resultado.extend([did] * n)
            vistos.add(did)
        except EntradaInvalida as exc:
            raise EntradaInvalida(f"{clase}[{pos}]: {exc}") from exc
    return resultado


def _mazo(obj, db, indice):
    _es_objeto(obj, {"schema", "principal", "banquillo"}, {"nombre"})
    if obj["schema"] != ESQUEMA_MAZO:
        raise EntradaInvalida(f"Se requiere esquema {ESQUEMA_MAZO}.")
    nombre = obj.get("nombre", "mazo")
    if type(nombre) is not str or not 1 <= len(nombre.strip()) <= 100:
        raise EntradaInvalida("El nombre debe contener entre 1 y 100 caracteres.")
    d = Deck(_pila(obj["principal"], indice, "principal"), db, nombre=nombre)
    d.side = _pila(obj["banquillo"], indice, "banquillo")
    return d


def _evidencia(obj, indice):
    _es_objeto(obj, {"schema", "perfil", "fuente_declarada", "impresiones"})
    if obj["schema"] != ESQUEMA_EVIDENCIA or obj["perfil"] != PERFIL:
        raise EntradaInvalida(f"La evidencia debe corresponder a {PERFIL}.")
    fuente = obj["fuente_declarada"]
    if type(fuente) is not str or not 1 <= len(fuente.strip()) <= 500:
        raise EntradaInvalida("Describe la fuente externa de las impresiones.")
    filas = obj["impresiones"]
    if type(filas) is not list or len(filas) > len(indice):
        raise EntradaInvalida("Lista de evidencia inválida.")
    ids = set()
    for fila in filas:
        _es_objeto(fila, {"edicion", "numero"})
        did = _referencia(fila, indice)
        if did in ids:
            raise EntradaInvalida("Impresión repetida en la evidencia.")
        ids.add(did)
    return ids, fuente


def _ref_print(db, did):
    carta = db.get(did)
    return {"edicion": db.ediciones[carta.edicion_id]["slug"], "numero": carta.numero}


def _parciales(partes, ids):
    resultado = set()
    for base in partes.values():
        cartas = [d for d in base.all() if d.id in ids]
        if not cartas:
            continue
        datos, _ = catalogo.cargar_para_partida(base)
        entradas = {_numero(n): a for n, a in datos["cartas"].items()}
        for d in cartas:
            if entradas.get(_numero(d.numero), {}).get("completo_carta") is not True:
                resultado.add(d.id)
    return resultado


def _duelo(mazos, db, semilla, max_pasos):
    g = Game(mazos, db, seed=semilla, nombres=("A", "B"),
             partida_id=f"piloto-mixto-{semilla}")
    rng = random.Random(semilla * 7919 + 13)
    traza = []
    def resultado(estado, detalle=None):
        eventos = [e.to_dict() for e in g.state.log.events]
        datos = {"estado": estado, "pasos": len(traza), "acciones": traza,
                 "eventos": len(eventos), "eventos_sha256": _sha(eventos),
                 "ganador": g.state.ganador, "duelo_nulo": g.state.duelo_nulo,
                 "turno": g.state.turno}
        if detalle is not None:
            datos["detalle"] = detalle
        return datos

    for _ in range(max_pasos):
        if g.state.terminada:
            break
        if not (g.pendientes_mul or g.elecciones):
            g.auto_avanzar()
            if g.state.terminada:
                break
        acciones = g.acciones_legales()
        if not acciones:
            return resultado("bloqueo", "Sin acciones legales antes del final.")
        elegida = elegir_accion_piloto(g, acciones, rng)
        inicio = len(g.state.log.events)
        traza.append({"jugador": g.quien_decide(), "accion": elegida.key()})
        g.aplicar(elegida)
        rechazo = next((e for e in g.state.log.events[inicio:] if e.tipo in RECHAZOS), None)
        if rechazo is not None:
            return resultado("rechazo", str(rechazo.datos.get("motivo") or rechazo.tipo))
    if not g.state.terminada:
        return resultado("limite", "No terminó en el límite de acciones.")
    cartas = [c for p in g.state.jugadores for z in Zone for c in p.zona(z)]
    if len({c.uid for c in cartas}) != len(cartas):
        return resultado("invariante", "Hay instancias de carta repetidas.")
    if any(sum(c.owner == p for c in cartas) != len(d.main) for p, d in enumerate(mazos)):
        return resultado("invariante", "No se conservó el número de cartas por dueño.")
    return resultado("ok")


def ejecutar(args):
    db, partes, indice = _cargar_bases()
    mazos = []
    for etiqueta, ruta in (("A", args.mazo_a), ("B", args.mazo_b)):
        try:
            mazos.append(_mazo(_cargar_json(ruta), db, indice))
        except (ValueError, OSError) as exc:
            raise EntradaInvalida(f"Mazo {etiqueta}: {exc}") from exc

    verificados, fuente = set(), None
    if args.impresiones:
        verificados, fuente = _evidencia(_cargar_json(args.impresiones), indice)
    parciales = _parciales(partes, {i for m in mazos for i in m.main + m.side})
    informes = []
    for m in mazos:
        informe = m.validar_torneo(impresiones_verificadas=verificados)
        ids = set(m.main + m.side)
        informes.append({
            "nombre": m.nombre, "principal": len(m.main), "banquillo": len(m.side),
            "ediciones": sorted({_ref_print(db, i)["edicion"] for i in ids}),
            "estado_torneo_segun_datos_aportados": informe.estado,
            "errores_torneo": list(informe.errores),
            "impresiones_no_verificadas": [_ref_print(db, i) for i in informe.impresiones_no_verificadas],
            "impresiones_raza_no_verificada": [
                _ref_print(db, i) for i in informe.impresiones_raza_no_verificada],
            "aliados_sin_raza_principal": informe.aliados_sin_raza_principal,
            "programas_parciales_declarados": [_ref_print(db, i) for i in sorted(ids & parciales)],
            "errores_laboratorio": m.validar(racial=False),
            "mazo_sha256": _sha([[_ref_print(db, i) for i in pila] for pila in (m.main, m.side)]),
        })

    doc = {
        "schema": ESQUEMA_RESULTADO, "modo": args.modo, "perfil_torneo": PERFIL,
        "tope_aliados_sin_raza_principal": MAX_ALIADOS_SIN_RAZA_PRINCIPAL,
        "semilla": args.semilla, "max_pasos": args.max_pasos,
        "validez_externa_independiente": False, "fuente_declarada_impresiones": fuente,
        "mazos": informes, "duelo": {"estado": "no_evaluado"},
    }
    if getattr(args, "piloto_acotado", False):
        # Este opt-in usa las reglas locales de construcción y veta programas
        # parciales sin exigir evidencia oficial de cada impresión. No es torneo.
        doc["piloto_acotado"] = {"admitido": False, "motivos": []}
        motivos = doc["piloto_acotado"]["motivos"]
        if any(i["errores_torneo"] for i in informes):
            motivos.append("construccion_local")
        if any(i["impresiones_raza_no_verificada"] for i in informes):
            motivos.append("raza_no_verificada")
        if parciales:
            motivos.append("programas_parciales")
        if motivos:
            return (3 if "construccion_local" in motivos else 4), doc
        doc["piloto_acotado"]["admitido"] = True
    if args.modo == "torneo":
        if any(i["errores_torneo"] for i in informes):
            return 3, doc
        if parciales or any(i["estado_torneo_segun_datos_aportados"] != "valido" for i in informes):
            return 4, doc
    elif any(i["errores_laboratorio"] for i in informes):
        return 3, doc

    doc["duelo"] = _duelo(mazos, db, args.semilla, args.max_pasos)
    doc["duelo"]["traza_sha256"] = _sha(doc["duelo"])
    return (0 if doc["duelo"]["estado"] == "ok" else 5), doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mazo_a", type=Path)
    ap.add_argument("mazo_b", type=Path)
    ap.add_argument("--modo", choices=("torneo", "laboratorio"), default="torneo")
    ap.add_argument("--piloto-acotado", action="store_true",
                    help="solo laboratorio: exige construcción local y excluye programas parciales")
    ap.add_argument("--perfil", choices=(PERFIL,), default=PERFIL)
    ap.add_argument("--impresiones", type=Path, help="evidencia externa aportada, no certificación independiente")
    ap.add_argument("--semilla", type=int, required=True)
    ap.add_argument("--max-pasos", type=int, default=12000)
    ap.add_argument("--salida", type=Path, help="JSON a archivo nuevo; por defecto stdout")
    args = ap.parse_args(argv)
    if args.piloto_acotado and args.modo != "laboratorio":
        ap.error("--piloto-acotado exige --modo laboratorio; no certifica torneo")
    if not 1 <= args.max_pasos <= 100000:
        ap.error("--max-pasos debe estar entre 1 y 100000")
    if args.salida is not None and args.salida.exists():
        ap.error("--salida ya existe; no se sobrescribe")
    try:
        code, doc = ejecutar(args)
    except (OSError, ValueError, RecursionError) as exc:
        code, doc = 2, {"schema": ESQUEMA_RESULTADO, "error": str(exc), "duelo": {"estado": "no_evaluado"}}
    except (GameError, RuntimeError, TypeError) as exc:
        code, doc = 5, {"schema": ESQUEMA_RESULTADO, "error": f"{type(exc).__name__}: {exc}",
                        "duelo": {"estado": "error_motor"}}
    salida = _json_canonico(doc) + "\n"
    if args.salida is None:
        sys.stdout.write(salida)
    else:
        try:
            with args.salida.open("x", encoding="utf-8", newline="\n") as fh:
                fh.write(salida)
        except OSError as exc:
            ap.error(f"No se pudo guardar el resultado: {exc}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
