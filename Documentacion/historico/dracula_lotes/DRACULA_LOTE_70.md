# Lote 70 de Drácula — Vampiro Eterno

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1218 | Vampiro Eterno | 4 | 6 |

Balance: **1 completa nueva**, **4 cláusulas** y **6 pruebas** en
`tests/test_lote_dracula_70.py`, con **cambios de motor acotados**.

## Implementación

- **Bota la mitad del Castillo, redondeada hacia arriba:** `conteo` admite
  `zona: "castillo"` y los campos `dividir` / `redondeo: "arriba"`.
- **Si Bota menos de diez, genera un Oro por el turno:** Botar envuelto en
  `registro_pasos`; `resultado_paso` gana `sin_movimientos` para que cero
  cartas Botadas también cumpla `0 < 10`.
- **Resto:** `solo_coste_impreso`, `inmunidades: ["anular"]` y Exhumar impreso.
  «Única» es una regla de construcción de mazo y no se modela como límite de
  juego.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_70
  Ran 6 tests ... OK

Dirigidas (lotes 70 y 69, terreno y cobertura)
  Ran 27 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 164 completas | 0 parciales | 76 pendientes
  342 cláusulas | 762 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  72/72 suites | pared 3,1 s

python tests/run_all.py --perfil lote --jobs 6
  387/387 suites | pared 344,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  388/388 suites | pared 1579,0 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y
`myl/engine/condiciones.py`. Avisos de tiempos en `partidas_forzadas`,
`jugar_cartas`, `paso_d` y `robustez_f1`; en solitario `partidas_forzadas` 4,5 s
y `paso_d` 20,3 s, por debajo del baseline, sin regresi?n funcional.
