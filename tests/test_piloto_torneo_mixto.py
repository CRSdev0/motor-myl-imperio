"""Contrato del CLI mixto, con cartas reales y evidencia sintética explícita."""
from __future__ import annotations

from collections import Counter
import json
import os
from pathlib import Path
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb
from myl.engine.cards import CardType
from myl.engine.torneo import _nombre, _perfil, _razas_impresas
from tools import simular_torneo_mixto as cli


class PilotoTorneoMixto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db, partes, cls.indice = cli._cargar_bases()
        cls.db = db
        parciales = cli._parciales(partes, {d.id for d in db.all()})
        defs = {d.id: d for d in db.all()
                if _nombre(d.nombre) not in _perfil() and d.id not in parciales}
        # Los casos CLI insertan copias neutras reales a partir de un principal monorraza.
        sin_raza = {i: d for i, d in defs.items()
                    if d.tipo is CardType.ALIADO and _razas_impresas(d) == frozenset()}
        pool = CardDb({i: d for i, d in defs.items() if i not in sin_raza}, db.edicion, db.ediciones)
        cls.neutrales = list({ _nombre(d.nombre): i for i, d in sin_raza.items() }.values())
        assert len(cls.neutrales) >= 6
        cls.mazos = []
        for seed, raza in ((191, "caballero"), (192, "sombra")):
            aceptado = None
            for k in range(40):
                candidato = construir_mazo(pool, seed + 97 * k, raza=raza, racial=True, nombre=raza)
                candidato.db = db
                candidatos_lado = [d.id for d in defs.values() if d.es_oro_inicial
                                    and _nombre(d.nombre) not in {_nombre(db.get(i).nombre) for i in candidato.main}]
                lado = next((i for i in candidatos_lado), None)
                if lado is None or len({db.get(d).edicion_id for d in candidato.main}) < 2:
                    continue
                candidato.side = [lado]
                usados = set(candidato.main + candidato.side)
                informe = candidato.validar_torneo(impresiones_verificadas=usados)
                if informe.estado == "valido":
                    aceptado = candidato
                    break
            if aceptado is None:
                raise AssertionError(f"Sin ficha de prueba mixta legal para {raza}")
            mazo = aceptado
            cls.mazos.append(({"schema": cli.ESQUEMA_MAZO, "nombre": mazo.nombre,
                               "principal": cls.pila(mazo.main), "banquillo": cls.pila(mazo.side)}, usados))
        cls.evidencia = cls.evidenciar(cls.mazos[0][1] | cls.mazos[1][1])

    @classmethod
    def pila(cls, ids):
        return [dict(cli._ref_print(cls.db, i), copias=n) for i, n in Counter(ids).items()]

    @classmethod
    def evidenciar(cls, ids):
        return {"schema": cli.ESQUEMA_EVIDENCIA, "perfil": cli.PERFIL,
                "fuente_declarada": "fixture sintético; no verificación oficial",
                "impresiones": [cli._ref_print(cls.db, i) for i in sorted(ids)]}

    def setUp(self):
        self.dir = self.enterContext(tempfile.TemporaryDirectory())
        self.a, self.b, self.ver = (Path(self.dir) / p for p in ("a.json", "b.json", "ver.json"))
        self.a.write_text(json.dumps(self.mazos[0][0]), encoding="utf-8")
        self.b.write_text(json.dumps(self.mazos[1][0]), encoding="utf-8")
        self.ver.write_text(json.dumps(self.evidencia), encoding="utf-8")

    def correr(self, *args, hashseed="1", esperado=0):
        cmd = [sys.executable, "-B", str(ROOT / "tools" / "simular_torneo_mixto.py"),
               str(self.a), str(self.b), "--semilla", "610203", *args]
        p = subprocess.run(cmd, cwd=self.dir, capture_output=True, timeout=30,
                           env={**os.environ, "PYTHONHASHSEED": hashseed}, check=False)
        self.assertEqual(p.returncode, esperado, (p.stdout[:1000], p.stderr))
        return json.loads(p.stdout), p.stdout

    def correr_con_parciales(self, ids, *args, esperado=0):
        """Como ``correr``, con ``ids`` declaradas parciales: el catálogo ya no
        tiene ninguna carta parcial y el rechazo debe seguir probado."""
        real = cli._parciales
        salida = io.StringIO()
        with mock.patch.object(
                cli, "_parciales",
                lambda partes, pedidos: real(partes, pedidos) | (set(ids) & set(pedidos))), \
                contextlib.redirect_stdout(salida):
            codigo = cli.main([str(self.a), str(self.b), "--semilla", "610203", *args])
        self.assertEqual(codigo, esperado, salida.getvalue()[:1000])
        return json.loads(salida.getvalue()), salida.getvalue()

    def test_catalogo_sin_programas_parciales(self):
        db, partes, _ = cli._cargar_bases()
        self.assertEqual(cli._parciales(partes, {d.id for d in db.all()}), set())

    def test_mismos_mazos_y_semilla_producen_json_identico_en_dos_procesos(self):
        doc, raw = self.correr("--impresiones", str(self.ver), hashseed="1")
        _, raw2 = self.correr("--impresiones", str(self.ver), hashseed="773")
        self.assertEqual(raw, raw2)
        self.assertEqual(doc["duelo"]["estado"], "ok")
        self.assertGreater(doc["duelo"]["pasos"], 20)
        self.assertIsNotNone(doc["duelo"]["ganador"])
        self.assertFalse(doc["validez_externa_independiente"])
        self.assertTrue(all(m["estado_torneo_segun_datos_aportados"] == "valido" for m in doc["mazos"]))
        self.assertTrue(all(m["banquillo"] and len(m["ediciones"]) > 1 for m in doc["mazos"]))

    def test_sin_evidencia_bloquea_torneo_pero_no_laboratorio(self):
        d, _ = self.correr(esperado=4)
        self.assertEqual(d["duelo"]["estado"], "no_evaluado")
        self.assertTrue(d["mazos"][0]["impresiones_no_verificadas"])
        d, _ = self.correr("--modo", "laboratorio")
        self.assertEqual(d["duelo"]["estado"], "ok")
        self.assertEqual(d["mazos"][0]["estado_torneo_segun_datos_aportados"], "no_verificado")

    def test_evidencia_no_cubre_el_banquillo_por_omision(self):
        lista = dict(self.evidencia)
        no_verificada = self.mazos[0][0]["banquillo"][0]
        ref = {k: no_verificada[k] for k in ("edicion", "numero")}
        lista["impresiones"] = [r for r in lista["impresiones"] if r != ref]
        self.ver.write_text(json.dumps(lista), encoding="utf-8")
        d, _ = self.correr("--impresiones", str(self.ver), esperado=4)
        self.assertIn(ref, d["mazos"][0]["impresiones_no_verificadas"])

    def test_torneo_bloquea_programa_parcial_aun_con_evidencia(self):
        chestnut = next(d for d in self.db.all() if _nombre(d.nombre) == "chestnuthill")
        mazo = dict(self.mazos[0][0])
        mazo["banquillo"] = self.pila([chestnut.id])
        self.a.write_text(json.dumps(mazo), encoding="utf-8")
        ids = self.mazos[0][1] | self.mazos[1][1] | {chestnut.id}
        self.ver.write_text(json.dumps(self.evidenciar(ids)), encoding="utf-8")
        d, _ = self.correr_con_parciales({chestnut.id}, "--impresiones", str(self.ver), esperado=4)
        self.assertEqual(d["duelo"]["estado"], "no_evaluado")
        self.assertEqual(d["mazos"][0]["estado_torneo_segun_datos_aportados"], "valido")
        self.assertEqual(d["mazos"][0]["programas_parciales_declarados"],
                         [cli._ref_print(self.db, chestnut.id)])

    def test_carta_prohibida_en_banquillo_no_juega(self):
        momificar = next(d for d in self.db.all() if _nombre(d.nombre) == "momificar")
        mazo = dict(self.mazos[0][0])
        mazo["banquillo"] = self.pila([momificar.id])
        self.a.write_text(json.dumps(mazo), encoding="utf-8")
        d, _ = self.correr(esperado=3)
        self.assertEqual(d["duelo"]["estado"], "no_evaluado")
        self.assertTrue(any("Momificar" in e for e in d["mazos"][0]["errores_torneo"]))

    def test_impresion_incorrecta_no_se_sustituye_por_nombre_o_numero(self):
        mazo = dict(self.mazos[0][0])
        mazo["banquillo"] = [{"edicion": "onyria", "numero": "1002", "copias": 1}]
        self.a.write_text(json.dumps(mazo), encoding="utf-8")
        d, _ = self.correr(esperado=2)
        self.assertIn("Impresión desconocida", d["error"])

    def test_rechaza_booleanos_y_claves_duplicadas(self):
        mazo = dict(self.mazos[0][0])
        mazo["banquillo"] = [dict(mazo["banquillo"][0], copias=True)]
        self.a.write_text(json.dumps(mazo), encoding="utf-8")
        doc, _ = self.correr(esperado=2)
        self.assertIn("entero", doc["error"])
        self.a.write_text('{"schema":1,"schema":2}', encoding="utf-8")
        doc, _ = self.correr(esperado=2)
        self.assertIn("duplicada", doc["error"])

    def test_cupo_de_cuatro_en_cli_y_laboratorio_sigue_independiente(self):
        mazo = dict(self.mazos[0][0])
        principal = [dict(f) for f in mazo["principal"]]
        por_ref = {(f["edicion"], f["numero"]): f for f in principal}
        candidatos = [f for f in principal if f["copias"] == 1 and
                      self.db.get(self.indice[(f["edicion"], cli._numero(f["numero"]))]).tipo
                      is CardType.ALIADO]
        self.assertGreaterEqual(len(candidatos), 5)
        for n in (0, 3, 4, 5):
            with self.subTest(neutros=n):
                fuera = {(f["edicion"], f["numero"]) for f in candidatos[:n]}
                actuales = [dict(f) for clave, f in por_ref.items() if clave not in fuera]
                nuevos = self.neutrales[:n]
                actuales += self.pila(nuevos)
                mazo["principal"] = actuales
                # Deja otro neutro en el banquillo: no se suma al cupo.
                mazo["banquillo"] = self.pila([self.neutrales[5]])
                ids = self.mazos[0][1] | self.mazos[1][1] | set(nuevos) | {self.neutrales[5]}
                self.a.write_text(json.dumps(mazo), encoding="utf-8")
                self.ver.write_text(json.dumps(self.evidenciar(ids)), encoding="utf-8")
                d, _ = self.correr("--impresiones", str(self.ver), "--max-pasos", "1",
                                   esperado=3 if n == 5 else 5)
                self.assertEqual(d["tope_aliados_sin_raza_principal"], 4)
                self.assertEqual(d["mazos"][0]["aliados_sin_raza_principal"], n)
                self.assertEqual(d["duelo"]["estado"], "no_evaluado" if n == 5 else "limite")
                if n == 5:
                    d, _ = self.correr("--modo", "laboratorio", "--max-pasos", "1", esperado=5)
                    self.assertEqual(d["duelo"]["estado"], "limite")
                    self.assertEqual(d["mazos"][0]["errores_laboratorio"], [])

    def test_piloto_acotado_admite_formato_local_sin_certificar_impresiones(self):
        d, _ = self.correr("--modo", "laboratorio", "--piloto-acotado")
        self.assertEqual(d["piloto_acotado"], {"admitido": True, "motivos": []})
        self.assertFalse(d["validez_externa_independiente"])
        self.assertEqual(d["duelo"]["estado"], "ok")
        self.assertTrue(d["mazos"][0]["impresiones_no_verificadas"])

    def test_piloto_acotado_excluye_fision_principal_y_banquillo(self):
        for numero, pila in ((254, "principal"), (292, "banquillo")):
            with self.subTest(numero=numero, pila=pila):
                did = self.indice[("ayd_vigilantes", str(numero))]
                mazo = dict(self.mazos[0][0])
                nuevas = [dict(f) for f in mazo[pila]]
                if pila == "principal":
                    nuevas[0]["copias"] -= 1
                    nuevas = [f for f in nuevas if f["copias"]]
                nuevas += self.pila([did])
                mazo[pila] = nuevas
                self.a.write_text(json.dumps(mazo), encoding="utf-8")
                d, _ = self.correr_con_parciales({did}, "--modo", "laboratorio", "--piloto-acotado", esperado=4)
                self.assertEqual(d["piloto_acotado"], {
                    "admitido": False, "motivos": ["programas_parciales"]})
                self.assertEqual(d["duelo"]["estado"], "no_evaluado")
                self.assertEqual(d["mazos"][0]["programas_parciales_declarados"],
                                 [cli._ref_print(self.db, did)])
                lab, _ = self.correr_con_parciales({did}, "--modo", "laboratorio", "--max-pasos", "1", esperado=5)
                self.assertNotIn("piloto_acotado", lab)
                self.assertEqual(lab["duelo"]["estado"], "limite")

    def test_piloto_acotado_excluye_espejo_ambas_impresiones(self):
        for numero in (3149, 3248):
            for pila in ("principal", "banquillo"):
                with self.subTest(numero=numero, pila=pila):
                    did = self.indice[("onyria", str(numero))]
                    mazo = dict(self.mazos[0][0])
                    nuevas = [dict(f) for f in mazo[pila]]
                    if pila == "principal":
                        nuevas[0]["copias"] -= 1
                        nuevas = [f for f in nuevas if f["copias"]]
                    nuevas += self.pila([did])
                    mazo[pila] = nuevas
                    self.a.write_text(json.dumps(mazo), encoding="utf-8")
                    d, _ = self.correr_con_parciales({did}, "--modo", "laboratorio", "--piloto-acotado", esperado=4)
                    self.assertEqual(d["piloto_acotado"], {
                        "admitido": False, "motivos": ["programas_parciales"]})
                    self.assertEqual(d["duelo"]["estado"], "no_evaluado")
                    self.assertEqual(d["mazos"][0]["programas_parciales_declarados"],
                                     [cli._ref_print(self.db, did)])
                    # Complete ordinary lab admission; one step proves no
                    # scope ban. It does NOT imply a completed duel.
                    lab, _ = self.correr_con_parciales({did}, "--modo", "laboratorio", "--max-pasos", "1", esperado=5)
                    self.assertNotIn("piloto_acotado", lab)
                    self.assertEqual(lab["duelo"]["estado"], "limite")
                    self.assertEqual(lab["mazos"][0]["errores_laboratorio"], [])
                    self.assertEqual(lab["mazos"][0]["programas_parciales_declarados"],
                                     [cli._ref_print(self.db, did)])
                    # External evidence does not turn partial into complete.
                    ids = self.mazos[0][1] | self.mazos[1][1] | {did}
                    self.ver.write_text(json.dumps(self.evidenciar(ids)), encoding="utf-8")
                    torneo, _ = self.correr_con_parciales({did}, "--impresiones", str(self.ver), esperado=4)
                    self.assertEqual(torneo["mazos"][0]["estado_torneo_segun_datos_aportados"], "valido")
                    self.assertEqual(torneo["duelo"]["estado"], "no_evaluado")

    def test_piloto_acotado_rechaza_banlist_sin_exigir_evidencia(self):
        momificar = next(d for d in self.db.all() if _nombre(d.nombre) == "momificar")
        mazo = dict(self.mazos[0][0], banquillo=self.pila([momificar.id]))
        self.a.write_text(json.dumps(mazo), encoding="utf-8")
        d, _ = self.correr("--modo", "laboratorio", "--piloto-acotado", esperado=3)
        self.assertIn("construccion_local", d["piloto_acotado"]["motivos"])
        self.assertEqual(d["duelo"]["estado"], "no_evaluado")
        self.assertTrue(any("Momificar" in e for e in d["mazos"][0]["errores_torneo"]))

    def test_limite_no_da_verde(self):
        doc, _ = self.correr("--modo", "laboratorio", "--max-pasos", "1", esperado=5)
        self.assertEqual(doc["duelo"]["estado"], "limite")
        self.assertEqual(doc["duelo"]["pasos"], 1)


if __name__ == "__main__":
    unittest.main()
