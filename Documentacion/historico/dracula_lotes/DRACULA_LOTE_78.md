# Lote 78 de Drácula — Seducción

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1203 | Seducción | 3 | 5 |

Balance: **1 completa nueva**, **3 cláusulas** y **5 pruebas** en
`tests/test_lote_dracula_78.py`, con **cambios de motor acotados**.

## Implementación

- **Talismán modal:** `destino_final: "destierro"` y dos modos.
- **Modo Robar:** cada jugador roba 3; el robo rival se registra y
  `resultado_paso` con `multiplicador: 2` destierra dos cartas del tope rival
  por cada carta robada.
- **Modo Oro:** cada jugador pone un Oro de su Mano en su Oro Pagado; el Oro
  rival se referencia con `{"paso": ...}` y pierde su habilidad por el turno.
- **Motor:** `resultado_paso` admite `multiplicador`; `perder_habilidad` y su
  validador admiten `carta: {"paso": clave}`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_78
  Ran 5 tests ... OK

Repartir, Mirar y lotes 77/78
  Ran 13 tests ... OK

Dirigidas (78 y 77, terreno y cobertura)
  Ran 27 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 173 completas | 0 parciales | 67 pendientes
  365 cláusulas | 835 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  80/80 suites | pared 4,4 s

python tests/run_all.py --perfil lote --jobs 6
  395/395 suites | pared 317,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  396/396 suites | pared 1540,6 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y `game.py`. Avisos
de tiempos por carga; en solitario `partidas_forzadas` 4,6 s y `jugar_cartas`
13,6 s, en baseline o por debajo, sin regresi?n funcional.
