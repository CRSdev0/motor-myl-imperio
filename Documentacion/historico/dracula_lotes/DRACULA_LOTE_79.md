# Lote 79 de Drácula — Castillo Drácula

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1033 | Castillo Drácula | 2 | 11 |

Balance: **1 completa nueva**, **2 cláusulas** y **11 pruebas** en
`tests/test_lote_dracula_79.py`, con **un constructor nuevo**.

## Implementación

- **`repartir_unico`:** selección única de 0 a 2 cartas en juego con suma de
  costes ≤3 validada antes de mover; después, elección Barajar/Destierro por
  carta y ejecución atómica.
- **ETB:** reparto y Roba dos.
- **Activada:** paga 1 Oro, una vez por turno, y elige entre suprimir daño de
  combate, proteger al jugador o hacer que el rival Bote cinco.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_79
  Ran 11 tests ... OK

Repartir y lotes 78/79
  Ran 16 tests ... OK

Dirigidas (79 y 78, terreno y cobertura)
  Ran 30 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 174 completas | 0 parciales | 66 pendientes
  367 cláusulas | 846 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  81/81 suites | pared 3,8 s

python tests/run_all.py --perfil lote --jobs 6
  396/396 suites | pared 315,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  397/397 suites | pared 1537,9 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py`. Avisos de tiempos
por carga; en solitario `partidas_forzadas` 4,6 s y `jugar_cartas` 14,9 s, en
baseline o por debajo, sin regresi?n funcional.
