# Lote 31 de Drácula — Ileana

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1115 | Ileana | 3 | 3 |

Balance: **1 completa nueva**, **3 cláusulas** y **3 pruebas**
`test_c1115_*` en `tests/test_lote_dracula_32.py`.

## Cambio de motor

- `myl/engine/filtros.py`: nuevo `aliado_en_linea_defensa` (Aliado en la Línea
  de Defensa). Se usa como filtro del `conteo` de la activada de Guerra.

## Programa

- Indestructible impresa.
- Guerra de Talismanes, una vez por turno: `botar` al rival N = Aliados en tu
  Línea de Defensa (`conteo` + `aliado_en_linea_defensa`).
- Fase Final: `desterrar` hasta 2 cartas de los Cementerios (`a: "ambos"`).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_32
  Ran 3 tests ... OK

python -B -m unittest tests.test_lote_dracula_32 tests.test_filtros tests.test_continuas tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 17 tests ... OK
  (246 aserciones de filtros, 0 fallos)

python tests/run_all.py --perfil completo --jobs 10
  350/350 suites | suma 2186,2 s | pared 1367,3 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 96 completas | 0 parciales | 144 pendientes
  196 cláusulas | 357 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambio en `myl/engine/filtros.py`.** La primera pasada dio
349/350 porque el test importaba `myl` antes de `plantilla_dracula`; se corrigió
el orden, sin retirar pruebas, y la final quedó 350/350.
