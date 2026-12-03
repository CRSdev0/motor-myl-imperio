# Lote 49 de Drácula — Zweihander Brutal

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1123 | Zweihander Brutal | 2 | 7 |

Balance: **1 completa nueva**, **2 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_50.py`.

## Cambio de motor

- **`recargo_afectar` con alcance y zona.** Las entradas de
  `Aura.recargos_afectar` admiten `solo_portador` y `zona`
  (`linea_ataque`, `linea_defensa`, `linea_apoyo`).
  `continuas.recargos_afectar` resuelve el portador actual de la fuente y
  `Game.recargo_por_afectar`/`recargo_afectar_max` exigen que el objetivo sea
  ese portador y que esté en la zona declarada. Los recargos antiguos siguen
  comportándose igual (sin alcance ni zona).

## Carta

- Reduce su coste en 1 Oro por cada Aliado que controles, hasta un mínimo de 1
  (`coste_propio` con `por_cada: aliados_controlados`, precedente #0148).
- El portador gana 2 de Fuerza y Furia (aura `portador`).
- Afectar al portador cuesta 1 Oro adicional **solo mientras esté en la Línea
  de Ataque** (recargo ligado al portador y a la zona).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_50
  Ran 7 tests ... OK

Dirigidas (lotes 50 y 49, continuas, costes, terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 141 completas | 0 parciales | 99 pendientes
  295 cláusulas | 583 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  367/367 suites | pared 318,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  368/368 suites | pared 1424,0 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
