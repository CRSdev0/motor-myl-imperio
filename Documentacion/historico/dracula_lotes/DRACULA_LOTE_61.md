# Lote 61 de Drácula — Dr. Van Helsing

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1008 | Dr. Van Helsing | 3 | 9 |

Balance: **1 completa nueva**, **3 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_61.py`, con **dos cambios de motor acotados**.

## Implementación

- **Entrar/bloquear:** dos modos, `mano` y `cementerio`, con `jugar` y
  `reduccion_coste: {cantidad: 1, minimo: 0}`. La Mano se elige al resolver
  (zona privada); el Cementerio usa una ranura pública. Ambos modos declaran
  `no_anulable: true`.
- **Salir:** dos `botar` con `conteo`: uno por Tótems en juego y otro por
  Tótems en tu Destierro; el oponente Bota esa cantidad.
- **Protección:** restricciones `perder_habilidad` y `ser_destruido` sobre la
  propia carta.
- **Motor:** `_calcular_conteo` acepta `zona` Mano/Cementerio/Destierro y
  `_VERBOS_REF_HABILIDAD["jugar"]` admite `no_anulable` junto a una referencia
  de objetivo.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_61
  Ran 9 tests ... OK

Dirigidas (lotes 61 y 60, terreno y cobertura)
  Ran 32 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 152 completas | 0 parciales | 88 pendientes
  316 cláusulas | 677 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  63/63 suites | pared 3,2 s

python tests/run_all.py --perfil lote --jobs 6
  378/378 suites | pared 271,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  379/379 suites | suma 2339,2 s | pared 1432,7 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/*`. Avisos de tiempos en
`catalogo_fragmentos` (+226 % sobre 1,1 s), `partidas_forzadas` (+39 %) y
`paso_d` (+21 %), sin fallos; se registran para seguimiento.
