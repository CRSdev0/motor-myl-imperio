# Lote 90 de Drácula — Trempulcahue

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1169 | Trempulcahue | 1 | 7 |

Balance: **1 completa nueva**, **1 cláusula** (Talismán) y **7 pruebas** en
`tests/test_lote_dracula_90.py`, **sin cambios de motor**.

## Implementación

- Respuesta `anular` sobre una jugada de coste 2 o menos.
- «Baraja una carta de tu mano» como primer paso del programa (`barajar`
  objetivo Mano) porque los Talismanes no admiten costes adicionales en su
  declaración.
- **Duda registrada:** el coste adicional se paga en el Paso E (no en el B) y
  con la Mano vacía no se paga; el Anular se resuelve igual. La carta es
  Anulable y, si la anulan, el barajado no se paga. El filtro `coste_2_o_menos`
  mira el coste B1 pagado.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_90
  Ran 7 tests ... OK

Dirigidas (90, 89, cobertura y terreno)
  Ran 28 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 187 completas | 0 parciales | 53 pendientes
  395 cláusulas | 951 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil lote --jobs 6
  407/407 suites | pared 366,4 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  408/408 suites | pared 1617,3 s (EXIT=0)
```

Lote sin cambios de motor: L3 y L4 al cierre del lote, según la verificación
agrupada. Avisos de tiempos por carga; en solitario `paso_d` 21,5 s,
`f3_cierre` 69,9 s, `auditor` 23,2 s, `verificacion_fc274ea` 10,8 s,
`batalla` 51,0 s, `mostrar_auditoria` 25,3 s, `robustez_f1` 223,3 s (+8 %,
dentro del umbral), `fuzz` 82,1 s y `determinismo_hashseed` 94,7 s.
