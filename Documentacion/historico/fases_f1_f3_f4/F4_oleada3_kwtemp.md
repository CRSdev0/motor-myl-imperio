# F4 oleada 3 / D.KWTEMP: estados temporales y palabras clave por efecto (2026-11-01)

> **Actualización 2026-11-02 (ECL-030, [F4_ecl030](F4_ecl030.md)):** las DUDAS 1, 2 y 3 de §6 están resueltas: #095 (Indestructible indefinido, CP-098), #113 (condición del pago, CP-099) y #014/#047 (Exhumar con coste adicional de Botar, CP-101) pasan a completas; la DUDA 4 (#024/#060) tiene criterio adoptado pero sigue sin implementar; la DUDA 5 (`debe_atacar` con tope) y la 6 quedan confirmadas. Las tablas de §3 y §5 describen el estado del 2026-11-01.

## 1. Alcance

- Extiende `conceder_keyword` y los estados temporales de la copia para cubrir lo que faltaba en la fila D.KWTEMP de [`F4_oleada3_estado.md`](F4_oleada3_estado.md): estados que no son palabra clave (`no puede salir del juego`, `debe atacar`, «no puede ser afectada por efectos oponentes»), `No puede atacar` / `No puede bloquear` temporales, conceder a cartas del oponente o a un objetivo del Paso A, y quitar una palabra clave por efecto.
- Fragmento `datos/programas/oleada3_kwtemp.json`: 6 diseños nuevos (#014, #095, #113, #132, #159, #214) y una extensión (#024). Las reimpresiones #047 y #060 salen de `tools/generar_reimpresiones.py` (que ya hereda las `extensiones`).
- Sin cambios en CardDb ni en textos impresos; sin cambios en `F*_adopciones.md` ni en `criterios_provisionales/especialista_claude/`. **Sin CP nuevo** (ver §5): la lectura es literal del DAR o está cubierta por adopciones vigentes.

## 2. Contrato

| Pieza | Dónde | Qué hace |
|---|---|---|
| `conceder_keyword` ampliado | `efectos.conceder_keyword` | Acepta `carta` (UID, o `{"ref": clave}` del Paso A, o `"fuente"`), propia u oponente en juego o propia del Cementerio; `de: propio / rival / cualquiera` para la elección sin objetivo; `keyword` admite también `No puede atacar` y `No puede bloquear` (son las keywords `KW_NO_ATAQUE` / `KW_NO_BLOQUEA`, ya leídas por `es_no_atacable` / `es_no_bloqueable`). Duraciones `turno`, `proximo_turno`, `permanente`. Respeta la inmunidad (`puede_ser_afectado`): la carta que no puede ser afectada se omite sin impedir al resto (`keyword_omitida`). |
| `quitar_keyword` | `efectos.quitar_keyword` | «Un Aliado pierde Furia [por el turno]»: efecto de instancia con `datos["quita"]`. Prevalece sobre lo impreso, lo concedido y las auras (DAR 7.4; ECL-012 Q9): `cards.keywords_efectivas` aplica `& ~quitadas` y `continuas.keywords_con_auras` lo aplica de nuevo tras sumar las auras. |
| `conceder_estado` | `efectos.conceder_estado` | Estado temporal de una carta EN JUEGO: `no_sale`, `debe_atacar`, `inmune_oponentes`. Efecto de instancia `cards.EFECTO_ESTADO`, lectura única `cards.estado_temporal(inst, estado)` (pura). No depende de la habilidad de la copia (el silencio no lo quita) y se purga al salir del juego como cualquier efecto. |
| `no_sale` | `GameState.puede_salir_del_juego` | Un único predicado más: además del marcador `no_puede_salir_hasta_turno` y de la habilidad propia (ECL-026 P2), consulta `estado_temporal(inst, "no_sale")`. Todas las rutas (Barajar, Desterrar, Destruir, Subir, costes) ya lo usan. |
| `debe_atacar` | `Game.atacantes_obligados` | PURA. Solo en el turno de su controlador y para los Aliados que pueden atacar ahora (sin «No puede atacar», con Furia o con un turno en juego, sin restricción): «en la medida de lo posible». `_declarar_ataque` exige incluirlos (con un tope de atacantes basta llenar el tope de obligados) y `acciones_legales` solo ofrece ataques que los incluyan. |
| `inmune_oponentes` | `Game.puede_ser_afectado` | La carta en juego no puede ser afectada por efectos cuyo controlador sea el oponente de su controlador. Se mide por el controlador del EFECTO (`_controlador_del_efecto`, 08:133-134, como CP-094), no por el dueño de la carta fuente; combate y reglas (sin fuente) no son efectos de carta. Es la misma consulta que usan todos los verbos, así que Destruir, Desterrar, Barajar, silenciar, conceder, etc. la respetan. |
| Entrada con palabras clave | `GameState.registrar_keywords_al_entrar` / `mover` | «Entra en juego con Furia»: se registra por UID de la carta que se va a jugar; `mover` la aplica como efecto permanente de la copia al entrar, ANTES de capturar el ETB (junto a «entra sin habilidad», CP-049), y descarta el registro en cualquier otro cambio de zona. `buscar` con `destino: jugar` acepta `no_anulable` (inmunidad a Anular fijada en el Paso A, como `jugar`) y `con_keywords`. |
| Ref en habilidades | `game._VERBOS_REF_HABILIDAD`, `VERBOS_CON_REF_OBJETIVO` | Los tres verbos admiten `{"ref": clave}` en activadas, disparadas y Talismanes (`_aplicar_paso_con_objetivo`: revalidación CP-041, inmunidad por verbo en `_inmunidad_ante_verbo`) y se cuentan como verbos que afectan a una carta para la prevención (`_VERBOS_AFECTAN_CARTA`). |
| Condición `fuente_en_zona` | `condiciones.py` | `{zonas: [reserva_oro, oro_pagado, ...], negar}`: «si está en tu Reserva» (#214). |

Duración sin texto: el DAR 7.5 da por indefinido un efecto sin duración; por eso «gane Furia» de #024 y «entra en juego con Furia» son `permanente`. Los programas declaran siempre la duración (el defecto `turno` del verbo solo conserva #190).

## 3. Cartas

| Carta | Estado | Cláusulas |
|---|---|---|
| #132 Jared | **completa** | activada desde la Mano o el Cementerio (Desterrarlo y un Oro): un Aliado PROPIO del Paso A pierde su habilidad y no puede salir del juego hasta tu próximo turno (`perder_habilidad` con `y_no_sale_del_juego`; ya existía) |
| #159 Jafet | **completa** | ETB opcional (`repartir` hasta 5 entre Barajar y Desterrar de los Cementerios, y Robar 3); activada desde la Mano (Desterrarlo y 2 Oros): hasta dos Aliados de cualquier controlador no pueden salir del juego hasta tu próximo turno (`conceder_estado no_sale`) |
| #214 Carro de Sol | **completa** | activada de una vez por turno con tres modos (Furia / Indestructible / Imbloqueable por el turno a un Aliado de coste 2 o menos); activada desde la Reserva (`fuente_en_zona`) que se Destierra para Desterrar una carta en juego de coste 2 o menos |
| #095 Orden Restaurado | **parcial (DUDA 1)** | Todo implementado y probado: busca un Aliado de coste 1 y lo juega sin pagar su coste, no anulable y con Furia al entrar; activada del Cementerio (`inmune_oponentes` + Indestructible). Queda parcial solo por la duración de Indestructible |
| #113 Corona de la Bestia | **parcial** | activada de una vez por turno (Robar y Barajar una de la mano). Falta «Cuando lo uses para pagar el coste de un Aliado…» (DUDA 3) |
| #014 / #047 Belfegor | **parcial** | activada de Vigilia (buscar una carta a tu Cementerio y un Aliado gana Furia por el turno) y continua (+1 de Fuerza a tus demás Aliados). Falta «Botar tres cartas para jugarlo desde tu Cementerio» (DUDA 2) |
| #024 / #060 Estirpe Maldita | **parcial** | «Roba dos cartas» (ya estaba) y activada del Cementerio (Aliado de coste 2 o menos gana Furia, indefinida). Faltan «por cada Aliado de distinto coste… como Aliado de Fuerza 2 sin habilidad» y «tus Aliados ganan 1 de Fuerza permanentemente» (DUDA 4) |

## 4. Pruebas

- Motor: `tests/test_disparadores_kwtemp.py` (56): conceder a carta propia u oponente, duraciones, inmunidad, `No puede atacar` / `bloquear` temporales, `quitar_keyword` (impresa, concedida, aura #043), `no_sale`, `inmune_oponentes`, `debe_atacar`, entrada con palabras clave (antes del ETB, solo la UID registrada, descartada si no entra), pureza de las consultas, validaciones de formato y condición `fuente_en_zona`.
- Cartas: `tests/test_cartas_oleada3_kwtemp.py` (57): un test por cláusula (`test_cNNN_*`) y las reimpresiones #047 y #060.
- Registradas en `tests/run_all.py`; `tests/test_programas.py::CARTAS_COMPLETAS` recoge #132, #159 y #214.
- **Roja** (antes de implementar): el módulo de motor ni siquiera importaba (`EFECTO_ESTADO` no existía) y 51 de las 57 pruebas de cartas fallaban (sin entrada de catálogo o sin los verbos); tras el motor y el fragmento quedó una (la comprobación de la inmunidad a Anular, cuyo espía se corrigió).
- Cambios de contrato en tests existentes: ninguno.

## 5. Criterios

- No se abre CP-098: ninguna lectura exige un aviso `solo_auditoria` nuevo. «Quitar prevalece sobre conceder» es ECL-012 Q9; «no puede salir del juego» concedido es ECL-026 P2; «efecto oponente» se mide por el controlador del efecto como CP-094 (ECL-029 P5); «sin duración = indefinido» es el texto literal de DAR 7.5. Siguiente CP libre: CP-098.
- Si el director adopta alguna DUDA, se abrirá entonces el CP con su procedimiento completo.

## 6. DUDAS

1. **#095 Indestructible: ¿«este turno» alcanza también a «gane Indestructible»?** El texto es «para que una carta no pueda ser afectada por efectos oponentes este turno y gane Indestructible». Lectura literal del DAR 7.5 (un efecto sin duración es indefinido): Indestructible permanente. Lectura conservadora aplicada: ambos por el turno. Cambiar a la literal es una línea (`duracion: permanente` en el segundo paso) y la carta pasaría a completa.
2. **#014 / #047 Belfegor, «Botar tres cartas para jugarlo desde tu Cementerio pagando su coste».** ECL-009 D2 (adoptado, `F3_adopciones.md`) lo trata como Exhumar con un coste de Botar sumado, no como una activada. El Exhumar actual no admite un coste adicional de Botar (hace falta pagarlo en el Paso B de `_jugar_carta` con la validación previa atómica de `AGENTS.md` §2). Se dejó pendiente en lugar de modelarlo como activada (que se cancelaría y abriría Paso D, contra D2). Es el residuo `D.COSTEDECL` de la tabla §3 de `F4_oleada3_estado.md`; la fila D.KWTEMP lo daba por resuelto («solo ella») y no lo estaba.
3. **#113 Corona de la Bestia, «Cuando lo uses para pagar el coste de un Aliado…».** Necesita un evento de «Oro usado para pagar una jugada» (no existe) y una inmunidad a Anular fijada después del Paso A de esa jugada (ECL-005 Q13.4 la fija en el Paso A). La infraestructura de «entra con Furia» y la condición de historial (`atacaste con 2 o más Aliados en tu turno anterior`) ya están. Queda para D.TRIGMOV/D.ORO.
4. **#024 / #060 Estirpe Maldita.** La primera cláusula necesita un constructor `por_cada` dentro de un Talismán (D.CTORTAL, pieza 5 del orden) y poner en juego convirtiendo la carta en un Aliado de Fuerza 2 sin habilidad; la tercera, un `modificar_fuerza` masivo («tus Aliados»). El estado de la fila D.KWTEMP la contaba «solo ella» por la cláusula 4, que sí queda hecha.
5. **`debe_atacar` y la Batalla.** En el motor, `OMITIR_BATALLA` cierra la Vigilia y lleva a la Batalla si hay atacantes posibles, y en la declaración hay que atacar con al menos un Aliado; el estado solo añade «el obligado debe estar entre los atacantes». Ninguna carta del catálogo conectado lo concede todavía (#238 Brujas de Belial es de D.CONTROL), así que no se emite aviso ni CP. Con dos obligados y un tope de atacantes menor se exige llenar el tope de obligados (lectura «en la medida de lo posible»).
6. **«Un Aliado» sin calificador (Belfegor, Carro de Sol, Estirpe, Jafet).** Se lee como Aliado en juego de cualquier jugador (alcance por defecto del Glosario «Afectar», ECL-012 Q1). Solo Jared dice «que controles».
7. **Jared sobre la propia Jared en juego / orden de pago.** Jared solo se usa desde la Mano o el Cementerio, así que el Aliado elegido nunca es ella misma.

## 7. Verificación final

- `python tests/run_all.py`: **170/170 suites en 1954.9 s** (una sola pasada, sin fallos).
- `test_costes.py` 235 aserciones, 0 fallos; `test_criterios_provisionales_eventos` + `test_trazabilidad_criterios` 68 pruebas OK; `validar_matriz_integracion_avisos.py` y `--self-test` OK; `py_compile` OK; `auditar_partidas.py` sin hallazgos; `generar_reimpresiones.py --check` OK (19); `metricas_catalogo.py --estricto` OK (184 con entrada, 96 completas).
