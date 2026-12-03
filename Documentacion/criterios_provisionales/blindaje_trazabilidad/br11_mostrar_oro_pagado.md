# BR-11 — Mostrar y movimiento posterior a Oro Pagado

Fecha: 2026-10-06. **BR-11 cerrada el 2026-10-06: ver [Cierre BR-11](#cierre-br-11-2026-10-06) (CP-038/039/040); lo que sigue en esta línea es histórico.** Estado anterior: Q2/Tenshi Z rectificada en equivalencias y trazada como CP-037, especialista A confirmado posteriormente por el usuario. Ver matriz de rectificación y su verificación vigente. Los cortes técnicos anteriores permanecen; otras consultas siguen abiertas. Véase [ficha de recepción](respuesta_especialista_tenshi_z.md).
No se extiende CP-020/021 ni se cambia la semántica del motor por analogía.

## Fuentes y alcance acreditado

- **DAR literal local:** `docs/dar/secciones/08_glosario.md`, Mostrar, líneas 361–370: proporciona información pública, las cartas se muestran una a una, resolución en medida de lo posible y barajado después de resolver el efecto. Esta cláusula describe Mostrar; no fija expresamente la frontera entre revelar varias cartas, ponerlas y procesar ETB.
- **Interpretación recibida:** [fichas CP-020/021](../antecedentes_especialista_A/inventario.md#cp-020), reconstrucción retrospectiva atribuida a A; no verifica autoría ni oficialidad. El maestro remite a esas fichas, no a dos carpetas de casos independientes. [Respuesta de C para Buscar](../CP-020_entradas_por_lote/caso_buscar_dos_oros.md) adoptada provisionalmente: Buscar múltiple entra por lote; dos instrucciones separadas son secuenciales. Excluye expresamente BR-11.
- **Adopción/contrato del usuario:** `Documentacion/02_decisiones.md` D31 documenta lote permitido y continuaciones comunes de entradas múltiples, pero no decide que el conjunto seleccionado por Mostrar constituya tal entrada. [Plan](plan.md) y [matriz](matriz_cobertura.md) ordenan revisar BR-11 separadamente. EventLog, privacidad, identidades, derrota y resumen parcial siguen sus contratos existentes.

## Ruta histórica inspeccionada (antes de implementar Q2)

`myl/engine/efectos.py::mostrar` valida configuración, revela públicamente las cartas del Castillo en orden físico sin retirarlas y reúne las que satisfacen los requisitos. Después `_continuar_mostrar_destinos` localiza cada UID aún en ese Castillo, mueve una carta, procesa su ETB individual y suspende antes de mover la siguiente si se abrió elección. Al reanudar conserva el índice, los movimientos y el programa restante. `_cerrar_mostrar` baraja una vez salvo derrota. La revelación es secuencial; el movimiento posterior es una segunda fase también secuencial actualmente. No existe una instrucción general «por cada Oro mostrado» en esta API.

Compartir `_mover_a_oro_pagado_comun` con Buscar acredita validaciones y movimiento unitario, no simultaneidad, captura conjunta de ETB ni autorización de CP-020/021. El destino pertenece al tenedor del Castillo, que puede diferir del actor mediante `de="rival"`/`objetivo="castillo_rival"`; no hay parámetro libre de destinatario. `seleccion` no reordena las cartas de Castillo: se usa para Mostrar desde Mano.

## Textos locales y procedencia

Fuente primaria del catálogo usado por el motor: `myl_vigilantes.sqlite`, `CardDb.load()` en modo lectura, campo `CardDef.habilidad`. No se asume identidad con el JSON de scraping: hay diferencias textuales entre ambos. No se amplía ni conecta el catálogo.

Inventario completo de habilidades que contienen «muestra» o «mostrar» inspeccionado: 006, 016, 031, 050, 053, 056, 103, 110, 123, 153, 165, 172, 182, 195, 198, 203, 215, 217, 221, 234, 277, 279, 281, 284, 286, 293, 301. Ninguna contiene las tres redacciones exactas propuestas de dos Oros a Oro Pagado, movimiento por cada Oro o dos instrucciones Mostrar→Oro Pagado. La ausencia se limita a este catálogo.

Textos completos, conservando el campo local `habilidad` (sin corregirlo con el JSON):

**#025 Trono del Cielo** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Única.
> Cuando entra en juego, mira tres cartas del tope de tu Castillo, pon una de ahí en tu mano, otra en el fondo de tu Castillo y ordena el resto.
> Si en su turno anterior tu oponente generó o puso en juego más de un Oro, cuenta como dos Oros para pagar el coste de una carta.

**#043 Espada del Juicio** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> El portador gana 2 de Fuerza e Imbloqueable. Cuando entra en juego y en tu Agrupación, Destierra tres cartas del tope de un Castillo y Roba una carta. Puedes Desterrarla de tu Cementerio para que un Aliado gane o pierda 2 de Fuerza permanentemente.

**#053 Noé** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Indestructible. Cuando entra en juego o bloquee, muestra cartas del tope de tu Castillo hasta mostrar dos Aliados y ponlos en tu mano. Si tenían costes distintos, puedes jugar uno reduciendo su coste en un Oro, hasta un mínimo de 1. Una vez por turno, un Aliado gana Furia.

**#056 Marca de la Bestia** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Puedes jugarlo al comienzo de tu Agrupación. Muestra cartas del tope de tu Castillo hasta mostrar un Oro y ponlo en tu mano. Puedes Desterrarlo de tu Cementerio y pagar el coste de una carta para Desterrarla y Robar tantas cartas como su coste.

**#112 Diadema Angelical** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Cuando entra en juego, Roba una carta. Puedes Barajarlo de tu mano y pagar un Oro para jugar un Aliado o Tótem reduciendo su coste en un Oro hasta un mínimo de 1 y no puede ser Anulado. Cuando sea puesto en tu Cementerio o Destierro, un Aliado pierde 3 de Fuerza por el turno.

**#113 Corona de la Bestia** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Una vez por turno, puedes Robar una carta y Barajar una carta de tu mano. Cuando lo uses para pagar el coste de un Aliado de coste 2 o menos, si atacaste con dos o más Aliados en tu turno anterior, ese Aliado no puede ser Anulado y entra en juego con Furia.

**#165 Falso Profeta** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Muestra la primera carta de tu Castillo. Si es un Aliado, ponlo en tu Cementerio y tu oponente Bota dos cartas, de lo contrario, ponla en tu mano. Puedes repetir este efecto hasta que muestres una carta que no sea Aliado, hasta un máximo de tres veces.

**#227 Vigilantes** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> (Campo habilidad vacío.)

**#228 Serafín** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Cuando entra en juego, nombra una carta. Utilizar habilidades de la carta nombrada cuesta un Oro adicional hasta tu próximo turno.
> Puedes Desterrarlo para prevenir que un Aliado o Tótem sea Anulado o su habilidad cancelada.

**#234 Alicia en Wonderland** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Cuando entra en juego, muestra cartas del tope de tu Castillo hasta mostrar dos Aliados de distinto coste y ponlos en tu mano.
> Cuando entra en juego, nombra una carta para que pierdan su habilidad en todas las Zonas mientras este Aliado esté en juego.

**#277 Acabar la esperanza** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Exhumar. 
> Si es Anulado, genera un Oro y Roba una carta. 
> Convierte un Oro o carta de coste 3 o menos en una carta del mismo tipo, sin habilidad. Muestra cartas del tope de tu Castillo hasta mostrar hasta dos cartas de ese tipo, ponlas en tu mano y Baraja el resto. 

**#279 Activar Tenshi Z** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem. Pon el Oro en tu Oro Pagado, la otra carta en tu mano y Baraja el resto. 
> Puedes Desterrarlo de tu Cementerio para que una carta pierda su habilidad por el turno. 

**#284 Estrella de Kirin** — `myl_vigilantes.sqlite`, `CardDef.habilidad`:

> Cuando entra en juego, muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem y ponlos en tu mano.
> Puedes pagarlo y convertirlo en un Oro sin habilidad para convertir un Oro o carta de coste 2 o menos en una carta del mismo tipo sin habilidad.

Comparación: #053 documenta revelación plural seguida de poner en Mano; #165 una revelación unitaria con repetición; #284 revela dos categorías y las pone en Mano; #279 es el caso real con Oro Pagado, pero solo un Oro y otro destino. Ninguno acredita la redacción sintética de dos Oros a Oro Pagado ni una cláusula «por cada Oro».
 Los programas con dos Oros y los vetos/ETB declarativos de prueba son **fixtures sintéticos técnicos**, no textos atribuidos a cartas reales.

## Preguntas pendientes

- **Q1:** ¿Un efecto que termina de mostrar varias cartas y después ordena poner varias en Oro Pagado constituye un lote CP-020, o exige movimiento/ETB por carta? Separar esta pregunta de un texto que ordene poner inmediatamente cada Oro y de dos instrucciones independientes. No hay carta con la primera redacción exacta en el catálogo inspeccionado.
- **Q2 — IMPLEMENTADA con alcance acotado:** Para #279, ambos destinos, el barajado y el cierre del Talismán deben terminar antes de declarar/resolver ETB(A), en ambos órdenes físicos, según el especialista aportado por el usuario. [Procedencia y límites](respuesta_especialista_tenshi_z.md). Las regresiones posteriores acreditan el perfil Q2; no es adopción universal.
- **Q3:** Si A introduce una continua que impide entradas posteriores, ¿B de un conjunto múltiple de Mostrar entra bajo CP-021? Solo preguntar después de decidir Q1; no emitir CP-021 automáticamente con CP-020.
- **Q4 (diseño técnico condicionado a Q1–Q3):** Audiencia segura de una aplicación eventualmente adoptada: ¿el código del aviso revelaría un objetivo retenido/protegido no autorizado? Contrato técnico: en duda, auditoría interna; no hay autorización actual de un emisor BR-11.

- **Q5 (alcance/recorrido):** Bajo la prohibición literal de interactuar con `jugandose=True`, ¿Mostrar omite la carta protegida y sigue buscando las siguientes o se detiene antes de ella? No extender automáticamente el dictamen de reserva para costes. La revelación actual se conserva como hallazgo pendiente, no como protección completa.
- **Q6 (contrato de selección pendiente):** ¿El destino después de una elección conserva la copia originalmente revelada y rechaza/omite una salida y reentrada al Castillo, o autoriza reencontrar la UID física de una copia nueva? Falta decisión específica de Mostrar; no inferirla de CP-022, que trata tareas ETB capturadas.

## Matriz persistente

PASS técnico significa aserción ejecutada del escenario nombrado; no certifica una interpretación normativa pendiente. BLOQUEADO POR CONSULTA conserva la pregunta y puede tener una observación técnica ejecutada. PENDIENTE significa sin evidencia ejecutada específica. Los controles de otros verbos no son PASS de Mostrar.

| ID | Escenario | Esperado y fundamento | Estado | Prueba concreta | Resultado observado |
| --- | --- | --- | --- | --- | --- |
| BR11-01 | Una carta desde Castillo | Movimiento unitario, ETB y cierre; contrato histórico | PASS técnico | `test_br11_unitario_y_dos_sin_etb_p0_p1`; `test_trono_etb_finishes_before_show_shuffle_and_outer_program` | Unitario sin ETB P0/P1 y unitario con ETB suspendido: un cierre/barajado |
| BR11-02 | Dos cartas sin ETB | Revelación anterior a movimientos; lote normativo Q1 | BLOQUEADO POR CONSULTA Q1 | `test_br11_unitario_y_dos_sin_etb_p0_p1` | P0/P1: dos revelaciones antes del primer movimiento; ambas entran; cero CP-020/021 |
| BR11-03 | ETB(A) abre elección; ubicación de B | Decidir lote frente a carta; Q1 | BLOQUEADO POR CONSULTA Q1 | `test_multiple_gold_etbs_pause_in_order_and_shuffle_once`; `test_br11_suspension_p0_p1_fuente_distinta_objetivo` | B sigue en Castillo durante elección, ya revelada; tras reanudar entra una vez |
| BR11-04 | ETB(A) modifica entrada de B | Revalidación actual frente a lote; Q1/Q3 | BLOQUEADO POR CONSULTA Q1/Q3 | `test_br11_etb_cambia_proteccion_de_b` | ETB sintético protege B; A entra y B queda; no CP-020/021 |
| BR11-05 | Continua de A impide entradas futuras | No retroactividad solo si hay lote acreditado; Q3 | BLOQUEADO POR CONSULTA Q3 | `test_br11_continua_nueva_ambos_ordenes_fisicos` | Veto sintético: A primero bloquea compañera; A segundo permite ambas; entrada futura vetada en todos los casos |
| BR11-06 | Ambos órdenes legales; caso #279 separado de veto sintético | Q2 adoptada: destinos, barajado y cierre de #279 preceden ETB en ambos órdenes; Q1/Q3 no se extienden | PASS Q2 acotado; Q1/Q3 bloqueados | `test_br11_texto_279_destinos_mixtos_ambos_ordenes`; `test_br11_tenshi_jugada_cierra_antes_de_etb` | Roja previa: Arma en Castillo o barajado/cierre ausentes. Ahora Arma en Mano, Castillo barajado y #279 en Cementerio durante elección; P0/P1 y ambos órdenes. Fixture local por Buscar/Jugar autorizado desde Destierro |
| BR11-07 | Dos instrucciones independientes | Mantener secuencia del programa; contrato técnico | PASS técnico | `test_br11_instrucciones_independientes_secuenciales` | Dos cierres y dos barajados; veto de primera impide segunda |
| BR11-08 | Bloqueo preexistente de integrante | No forzar entrada ni avisar lote no aplicado | PASS técnico | `test_br11_bloqueo_previo_y_protegida` | Veto global previo bloquea ambas; protegida individual bloquea solo A. No CP-020/021 |
| BR11-09 | jugandose=True | No interactuar ni mover protegida; AGENTS/DAR 6.34–36 | BLOQUEADO POR CONSULTA Q5 | `test_br11_bloqueo_previo_y_protegida` | A protegida no se mueve pero se revela; B entra. La protección informativa no queda acreditada y el recorrido esperado está pendiente |
| BR11-10 | Aborto durante ETB | Corte común de ETB y exterior; cierre del Castillo intervenido | PASS técnico corregido | `test_br11_aborto_y_error_etb_cortan_exterior`; `test_br11_etb_anidado_cierre_normal_aborto_error` | Roja síncrona movía B/exterior; roja reanudada omitía cierre/barajado. Ahora conserva A, corta B/exterior y cierra/baraja una vez  Perfil Q2 verificado por `test_br11_tenshi_aborto_error_derrota_etb_despues_del_contenedor` y `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte`: ambos destinos y contenedor ya terminaron; se corta el resto del ETB, sin repetir cierre/barajado. |
| BR11-11 | Error durante ETB | Propagar error/cortar; no revertir movimientos legítimos | PASS técnico corregido | Mismos dos tests, subcasos error | Error síncrono llega al resultado exterior; después de dos elecciones se corta exterior y cierra una vez. A permanece en Oro Pagado  Perfil Q2 verificado por `test_br11_tenshi_aborto_error_derrota_etb_despues_del_contenedor` y `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte`: ambos destinos y contenedor ya terminaron; se corta el resto del ETB, sin repetir cierre/barajado. |
| BR11-12 | Retirar última carta | Derrota inmediata; no ETB/barajado/programa exterior | PASS técnico | `test_last_card_entry_to_play_loses_before_etb_or_followup`; `test_br11_resumen_derrota_sin_aplicaciones_registradas` | Derrota antes de ETB/barajado/exterior; resumen P0/P1 correcto |
| BR11-13 | Derrota causada por ETB | Ruta histórica: cortar pasos siguientes. Q2: el contenedor ya terminó; cortar resto del ETB | PASS técnico | `test_etb_defeat_stops_later_show_destination_and_outer_step` | ETB pone B en Mano, vacía Castillo; Mostrar no vuelve a mover B ni baraja/roba  Q2: `test_br11_tenshi_aborto_error_derrota_etb_despues_del_contenedor`, modo derrota: contenedor una vez antes del ETB, sin tail posterior. |
| BR11-14 | Reanudación | No repetir movimientos ni ETB; contrato técnico | PASS técnico | `test_multiple_gold_etbs_pause_in_order_and_shuffle_once`; `test_br11_suspension_p0_p1_fuente_distinta_objetivo` | Un movimiento y ETB por carta, un cierre y un barajado tras espera  Q2: `test_br11_tenshi_elecciones_antes_y_despues_de_captura`, `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte` y jugada real del fixture: contenedor anterior al ETB; un cierre/barajado, orden elegido conservado. |
| BR11-15 | Programa exterior | Exactamente una ejecución tras cierre | PASS técnico | `test_trono_etb_finishes_before_show_shuffle_and_outer_program`; `test_br11_etb_anidado_cierre_normal_aborto_error` | Exterior una vez en normal; cero tras aborto/error/derrota  Q2: `test_br11_tenshi_elecciones_antes_y_despues_de_captura`, `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte` y jugada real del fixture: contenedor anterior al ETB; un cierre/barajado, orden elegido conservado. |
| BR11-16 | Barajado | Una vez tras cierre; cero tras derrota; DAR/contrato | PASS técnico | Tests BR11-10–15 y `test_zero_with_explicit_shuffle_still_shuffles_once` | Una mezcla al cierre normal/abortado/error; ninguna por derrota; cero ordinario no mezcla  Q2: `test_br11_tenshi_elecciones_antes_y_despues_de_captura`, `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte` y jugada real del fixture: contenedor anterior al ETB; un cierre/barajado, orden elegido conservado. |
| BR11-17 | P0/P1 actor | Mismos límites técnicos por asiento | PASS técnico | `test_br11_unitario_y_dos_sin_etb_p0_p1`; `test_br11_suspension_p0_p1_fuente_distinta_objetivo`; `test_br11_continua_nueva_ambos_ordenes_fisicos` | Unitario/doble, suspensión y veto ejecutados por ambos; no extrapolar cruces no probados |
| BR11-18 | Destinatario distinto del actor | API admite Castillo rival; destino al tenedor | PASS técnico | `test_br11_castillo_rival_conserva_owner_y_controlador` | Actor 0/1 opera Castillo rival; dos cartas en Oro Pagado rival |
| BR11-19 | Dueño/controlador | Conservar owner y asignar controller al destinatario | PASS técnico limitado | `test_br11_castillo_rival_conserva_owner_y_controlador` | Owner rival conservado y controller rival asignado. Owner distinto del tenedor fuera del juego se rechaza: no es un estado inicial admitido por el helper |
| BR11-20 | Selección invalidada durante elección | No recuperar objetivo desde otra zona | PASS técnico | `test_br11_objetivo_movido_durante_eleccion_no_se_recupera` | Mirar del ETB pone B en Mano; Mostrar omite su UID y registra objetivo ya movido  Q2: `test_br11_tenshi_eleccion_etb_invalidada_no_repite_destinos` mueve una candidata de Mirar al Cementerio: el ETB no la recupera; destinos de Mostrar y ETB no se repiten. |
| BR11-21 | Sale/reentra misma UID, copia nueva | Determinar identidad de la selección pendiente | BLOQUEADO POR CONSULTA Q6 | `test_br11_observacion_salida_reentrada_misma_uid_copia_nueva` | Fixture con movimientos normales entra/sale B, cambia identidad y vuelve al Castillo; Mostrar vuelve a moverla por UID. No se afirma correcto ni se cambia contrato de selección sin decisión específica |
| BR11-22 | Fuente causal distinta del objetivo | No sustituir fuente por Oro movido | PASS técnico limitado | `test_br11_suspension_p0_p1_fuente_distinta_objetivo`; `test_br11_texto_279_destinos_mixtos_ambos_ordenes` | Fuente #279 distinta queda en Cementerio; no se mueve como objetivo. No certifica toda propagación causal de verbos posteriores |
| BR11-23 | Continuaciones anidadas | Orden interior, Mostrar y exterior sin duplicación | PASS técnico | `test_br11_etb_anidado_cierre_normal_aborto_error` | Dos búsquedas suspendidas dentro del ETB, Mostrar y exterior; normal/aborto/error ejecutados sin repetir ETB ni cierre  Q2: `test_br11_tenshi_elecciones_antes_y_despues_de_captura`, `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte` y jugada real del fixture: contenedor anterior al ETB; un cierre/barajado, orden elegido conservado. |
| BR11-24 | Aplicaciones independientes | No contaminar índice, contexto ni cierre | PASS técnico | `test_br11_programas_independientes_sin_contaminar_contextos` | Dos programas en mismo Game: dos cierres, refs exteriores distintas, ETB hija de su exterior y stack final vacío |
| BR11-25 | Emisión efectiva | No extender CP-020/021 sin alcance adoptado | BLOQUEADO POR CONSULTA Q1/Q3 | Aserciones `sin_cp_lote` en tests BR11 | Cero CP-020/021 aun con dos entradas y veto nuevo; positivo BR-11 sin autorización |
| BR11-26 | Consultas/rechazos técnicos | No emisión; pureza para consultas existentes | PASS técnico limitado | `test_br11_rechazo_previo_no_emite_ni_muta` | n=True rechaza sin alterar cartas/log/RNG. Mostrar no ofrece consulta pura; controles de costes/avisos se verifican aparte |
| BR11-27 | Un aviso por aplicación | Depende de adoptar criterio; no duplicación al reanudar | BLOQUEADO POR CONSULTA Q1/Q3 | `test_br11_suspension_p0_p1_fuente_distinta_objetivo` | Cero CP-020/021 antes y después de reanudar; no prueba positiva de un emisor BR-11 |
| BR11-28 | Audiencia autorizada | Evento no revela datos ajenos; Q4 | BLOQUEADO POR CONSULTA Q4 | `test_contexto_persistente_privacidad_y_presentacion_sanitizada`; `test_helper_exige_audiencia_y_no_ofrece_aviso_publico_generico` | Controles existentes ejecutados y pasan; no son positivo de un evento BR-11 |
| BR11-29 | Ticks/contadores/agrupación | No inferir avisos ocultos; contrato EventLog | BLOQUEADO POR CONSULTA Q4 | `test_aviso_privado_no_se_publica_tras_revelacion_y_no_deja_huecos_tick`; `test_cp003_lote_que_afecta_ambas_manos_separa_las_audiencias` | Controles existentes pasan ticks/agrupación; no son cobertura positiva BR-11 |
| BR11-30 | JSON evento/audiencia | Persistencia del EventLog existente | BLOQUEADO POR CONSULTA Q1/Q4 | `test_resoluciones_anidadas_independientes_y_persistentes`; `test_contexto_persistente_privacidad_y_presentacion_sanitizada` | JSON, audiencia y referencias del EventLog existentes comprobados; falta evento BR-11 adoptado |
| BR11-31 | Refs acción/resolución/evento | Estables en suspensión y anidamiento | BLOQUEADO POR CONSULTA Q1/Q4 | `test_mirar_suspendido_reanuda_la_resolucion_original`; `test_resoluciones_anidadas_independientes_y_persistentes`; `test_br11_programas_independientes_sin_contaminar_contextos` | Persistencia/suspensión genérica comprobada; contextos Mostrar independientes comprobados; falta evento BR-11 adoptado |
| BR11-32 | Resumen por derrota | Resultado terminal y mensaje honesto de cobertura | PASS técnico | `test_br11_resumen_derrota_sin_aplicaciones_registradas` | Ambos actores: ganador/perdedor/finalizada correctos, cero aplicaciones; cobertura parcial |
| BR11-33 | Presencia ambos mazos/aplicador | Contrato analítico; falta aplicación adoptada Mostrar | BLOQUEADO POR CONSULTA Q1/Q3 | `test_agregado_separa_presencia_en_partida_de_aplicacion_por_jugador` | Control existente ejecutado: presencia/aplicador y global único; no cobertura positiva BR-11 |
| BR11-34 | Agregación ocurrencias únicas | Contrato analítico; falta aplicación adoptada Mostrar | BLOQUEADO POR CONSULTA Q1/Q3 | `test_agregado_separa_presencia_en_partida_de_aplicacion_por_jugador` | Control existente ejecutado: presencia/aplicador y global único; no cobertura positiva BR-11 |
| BR11-35 | Partida sin eventos | «sin aplicaciones interpretativas registradas»; no ausencia garantizada | PASS técnico | `test_br11_resumen_derrota_sin_aplicaciones_registradas` | Literal exacto, ausencia_garantizada=False y cantidad_aplicaciones=0 |

## Revisión por bloques

- Bloque 1: fuentes, código y catálogo inspeccionados; matriz inicial creada antes de ampliar reproducciones. Ningún cambio de motor ni emisor. Q1–Q4 abiertas.
- Bloque 2: 15 tests nuevos integrados en la suite registrada de Mostrar, 27/27 pasan. Revisión fila por fila: los PASS son técnicos acotados; Q1–Q6 conservan bloqueo; identidad BR11-21 y protección BR11-09 quedan finalmente bloqueadas por Q6/Q5. Se corrigió el corte, no la decisión de lote. Las primeras ejecuciones también corrigieron fixtures inválidos (una #228 Aliado usada como Oro, owner distinto de tenedor fuera del juego y retorno a Castillo sin extremo): esos fallos de prueba no se atribuyen al motor.
- Bloque 3/final: revisión de las 35 filas después de las suites y antes del informe. 20 PASS técnicos (incluidos límites explícitos), 15 BLOQUEADOS POR CONSULTA y 0 EN REVISION técnica; cero filas pendientes sin identificación. No son 20 interpretaciones certificadas. IDs únicos BR11-01–35, tabla de seis columnas y nombres de pruebas comprobados en los archivos reales. Los controles genéricos de EventLog se registran como controles, no como PASS de un emisor de Mostrar inexistente.

## Ejecución y consulta de la auditoría previa (histórica)

Ejecución de la auditoría previa: 2026-10-06, todos los comandos terminaron con código 0. No se heredan conteos históricos. BR-11 y el blindaje global permanecen abiertos.

| Comando/control | Resultado | Evidencia durable |
| --- | --- | --- |
| `python -m unittest tests.test_mostrar_auditoria tests.test_buscar_oro_pagado tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios tests.test_mirar_continuacion tests.test_poner_en_juego_disparadores -v` | 199/199: Mostrar 27, Buscar 25, avisos 58, trazabilidad 10, continuaciones Mirar 25, disparadores 54 | [Salida específica](br11_suites_especificas.txt) |
| `python tests/test_mostrar.py` | 74 aserciones, cero fallos | [Salida Mostrar](br11_mostrar.txt) |
| `python tests/test_elecciones.py` | 53 aserciones, cero fallos | [Salida elecciones](br11_elecciones.txt) |
| `python tests/test_costes.py` | 194 aserciones, cero fallos | [Salida costes](br11_costes.txt) |
| Validador documental normal | 93 IDs, 12 columnas, TR 33/33, enlaces 59/59, resúmenes concordantes | [Salida validador](br11_validador.txt) |
| Validador documental `--self-test` | Rechaza faltante/duplicado/inesperado, enlace/ancla rota y resumen falso | [Salida self-test](br11_validador_self_test.txt) |
| `python -m py_compile myl/engine/efectos.py myl/engine/game.py tests/test_mostrar_auditoria.py` | Código 0 | Ejecución terminal, sin cambios adicionales |
| `python tests/run_all.py` | 74/74 suites en 84.2 s, 640.000 operaciones fuzz y 2.500 partidas de regresión | [Salida completa](br11_run_all.txt) |

El validador canónico no valida esta matriz nueva por sí mismo. Se comprobó adicionalmente que contiene exactamente BR11-01–35 sin duplicados, seis columnas uniformes, enlaces locales existentes y referencias a funciones de prueba existentes. Ningún resultado convierte las Q1–Q6 en una respuesta recibida/adoptada.

## Defectos técnicos corregidos y límites

La prueba roja `test_br11_aborto_y_error_etb_cortan_exterior` falló en aborto y error porque B acababa en Oro Pagado. La caracterización previa también observó el marcador exterior ejecutado y `errores={}`. El código descartaba el diccionario que devuelve el coordinador. Se captura ese resultado y se reutilizan `_resultado_contiene_aborto` y `Game._errores_anidados_entrada`: solo se cierra Mostrar, se conservan los movimientos legítimos y se propaga aborto/error. No se altera cuándo entran A/B en el caso normal.

La prueba roja `test_br11_etb_anidado_cierre_normal_aborto_error` falló en aborto y error tras dos elecciones: cero `barajar_castillo` y sin `mostrar_resuelto`. El reanudador común cancelaba el resto correctamente, pero su cierre de búsquedas no reconocía `mostrar_reanudar`. Ahora ese mismo recorrido admite el cierre de Mostrar con `solo_cerrar=True`, sin mover pendientes ni ejecutar exterior. `_cerrar_mostrar` mantiene el guard de derrota y no baraja después del fin.

**Fundamento técnico (no nuevo dictamen):** `Documentacion/02_decisiones.md` D24 documenta la cadena y corte por aborto/derrota; D25 documenta propagación de errores síncronos/reanudados; D31 conserva el coordinador y cadena común. Esos antecedentes de otras rutas no determinan la simultaneidad de Mostrar. `Documentacion/plan de implementacion de poner_en_oro_pagado.md`, escenario 35, acredita el contrato del coordinador: aborto/error de ETB corta exteriores sin revertir movimientos. El intérprete `aplicar_programa` y `Game._continuar_disparadores_entrada` ya transportan aborto/errores; `Documentacion/07_verbos.md`, Mostrar, sitúa sus ETB/elecciones dentro de su resolución antes del exterior. El DAR local Mostrar manda barajar después del efecto que intervino Castillo; el contrato histórico `_cerrar_mostrar` corta esa obligación por derrota. Esta corrección restaura la propagación técnica, no usa esos documentos para declarar Mostrar simultáneo.

No se modificaron CardDb, conexiones ni `completo_carta`, ni se añadieron emisores o IDs canónicos. `solo_cerrar` se transporta por la continuación existente; no hay cola ni log paralelo. Los mensajes de error se devuelven por la ruta de resultado existente; no se publican motivos nuevos en `mostrar_resuelto` ni avisos.

**Límites adicionales identificados:** (a) la fase de revelación incluye una carta `jugandose=True`, aunque el helper impide moverla; falta decidir si el recorrido debe omitirla o detenerse, y revisar el alcance de la interacción informativa; (b) Mostrar captura UID/destino, no identidad de copia; una salida/reentrada con la misma UID al Castillo puede volver a satisfacer el destino pendiente. La prueba de BR11-21 caracteriza esta conducta, no la adopta como correcta. Se requiere contrato específico de selección pendiente/revalidación para decidir el arreglo; no heredar sin más la captura de tareas ETB de CP-022. Estos dos límites impiden presentar BR11-09/21 como blindaje integral.

## Consulta histórica reproducible — Q2 ya respondida en la incorporación posterior

**Caso real Q2:** #279 Activar Tenshi Z, texto local completo reproducido arriba. P0 resuelve su cláusula de Mostrar; Castillo desde el tope: #025 Trono del Cielo (A), #043 Espada del Juicio (B), #053 Noé, #234 Alicia en Wonderland, #056 Marca de la Bestia, #277 Acabar la esperanza. No hay bloqueos ni protegidas. A y B se muestran sin salir aún del Castillo. La ruta actual pone A en Oro Pagado y abre la elección Mirar de ETB(A); B sigue en Castillo. En el orden inverso B ya está en Mano al entrar A.

**Pregunta:** ¿La instrucción posterior «Pon el Oro en tu Oro Pagado, la otra carta en tu mano» debe completar ambos destinos antes de procesar ETB(A), en ambos órdenes físicos, o el movimiento/ETB es por carta? Separar la revelación una a una de ese movimiento posterior. La respuesta para Buscar no decidió este caso.

Reproducción por APIs normales, con las definiciones reales sin llamar manualmente al ETB:

```python
from tests.test_mostrar_auditoria import nueva, poner
from myl.engine import Zone
from myl.engine.efectos import aplicar_programa

g = nueva(12290)
fuente = poner(g, 0, 279, Zone.CEMENTERIO)
cartas = [poner(g, 0, n, Zone.CASTILLO) for n in (25, 43, 53, 234, 56, 277)]
aplicar_programa(g, [{"v": "mostrar", "params": {
    "requisitos": [
        {"filtro": "oro", "destino": "oro_pagado"},
        {"filtro": {"tipo": ["Arma", "Tótem"]}, "destino": "mano"},
    ], "motivo": "activar_tenshi_z",
}}], 0, fuente_uid=fuente.uid)
print(cartas[0].zona, cartas[1].zona, g.elecciones[0].clave)
# Oro Pagado, Castillo, mirar_destino:...
```

Esto representa la cláusula por la API genérica, como el control histórico M5 de `tests/test_mostrar.py`; no declara implementada toda la carta #279 ni conecta otra cláusula. Repetir con (43,25,53,234,56,277) reproduce el orden inverso, observado por `test_br11_texto_279_destinos_mixtos_ambos_ordenes`.

**Caso sintético Q1/Q3, explícitamente sin carta real atribuida:** configuración `mostrar(n=2, filtro="oro", destino="oro_pagado")` sobre A/B y cartas de reserva en Castillo; A abre elección en ETB o introduce el veto declarativo de BR11-05. Si se autoriza una instrucción plural posterior de poner, ¿aplica CP-020 y, solo con su condición propia, CP-021? ¿Qué cambia para «por cada Oro mostrado, ponlo» y para dos instrucciones independientes? Solicitar el texto real correspondiente si se quiere decidir una carta concreta: esas redacciones no se encontraron en el catálogo local.


## Incorporación de respuesta del especialista para #279 (2026-10-06)

El usuario aportó [respuesta y reporte sobre Tenshi Z](respuesta_especialista_tenshi_z.md). El especialista exige completar destinos, barajado y cierre del Talismán antes de declarar/resolver ETB(#025), en ambos órdenes físicos. La consulta Q2 del caso concreto tiene respuesta; se sustituye para ese caso el estado «sin criterio» por **respuesta recibida, implementación pendiente**. La atribución de indivisibilidad y su aplicación a #279 siguen como interpretación recibida; el cotejo del DAR fue local y no certifica un ruling externo.

Según el usuario, no hubo trabajo del implementador después de la última revisión. Esta incorporación modifica solo documentos. El reporte original se conserva íntegro. El [prompt siguiente](prompt_implementador_br11_tenshi_z.md) exige probar también el cierre de la jugada del Talismán: la reproducción anterior con fuente ya en Cementerio no verifica esa frontera. No basta con mover el conjunto antes de ETB ni con posponerlo solo hasta barajar Mostrar.

Q1/Q3/Q5/Q6 y el mapeo de trazabilidad siguen pendientes; no se amplía a Buscar/BR-10 ni se adopta la propuesta `pending_triggers` como arquitectura obligatoria. No se crean IDs canónicos o emisores y no se modifican los 93 registros ni sus clasificaciones. El detalle de BR11-06 pasa a pendiente de implementación; la matriz principal conserva 20 PASS técnicos previos, 14 bloqueados por consulta y 1 pendiente de implementación. Esos PASS y sus conteos son evidencia histórica de la auditoría, no certificación del nuevo orden. BR-11 y el blindaje global siguen abiertos.

Revisión final de esta incorporación: 35 IDs únicos y seis columnas; vínculos a respuesta/reporte/prompt existentes. Validador normal y `--self-test` correctos. Runner documental de integridad: [74/74 suites en 85.1 s](br11_registro_respuesta_run_all.txt). No se cambió motor ni se verificó aún el orden del dictamen.

### Bloque de implementación 2026-10-06: regresión roja

Matriz revisada: Q2 sigue PENDIENTE IMPLEMENTACIÓN; ningún PASS nuevo. Dos pruebas, seis subcasos fallan antes del arreglo (`br11_tenshi_rojo.txt`): con Oro primero el Arma sigue en Castillo; con Arma primero falta barajado, y en la jugada el Talismán sigue en origen. La jugada usa Buscar/Jugar desde Destierro, con autorización y fixture local, porque la API actual rechaza Talismanes desde Mano. No se cambia esa limitación ni se conecta #279.

## Implementación Q2 autorizada por el usuario (2026-10-06)

Contrato interpretativo recibido y adoptado para esta implementación, no ruling oficial verificado: en la cláusula de Tenshi Z ambos destinos, barajado y cierre del Talismán preceden declaración/resolución ETB. Se conserva la revelación una a una. El código reconoce exclusivamente dos requisitos unitarios sin `distinto`: filtro `oro` → `oro_pagado` y filtro `{"tipo": ["Arma", "Tótem"]}` → `mano` (orden de grupos/tipos indiferente). No reconoce nombres de cartas ni el motivo del efecto; no generaliza a varios Oros ni a otras expresiones de filtro no acreditadas. Solo los ETB de este perfil se difieren; Buscar/BR-10 conserva su contrato.

Diseño técnico: `_preparar_etb_lote((carta,))` captura la entrada efectiva inmediatamente con copia/controlador/observadores fijados. El contenedor conserva pasos internos del coordinador existente. `aplicar_programa`, la lista directa de verbos y `secuencia` comparten el alcance local de Game; la llamada directa a Mostrar despacha tras su cierre. Las elecciones transportan el alcance y anexan un único `mostrar_despachar_capturadas` a `programa_restante` cuando existen capturas. No se añaden pasos vacíos a continuaciones ajenas. El despacho consume antes de suspender y usa `entrada_despachar_restantes`, con `orden=None` admitido para iniciar declaración/orden. Los ETB anidados tienen su propio alcance. Se conserva EventLog y su contexto de resolución; no hay cola global ni coordinador paralelo.

El cierre de Talismán ya realizado no se repite si su ETB posterior aborta/falla. Una derrota corta inmediatamente; las capturas previas no se despachan, no hay barajado ni cierre reglamentario posterior al final. Abortos/errores del contenedor descartarán sus capturas; un aborto/error ETB después de terminar el contenedor corta el resto del ETB sin revertir movimientos o costes. El fixture de jugada usa Buscar/Jugar autorizado desde Destierro: el motor actual no permite jugar Talismanes desde Mano. Es una prueba de la ruta común de resolución/cierre, no una conexión de #279 ni una reproducción de una autorización impresa de esa carta.

Revisión de bloque: 41 pruebas de Mostrar/auditoría pasan (27 anteriores, una de ellas adaptada al dictamen, y 14 incorporadas). Las 35 filas originales se conservan: 21 PASS acotados y 14 bloqueados, con alcance histórico explícito. BR11-06 acredita Q2; Q1/Q3/Q5/Q6 siguen pendientes. Las subfilas siguientes exigen evidencia propia y no alteran IDs canónicos.

| ID | Escenario | Esperado y fundamento | Estado | Prueba concreta | Observado |
| --- | --- | --- | --- | --- | --- |
| BR11-Q2-01 | Caso real #025/#043, ambos órdenes | Ambos destinos/barajado antes de elección; dictamen Q2 | PASS | `test_br11_texto_279_destinos_mixtos_ambos_ordenes` | Arma en Mano y un barajado durante espera, sin CP-020/021 |
| BR11-Q2-02 | Jugada de #279, P0/P1 y ambos órdenes | Cierre de Talismán anterior a ETB, Q2 | PASS | `test_br11_tenshi_jugada_cierra_antes_de_etb` | Un cierre; source en Cementerio sin jugandose; ticks de mezcla/cierre anteriores a ETB; orden final de Castillo exactamente el elegido por Trono |
| BR11-Q2-03 | Oro sin ETB, Arma/Tótem, propio/rival, ambos actores/órdenes | Mismos destinos, owner/controller correctos; APIs | PASS | `test_br11_tenshi_sin_etb_totem_rival_y_propiedad` | 16 subcasos, Mano/Oro Pagado del tenedor, un barajado, cero elecciones |
| BR11-Q2-04 | Veto previo / Oro protegido | No capturar entrada rechazada; restricciones existentes | PASS técnico; Q5 bloqueada | `test_br11_tenshi_bloqueo_previo_y_protegida_no_capturan` | Captura cero; Oro queda, Arma llega; protegido se revela históricamente (sin certificar esa revelación) |
| BR11-Q2-05 | Última carta, ambos actores/órdenes | Derrota inmediata, sin despachar capturas ni exterior | PASS | `test_br11_tenshi_ultima_carta_corta_capturas_y_exterior` | Se captura Oro solo si entró antes del último movimiento; cero ETB/barajado/exterior, ganador rival |
| BR11-Q2-06 | Normal/aborto/error/derrota durante ETB | Contenedor anterior; cortar tail ETB sin repetir destinos | PASS | `test_br11_tenshi_aborto_error_derrota_etb_despues_del_contenedor` | Exterior una vez antes de ETB; tail solo en normal, error propagado, derrota terminal |
| BR11-Q2-07 | Dos elecciones exteriores antes/después de captura | Diferir hasta el final real del contenedor | PASS | `test_br11_tenshi_elecciones_antes_y_despues_de_captura` | ETB cero en ambas esperas; después elección Mirar, exterior una vez, un barajado |
| BR11-Q2-08 | Fuente sale/reentra y cambia controlador | Resolver tarea con captura original; CP-022, no Q6 de selección | PASS técnico | `test_br11_tenshi_captura_copia_controlador_antes_del_despacho` | ETB una vez por controlador/copia originales; CP-022 una vez privado a P0, ausente en P1, JSON conserva audiencia/refs. No aviso de diferimiento |
| BR11-Q2-09 | Aplicaciones independientes | Capturas/contextos aislados | PASS | `test_br11_tenshi_dos_aplicaciones_independientes` | Dos ETB/barajados, refs/padres diferentes, alcance final vacío |
| BR11-Q2-10 | Aborto/error del contenedor tras captura y elección | No despachar capturas canceladas | PASS | `test_br11_tenshi_corte_contenedor_no_despacha_capturas` | Ambos destinos ya hechos; ETB cero y alcance liberado |
| BR11-Q2-11 | ETB con dos elecciones, normal/aborto/error | Continuar solo ETB pendiente, no contenedor terminado | PASS | `test_br11_tenshi_etb_anidado_dos_elecciones_y_corte` | Contenedor una vez antes de ambas elecciones; ETB/cierre/barajado únicos |
| BR11-Q2-12 | Otro Mostrar dentro de ETB | Frontera propia del efecto anidado | PASS | `test_br11_tenshi_otro_mostrar_dentro_del_etb` | Exterior, interior y luego segundo ETB; dos cierres/mezclas sin contaminación |
| BR11-Q2-13 | Jugada común directa, error/aborto ETB | No finalizar de nuevo Talismán ya cerrado | PASS | `test_br11_tenshi_jugada_directa_error_etb_no_repite_cierre` | Un cierre y carta_jugada, source Cementerio, error/aborto propagados |
| BR11-Q2-14 | APIs directas verbos/secuencia/Mostrar | Despachar en la frontera de cada contenedor existente | PASS | `test_br11_tenshi_interfaces_directas_respetan_contenedor` | Exterior antes de ETB; Mostrar directo después de mezcla; un barajado |
| BR11-Q2-15 | Candidata de Mirar invalidada en espera | No recuperar candidata del Cementerio ni repetir Mostrar | PASS técnico | `test_br11_tenshi_eleccion_etb_invalidada_no_repite_destinos` | Candidata queda en Cementerio; un ETB/barajado y movimiento a Mano del perfil |

Fuentes de cartas utilizadas en Q2: números/textos reales de #025, #043 y #279 ya transcritos arriba desde catálogo local. Para la alternativa Tótem se usa **#044 El Arca**, tipo Tótem, solo como destino a Mano (su habilidad no se ejecuta). Los programas de ETB/vetos/corte usados con #113, #227 y las auxiliares son fixtures sintéticos identificados en los tests; no se atribuyen esos programas al texto impreso. Ningún cambio a datos, CardDb, conexiones o completo_carta.

Instrumentación: el diferimiento Q2 no tiene mapeo canónico autorizado en el maestro. No se emite CP-020 (solo un Oro entra), CP-021 ni un ID inventado. Las pruebas positivas de CP-022 se limitan a su condición independiente de tarea capturada tras salida; no cubren un aviso del diferimiento. BR11-25/27–31/33–34 permanecen bloqueadas para tal aviso. Los controles existentes verifican privacidad, ticks, JSON, referencias, resumen y agregación; BR11-32/35 mantienen el texto honesto de cobertura. Pendiente concretar mapeo y audiencia antes de instrumentar Q2.

Texto local adicional **#044 El Arca** (fuente: `myl_vigilantes.sqlite`, `CardDb.load()` en lectura, campo `CardDef.habilidad`):

> Cuando entra en juego, puedes Robar dos cartas o pagar un Oro para buscar un Oro en tu Castillo y ponerlo en tu Oro Pagado. Puedes Barajarlo para prevenir que una carta sea afectada por un efecto oponente. En tu Fase Final, Baraja hasta dos cartas de los Cementerios por cada Tótem que controles.

Revisión de bloque previa al runner: se revisaron las 35 filas y las quince subfilas Q2 contra las aserciones ejecutadas; las filas de instrumentación permanecen bloqueadas por mapeo/audiencia, no se marcan PASS por controles ajenos. Próxima verificación: runner completo y validador después de actualizar documentos.

## Verificación final de la implementación Q2 (2026-10-06)

Todas las ejecuciones siguientes son nuevas y terminaron con código 0. Revisión final de la matriz: 35 IDs originales únicos (21 PASS acotados, 14 bloqueados) y quince subescenarios Q2 con evidencia individual. La auditoría estructural confirma seis columnas, nombres de pruebas existentes y destinos de enlaces; no convierte controles genéricos en cobertura positiva del aviso pendiente. Reporte original conservado: SHA256 `2BF3245FD08D981269D3452F508BE7A80761F34FF06D60D0E8B95451B7432DC8`.

| Ejecución | Resultado | Salida |
| --- | --- | --- |
| Suites dirigidas Mostrar/auditoría, Buscar→Oro Pagado, avisos, trazabilidad, Mirar, disparadores y Buscar/Jugar Talismanes | 252/252: 41 + 25 + 58 + 10 + 25 + 54 + 39 | [Log dirigido](br11_tenshi_suites_especificas.txt) |
| `python tests/test_costes.py` | 194 aserciones, cero fallos | [Costes](br11_tenshi_costes.txt) |
| `python tests/test_mostrar.py` | 74 aserciones, cero fallos | [Mostrar](br11_tenshi_mostrar.txt) |
| `python tests/test_elecciones.py` | 53 aserciones, cero fallos | [Elecciones](br11_tenshi_elecciones.txt) |
| Validador documental normal | 93/93 IDs, 33/33 TR, 59/59 enlaces y resúmenes concordantes | [Validador](br11_tenshi_validador.txt) |
| Validador `--self-test` | Autopruebas negativas rechazadas correctamente | [Autoprueba](br11_tenshi_validador_self_test.txt) |
| Compilación de efectos, game, elecciones y auditoría Mostrar | Sin errores | [Compilación](br11_tenshi_compilacion.txt) |
| Revisión estructural matriz propia | 35 + 15 IDs, columnas, pruebas y destinos comprobados | [Revisión](br11_tenshi_revision_matriz.txt) |
| `python tests/run_all.py` | **74/74 suites en 85.4 s** | [Runner completo](br11_tenshi_run_all.txt) |

La roja previa de seis subcasos está en [br11_tenshi_rojo.txt](br11_tenshi_rojo.txt). En un primer control posterior Mirar detectó un paso vacío innecesario: se eliminó antes de la ejecución final. Un fixture de invalidación inicialmente suponía rechazo de una UID que salía/reentraba; esa suposición no se convirtió en cambio de regla. La regresión final invalida por traslado a Cementerio y verifica el comportamiento acotado existente. Los eventos de movimiento a Mano omiten UID por privacidad; la prueba cuenta el movimiento con razón/destino del perfil y comprueba la zona física de B, sin exigir una filtración al log público.

Consultas aún pendientes con sus estados reproducibles en Q1/Q3/Q5/Q6: varios Oros tras Mostrar, efecto de una continua nueva en ese conjunto, recorrido ante carta protegida, identidad de selección pendiente que sale/reentra. Q4: ¿qué criterio canónico y audiencia debe registrar específicamente el diferimiento Q2? Ejemplo reproducible ya verificado: #025, #043, #053, #234, #056, #277 desde tope; al abrir Mirar, #043 está en Mano y el Castillo fue barajado. No usar CP-020 para ese caso de una sola entrada. Q2 funcional queda acreditada; BR-11 y el blindaje global no se declaran completos.

## Rectificación de Q2, procedencia y CP-037 (2026-10-06)

La autoría de Tenshi Z fue confirmada posteriormente por el usuario como **especialista A**. [CP-037](../CP-037_mostrar_destinos_mixtos_etb_diferido/caso.md) cubre exclusivamente el diferimiento del perfil mixto; no se fuerza CP-020 ni se cambia Buscar de C. Las frases anteriores de mapeo/autoría pendientes son históricas. Se corrigió la dependencia de forma sintáctica: filtros declarativos de tipos equivalentes reciben Q2, sin eliminar condiciones extra ni evaluar predicados para detectar perfil. Inventario vigente 94 (37 CP + 57 A-D); corte anterior 93 preservado como historia.

[Rectificación, roja y matriz BR11-R01–R18](br11_q2_rectificacion.md): traza únicamente interna al comenzar primera tarea diferida válida, un evento por aplicación, referencias y actor persistentes. La captura pendiente no se etiqueta como despacho realizado; bloqueo, sin tareas, opcionales omitidas, error/derrota previos al despacho no avisan. Las vistas pública/P0/P1 no reciben eventos ni huecos de ticks/contadores. Resúmenes y agregados internos identifican aplicación sin inferir causalidad. Q1/Q3/Q5/Q6 siguen pendientes; BR-11 y blindaje global abiertos.

La brecha de instrumentación Q2 señalada anteriormente queda sustituida por CP-037 en las ramas efectivamente cubiertas por BR11-R01–R18. Los estados anteriores de BR11-25/27–31/33–34 siguen siendo historia de la revisión inicial; para Q2 se dispone ahora de emisión interna, unicidad, privacidad, JSON, refs, resumen y agregado específicamente probados. No convierte las preguntas Q1/Q3 de varios Oros en PASS.

Verificación final de esta rectificación CP-037: **267 pruebas dirigidas PASS** (56 de Mostrar/auditoría, incluidas 15 nuevas Q2 y 960 variantes), costes 194, Mostrar 74 y elecciones 53 aserciones sin fallos; validador normal y `--self-test` correctos (94 IDs, 60 enlaces, 33 TR); runner posterior a la corrección del validador **74/74 suites en 90.9 s**. [Matriz de 18 escenarios y salidas finales](br11_q2_rectificacion.md#verificación-de-la-rectificación). Revisión final específica realizada; los conteos anteriores son históricos. BR-11 permanece abierto y no se resuelven Q1/Q3/Q5/Q6.

## Cierre BR-11 (2026-10-06)

Q1/Q3, Q5 y Q6 se resolvieron con dictámenes del Especialista Claude (interpretaciones de IA, no rulings oficiales), adoptados provisionalmente por el director por delegación del usuario e implementados. Q4 (audiencia) queda decidida: los avisos nuevos son solo de auditoría interna; CP-020/021 del lote de Mostrar usan la audiencia privada de Buscar.

| Consulta | Criterio | Dictamen | Contrato aplicado |
| --- | --- | --- | --- |
| Q1/Q3 | [CP-038](../CP-038_mostrar_lote_oro_pagado_etb_tras_cierre/caso.md) | [ECL-001](../especialista_claude/ECL-001_mostrar_varios_oros_lote.md) | Instrucción plural a Oro Pagado = lote CP-020/021; ETB de todo Mostrar tras destinos, barajado y cierre del contenedor; instrucciones separadas secuenciales |
| Q5 | [CP-039](../CP-039_mostrar_omite_protegidas_baraja_en_huecos/caso.md) | [ECL-002](../especialista_claude/ECL-002_mostrar_recorrido_carta_protegida.md) | Omitir protegidas sin revelar ni contar; barajado en huecos; veto D25.7 levantado para Mostrar |
| Q6 | [CP-040](../CP-040_mostrar_seleccion_copia_nueva/caso.md) | [ECL-003](../especialista_claude/ECL-003_mostrar_seleccion_copia_nueva.md) | Sin sustitución ni reencuentro por UID; Mostrar continúa |

**Filas que pasan de BLOQUEADO a PASS:** BR11-02, BR11-03, BR11-04, BR11-05 y BR11-25 (CP-038 + CP-020/021: lote, ETB tras cierre, continua no retroactiva, emisión efectiva); BR11-09 (CP-039, fixture corregido con un Talismán protegido); BR11-21 (CP-040, sustituye la observación anterior); BR11-27 y BR11-28 (un aviso por aplicación y audiencia de solo auditoría, comprobados por `assert_solo_auditoria` en las vistas pública/P0/P1). BR11-29/30/31/33/34 conservan solo la evidencia de controles genéricos del EventLog (ticks, JSON, referencias, resumen y agregado): no hay prueba específica para CP-038–040 y no se marcan PASS. Fuera de alcance: gramática «por cada» y Buscar→Oro Pagado (elevado al usuario por ECL-001).

**Pruebas.** 22 nuevas en `tests/test_mostrar_auditoria.py::BR11Cierre` (`test_cp038_*`, `test_cp039_*`, `test_cp040_*`, P0/P1, Castillo propio/rival, ambos órdenes). Pruebas históricas reescritas al contrato adoptado (antes observaban la ruta carta a carta): `test_trono_etb_runs_after_show_shuffle_and_outer_program` (antes `…_finishes_before_…`), `test_multiple_gold_etbs_after_batch_and_shuffle_once` (antes `…_pause_in_order_…`), `test_etb_defeat_after_container_stops_remaining_etb` (antes `test_etb_defeat_stops_later_show_destination_and_outer_step`), `test_br11_objetivo_movido_antes_de_su_destino_no_se_recupera` (antes `…_durante_eleccion_…`), `test_br11_aborto_y_error_etb_tras_contenedor` (antes `…_cortan_exterior`), `test_br11_salida_reentrada_misma_uid_copia_nueva_no_se_mueve` (antes `test_br11_observacion_…`); además se actualizaron `test_br11_unitario_y_dos_sin_etb_p0_p1`, `test_br11_continua_nueva_ambos_ordenes_fisicos`, `test_br11_bloqueo_previo_y_protegida`, `test_br11_castillo_rival_conserva_owner_y_controlador`, `test_br11_suspension_p0_p1_fuente_distinta_objetivo`, `test_br11_etb_anidado_cierre_normal_aborto_error`, `test_br11_etb_cambia_proteccion_de_b`, `test_br11_tenshi_bloqueo_previo_y_protegida_no_capturan` (Q2-04, Talismán protegido), `test_br11_programas_independientes_sin_contaminar_contextos` y `test_q2_restricciones_y_predicados_no_se_reducen`. Las referencias a nombres antiguos en las secciones anteriores son históricas.

**Evidencia.** Regresión roja previa: [br11_cierre_rojo.txt](br11_cierre_rojo.txt) (22 pruebas, 34 fallos y 7 errores, incluido el `ErrorDeInvariante` de ECL-002 §8 y el veto D25.7). Verificación final: `tests.test_mostrar_auditoria` 78/78; `tests/test_mostrar.py` 74 aserciones sin fallos; `tests/test_costes.py` 194 aserciones sin fallos; `tests.test_criterios_provisionales_eventos` + `tests.test_trazabilidad_criterios` 68/68; validador normal (97 filas, 33 TR, 63 enlaces) y `--self-test` correctos; `py_compile` correcto; `python tests/run_all.py` 74/74 suites.
