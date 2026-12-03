# F3: disparadas de salida por el coordinador APNAP con Paso D

Sin commits. Cierra la duda 1 de `F3_ecl014.md` (ECL-014 Q3). Sin CP nuevo: se reutiliza CP-001 (CP-03/CP-04, CP-05/CP-06, declaración de varias opcionales).

## Cambios (`myl/engine/game.py`)

- Nuevo `Game.disparar_salidas_lote(items)`: si ninguna carta del lote tiene una salida `opcional`, despacha una a una por el camino histórico (sin cambios observables ni de huellas). Si alguna la tiene, **todas** las disparadas de salida del lote pasan por `_continuar_disparadores_entrada` (verbo `salida`): declaración de opcionales (jugador del turno, luego su rival), elección ORDEN dentro de cada bloque (`orden_disparadores_salida`) y un Paso D por habilidad (`_programa_de_disparada` vía `_disparar`). Una opcional omitida no se declara ni abre Paso D.
- `_preparar_salidas_lote` captura las tareas igual que el ETB. Controlador de la tarea (declaración, APNAP, condiciones): quien controlaba la carta antes de salir. El efecto sigue atribuido al dueño, como antes. Conserva el evento `salida_dispara` (con `motivo_salida`, `controlador_previo`, `suprimida`) y el silencio por `datos_origen["silenciada"]`.
- `disparar_salida_del_juego` delega en el lote cuando la carta tiene una salida opcional; se elimina `_abrir_declaracion_salida` y `_declarado_indice`. La clave de la elección de declaración sigue siendo `salida:declarar_salida:P<j>`.
- Los puntos de salida simultánea (`_lote_salidas_destruccion`, Desterrar, `_despachar_salidas_subir`) usan el lote.
- `_disparar` acepta `parametros_extra` (salida, controlador_previo, fuente_accion, datos_origen) para los verbos de salida.

## Pruebas

Nueva `tests/test_salida_apnap.py` (11, en `run_all`): aceptada con ventana antes del efecto, declinada sin Paso D, pureza con la declaración pendiente, ambos jugadores (activo primero, cada bloque resuelve antes de la declaración del siguiente), uno declina y otro acepta, obligatoria + opcional en el mismo lote, orden en el mismo bloque, opcional omitida fuera del orden, obligatoria sola sin cambios, Castiel #124 real con Paso D, auditor sin hallazgos. **Roja:** 5 fallos + 2 errores antes de implementar (las 4 restantes cubren comportamiento que ya funcionaba).

## Dudas

1. Una salida obligatoria sola (sin ninguna opcional en el lote) **sigue sin APNAP ni Paso D** (camino histórico); se ha limitado el cambio a lotes con opcional para no alterar las huellas y las salidas de #172/#257 etc. Unificar todas es un cambio mayor que requiere decisión.
2. Atribución: la declaración, el APNAP y las condiciones usan al controlador previo; el efecto y el marco del Paso D (`d_controlador`) usan al dueño, como el despachador histórico. Difieren solo si una carta ajena controlada sale de juego; no hay dictamen que lo cubra.
3. Una declaración con obligatoria + opcional exige seleccionar la obligatoria (comportamiento del coordinador, CP-05/CP-06); omitir la opcional se confirma reenviando la selección.
