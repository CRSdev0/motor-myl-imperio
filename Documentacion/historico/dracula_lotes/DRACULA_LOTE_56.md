# Lote 56 de Drácula — Nocturlabio de Llull

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1128 | Nocturlabio de Llull | 1 | 6 |

Balance: **1 completa nueva**, **1 cláusula** (con cuatro modos) y **6 pruebas**
en `tests/test_lote_dracula_57.py`, **sin cambios de motor**.

## Implementación

ETB con `modos_declaracion`:

- **Oro / Aliado / Tótem:** `mostrar` del tope del Castillo con tres requisitos
  (un Oro, un Aliado, un Tótem) y destinos por grupo: el tipo elegido va a la
  Mano y los otros dos quedan en el Castillo; el resto se baraja.
- **Todas:** coste `pagar` la propia carta (es un Oro) y `mostrar` con los tres
  destinos a la Mano.

El modo «todas» paga el Nocturlabio (va a Oro Pagado) y las tres cartas van a
la Mano. Si el Castillo no tiene alguno de los tipos, `mostrar` resuelve en la
medida de lo posible.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_57
  Ran 6 tests ... OK

Dirigidas (lotes 57 y 56, terreno y cobertura)
  Ran 28 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 148 completas | 0 parciales | 92 pendientes
  307 cláusulas | 637 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  374/374 suites | pared 322,4 s (EXIT=0)
```

L4 no aplica: el lote no toca `myl/engine/*`.
