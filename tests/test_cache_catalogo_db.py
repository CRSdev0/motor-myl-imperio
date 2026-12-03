"""La cache por proceso de catalogo y CardDb no filtra estado entre llamadas.

El motor carga el catalogo de programas en cada ``Game`` y la base en cada
``CardDb.load``. Memorizarlos acelera las suites, pero solo es correcto si cada
llamada recibe estructuras mutables independientes y si un cambio en disco
invalida la cache. Estas pruebas fijan ambas cosas.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine.cards import CardDb  # noqa: E402
from myl.engine.catalogo import (  # noqa: E402
    ErrorCatalogo, cargar_catalogo,
)
from myl.engine.game import _cargar_programas  # noqa: E402


def _escribir(directorio, nombre, obj):
    ruta = os.path.join(directorio, nombre)
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)
    return ruta


def _dir_temporal():
    d = tempfile.mkdtemp()
    _escribir(d, "_comun.json",
              {"_nota": "x", "_verbos": {}, "_constructores": {}})
    _escribir(d, "base.json", {"cartas": {"1001": {"nombre": "A"}}})
    return d


def _tocar(ruta):
    """Fuerza un mtime distinto aunque el sistema tenga poca resolucion."""
    st = os.stat(ruta)
    os.utime(ruta, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))


class CacheCatalogo(unittest.TestCase):
    def test_cada_llamada_recibe_una_copia_profunda(self):
        a = cargar_catalogo()
        b = cargar_catalogo()
        clave = next(iter(a["cartas"]))
        a["cartas"][clave]["nombre"] = "MUTADO"
        self.assertNotEqual(b["cartas"][clave]["nombre"], "MUTADO")

    def test_un_cambio_en_disco_invalida_la_cache(self):
        d = _dir_temporal()
        self.assertEqual(cargar_catalogo(d)["cartas"]["1001"]["nombre"], "A")
        ruta = _escribir(d, "base.json", {"cartas": {"1001": {"nombre": "B"}}})
        _tocar(ruta)
        self.assertEqual(cargar_catalogo(d)["cartas"]["1001"]["nombre"], "B")
        _escribir(d, "lote.json", {"cartas": {"1002": {"nombre": "C"}}})
        self.assertIn("1002", cargar_catalogo(d)["cartas"])

    def test_un_fragmento_roto_falla_siempre(self):
        d = _dir_temporal()
        _escribir(d, "malo.json", {"otra": 1})
        for _ in range(2):
            with self.assertRaises(ErrorCatalogo):
                cargar_catalogo(d)


class CacheCardDb(unittest.TestCase):
    def test_dos_cargas_no_comparten_el_diccionario_mutable(self):
        a = CardDb.load()
        b = CardDb.load()
        primero = next(iter(a._defs))
        a._defs[999999] = a._defs[primero]
        a.ediciones[166]["titulo"] = "MUTADO"
        self.assertNotIn(999999, b._defs)
        self.assertNotEqual(b.ediciones[166]["titulo"], "MUTADO")

    def test_los_carddef_siguen_siendo_inmutables(self):
        db = CardDb.load()
        d = db.get(next(iter(db._defs)))
        with self.assertRaises(AttributeError):
            d.nombre = "X"


class CacheProgramas(unittest.TestCase):
    def test_dos_cargas_de_programas_son_independientes(self):
        db = CardDb.load()
        a = _cargar_programas(db)
        b = _cargar_programas(db)
        did = next(iter(a))
        a[did]["nombre"] = "MUTADO"
        self.assertNotEqual(b[did]["nombre"], "MUTADO")


if __name__ == "__main__":
    unittest.main()
