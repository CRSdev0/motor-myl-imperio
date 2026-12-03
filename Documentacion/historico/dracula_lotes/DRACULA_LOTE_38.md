# Lote 38 de Drácula — elecciones de jugador, resultados filtrados y duración

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1105 | Templo Gótico | 2 | 4 |
| 1236 | Frederick Ransom | 1 | 4 |
| 1192 | Upir | 2 | 4 |
| 1171 | Mala Flecha | 1 | 3 |
| 1080 | Kukri | 2 | 4 |
| 1124 | Vieja Snaphance | 4 | 4 |

Balance: **6 completas nuevas**, **12 cláusulas** y **23 pruebas** en
`tests/test_lote_dracula_39.py`.

## Cambios de motor

- `condiciones.py`: nueva condición `aliados_no_mas_que` y `filtro` opcional en
  `resultado_paso`.
- `efectos.py`: `descartar` y `barajar` admiten `quien_elige`
  (`controlador`/`destinatario` y `controlador`/`dueño`, respectivamente).
  `barajar` conserva `jugador_programa` cuando el elector es el rival.
- `efectos.py` + `state.py`: duración `dos_turnos` para `perder_habilidad`,
  con `EXP_TURNO_ORDINAL` y `hasta_turno = turno + 1`.

## Cartas

- **#1105 Templo Gótico:** ETB elige entre barajar hasta dos cartas del
  Cementerio propio cuyos costes sumen 4 o menos, o buscar dos cartas del
  Castillo a la mano. En Vigilia o Fase Final baraja hasta tantas cartas de los
  Cementerios como Oros controle.
- **#1236 Frederick Ransom:** Exhumar. En su Vigilia, una vez por turno y solo
  si no controla más Aliados que el rival, pone bajo su control el tope de un
  Castillo como Aliado de Fuerza 2 sin habilidad que puede atacar al entrar.
- **#1192 Upir:** una vez por turno Bota 3; si Bota Aliados, destierra dos del
  fondo de un Castillo y baraja hasta una de los Cementerios; sus Aliados con
  Exhumar ganan 1 de Fuerza.
- **#1171 Mala Flecha:** se destierra al jugarse; anula una carta de coste 1 o
  menos o mira la mano rival y descarta una carta de coste 1 o menos elegida
  por el jugador del Talismán.
- **#1080 Kukri:** jugable en Guerra de Talismanes o en la Fase Final oponente;
  el portador gana 2 de Fuerza e Indestructible; al entrar el oponente baraja
  una carta de su mano y, en su turno, tú Robas dos.
- **#1124 Vieja Snaphance:** no cuenta para el Límite de Armas; el portador
  gana 1 de Fuerza y no cambia de controlador; al entrar, un Oro o carta de
  coste 2 o menos pierde su habilidad por este turno y el próximo, y Robas una.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_39
  Ran 23 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 120 completas | 0 parciales | 120 pendientes
  248 cláusulas | 454 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  41/41 suites | pared 2,0 s

python tests/run_all.py --perfil lote --jobs 6
  356/356 suites | pared 315,5 s (EXIT=0)
```

**L4 obligatoria por cambios en `myl/engine/*`.** Resultado final: **357/357
suites**, EXIT=0, pared **1430,4 s** (suma 2328,9 s).
