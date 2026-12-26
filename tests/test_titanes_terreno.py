"""Terreno de datos de la edicion Kaiju vs Mecha: Titanes (previo a implementar cartas).

No prueba comportamiento de cartas: verifica que la base, el catalogo y los
helpers de partida estan listos para que un agente implemente los programas.
Comprueba ademas que la base coincide con la transcripcion ``Titanes.md``.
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
from plantilla_titanes import (  # noqa: E402
    CATALOGO_TITANES, DB_TITANES, DIR_PROGRAMAS_TITANES, RUTA_DB_TITANES,
    colocar_titanes, def_de_titanes, entrada_de_titanes, partida_titanes,
)

P0 = 0


class TerrenoTitanes(unittest.TestCase):
    def test_carga_308_cartas_y_una_edicion(self):
        self.assertEqual(len(DB_TITANES), 308)
        self.assertEqual(DB_TITANES.edicion["id"], 170)
        self.assertEqual(DB_TITANES.edicion["slug"], "titanes")
        self.assertEqual(set(DB_TITANES.ediciones), {170})
        self.assertTrue(all(d.edicion_id == 170 for d in DB_TITANES.all()))

    def test_edicion_titanes_inequivoca(self):
        """La edicion esta en la DB y no se puede mezclar con otra."""
        con = sqlite3.connect(RUTA_DB_TITANES)
        try:
            meta = dict(con.execute("SELECT clave, valor FROM meta"))
            self.assertEqual(meta["edicion_id"], "170")
            self.assertEqual(meta["edicion_slug"], "titanes")
            self.assertEqual(
                meta["edicion_titulo"], "KVM - Kaiju vs Mecha: Titanes")
            self.assertEqual(meta["total_cartas"], "308")
            self.assertEqual(meta["numeracion"], "4001..4309")
            self.assertEqual(meta["fuente"], "Edicion Titanes/Titanes.md")

            filas = con.execute(
                "SELECT COUNT(*), COUNT(DISTINCT edicion_slug) "
                "FROM cartas_titanes").fetchone()
            self.assertEqual(filas, (308, 1))
            self.assertEqual(
                con.execute(
                    "SELECT DISTINCT edicion_slug FROM cartas_titanes"
                ).fetchone()[0],
                "titanes",
            )
            self.assertEqual(
                con.execute(
                    "SELECT DISTINCT edicion_titulo FROM cartas_titanes"
                ).fetchone()[0],
                "KVM - Kaiju vs Mecha: Titanes",
            )

            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "INSERT INTO cartas (id, numero, edicion_id, nombre) "
                    "VALUES (99999, '9999', 169, 'AJENA')")
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "UPDATE cartas SET edicion_id = 169 "
                    "WHERE numero = '4001'")

            self.assertEqual(
                con.execute("SELECT COUNT(*) FROM cartas").fetchone()[0], 308)
            self.assertEqual(
                con.execute(
                    "SELECT edicion_id FROM cartas WHERE numero = '4001'"
                ).fetchone()[0],
                170,
            )
        finally:
            con.rollback()
            con.close()

    def test_numeros_globales_unicos_sin_colision(self):
        numeros = [d.numero for d in DB_TITANES.all()]
        self.assertEqual(len(numeros), len(set(numeros)))
        self.assertEqual(min(int(n) for n in numeros), 4001)
        self.assertEqual(max(int(n) for n in numeros), 4309)
        # 220 no esta transcrita (portada): no hay 4220.
        self.assertNotIn("4220", set(numeros))
        self.assertEqual(def_de_titanes(4001).nombre, "Transformación")
        self.assertEqual(def_de_titanes("4001").numero, "4001")
        self.assertEqual(def_de_titanes(4309).nombre, "Pereza")
        # El helper acepta tambien el numero de archivo.
        self.assertEqual(def_de_titanes(1).numero, "4001")
        self.assertEqual(entrada_de_titanes(1)["numero_archivo"], 1)

    def test_tipos_y_recuento(self):
        tipos = {d.tipo for d in DB_TITANES.all()}
        self.assertEqual(tipos, {
            CardType.ALIADO, CardType.ARMA, CardType.ORO,
            CardType.TALISMAN, CardType.TOTEM,
        })
        recuento = {}
        for d in DB_TITANES.all():
            recuento[d.tipo] = recuento.get(d.tipo, 0) + 1
        self.assertEqual(recuento[CardType.ALIADO], 130)
        self.assertEqual(recuento[CardType.TALISMAN], 105)
        self.assertEqual(recuento[CardType.ORO], 36)
        self.assertEqual(recuento[CardType.TOTEM], 19)
        self.assertEqual(recuento[CardType.ARMA], 18)
        # Todas salvo #4286 Oro 25 Años tienen texto de habilidad impreso.
        vacias = {d.numero for d in DB_TITANES.all() if not d.habilidad.strip()}
        self.assertEqual(vacias, {"4286"})

    def test_rarezas_mapeadas(self):
        rarezas = {}
        for d in DB_TITANES.all():
            rarezas[d.rareza] = rarezas.get(d.rareza, 0) + 1
        self.assertEqual(rarezas, {
            "Ultra Real": 20,
            "Mega Real": 20,
            "Real": 40,
            "Cortesano": 60,
            "Vasallo": 60,
            "Legendaria": 10,
            "Secreta": 5,
            "Real SP": 4,
            "Promocional": 89,
        })
        self.assertNotIn("", rarezas)
        self.assertNotIn("Ultrareal", rarezas)
        self.assertNotIn("Megareal", rarezas)

    def test_razas_y_multirraza_completas(self):
        esperado = {
            "Sin Raza": 182,
            "Bestia": 14,
            "Caballero": 14,
            "Dragón": 13,
            "Eterno": 14,
            "Faerie": 13,
            "Guerrero": 11,
            "Héroe": 13,
            "Sacerdote": 15,
            "Sombra": 13,
            "Caballero/Guerrero/Héroe": 2,
            "Bestia/Dragón/Sombra": 2,
            "Eterno/Faerie/Sacerdote": 2,
        }
        real: dict[str, int] = {}
        for d in DB_TITANES.all():
            real[d.raza] = real.get(d.raza, 0) + 1
        self.assertEqual(real, esperado)
        canon = {
            "bestia", "caballero", "dragon", "eterno", "faerie",
            "guerrero", "heroe", "sacerdote", "sombra",
        }
        for d in DB_TITANES.all():
            partes = [p for p in d.raza_slug.split("/")
                      if p and p != "noraza"]
            self.assertTrue(set(partes) <= canon, (d.numero, d.raza_slug))
            if "/" in d.raza:
                self.assertEqual(len(partes), 3)
                self.assertEqual(F.razas_de(d), partes)
            self.assertNotIn(" / ", d.raza)
            self.assertNotIn(" / ", d.raza_slug)
        multirraza = {
            d.numero for d in DB_TITANES.all() if "/" in d.raza
        }
        self.assertEqual(multirraza, {
            "4275", "4276", "4277", "4287", "4288", "4289",
        })
        # Los 4 Aliados sin raza impresa quedan en Sin Raza / noraza.
        sin_raza_aliados = {
            d.numero for d in DB_TITANES.by_type(CardType.ALIADO)
            if d.raza == "Sin Raza" and d.raza_slug == "noraza"
        }
        self.assertEqual(
            sin_raza_aliados, {"4225", "4230", "4242", "4300"})

    def test_coste_de_oro_es_null_y_fuerza_solo_en_aliados(self):
        for d in DB_TITANES.all():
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
        # Única por texto impreso (Real SP y Promocional).
        dragon = def_de_titanes(4058)
        self.assertTrue(dragon.es_unica)
        self.assertIn("Única", dragon.palabras_clave)
        self.assertTrue(def_de_titanes(4266).es_unica)
        # Ultra/Mega Real marcan Única por rareza, y sus Legendarias heredan
        # por nombre exacto.
        self.assertTrue(def_de_titanes(4016).es_unica)  # Ultra Real
        self.assertTrue(def_de_titanes(4036).es_unica)  # Mega Real
        self.assertTrue(def_de_titanes(4006).es_unica)  # Voragh el Devorador L
        # Real sin texto Única no es Única.
        self.assertFalse(def_de_titanes(4060).es_unica)  # Sumi el Terrible R

    def test_catalogo_esqueleto_tiene_las_308(self):
        self.assertEqual(len(CATALOGO_TITANES["cartas"]), 308)
        for num, entrada in CATALOGO_TITANES["cartas"].items():
            self.assertIs(type(entrada["completo_carta"]), bool)
            self.assertIs(type(entrada["completo"]), bool)
            if num == "4286":
                self.assertIs(entrada.get("sin_habilidades"), True)
                self.assertEqual(entrada["texto"], "")
            else:
                self.assertTrue(entrada["texto"].strip())
                if not entrada["completo_carta"]:
                    self.assertTrue(entrada["pendiente"].strip())

    def test_cargar_catalogo_del_directorio_titanes(self):
        cat = cargar_catalogo(DIR_PROGRAMAS_TITANES)
        self.assertEqual(len(cat["cartas"]), 308)
        self.assertIn("4001", cat["cartas"])
        self.assertIn("4309", cat["cartas"])
        self.assertNotIn("4220", cat["cartas"])

    def test_partida_titanes_arranca_con_su_catalogo(self):
        g = partida_titanes(123)
        self.assertIs(g.db, DB_TITANES)
        self.assertEqual(g.programas_dir, DIR_PROGRAMAS_TITANES)
        carta = colocar_titanes(g, P0, 4006, Zone.LINEA_DEFENSA)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carta), 4)

    def test_base_coincide_con_la_transcripcion(self):
        """La DB no puede divergir del .md sin regenerar el importador."""
        from tools.importar_titanes import leer_md

        fichas = {f["numero_archivo"]: f for f in leer_md()}
        self.assertEqual(len(fichas), 308)
        for d in DB_TITANES.all():
            n = entrada_de_titanes(d.numero)["numero_archivo"]
            f = fichas[n]
            self.assertEqual(d.nombre, f["nombre"])
            self.assertEqual(d.habilidad, f["texto_habilidad"])
            self.assertEqual(
                entrada_de_titanes(d.numero)["codigo_coleccion"],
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
        con = sqlite3.connect(RUTA_DB_TITANES)
        try:
            filas = list(con.execute(
                "SELECT numero, imagen_local FROM cartas"))
        finally:
            con.close()
        self.assertEqual(len(filas), 308)
        for numero, imagen in filas:
            self.assertTrue(
                imagen.startswith("Edicion Titanes\\")
                or imagen.startswith("Edicion Titanes/"),
                (numero, imagen))
            self.assertTrue(imagen.endswith(".png"), (numero, imagen))

    def test_no_se_tocaron_las_otras_ediciones(self):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        from myl.engine import CardDb

        ayd = os.path.join(raiz, "myl_vigilantes.sqlite")
        drac = os.path.join(raiz, "myl_dracula.sqlite")
        lib = os.path.join(raiz, "myl_libertadores.sqlite")
        ony = os.path.join(raiz, "myl_onyria.sqlite")
        if os.path.exists(ayd):
            self.assertEqual(len(CardDb.load(ayd)), 302)
        if os.path.exists(drac):
            self.assertEqual(len(CardDb.load(drac)), 240)
        if os.path.exists(lib):
            self.assertEqual(len(CardDb.load(lib)), 256)
        if os.path.exists(ony):
            self.assertEqual(len(CardDb.load(ony)), 384)

    def test_motor_no_depende_de_titanes(self):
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
                    txt = fh.read().lower()
                if any(tok in txt for tok in (
                    "myl_titanes", "programas_titanes", "edicion titanes",
                    "kaiju", "kvm",
                )):
                    referencias.append(os.path.relpath(ruta, raiz))
        self.assertEqual(referencias, [])


if __name__ == "__main__":
    unittest.main()
