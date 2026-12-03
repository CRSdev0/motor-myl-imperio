# Lote 28 de Drácula — Zmeoaica

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1057 | Zmeoaica | 4 | 6 |

Balance: **1 completa nueva**, **4 cláusulas** y **6 pruebas**
`test_c1057_*` en `tests/test_lote_dracula_29.py`.

## Cambios de motor

- `myl/engine/modcoste.py`: `modificadores_coste` con `aplica: "jugar"` y
  `efecto: "reducir"` se aplica como reducción B1. `_ajuste_continuas` acumula
  la reducción y su `minimo` (suelo); antes se registraba como no soportado.
  Nueva `reduccion_jugar_continua` devuelve `(reducción, suelo)`.
- `myl/engine/game.py`: `coste_efectivo` combina la reducción continua de
  `aplica: "jugar"` con `coste_propio`; el suelo concurrente es el MENOR.
- `myl/engine/filtros.py`: nuevo `aliado_coste_3` (Aliado de coste exacto 3).

## Programa

- `limites: [{"tipo": "controlar_copias"}]`.
- ETB condicional: si hay un Aliado de coste 3 en la Mano, `mostrar` con
  `filtro: "aliado_coste_3"` y `elegir_de_mano`, después `robar` 2. Sin ese
  Aliado no se muestra nada ni se roba.
- Continua de coste: Aliados propios de coste ≥ 3 reducen su coste de jugar en
  1 Oro, con mínimo 1.
- Restricción: Aliados propios de coste ≥ 3 **en juego** no pueden ser
  Desterrados; en el Cementerio no están protegidos.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_29
  Ran 6 tests ... OK

python -B -m unittest tests.test_lote_dracula_29 tests.test_costes tests.test_continuas tests.test_mostrar tests.test_buscar_jugar tests.test_catalogo_fragmentos tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 65 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  347/347 suites | suma 2188,3 s | pared 1365,5 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 93 completas | 0 parciales | 147 pendientes
  188 cláusulas | 341 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambios en `myl/engine/*`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes. Aviso de tiempos en
`jugar_cartas` (+21 %), sin fallo.
