# Lote 42 de Drácula — Blajini y «un jugador Bota»

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1052 | Blajini | 3 | 7 |

Balance: **1 completa nueva**, **3 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_43.py`.

## Interpretación: «un jugador Bota tres cartas»

Texto literal: «Cuando entre o salga del juego, un jugador Bota tres cartas y
tú sube una carta que no sea Talismán de tu Cementerio a tu mano».

Se aplica el default **AMB-199**: el controlador elige entre **propio** y
**rival** con `elegir_entre`; el jugador elegido Bota tres cartas de **su**
Castillo. No se lee como «cada jugador» (fórmula que el set usa en #1053) ni
como «tu oponente» (fórmula de #1181), porque el texto no lo dice. Criterio
aportado por el análisis del especialista, no ruling oficial del DAR; ver
`Documentacion/jugabilidad/DRACULA_DECISIONES.md`.

## Implementación

- **ETB desde el Cementerio:** condición `fuente_entro_desde` con
  `zonas: ["cementerio"]`; roba dos y descarta hasta una (`descartar` con
  `hasta: true`). Entrando desde la Mano no se dispara.
- **Al entrar o salir:** `elegir_entre` propio/rival con `botar 3`, seguido de
  `subir 1` desde el Cementerio propio con filtro `no_talisman`.
- **Furia y Exhumar:** impresas; la carta se juega desde el Cementerio con
  `via_exhumar=True` pagando su coste.

Sin cambios en `myl/engine/*` (solo datos y pruebas).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_43
  Ran 7 tests ... OK

python -B -m unittest tests.test_lote_dracula_43 tests.test_dracula_terreno \
    tests.test_dracula_cobertura
  Ran 21 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 128 completas | 0 parciales | 112 pendientes
  267 cláusulas | 491 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  45/45 suites

python tests/run_all.py --perfil lote --jobs 6
  360/360 suites | pared 320,1 s (EXIT=0)
```

L4 no es obligatoria: el lote no toca `myl/engine/*`.
