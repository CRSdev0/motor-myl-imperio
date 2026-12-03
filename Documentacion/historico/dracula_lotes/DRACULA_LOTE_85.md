# Lote 85 de Drácula — Lord Ruthven

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1215 | Lord Ruthven | 3 | 8 |

Balance: **1 completa nueva**, **3 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_85.py`, **sin cambios de motor**.

## Implementación

- **Exhumar:** palabra clave impresa ya soportada por el motor.
- **Oro de la Mano:** disparadas opcionales `etb` y `dano_combate` con
  `poner_en_oro_pagado` (`desde: "mano"`, `filtro: "oro"`, `n: 1`) y guarda
  `carta_en_zona` para no ofrecerse sin Oro en la Mano.
- **Búsqueda por Castillo:** activada una vez por turno con dos `buscar`
  secuenciales (Castillo propio y rival), `n: 2`, `hasta`, filtro
  `distinto_tipo_entre_ellas`, y destino al dueño de las cartas.
- **Duda registrada:** `buscar` no tiene destino compuesto y una elección de
  destino por Castillo con búsqueda interactiva pierde la continuación (fallo
  reproducido en el motor pese al informe del especialista); se ofrecen las
  cuatro combinaciones de destino por Castillo. No se puede mezclar destino
  entre las dos cartas de un mismo Castillo. Ver `DRACULA_DECISIONES.md`,
  lote 85.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_85
  Ran 8 tests ... OK

Dirigidas (85, 84, cobertura y terreno)
  Ran 40 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 182 completas | 0 parciales | 58 pendientes
  385 cláusulas | 905 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  87/87 suites | pared 3,4 s
```

```text
python tests/run_all.py --perfil lote --jobs 6
  402/402 suites | pared 315,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  403/403 suites | pared 1548,0 s (EXIT=0)
```

Lote sin cambios de motor: L3 y L4 al cierre del lote, según la verificación
agrupada. Avisos de tiempos por carga; en solitario `partidas_forzadas` 4,6 s,
`paso_d` 20,6 s y `f3_cierre` 66,9 s (baseline 99,6 s), sin regresión
funcional.
