# Lote 106 de Dracula - Angel Jeremiel (#1004 y #1023)

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1004 | Angel Jeremiel | 2 | 13 |
| 1023 | Angel Jeremiel (reimpresion) | 2 | 4 |

Balance: **2 completas nuevas**, **17 pruebas**, **sin cambios de motor**
(data-only).

## Implementacion

- ETB: el rival elige 2 cartas de su Mano; se convierten en Totems sin
  habilidad permanentes bajo tu control (Linea de Apoyo; AMB-214), conservando
  su dueno y sin disparar su ETB impreso.
- Activada una vez por turno: destruye un Totem propio y, si se destruye,
  gana el control de una carta oponente en juego de coste impreso <= (efecto
  con `hecho_previo`; AMB-215).
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 106), AMB-214/215.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_106
  Ran 17 tests ... OK

dirigidas (106, programas, catalogo, costes, cobertura y terreno)
  Ran 41 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 203 | parciales 1 | pendientes 36
  Clausulas: 435 | tests: 1183
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  107/107 suites | pared 4,6 s

python tests/run_all.py --perfil lote --jobs 6
  427/427 suites | pared 361,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  428/428 suites | pared 1572,8 s (EXIT=0)
```

Lote data-only: L3 al cierre y L4 al cierre del lote. Avisos de tiempos por
carga; en solitario `catalogo_fragmentos` 0,7 s, `jugar_cartas` 16,2 s,
`partidas_forzadas` 4,5 s, `verificacion_fc274ea` 13,5 s, `paso_d` 20,7 s,
`determinismo_hashseed` 109,4 s y `robustez_f1` 227,4 s.
