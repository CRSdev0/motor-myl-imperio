# Lote 64 de Drácula — Vlad el Empalador

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1006 | Vlad el Empalador | 3 | 8 |
| 1025 | Vlad el Empalador (reimpresión) | 3 | 3 |

Balance: **2 completas nuevas**, **6 cláusulas** y **11 pruebas** en
`tests/test_lote_dracula_64.py`, **sin cambios de motor**.

## Interpretaciones adoptadas

Criterio aportado por el usuario (2026-11-22), no confirmación arbitral
definitiva. Fundamento citado: DAR de Furia Extendido (julio 2024): un efecto
que no especifica zonas alcanza solo al campo de batalla.

1. La carta se Baraja desde el campo de batalla, propia o rival.
2. Una vez por turno, solo durante el turno propio.
3. La salida de Vlad dispara su propia habilidad.
4. «Hasta una carta» permite cero; el oponente Bota tres igualmente.

## Implementación

- **ETB y ataque:** `mostrar` hasta un Aliado de coste 1 y `buscar` con
  `de_mostradas` para jugarlo sin pagar su coste.
- **Salida:** `salida_aliado` con `cuando: {jugador: propio, tipos: [aliado]}`,
  condición `turno_propio`, `una_vez_por_turno`, `barajar` sobre `en_juego` con
  `controlador: cualquiera`, `hasta: true` y filtro `coste_3_o_menos`; después
  `botar 3` al rival.
- **#1025:** misma declaración con claves propias y pruebas específicas.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_64
  Ran 11 tests ... OK

Dirigidas (lotes 64 y 63, terreno y cobertura)
  Ran 37 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 157 completas | 0 parciales | 83 pendientes
  332 cláusulas | 710 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  66/66 suites | pared 2,0 s

python tests/run_all.py --perfil lote --jobs 6
  381/381 suites | pared 343,1 s (EXIT=0)
```

L4 no aplica: el lote solo toca datos y pruebas.
