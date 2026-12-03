# Lote 95 de Drácula — Tamales

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1229 | Tamales | 3 | 25 |

Balance: **1 completa nueva**, **3 cláusulas** y **25 pruebas** en
`tests/test_lote_dracula_95.py`, con **cambio de motor acotado**.

## Implementación

- Oro Inicial (detectado por el texto impreso).
- No puede ser afectado por Aliados (propios o rivales; restricción propia con
  `fuentes_bloqueadas: "aliado"`).
- El oponente solo puede activar habilidades de Oros y cartas de coste 2 o más
  si no controla otra copia del mismo nombre en juego (campo `otra_copia`).
- En tu Fase Final, opcional: baraja 0..3 cartas de los Cementerios de ambos,
  cada una al Castillo de su dueño.
- Motor: `otra_copia` en restricciones de activación, `_controla_otra_copia`
  con `clave_nombre` y guarda `def_id < 0`, rama `aliado`/`aliado_oponente` en
  las restricciones propias `ser_afectado` y guarda en `cumple_filtro`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_95
  Ran 25 tests ... OK

python -B -m unittest tests.test_lote_dracula_95 tests.test_programas \
    tests.test_catalogo_fragmentos tests.test_costes \
    tests.test_dracula_cobertura tests.test_dracula_terreno \
    tests.test_continuas tests.test_continuas_ampliadas
  Ran 83 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)
  48 aserciones, 0 fallos (continuas)

Suite dirigidas del especialista (mar de azufre, guerrillero, rugido,
#1032, bandido 127/egipcio)
  OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 192 | parciales 0 | pendientes 48
  Clausulas: 408 | tests: 1020
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  97/97 suites | pared 4,0 s

python tests/run_all.py --perfil lote --jobs 6
  412/412 suites | pared 359,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  413/413 suites | pared 1663,6 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/game.py`, `continuas.py` y
`filtros.py`. Los avisos de tiempos fueron por carga; en solitario quedan en
baseline `determinismo_hashseed` 120,6 s (116,8 s), `robustez_f1` 222,0 s
(207,0 s), `fuzz` 85,4 s, `batalla` 54,2 s y `paso_d` 22,1 s.
