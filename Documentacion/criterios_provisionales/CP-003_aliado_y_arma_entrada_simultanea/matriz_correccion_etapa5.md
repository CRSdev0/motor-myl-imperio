# CP-003 — Matriz de corrección de `poner_en_juego` etapa 5

Contrato: la rectificación CP-003 adoptada por el usuario es un criterio interpretativo provisional, no un ruling oficial específico. P5-33 se reabrió tras la revisión independiente. Cada PASS de esta matriz refiere a aserciones ejecutadas; no cierra la auditoría etapa 6.

| ID | Contrato esperado | Prueba ejecutada | Estado | Resultado observado | Defecto / corrección y verificación posterior |
|---|---|---|---|---|---|
| CP003-R01 | W sola en Mano sin Portador permanece en Mano; no comienza el intento. | `test_04_sin_portador_legal_inicial_arma_permanece_sin_etb` | PASS | Para P0 y P1, no hay movimiento, cambio de snapshot, ETB ni beneficio. | Sin defecto. Verificado en `tests.test_poner_en_juego_etapa5` (35/35). |
| CP003-R02 | P+W sin designación: P entra; W permanece en Mano. | `test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro` | PASS | P0/P1 y órdenes P,W/W,P producen P en Defensa y W en Mano. | La rama sin designación ya cumplía. Verificación posterior: 35/35. |
| CP003-R03 | P+W con `portador=P.uid` produce el mismo resultado; UID no crea legalidad. | `test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro` | PASS | Las cuatro variantes antes rojas ahora mantienen W en Mano y no la clasifican desviada a Cementerio. | `portador_futuro` confundía falta inicial de Portador con pérdida posterior. Se dejó de preparar Portador futuro desde un Aliado fuera del juego. Verificación posterior: 35/35. |
| CP003-R04 | Selección P,W y W,P tiene el mismo resultado para variantes designadas y no designadas. | `test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro` | PASS | Ambos órdenes, con ambos valores de designación, dan el mismo resultado. | Causa corregida en la clasificación inicial, sin prioridad por orden. Verificación posterior: 35/35. |
| CP003-R05 | Los casos P+W anteriores funcionan para P0 y P1. | Subtests de `test_12_...`; P0/P1 en `test_04_...` | PASS | Las ramas parametrizadas producen resultados equivalentes para ambos jugadores. | Verificación posterior: 35/35. |
| CP003-R06 | W sin Portador inicial no tiene ETB, vínculo, evento de entrada ni movimiento a Cementerio. | `test_04_...`; `test_12_...`; `test_34_...`; `test_35_...` | PASS | W permanece físicamente en Mano, `portador.armas` queda vacío, no se registra movimiento de W ni se ejecuta su ETB. | Se eliminó la desviación indebida causada por el estado `portador_futuro`. Verificación posterior: 35/35. |
| CP003-R07 | P procesa su ETB y el exterior sigue exactamente una vez; W no procesa ETB. | `test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro` | PASS | Se observan 2 Oros del ETB de P + 5 del exterior, una entrada de P y cero ETB de W. | Confirmado por API de programa. Verificación posterior: 35/35. |
| CP003-R08 | Si el ETB de P abre una elección, W permanece en Mano durante y después; no hay reintento retroactivo. | `test_34_etb_de_P_abre_eleccion_y_W_sigue_en_mano_sin_reintento` | PASS | Durante la elección P ya entró, W continúa en Mano y solo P disparó; tras `Game.aplicar(Action.elegir_cartas(...))`, W sigue en Mano y el exterior concluye una vez. | Nueva regresión de suspensión y continuación. Verificación posterior: 35/35. |
| CP003-R09 | Arma con Portador legal inicial en Defensa entra y se anexa. | `test_01_arma_explicita_desde_mano_se_anexa_sin_jugarse`; `test_02_...` | PASS | Arma en Apoyo y vínculo con el Portador de Defensa, con un ETB. | Distingue falta inicial de Portador del caso de intento legal. Verificación posterior: 35/35. |
| CP003-R10 | Arma con Portador legal inicial en Ataque entra y se anexa. | `test_10_armas_de_ambos_jugadores_y_portador_en_ataque` | PASS | Portadores en Ataque siguen siendo válidos y conservan destino/control. | Comportamiento preservado. Verificación posterior: 35/35. |
| CP003-R11 | Intento legalmente iniciado cuyo Portador sale durante la espera manda W al Cementerio sin ETB. | `test_30_portador_que_sale_durante_eleccion_envia_arma_al_cementerio` | PASS | El Portador capturado sale; W se desvía a Cementerio y no entra ni dispara ETB. | No se confundió con ausencia inicial. Verificación posterior: 35/35. |
| CP003-R12 | Pérdida posterior por control, capacidad o prohibición conserva Cementerio sin ETB. | `test_14_portador_que_pierde_control_o_capacidad_desvia_arma`; `test_15_prohibicion_de_portar_sobrevenida_desvia_sin_etb` | PASS | Los subcasos de control/capacidad y veto posterior desvían W como estaba establecido. | Se conservaron las ramas de pérdida de Portador ya capturado. Verificación posterior: 35/35. |
| CP003-R13 | Referencia/copia obsoleta rechaza técnicamente; no se convierte en pérdida reglamentaria. | `test_16_copia_nueva_de_portador_no_sustituye_la_capturada` | PASS | La copia nueva no sustituye el Portador capturado y la continuación antigua se rechaza sin entrada de W. | Clasificación técnica preservada. Verificación posterior: 35/35. |
| CP003-R14 | Otra entrada legal independiente del lote se resuelve; W no recibe otro intento. | `test_35_otra_entrada_legal_no_reintenta_arma_sin_portador` | PASS | P y Oro entran; W sigue en Mano, con `sin_portador`, sin desvío ni ETB. | La resolución parcial no vuelve a evaluar W retroactivamente. Owner/control del Oro se conserva/asigna al destinatario. Verificación posterior: 35/35. |
| CP003-R15 | Owner, zonas, privacidad y RNG se conservan; no se agrega barajado. | Aserciones de snapshot en `test_04_...`; movimientos/vistas/RNG en `test_12_...`; RNG en `test_35_...` | PASS | W mantiene owner y Mano, no hay evento de movimiento suyo ni revelación en vista rival; el RNG permanece idéntico. | No se toca Castillo ni se añade barajado. Verificación posterior: 35/35. |

