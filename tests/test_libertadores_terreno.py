"""Terreno de datos de la edicion Libertadores (previo a implementar cartas).

No prueba comportamiento de cartas: verifica que la base, el catalogo y los
helpers de partida estan listos para que un agente implemente los programas.
Comprueba ademas que la base coincide con la transcripcion ``Libertadores.md``.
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
from plantilla_libertadores import (  # noqa: E402
    CATALOGO_LIBERTADORES, DB_LIBERTADORES, DIR_PROGRAMAS_LIBERTADORES,
    RUTA_DB_LIBERTADORES, colocar_libertadores, def_de_libertadores,
    entrada_de_libertadores, partida_libertadores,
)

P0 = 0


class TerrenoLibertadores(unittest.TestCase):
    def test_carga_256_cartas_y_una_edicion(self):
        self.assertEqual(len(DB_LIBERTADORES), 256)
        self.assertEqual(DB_LIBERTADORES.edicion["id"], 168)
        self.assertEqual(DB_LIBERTADORES.edicion["slug"], "libertadores")
        self.assertEqual(set(DB_LIBERTADORES.ediciones), {168})
        self.assertTrue(all(d.edicion_id == 168 for d in DB_LIBERTADORES.all()))

    def test_edicion_libertadores_inequivoca(self):
        """La edicion esta en la DB y no se puede mezclar con otra."""
        con = sqlite3.connect(RUTA_DB_LIBERTADORES)
        try:
            meta = dict(con.execute("SELECT clave, valor FROM meta"))
            self.assertEqual(meta["edicion_id"], "168")
            self.assertEqual(meta["edicion_slug"], "libertadores")
            self.assertEqual(meta["edicion_titulo"], "LTD - Libertadores")
            self.assertEqual(meta["total_cartas"], "256")
            self.assertEqual(meta["numeracion"], "2001..2257")
            self.assertEqual(
                meta["fuente"], "Edicion Libertadores/Libertadores.md")

            filas = con.execute(
                "SELECT COUNT(*), COUNT(DISTINCT edicion_slug) "
                "FROM cartas_libertadores").fetchone()
            self.assertEqual(filas, (256, 1))
            self.assertEqual(
                con.execute(
                    "SELECT DISTINCT edicion_slug FROM cartas_libertadores"
                ).fetchone()[0],
                "libertadores",
            )
            self.assertEqual(
                con.execute(
                    "SELECT DISTINCT edicion_titulo FROM cartas_libertadores"
                ).fetchone()[0],
                "LTD - Libertadores",
            )

            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "INSERT INTO cartas (id, numero, edicion_id, nombre) "
                    "VALUES (99999, '9999', 167, 'AJENA')")
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute(
                    "UPDATE cartas SET edicion_id = 167 "
                    "WHERE numero = '2001'")

            self.assertEqual(
                con.execute("SELECT COUNT(*) FROM cartas").fetchone()[0], 256)
            self.assertEqual(
                con.execute(
                    "SELECT edicion_id FROM cartas WHERE numero = '2001'"
                ).fetchone()[0],
                168,
            )
        finally:
            con.rollback()
            con.close()

    def test_numeros_globales_unicos_sin_colision(self):
        numeros = [d.numero for d in DB_LIBERTADORES.all()]
        self.assertEqual(len(numeros), len(set(numeros)))
        self.assertEqual(min(int(n) for n in numeros), 2001)
        self.assertEqual(max(int(n) for n in numeros), 2257)
        # 186 no esta transcrita (el .md la trata como portada): no hay 2186.
        self.assertNotIn("2186", set(numeros))
        self.assertEqual(def_de_libertadores(2001).nombre, "Mocha Dick")
        self.assertEqual(def_de_libertadores("2001").numero, "2001")
        self.assertEqual(
            def_de_libertadores(2257).nombre, "Espíritu Desafiante")
        # El helper acepta tambien el numero de archivo.
        self.assertEqual(def_de_libertadores(1).numero, "2001")
        self.assertEqual(entrada_de_libertadores(1)["numero_archivo"], 1)

    def test_tipos_y_recuento(self):
        tipos = {d.tipo for d in DB_LIBERTADORES.all()}
        self.assertEqual(tipos, {
            CardType.ALIADO, CardType.ARMA, CardType.ORO,
            CardType.TALISMAN, CardType.TOTEM,
        })
        recuento = {}
        for d in DB_LIBERTADORES.all():
            recuento[d.tipo] = recuento.get(d.tipo, 0) + 1
        self.assertEqual(recuento[CardType.ALIADO], 142)
        self.assertEqual(recuento[CardType.TALISMAN], 47)
        self.assertEqual(recuento[CardType.ORO], 29)
        self.assertEqual(recuento[CardType.TOTEM], 20)
        self.assertEqual(recuento[CardType.ARMA], 18)
        self.assertTrue(all(d.habilidad.strip() for d in DB_LIBERTADORES.all()))

    def test_rarezas_mapeadas(self):
        rarezas = {}
        for d in DB_LIBERTADORES.all():
            rarezas[d.rareza] = rarezas.get(d.rareza, 0) + 1
        self.assertEqual(rarezas, {
            "Ultra Real": 17,
            "Mega Real": 27,
            "Real": 42,
            "Cortesano": 41,
            "Vasallo": 39,
            "Legendaria": 9,
            "Secreta": 5,
            "Real SP": 5,
            "Promocional": 71,
        })
        self.assertNotIn("", rarezas)
        self.assertNotIn("Ultrareal", rarezas)
        self.assertNotIn("Megareal", rarezas)

    def test_razas_y_multirraza_completas(self):
        esperado = {
            "Sin Raza": 122,
            "Bestia": 14,
            "Dragón": 14,
            "Faerie": 14,
            "Guerrero": 14,
            "Héroe": 14,
            "Sombra": 14,
            "Caballero": 13,
            "Eterno": 13,
            "Sacerdote": 13,
            "Bestia/Dragón/Sombra": 3,
            "Caballero/Guerrero/Héroe": 3,
            "Eterno/Faerie/Sacerdote": 3,
            "Caballero/Héroe": 2,
        }
        real: dict[str, int] = {}
        for d in DB_LIBERTADORES.all():
            real[d.raza] = real.get(d.raza, 0) + 1
        self.assertEqual(real, esperado)
        canon = {
            "bestia", "caballero", "dragon", "eterno", "faerie",
            "guerrero", "heroe", "sacerdote", "sombra",
        }
        for d in DB_LIBERTADORES.all():
            partes = [p for p in d.raza_slug.split("/")
                      if p and p != "noraza"]
            self.assertTrue(set(partes) <= canon, (d.numero, d.raza_slug))
            if "/" in d.raza:
                self.assertGreaterEqual(len(partes), 2)
                # razas_de devuelve TODAS las razas impresas, no solo la
                # primera: es lo que usan los filtros de raza.
                self.assertEqual(F.razas_de(d), partes)
        multirraza = {
            d.numero for d in DB_LIBERTADORES.all() if "/" in d.raza
        }
        self.assertEqual(multirraza, {
            "2187", "2192", "2212", "2213", "2214",
            "2226", "2227", "2228", "2255", "2256", "2257",
        })

    def test_multiraza_se_normaliza_para_filtros(self):
        kwanyip = def_de_libertadores(2212)  # 212, impreso con espacios
        self.assertEqual(kwanyip.raza, "Caballero/Guerrero/Héroe")
        self.assertEqual(
            kwanyip.raza_slug, "caballero/guerrero/heroe")
        # El .md imprime "Pacífico" en Makemake; el importador lo corrige a
        # Faerie (la lista de la edición y las cartas paralelas dan esa raza).
        makemake = def_de_libertadores(2228)
        self.assertEqual(makemake.raza, "Eterno/Faerie/Sacerdote")
        self.assertEqual(
            makemake.raza_slug, "eterno/faerie/sacerdote")
        for d in DB_LIBERTADORES.all():
            self.assertNotIn(" / ", d.raza)
            self.assertNotIn(" / ", d.raza_slug)
            self.assertNotIn("Pacífico", d.raza)

    def test_coste_de_oro_es_null_y_fuerza_solo_en_aliados(self):
        for d in DB_LIBERTADORES.all():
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
        abrazo = def_de_libertadores(2177)
        self.assertTrue(abrazo.es_unica)
        self.assertIn("Única", abrazo.palabras_clave)
        # Ultra/Mega Real marcan Única por rareza, no por texto.
        self.assertTrue(def_de_libertadores(2001).es_unica)  # U
        self.assertTrue(def_de_libertadores(2015).es_unica)  # HA Ultra Real
        self.assertTrue(def_de_libertadores(2037).es_unica)  # HA Mega Real
        # Real no es Única.
        self.assertFalse(def_de_libertadores(2045).es_unica)  # R

    def test_catalogo_esqueleto_tiene_las_256(self):
        self.assertEqual(len(CATALOGO_LIBERTADORES["cartas"]), 256)
        for entrada in CATALOGO_LIBERTADORES["cartas"].values():
            self.assertTrue(entrada["texto"].strip())
            # El esqueleto nace pendiente, pero los lotes ya pueden haber
            # completado cartas: el terreno solo exige el tipo, no el valor.
            self.assertIs(type(entrada["completo_carta"]), bool)
            self.assertIs(type(entrada["completo"]), bool)
            self.assertTrue(entrada["pendiente"].strip())

    def test_cargar_catalogo_del_directorio_libertadores(self):
        cat = cargar_catalogo(DIR_PROGRAMAS_LIBERTADORES)
        self.assertEqual(len(cat["cartas"]), 256)
        self.assertIn("2001", cat["cartas"])
        self.assertIn("2257", cat["cartas"])

    def test_partida_libertadores_arranca_con_su_catalogo(self):
        g = partida_libertadores(123)
        self.assertIs(g.db, DB_LIBERTADORES)
        self.assertEqual(g.programas_dir, DIR_PROGRAMAS_LIBERTADORES)
        carta = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carta), 5)

    def test_base_coincide_con_la_transcripcion(self):
        """La DB no puede divergir del .md sin regenerar el importador."""
        from tools.importar_libertadores import leer_md

        fichas = {f["numero_archivo"]: f for f in leer_md()}
        self.assertEqual(len(fichas), 256)
        for d in DB_LIBERTADORES.all():
            n = entrada_de_libertadores(d.numero)["numero_archivo"]
            f = fichas[n]
            self.assertEqual(d.nombre, f["nombre"])
            self.assertEqual(d.habilidad, f["texto_habilidad"])
            self.assertEqual(
                entrada_de_libertadores(d.numero)["codigo_coleccion"],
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

    def test_errata_julio_2026_aplicada(self):
        esperado = {
            "2014": ("item 26", "Al comienzo de la Vigilia oponente"),
            "2180": ("item 26", "Al comienzo de la Vigilia oponente"),
            "2029": ("item 27", "jugar Talismanes"),
            "2195": ("item 28", "Oros haya en juego"),
            "2181": ("item 29", "Desterrada del juego"),
            "2184": ("item 30", "mientras esta carta esté en juego"),
            "2117": ("item 33", "sin habilidad por el turno"),
            "2224": ("item 35", "No puede ser agrupado por efectos"),
            "2244": ("item 41",
                     "Sólo puedes utilizar esta habilidad de Tyet una vez"),
        }
        for numero, (item, frase) in esperado.items():
            d = def_de_libertadores(numero)
            e = entrada_de_libertadores(numero)
            self.assertIn(frase, d.habilidad, numero)
            self.assertIn(item, e["errata"], numero)
        # La errata de Al Abordaje tambien corrige "controles" por "haya en
        # juego" y anade "y ponlos en juego".
        abordaje = def_de_libertadores(2195).habilidad
        self.assertIn("y ponlos en juego", abordaje)
        self.assertNotIn("Oros controles", abordaje)
        # Cancha Rayada ya no prohibe jugar cualquier carta, solo Talismanes.
        cancha = def_de_libertadores(2029).habilidad
        self.assertNotIn("No se pueden jugar ni utilizar", cancha)
        # Solo las 9 entradas de Libertadores llevan errata; las demas
        # ediciones del PDF no se cuelan en esta base.
        con = sqlite3.connect(RUTA_DB_LIBERTADORES)
        try:
            filas = {r[0] for r in con.execute(
                "SELECT numero FROM cartas WHERE errata <> ''")}
        finally:
            con.close()
        self.assertEqual(filas, set(esperado))

    def test_imagenes_referenciadas(self):
        con = sqlite3.connect(RUTA_DB_LIBERTADORES)
        try:
            filas = list(con.execute(
                "SELECT numero, imagen_local FROM cartas"))
        finally:
            con.close()
        self.assertEqual(len(filas), 256)
        for numero, imagen in filas:
            self.assertTrue(
                imagen.startswith("Edicion Libertadores\\")
                or imagen.startswith("Edicion Libertadores/"),
                (numero, imagen))
            self.assertTrue(imagen.endswith(".png"), (numero, imagen))

    def test_no_se_tocaron_las_otras_ediciones(self):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        from myl.engine import CardDb

        ayd = os.path.join(raiz, "myl_vigilantes.sqlite")
        drac = os.path.join(raiz, "myl_dracula.sqlite")
        if os.path.exists(ayd):
            self.assertEqual(len(CardDb.load(ayd)), 302)
        if os.path.exists(drac):
            self.assertEqual(len(CardDb.load(drac)), 240)

    def test_motor_no_depende_de_libertadores(self):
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
                    if "libertadores" in fh.read().lower():
                        referencias.append(os.path.relpath(ruta, raiz))
        self.assertEqual(referencias, [])


if __name__ == "__main__":
    unittest.main()
