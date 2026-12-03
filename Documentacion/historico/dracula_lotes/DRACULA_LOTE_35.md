# Lote 35 de Drácula — ataque al entrar (#1150, #1151, #1153)

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1150 | Jaques de Molay | 2 | 2 |
| 1151 | Sir Galahad | 2 | 2 |
| 1153 | Guardia Real | 2 | 2 |

Balance: **3 completas nuevas**, **6 cláusulas** y **6 pruebas** en
`tests/test_lote_dracula_36.py` (incluye dos pruebas transversales del flag).

## Cambio de motor

- `myl/engine/keywords.py`: nueva `KW_ATAQUE_AL_ENTRAR` y frase
  «Puede atacar cuando entra en juego».
- `myl/engine/game.py`: `Game.es_ataque_al_entrar` (separada de Furia).
- `myl/engine/zones.py`: `PlayerState.puede_atacar` acepta el nuevo flag para
  recién entrados, manteniendo Furia como keyword distinta.

## Cartas

- **#1150 Jaques de Molay:** al atacar, busca 2 Talismanes en el Castillo rival
  y los envía al Cementerio rival.
- **#1151 Sir Galahad:** al hacer daño de combate, descarta al azar 1 carta de
  la mano rival.
- **#1153 Guardia Real:** en tu Fase Final, si no atacó este turno, se
  Destruye (`historial` con `fuente: true` y `max: 0`).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_36
  Ran 6 tests ... OK

python -B -m unittest tests.test_lote_dracula_36 tests.test_combate_eventos tests.test_caos tests.test_filtros tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 60 tests ... OK

python -B -m unittest tests.test_keywords_exhaustivo
  129 aserciones, 0 fallos

python tests/run_all.py --perfil completo --jobs 10
  354/354 suites | suma 2197,7 s | pared 1358,5 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 102 completas | 0 parciales | 138 pendientes
  206 cláusulas | 376 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambios en `myl/engine/*`.** La primera pasada falló solo
en `keywords_exhaustivo` porque faltaba declarar la regla del nuevo flag; se
añadió a `REGLAS_IMPLEMENTADAS` y la final quedó 354/354.
