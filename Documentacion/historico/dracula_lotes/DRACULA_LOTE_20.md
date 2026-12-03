# Lote 20 de Drácula — Frumos el Paladín

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1179 | Frumos el Paladín | 2 | 6 |

## Decisión

- ETB opcional si controlas Armas: `barajar hasta 3` cartas de la mano y robar
  esa misma cantidad. La cantidad se mide con `registro_pasos` y el robo usa
  `resultado_paso`; si se barajan 0 no se roba.
- «Los Aliados que porten Arma» no lleva posesivo: siguiendo el precedente de
  Ángeles y Demonios (#0240 Pozo Impuro, #0077 Moloch), el ámbito es
  `aliados_todos`. Los Aliados armados de ambos jugadores ganan +1 de Fuerza e
  Imbloqueable.

## Cambios de motor

- `barajar` admite `hasta` con `objetivo="mano"`/`"mano_rival"`: elección de 0
  a N cartas de la Mano con destino al Castillo.
- El constructor `si` propaga a `entonces`/`si_no` el contexto anotado del paso
  (`contexto_cond`), de modo que `resultado_paso` dentro de una rama encuentra
  el registro abierto antes de una elección que suspendió el programa.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_21
  Ran 6 tests ... OK

python -B -m unittest tests.test_paso_d tests.test_cantidades_dinamicas
  Ran 106 tests ... OK

python -B -m unittest tests.test_barajar_destierro tests.test_barajar_en_juego tests.test_robar_botar_barajar
  123 aserciones, 0 fallos

python -B -m unittest tests.test_costes
  242 aserciones, 0 fallos

python tests/run_all.py --perfil completo --jobs 10
  339/339 suites | suma 2148,6 s | pared 1347,8 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 84 completas | 3 parciales | 153 pendientes
  169 cláusulas | 287 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria ejecutada por tocar `myl/engine/*`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
