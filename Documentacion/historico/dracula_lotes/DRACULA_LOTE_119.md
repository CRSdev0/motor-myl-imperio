# Lote 119 de Dracula - Aubrey

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1214 | Aubrey | 4 | 15 |

Balance: **1 completa nueva**, **15 pruebas** y un **cambio de nucleo
acotado** en combate y recargos.

## Cambio de nucleo

- `myl/engine/filtros.py`: filtro `aliado_o_arma_coste_2_o_menos`.
- `myl/engine/efectos.py`: verbo `entrar_en_ataque` (suma el Aliado a los
  atacantes ya declarados, lo mueve a la Línea de Ataque y dispara sus
  «cuando ataca»).
- `myl/engine/continuas.py`: `recargo_afectar` admite `fases` y las conserva.
- `myl/engine/game.py`: `_recargos_afectar_vigentes` filtra por
  `FASE_DE_TP` (`GUERRA_TALISMANES` = `BATALLA`).
- Por tocar `myl/engine/*` y combate se ejecuta **L4**.

## Implementacion

- **Furia**: impresa.
- **Ataque con un solo Aliado**: busca un Aliado o Arma de coste 2 o menos y
  lo juega gratis (observador `ataque_declarado` del lote 117).
- **Entra atacando**: verbo `entrar_en_ataque`.
- **Guerra de Talismanes**: `permite_jugar` Armas (`ventana: "guerra"`) y
  +1 Oro al afectar a tus Aliados (`recargo_afectar` con `fases: ["BATALLA"]`).
- Decisiones: `DRACULA_DECISIONES.md` (lote 119) y AMB-249…AMB-254.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_119
  Ran 15 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, buscar_jugar_armas,
batalla, combate_eventos)
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_dracula_cobertura 6 OK
  test_buscar_jugar_armas 30 OK
  test_batalla           47 aserciones, 0 fallos
  test_combate_eventos   29 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 216 | parciales 1 | pendientes 23
  Clausulas: 470 | tests: 1373
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  440/440 suites | pared 358,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  441/441 suites | pared 1657,7 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y combate. Avisos de tiempos por carga; en solitario: `partidas_forzadas` 5,2 s, `verificacion_fc274ea` 14,0 s, `paso_d` 21,7 s, `batalla` 50,6 s, `f3_cierre` 71,4 s, `regresion` 1349,2 s, `robustez_f1` 221,8 s, `determinismo_hashseed` 104,8 s, `mostrar_auditoria` 26,3 s y `fuzz` 80,4 s. `regresion` queda ~23 % por encima de su baseline anterior (1099,7 s): se investiga en el lote 120 el coste del observador `ataque_declarado` en cada declaracion de ataque.

## Estado del catalogo

- **216/240 completas**, **1 parcial** (#1206) y **23 pendientes**.
- 470 clausulas, 1373 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1214)
- `myl/engine/filtros.py`
- `myl/engine/efectos.py`
- `myl/engine/continuas.py`
- `myl/engine/game.py`
- `tests/test_lote_dracula_119.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_119.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
