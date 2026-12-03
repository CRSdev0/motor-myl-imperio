# Lote 75 de Drácula — Sarcófago Impío

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1034 | Sarcófago Impío | 4 | 12 |

Balance: **1 completa nueva**, **4 cláusulas** y **12 pruebas** en
`tests/test_lote_dracula_75.py`, con **cambios de núcleo**.

## Implementación

- **`mirar` del fondo:** nuevo `extremo: "fondo"`; toma las últimas `n` cartas
  interactuables y captura `_ContextoMirarCastillo.extremo`.
- **Retorno al tope:** con extremo fondo, el resto ordenado se inserta al
  principio del Castillo (Glosario 08:358-360). Se rechazan `barajar_resto`,
  `reparto_tope_fondo` y el destino `fondo`.
- **ETB:** plan `["mano", "cementerio"]`; con 1 carta va a la Mano; con 2, una a
  cada destino; con 3-4, el resto se ordena al tope.
- **Activada:** tres opciones (Indestructible, Indesterrable, No puede ser
  Barajado) con `una_vez_por_turno`; la tercera usa una restricción temporal vía
  `convertir`, precedente #238.
- **Continua:** Aliados oponentes -1 de Fuerza.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_75
  Ran 12 tests ... OK

Mirar existente
  Ran 37 tests ... OK

Dirigidas (75 y 74, terreno y cobertura)
  Ran 39 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 170 completas | 0 parciales | 70 pendientes
  360 cláusulas | 812 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  77/77 suites | pared 3,5 s

python tests/run_all.py --perfil lote --jobs 6
  392/392 suites | pared 361,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  393/393 suites | pared 1620,9 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y
`myl/engine/state.py`. Avisos de tiempos por carga; en solitario
`partidas_forzadas` 4,5 s y `paso_d` 22,6 s, en baseline o por debajo, sin
regresi?n funcional.
