"""Terreno de datos de la edicion Onyria (previo a implementar cartas).

No prueba comportamiento de cartas: verifica que la base, el catalogo y los
helpers de partida estan listos para que un agente implemente los programas.
Comprueba ademas que la base coincide con la transcripcion ``Onyria.md``.
"""
from __future__ import annotations

import os
import sqlite3
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import CardType, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.catalogo import cargar_catalogo  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    CATALOGO_ONYRIA, DB_ONYRIA, DIR_PROGRAMAS_ONYRIA, RUTA_DB_ONYRIA,
    colocar_onyria, def_de_onyria, entrada_de_onyria, partida_onyria,
)

P0 = 0


class TerrenoOnyria(unittest.TestCase):
    def test_carga_384_cartas_y_una_edicion(self):
        self.assertEqual(len(DB_ONYRIA), 384)
        self.assertEqual(DB_ONYRIA.edicion["id"], 169)
        self.assertEqual(DB_ONYRIA.edicion["slug"], "onyria")
        self.assertEqual(set(DB_ONYRIA.ediciones), {169})
        self.assertTrue(all(d.edicion_id == 169 for d in DB_ONYRIA.all()))

    def test_edicion_onyria_inequivoca(self):
        """La edicion esta en la DB y no se puede mezclar con otra."""
        con = sqlite3.connect(RUTA_DB_ONYRIA)
        try:
            meta = dict(con.execute("SELECT clave, valor FROM meta"))
            self.assertEqual(meta["edicion_id"], "169")
            self.assertEqual(meta["edicion_slug"], "onyria")
            self.assertEqual(meta["edicion_titulo"], "ONY - Onyria")
            self.assertEqual(meta["total_cartas"], "384")
            self.assertEqual(meta["numeracion"], "3001..3385")
            self.assertEqual(meta["fuente"], "Edicion Onyria/Onyria.md")

            filas = con.execute(
                "SELECT COUNT(*), COUNT(DISTINCT edicion_slug) "
                "FROM cartas_onyria").fetchone()
            self.assertEqual(filas, (384, 1))
            self.assertEqual(
                con.execute(
                    "SELECT DISTINCT edicion_slug FROM cartas_onyria"
                ).fetchone()[0],
                "onyria",
            )
            self.assertEqual(
                con.execute(
                    "SELECT DISTINCT edicion_titulo FROM cartas_onyria"
                ).fetchone()[0],
                "ONY - Onyria",
            )

            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "INSERT INTO cartas (id, numero, edicion_id, nombre) "
                    "VALUES (99999, '9999', 168, 'AJENA')")
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "UPDATE cartas SET edicion_id = 168 "
                    "WHERE numero = '3001'")

            self.assertEqual(
                con.execute("SELECT COUNT(*) FROM cartas").fetchone()[0], 384)
            self.assertEqual(
                con.execute(
                    "SELECT edicion_id FROM cartas WHERE numero = '3001'"
                ).fetchone()[0],
                169,
            )
        finally:
            con.rollback()
            con.close()

    def test_numeros_globales_unicos_sin_colision(self):
        numeros = [d.numero for d in DB_ONYRIA.all()]
        self.assertEqual(len(numeros), len(set(numeros)))
        self.assertEqual(min(int(n) for n in numeros), 3001)
        self.assertEqual(max(int(n) for n in numeros), 3385)
        # 310 no esta transcrita (portada): no hay 3310.
        self.assertNotIn("3310", set(numeros))
        self.assertEqual(def_de_onyria(3001).nombre, "El Monstruo")
        self.assertEqual(def_de_onyria("3001").numero, "3001")
        self.assertEqual(def_de_onyria(3385).nombre, "Red de Plata")
        # El helper acepta tambien el numero de archivo.
        self.assertEqual(def_de_onyria(1).numero, "3001")
        self.assertEqual(entrada_de_onyria(1)["numero_archivo"], 1)

    def test_tipos_y_recuento(self):
        tipos = {d.tipo for d in DB_ONYRIA.all()}
        self.assertEqual(tipos, {
            CardType.ALIADO, CardType.ARMA, CardType.ORO,
            CardType.TALISMAN, CardType.TOTEM,
        })
        recuento = {}
        for d in DB_ONYRIA.all():
            recuento[d.tipo] = recuento.get(d.tipo, 0) + 1
        self.assertEqual(recuento[CardType.ALIADO], 208)
        self.assertEqual(recuento[CardType.TALISMAN], 75)
        self.assertEqual(recuento[CardType.ORO], 58)
        self.assertEqual(recuento[CardType.TOTEM], 22)
        self.assertEqual(recuento[CardType.ARMA], 21)
        self.assertTrue(all(d.habilidad.strip() for d in DB_ONYRIA.all()))

    def test_rarezas_mapeadas(self):
        rarezas = {}
        for d in DB_ONYRIA.all():
            rarezas[d.rareza] = rarezas.get(d.rareza, 0) + 1
        self.assertEqual(rarezas, {
            "Ultra Real": 14,
            "Mega Real": 19,
            "Real": 39,
            "Cortesano": 80,
            "Vasallo": 80,
            "Legendaria": 9,
            "Secreta": 5,
            "Real SP": 8,
            "Inmortal": 50,
            "Promocional": 80,
        })
        self.assertNotIn("", rarezas)
        self.assertNotIn("Ultrareal", rarezas)
        self.assertNotIn("Megareal", rarezas)

    def test_razas_y_multirraza_completas(self):
        esperado = {
            "Sin Raza": 181,
            "Bestia": 22,
            "Caballero": 20,
            "Dragón": 21,
            "Eterno": 21,
            "Faerie": 22,
            "Guerrero": 22,
            "Héroe": 22,
            "Sacerdote": 22,
            "Sombra": 21,
            "Caballero/Guerrero": 2,
            "Dragón/Sombra": 1,
            "Bestia/Faerie": 1,
            "Eterno/Héroe": 2,
            "Caballero/Sacerdote": 1,
            "Bestia/Guerrero": 1,
            "Faerie/Sacerdote": 1,
            "Caballero/Sombra": 1,
        }
        real: dict[str, int] = {}
        for d in DB_ONYRIA.all():
            real[d.raza] = real.get(d.raza, 0) + 1
        self.assertEqual(real, esperado)
        canon = {
            "bestia", "caballero", "dragon", "eterno", "faerie",
            "guerrero", "heroe", "sacerdote", "sombra",
        }
        for d in DB_ONYRIA.all():
            partes = [p for p in d.raza_slug.split("/")
                      if p and p != "noraza"]
            self.assertTrue(set(partes) <= canon, (d.numero, d.raza_slug))
            if "/" in d.raza:
                self.assertGreaterEqual(len(partes), 2)
                self.assertEqual(F.razas_de(d), partes)
            self.assertNotIn(" / ", d.raza)
            self.assertNotIn(" / ", d.raza_slug)
        multirraza = {
            d.numero for d in DB_ONYRIA.all() if "/" in d.raza
        }
        self.assertEqual(multirraza, {
            "3335", "3336", "3337", "3348", "3349",
            "3356", "3362", "3363", "3364", "3365",
        })
        # Los 5 Aliados sin raza impresa quedan en Sin Raza / noraza.
        sin_raza_aliados = {
            d.numero for d in DB_ONYRIA.by_type(CardType.ALIADO)
            if d.raza == "Sin Raza" and d.raza_slug == "noraza"
        }
        self.assertEqual(
            sin_raza_aliados, {"3278", "3279", "3321", "3333", "3351"})

    def test_coste_de_oro_es_null_y_fuerza_solo_en_aliados(self):
        for d in DB_ONYRIA.all():
            if d.tipo is CardType.ORO:
                self.assertIsNone(d.coste_oro)
                self.assertIsNone(d.fuerza)
            else:
                self.assertIsNotNone(d.coste_oro)
                if d.tipo is CardType.ALIADO:
                    self.assertIsNotNone(d.fuerza)
                else:
                    self.assertIsNone(d.fuerza)

    def test_unicas_por_texto_y_por_rareza(self):
        # Única por texto impreso.
        viaje = def_de_onyria(3108)
        self.assertTrue(viaje.es_unica)
        self.assertIn("Única", viaje.palabras_clave)
        # Ultra/Mega Real marcan Única por rareza, y sus Legendarias heredan
        # por nombre exacto.
        self.assertTrue(def_de_onyria(3001).es_unica)  # Ultra Real
        self.assertTrue(def_de_onyria(3018).es_unica)  # Mega Real
        self.assertTrue(def_de_onyria(3161).es_unica)  # El Monstruo L
        # Real sin texto Única no es Única.
        self.assertFalse(def_de_onyria(3040).es_unica)  # Devil Owl R

    def test_catalogo_esqueleto_tiene_las_384(self):
        self.assertEqual(len(CATALOGO_ONYRIA["cartas"]), 384)
        for entrada in CATALOGO_ONYRIA["cartas"].values():
            self.assertTrue(entrada["texto"].strip())
            self.assertIs(type(entrada["completo_carta"]), bool)
            self.assertIs(type(entrada["completo"]), bool)
            self.assertTrue(entrada["pendiente"].strip())

    def test_cargar_catalogo_del_directorio_onyria(self):
        cat = cargar_catalogo(DIR_PROGRAMAS_ONYRIA)
        self.assertEqual(len(cat["cartas"]), 384)
        self.assertIn("3001", cat["cartas"])
        self.assertIn("3385", cat["cartas"])
        self.assertNotIn("3310", cat["cartas"])

    def test_partida_onyria_arranca_con_su_catalogo(self):
        g = partida_onyria(123)
        self.assertIs(g.db, DB_ONYRIA)
        self.assertEqual(g.programas_dir, DIR_PROGRAMAS_ONYRIA)
        carta = colocar_onyria(g, P0, 3001, Zone.LINEA_DEFENSA)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carta), 4)

    def test_base_coincide_con_la_transcripcion(self):
        """La DB no puede divergir del .md sin regenerar el importador."""
        from tools.importar_onyria import leer_md

        fichas = {f["numero_archivo"]: f for f in leer_md()}
        self.assertEqual(len(fichas), 384)
        for d in DB_ONYRIA.all():
            n = entrada_de_onyria(d.numero)["numero_archivo"]
            f = fichas[n]
            self.assertEqual(d.nombre, f["nombre"])
            self.assertEqual(d.habilidad, f["texto_habilidad"])
            self.assertEqual(
                entrada_de_onyria(d.numero)["codigo_coleccion"],
                f["codigo_coleccion"])
            self.assertEqual(d.tipo.value, f["tipo"])
            self.assertEqual(d.raza, f["raza"])
            self.assertEqual(d.raza_slug, f["raza_slug"])
            self.assertEqual(d.rareza, f["rareza"])
            self.assertEqual(d.ilustrador, f["ilustrador"])
            self.assertEqual(d.sabores, f["texto_lore"])
            if d.tipo is not CardType.ORO:
                self.assertEqual(d.coste_oro, f["coste"])
            self.assertEqual(d.fuerza, f["fuerza"])

    def test_imagenes_referenciadas(self):
        con = sqlite3.connect(RUTA_DB_ONYRIA)
        try:
            filas = list(con.execute(
                "SELECT numero, imagen_local FROM cartas"))
        finally:
            con.close()
        self.assertEqual(len(filas), 384)
        for numero, imagen in filas:
            self.assertTrue(
                imagen.startswith("Edicion Onyria\\")
                or imagen.startswith("Edicion Onyria/"),
                (numero, imagen))
            self.assertTrue(imagen.endswith(".png"), (numero, imagen))

    def test_no_se_tocaron_las_otras_ediciones(self):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        from myl.engine import CardDb

        ayd = os.path.join(raiz, "myl_vigilantes.sqlite")
        drac = os.path.join(raiz, "myl_dracula.sqlite")
        lib = os.path.join(raiz, "myl_libertadores.sqlite")
        if os.path.exists(ayd):
            self.assertEqual(len(CardDb.load(ayd)), 302)
        if os.path.exists(drac):
            self.assertEqual(len(CardDb.load(drac)), 240)
        if os.path.exists(lib):
            self.assertEqual(len(CardDb.load(lib)), 256)

    def test_motor_no_depende_de_onyria(self):
        """La edicion es data-only: retirarla no exige tocar el motor."""
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        motor = os.path.join(raiz, "myl")
        referencias = []
        for root, dirs, files in os.walk(motor):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for nombre in files:
                if not nombre.endswith(".py"):
                    continue
                ruta = os.path.join(root, nombre)
                with open(ruta, encoding="utf-8", errors="replace") as fh:
                    if "onyria" in fh.read().lower():
                        referencias.append(os.path.relpath(ruta, raiz))
        self.assertEqual(referencias, [])


if __name__ == "__main__":
    unittest.main()
