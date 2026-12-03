# Lote 43 de Drácula — Harker y Daga Ritual

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1011 | Jonathan Harker | 2 | 10 |
| 1210 | Daga Ritual | 2 | 7 |

Balance: **2 completas nuevas**, **4 cláusulas** y **17 pruebas** en
`tests/test_lote_dracula_44.py`.

Ambas usan solo primitivas existentes: **sin cambios en `myl/engine/*`**.

## #1011 Jonathan Harker

- **Vigilia, una vez por turno:** coste `barajar` un Arma de coste 1 o más que
  controles (`solo_en_juego`, filtro `arma_coste_1_o_mas`); efecto `jugar` un
  Arma de coste 1 o más de Mano o Cementerio con `reduccion_coste` 1, mínimo 0.
- **Una vez por turno:** coste `destruir` un Aliado propio; dos opciones de
  respuesta para **Anular** un Arma o un Tótem (`anular` + ranura
  `jugada_en_curso`). El Aliado destruido puede ser el propio Harker, como lee
  el texto literal («un Aliado que controles»).
- Si no hay Arma que jugar, la activada sigue siendo legal (el coste es
  pagable); el efecto registra `jugar_sin_candidatas` y no pone nada en juego.

## #1210 Daga Ritual

- **Exhumar** impresa.
- Aura del portador (`ambito: portador`, `requiere_tipo: arma`): +2 Fuerza,
  Furia y `dano_combate` con destino Destierro.
- Disparada **obligatoria** de `dano_combate` del portador: elige entre poner
  un Oro del Destierro rival en tu Oro Pagado (`buscar` con
  `origenes: ["destierro_rival"]`, destino `oro_pagado`) o buscar un Aliado y
  un Arma del Castillo a la mano.
- El evento `dano_combate` incluye las Armas del portador, por lo que la
  Daga ve el daño de combate de su Aliado.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_44
  Ran 17 tests ... OK

python -B -m unittest tests.test_lote_dracula_44 tests.test_dracula_terreno \
    tests.test_dracula_cobertura
  Ran 31 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 130 completas | 0 parciales | 110 pendientes
  271 cláusulas | 508 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  46/46 suites

python tests/run_all.py --perfil lote --jobs 6
  361/361 suites | pared 349,2 s (EXIT=0)
```

L4 no aplica: el lote no toca `myl/engine/*`.
