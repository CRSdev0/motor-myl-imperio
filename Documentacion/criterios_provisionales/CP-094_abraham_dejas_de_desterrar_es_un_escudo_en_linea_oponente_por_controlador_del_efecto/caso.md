# CP-094 — Abraham (#089) y Miguel Grau (#233): «dejas de Botar o Desterrar» es un escudo EN LÍNEA; «oponente» se mide por el controlador del efecto, F4 D.TRIGMOV / ECL-029 P5

Versión documental: **2026-11-01**. Procedencia: Especialista Claude (sub agente de IA; [ECL-029](../especialista_claude/ECL-029_trigmov.md), D5 y D6: media-alta en la naturaleza, media en «oponente»); adoptado por el director por delegación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-029»). Interpretación de IA; no ruling oficial.

## Escenario

#089: «Si Botas o Destierras del tope de tu Castillo esta carta por daño o efecto oponente, dejas de Botar o Desterrar cartas y Destiérralo». #233: la misma cláusula con «Botas esta carta desde tu Castillo por daño». Hasta ahora la rama «Desterrar del tope por efecto oponente» de #089 era una disparada `movida` (con declaración, Paso D y límite por turno) que no hacía nada útil.

## DAR literal citado

- `08:432-444`: los reemplazos modifican el movimiento mientras ocurre. ECL-016 Q1 / D16: los Escudos de Daño no son disparadas.
- `08:340-343` («Luego»): lo posterior no se aplica si lo anterior no se resolvió por completo. `08:427`: el daño de combate se asigna una vez.
- `08:133-134`: el controlador del efecto es quien utilizó la habilidad o jugó el Talismán. ECL-018 R1-R3 (CP-059): «por efecto oponente» cubre solo el efecto, nunca un coste.

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

1. **Alcance.** «Dejas de Botar o Desterrar» detiene solo **esa** acción en curso (también el resto del daño de combate). Las demás partes del efecto siguen; lo que va tras un «Luego» no se aplica (el Desterrar movió menos cartas de las pedidas).
2. **Naturaleza.** Toda la cláusula funciona como un Escudo de Daño: reemplazo en línea, sin declaración, sin Paso D y sin límite por turno. La carta ya está en el Destierro, así que «Destiérralo» no añade nada.
3. **«Oponente»** califica solo a «efecto» y se mide por el controlador del efecto (el marco que resuelve su Paso E o el controlador pasado por el verbo), no por la fuente. «Por daño» se lee de cualquier origen.
4. **Un coste nunca la activa**: ni `coste_desterrar` ni `coste_botar` (ni el Botar del pago) detienen nada.

## Contrato técnico

La entrada de #089 deja de tener la disparada `movida:abraham_botado_o_desterrado_del_tope` y declara `interrumpe_movimiento: [{de, causa, posicion, causante}]` (formato de `cuando` de `movida` sin `interrumpe`; validado al cargar por `_validar_interrumpe_movimiento`). `Game._interrumpe_el_movimiento` (PURA) lo evalúa tras mover cada carta de `desterrar_varias` y de los callbacks de Botar; el silencio lo suprime; una razón `coste_*` nunca interrumpe. `Game.desterrar_varias(controlador=…)` y `Game._controlador_del_efecto` fijan quién es el oponente: el verbo pasa `jugador`; si no, manda el marco en su Paso E; si no, la fuente. La disparada genérica `movida` + `cuando.interrumpe` sigue existiendo para cartas que además disparan algo (no la usa ninguna del catálogo). #233 y la rama de daño de #089 siguen siendo `state.es_escudo_dano`.

## Emisor y audiencia

`Game.desterrar_varias` registra `desterrar_interrumpido` (público, ya existente) y emite el aviso CP-094 con `solo_auditoria=True` y `destinatarios=()`, una vez por interrupción en línea declarada; nunca desde consultas ni por un coste.

## Pruebas

`tests/test_ecl029.py::P5AbrahamEscudoEnLinea` y `AvisosP7P5` (`test_cp094_*`): la rama ya no es disparada, corte en línea sin Paso D ni log de movida, sin consumo de límite, el resto del efecto sigue, nada tras «Luego», efecto propio no corta, oponente por controlador (parámetro y marco), un coste no la activa, Botar por daño y #233 como escudo, aviso. Se actualiza `test_c089_entrada_del_catalogo` (`test_cartas_oleada3_hist`). Registro: [F4_ecl029](../../jugabilidad/F4_ecl029.md).

## Dudas abiertas

- Subcaso del Destierro del daño sobre un Castillo con escudo (`08:193-196`): se mantiene que el escudo corta también ese daño (confianza baja, sin carta conectada que lo ponga a prueba).
