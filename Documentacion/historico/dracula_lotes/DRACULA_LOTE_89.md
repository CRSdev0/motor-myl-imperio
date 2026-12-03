# Lote 89 de Drácula — Regresa Lucy

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1074 | Regresa Lucy | 1 | 8 |

Balance: **1 completa nueva**, **1 cláusula** (Talismán) y **8 pruebas** en
`tests/test_lote_dracula_89.py`, **sin cambios de motor**.

## Implementación

- Momentos `cualquier_fase` y `bloqueo_defensor` en
  `resolucion_talisman.momentos`.
- Modo `ataque_bloqueo`: Aliados de la Línea de Defensa marcados con
  `debe_atacar` y `debe_bloquear` por el turno.
- Modo `destruir`: una carta de coste 2 o menos.
- **Duda registrada:** el jugador no elige el atacante concreto que bloquean;
  se usa la cobertura forzada del motor (`debe_bloquear`).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_89
  Ran 8 tests ... OK

Dirigidas (89, 88, cobertura y terreno)
  Ran 30 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 186 completas | 0 parciales | 54 pendientes
  394 cláusulas | 944 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil lote --jobs 6
  406/406 suites | pared 354,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  407/407 suites | pared 1577,0 s (EXIT=0)
```

Lote sin cambios de motor: L3 y L4 al cierre del lote, según la verificación
agrupada. Avisos de tiempos por carga; en solitario `partidas_forzadas` 5,4 s,
`paso_d` 25,0 s, `verificacion_fc274ea` 12,2 s, `f3_cierre` 79,2 s,
`mostrar_auditoria` 29,2 s, `robustez_f1` 223,1 s (+8 %, dentro del umbral) y
`determinismo_hashseed` 105,1 s.
