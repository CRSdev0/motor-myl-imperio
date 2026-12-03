# Lote 16 de Drácula — Efigie y referencia de objetivo en `copiar_habilidad`

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Estado | Cláusulas | Pruebas |
|---:|---|---|---:|---:|
| 1120 | Efigie | **completa** (antes parcial) | 1 | 2 |

## Cambio de motor

`_fuentes_para_copiar` (en `myl/engine/efectos.py`) ahora acepta una referencia
de objetivo enriquecida en `de` (`_objetivos` o `_decl`) además de UID, lista,
lado o `CardInst`. Así `copiar_habilidad` puede copiar exactamente la habilidad
del Aliado declarado en el Paso A y desterrado por Efigie, sin elegir por coste
entre varios rivales.

El cambio es local al cálculo de fuentes de copia y no altera cartas
existentes: solo amplía un formato de `de` que antes no se reconocía.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_17
  Ran 6 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  335/335 suites | suma 2138,5 s | pared 1336,8 s | EXIT=0

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 77 completas | 3 parciales | 160 pendientes
  160 cláusulas | 261 tests | 0 completas sin test por cláusula
```

**L4 obligatoria ejecutada por tocar `myl/engine/*`.** No hubo regresiones:
335/335 suites, incluida la regresión, robustez, fuzz y determinismo.
