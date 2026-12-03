# Lote 76 de Drácula — Relicario de San Pancracio

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1108 | Relicario de San Pancracio | 3 | 10 |

Balance: **1 completa nueva**, **3 cláusulas** y **10 pruebas** en
`tests/test_lote_dracula_76.py`, con **cambios de núcleo**.

## Implementación

- **`mirar` con Destierro:** nuevo destino `destierro` y destino compuesto
  `cementerio_o_destierro`. La elección del destino se abre después de elegir
  la carta; el resto vuelve al tope.
- **OPCION con callback:** `al_resolver` se ejecuta también para elecciones
  `OPCION`; el callback lee la opción en `eleccion_uids[0]`.
- **ETB:** mira 4 del tope, una a Mano y otra a Cementerio o Destierro,
  resolviendo 0/1/2/3 cartas en la medida de lo posible.
- **Vigilia oponente:** disparada opcional (`comienzo_vigilia`, `turno:
  "oponente"`), elige Castillo propio o rival, mira 3 del fondo, Destierra una
  y devuelve el resto al tope.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_76
  Ran 10 tests ... OK

Mirar existente + lotes 75/76
  Ran 47 tests ... OK

Dirigidas (76 y 75, terreno y cobertura)
  Ran 36 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 171 completas | 0 parciales | 69 pendientes
  362 cláusulas | 822 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  78/78 suites | pared 4,2 s

python tests/run_all.py --perfil lote --jobs 6
  393/393 suites | pared 361,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  394/394 suites | pared 1599,1 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py`, `game.py` y
`state.py`. Avisos de tiempos por carga; en solitario `partidas_forzadas` 4,5 s
y `paso_d` 20,6 s, en baseline o por debajo, sin regresi?n funcional.
