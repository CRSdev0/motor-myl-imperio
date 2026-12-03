# F4 lotes A4, A8, A10 y A14: registro

Alcance: cláusulas (a) de los lotes de `F4_inventario_catalogo.md` §4.3, con verbos ya existentes. No se tocó el motor, `run_all.py`, `test_programas.py` ni fragmentos previos.

## Cartas conectadas

**A10 (Robar)**, fragmento `datos/programas/A10_robar.json`, tests `tests/test_cartas_A10.py` (8 tests, no registrada en `run_all.py`):

| Carta | Cláusula conectada | Estado |
|---|---|---|
| #244 Altar de Moloch | ETB «Roba una carta» (`robar` n=1) | ETB completo; carta no completa |
| #024 Estirpe Maldita | «Roba dos cartas» como paso de `resolucion_talisman` | parcial |
| #060 Estirpe Maldita | Reimpresión de #024; entrada generada por `tools/generar_reimpresiones.py` | parcial |
| #097 Pacto Sangriento | «Roba dos cartas» como paso de `resolucion_talisman` | parcial |

Ninguna carta queda con `completo_carta: true`.

**A14 (Subir)**: sin cartas conectadas (ver abajo).

## Cláusulas no conectadas

- **A4 (8 Talismanes): ninguna.** `resolucion_talisman` exige un programa no vacío (`game.py`, `_validar_resolucion_talisman`), y el cargador solo registra entradas con programa, activadas, restricciones u otros campos de efecto (`game.py` ~185). `destino_final` no puede declararse sola. Además, el resto de cláusulas de estas cartas no tiene verbo o requiere constructores no admitidos en talismanes (`repartir` en #260, «elige dos» en #192/#302, «elige un efecto» en #138, nombrar carta en #039/#020, duraciones en #254/#292).
- **A8 (5 cartas): ninguna.** Mismo motivo con `inmunidades`: sin programa, la entrada no se carga. Para cargarla hace falta una cláusula adicional de cada carta, fuera del lote.
- **#231 Espada del Orden**: el ETB «subir hasta dos cartas al azar» no es expresable, porque `subir` no tiene selección aleatoria. No se conectó ni la parte de Aliado oponente, por ser la misma cláusula.
- **#270 Adán**: «poner hasta 2 cartas en el fondo y Robar esa misma cantidad» no es expresable, porque `robar` no admite como cantidad la de cartas movidas.
- **#157 Los Marcados**: redactado y probado (ETB opcional: `subir` n=1 de Aliado y de Arma del Cementerio propio, con `a: "propio"`; los 5 tests pasaban). **Retirado** porque rompe `test_continuas_ampliadas` y `test_condiciones_declarativas`: sus fixtures `aliado(raza="guerrero", ...)` buscan Aliados sin programa y sin keywords, y #157 era uno de los últimos disponibles. Los borradores están en el scratchpad de la sesión (`A14_subir.json`, `test_cartas_A14.py`) para reaplicarlos cuando el director ajuste ese fixture.

## Roja (antes de implementar)

- `test_cartas_A10.py`, sin fragmento: 1 fallo y 7 errores. Los errores son `GameError: Talismán sin declaración resolucion_talisman explícita` y en #244 `0 != 1` en la mano.
- `test_cartas_A10.py`, con fragmento pero sin reimpresión: 2 errores (solo #060).
- Con reimpresión generada: 8/8 OK.
- `test_cartas_A14.py` (borrador, retirado): antes de `"a": "propio"`, las subidas no encontraban candidatas porque `subir` usa el alcance `rival` por defecto. Tras el ajuste, 5/5 OK.

## Resultados

- `python tests/test_cartas_A10.py`: 8/8 OK.
- `python tools/generar_reimpresiones.py` (sin `--check`): escribió la entrada de 0060, total 5 reimpresiones (`datos/programas/reimpresiones.json`, generado). `--check`: OK.
- `python tests/test_programas.py`: 3 fallos, anotados y no editados: `#024`, `#060` y `#097` «tiene al menos un disparador O es solo de restricciones». La comprobación no reconoce `resolucion_talisman`.
- `python tests/run_all.py`: 96/97. El único fallo es `programas`, por las 3 aserciones anteriores.
- `test_costes.py` no se ejecutó como obligatorio: el cambio no toca costes.

## Pendientes y dudas para el director

1. **Talismán sin `resolucion_talisman` lanza `GameError` al jugarse** (`game.py` ~8984). Con el estado actual, cualquier Talismán sin entrada no se puede jugar. Este es el bloqueo real de A4 y A8. Decisión: admitir una resolución sin programa, o permitir `destino_final` e `inmunidades` sin verbos.
2. `test_programas.py` debe reconocer `resolucion_talisman` como programa (no editado).
3. Registrar `tests/test_cartas_A10.py` en `tests/run_all.py` (no editado).
4. Los fixtures de `test_continuas_ampliadas.py` y `test_condiciones_declarativas.py` dependen del conjunto de Aliados sin programa; cada nueva carta conectada puede romperlos. Reaplicar #157 requiere ajustar esos fixtures.
5. Cartas pendientes en el lote: #244 (restricción temporal de salir del juego y activada de jugar carta rival), #024/#060 (poner Aliados sin habilidad, Fuerza permanente, Furia), #097 (conversión a Tótem y toma de control), #157 (restricción de bloqueadores).
