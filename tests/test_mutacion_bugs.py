"""Verificacion de que los tests de regresion ATRAPAN los bugs.

Un test de regresion que no falla cuando se reintroduce el bug es un test
decorativo. Este script reintroduce cada bug uno por uno, comprueba que la
suite lo detecta, y lo revierte.

Se hace sobre COPIAS de los ficheros, nunca sobre los originales: si algo
falla a mitad, el repositorio queda intacto.
"""

import os
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (nombre, fichero, texto_original, texto_bug, suite que debe fallar)
BUGS = [
    (
        "el dano va al atacante",
        "myl/engine/game.py",
        "st.danar_castillo(self.rival(atacante), dano_total)",
        "st.danar_castillo(atacante, dano_total)",
        "test_jugar_cartas.py",
    ),
    (
        "OMITIR_BATALLA cierra la Vigilia entera",
        "myl/engine/game.py",
        "            st.tp = TP.VIGILIA_LIBRE\n        elif t is ActionType.OMITIR_BATALLA:",
        "            self._salir_de_vigilia()\n        elif t is ActionType.OMITIR_BATALLA:",
        "test_jugar_cartas.py",
    ),
    (
        "el log guarda referencias (se reescribe solo)",
        "myl/engine/log.py",
        "datos={k: self._snapshot(v) for k, v in datos.items()},",
        "datos=datos,",
        "test_jugar_cartas.py",
    ),
    (
        "el despacho de acciones ignora quien decide",
        "myl/engine/game.py",
        "        if j != self.quien_decide():\n            return []",
        "        if False:\n            return []",
        "test_batalla.py",
    ),
    (
        "Indesterrable vuelve a ser sinonimo de Indestructible",
        "myl/engine/keywords.py",
        '    "Indesterrable": KW_INDESTERRABLE,',
        '    "Indesterrable": KW_INDESTRUCTIBLE,',
        "test_dano.py",
    ),
    (
        "desterrar() consulta la keyword de Indestructible",
        "myl/engine/game.py",
        "        if self.es_indesterrable(inst):",
        "        if self.es_indestructible(inst):",
        "test_dano.py",
    ),
]


def correr(suite: str) -> bool:
    """True si la suite PASA, False si falla."""
    r = subprocess.run(
        [sys.executable, os.path.join("tests", suite)],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return r.returncode == 0


def main() -> int:
    fallos = []
    for nombre, fichero, orig, bug, suite in BUGS:
        ruta = os.path.join(RAIZ, fichero)
        with open(ruta, encoding="utf-8") as fh:
            contenido = fh.read()

        if orig not in contenido:
            fallos.append(f"{nombre}: no se encontro el texto original en {fichero}")
            print(f"  [N/A ] {nombre}: el codigo cambio, revisar el test")
            continue

        bak = tempfile.mktemp(suffix=".bak")
        shutil.copy2(ruta, bak)
        try:
            with open(ruta, "w", encoding="utf-8") as fh:
                fh.write(contenido.replace(orig, bug, 1))
            # los .pyc cacheados falsearian el resultado
            for raiz, dirs, files in os.walk(RAIZ):
                if "__pycache__" in dirs:
                    shutil.rmtree(os.path.join(raiz, "__pycache__"), ignore_errors=True)
                    dirs.remove("__pycache__")
            pasa = correr(suite)
        finally:
            shutil.copy2(bak, ruta)
            os.remove(bak)

        if pasa:
            fallos.append(f"{nombre}: la suite {suite} SIGUE PASANDO con el bug reintroducido")
            print(f"  [FALLA] {nombre}: {suite} no lo detecta (test decorativo)")
        else:
            print(f"  [OK   ] {nombre}: {suite} lo detecta")

    print()
    if fallos:
        print(f"{len(fallos)} test(s) de regresion NO detectan su bug:")
        for f in fallos:
            print("  - " + f)
        return 1
    print("Todos los tests de regresion detectan su bug.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
