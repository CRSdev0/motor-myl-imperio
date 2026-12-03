# Lote 114 de Dracula - Balaur (reimpresión)

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1022 | Balaur | 4 | 15 |

Balance: **1 completa nueva**, **15 pruebas** y **sin cambios de motor**.

## Implementacion

- Texto impreso idéntico a #1003 Balaur. Se reutiliza su JSON completo
  (tres disparadores de Oro, continua de daño de combate al Destierro y los
  dos `modificadores_coste`) cambiando solo `codigo_coleccion`
  (`DRAC 003-109 U`) y `numero_archivo` (22).
- Las primitivas necesarias entraron en el lote 113: filtro
  `fuera_del_juego_o_coste_0`, `aplica: "habilidades"` y el cobro del recargo
  en activadas sin coste declarado.
- Decisiones interpretativas: AMB-227…AMB-232 (idénticas a #1003).

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_114
  Ran 15 tests ... OK

dirigidas (programas, catalogo, costes, cobertura)
  Ran 31 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 211 | parciales 1 | pendientes 28
  Clausulas: 456 | tests: 1293
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  435/435 suites | pared 380,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  436/436 suites | pared 1623,6 s (EXIT=0)
```

L4 de cierre (lote sin cambios de motor). La primera ejecucion de L4 fallo
solo por un fichero de pruebas del lote 115 que aun no debia existir; se
retiro, se regenero el manifiesto y la segunda ejecucion quedo verde. Avisos
de tiempos por carga; baseline en solitario pendiente.

## Estado del catalogo

- **211/240 completas**, **1 parcial** (#1206) y **28 pendientes**.
- 456 clausulas, 1293 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1022)
- `tests/test_lote_dracula_114.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_114.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
