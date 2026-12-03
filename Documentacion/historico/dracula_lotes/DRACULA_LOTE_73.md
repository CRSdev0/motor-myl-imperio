# Lote 73 de Drácula — Guadaña de Santa Muerte

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1231 | Guadaña de Santa Muerte | 4 | 8 |

Balance: **1 completa nueva**, **4 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_73.py`, con **cambios de motor acotados**.

## Implementación

- **Restricción de portador:** nueva clave `fuerza_prohibida` en
  `requisitos_portador`; la carta veta Fuerza 2 y 3 (admite 1 y 4+).
- **Aura:** el portador gana 2 de Fuerza e Indestructible (`ambito: portador`).
- **ETB opcional:** puede Destruir un Aliado de cualquier lado.
- **Fase Final:** con `no_controlas` de Aliado con el nuevo filtro
  `con_furia_o_imbloqueable`, agrupa un Oro y muestra del tope hasta un Talismán
  para subirlo a la mano.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_73
  Ran 8 tests ... OK

Dirigidas (lotes 73 y 72, terreno y cobertura)
  Ran 30 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 167 completas | 0 parciales | 73 pendientes
  351 cláusulas | 787 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  75/75 suites | pared 3,6 s

python tests/run_all.py --perfil lote --jobs 6
  390/390 suites | pared 349,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  391/391 suites | pared 1600,6 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/game.py` y
`myl/engine/filtros.py`. Avisos de tiempos por carga; en solitario
`catalogo_fragmentos` 0,7 s y `partidas_forzadas` 4,4 s, en baseline o por
debajo, sin regresi?n funcional.
