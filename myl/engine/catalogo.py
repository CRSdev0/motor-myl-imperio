"""Carga del catalogo de programas de carta desde fragmentos.

La fuente de verdad es el directorio ``datos/programas/``: ``_comun.json``
(``_nota``, ``_verbos``, ``_constructores``) y un fragmento por lote
(``base.json``, ``lote0.json``, ...), cada uno con la clave ``cartas``. Este
modulo los fusiona en un orden determinista (``base.json`` primero, el resto
por nombre) y rechaza con ``ErrorCatalogo`` un numero de carta definido en dos
fragmentos. Las claves se comparan por NUMERO de carta sin ceros a la
izquierda ("0026" y "026" son la misma carta).

Rendimiento (2026-11-20)
-----------------------
Cada fragmento se lee UNA sola vez por firma del directorio (nombre, mtime y
tamano). Antes se leia tres veces por llamada (cartas, ``reemplaza`` y
``extensiones``): con 125 fragmentos eran ~375 aperturas por partida. El
catalogo fusionado se memoriza y ``cargar_catalogo`` devuelve una copia
profunda, de modo que cada partida puede mutar sus entradas sin contaminar la
cache ni a otras partidas.
"""

from __future__ import annotations

import copy
import json
import os
from functools import lru_cache

DIR_PROGRAMAS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "datos",
    "programas",
)
ARCHIVO_COMUN = "_comun.json"
ARCHIVO_BASE = "base.json"


class ErrorCatalogo(ValueError):
    """Fragmento mal formado o carta definida en dos fragmentos."""


def listar_fragmentos(directorio: str | None = None) -> list[str]:
    """Nombres de los fragmentos de cartas, en orden de fusion."""
    directorio = os.path.abspath(directorio or DIR_PROGRAMAS)
    nombres = sorted(
        n for n in os.listdir(directorio)
        if n.endswith(".json") and n != ARCHIVO_COMUN
    )
    if ARCHIVO_BASE in nombres:
        nombres.remove(ARCHIVO_BASE)
        nombres.insert(0, ARCHIVO_BASE)
    return nombres


def _leer(ruta: str) -> dict:
    try:
        with open(ruta, encoding="utf-8") as fh:
            datos = json.load(fh)
    except ValueError as exc:
        raise ErrorCatalogo(f"{ruta}: JSON invalido: {exc}") from exc
    if not isinstance(datos, dict):
        raise ErrorCatalogo(f"{ruta}: se esperaba un objeto JSON")
    return datos


def _firma(directorio: str) -> tuple[tuple[str, int, int], ...]:
    """Huella barata del directorio: invalida la cache si cambia un fragmento."""
    partes = []
    for nombre in sorted(os.listdir(directorio)):
        if not nombre.endswith(".json"):
            continue
        st = os.stat(os.path.join(directorio, nombre))
        partes.append((nombre, st.st_mtime_ns, st.st_size))
    return tuple(partes)


@lru_cache(maxsize=8)
def _leer_directorio(
    directorio: str, firma: tuple[tuple[str, int, int], ...],
) -> tuple[dict, dict[str, dict]]:
    """``(comun, fragmentos_completos)`` leidos una sola vez.

    ``firma`` forma parte de la clave de cache; no se usa dentro, pero garantiza
    que una edicion de un fragmento invalide la entrada.
    """
    del firma  # solo clave de cache
    comun = _leer(os.path.join(directorio, ARCHIVO_COMUN))
    fragmentos: dict[str, dict] = {}
    for nombre in listar_fragmentos(directorio):
        datos = _leer(os.path.join(directorio, nombre))
        cartas = datos.get("cartas")
        if not isinstance(cartas, dict):
            raise ErrorCatalogo(f"{nombre}: falta la clave 'cartas'")
        ext = datos.get("extensiones")
        if ext is not None and (
                not isinstance(ext, dict)
                or not all(isinstance(v, dict) for v in ext.values())):
            raise ErrorCatalogo(
                f"{nombre}: 'extensiones' debe mapear numero -> objeto")
        fragmentos[nombre] = datos
    return comun, fragmentos


