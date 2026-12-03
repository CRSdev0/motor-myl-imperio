# Lote 21 de Drácula — Gusano Vampiro y Cementerio Maldito

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1121 | Gusano Vampiro | 2 | 5 |
| 1017 | Cementerio Maldito | 2 | 4 |

Balance del lote: **1 parcial cerrada (#1121)** y **1 completa nueva
(#1017)**, **4 cláusulas** y **9 pruebas** `test_cNNNN_*` en
`tests/test_lote_dracula_22.py`. El manifiesto pasa de 84 a 86 completas.

## Cambios de motor

- `myl/engine/filtros.py`: `_con_furia` detecta la reentrada
  `(id(partida), uid)` que se produce cuando un aura usa ese filtro y
  `keywords_con_auras` vuelve a evaluar la misma aura. En la reentrada responde
  solo con las keywords de la copia (impresas y concedidas), sin auras.
  Elimina el `RecursionError` que bloqueaba #1121.
- Nuevos filtros `aliado_coste_1_o_mas`, `arma_coste_1_o_mas` y
  `totem_coste_1_o_mas` para #1017.

## Decisiones

- #1121: «del fondo o del tope» como `modos_declaracion` con `elige: 1`. La
  elección se declara al jugar el Talismán (CP-081), no dentro de la resolución.
- #1121: la continua del Cementerio es `aliados_todos` porque el texto no lleva
  posesivo, siguiendo el precedente de #0240 Pozo Impuro y #0077 Moloch.
- #1017: la elección de tipo se limita a Aliado/Arma/Tótem, que son los tipos
  que no son Talismán ni Oro en la edición.
- #1017: `conceder_keyword` con `todas: true` fija el conjunto al resolver y
  concede Exhumar por el turno solo a las cartas de coste 1 o más del tipo
  elegido en el Cementerio propio.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_22
  Ran 9 tests ... OK

python -B -m unittest tests.test_lote_dracula_07 tests.test_lote_dracula_22
  Ran 37 tests ... OK

python -B -m unittest tests.test_dracula_terreno tests.test_dracula_cobertura tests.test_costes tests.test_paso_d
  Ran 87 tests ... OK
  242 aserciones, 0 fallos

python -B -m unittest tests.test_barajar_destierro tests.test_barajar_en_juego tests.test_robar_botar_barajar
  123 aserciones, 0 fallos

python tests/run_all.py --perfil completo --jobs 10
  340/340 suites | suma 2196,7 s | pared 1366,8 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 86 completas | 2 parciales | 152 pendientes
  172 cláusulas | 296 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

**L4 obligatoria por cambio en `myl/engine/filtros.py`.** La primera pasada dio
339/340 porque `test_lote_dracula_07` aún exigía `completo_carta=False` para
#1121; se actualizó la expectativa (sin retirar ninguna prueba) y la pasada
final quedó 340/340 con regresión, robustez, fuzz y determinismo verdes.
