from contextlib import closing
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from myl.engine.cards import CardDb, CardType
from myl.engine.torneo import validar_torneo, _perfil, _razas_impresas


class Carta:
    def __init__(self, i, nombre, tipo, unica=False, raza="dragon"):
        self.id, self.nombre, self.tipo = i, nombre, tipo
        self.es_unica, self.raza_slug, self.raza = unica, raza, raza
        self.flags, self.habilidad, self.sin_limite_copias = 0, "", False
        self.es_oro_inicial = tipo is CardType.ORO and nombre == "Inicial"


class Mazo:
    def __init__(self):
        self.main = list(range(50))
        self.side = []
        self.db = {i: Carta(i, "Inicial" if i == 49 else f"Carta {i}",
                            CardType.ALIADO if i < 17 else CardType.ORO)
                   for i in self.main}


class Competitivo(unittest.TestCase):
    def test_copia_no_certifica_impresion(self):
        m = Mazo()
        self.assertEqual(validar_torneo(m).estado, "no_verificado")
        self.assertEqual(validar_torneo(m, impresiones_verificadas=m.db).estado, "valido")

    def test_banlist_y_reimpresiones_del_oro_dracula(self):
        m = Mazo()
        for i in (50, 51, 52):
            m.db[i] = Carta(i, "Drácula", CardType.ORO, unica=True)
        m.side = [50, 51]
        self.assertEqual(validar_torneo(m, impresiones_verificadas=m.db).estado, "valido")
        m.side.append(52)
        self.assertEqual(validar_torneo(m).estado, "ilegal")

    def test_prohibida_en_banquillo_y_homonimo_no_certificado(self):
        m = Mazo()
        m.db[50] = Carta(50, "Drácula", CardType.ALIADO)
        m.side = [50]
        self.assertIn(50, validar_torneo(m, impresiones_verificadas=m.db).impresiones_no_verificadas)
        m.db[51] = Carta(51, "Momificar", CardType.TALISMAN)
        m.side.append(51)
        self.assertTrue(any("Momificar" in e for e in validar_torneo(m).errores))

    def test_racial_minimos_pre_y_post_banquillo(self):
        m = Mazo()
        m.db[0].raza_slug = "sombra"
        self.assertTrue(any("raza" in e for e in validar_torneo(m).errores))
        m.db[0].tipo = CardType.ORO
        self.assertTrue(any("17" in e for e in validar_torneo(m).errores))
        self.assertTrue(any("raza" in e for e in validar_torneo(m, raza_original="sombra").errores))

    def test_cupo_cuenta_copias_de_aliados_sin_raza_no_otros_tipos(self):
        for n in (0, 3, 4, 5):
            with self.subTest(copias=n):
                m = Mazo()
                m.db[0].raza = "Sin Raza"
                m.db[0].raza_slug = "noraza"
                m.db[0].sin_limite_copias = True  # Exención por nombre no exime el cupo racial.
                if n:
                    m.main[:n] = [0] * n
                else:
                    m.db[0].raza = m.db[0].raza_slug = "dragon"
                for i, tipo in ((17, CardType.ARMA), (18, CardType.TOTEM),
                               (19, CardType.TALISMAN), (20, CardType.ORO)):
                    m.db[i].tipo = tipo
                    m.db[i].raza = m.db[i].raza_slug = "Sin Raza"
                r = validar_torneo(m, impresiones_verificadas=m.db)
                self.assertEqual(r.aliados_sin_raza_principal, n)
                self.assertEqual(r.estado, "ilegal" if n == 5 else "valido")

    def test_reimpresiones_cuentan_por_copia_y_conservan_evidencia_individual(self):
        m = Mazo()
        # Dos fichas de una misma carta, más tres de otra: cinco copias,
        # sin exceder el límite de tres por nombre.
        for i, nombre in ((0, "Neutral"), (1, "Neutral"), (2, "Otro Neutral")):
            m.db[i] = Carta(i, nombre, CardType.ALIADO, raza="Sin Raza")
        m.main[3:5] = [2, 2]
        r = validar_torneo(m, impresiones_verificadas=set(m.db) - {1})
        self.assertEqual(r.aliados_sin_raza_principal, 5)
        self.assertEqual(r.impresiones_no_verificadas, (1,))
        self.assertEqual(len(r.errores), 1)

    def test_banquillo_no_suma_neutros_y_revalida_principal_y_raza_original(self):
        m = Mazo()
        for i in (0, 1, 2, 3):
            m.db[i].raza = "Sin Raza"
            m.db[i].raza_slug = "noraza"
        m.db[50] = Carta(50, "Neutral del banquillo", CardType.ALIADO, raza="Sin Raza")
        m.side = [50]
        previo = validar_torneo(m, impresiones_verificadas=m.db)
        self.assertEqual(previo.aliados_sin_raza_principal, 4)
        self.assertEqual(previo.estado, "valido")
        m.main[4], m.side[0] = m.side[0], m.main[4]
        despues = validar_torneo(m, impresiones_verificadas=m.db, raza_original="dragon")
        self.assertEqual(despues.estado, "ilegal")
        self.assertEqual(despues.aliados_sin_raza_principal, 5)
        m.main[4], m.side[0] = m.side[0], m.main[4]
        m.db[50].raza = m.db[50].raza_slug = "sombra"
        self.assertTrue(any("banquillo" in e for e in validar_torneo(m).errores))

    def test_segunda_raza_y_multirraza_no_desaparecen_por_slug_abreviado(self):
        m = Mazo()
        m.db[0].raza = m.db[0].raza_slug = "sombra"
        self.assertEqual(validar_torneo(m).estado, "ilegal")
        m.db[0].raza = "Dragón / Sombra"
        m.db[0].raza_slug = "dragon"
        self.assertEqual(validar_torneo(m).estado, "ilegal")

    def test_raza_catalogal_ausente_no_equivale_a_neutra_aunque_haya_evidencia(self):
        m = Mazo()
        c = m.db[0]
        c.raza, c.raza_slug = "Sin Raza", "noraza"   # Defaults históricos para jugar.
        c.raza_catalogo_original = (None, "")
        r = validar_torneo(m, impresiones_verificadas=m.db)
        self.assertEqual(r.estado, "no_verificado")
        self.assertEqual(r.aliados_sin_raza_principal, 0)
        self.assertEqual(r.impresiones_no_verificadas, ())
        self.assertEqual(r.impresiones_raza_no_verificada, (0,))
        c.raza_catalogo_original = ("Dragón", None)  # Hay evidencia por el nombre.
        self.assertEqual(validar_torneo(m, impresiones_verificadas=m.db).estado, "valido")
        c.raza_catalogo_original = ("Sin Raza", "sombra")  # Campos incompatibles.
        self.assertEqual(validar_torneo(m, impresiones_verificadas=m.db).estado, "no_verificado")

    def test_sqlite_copia_no_inventa_sin_raza_en_el_validador(self):
        fuente = Path(__file__).resolve().parents[1] / "myl_vigilantes.sqlite"
        base = CardDb.load(str(fuente))
        id_aliado = next(d.id for d in base.all()
                         if d.tipo is CardType.ALIADO and _razas_impresas(d))
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "copia.sqlite"
            shutil.copyfile(fuente, f)
            with closing(sqlite3.connect(f)) as con:
                con.execute("UPDATE cartas SET raza='', raza_slug='' WHERE id=?", (id_aliado,))
                con.commit()
            carta = CardDb.load(str(f)).get(id_aliado)
            self.assertEqual((carta.raza, carta.raza_slug), ("Sin Raza", "noraza"))
            self.assertEqual(carta.raza_catalogo_original, ("", ""))
            self.assertIsNone(_razas_impresas(carta))

    def test_51_filas_mas_alias_y_ortografia(self):
        r = _perfil()
        self.assertEqual(len(r), 52)
        self.assertEqual(r["sherlockholmes"], r["sherlokholmes"])
        self.assertEqual(r["gurzil"], (1, None))


if __name__ == "__main__":
    unittest.main()

