# Lote 81 de Drácula — El Lobo

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1001 | El Lobo | 3 | 6 |
| 1020 | El Lobo (reimpresión) | 3 | 1 |

Balance: **2 completas nuevas**, **3 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_81.py`, con **una condición nueva**.

## Implementación

- **Coste:** condición `aliados_fuerzas_distintas` (Fuerzas efectivas, ≥3) y
  reducción plana de 1 Oro, mínimo 0.
- **ETB:** roba 2 y elige de 0 a 2 Aliados de cualquier lado; cada uno gana 2
  de Fuerza por el turno.
- **#1020:** reimpresión idéntica; comparte programa y prueba propia.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_81
  Ran 7 tests ... OK

Dirigidas (81 y 80, terreno y cobertura)
  Ran 29 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 177 completas | 0 parciales | 63 pendientes
  372 cláusulas | 861 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  83/83 suites | pared 3,1 s

python tests/run_all.py --perfil lote --jobs 6
  398/398 suites | pared 317,3 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  399/399 suites | pared 1538,5 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/condiciones.py`. Avisos de tiempos
por carga; en solitario `partidas_forzadas` 4,5 s y `jugar_cartas` 22,7 s, en
baseline o por debajo. Se corrigi? adem?s un test de #1155 que depend?a de un
relleno aleatorio que ahora pod?a ser un Drag?n.
