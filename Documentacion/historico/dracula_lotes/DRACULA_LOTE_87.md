# Lote 87 de Drácula — Dr. Van Helsing (reimpresión)

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1027 | Dr. Van Helsing (reimpresión de #1008) | 5 | 9 |

Balance: **1 completa nueva**, **5 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_87.py`, **sin cambios de motor**.

## Implementación

- Reimpresión exacta de #1008: se copian programa y restricciones del lote 61
  (dos modos mano/cementerio con `reduccion_coste` -1, `no_anulable`, dos
  `botar` por Totems en juego y en el Destierro, y las restricciones «no puede
  perder su habilidad» y «no puede ser Destruido»).
- Sin decisiones nuevas: se conserva la coherencia entre ambas impresiones.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_87
  Ran 9 tests ... OK

Dirigidas (87, 86, cobertura y terreno)
  Ran 36 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 184 completas | 0 parciales | 56 pendientes
  392 cláusulas | 927 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil lote --jobs 6
  404/404 suites | pared 350,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  405/405 suites | pared 1577,9 s (EXIT=0)
```

Lote sin cambios de motor: L3 y L4 al cierre del lote, según la verificación
agrupada. Avisos de tiempos por carga; en solitario todas las suites avisadas
quedan en baseline o por debajo (`partidas_forzadas` 5,2 s,
`verificacion_fc274ea` 10,2 s, `paso_d` 19,9 s, `auditor` 22,1 s,
`mostrar_auditoria` 23,8 s, `f3_cierre` 64,2 s, `robustez_f1` 204,4 s,
`fuzz` 78,1 s y `determinismo_hashseed` 95,7 s).
