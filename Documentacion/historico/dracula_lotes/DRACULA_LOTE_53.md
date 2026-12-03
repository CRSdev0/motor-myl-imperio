# Lote 53 de Drácula — Strigoi

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1043 | Strigoi | 3 | 10 |

Balance: **1 completa nueva**, **3 cláusulas** y **10 pruebas** en
`tests/test_lote_dracula_54.py`.

## Cambio de motor

- **`excluye_fuente` en costes de Destruir.** Antes solo se admitía en
  Desterrar. Ahora el coste `destruir` también puede excluir la propia fuente
  («Destruye **otra** de tus cartas»). `_candidatas_destruir` recibe la fuente y
  la descarta del conjunto pagable.

## Carta

- **ETB o salida por efecto oponente** (`cuando: {causante: "rival"}`):
  opcional, destierra una carta de coste 3 o menos.
- **Una vez por turno:** Descarta o Destruye **otra** de tus cartas para buscar
  dos cartas de **distinto nombre** en un Castillo (propio o rival) y
  desterrarlas. Si el coste de Destruir no tiene otra carta legal, esa opción no
  se ofrece.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_54
  Ran 10 tests ... OK

Dirigidas (lotes 54 y 53, costes, costes oleada 1, batalla, terreno y
cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 145 completas | 0 parciales | 95 pendientes
  303 cláusulas | 614 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  371/371 suites | pared 334,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  372/372 suites | pared 1417,5 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
