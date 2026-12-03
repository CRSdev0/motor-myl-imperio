# Lote 86 de Drácula — Carro Szgany

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1088 | Carro Szgany | 2 | 13 |

Balance: **1 completa nueva**, **2 cláusulas** y **13 pruebas** en
`tests/test_lote_dracula_86.py`, con **un cambio de motor acotado**.

## Implementación

- **Oro Inicial:** palabra clave impresa ya reconocida por el motor.
- **Fase Final:** elige un Cementerio y Destierra hasta dos cartas de él;
  después mira al tope tantas cartas como Aliados controles y las ordena.
- **Aura condicional:** si controlas Caballeros, Guerreros o Héroes, el Aliado
  de mayor coste puede portar un Arma adicional (`capacidad_armas: 2`).
- **Motor:** nueva clave de filtro `mayor_coste` en `continuas.cumple_filtro`.
  Compara el coste impreso entre los Aliados en juego controlados; con empate
  pasan todos los empatados (variante `"unico"` disponible).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_86
  Ran 13 tests ... OK

Dirigidas (86, 85, cobertura y terreno)
  Ran 35 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 183 completas | 0 parciales | 57 pendientes
  387 cláusulas | 918 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil lote --jobs 6
  403/403 suites | pared 333,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  404/404 suites | pared 1500,7 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/continuas.py`. Avisos de tiempos
por carga; en solitario `partidas_forzadas` 4,4 s, `paso_d` 20,8 s,
`f3_cierre` 65,5 s (baseline 99,6 s), `batalla` 46,9 s (baseline 73,5 s) y
`robustez_f1` 198,4 s (baseline 207,0 s), todas en baseline o por debajo.
