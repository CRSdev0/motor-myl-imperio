# F3: descartes en el bloque único y `carta_fuente` de `poner_en_juego`

Sin commits. Cobertura de reglas ya adoptadas (ECL-015 Q1, ECL-017 Q1, CP-057); sin dictamen ni CP nuevos. Pruebas: `tests/test_ecl017b.py` (clases `Duda5` y `Duda6`, 6 pruebas nuevas).

## 1. Descartes nacidos en un efecto, en el bloque único

- `Game._OPS_NACIDAS_FUNDIBLES` incluye `descarte_despachar_diferido`: el descarte diferido se funde con las salidas y los ETB contiguos del mismo efecto (o pago) en un único paso `nacidas_despachar_diferidas`.
- `_despachar_nacidas` incorpora las tareas de descarte ya capturadas (antes del movimiento), conserva la bandera CP-057 del descarte y elige el verbo del bloque (`salida` > `descarte` > resto). Una sola ORDEN por jugador con 2 o más tareas; APNAP: activo y luego rival, con independencia del orden de nacimiento.
- Un descarte solo (sin salidas/ETB) conserva su despacho y comportamiento previos. El descarte pagado como coste (paso C) usa el mismo mecanismo de fusión en la cola del pago.
- Roja: con el código previo fallaban `test_salida_y_descarte_del_mismo_jugador_piden_una_sola_orden` (dos despachos, sin ORDEN) y `test_apnap_entre_descarte_y_salida_nacidos_en_el_mismo_efecto` (el rival se declaraba antes que el jugador activo).

## 2. `poner_en_juego` unitario acepta `carta_fuente`

- `carta_fuente` (UID de la carta cuyo efecto pone en juego) se añade a `_CONTEXTO_PROGRAMA_PONER_EN_JUEGO`. Es contexto causal, nunca objetivo: UID entera estricta (o `None`); si también llega `fuente` debe coincidir; si no llega, `fuente` se resuelve a la instancia con `_buscar_instancia`.
- Los usos actuales no cambian (antes se rechazaba cualquier `carta_fuente`).
- Roja: Talismán y activada con `poner_en_juego` unitario terminaban en `error_de_efecto` («parámetros fuera del alcance unitario…: carta_fuente»).

## 3. Huellas y resultados

No se regeneró ninguna huella. Resultado del `run_all` final: ver `TRASPASO_ARQUITECTO.md` §5.

## 4. Dudas

- La fusión también alcanza al descarte pagado como coste dentro de la cola del paso C (mismo mecanismo que salidas y ETB del pago). Sin dictamen específico; se aplicó por coherencia con ECL-017 Q2.
- Si `carta_fuente` y `fuente` discrepan se rechaza (conservador); ningún uso actual lo provoca.
- Siguen sin modelarse costes no Oro impuestos por otra carta (#254/#292, #045).

## 5. Prueba reescrita (cambio de contrato)

`tests/test_auditoria_descartar.py::test_cada_jugador_espera_eleccion_abierta_por_un_disparador`: la misma observadora de P0 disparada por los dos descartes del efecto (uno por jugador) ahora pide una sola ORDEN (`descarte:orden_entrada:P0`) antes de sus dos elecciones; se añadió ese paso, sin retirar aserciones. Era la única suite roja del `run_all` (126/127, resto verde); repetida por separado: verde.
