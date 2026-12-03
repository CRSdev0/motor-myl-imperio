# Lote 25 de Drácula — Monjas de Budapest

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1116 | Monjas de Budapest | 2 | 7 |

Balance: **#1116 pasa de parcial a completa**, **2 cláusulas** y **7 pruebas**
`test_c1116_*` en `tests/test_lote_dracula_26.py`. El manifiesto queda sin
parciales.

## Cambio de motor (`myl/engine/efectos.py`)

- `buscar` admite `suma_coste_max`: la selección no puede superar esa suma de
  costes impresos (un Oro vale 0). Se valida en la selección explícita y en la
  acumulativa de la elección; el máximo de cartas se acota con las más baratas.
- El parámetro viaja en los parámetros de reentrada por coste adicional.

## Programa

- ETB: `buscar` con `n: 2`, `origen: "cementerio_propio"`, `destino: "jugar"`,
  `filtro: "totem"`, `hasta: true`, `suma_coste_max: 3`,
  `autorizar_jugar_desde_origen: true` y `sin_pagar_coste_impreso: true`.
- Los Tótems se juegan desde el Cementerio con el pipeline común de
  Buscar/Jugar (no es Exhumar), y su ETB se dispara.
- La activada de Vigilia (`repartir` para Barajar y/o Desterrar hasta tres de
  los Cementerios) se conserva.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_26
  Ran 7 tests ... OK

python -B -m unittest tests.test_lote_dracula_26 tests.test_mostrar tests.test_mostrar_auditoria tests.test_buscar_jugar tests.test_buscar_jugar_armas tests.test_buscar_jugar_talismanes tests.test_auditoria_buscar tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 253 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  344/344 suites | suma 2274,1 s | pared 1372,8 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 90 completas | 0 parciales | 150 pendientes
  179 cláusulas | 322 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambio en `myl/engine/efectos.py`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes. Hay un aviso de tiempos en
`jugar_cartas` (+84 %); no es un fallo y la suite pasa, pero queda anotado.
