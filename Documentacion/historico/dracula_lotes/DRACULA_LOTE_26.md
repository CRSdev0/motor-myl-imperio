# Lote 26 de Drácula — Sarcófago

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1014 | Sarcófago | 3 | 6 |

Balance: **1 completa nueva**, **3 cláusulas** y **6 pruebas**
`test_c1014_*` en `tests/test_lote_dracula_27.py`.

## Cambios de motor

- `myl/engine/continuas.py`:
  - `fuente_bloqueada` acepta un `controlador` explícito, necesario para
    costes oponentes sin carta fuente.
  - `prohibido_por_verbo` acepta `fuente`/`controlador` y aplica
    `fuentes_bloqueadas` a las restricciones con `objetivo_zona` que protegen
    cartas fuera del juego.
- `myl/engine/game.py`: `_estado_destierro` calcula el controlador del efecto
  una sola vez y lo pasa a la comprobación de `ser_desterrado` en el
  Cementerio.
- `myl/engine/filtros.py`: nuevo `con_exhumar` (con guarda de reentrada para
  auras, igual que `con_furia`).

## Programa

- ETB: `robar` 1.
- Activada una vez por turno: coste Descartar 1; `barajar` hasta tres de los
  Cementerios (`de: cualquiera`); `subir` hasta un Aliado de coste 2 o menos
  del Cementerio propio a la mano (`a: "propio"`).
- Restricción: `ser_desterrado`, `objetivo_zona: cementerio`, `alcance:
  controlador`, `fuentes_bloqueadas: "oponente"`, filtro
  `{"tipo": "con_exhumar"}`. El oponente no puede Desterrar Aliados con
  Exhumar del Cementerio propio; una fuente propia sí puede.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_27
  Ran 6 tests ... OK

python -B -m unittest tests.test_lote_dracula_27 tests.test_cartas_batchN tests.test_continuas tests.test_costes tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 52 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  345/345 suites | suma 2142,0 s | pared 1322,3 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 91 completas | 0 parciales | 149 pendientes
  182 cláusulas | 328 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambios en `myl/engine/*`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