## Registro de reproducción y corrección

| Corte | Evidencia | Resultado |
|---|---|---|
| Antes del cambio de código | `python -m unittest tests.test_poner_en_juego_etapa5.PonerEnJuegoEtapa5.test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro -q` | FAIL reproducido: 4 subcasos fallaron (P0/P1 × P,W/W,P) al designar `portador=P.uid`; W apareció en Cementerio. Las variantes sin designación pasaron. |
| Después de la corrección | `python -m unittest tests.test_poner_en_juego_etapa5 -q` | 35 pruebas ejecutadas, 0 fallos. La prueba 12 cubre explícitamente ambos jugadores, ambos órdenes y ambas designaciones; pruebas 34–35 cubren elección suspendida y otra entrada del lote. |
| Verificación cruzada y general | Suites Poner unitarias/selector/disparadores/etapa 5, arrastre, Buscar/Jugar, Oro Pagado, Mostrar, elecciones, triggers, programas y continuas; `tests/test_costes.py`; `python -m py_compile ...`; `python tests/run_all.py` | 405 pruebas cruzadas, OK; 194 aserciones de costes, OK; compilación código 0; 72/72 suites generales en 83,3 s. |

## Resumen actual

- PENDIENTE: 0
- PASS: 15
- FAIL: 0
- BLOQUEADO POR DUDA: 0
- Defectos abiertos: ninguno para CP-003. La auditoría independiente de etapa 6 permanece pendiente.
