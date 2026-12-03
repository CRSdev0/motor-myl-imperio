# Lote 46 de Drácula — Cráneo de Cristal

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1127 | Cráneo de Cristal | 3 | 8 |

Balance: **1 completa nueva**, **3 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_47.py`, **sin cambios de motor**.

## Implementación

- **Oro Inicial** impreso (detectado por `CardDef.es_oro_inicial`).
- **Fase Final propia**, condicionada por `historial` de `entrada` de Oro con
  `max: 0` («si no pusiste Oros en juego este turno»).
- Pone **un Oro de la mano o del Cementerio** en la Reserva:
  - si solo hay Oro en una zona, se usa esa;
  - si hay en ambas, `elegir_entre` pregunta;
  - si no hay ninguno, no mueve nada.
- El Oro entra con `conversion` a Oro **sin habilidad** y `duracion:
  proximo_turno`; se comprueba con `efectos_temporales` y `C.silenciada`.
- Continuas: `aliados_oponentes` con `debe_atacar` y `aliados_todos` con
  Fuerza −1.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_47
  Ran 8 tests ... OK

python -B -m unittest tests.test_lote_dracula_47 tests.test_dracula_terreno \
    tests.test_dracula_cobertura
  Ran 22 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 138 completas | 0 parciales | 102 pendientes
  290 cláusulas | 562 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  364/364 suites | pared 326,2 s (EXIT=0)
```

L4 no aplica: el lote no toca `myl/engine/*`.
