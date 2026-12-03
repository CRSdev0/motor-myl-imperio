# Lote 36 de Drácula — seis cartas y tres primitivas acotadas

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1155 | Draig Ifang | 3 | 6 |
| 1083 | Bistritz | 3 | 5 |
| 1199 | Baron Vordenburg | 3 | 5 |
| 1041 | Abraham Van Helsing | 3 | 3 |
| 1113 | Keshalyi | 3 | 5 |
| 1180 | Rugiaevit | 2 | 5 |

Balance: **6 completas nuevas**, **17 cláusulas** y **29 pruebas** en
`tests/test_lote_dracula_37.py`.

## Cambios de motor

- `myl/engine/continuas.py`: campo `Aura.no_cancelar_ataque`, efecto declarativo
  `no_cancelar_ataque` y consulta pura `no_cancelar_ataque`.
- `myl/engine/efectos.py`: `cancelar_ataque` respeta la continua además del
  estado temporal; `Ataque al entrar` añadido a las keywords concedibles.
- `myl/engine/game.py`: la ranura `accion_prevenible` admite
  `excluir_fuente` (para «otro Aliado» de #1041).
- `myl/engine/efectos.py`: `elegir_entre` deja de propagar el parámetro interno
  `elige` al programa de la opción; antes un `poner_en_juego` dentro de una
  opción fallaba con «parámetros fuera del alcance unitario».

## Cartas

- **#1155 Draig Ifang:** ETB opcional Roba 1. Al ser Destruido o Barajado
  desde el juego, si solo controlaba Aliados Dragon (incluido el caso en que la
  única aliada era él mismo), busca un Oro en su Castillo y lo pone en el Oro
  Pagado.
- **#1083 Bistritz:** ETB Roba hasta tres. Una vez por turno convierte la
  primera carta del Castillo elegido en un Aliado de Fuerza 4 sin habilidad
  salvo Furia. Los Aliados oponentes pierden 1 de Fuerza.
- **#1199 Baron Vordenburg:** ETB: el oponente Bota tantas cartas como la
  Fuerza del Aliado elegido más una por cada Arma controlada. Los Aliados
  propios mandan el daño de combate al Destierro y su ataque no puede
  cancelarse.
- **#1041 Abraham Van Helsing:** ETB busca un Aliado y un Arma. Una vez por
  turno un Aliado gana 1 de Fuerza e Indestructible por el turno. Puede
  Barajarse para prevenir que otro Aliado que controle salga del juego.
- **#1113 Keshalyi:** hasta dos veces por turno, al jugar un Talismán, Roba 1,
  Baraja 1 de su mano y el oponente Bota 3. En la Fase Final, si jugó otro
  Aliado, puede desterrar hasta tres cartas de su Cementerio. Los Aliados
  oponentes pierden 1 de Fuerza.
- **#1180 Rugiaevit:** al entrar, el oponente convierte una carta suya que no
  sea Oro en un Tótem sin habilidad y el controlador de Rugiaevit gana su
  control. Desde el Cementerio puede destruir un Tótem que controle para
  subirse a la mano, una vez por turno.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_37
  Ran 29 tests ... OK

python -B -m unittest tests.test_lote_dracula_37 tests.test_lote_dracula_36 \
  tests.test_dracula_terreno tests.test_dracula_cobertura tests.test_cancelar \
  tests.test_combate_eventos tests.test_prevenir tests.test_prevenir_8c2 \
  tests.test_prevenir_8c3 tests.test_continuas tests.test_continuas_ampliadas \
  tests.test_keywords_exhaustivo
  EXIT=0

python tests/run_all.py --perfil nuevo --jobs 6
  39/39 suites | pared 2,4 s

python tests/run_all.py --perfil lote --jobs 6
  354/354 suites | pared 344,2 s

python tests/run_all.py --perfil completo --jobs 10
  355/355 suites | suma 2444,9 s | pared 1457,2 s (EXIT=0)

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 108 completas | 0 parciales | 132 pendientes
  222 cláusulas | 405 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambios en `myl/engine/*`.** Resultado final: **355/355
suites**, EXIT=0, con avisos de tiempo (no de correcci?n) en `paso_d`,
`f3_cierre`, `batalla` y `fuzz`; la suite nueva `dracula_lote_37` qued? OK.

