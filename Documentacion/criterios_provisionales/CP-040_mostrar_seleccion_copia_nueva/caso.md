# CP-040 — Mostrar: selección cuya carta sale y reentra como copia nueva (BR-11/Q6)

Versión documental: **2026-10-06**. Procedencia: Especialista Claude ([ECL-003](../especialista_claude/ECL-003_mostrar_seleccion_copia_nueva.md)); adopción provisional del director por delegación del usuario (2026-10-06). Interpretación de IA, no ruling oficial.

## Escenario

Mostrar revela B y le asigna un destino. Antes de moverla, B sale del Castillo y vuelve a él (misma UID física, copia nueva). Con CP-038 los ETB ya no se intercalan entre destinos, de modo que en el motor la ventana solo se abre por rutas técnicas (reanudación `mostrar_reanudar`, ganchos de prueba); el contrato protege cualquier intercalación futura.

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:101-102` (Copia): al cambiar de zona se considera una copia distinta.
- `08_glosario.md:103-105` y `02_zonas.md:12`: en zona privada no se puede rastrear ni identificar.
- `08_glosario.md:362-370` y `07_habilidades.md:9-14`: resolución en la medida de lo posible y barajado posterior. El DAR no regula expresamente la instrucción pendiente.

## Decisión adoptada

Variante (b): la instrucción sobre B se pierde sin sustitución y Mostrar continúa. No se mueve la copia nueva, no se busca ni revela otra carta, no se reasigna el destino; las demás seleccionadas siguen; se cierra y se baraja una vez; el programa exterior continúa (no es aborto). Una recolocación dentro del Castillo sin salida conserva la identidad y el destino se aplica (confianza media-baja, revisable).

## Contrato técnico

- `efectos.mostrar` captura, al terminar la revelación, `{"uid", "identidad", "propietario", "destino"}` de cada seleccionada (`GameState.identidad_copia`).
- `efectos._seleccion_vigente_mostrar`, antes de cada movimiento (síncrono, en el lote CP-038 y en `mostrar_reanudar`): exige presencia en el Castillo del tenedor y la misma identidad.
- Evento público único `mostrar_objetivo_ya_movido` (`uid`, `castillo`, `destino`), indistinguible entre ausencia y copia nueva.

## Emisor y audiencia

`efectos._cerrar_mostrar`, una vez por aplicación efectiva, cuando al menos una seleccionada estaba presente con identidad distinta. Escenario `MOSTRAR-SELECCION-COPIA-NUEVA-SIN-SUSTITUCION`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = actor. Revelaría que la carta volvió a un Castillo privado: sin proyección a jugadores. La ausencia simple (BR11-20, contrato técnico previo) no emite.

## Pruebas

`tests/test_mostrar_auditoria.py::BR11Cierre`: `test_cp040_copia_nueva_no_se_mueve_y_mostrar_continua` (P0/P1, propio/rival, destino Mano y Oro Pagado), `test_cp040_ausente_y_copia_nueva_indistinguibles_en_publico`, `test_cp040_recolocacion_sin_salida_conserva_destino`, `test_cp040_salida_que_vacia_castillo_derrota_sin_barajar`, `test_cp040_reanudacion_revalida_identidad_capturada`; `BR11Diagnostico.test_br11_salida_reentrada_misma_uid_copia_nueva_no_se_mueve` sustituye la observación BR11-21. Regresión roja: [br11_cierre_rojo.txt](../blindaje_trazabilidad/br11_cierre_rojo.txt).
