# F4 lotes A5, A6, A7, A9, A12, A13 y A14: registro

Alcance: cláusulas (a) de `F4_inventario_catalogo.md` §4.3. No se tocó `myl/`, `tests/run_all.py`, `tests/test_programas.py` ni fragmentos existentes. No se hizo commit.

## Cartas conectadas

| Lote | Fragmento | Cartas | Cláusula conectada | Completa |
|---|---|---|---|---|
| A5 | `A5_continuas.json` | #224, #145, #111, #201, #203, #271, #216 | Continua de Fuerza «Aliados propios +1» (#145 y #111 también Indestructible; #216 solo si está en Reserva) | No |
| A6 | `A6_mostrar.json` | #279 Activar Tenshi Z | Talismán: mostrar Oro a Oro Pagado y Arma/Tótem a mano | No |
| A7 | `A7_oro.json` | #143 Puerta del Firmamento, #076 Metatrón, #123 Ángel Raziel | Activadas de Vigilia (o una vez por turno) con `elegir_entre`: buscar/mostrar a mano, o generar Oro para Tótem/coste ≥3 | No |
| A9 | `A9_botar.json` | #229 Santo, santo, santo | Talismán: el rival descarta tres al azar | No |
| A12 | `A12_buscar_jugar.json` | #081 Ezequiel (vía `extensiones` sobre `oleada1_continuas.json`) | Activada: buscar Aliado en Castillo, jugar pagando su coste, rival descarta uno | No |

Tests: `tests/test_cartas_A5.py` (17), `test_cartas_A6.py` (3), `test_cartas_A7.py` (10), `test_cartas_A9.py` (2), `test_cartas_A12.py` (3). No están registrados en `run_all.py` (no se puede tocar).

## Cartas retiradas o no conectadas

- **#001 Miguel (y reimpresiones #015, #028): retirada.** Su ETB está probado en roja/verde (`test_cartas_A9` borrador en el scratchpad), pero su elección de descarte del rival rompe `test_generar_oro`, `test_generar_oro_seleccion` y `test_generar_oro_auditoria_final`, porque esas suites juegan mazos reales.
- **#095 Orden Restaurado: retirada.** Con `sin_pagar_coste_impreso` rompe el invariante R19 de `tests/test_robustez_f1.py`. Borrador en el scratchpad (`test_cartas_A12_orden_draft.py`).
- **#005/#078 Chamuel: no conectada.** Su opción «Barajar hasta dos cartas de coste 2 o menos» con `hasta` (en `op` o como parámetro) no pide la cantidad y el motor elige el máximo (2). Conectar solo la otra opción dejaría la carta engañosa.
- **#179 Wyrm de la Plaga: no conectada.** El disparador `entrada` no tiene ámbito de controlador: «Cuando un Oro entre en juego bajo tu control» dispararía también con Oros rivales.
- **#103 Ascenso de Enoc y #056 Marca de la Bestia: no conectadas.** Tienen timing de jugada («cualquier Fase», «comienzo de tu Agrupación») que las entradas de Talismán no expresan.
- **#246 Arcanistas:** «Talismán o Tótem de coste ≤2» requiere un filtro O que no existe en el registro.
- **#266 Jinete de la Peste:** el arquetipo «Jinete» no existe en `myl/engine/arquetipos.py`.
- **#282 Guerrillero Rodriguez:** no hay prohibición de vocabulario para «no puede ser afectado por Oros oponentes».
- **#157, #231, #270 (A14):** sin conexión. #157 rompía fixtures de `test_continuas_ampliadas` y `test_condiciones_declarativas` (ver `F4_lotes_A4_A8_A10_A14.md`); #231 y #270 no son expresables.
- **A13 y A14:** sin cartas conectadas, por lo que no hay fragmento `A13_restricciones.json` ni `A14_subir.json`.

## Roja (antes de implementar)

- A5 sin fragmento: 3 fallos y 13 errores (de 17).
- A6 sin fragmento: 3 errores (talismán sin `resolucion_talisman`).
- A7 sin fragmento: 18 errores.
- A9 sin fragmento: 9 errores y 1 fallo.
- A12 sin fragmento: 6 errores.
Todas en verde con sus fragmentos.

## Resultados

- Los 5 archivos de tests nuevos: 35 tests en verde (A9 tiene 2 tras retirar Miguel; el total es 17+3+10+2+3 = 35).
- `python tests/test_programas.py`: 1049 aserciones, 0 fallos (con Miguel tuvo 3 fallos por `completo`; resuelto al retirarlo).
- `python tools/generar_reimpresiones.py` y `--check`: 10 reimpresiones al día.
- `python tests/test_costes.py`: OK.
- `python tests/run_all.py`: 102/105. Fallan `auditoria_mirar_cartas` (test_064) y `ventanas_turno` (test_comienzo_juego), que **también fallan sin mis fragmentos** (comprobado apartándolos). No son de este trabajo.
- `robustez_f1` pasa tras retirar #095.

## Dudas para el director

1. **`hasta` en `barajar` en juego** (`op: "hasta"` y param `hasta: true`): el motor no pide cantidad y mueve el máximo legal. Afecta a Chamuel y, si su fragmento usa el mismo patrón, a `A2_barajar.json` (otro agente). Conviene revisarlo.
2. **Activadas sin «En tu Vigilia»** (#081, #123): sin clave `momentos` solo valen en la Vigilia propia (ECL-004 Q4). Se eligió esa opción por conservadurismo.
3. **Ezequiel #081**: «y tu oponente Descarta» se modela como secuencia, sin condicionar el descarte a que la búsqueda llegue a jugar. Duda de lectura.
4. **Disparador `entrada` sin ámbito de controlador** (bloquea #179): requiere una mejora del motor, fuera de F4.
5. **Miguel #001**: el ETB sí está probado, pero su elección de descarte afecta a suites de Oro con mazos reales. Hay que decidir si la suite de generar Oro debe fijar mazos sin Miguel.

## Estado de completitud

Ninguna carta de este lote queda con `completo_carta: true`.
