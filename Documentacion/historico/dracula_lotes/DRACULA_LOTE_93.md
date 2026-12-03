# Lote 93 de Drácula — Diabolista de Ébano

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1081 | Diabolista de Ébano | 4 | 9 |

Balance: **1 completa nueva**, **3 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_93.py`, con **cambio de motor acotado**.

## Implementación

- Arma de coste 1, jugable en Guerra de Talismanes o en la Fase Final
  oponente.
- El portador gana +2 de Fuerza e Indesterrable (continua de portador).
- Al entrar, el oponente elige **uno de sus Aliados**: pierde su habilidad y es
  Destruido (en ese orden, para que pierda Indestructible impreso). Lectura
  literal de «un Aliado que controle», alineada con AMB-184 y #1180.
- Si es el turno oponente, además el oponente Bota cuatro cartas. Va en una
  segunda entrada `etb` para que la falta de Aliados rivales suprima solo el
  primer disparador, no el Botar.

Motor: se añade `quien_elige` a las ranuras de objetivo (`"controlador"` por
defecto, `"rival"` para que elija el oponente), validado y honrado en las dos
rutas de declaración (habilidad disparada y Talismán). El elector no altera
las candidatas ni el jugador del programa.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_93
  Ran 9 tests ... OK

python -B -m unittest tests.test_programas tests.test_catalogo_fragmentos \
    tests.test_costes tests.test_paso_b_fase_final \
    tests.test_talismanes_objetivos tests.test_talismanes_declaracion_parcial \
    tests.test_auditoria_habilidades_catalogo tests.test_dracula_cobertura \
    tests.test_dracula_terreno
  Ran 164 tests ... OK
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 190 | parciales 0 | pendientes 50
  Clausulas: 402 | tests: 977
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  95/95 suites | pared 3,4 s

python tests/run_all.py --perfil lote --jobs 6
  410/410 suites | pared 333,4 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  411/411 suites | pared 1590,1 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/game.py`. Los 10 avisos de
tiempos fueron por carga; las suites marcadas «INVESTIGAR» quedan en baseline
en solitario: `determinismo_hashseed` 105,3 s (baseline 116,8 s),
`robustez_f1` 204,5 s (207,0 s) y `fuzz` 87,9 s (95,0 s).

