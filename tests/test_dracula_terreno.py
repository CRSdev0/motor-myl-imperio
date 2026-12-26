"""Terreno de datos de la edicion Dracula (previo a implementar cartas).

No prueba comportamiento de cartas: verifica que la base, el catalogo y los
helpers de partida estan listos para que un agente implemente los programas.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import CardType, Zone  # noqa: E402
from myl.engine.catalogo import cargar_catalogo  # noqa: E402
from plantilla_dracula import (  # noqa: E402
    CATALOGO_DRACULA, DB_DRACULA, DIR_PROGRAMAS_DRACULA, colocar_dracula,
    def_de_dracula, partida_dracula,
)

P0 = 0


class TerrenoDracula(unittest.TestCase):
    def test_carga_240_cartas_y_una_edicion(self):
        self.assertEqual(len(DB_DRACULA), 240)
        self.assertEqual(DB_DRACULA.edicion["id"], 167)
        self.assertEqual(DB_DRACULA.edicion["slug"], "dracula")
        self.assertEqual(set(DB_DRACULA.ediciones), {167})
        self.assertTrue(all(d.edicion_id == 167 for d in DB_DRACULA.all()))

    def test_numeros_globales_unicos_sin_colision(self):
        numeros = [d.numero for d in DB_DRACULA.all()]
        self.assertEqual(len(numeros), len(set(numeros)))
        self.assertEqual(min(int(n) for n in numeros), 1001)
        self.assertEqual(max(int(n) for n in numeros), 1240)
        self.assertEqual(def_de_dracula(1001).nombre, "EL LOBO")
        self.assertEqual(def_de_dracula("1001").numero, "1001")

    def test_tipos_y_rarezas_normalizadas(self):
        tipos = {d.tipo for d in DB_DRACULA.all()}
        self.assertEqual(tipos, {
            CardType.ALIADO, CardType.ARMA, CardType.ORO,
            CardType.TALISMAN, CardType.TOTEM,
        })
        rarezas = {d.rareza for d in DB_DRACULA.all()}
        self.assertIn("Ultra Real", rarezas)
        self.assertIn("Mega Real", rarezas)
        self.assertNotIn("Ultrareal", rarezas)
        self.assertNotIn("Megareal", rarezas)
        self.assertTrue(all(d.habilidad.strip() for d in DB_DRACULA.all()))

    def test_multiraza_se_normaliza_para_filtros(self):
        d = def_de_dracula(1011)
        self.assertIn("/", d.raza)
        self.assertNotIn(" / ", d.raza)
        self.assertIn("/", d.raza_slug)
        self.assertIn("caballero", d.raza_slug.split("/"))

    def test_catalogo_esqueleto_tiene_las_240(self):
        self.assertEqual(len(CATALOGO_DRACULA["cartas"]), 240)
        for entrada in CATALOGO_DRACULA["cartas"].values():
            # El esqueleto exige TEXTO en las 240; `completo_carta` es estado
            # de implementacion y cambia con los lotes. No se fija una carta
            # concreta: cualquiera puede completarse en el siguiente lote.
            self.assertTrue(entrada["texto"].strip())
            self.assertIs(type(entrada["completo_carta"]), bool)

    def test_cargar_catalogo_del_directorio_dracula(self):
        cat = cargar_catalogo(DIR_PROGRAMAS_DRACULA)
        self.assertEqual(len(cat["cartas"]), 240)
        self.assertIn("1001", cat["cartas"])

    def test_partida_dracula_arranca_con_su_catalogo(self):
        g = partida_dracula(123)
        self.assertIsNot(g.db, DB_DRACULA)
        self.assertIs(g.st.db, g.db)
        self.assertEqual(g.db.edicion, DB_DRACULA.edicion)
        self.assertEqual(g.db.all(), DB_DRACULA.all())
        self.assertEqual(g.programas_dir, DIR_PROGRAMAS_DRACULA)
        carta = colocar_dracula(g, P0, 1001, Zone.LINEA_DEFENSA)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carta), 4)

    def test_ultra_y_mega_real_marcan_unicas(self):
        lobo = def_de_dracula(1001)
        self.assertEqual(lobo.rareza, "Legendaria")
        self.assertTrue(lobo.es_unica)


if __name__ == "__main__":
    unittest.main()
