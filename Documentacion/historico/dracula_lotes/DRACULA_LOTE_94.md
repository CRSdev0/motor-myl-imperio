# Lote 94 de Drácula — Renfield, el Heraldo

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1072 | Renfield, el Heraldo | 3 | 18 |

Balance: **1 completa nueva**, **3 cláusulas** y **18 pruebas** en
`tests/test_lote_dracula_94.py`, con **cambio de motor acotado**.

## Implementación

- Furia impresa.
- Al entrar o al hacer daño de combate, busca una carta «Drácula» (nombre con
  la raíz) en tu Castillo o Cementerio y ponla en tu mano. El jugador elige la
  zona cuando el Cementerio tiene candidatas; si no, el Castillo se resuelve
  sin ventana.
- Tu Aliado de menor Fuerza (Fuerza efectiva, en juego, incluido Renfield;
  empates incluidos) hace daño de combate al Destierro.
- Motor: nuevo ámbito `aliado_menor_fuerza`, con `excluir_ambito` en
  `fuerza_efectiva`/`auras_que_afectan`, guarda de reentrada y memo del mínimo
  durante `acciones_legales`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_94
  Ran 18 tests ... OK

python -B -m unittest tests.test_lote_dracula_94 tests.test_programas \
    tests.test_catalogo_fragmentos tests.test_costes \
    tests.test_dracula_cobertura tests.test_dracula_terreno
  Ran 42 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B -m unittest [continuas, daño, combate, modificar_fuerza, batalla]
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 191 | parciales 0 | pendientes 49
  Clausulas: 405 | tests: 995
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  96/96 suites | pared 4,2 s

python tests/run_all.py --perfil lote --jobs 6
  411/411 suites | pared 362,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  412/412 suites | pared 1602,9 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/continuas.py` y
`myl/engine/game.py`. Los 9 avisos de tiempos fueron por carga; en solitario
quedan en baseline `determinismo_hashseed` 107,3 s (116,8 s), `robustez_f1`
216,0 s (207,0 s), `fuzz` 85,4 s (95,0 s), `batalla` 49,2 s (73,5 s) y
`paso_d` 20,2 s (28,6 s).
