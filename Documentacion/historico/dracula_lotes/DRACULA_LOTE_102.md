# Lote 102 de Dracula - El Conde Dracula (#1009 y #1028)

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1009 | El Conde Dracula | 3 | 15 |
| 1028 | El Conde Dracula (reimpresion) | 3 | 4 |

Balance: **2 completas nuevas**, **19 pruebas**, **sin cambios de motor**
(data-only).

## Implementacion

- Activada A: una vez por turno, `buscar` un Aliado de coste 1 en el Castillo
  propio y jugarlo con `sin_pagar_coste_impreso` (dispara su ETB y puede ser
  Anulado).
- Activada B: una vez en el turno del controlador (`limite: "en_tu_turno"`),
  con tres opciones que comparten contador: Anular un Talisman (respuesta),
  Robar dos y conceder Furia por el turno; despues, efecto final obligatorio
  de desterrar las dos ultimas cartas del fondo de un Castillo propio o rival
  (elegido por el jugador; parcial si hay menos).
- #1028 copia el mismo cuerpo; el motor no comparte programas entre numeros.
- Decisiones y dictamen: `DRACULA_DECISIONES.md` (lote 102) y AMB-210.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_102
  Ran 20 tests ... OK

dirigidas (102, programas, catalogo, costes, cobertura y terreno)
  Ran 44 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 198 | parciales 1 | pendientes 41
  Clausulas: 425 | tests: 1122
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  103/103 suites | pared 4,5 s

python tests/run_all.py --perfil lote --jobs 6
  421/421 suites | pared 342,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  422/422 suites | pared 1573,4 s (EXIT=0)
```

Lote data-only: L3 al cierre y L4 al cierre del lote. Los avisos de tiempos
fueron por carga; en solitario quedan en baseline `partidas_forzadas` 4,3 s,
`jugar_cartas` 17,4 s, `verificacion_fc274ea` 12,9 s, `paso_d` 19,8 s,
`determinismo_hashseed` 93,6 s y `robustez_f1` 177,1 s.
