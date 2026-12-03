# Lote 30 de Drácula — Bandidos Szgany

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1094 | Bandidos Szgany | 4 | 7 |

Balance: **1 completa nueva**, **4 cláusulas** y **7 pruebas**
`test_c1094_*` en `tests/test_lote_dracula_31.py`.

## Cambios de motor

- `myl/engine/efectos.py`: `botar` aplica un reemplazo «si fueran a Botar sólo
  una, en vez de eso Bota dos». Se consulta por destinatario una restricción de
  jugador `prohibe: "botar_uno"` con `n > 1`; el reemplazo solo actúa con
  cantidad exactamente 1 y no se acumula.
- `myl/engine/arquetipos.py`: se añade #1094 al arquetipo `bandido`. La lista
  solo contenía cartas de Ángeles y Demonios, pero «Bandidos Szgany» concuerda
  con la raíz de nombre.

## Programa

- `etb` y `ataque`: `botar` 3 al rival.
- Restricción de jugador `botar_uno`, `alcance: "oponente"`, `n: 2`.
- Continua `aliados_propios` con filtro `nombre_bandido`: +1 de Fuerza.
- Furia impresa.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_31
  Ran 7 tests ... OK

python -B -m unittest tests.test_lote_dracula_31 tests.test_filtros tests.test_continuas tests.test_robar_botar_barajar tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 21 tests ... OK
  (245 aserciones de filtros, 0 fallos)

python tests/run_all.py --perfil completo --jobs 10
  349/349 suites | suma 2234,1 s | pared 1377,1 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 95 completas | 0 parciales | 145 pendientes
  194 cláusulas | 354 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambios en `myl/engine/*`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
