# Lote 118 de Dracula - Lady Mina Harker (reimpresión)

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1026 | Lady Mina Harker | 4 | 15 |

Balance: **1 completa nueva**, **15 pruebas** y **sin cambios de motor**.

## Implementacion

- Texto impreso idéntico a #1007. Se reutiliza su JSON (ETB/salida, observador
  `ataque_declarado`, `nombrar` con `ambos` y continua `mano_publica`)
  cambiando solo `codigo_coleccion` (`DRAC 007-109 U`) y `numero_archivo` (26).
- Las primitivas entraron en el lote 117.
- Decisiones interpretativas: AMB-243…AMB-248.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_118
  Ran 15 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, nombrar)
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_dracula_cobertura 6 OK
  test_nombrar           26 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 215 | parciales 1 | pendientes 24
  Clausulas: 467 | tests: 1358
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

L3 y L4 de cierre en curso (lote sin cambios de motor).

## Estado del catalogo

- **215/240 completas**, **1 parcial** (#1206) y **24 pendientes**.
- 467 clausulas, 1358 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1026)
- `tests/test_lote_dracula_118.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_118.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
