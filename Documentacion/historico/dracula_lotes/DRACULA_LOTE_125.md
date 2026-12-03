# Lote 125 de Dracula - Plaga Inmunda

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1089 | Plaga Inmunda | 2 | 24 |

Balance: **1 completa nueva**, **24 pruebas** y un **cambio de nucleo
acotado** en las salidas del juego.

## Texto

> Cuando entra en juego, puedes poner bajo tu control hasta dos cartas de tu
> Cementerio como Aliados sin habilidad de Fuerza 1. Por cada efecto oponente,
> solo pueden salir del juego hasta dos Aliados que controles.

## Implementacion

- **(a) ETB data-only**: `poner_en_juego` con `desde:"cementerio"`,
  `alcance:"propio"`, `hasta:true`, `n:2` y `conversion` a Aliado Fuerza 1 sin
  habilidad.
- **(b) Restriccion continua** `limite_salidas_aliados_por_efecto: 2`.
  - `continuas.limites_salidas_aliados_por_efecto` devuelve
    `{controlador: tope}`.
  - `game._permitir_salida_plaga` / `_limitar_salidas_plaga` filtran las
    salidas reales en Destruir, Desterrar, Subir, Barajar y poner en el
    Castillo.
  - Clave de cupo: `(fuente, marco o accion, controlador, turno)`.
  - No se toca `puede_salir_del_juego` (consulta pura) ni `GameState.mover`.
- Decisiones: `DRACULA_DECISIONES.md` (lote 125) y AMB-286...AMB-294.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_125
  Ran 24 tests ... OK

dirigidas
  test_lote_dracula_124     27 OK
  test_costes               242 aserciones, 0 fallos
  test_cartas_botar_nivel1  7 OK
  test_auditoria_botar      7 OK
  test_desterrar            78 aserciones, 0 fallos
  test_auditoria_desterrar  29 OK
  test_combate_eventos      29 OK
  test_cartas_oleada1_continuas 49 OK
  test_continuas_ampliadas  34 OK
  test_auditor           81 aserciones, 0 fallos
  test_programas         OK
  test_catalogo_fragmentos  10 OK
  test_dracula_cobertura    6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 223 | parciales 1 | pendientes 16
  Clausulas: 487 | tests: 1484
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil lote --jobs 6
  446/446 suites | pared 338,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  447/447 suites | pared 1553,3 s (EXIT=0)
```

L4 obligatoria por tocar Destruir, Desterrar, Subir, Barajar y poner en el
Castillo. `regresion` 1244,6 s (dentro de umbral); avisos de tiempos en
`partidas_forzadas`, `verificacion_fc274ea`, `fuzz`, `paso_d`,
`determinismo_hashseed` y `robustez_f1` por carga concurrente.

## Estado del catalogo

- **223/240 completas**, **1 parcial** (#1206) y **16 pendientes**.
- 487 clausulas, 1484 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1089)
- `myl/engine/continuas.py`, `game.py`, `efectos.py`
- `tests/test_lote_dracula_125.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_125.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
