# Lote 52 de Drácula — Hiemal (dados)

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1101 | Hiemal | 1 | 7 |

Balance: **1 completa nueva**, **1 cláusula** (con dados y condicional) y
**7 pruebas** en `tests/test_lote_dracula_53.py`.

## Cambio de motor (dados)

- **Verbo `tirar_dados`**: lanza `n` dados de `caras` con el RNG determinista,
  guarda el resultado en `game._dados_ultimo` y lo registra en el log.
- **Cantidades `dados_pares` / `dados_unos`** en `_resolver_cantidad_dinamica`,
  con multiplicador opcional `por`.
- **Condición `dados_con_valor`**: verdadera si al menos `n` dados del último
  lanzamiento tienen `valor`. Se usa para «si el resultado de uno o más dados
  es 1».

## Carta

- **No puede ser Anulado** (`inmunidades: ["anular"]`).
- Lanza **3d6**; por cada resultado par, el oponente Bota 3 cartas.
- Si algún dado sale **1**, genera un Oro restringido a jugar Aliados o
  Talismanes por el turno.
- Las pruebas fijan los dados con un sustituto mínimo del RNG para verificar
  cada rama: 0, 1, 2 y 3 pares; con y sin 1; y la combinación de ambos.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_53
  Ran 7 tests ... OK

Dirigidas (lotes 53 y 52, condiciones, costes, terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 144 completas | 0 parciales | 96 pendientes
  300 cláusulas | 604 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  370/370 suites | pared 350,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  371/371 suites | pared 1446,8 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` (RNG y condiciones).
