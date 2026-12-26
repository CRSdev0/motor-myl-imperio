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
        self.assertIsNot(g.db, DB_ONYRIA)
        self.assertIs(g.st.db, g.db)
        self.assertEqual(g.db.edicion, DB_ONYRIA.edicion)
        self.assertEqual(g.db.all(), DB_ONYRIA.all())
        self.assertEqual(g.programas_dir, DIR_PROGRAMAS_ONYRIA)
        carta = colocar_onyria(g, P0, 3001, Zone.LINEA_DEFENSA)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carta), 4)

    def test_base_coincide_con_la_transcripcion(self):
        """La DB no puede divergir del .md sin regenerar el importador."""
        from tools.importar_onyria import leer_md

        fichas = {f["numero_archivo"]: f for f in leer_md()}
        self.assertEqual(len(fichas), 384)
        # La base cruda debe conservar la transcripción importada; los
        # overlays verificados deben cambiar SOLAMENTE los campos autorizados.
        from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE
        con=sqlite3.connect(f"file:{RUTA_DB_ONYRIA}?mode=ro", uri=True)
        try:
            crudas={str(n):(h, int(f) if f not in (None,"") else None)
                    for n,h,f in con.execute("SELECT numero, habilidad, fuerza FROM cartas")}
            nombres_crudos={str(n):(i,nombre) for n,i,nombre in con.execute("SELECT numero, id, nombre FROM cartas")}
        finally:
            con.close()
        self.assertEqual(len(crudas),384)
        fotos={"3033","3267","3268"}
        for d in DB_ONYRIA.all():
            n = entrada_de_onyria(d.numero)["numero_archivo"]
            f = fichas[n]
            self.assertEqual(nombres_crudos[d.numero], (d.id,f["nombre"]),d.numero)
            if d.numero=="3231":
                # ONY132 y foil 231: fotografias oficiales coinciden; corregir
                # solo CardDef nominal, conservar nombre SQL y numero exactos.
                self.assertEqual(nombres_crudos[d.numero],(50231,"Angel Eístibus"))
                self.assertEqual(d.nombre,"Ángel Eistibus")
                self.assertEqual(def_de_onyria(3132).nombre,"Ángel Eistibus")
            elif d.numero=="3384":
                # JO-037, fotografía API 160/384, SHA 49638B4D...57CC2.
                # El SQL crudo conserva su título histórico; solo CardDef/DSL
                # se corrigen a la n impresa. No fusionar con TIT por guion.
                self.assertEqual(nombres_crudos[d.numero],(50384,"Ciempiés SP"))
                self.assertEqual(d.nombre,"Cienpiés SP")
                self.assertEqual(entrada_de_onyria(3384)["nombre"],"Cienpiés SP")
            else:
                self.assertEqual(d.nombre, f["nombre"])
            self.assertEqual(crudas[d.numero],(f["texto_habilidad"],f["fuerza"]),d.numero)
            texto_esperado=f["texto_habilidad"]
            if d.numero in fotos:
                self.assertEqual(texto_esperado.count("Indestructible."),1)
                texto_esperado=texto_esperado.replace("Indestructible.","Indesterrable.",1)
                self.assertEqual(" ".join(entrada_de_onyria(d.numero)["texto"].split()), " ".join(texto_esperado.split()))
                self.assertTrue(d.texto_flags & KW_INDESTERRABLE)
                self.assertFalse(d.texto_flags & KW_INDESTRUCTIBLE)
            if d.numero=="3209":
                # ONY 110-160 C, foil 209; ambas primarias dicen Sherlock Holmes.
                self.assertEqual(texto_esperado.count("Aliado Holmes"),1)
                texto_esperado=texto_esperado.replace("Aliado Holmes","Aliado Sherlock Holmes",1)
                self.assertEqual(" ".join(entrada_de_onyria(d.numero)["texto"].split()), " ".join(texto_esperado.split()))
            if d.numero=="3288":
                # INM-079 foto oficial 160/288. Keyword del portador, no del Arma.
                self.assertEqual(texto_esperado.count("Indestructible."),1)
                texto_esperado=texto_esperado.replace("Indestructible.","Indesterrable.",1)
                self.assertEqual(" ".join(entrada_de_onyria(d.numero)["texto"].split()), " ".join(texto_esperado.split()))
                self.assertFalse(d.texto_flags & (KW_INDESTERRABLE|KW_INDESTRUCTIBLE))
            self.assertEqual(d.habilidad,texto_esperado,d.numero)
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
            fuerza_esperada=f["fuerza"]
            if d.numero=="3124":
                self.assertEqual(fuerza_esperada,1)
                fuerza_esperada=2  # Mycroft ONY 124-160 V: foto oficial 160/124 y 160/223
            self.assertEqual(d.fuerza,fuerza_esperada,d.numero)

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
        """Cargar y ejecutar las cuatro ediciones aisladas sin archivos Onyria.
        Una referencia nominal en una rama inalcanzable no es dependencia.
        No se renombra ni elimina ninguna base ni archivo de catálogo.
        """
        import builtins
        import io
        from unittest.mock import patch
        from myl.engine import CardDb, Game
        from myl.bot.deckbuilder import construir_mazo
        raiz=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        def es_ony(path):
            p=str(path).lower().replace(chr(92),"/")
            return ("myl_onyria.sqlite" in p or "programas_onyria" in p
                    or "edicion onyria" in p)
        accesos=[]
        def protegido(fn):
            def wrapper(path,*a,**kw):
                if es_ony(path):
                    accesos.append(str(path))
                    raise FileNotFoundError("Onyria no disponible (fixture)")
                return fn(path,*a,**kw)
            return wrapper
        existe=os.path.exists
        casos=(("vigilantes","programas",302),("dracula","programas_dracula",240),
               ("libertadores","programas_libertadores",256),("titanes","programas_titanes",308))
        with patch("builtins.open",side_effect=protegido(builtins.open)), \
             patch("io.open",side_effect=protegido(io.open)), \
             patch("sqlite3.connect",side_effect=protegido(sqlite3.connect)), \
             patch("os.path.exists",side_effect=lambda p:False if es_ony(p) else existe(p)):
            for slug,programas,n in casos:
                with self.subTest(edicion=slug):
                    db=CardDb.load(os.path.join(raiz,f"myl_{slug}.sqlite"))
                    self.assertEqual(len(db),n)
                    self.assertNotIn("onyria",{x.get("slug") for x in db.ediciones.values()})
                    g=Game([construir_mazo(db,seed=111,nombre="A"),
                            construir_mazo(db,seed=112,nombre="B")],db,seed=113,
                           programas_dir=os.path.join(raiz,"datos",programas))
                    while g.pendientes_mul:
                        aa=g.acciones_legales();self.assertTrue(aa)
                        g.aplicar(aa[0])
                    self.assertFalse(g.pendientes_mul)
                    # La Vigilia inicial contiene pasos automáticos. Resolver
                    # realmente esos pasos antes de pedir acciones al árbitro.
                    g.auto_avanzar()
                    aa=g.acciones_legales();self.assertTrue(aa)
                    g.aplicar(aa[0])
                    self.assertIs(g.state.db,db)
        self.assertEqual(accesos,[])



if __name__ == "__main__":
    unittest.main()
