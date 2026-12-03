# Lote 27 de Drácula — Carruaje Infernal

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1013 | Carruaje Infernal | 4 | 7 |

Balance: **1 completa nueva**, **4 cláusulas** y **7 pruebas**
`test_c1013_*` en `tests/test_lote_dracula_28.py`.

## Cambio de motor (`myl/engine/game.py`)

- `prohibe_ganar_control` comprueba también restricciones de carta con
  `prohibe: "ganar_control"`. El portador puede declarar «tu oponente no puede
  ganar su control» sin impedir que el propio controlador lo recupere.
  Las restricciones `cambiar_control` y de jugador se conservan.

## Programa

- `limites: [{"tipo": "controlar_copias"}]`.
- Continua `ambito: "portador"` con +1 Fuerza.
- Restricción `objetivo: "portador"`, `prohibe: "ganar_control"`.
- Activada `momentos: ["vigilia_propia", "fase_final_propia"]`, una vez por
  turno: elige Cementerio propio o rival y Destierra una carta.
- Disparada `fase_final` con `turno: "oponente"`: elige entre `botar` 2 al
  rival o `barajar` hasta 2 cartas del Cementerio propio.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_28
  Ran 7 tests ... OK

python -B -m unittest tests.test_lote_dracula_28 tests.test_control_ganar tests.test_f1_control tests.test_paso_b_fase_final tests.test_paso_c_fase_final tests.test_continuas tests.test_costes tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 133 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  346/346 suites | suma 2224,3 s | pared 1371,6 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 92 completas | 0 parciales | 148 pendientes
  186 cláusulas | 335 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambio en `myl/engine/game.py`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