def cargar_fragmentos(directorio: str | None = None) -> dict[str, dict]:
    """``nombre de fragmento -> cartas`` (sin fusionar), en orden de fusion.

    Las entradas se comparten con la cache del proceso: son de solo lectura.
    """
    directorio = os.path.abspath(directorio or DIR_PROGRAMAS)
    _comun, fragmentos = _leer_directorio(directorio, _firma(directorio))
    return {nombre: datos["cartas"] for nombre, datos in fragmentos.items()}


def cargar_extensiones(directorio: str | None = None) -> dict[str, dict]:
    """``nombre de fragmento -> extensiones`` (clave opcional ``extensiones``).

    Una extension AMPLIA la entrada de una carta definida en otro fragmento
    (tipicamente ``base.json``, congelado para las referencias de Paso D) sin
    editar ese fragmento: sus campos sustituyen a los de la entrada original.

    Las entradas se comparten con la cache del proceso: son de solo lectura.
    """
    directorio = os.path.abspath(directorio or DIR_PROGRAMAS)
    _comun, fragmentos = _leer_directorio(directorio, _firma(directorio))
    return {nombre: datos["extensiones"] for nombre, datos in fragmentos.items()
            if datos.get("extensiones") is not None}


@lru_cache(maxsize=8)
def _catalogo_fusionado(
    directorio: str, firma: tuple[tuple[str, int, int], ...],
) -> dict:
    """Catalogo fusionado inmutable por convencion (se devuelve copiado)."""
    comun, fragmentos = _leer_directorio(directorio, firma)
    catalogo = dict(comun)
    cartas: dict[str, dict] = {}
    origen: dict[str, tuple[str, str]] = {}
    for nombre, datos in fragmentos.items():
        frag = datos["cartas"]
        # Un fragmento posterior puede declarar `"reemplaza": ["0257", ...]`:
        # esas cartas sustituyen a la entrada previa (p. ej. completar una carta
        # parcial de base.json) sin duplicar el numero en el catalogo.
        reemplaza = {
            str(n).lstrip("0") for n in datos.get("reemplaza", ())
        }
        for clave, entrada in frag.items():
            num = str(clave).lstrip("0")
            if num in origen and num in reemplaza:
                cartas.pop(origen[num][1], None)
                del origen[num]
            if num in origen:
                previo = origen[num]
                raise ErrorCatalogo(
                    f"carta #{num} definida en dos fragmentos: "
                    f"{previo[0]} (clave {previo[1]!r}) y {nombre} "
                    f"(clave {clave!r})"
                )
            origen[num] = (nombre, clave)
            cartas[clave] = entrada
    extendidas: dict[str, str] = {}
    for nombre, datos in fragmentos.items():
        ext = datos.get("extensiones")
        if ext is None:
            continue
        for clave, campos in ext.items():
            num = str(clave).lstrip("0")
            if num not in origen:
                raise ErrorCatalogo(
                    f"{nombre}: extension de #{num}, que ningun fragmento define")
            if origen[num][0] == nombre:
                raise ErrorCatalogo(
                    f"{nombre}: #{num} se define y se extiende en el mismo fragmento")
            if num in extendidas:
                raise ErrorCatalogo(
                    f"carta #{num} extendida en dos fragmentos: "
                    f"{extendidas[num]} y {nombre}")
            extendidas[num] = nombre
            clave_carta = origen[num][1]
            cartas[clave_carta] = {**cartas[clave_carta], **campos}
    catalogo["cartas"] = cartas
    return catalogo


def cargar_catalogo(directorio: str | None = None) -> dict:
    """Catalogo fusionado: ``{_nota, _verbos, _constructores, cartas}``.

    Forma identica a la del antiguo ``programas_6b.json``. Devuelve una copia
    profunda: quien la reciba puede mutarla sin afectar a la cache del proceso.
    """
    directorio = os.path.abspath(directorio or DIR_PROGRAMAS)
    return copy.deepcopy(
        _catalogo_fusionado(directorio, _firma(directorio)))
