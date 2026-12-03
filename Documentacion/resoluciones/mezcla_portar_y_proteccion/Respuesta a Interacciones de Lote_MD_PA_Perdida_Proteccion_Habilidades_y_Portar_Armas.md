# Respuesta reglamentaria — Lote MD-PA

## Pérdida y protección de habilidades × Portar Armas

**Proyecto:** Mitos y Leyendas — formato Imperio 2026, edición *Ángeles y Demonios: Vigilantes*.
**Documento respondido:** `Lote_MD_PA_Perdida_Proteccion_Habilidades_y_Portar_Armas.md` (66 escenarios, grupos A–H).
**Insumo técnico:** `Documentacion/jugabilidad/MD_PA_AUDITORIA_COBERTURA_MOTOR.md` (19 Sí, 41 Parcial, 6 No).
**Fecha:** 14 de noviembre de 2026.
**Naturaleza:** dictamen reglamentario conservador. **No** implementa, no modifica el motor, no crea cartas reales y no altera el catálogo.
**Uso previsto:** base para una decisión explícita del arquitecto y, solo después, para una implementación con cartas ficticias de laboratorio.

---

## 1. Alcance, método y jerarquía de fuentes

### 1.1 Alcance

Se responden los **66 casos** (A01–A10, B01–B08, C01–C08, D01–D08, E01–E08, F01–F08, G01–G08, H01–H08). La prioridad de investigación son los **47 casos No/Parcial**, pero todos reciben respuesta porque varios «Sí» del motor dependen de una lectura que conviene fijar por escrito.

Este documento **no** reabre los cierres A, B, B.5 ni el bloque C. Cuando una respuesta obliga a matizar un criterio aceptado, se indica en el campo «Impacto sobre criterios previos» y se concentra en el apartado 5.2 («Puntos de detención»).

### 1.2 Método

1. Se identifica primero el **texto literal** del DAR o de la aclaración oficial aplicable.
2. Se separa esa base de la **deducción** (inferencia directa sin supuestos adicionales) y del **criterio provisional** (decisión operativa ante vacío).
3. **No se usa el comportamiento del simulador como prueba reglamentaria.** La auditoría técnica solo informa qué está cubierto y qué falta; jamás se cita como fundamento de la regla.
4. Cada escenario se contrasta con el catálogo real de *Ángeles y Demonios: Vigilantes* (302 cartas). Si no existe carta con ese texto, se declara **«Solo supuesto sintético»**.
5. Las cartas de prueba se describen con el prefijo **`FIC-MDPA-<caso>`** y se declaran ficción de laboratorio. **No** son cartas reales ni entran en `datos/`.
6. Ante vacío, se elige la interpretación **más probable y más conservadora**, se marca como provisional y se indica si requiere juez.

### 1.3 Jerarquía de fuentes aplicada

| Nivel | Fuente | Uso |
|---|---|---|
| 1 | DAR Imperio abril 2026: `docs/dar/DAR_General_2026-04.txt` y `docs/dar/secciones/03`, `05`, `06`, `07`, `08` | Regla oficial. Prevalece sobre todo lo demás. |
| 2 | Aclaraciones oficiales de Imperio recogidas en `ACLARACIONES_LOTES_A_B_PORTAR_ARMAS.md` (B1–B4) y criterios aceptados `C1-55`…`C4-58B` | Aclaración oficial o criterio adoptado. Se citan con su ID. |
| 3 | `Especialista/COMPENDIO_REGLAS_IMPERIO_VIGILANTES.md`, `RESOLUCION_REGLAS_6B.md`, `DICTAMEN_02`, `DICTAMEN_03`, `INFORME_puedes_habilidades_simultaneas.md`, `fe_de_erratas_extracted.txt`, `notas_imperio.md` | Interpretación técnica del especialista. Se distingue de la cita literal. |
| 4 | `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md` (AMB-…) | **Contexto operativo del proyecto**, no prueba de la regla. Solo se usa para no contradecir un default ya aprobado sin avisar. |
| 5 | `ARMAS_FINAL_1/2_RESULTADO.md`, `B5_PORTAR_ARMAS_RESULTADO.md`, `AUDITORIA_PORTAR_ARMAS_RESPUESTA.md`, `C5A_RESULTADO.md`, `FB_PA_COMPLEMENTARIA_V_RESULTADO.md` | Antecedentes de cierre. Solo contexto; no acreditan la regla. |
| — | Simulador | **Excluido como evidencia reglamentaria.** |

**Nota de erratas:** la Fe de Erratas de mayo de 2026 es anterior al lanzamiento de *Vigilantes* (3 de julio de 2026) y no contiene cartas de esta edición. Por tanto, el texto impreso/canónico es la versión legal vigente.

### 1.4 Reglas de decisión (R1–R12)

Estas reglas se citan abreviadamente en cada caso. Todas nacen de fuente literal salvo indicación.

- **R1 — Arma portada y pérdida de portador (DAR 3.2 y Glosario «Portar», `08_glosario.md:393-409`).** Un Arma anexada a un Aliado se considera portada; la controla quien controla al portador. **«Si en algún momento un Arma que está o fuera a entrar en juego queda sin portador válido, esa Arma es enviada al Cementerio. Si un Aliado podía portar más de un Arma y deja de tener esa capacidad, la última Arma portada quedará portada y las anteriores son enviadas al Cementerio de su dueño.»** Esa salida **no es destrucción**.
- **R2 — «Pierde habilidades» (DAR 7.1, `07_habilidades.md:15-18`).** Se refiere a **toda la caja de texto de esa carta**, incluidas condiciones, costes y efectos. No borra las concesiones de otras cartas ni convierte la carta en otro objeto.
- **R3 — Condiciones fijadas en A (DAR 7.1 «Condición», `08_glosario.md:106-122`, y DAR 6.A).** Las condiciones se cumplen en el paso A y permanecen hasta el paso E **aunque la carta pierda su habilidad en el proceso**. La validez estructural de R1, en cambio, es un chequeo de estado continuo.
- **R4 — Continuas antes que disparadas de entrada (DAR 7.2, `07_habilidades.md:30-36`).** Las continuas empiezan a funcionar desde que la carta entra en juego, **incluso antes** de que se disparen sus habilidades de entrada o las de otras cartas.
- **R5 — Habilidad utilizada de A a E (DAR 7.3, `07_habilidades.md:45-65`).** Una habilidad válidamente declarada se considera utilizada desde A; silenciar la fuente después **no la cancela** (concuerda con C3-50).
- **R6 — Negativo prevalece (DAR 7.4, `07_habilidades.md:66-77`).** Ante continuas que se contradicen, prevalece el efecto en negativo (restricción sobre la acción). Solo si **no hay negativo** prevalece la continua que primero estaba en juego. No es una regla general de «timestamp».
- **R7 — Duración y no retroactividad (DAR 7.5).** Lo resuelto no se deshace; los efectos sin duración son indefinidos; los modificadores de Fuerza son por el turno salvo indicación.
- **R8 — Bucles (DAR 7.7).** Solo ante un bucle real sin voluntad ni jerarquía: la última carta que entra **no aplica la habilidad que genera el bucle** mientras las demás sigan en juego; sí aplica sus otras habilidades. Al salir otra carta del bucle, la habilidad se reactiva.
- **R9 — «Luego» (Glosario, `08_glosario.md:339-348`).** Lo posterior a «luego» no hace objetivo en A, se resuelve al llegar y exige que lo anterior se haya resuelto **en su totalidad**.
- **R10 — Criterios aceptados del bloque C.** C1-55, C1-56, C1-06L, C2-59, C2-60, C2-E, C2-P1, C2-P2, C2-P3, C3-39A, C3-50, C3-54, C3-39B, C4-35, C4-36, C4-58A, C4-58B (más C1-17, adoptada). Se citan por ID.
- **R11 — Requisito de Fuerza inicial (aclaración oficial de Imperio, lote B1).** Un requisito de Fuerza se comprueba **al portar**; una modificación posterior de la Fuerza **no** deshace la anexión. Solo se reevalúa si el texto impone expresamente mantener la condición.
- **R12 — Conversión y copia (Glosario «Convertir» `08_glosario.md:135-144`, «Copia» `08_glosario.md:85-105`).** El nuevo tipo reemplaza a los anteriores; la carta conserva su habilidad pero no puede usar las que exijan el tipo anterior. Al cambiar de zona es una copia distinta.

### 1.5 Operaciones que **no** son equivalentes

El lote exige no fundir estas expresiones. Se usan con este significado:

| Expresión | Qué hace | Qué **no** hace |
|---|---|---|
| **Pierde habilidades** | Borra la caja de esa carta mientras dure (R2). | No borra concesiones de otras cartas; no cambia el tipo ni la zona. |
| **Pierde una habilidad específica** | Borra solo esa habilidad. | No borra el resto de la caja. |
| **No puede perder habilidades** | Restricción negativa sobre la operación de pérdida; prevalece (R6, C2-60). | No impide una conversión ni una entrada «sin habilidad» (C2-60, criterio del usuario 2026-11-07). |
| **No puede ganar habilidades** | Impide incorporar habilidades nuevas (C2-59). | No borra impresas ni ya aplicadas; no impide portar; no bloquea +Fuerza. |
| **No puede utilizar habilidades** | Restringe la **activación** (AMB-155, DAR 7.2/7.3). | No borra la caja, no apaga continuas ni disparadas. |
| **Entra sin habilidad** | Característica de entrada: la carta entra con la caja vacía por el tiempo indicado. | No es un evento de «pérdida» (la protección no lo bloquea) ni un «no puede ganar» (las concesiones externas siguen). |
| **No puede ser afectado** | Inmunidad a efectos (Glosario «Afectar», `08_glosario.md:10-28`). | No equivale a «no puede ser objetivo» ni a «no puede portar» (C1-06L). |
| **No puede salir del juego** | Bloquea cambios de zona que lo saquen del juego (C4-58A). | No equivale a Indestructible; no bloquea movimientos dentro del juego. |
| **No puede portar Armas** | Prohibición estructural: el portador deja de ser válido (R1). | No es una inmunidad a efectos ni un silencio. |
| **Indestructible / Indesterrable** | Keywords distintas: una impide destruir; la otra, desterrar. | No son intercambiables. |
| **Prevenir** | Impide una acción concreta; si es puntual, necesita ventana de respuesta. | Una prevención puntual no frena una continua que no abre ventana. |

### 1.6 Convenciones de los campos

- **Cobertura del motor:** se copia literalmente de la auditoría (Sí / Parcial / No).
- **Confianza:** **Seguro** = regla literal o aclaración oficial; **Poco Seguro** = deducción sólida con algún tramo no textual; **Muy Inseguro** = vacío, premisa problemática o circularidad no resuelta.
- **Naturaleza:** **Oficial** = DAR/aclaración literal; **Deducción** = inferencia directa; **Provisional** = criterio operativo ante vacío; **Vacío** = el DAR no alcanza y no hay base suficiente ni provisional estable.
- Que un caso sea «muy difícil» no implica que esté sin respuesta. La confianza mide la base normativa, no la dificultad.

---

## 2. Tabla resumen de los 66 casos

> «Cobertura» = auditoría técnica del motor, no calidad de la regla. «Naturaleza» = base de la respuesta de este documento.

| Caso | Cobertura | Respuesta en una línea | Confianza | Naturaleza |
|---|---|---|---|---|
| A01 | Sí | La anexión de B es legal; al caer la capacidad a 1 permanece B (última portada) y A va al Cementerio de su dueño, sin destrucción. | Seguro | Oficial |
| A02 | Parcial | B, última portada, no sale por capacidad: sale A. Si B saliera por otra causa, la capacidad vuelve pero B no regresa; una sola revisión, sin ciclo. | Poco Seguro | Deducción |
| A03 | Parcial | Decide el orden de anexión, no el de resolución: si A es la última portada, A queda aunque esté silenciada y B sale; B puede permanecer aunque su efecto invalidara el estado anterior. | Poco Seguro | Deducción |
| A04 | No | B no puede jugarse: en el Paso A la capacidad aún es 1 y la continua propia de B no está activa; si B es puesta en juego por un efecto, se evalúa al entrar. | Poco Seguro | Provisional |
| A05 | No | El DAR no conoce «no cuenta para el límite»: solo vale si el texto lo dice; al perderlo, A cuenta y el orden de portación decide cuál sale (puede ser A). | Muy Inseguro | Vacío |
| A06 | No | Al perder A su exclusión, A cuenta; por orden, si A es la última portada se queda y sale B; al cesar el silencio no hay reanexión. | Muy Inseguro | Vacío |
| A07 | Parcial | No hay «última» entre anexiones simultáneas: el controlador del efecto ordena sus instrucciones y la última de ese orden queda; sin orden, criterio provisional. | Muy Inseguro | Provisional |
| A08 | Parcial | El DAR dice «última Arma portada», no «jugada»: comprende la puesta en juego; el desempate es el orden de anexión. | Seguro | Oficial |
| A09 | Parcial | Al caer a 1 sale todo menos la última portada, en una sola determinación; las disparadas de salida no cambian lo ya salido. | Poco Seguro | Deducción |
| A10 | Sí | B se anexa legalmente y, al aplicar su prohibición, todas las Armas —incluida B— quedan sin portador válido y van al Cementerio del dueño. | Poco Seguro | Deducción |
| B01 | Sí | Tras silenciar al Aliado, Indestructible sigue por el Arma no silenciada; al silenciar también el Arma, se pierde; dos fuentes no se funden. | Seguro | Deducción |
| B02 | Sí | La concesión puntual indefinida se suspende durante el silencio y vuelve al cesar; la continua del Arma no se toca. | Poco Seguro | Deducción |
| B03 | Parcial | Furia sigue por el Arma no silenciada durante el silencio del Aliado; la concesión puntual se conserva y vuelve al cesar; no hay que elegir fuente. | Poco Seguro | Deducción |
| B04 | Sí | Al silenciar A cesa su silencio y el Aliado recupera de inmediato habilidades y capacidades; lo ya ejecutado no se revierte. | Seguro | Deducción |
| B05 | Parcial | Recupera solo cuando cesan todas las fuentes de pérdida; las concesiones del Arma siguen; si una cesa en un punto de chequeo, se recalcula capacidad y no hay reanexión. | Poco Seguro | Deducción |
| B06 | Sí | «No utilizar» restringe la activación y no quita la capacidad continua; «perder» borra la caja y sí reduce la capacidad: solo en la segunda versión sale un Arma. | Seguro | Oficial |
| B07 | Parcial | «Entra sin habilidad» vacía la caja propia, no impide concesiones externas: el Arma da Indestructible y +2; al cesar, vuelve la caja impresa. | Poco Seguro | Provisional |
| B08 | Parcial | Si es una sola instrucción simultánea, ambas pierden a la vez desde el estado previo; con «y luego», el primer paso puede tumbar capacidad antes del segundo. | Poco Seguro | Provisional |
| C01 | Parcial | La restricción «no puede perder» es negativa y prevalece: el portador no pierde habilidades aunque la misma fuente diga lo contrario. | Poco Seguro | Deducción |
| C02 | Parcial | Prevalece la protección (negativo) sin importar antigüedad ni controlador; si la protección fuera una prevención puntual, necesitaría ventana y no frenaría una continua. | Seguro | Deducción |
| C03 | Parcial | El orden importa: silenciar A primero deja al Aliado sin protección y luego pierde; al revés, la pérdida se previene; «simultáneo» se evalúa con el estado previo. | Poco Seguro | Deducción |
| C04 | Sí | El Indestructible del Arma no silenciado se mantiene aunque el Aliado pierda sus habilidades: la destrucción se previene; si también se silencia A, se destruye. | Seguro | Deducción |
| C05 | Parcial | En resultado son iguales (el portador no pierde), pero la protección impresa puede ampararse a sí misma; la del Arma cesa si el Arma se silencia. | Poco Seguro | Deducción |
| C06 | Parcial | Se conserva lo protegido; no se añade la keyword nueva; el +Fuerza sí se aplica porque no es una habilidad; mantener no es conceder. | Poco Seguro | Deducción |
| C07 | Parcial | «Oponente» se mide desde el controlador del portador: el efecto rival se previene; si primero silencian A, la protección cesa y el silencio pasa. | Poco Seguro | Deducción |
| C08 | Sí | Indestructible no evita la salida por portador inválido: A va al Cementerio de su dueño sin ser destruida; la inmunidad a silencio es irrelevante. | Seguro | Oficial |
| D01 | Parcial | La continua del Arma entra antes que las disparadas de entrada: el Aliado ya está silenciado cuando ocurre la portación y no roba. | Poco Seguro | Deducción |
| D02 | Sí | La jugada fue legal en A; al resolver sin portador válido, B va al Cementerio de su dueño, sin destrucción y sin devolver costes. | Seguro | Oficial |
| D03 | Parcial | La activada válidamente declarada sigue resolviéndose aunque silencien A; si al resolver A ya no está anexada, se resuelve en medida de lo posible. | Seguro | Deducción |
| D04 | Parcial | Fuerza y keywords se recalculan en vivo; la salida por capacidad es un chequeo de estado sin ventana; si el portador muere, sus Armas salen con él. | Poco Seguro | Deducción |
| D05 | Sí | «Y luego» es secuencial: destruida A, el Aliado pierde su protección y puede ser destruido; con «y» simple el DAR no decide (C4-D1): criterio provisional secuencial. | Poco Seguro | Provisional |
| D06 | Sí | La declaración de ataque ya hecha no se deshace al perder Furia; Imbloqueable se comprueba al declarar bloqueadores, así que si se pierde, puede ser bloqueado. | Seguro | Deducción |
| D07 | Parcial | Al vencer la capacidad se aplica el chequeo de estado: queda la última portada y las demás salen; no hay elección de jugador ni ventana de prioridad. | Seguro | Oficial |
| D08 | Parcial | La determinación se hace una vez: las salidas ya realizadas no se revierten y una disparada que devuelve capacidad no reanexa lo que salió. | Poco Seguro | Deducción |
| E01 | Parcial | No elige el jugador: queda la última portada; cada Arma va al Cementerio de su dueño y la salida la procesa el controlador del portador. | Poco Seguro | Deducción |
| E02 | Parcial | El cambio de control no revalida por sí mismo la capacidad; el silencio posterior sí: una sola salida por capacidad, con causa distinta del cambio de control. | Poco Seguro | Deducción |
| E03 | Parcial | Premisa incompatible con DAR 3.2 (el Arma la controla quien controla al portador); en la variante coherente, «oponente» se mide desde el portador y el efecto de P0 se previene. | Muy Inseguro | Provisional |
| E04 | No | El requisito por controlador no existe en el DAR: si el texto lo impone, A sale al cambiar el control; la revisión es conjunta, no por pasos. | Muy Inseguro | Vacío |
| E05 | Parcial | El efecto se resuelve como una unidad y luego se aplica el chequeo de estado; «luego» separa pasos y puede cambiar qué Armas quedan; el desempate no es elección de jugador. | Muy Inseguro | Provisional |
| E06 | Parcial | Si A se silencia primero, la prohibición cesa y el cambio de control se logra; si es simultáneo, prevalece la restricción y no se cambia. | Seguro | Deducción |
| E07 | Parcial | A queda en el Cementerio: el fin del control temporal no reanexa; solo un efecto expreso puede devolverla. | Poco Seguro | Deducción |
| E08 | Parcial | Mientras A esté anexada no puede cambiar de controlador sin el portador (DAR 3.2); si está en Apoyo y cambia, «tus» pasa a leerse desde el nuevo controlador. | Muy Inseguro | Provisional |
| F01 | Parcial | A deja de ser Arma: cesa la anexión sin ir al Cementerio y el conteo baja a 1, así que B sigue legal; al revertir no se reanexa sola. | Poco Seguro | Deducción |
| F02 | Sí | El portador deja de ser Aliado: las Armas quedan sin portador válido y van al Cementerio de sus dueños, sin destrucción; al volver no se reanexan. | Seguro | Oficial |
| F03 | Sí | La conversión «sin habilidad» borra la capacidad: queda la última portada y la anterior va al Cementerio del dueño; identidad y orden se conservan. | Seguro | Deducción |
| F04 | Parcial | Como Tótem no puede seguir portada: cesa la anexión sin Cementerio y «el portador» queda sin referente; al revertir no se reanexa. | Poco Seguro | Deducción |
| F05 | Sí | El Arma sigue al portador a la misma zona fuera del juego, pero en la zona de su dueño; al volver, no se reanexa y el Aliado es copia nueva. | Seguro | Oficial |
| F06 | Parcial | El requisito impreso es parte de la caja (DAR 7.1): al silenciar A deja de exigirse; al recuperar el texto se reexamina y A sale si ya no cumple. | Poco Seguro | Deducción |
| F07 | Parcial | La protección no impide la conversión (es cambio de características, no pérdida): el Aliado queda sin caja propia, A sigue anexada y sus concesiones externas se mantienen. | Muy Inseguro | Provisional |
| F08 | Parcial | Los vencimientos se aplican como un lote y luego se revisa una vez: A vuelve a ser Arma sin reanexión automática y la capacidad se recalcula con lo que quede. | Poco Seguro | Provisional |
| G01 | Sí | El +2 propio no cuenta: al anexar A aún no está en juego; el requisito se comprueba con la Fuerza efectiva de otras fuentes y en el mismo momento para jugar y poner en juego. | Seguro | Deducción |
| G02 | Sí | No hay ciclo: el requisito de Fuerza se comprobó al anexar y una bajada posterior no deshace la anexión (aclaración oficial de Imperio). | Seguro | Oficial |
| G03 | Sí | Igual: el requisito de Fuerza es inicial; la caída por silencio no retira A, salvo que el texto exija mantener la Fuerza de forma continua. | Seguro | Oficial |
| G04 | Parcial | Si A dejó de conceder la raza, B deja de ser válida y sale; la condición racial se reexamina de forma continua, a diferencia del umbral de Fuerza. | Muy Inseguro | Provisional |
| G05 | Parcial | Dependencia circular: se evalúa conjuntamente hasta un punto fijo; al silenciar una, la otra cae en cascada; no hay bucle porque no hay reanexión. | Muy Inseguro | Provisional |
| G06 | No | La desaparición de un bono impreso es recomputación de Fuerza, no un efecto que la modifique: la Fuerza baja aunque exista la protección. | Muy Inseguro | Vacío |
| G07 | Sí | Indestructible impide la destrucción ordenada; no hay regla general que destruya por Fuerza 0; si silencian A antes, la destrucción procede. | Seguro | Deducción |
| G08 | No | El requisito «solo puede ser portada por…» es caja: mientras A esté silenciada no se exige; al recuperar, se reexamina y sale si el portador ya no cumple. | Poco Seguro | Deducción |
| H01 | Parcial | Si B es la última portada, no sale por exceso: sale A. Si B sale por otra causa, su salida es irreversible y la capacidad vuelve, pero no se corrige la decisión ni se reanexa. | Poco Seguro | Deducción |
| H02 | Sí | Salida por anexo inválido: solo «cuando salga», no «cuando sea destruida»; si A estaba silenciada en la ventana, no dispara. | Seguro | Oficial |
| H03 | Parcial | Las dos salidas se determinan y ejecutan en el mismo chequeo; después se ordenan las disparadas (activo primero); una salida no rescata a la otra. | Poco Seguro | Provisional |
| H04 | Parcial | «Su portador» se refiere al último portador legítimo; puede recibir la concesión puntual aunque esté silenciado; «no puede ganar» la bloquea; debe estar en juego. | Poco Seguro | Deducción |
| H05 | Parcial | No hay bucle real: B sale, cesa su silencio, vuelve la protección, pero nada se reanexa; solo un ciclo de reentrada activaría DAR 7.7. | Muy Inseguro | Provisional |
| H06 | Parcial | La disparada ya declarada se resuelve aunque silencien A; la de salida no se genera si A estaba silenciada en esa ventana. | Seguro | Deducción |
| H07 | Parcial | Cascada: cada salida dispara y puede invalidar otra Arma; se reevalúa hasta punto fijo, con riesgo de bucle solo si hay reanexión. | Muy Inseguro | Provisional |
| H08 | Parcial | El silencio externo pasa porque A ya está suprimida por B: cae la capacidad y sale la más antigua (si es B, cesa la supresión); la protección vuelve pero no deshace el silencio ya resuelto. | Muy Inseguro | Provisional |

**Recuento de esta tabla:** 22 Seguro, 30 Poco Seguro, 14 Muy Inseguro.
**Naturaleza:** 11 Oficial, 35 Deducción, 16 Provisional, 4 Vacío.

---

## 3. Respuesta individual de los 66 casos

> En todos los casos, «FIC-MDPA-…» designa una **carta ficticia de laboratorio**. No es una carta real ni se incorpora al catálogo. Los textos entre comillas angulares son texto declarativo propuesto, no texto impreso de MyL.

### A. Capacidad de portar varias Armas y pérdida de habilidades

---

#### MD-PA-A01 — El segundo Arma elimina la capacidad de portar dos [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético. Ninguna carta de *Ángeles y Demonios: Vigilantes* concede «puede portar más de un Arma». La regla que resuelve el exceso sí es real (DAR, Glosario «Portar»).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A01-A` — Aliado: «Este Aliado puede portar hasta dos Armas». `FIC-MDPA-A01-B` — Arma: «Cuando esta Arma entre en juego, el portador pierde todas sus habilidades».
- **Norma o aclaración aplicable:** DAR 3.2 (`03_tipos_de_carta.md:9-15`); Glosario «Portar» (`08_glosario.md:406-409`), que fija la regla de la última Arma portada y el destino al Cementerio del dueño; DAR 7.2 (la continua entra antes que las disparadas de entrada).
- **Cronología del evento:** 1) El Aliado tiene capacidad 2 y porta A. 2) Se anuncia B: en el Paso A hay hueco (1 de 2) y objetivo válido. 3) Se paga el coste. 4) B entra y se anexa en el Paso E. 5) La continua de B silencia al portador (R4). 6) Chequeo de estado: la capacidad cae a 1; hay dos Armas; «la última Arma portada» es B; A va al Cementerio de su dueño. 7) Después se resuelven las disparadas de entrada de B y las de salida de A.
- **Respuesta propuesta:** La anexión de B fue **legal** (se comprobó con el estado del Paso A). Permanece **B**. **A** va al **Cementerio de su dueño** por pérdida de capacidad, **sin ser destruida** y sin disparar «cuando sea destruida». No existe una prioridad de «última jugada» distinta de la de «última portada».
- **Interpretaciones alternativas:** (i) Sostener que B, al ser la fuente del silencio, no puede beneficiarse de su propio efecto y debe salir. No tiene apoyo textual: la regla ordena por portación, no por causalidad. (ii) Si el silencio de B fuera una disparada que se resuelve después del chequeo, el resultado es el mismo porque B sigue siendo la última portada.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** **Precisión** sobre B2, que habla de «última Arma jugada»; el DAR dice «última Arma portada». En este caso el resultado coincide.
- **¿Necesita consulta a juez?** No. El texto del Glosario es literal y cubre el supuesto.

---

#### MD-PA-A02 — La salida del Arma que silencia restaura capacidad [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético (requiere capacidad 2 y un Arma que silencie; ninguna carta real reúne ambas cosas).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A02-A` — Aliado: «Este Aliado puede portar hasta dos Armas». `FIC-MDPA-A02-B` — Arma: «El portador pierde todas sus habilidades».
- **Norma o aclaración aplicable:** R1 (Glosario «Portar»); DAR 7.4 (negativo y orden de continuas); DAR 7.7 (solo para bucles reales).
- **Cronología del evento:** 1) Capacidad 2; A y B anexadas, B la última. 2) B silencia al portador. 3) La capacidad cae a 1. 4) Una sola determinación: B queda; A sale al Cementerio del dueño. 5) El estado es estable: no hay una segunda pasada que pueda «corregir» la decisión.
- **Respuesta propuesta:** **La premisa «sale B» no se produce por la regla de capacidad.** B es la última portada y, por tanto, **permanece**; sale A. Si B abandonara el juego por **otra causa** (destrucción, destierro, prohibición), la capacidad volvería de inmediato, pero **B ya estaría fuera** y **no se reanexa**: la capacidad recuperada no revierte una salida consumada. La revisión es **una sola** y alcanza un estado estable; **no hay ciclo** porque nada reanexa automáticamente.
- **Interpretaciones alternativas:** Leer «la última Arma portada» como «la última que llegó a estar anexada con capacidad» y, por tanto, expulsar a la fuente del silencio. Es una lectura funcional, pero no es la literal. Si el proyecto la prefiere, debe declararse como criterio propio y apartarse del Glosario.
- **Confianza:** Poco Seguro (la respuesta sustantiva es sólida; la premisa del caso es la que falla).
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B2. No hay contradicción de resultado, pero sí corrección del supuesto.
- **¿Necesita consulta a juez?** No para la regla de orden; **sí** si se quisiera adoptar la variante «sale la fuente del silencio».

---

#### MD-PA-A03 — La capacidad proviene del primer Arma [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A03-A` — Arma: «El portador puede portar hasta dos Armas». `FIC-MDPA-A03-B` — Arma: «Cuando esta Arma entre en juego, A pierde sus habilidades».
- **Norma o aclaración aplicable:** R1; DAR 7.1 (pérdida de la caja de A); DAR 7.2.
- **Cronología del evento:** 1) A anexada; su continua concede capacidad 2. 2) B entra y silencia a A. 3) Cesa la concesión de A: capacidad 1. 4) Chequeo de estado con el orden real de anexión.
- **Respuesta propuesta:** Si el orden fue **A y luego B**, la última portada es B: **B permanece** y **A sale** (además está silenciada, pero sale por capacidad). Si el orden fue **B y luego A**, la última es A: **A permanece** —silenciada y sin conceder capacidad— y **B sale**. **Importa el orden de anexión, no el orden de resolución de los efectos.** B **puede permanecer** aunque su efecto haya invalidado la situación anterior: la invalidez se traduce en la salida de la otra Arma, no en la de B.
- **Interpretaciones alternativas:** Sostener que un Arma cuyo efecto ha dejado de tener sentido debe salir «por coherencia». No hay regla que lo ordene; la coherencia no es un criterio de salida.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B2 (orden de portación).
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-A04 — El Arma entrante se habilita a sí misma [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A04-A` — Arma cualquiera ya anexada. `FIC-MDPA-A04-B` — Arma: «El portador puede portar hasta dos Armas».
- **Norma o aclaración aplicable:** DAR 6.A (condiciones y objetivos se verifican en A); Glosario «Condición» (`08_glosario.md:106-122`); DAR 7.2 (las continuas empiezan «desde que la carta entra en juego»).
- **Cronología del evento:** 1) El portador tiene capacidad 1 y porta A. 2) Se anuncia B. 3) En el Paso A, la capacidad vigente es 1 y B **no está en juego**, así que su continua no se aplica todavía. 4) La condición de portador válido falla: **B no puede jugarse**. 5) Si un efecto **pone en juego** B, no hay Paso A de jugada: B entra y su continua se aplica desde la entrada; la capacidad pasa a 2 y ambas Armas son legales.
- **Respuesta propuesta:** **Jugada normalmente, B no puede jugarse** sobre un portador que aún no tiene hueco: la continua propia no se autohabilita antes de entrar. **Puesta en juego por un efecto, B sí entra**, porque no se comprueba el hueco del Paso A y la capacidad se evalúa con B ya en juego. La distinción «jugar» / «poner en juego» es decisiva.
- **Interpretaciones alternativas:** Aplicar la continua de B «en el anuncio» por analogía con las continuas que ya están en juego. Choca con 7.2, que las ancla a la entrada, y con 6.A, que exige las condiciones en A.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** Sí, solo para la variante de «puesta en juego» por efecto, donde el DAR no describe el orden interno de la anexión.

---

#### MD-PA-A05 — Arma que no cuenta para el límite [M]

- **¿Es posible con cartas reales?** Solo supuesto sintético. El DAR no contiene la operación «esta Arma no cuenta para el máximo»; ninguna carta del catálogo la usa.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A05-A` — Arma: «Esta Arma no cuenta para el límite de Armas del portador». `FIC-MDPA-A05-B` — Arma normal.
- **Norma o aclaración aplicable:** R1 (solo regula el exceso cuando la capacidad ya cayó); DAR 7.1 (si la cláusula es habilidad, se pierde con la caja); DAR 7.4 (negativo).
- **Cronología del evento:** 1) A y B anexadas; A no cuenta; el portador está dentro del límite. 2) Un efecto hace perder al portador la habilidad que permitía portar más Armas. 3) Se recalcula: capacidad 1; A ahora **sí** cuenta. 4) Hay dos Armas para un hueco. 5) Se aplica R1 por orden de portación.
- **Respuesta propuesta:** **No hay exceso mientras la exclusión esté vigente.** Al desaparecer la capacidad adicional, el exceso se mide con A contando. **Qué Arma sale lo decide el orden de portación**, no el hecho de que A fuera la excluida: si A es la más antigua, **A puede ser la que salga**; si A es la última, A se queda y sale B. Si la exclusión solo rige «mientras se cumpla otra condición», al dejar de cumplirse se aplica la misma regla: A empieza a contar y se recalcula.
- **Interpretaciones alternativas:** (i) Tratar «no cuenta» como una propiedad intrínseca del Arma y no como habilidad, de modo que el silencio no la apaga. (ii) Tratar la exclusión como una capacidad del portador. Ninguna tiene texto que la respalde.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Vacío (no existe la operación en el DAR). Se ofrece criterio provisional de reserva.
- **Impacto sobre criterios previos:** Ninguno; B2 no contempla esta operación.
- **¿Necesita consulta a juez?** Sí. Es una mecánica sin texto oficial y cualquier implementación sería una invención.

---

#### MD-PA-A06 — El Arma que no cuenta pierde esa habilidad [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético (misma carencia que A05).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A06-A` — Arma: «Esta Arma no cuenta para el límite». `FIC-MDPA-A06-B` — Arma normal. El silencio de A puede venir de `FIC-MDPA-A06-C` — Talismán: «Una carta en juego pierde su habilidad por el turno».
- **Norma o aclaración aplicable:** R1; R2; DAR 7.2; DAR 7.5 (no retroactividad).
- **Cronología del evento:** 1) A no cuenta; A y B conviven. 2) A pierde su habilidad. 3) A empieza a contar; capacidad 1. 4) Se aplica R1: última portada queda, anteriores al Cementerio. 5) Termina el silencio de A: vuelve a no contar, pero **lo que salió no regresa**.
- **Respuesta propuesta:** **A pasa a contar** y el exceso se resuelve por orden de portación. Si A era la última, **A se queda y B sale**; si A era la anterior, **A sale**. El efecto se trata como **cambio de propiedad del anexo** (deja de estar excluido) y no como pérdida de capacidad del portador, aunque el resultado práctico sea el mismo. Al terminar el silencio **no hay reanexión automática** de la Arma que salió.
- **Interpretaciones alternativas:** Considerar que la exclusión es una regla de cómputo independiente de la caja y, por tanto, no silenciable. No tiene apoyo en 7.1, que incluye condiciones y efectos en la caja.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Vacío (con criterio provisional de reserva).
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** Sí, por la misma razón que A05.

---

#### MD-PA-A07 — Dos Armas se anexan simultáneamente [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético. No hay carta que ponga y anexe dos Armas a la vez.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A07` — Talismán: «Pon en juego y anexa A y B al mismo Aliado».
- **Norma o aclaración aplicable:** R1 (exige identificar «la última»); DAR 7.4 (orden del jugador activo y luego del oponente para habilidades simultáneas); DAR 7.1 (efecto en medida de lo posible).
- **Cronología del evento:** 1) Se resuelve un solo efecto que coloca A y B. 2) No existe un «después» natural entre ambas. 3) Se necesita un orden de entrada para aplicar R1.
- **Respuesta propuesta:** **No hay empate «a ciegas»**: el controlador del efecto ordena las instrucciones de su propio efecto (por analogía con 7.4, que da el orden al jugador activo y luego al oponente). **La última del orden elegido es «la última portada»** y permanece; la otra va al Cementerio de su dueño. Si el efecto pertenece a jugadores distintos, resuelve primero el activo y después el oponente, y la última procesada queda. Si el texto escrito ya impone un orden, ese orden manda. **No** se sortea ni se elige por «controlador de la fuente» de cada Arma.
- **Interpretaciones alternativas:** Declarar que, sin orden, ambas son «la última» y ninguna sale (estado ilegal tolerado). Es incompatible con R1, que obliga a resolver el exceso.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre A07/A08 y B2. Recomiendo **detenerse** aquí antes de implementar (ver 5.2).
- **¿Necesita consulta a juez?** Sí. Es simultaneidad pura sin regla específica.

---

#### MD-PA-A08 — «Última jugada» frente a «última puesta en juego» [M]

- **¿Es posible con cartas reales?** Solo supuesto sintético (requiere capacidad 2).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A08-A` — Arma jugada desde la mano. `FIC-MDPA-A08-B` — Arma puesta en juego por `FIC-MDPA-A08-C` — Aliado: «Cuando entra en juego, pon en juego un Arma de tu Cementerio anexada a este Aliado».
- **Norma o aclaración aplicable:** Glosario «Portar» (`08_glosario.md:408-409`): **«la última Arma portada quedará portada»**. No dice «jugada».
- **Cronología del evento:** 1) A se juega y se anexa. 2) B se pone en juego por un efecto y se anexa. 3) Se pierde capacidad. 4) Se aplica R1: B es la última portada.
- **Respuesta propuesta:** La regla comprende **a B aunque no haya sido «jugada»**: el criterio es **portar/anexar**, no jugar. La referencia de desempate es el **orden de anexión**. No se usa el orden de resolución del efecto, ni la elección del jugador, ni el controlador de la fuente. En consecuencia, **B permanece y A sale**.
- **Interpretaciones alternativas:** Leer «jugada» donde el DAR dice «portada» y, por tanto, conservar A por ser la última efectivamente jugada. Es una lectura contra el texto literal.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** **Precisión** sobre B2, que usa «última Arma jugada». El cambio de palabra tiene efecto práctico exactamente en este caso. **Recomiendo detenerse** y obtener validación explícita antes de tocar el motor (ver 5.2).
- **¿Necesita consulta a juez?** No para la regla; sí para autorizar la precisión del criterio B2 del proyecto.

---

#### MD-PA-A09 — Capacidad ilimitada que cae a una sola Arma [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético. El DAR no define «puede portar cualquier número de Armas» y ninguna carta lo usa.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-A09` — Aliado: «Este Aliado puede portar cualquier número de Armas».
- **Norma o aclaración aplicable:** R1; DAR 7.1 (resolver en medida de lo posible); DAR 7.4 (orden de disparadas).
- **Cronología del evento:** 1) Cuatro Armas anexadas con capacidad ilimitada. 2) Se pierde la capacidad. 3) Capacidad 1. 4) R1: la última portada queda; las otras tres se envían al Cementerio de sus dueños. 5) Después se ordenan y resuelven las disparadas de salida.
- **Respuesta propuesta:** **Salen tres y se queda la última portada.** La determinación es **una sola y simultánea** para las tres («las anteriores son enviadas»), no una retirada de una en una con reevaluación entre medias. Las disparadas de las primeras salidas **no pueden modificar la selección de las restantes**, porque la selección ya se consumó. Si una disparada devolviera capacidad, no reanexa lo que ya está en el Cementerio.
- **Interpretaciones alternativas:** Retirar de una en una, reevaluando tras cada salida, para permitir que una disparada de la primera salida «salve» a las demás. El Glosario usa un plural único («las anteriores son enviadas»), lo que apoya la determinación única.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B2 (determinación única). No contradice el resultado de los casos ya cerrados.
- **¿Necesita consulta a juez?** No para el núcleo; sí si se quiere adoptar la retirada secuencial.

---

#### MD-PA-A10 — Arma que prohíbe portar Armas [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético **como Arma**. El efecto de prohibición existe en una carta real, pero en un Aliado: **#051 Sariel** — «Los Aliados oponentes no pueden portar Armas, pierden 1 de Fuerza y si tienen Fuerza 1 o menos no pueden utilizar su habilidad».
- **Cartas y textos exactos:** `FIC-MDPA-A10` — Arma: «El portador no puede portar Armas». Real: #051 Sariel (Aliado, `myl_vigilantes_cards.json`), texto arriba.
- **Norma o aclaración aplicable:** R1 (Arma sin portador válido → Cementerio); DAR 7.2 (la continua de B actúa desde la entrada); DAR 6.A (la legalidad se comprueba en A).
- **Cronología del evento:** 1) El portador puede portar Armas y no tiene ninguna. 2) Se anuncia B: en A la prohibición aún no existe; la jugada es legal. 3) B entra y se anexa. 4) Su continua se aplica desde la entrada (R4). 5) El portador deja de ser portador válido de **cualquier** Arma. 6) Chequeo de estado: B y cualquier otra Arma del portador quedan sin portador válido y van al Cementerio de sus dueños.
- **Respuesta propuesta:** **B puede anexarse legalmente y después se autoexpulsa.** La prohibición alcanza a **todas** las Armas, incluida su propia fuente, porque R1 no distingue la causa de la invalidez. B y cualquier otra Arma van al **Cementerio de su dueño**, sin destrucción. Si B sale, la prohibición cesa en ese mismo momento, pero las Armas ya enviadas no regresan. **Consecuencia real:** si #051 Sariel entra en juego mientras un Aliado oponente porta un Arma, esa Arma queda sin portador válido y va al Cementerio de su dueño.
- **Interpretaciones alternativas:** (i) Leer «no puede portar Armas» como prohibición solo de **nuevas** anexiones, sin desalojar las existentes. (ii) Excepcionar a la propia B para evitar la autoexpulsión. Ninguna tiene texto; la segunda es claramente arbitraria.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B.5 (la pérdida de portador válido ya lleva al Cementerio), con efecto directo sobre una carta real (#051). **Recomiendo detenerse** y validar el comportamiento de #051 antes de implementar (ver 5.2).
- **¿Necesita consulta a juez?** **Sí**, porque afecta a una carta real y la lectura alternativa es defendible.

---

### B. Habilidades propias, externas, puntuales y continuas

---

#### MD-PA-B01 — Misma keyword impresa y otorgada [M]

- **¿Es posible con cartas reales?** Sí, con matiz. La combinación «keyword impresa + fuente externa que concede la misma keyword + dos silencios» es representable. Como **Arma** que conceda Indestructible no hay ninguna utilizable: #171 Alas de Angel solo lo concede «si es un Ángel» y el catálogo no tiene raza Ángel. Sirven #145 Llave del Abismo (Oro: «Tus Aliados ganan 1 de Fuerza e Indestructible»), #033 Enoc (Aliado: «Tus Aliados Héroe son Indestructibles») o #042 Séptimo Sello.
- **Cartas y textos exactos:** #145 Llave del Abismo (Oro); #033 Enoc (Aliado); #138 Intervención Divina (Talismán: «Una carta pierde su habilidad por el turno»); #181 Sibila Saint Germain (Aliado: «Las cartas en juego de ese tipo pierden su habilidad hasta tu próximo turno»). Aliado con Indestructible impreso: #087 Abel, #077 Moloch, #123 Ángel Raziel, #248 Paladín David, #299 Ángel Miguel.
- **Norma o aclaración aplicable:** R2 (la pérdida borra la caja **de esa carta**); DAR 7.2 (las continuas de otra fuente no dependen de la caja del portador); DAR 7.4.
- **Cronología del evento:** 1) El Aliado tiene Indestructible impreso y además lo recibe de una fuente externa. 2) Se silencia solo al Aliado: pierde lo impreso; la fuente externa sigue. 3) Se silencia también la fuente externa: desaparece la concesión. 4) Al cesar los silencios, cada fuente vuelve a aplicarse.
- **Respuesta propuesta:** Tras el primer silencio, **conserva Indestructible por la fuente externa**. Lo pierde por completo cuando **ambas** fuentes dejan de ser válidas. Las dos fuentes **no se funden en una sola habilidad**: se acumulan y la keyword existe mientras al menos una fuente válida la conceda. El estado se recalcula, no se «guarda» una copia de la keyword.
- **Interpretaciones alternativas:** Tratar la keyword como una sola instancia y que el silencio del portador apague también la concesión externa. Choca con R2 y con C04 (que el motor ya resuelve bien).
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-B02 — Habilidad ganada permanentemente antes del silencio [M]

- **¿Es posible con cartas reales?** Sí. #024/#060 Estirpe Maldita permite, desde el Cementerio, «que un Aliado de coste 2 o menos gane Furia» sin duración (indefinida, DAR 7.5). Después se puede silenciar al Aliado con #138 o #181, y mantener una concesión continua de otra fuente (#145, #033).
- **Cartas y textos exactos:** #024/#060 Estirpe Maldita (Talismán); #138 Intervención Divina; #145 Llave del Abismo; #033 Enoc.
- **Norma o aclaración aplicable:** DAR 7.5 (efecto sin duración = indefinido); R2; C2-E (terminar la duración no es «perder»); C2-P2 (la concesión continua se reanuda al cesar la prohibición).
- **Cronología del evento:** 1) Se concede Furia «por el resto del juego»; queda un estado continuo indefinido. 2) Otra fuente concede Indestructible de forma continua. 3) El Aliado pierde habilidades. 4) Durante el silencio, la Furia concedida queda **suprimida** y la Indestructible de la fuente no silenciada **sigue**. 5) Al cesar el silencio, la Furia vuelve si su duración indefinida sigue vigente.
- **Respuesta propuesta:** La concesión puntual **no se pierde definitivamente**: es un efecto ya resuelto con duración indefinida. Queda **suprimida** mientras el Aliado no tiene habilidades y **se reanuda** al terminar el silencio, porque su duración no ha terminado. La concesión continua de la otra fuente **no se toca**. Si la concesión hubiera tenido una duración que vence durante el silencio, **no vuelve** (C2-E).
- **Interpretaciones alternativas:** Leer la pérdida como borrado definitivo de toda habilidad, incluida la concedida. Es la lectura más agresiva del dictamen del especialista, pero vacía de sentido a las concesiones indefinidas y choca con C2-P2.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C2-D1/C2-P2 (concesión ya aplicada, no bloqueada en el instante de aplicación).
- **¿Necesita consulta a juez?** Sí: C2-D1 sigue abierto para concesiones de una sola resolución y el límite con «permanente» no está fijado por escrito.

---

#### MD-PA-B03 — Concesión puntual y concesión continua de la misma habilidad [M]

- **¿Es posible con cartas reales?** Sí. #060 Estirpe Maldita concede Furia indefinida; #108 Lanza del Juramento, #256/#294 Cañón Helios, #264 Lanza de Exorcista o #287 Espada Divina conceden Furia continuamente al portador. Un silencio posterior (#138) plantea el caso.
- **Cartas y textos exactos:** #060; #108 («El portador gana Furia y 4 de Fuerza»); #256/#294 («El portador gana 2 de Fuerza y Furia»); #138.
- **Norma o aclaración aplicable:** R2; DAR 7.2; C2-P2; C2-E.
- **Cronología del evento:** 1) Furia por concesión puntual indefinida. 2) Furia por aura continua del Arma. 3) El Aliado pierde habilidades. 4) El Arma no está silenciada: su aura sigue. 5) Al cesar el silencio, la concesión puntual también sigue si su duración no venció.
- **Respuesta propuesta:** **No hay que elegir una fuente.** Las concesiones se acumulan y la keyword existe si al menos una fuente válida la concede. Durante el silencio del portador, **Furia sigue por el Arma no silenciada**. La concesión puntual queda suprimida y **vuelve** al cesar el silencio si sigue vigente. Si el Arma sale o se silencia, la Furia solo permanece por la concesión puntual; si esta también cesa, se pierde.
- **Interpretaciones alternativas:** Exigir «una única fuente» y declarar que la concesión puntual y la continua se anulan entre sí. No hay base: el DAR no ordena deduplicar keywords.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B03 (procedencia de keywords). No contradice C2-P2.
- **¿Necesita consulta a juez?** No para el resultado; sí si se quiere registrar la procedencia con fines de interfaz.

---

#### MD-PA-B04 — Arma que silencia al portador y después es silenciada [D]

- **¿Es posible con cartas reales?** Sí. **#063 Trompeta del Apocalipsis** (Arma: «El portador pierde su Fuerza y su habilidad») + **#138 Intervención Divina**, **#181 Sibila**, **#191 Malleus Maleficarum**, **#263 Serafurgia** o **#300 Lucifer** silenciando el Arma.
- **Cartas y textos exactos:** #063 (texto arriba; la pérdida es continua mientras el Arma esté anexada, según AMB-144); #138; #191 («Si está en tu Reserva, las cartas nombradas con este Oro pierden su habilidad»); #181.
- **Norma o aclaración aplicable:** R2 (la pérdida de A borra la caja de A, no la del portador); R4; DAR 7.5 (no retroactividad); C3-39A (la continua cesa al salir, no al ser silenciada, pero el efecto es análogo).
- **Cronología del evento:** 1) A está anexada y su continua silencia al portador. 2) Un efecto silencia A, que sigue anexada. 3) Cesa la continua de A. 4) Recalculo: el portador deja de estar silenciado. 5) Se reevalúan capacidad, keywords y activadas.
- **Respuesta propuesta:** El Aliado **recupera inmediatamente** sus habilidades, sus disparadas y sus capacidades de portar. **No se revierte nada ya ejecutado** por A ni por el Aliado antes del silencio (R7): los efectos resueltos quedan. A sigue anexada y, si recupera su texto más tarde, vuelve a silenciar desde ese momento.
- **Interpretaciones alternativas:** Sostener que el silencio del portador «se fijó» al entrar A y dura aunque A se silencie. No tiene base: la pérdida es una continua que depende del texto de A.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-B05 — Dos silencios independientes con vencimientos distintos [D]

- **¿Es posible con cartas reales?** Sí. #063 da un silencio continuo mientras esté anexada; #138 da un silencio temporal «por el turno». Ambos pueden coincidir sobre el mismo Aliado.
- **Cartas y textos exactos:** #063; #138.
- **Norma o aclaración aplicable:** R2; DAR 7.5 (duraciones independientes); DAR 7.4; R1 (chequeo de capacidad).
- **Cronología del evento:** 1) Silencio temporal y silencio continuo activos. 2) Vence el temporal: el continuo sigue. 3) El Aliado permanece silenciado hasta que cese el continuo. 4) Al cesar el último, se recuperan habilidades y capacidad. 5) Se revisa la capacidad en ese momento.
- **Respuesta propuesta:** Recupera habilidades **solo cuando cesan todas** las fuentes de pérdida. Mientras al menos una siga, la capacidad sigue en 1 y **no sale ninguna Arma por capacidad**. Las concesiones del Arma **no se conservan «congeladas»**: si el Arma no está silenciada, siguen aplicándose; si el silencio alcanza al Arma, cesan. Si la otra fuente termina justo en un punto de comprobación de capacidad, el chequeo se hace con el estado resultante; si la capacidad vuelve, no hay salida; si no vuelve, sale la anterior y queda la última portada.
- **Interpretaciones alternativas:** Acumular «capas» de silencio que se consumen una a una. El DAR no describe capas: describe efectos con duración propia; mientras uno esté vigente, el estado es «sin habilidades».
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B05 (falta el momento de comprobación de capacidad).
- **¿Necesita consulta a juez?** No para el resultado; sí para fijar la ventana exacta de comprobación.

---

#### MD-PA-B06 — «No utilizar» frente a «perder» habilidades [M]

- **¿Es posible con cartas reales?** Sí. **#108 Lanza del Juramento** («una carta no puede utilizar sus habilidades, el próximo turno») y **#018/#036 Guerra Celestial** («Tu oponente no puede utilizar las habilidades de esa carta este turno...») frente a **#063 Trompeta del Apocalipsis** («El portador pierde su Fuerza y su habilidad»).
- **Cartas y textos exactos:** #108; #018/#036; #063.
- **Norma o aclaración aplicable:** DAR 7.2 (las continuas no se «utilizan»; empiezan a funcionar al entrar); DAR 7.3 (la activación es el uso); AMB-155 (default del proyecto: «utilizar» = activación, conserva caja y disparadas); R2.
- **Cronología del evento:** Versión (i): 1) Se impide **utilizar** habilidades. 2) La capacidad de portar dos es una continua: no se ve afectada. 3) No sale ninguna Arma. Versión (ii): 1) Se hace **perder** habilidades. 2) La caja se borra, incluida la capacidad. 3) Capacidad 1. 4) Sale la anterior; queda la última portada.
- **Respuesta propuesta:** **No modifican por igual la capacidad.** «No puede utilizar» restringe la **activación** y, como máximo, las habilidades que exijan un uso; **no apaga la continua** de capacidad ni las disparadas, y **no obliga a que salga ningún Arma**. «Pierde habilidades» borra la caja y **sí** reduce la capacidad; en esa versión **sale un Arma** (la anterior). La distinción es la del DAR 7.1/7.2, no una equivalencia terminológica.
- **Interpretaciones alternativas:** Leer «no puede utilizar» como un silencio funcional total. Es la tentación más común y la que el propio proyecto ya rechazó en AMB-155.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno; coincide con AMB-155 y con C2-60.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-B07 — Aliado que entra sin habilidades y recibe un Arma [MD]

- **¿Es posible con cartas reales?** Sí. **#193 Expulsar del Edén** hace que el próximo Aliado o Tótem del oponente «entre en juego sin habilidad hasta el comienzo de su próximo turno». Después se le puede anexar un Arma real (#108, #256, #187, etc.).
- **Cartas y textos exactos:** #193 (texto arriba); #256/#294 Cañón Helios («El portador gana 2 de Fuerza y Furia»); #108.
- **Norma o aclaración aplicable:** DAR 7.1 (la pérdida se refiere a la caja **de esa carta**); DAR 7.2; C2-59 (no equivale a «no puede ganar»); criterio del usuario 2026-11-07 (la entrada sin habilidad es un cambio de características, no una pérdida).
- **Cronología del evento:** 1) El Aliado entra «sin habilidad»; su caja propia queda vacía por el tiempo indicado. 2) Más tarde se le anexa el Arma A. 3) A entra y sus continuas se aplican (R4). 4) El Aliado recibe la keyword que conceda A (Indestructible en el supuesto; Furia si se usa #256) y +2 Fuerza. 5) Al comenzar su próximo turno, cesa la condición de entrada y vuelve su caja impresa.
- **Respuesta propuesta:** La condición de entrada **vacía la caja propia**, pero **no impide concesiones posteriores**: no es «no puede ganar habilidades». Por tanto, A **sí** concede su keyword y **sí** suma +2 Fuerza. Se distingue del silencio continuo en que este puede alcanzar también al Arma; aquí el Arma no está afectada. Si A ya estaba anexada por un efecto de entrada simultáneo, sus continuas se aplican desde que el Aliado entra (R4). Al cesar la condición, vuelve la caja impresa y se suman ambas fuentes.
- **Interpretaciones alternativas:** Leer «entra sin habilidad» como una ausencia total de habilidades, incluidas las externas. El texto dice «sin habilidad», no «no puede ganar habilidades»; además, C2-59 exige no confundirlos.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre C2-D4 (combinaciones de entrada sin habilidad). No contradice C2-59.
- **¿Necesita consulta a juez?** Sí: C2-D4 está expresamente abierto.

---

#### MD-PA-B08 — Una resolución silencia al portador y al Arma [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético para la formulación exacta. Hay un análogo real de silencio masivo: **#269 Jinete de la Muerte** («las cartas que no sean Jinete ni Oro pierden su habilidad y son Destruidas»), pero no separa «simultáneo» de «y luego».
- **Cartas y textos exactos:** Ninguna carta real con la formulación exacta. `FIC-MDPA-B08-S` — Talismán: «El Aliado y su Arma pierden sus habilidades». `FIC-MDPA-B08-L` — Talismán: «El Aliado pierde sus habilidades, y luego su Arma pierde sus habilidades». Análogo real: #269.
- **Norma o aclaración aplicable:** R9 («luego»); DAR 7.1 (resolver en medida de lo posible); DAR 7.4; C4-D1 (abierto: qué redacciones son atómicas); C4-35.
- **Cronología del evento:** Versión simultánea: 1) Una sola instrucción alcanza a ambos. 2) Se evalúa con el estado previo. 3) Ambos pierden a la vez. 4) Después se aplican los chequeos de estado (capacidad), sin disparadas intermedias. Versión «y luego»: 1) Pierde el Aliado. 2) Se aplica el chequeo de estado: cae la capacidad y puede salir un Arma. 3) Solo después se intenta silenciar al Arma, que puede haber salido.
- **Respuesta propuesta:** Si el texto es **una sola instrucción simultánea**, ambas pérdidas se aplican en el mismo instante y **no hay disparadas ni cambios de capacidad intermedios**; la capacidad se revisa después. Si dice **«y luego»**, el primer paso se resuelve antes del segundo y **puede provocar la salida del Arma** antes de que el segundo paso la alcance. La conjunción «y» simple **no** se convierte automáticamente en simultaneidad: C4-D1 sigue abierto.
- **Interpretaciones alternativas:** Tratar todo «y» como atómico (C4-35) o todo como secuencial. Ninguna es correcta en bloque: depende de la redacción, y el DAR no clasifica todas.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre C4-D1; no contradice C4-35/C4-36, que exigen un evento atómico inequívoco.
- **¿Necesita consulta a juez?** Sí: la atomicidad de la redacción es un vacío reconocido.

---

### C. Protección frente a pérdida de habilidades

---

#### MD-PA-C01 — Arma protectora que también silencia [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético. Ninguna carta del catálogo dice a la vez «no puede perder habilidades» y «pierde todas sus habilidades».
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-C01` — Arma: «El portador no puede perder sus habilidades. El portador pierde todas sus habilidades».
- **Norma o aclaración aplicable:** DAR 7.4 (prevalece el efecto en negativo; la restricción sobre una acción vence a la acción); C2-60; COMPENDIO 4.5 (la inmunidad prevalece sobre la pérdida, con Abu Simbel y Ascenso de Enoc como ejemplos).
- **Cronología del evento:** 1) El Arma entra y ambas continuas empiezan a aplicarse a la vez (R4). 2) Se evalúa la superposición: protección contra pérdida (restricción) y orden de pérdida. 3) La restricción es el efecto en negativo sobre la operación «perder». 4) Prevalece. 5) El portador no pierde habilidades.
- **Respuesta propuesta:** **La protección impide la pérdida.** Las dos cláusulas no se aplican «en orden» ni se anulan: la de pérdida es una operación y la de protección es una restricción sobre esa operación; DAR 7.4 hace prevalecer la segunda. No hace falta un criterio nuevo de precedencia para textos contradictorios de una misma fuente: basta aplicar 7.4. La cláusula de pérdida queda sin efecto mientras la protección esté vigente.
- **Interpretaciones alternativas:** (i) Aplicar la última cláusula del texto. (ii) Sostener que una fuente no puede protegerse a sí misma de su propio efecto. Ninguna tiene apoyo; la segunda confunde «fuente del efecto» con «objeto protegido».
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C2-60 (autoprotección y fuente única). No lo contradice.
- **¿Necesita consulta a juez?** Sí: el texto es autocontradictorio y conviene que un juez confirme que la cláusula de pérdida queda vacía.

---

#### MD-PA-C02 — Dos Armas: una protege y la otra silencia [MD]

- **¿Es posible con cartas reales?** Como **mecanismo**, sí: #224 Abu Simbel (Oro: «Tus Aliados ganan 1 de Fuerza y no pueden perder su habilidad») protege al portador de #063 Trompeta del Apocalipsis (Arma que silencia). Como **dos Armas** anexadas al mismo portador, solo supuesto sintético (no hay capacidad 2 ni Arma protectora del portador en el catálogo).
- **Cartas y textos exactos:** #224; #063; #262 Terminal P-12 («las cartas que controles no pueden perder su habilidad por habilidades y efectos oponentes»); #181 Sibila.
- **Norma o aclaración aplicable:** DAR 7.4 (negativo); C2-60; C1-55; R10.
- **Cronología del evento:** 1) A y B están vigentes. 2) B intenta la pérdida. 3) Se comprueba la protección de A, que es una restricción negativa. 4) Prevalece. 5) No hay pérdida.
- **Respuesta propuesta:** **Prevalece la protección**, con independencia de la antigüedad, del orden de entrada y de quién controle cada fuente. La razón no es un «timestamp», sino que hay un efecto en negativo (7.4). **Si A fuera una prevención puntual** (por ejemplo, un Talismán «en respuesta» que previene el efecto), el resultado **sí cambia**: una prevención de un solo uso necesita una ventana de respuesta y no puede frenar una continua que no abre ventana; en ese caso el silencio continuo pasa. La protección continua, en cambio, opera sin ventana.
- **Interpretaciones alternativas:** Aplicar la antigüedad porque «no hay negativo». Es un error de lectura: la protección contra pérdida **es** la restricción negativa del ejemplo de 7.4.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno; coincide con C2-60 y C1-55.
- **¿Necesita consulta a juez?** No para la protección continua; sí para la variante de prevención puntual si se implementa como carta real.

---

#### MD-PA-C03 — Silenciar primero el Arma protectora [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético para «un mismo efecto que silencia A y después al Aliado». Con dos efectos separados sí es representable (#138 sobre A y #138/#181 sobre el Aliado).
- **Cartas y textos exactos:** Ninguna carta real con la secuencia exacta. `FIC-MDPA-C03` — Talismán: «El Arma pierde su habilidad, y luego el Aliado que la porta pierde sus habilidades». Análogo real: #224 + #063 + #138.
- **Norma o aclaración aplicable:** R9 («luego»); DAR 7.4; DAR 7.1 (resolver en medida de lo posible); C4-D1 (atomicidad).
- **Cronología del evento:** Orden A→Aliado: 1) A pierde su habilidad; cesa la protección. 2) Se resuelve la pérdida del Aliado: ya no hay protección. 3) El Aliado pierde. Orden Aliado→A: 1) El Aliado pierde, pero A lo protege. 2) La pérdida se previene. 3) Luego A pierde su habilidad; la pérdida ya evitada no se revive. Simultáneo (una sola instrucción): se evalúa con el estado previo; A protegía, así que el Aliado no pierde.
- **Respuesta propuesta:** **El orden importa.** Silenciar A primero **desactiva la protección** y el Aliado pierde después. Silenciar al Aliado primero **no logra nada** mientras A proteja; silenciar A después no cambia retroactivamente el resultado. Con una instrucción **realmente simultánea**, se usa el estado previo y la protección ampara al Aliado.
- **Interpretaciones alternativas:** Evaluar siempre con el estado previo al efecto completo, aunque el texto sea secuencial. Eso vaciaría el conector «luego» (R9).
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C4-D1 y sobre la lectura de C03 en la auditoría. No contradice C4-35, que exige atomicidad inequívoca.
- **¿Necesita consulta a juez?** Sí, solo por la calificación de la redacción como atómica o secuencial.

---

#### MD-PA-C04 — Silencio del Aliado seguido de destrucción [M]

- **¿Es posible con cartas reales?** Sí, si A es una fuente externa distinta del Arma: #145 Llave del Abismo (Oro), #033 Enoc (Aliado) o #042 Séptimo Sello (Talismán) conceden Indestructible; #242 Hijo Mortal puede elegir «una carta en juego pierde su habilidad hasta tu próximo turno» y «Destruye una carta de coste 2 o menos». Como **Arma** que conceda Indestructible, solo #171 Alas de Angel, condicionada a la raza Ángel, que no existe en el catálogo: en la práctica, supuesto sintético.
- **Cartas y textos exactos:** #242 Hijo Mortal; #145; #033; #042. Para la variante con Arma: #171 («El Portador gana Imbloqueable y, si es un Ángel, gana Indestructible e Indesterrable»).
- **Norma o aclaración aplicable:** R2 (la pérdida alcanza solo la caja del Aliado); DAR 7.2 (la continua de A sigue); C3-39A (la continua cesa al salir A, no al silenciar al portador); DAR 7.1.
- **Cronología del evento:** 1) A concede Indestructible. 2) El Talismán hace perder al Aliado sus habilidades propias. 3) A no está silenciada: su continua sigue. 4) El Talismán intenta destruir. 5) Indestructible se consulta y previene la destrucción.
- **Respuesta propuesta:** **Se mantiene el Indestructible otorgado por A** y la destrucción se previene. Si la primera instrucción **también** silenciara A, A dejaría de conceder y el Aliado podría ser destruido. La parte del texto que decide el resultado es **el alcance del silencio**: solo el Aliado o también la fuente. No es la palabra «destruir» la que cambia, sino qué concesiones siguen vigentes al evaluarla.
- **Interpretaciones alternativas:** Sostener que «perder habilidades» borra también las keywords concedidas. Aun así, la continua de A volvería a aplicarse en el mismo chequeo (C2-P2), por lo que el resultado práctico sería el mismo mientras A no esté silenciada.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-C05 — Protección impresa frente a protección externa [M]

- **¿Es posible con cartas reales?** Parcialmente. La protección impresa existe en un **Arma**: #187 Hacha Danesa — «No puede perder su habilidad y tus Aliados no pueden cambiar de controlador» (protege al Arma, no al portador). La protección de un Aliado por una fuente externa existe en #224, #262 y #103 Ascenso de Enoc. **Un Arma que proteja al portador de perder habilidades no existe**: solo supuesto sintético para ese tramo.
- **Cartas y textos exactos:** #187; #224; #262; #103 («Si está en tu Cementerio, no puede ser Desterrado y tus Aliados en juego no pueden perder la habilidad»). Para el tramo sintético, `FIC-MDPA-C05` — Arma: «El portador no puede perder sus habilidades».
- **Norma o aclaración aplicable:** DAR 7.4 (negativo); R2; C2-60; C2-E; criterio del usuario 2026-11-07 (la conversión sin habilidad no se bloquea con protección).
- **Cronología del evento:** (i) Protección impresa: 1) El Aliado tiene la cláusula en su caja. 2) El rival intenta silenciarlo. 3) La restricción de su propia caja prevalece. 4) No pierde. (ii) Protección externa: 1) A concede la protección. 2) El rival silencia al Aliado. 3) A lo protege mientras A sea válida. 4) Si A se silencia o sale, cesa.
- **Respuesta propuesta:** **El resultado es el mismo** (el portador no pierde habilidades), pero **no son estructuralmente iguales**. La protección impresa **puede impedir que ella misma desaparezca**, porque es una restricción negativa sobre la operación de pérdida que recae sobre esa carta; si no pudiera, la cláusula sería inútil y 7.4 quedaría vacío. La protección externa **depende de que la fuente siga siendo válida**: si el Arma se silencia, cesa. Hay que distinguir **fuente protegida** y **objeto protegido**: #187 se protege a sí misma; #224 protege a los Aliados, no al Oro. Ninguna de las dos bloquea una **conversión** «sin habilidad» (C2-60).
- **Interpretaciones alternativas:** Negar la autoprotección y sostener que la pérdida siempre gana cuando alcanza a la propia cláusula. Es posible, pero deja sin efecto práctico la cláusula y no explica por qué el DAR la considera una restricción.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C2-60 y sobre C05(ii) de la auditoría (que hoy no es representable).
- **¿Necesita consulta a juez?** Sí, solo para dejar por escrito la autoprotección impresa.

---

#### MD-PA-C06 — «No puede ganar» y «no puede perder» a la vez [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético para «no puede ganar habilidades»: ninguna carta de *Vigilantes* usa esa cláusula. La protección contra pérdida sí es real (#224, #262, #103).
- **Cartas y textos exactos:** Ninguna carta real con «no puede ganar habilidades». `FIC-MDPA-C06-A` — Arma: «El portador no puede perder habilidades». `FIC-MDPA-C06-B` — Talismán: «El Aliado no puede ganar habilidades». `FIC-MDPA-C06-C` — efecto que intenta quitarle las propias. `FIC-MDPA-C06-D` — efecto que concede una keyword.
- **Norma o aclaración aplicable:** C2-59; C2-60; C2-P1; C2-P2; DAR 7.4.
- **Cronología del evento:** 1) A protege contra la pérdida. 2) B impide ganar. 3) C intenta quitar las impresas: A lo impide. 4) D intenta conceder una keyword: B lo impide. 5) Un +Fuerza de otra fuente se aplica.
- **Respuesta propuesta:** Se conserva **lo impreso y protegido**; **no se añade** la keyword nueva; el **+Fuerza sí se aplica**, porque no es una habilidad sino la modificación de una característica (Glosario «Fuerza»). **Conceder** una habilidad y **mantener** una que ya existía son operaciones distintas: B solo alcanza a la primera. Una capacidad de portar Armas **ya concedida** no se borra por B; una **nueva** concesión de capacidad sí se bloquea. Ninguna de las dos restricciones anula a la otra.
- **Interpretaciones alternativas:** Tratar el +Fuerza como una «habilidad» y bloquearlo. C2-59 dice expresamente que «no puede ganar» no toca la Fuerza; además el Glosario la define como suma de base y modificadores.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C2-59/C2-60 (Fuerza y capacidad ya concedida). No hay contradicción.
- **¿Necesita consulta a juez?** Sí, porque la cláusula «no puede ganar» no tiene carta real y su alcance fino (capacidad ya concedida) no está fijado.

---

#### MD-PA-C07 — Protección frente a efectos oponentes [D]

- **¿Es posible con cartas reales?** Parcialmente. La protección contra «efectos oponentes» existe en #256/#294 Cañón Helios, #023/#059 Fuego Purificador, #280 Transformación, #245 Custodios, #262 Terminal P-12 y #026/#066 Trono del Dragón. Que la conceda un **Arma al portador** no existe: ese tramo es supuesto sintético.
- **Cartas y textos exactos:** #256/#294 («Puedes Desterrarlo para Anular un Talismán o prevenir que un Aliado sea afectado por un efecto oponente»); #023/#059; #280; #245; #262. Para el tramo sintético, `FIC-MDPA-C07` — Arma: «El portador no puede ser afectado por efectos oponentes».
- **Norma o aclaración aplicable:** Glosario «Afectar» (`08_glosario.md:10-28`); DAR 7.4; C1-55; C1-56; C1-06L.
- **Cronología del evento:** 1) A concede la protección al portador. 2) El rival juega un efecto que hace perder habilidades, sin mencionar A. 3) Se determina si la fuente es «oponente» respecto del portador. 4) Si lo es, la restricción prevalece y el efecto se previene. 5) Si antes silencian A, la protección cesa y el efecto pasa.
- **Respuesta propuesta:** **La protección externa evita el silencio** si el efecto proviene de un oponente del **controlador del portador** (no del dueño del Arma). «Oponente» se mide desde la carta protegida; para efectos originados por un Arma, desde el controlador efectivo de esa Arma (C1-56). Si el efecto rival **silencia A primero**, la protección continua cesa y el silencio posterior sí afecta al portador. Si A pertenece al rival pero el portador es tuyo, A sigue siendo una fuente «oponente» para el portador y su protección no lo ampara de los efectos de su propio controlador; ese caso es E03.
- **Interpretaciones alternativas:** Medir «oponente» desde el dueño del Arma. C1-56 lo rechaza: los pronombres y referencias del Arma se leen desde su controlador efectivo, y el dueño no controla.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C1-55 (el punto de referencia de «oponente»).
- **¿Necesita consulta a juez?** Sí, porque hay cartas reales (#256, #026) y la diferencia dueño/controlador es sensible.

---

#### MD-PA-C08 — Arma protegida, portador inválido [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético en la combinación (requiere capacidad 2). El principio sí es real y está cubierto por B.5: un Arma con protección propia que pierde portador válido va al Cementerio del dueño sin ser destruida.
- **Cartas y textos exactos:** Ninguna carta real con la combinación. Análogos: #187 Hacha Danesa («No puede perder su habilidad»); #235 Lanza Argenta («Cuando sea puesta en tu Cementerio...»); #141 Armadura Celestial («Cuando esta Arma salga del juego...»). `FIC-MDPA-C08` — Aliado: «Este Aliado puede portar dos Armas»; Arma: «No puede perder su habilidad. Indestructible».
- **Norma o aclaración aplicable:** R1 (Glosario «Portar»: «esa Arma es enviada al Cementerio»); Glosario «Destruir» (`08_glosario.md:214-217`); C4-58A (solo «no puede salir del juego» bloquea la salida); B.5.
- **Cronología del evento:** 1) El portador pierde capacidad. 2) R1 determina que A ya no puede seguir anexada. 3) A va al Cementerio de su dueño. 4) Se generan las disparadas de **salida**; no las de **destrucción**.
- **Respuesta propuesta:** **Indestructible no evita la salida** por portador inválido: la regla no destruye, **envía** al Cementerio. La inmunidad a silencio tampoco cambia nada: no hay silencio, hay falta de portador válido. Solo una cláusula expresa **«no puede salir del juego»** podría impedirla (C4-58A), y en ese supuesto el Arma quedaría anexada en un estado excepcional que exigiría una regla adicional. En el caso planteado, **A sale al Cementerio de su dueño, sin evento de destrucción**.
- **Interpretaciones alternativas:** Tratar la salida como destrucción y aplicar Indestructible. Choca con el Glosario y con B.5, que distinguen expresamente «enviada al Cementerio» de «destruida».
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno; confirma B.5 y C4-58A.
- **¿Necesita consulta a juez?** No.

---

### D. Momentos, declaraciones y resolución de eventos

---

#### MD-PA-D01 — Disparada «cuando portes un Arma» y silencio entrante [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético: no hay carta con el disparador «cuando portes un Arma». Los análogos reales son #071 Camael («Hasta dos veces por turno, cuando juegues un Arma...») y #070 Danel («Si controlas o jugaste Armas en tu anterior turno...»), que no son equivalentes.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-D01-A` — Aliado: «Cuando portes un Arma, roba dos cartas». `FIC-MDPA-D01-B` — Arma: «Cuando esta Arma entre en juego, el portador pierde todas sus habilidades».
- **Norma o aclaración aplicable:** R4 (continua antes que disparadas de entrada); DAR 7.1; DAR 7.2; C3-50 (la disparada ya declarada sobrevive al silencio posterior).
- **Cronología del evento:** 1) B entra y se anexa. 2) Por R4, la continua de B (silencio del portador) se aplica **antes** de que se disparen las habilidades de entrada. 3) Ocurre el evento «portar». 4) El portador ya no tiene la habilidad «cuando portes». 5) No se genera la disparada.
- **Respuesta propuesta:** **No llega a dispararse el robo.** La condición se verifica con el portador ya silenciado, porque la continua de B se incorpora antes que las disparadas de entrada. Si la disparada perteneciera a **B** («cuando esta Arma sea portada»), sí se dispararía: B no está silenciada. La distinción es **quién posee la habilidad**, no el momento del evento. Una disparada **ya declarada** antes del silencio sí se resolvería (C3-50).
- **Interpretaciones alternativas:** Considerar que el evento «portar» ocurre antes de que B aplique su continua. Choca con 7.2, que ordena las continuas antes de las disparadas de entrada.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre el evento de portación (que el motor no tiene).
- **¿Necesita consulta a juez?** Sí: el evento «portar» no tiene definición temporal propia en el DAR y la respuesta depende de R4.

---

#### MD-PA-D02 — El rival silencia durante el anuncio de la segunda Arma [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético (requiere capacidad 2).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-D02` — Aliado: «Este Aliado puede portar hasta dos Armas»; Arma A; Arma B; `FIC-MDPA-D02-S` — Talismán rival: «El Aliado objetivo pierde sus habilidades».
- **Norma o aclaración aplicable:** DAR 6.A y Glosario «Condición» (condiciones fijadas en A, persisten a E); R1 («un Arma que está **o fuera a entrar en juego** queda sin portador válido → Cementerio»); DAR 6.E (si no fue anulada, intenta resolverse); DAR 7.1.
- **Cronología del evento:** 1) Se anuncia B; en A había capacidad 2 y objetivo válido: la jugada es legal. 2) Se paga. 3) En la ventana de respuesta (Paso D), el rival silencia al portador. 4) Capacidad 1. 5) En E, B intenta entrar y anexarse; ya no hay portador válido. 6) B va al Cementerio de su dueño.
- **Respuesta propuesta:** **B se pudo jugar legalmente** y la jugada no se vuelve ilegal retroactivamente: las condiciones se fijaron en A y persisten a E. Al resolver, **B va al Cementerio de su dueño** por falta de portador válido, **sin ser destruida**, y **el coste pagado no se devuelve**. No hay anulación ni cancelación: el efecto se resolvió y encontró un estado inválido.
- **Interpretaciones alternativas:** Declarar la jugada ilegal sobrevenida y devolver el coste. No hay base: el DAR no prevé «devolución por ilegalidad sobrevenida»; los costes pagados no se recuperan.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno; coincide con B.5 y con la lectura de la auditoría.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-D03 — Habilidad activada de Arma y silencio posterior [D]

- **¿Es posible con cartas reales?** Sí. #142 Cadenas del Abismo, #187 Hacha Danesa o #235 Lanza Argenta tienen activadas; #138 o #181 pueden silenciar el Arma o al portador en la ventana.
- **Cartas y textos exactos:** #142 («En tu Vigilia, una vez por turno, puedes buscar un Arma en tu Castillo y ponerla en tu mano»); #187; #235 («Puedes Destruir esta Arma para cancelar una habilidad o Robar tres cartas»); #138.
- **Norma o aclaración aplicable:** DAR 7.3 («las habilidades se consideran siendo utilizadas desde el paso A hasta el E»); C3-50 (silencio posterior a la declaración válida); DAR 7.1 (resolver en medida de lo posible); C3-39B (referencia al último portador).
- **Cronología del evento:** 1) Se declara y paga la activada de A (Pasos A–B). 2) Se abre la ventana de respuesta. 3) Se silencia A. 4) En E, la habilidad intenta resolverse. 5) Si A sigue anexada, resuelve; si dejó de estarlo, resuelve en medida de lo posible.
- **Respuesta propuesta:** **La habilidad anunciada sigue resolviéndose**, aunque A se silencie después: ya estaba siendo utilizada desde A (R5/C3-50). **Importa** que el portador conserve su condición solo si la propia habilidad exige una referencia al portador o a su anexión; si al perder capacidad A ya no está anexada al resolver, la parte que dependa de esa relación **se resuelve sin efecto** y el resto se aplica en medida de lo posible (7.1). Si además se silencia solo al portador, la activada de A no se ve afectada: es una habilidad de A.
- **Interpretaciones alternativas:** Cancelar la activada por el silencio posterior. Contradice C3-50 y 7.3.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre D03 (la fuente no anexada en E). No contradice C3-50.
- **¿Necesita consulta a juez?** No para el silencio; sí para el alcance exacto de «resolver en medida de lo posible» cuando la referencia al portador ya no existe.

---

#### MD-PA-D04 — Pérdida de capacidad durante combate [MD]

- **¿Es posible con cartas reales?** Parcialmente. El recálculo de Fuerza y keywords en combate es real (#108, #256, #171). La reducción de capacidad con dos Armas es supuesto sintético.
- **Cartas y textos exactos:** #108; #256/#294; #171; #138. Para la capacidad: ninguna carta real. `FIC-MDPA-D04` — Aliado: «Este Aliado puede portar hasta dos Armas»; dos Armas con Fuerza e Indestructible.
- **Norma o aclaración aplicable:** Glosario «Fuerza» (`08_glosario.md:257-272`); DAR 5.C4.1 (asignación de daño en un solo paso); R1 (chequeo de estado); DAR 7.4; C4-35.
- **Cronología del evento:** 1) Se declara el ataque con A y B; sus continuas dan Fuerza e Indestructible. 2) En la Guerra de Talismanes se silencia al portador. 3) Cae la capacidad; R1 determina qué Arma sale. 4) Se recalculan Fuerza y keywords con lo que queda. 5) En la Asignación de Daño se usa la Fuerza vigente.
- **Respuesta propuesta:** La salida se determina **en el momento en que cae la capacidad**, como chequeo de estado, **sin ventana de prioridad ni elección**. Fuerza y protección **se recalculan antes del daño**: si el Arma que salió aportaba Fuerza o Indestructible, deja de aportarla. El portador **sí puede ser destruido** por el nuevo estado; si muere, sus Armas restantes salen con él a la misma zona de destino, en la zona de sus dueños (DAR 3.2), y eso puede provocar una nueva salida en cadena, pero no un bucle.
- **Interpretaciones alternativas:** Fijar la Fuerza y las keywords al declarar el ataque. El DAR no fija derechos de combate: la Fuerza es la efectiva en cada punto y la asignación de daño se hace con la vigente.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre D04 (la salida por capacidad no abre ventana). No contradice C4-35.
- **¿Necesita consulta a juez?** No para el recálculo; sí para la cadena portador destruido → Armas salen.

---

#### MD-PA-D05 — «Destruir Arma y luego Aliado» [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético para la redacción exacta. El análogo real de destrucción simultánea es #033 Enoc («Destruye todas las cartas en juego que no sean Oro»), que sí es un evento atómico inequívoco.
- **Cartas y textos exactos:** Ninguna carta real con «destruye A y luego al Aliado». `FIC-MDPA-D05-L` — Talismán: «Destruye A, y luego destruye al Aliado que la porta». `FIC-MDPA-D05-Y` — Talismán: «Destruye A y al Aliado que la porta». Análogo: #033.
- **Norma o aclaración aplicable:** R9 («luego»); Glosario «Luego» (`08_glosario.md:339-348`); C4-35 y C4-36 (solo eventos atómicos inequívocos); C4-D1 (abierto).
- **Cronología del evento:** «Y luego»: 1) Se destruye A. 2) A sale; cesa su protección. 3) Se intenta destruir al Aliado: ya sin protección, puede ser destruido. «Y» simple: 1) Si se trata de una sola instrucción atómica, se evalúa con el estado previo y el Aliado se salva si A le daba Indestructible. 2) Si son dos instrucciones separadas, se resuelven en el orden escrito.
- **Respuesta propuesta:** **«Y luego» es secuencial**: la protección se evalúa en pasos separados y el Aliado puede ser destruido en el segundo. **«Y» simple no se presume atómico** (C4-D1): el criterio provisional conservador es tratarlo como **secuencial**, salvo que el texto diga «al mismo tiempo», «todas» o equivalente. Si A es Indestructible, no sale en el primer paso y el Aliado conserva la protección. Si el evento es realmente atómico, se aplica C4-35 y el Aliado se salva.
- **Interpretaciones alternativas:** Tratar todo «y» como atómico. C4-35 exige un evento «inequívoco»; la conjunción sola no lo es.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre C4-D1; no contradice C4-35/C4-36.
- **¿Necesita consulta a juez?** Sí: la clasificación de la redacción es el vacío reconocido.

---

#### MD-PA-D06 — Furia o Imbloqueable que desaparece tras declarar ataque [M]

- **¿Es posible con cartas reales?** Sí. #108, #256/#294, #264 y #287 conceden Furia al portador; #171 concede Imbloqueable; #138 o #181 pueden silenciar al portador o al Arma después de la declaración.
- **Cartas y textos exactos:** #108; #256/#294; #171 («El Portador gana Imbloqueable...»); #138.
- **Norma o aclaración aplicable:** Glosario «Furia» (`08_glosario.md:273-279`); DAR 5.C1.c (declaración de atacantes) y 5.C2.c (declaración de bloqueadores); COMPENDIO 4.1 (si gana Imbloqueable después de ser bloqueado, el combate sigue bloqueado).
- **Cronología del evento:** 1) El Aliado declara ataque con Furia (o por haber estado en juego desde la Agrupación). 2) Se silencia la fuente o el Aliado antes de la declaración de bloqueadores. 3) Se comprueba Imbloqueable en el paso de bloqueo. 4) Se declaran bloqueadores.
- **Respuesta propuesta:** **La declaración de ataque ya hecha no se deshace**: Furia era un requisito para declarar y, una vez declarado, el ataque es un hecho consumado; perder Furia después no lo revierte. **Imbloqueable se comprueba al declarar bloqueadores**: si se pierde antes, el Aliado **puede ser bloqueado**; si se gana después de estar bloqueado, el combate **sigue bloqueado**. Importa **qué** se silencia: silenciar solo al Aliado apaga las keywords impresas, no las que concede un Arma no silenciada; silenciar el Arma apaga su concesión.
- **Interpretaciones alternativas:** «Fijar» los derechos de ataque y bloqueo al declarar. El DAR no contiene una regla de derechos fijados; cada punto reevalúa el estado.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-D07 — Capacidad temporal expira durante el turno rival [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético (no hay carta que conceda capacidad temporal). El vencimiento de una concesión temporal sí es real (#151 Azi Demoniaco convierte «hasta tu próximo turno»).
- **Cartas y textos exactos:** Ninguna carta real con capacidad temporal. `FIC-MDPA-D07` — efecto: «Hasta tu próximo turno, el Aliado puede portar dos Armas».
- **Norma o aclaración aplicable:** R1; DAR 5.A.1 y 5.B.1 (conclusión de efectos «hasta el próximo turno» / «hasta tu próxima Vigilia»); DAR 7.5; DAR 3.2.
- **Cronología del evento:** 1) Se concede capacidad 2 hasta el próximo turno. 2) Se anexan A y B. 3) Llega el momento de vencimiento (Agrupación o Vigilia del turno indicado). 4) La concesión cesa; capacidad 1. 5) Chequeo de estado: queda la última portada; la anterior va al Cementerio de su dueño.
- **Respuesta propuesta:** **Se verifica inmediatamente**: al cesar la concesión, el estado debe ser legal y R1 se aplica sin ventana. **No hay elección de jugador**: la regla fija la última portada, aunque las Armas tengan dueños o controladores distintos. **No hay prioridad para responder antes de la salida**: el vencimiento no es una acción que se juegue; es la conclusión de un efecto. Si la capacidad se recupera después, las Armas ya salidas no regresan.
- **Interpretaciones alternativas:** Abrir una ventana de prioridad antes de aplicar el exceso. El DAR no la prevé para un chequeo de estado.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno; confirma B2 y D07.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-D08 — Capacidad recuperada durante salidas pendientes [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético (capacidad 2 y una disparada de salida que la devuelva).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-D08-A` — Arma: «Cuando esta Arma salga del juego, el Aliado que la portaba puede volver a portar dos Armas».
- **Norma o aclaración aplicable:** R1 (determinación única de las salidas); DAR 7.5 (no retroactividad); DAR 7.4 (orden de disparadas); DAR 7.7 (solo bucles reales).
- **Cronología del evento:** 1) Cae la capacidad. 2) R1 determina qué Arma queda y cuáles salen. 3) Las salidas se ejecutan. 4) Se disparan las habilidades «cuando salga». 5) La disparada de A devuelve capacidad 2.
- **Respuesta propuesta:** **La determinación se hace una vez.** Si A era la anterior, A sale y B queda; la disparada de A devuelve capacidad 2, pero **B ya estaba dentro** y **A ya está en el Cementerio**: no se reanexa ni se «des-sale». Si B era la que debía salir, B sale antes de que la disparada pueda afectar a la selección. **No se puede revertir una salida ya realizada** (R7). Las disparadas se resuelven **después** de la revisión de anexos; no se intercalan para reabrir la selección.
- **Interpretaciones alternativas:** Intercalar la disparada de salida antes de procesar el resto y «salvar» la segunda Arma. El Glosario describe una determinación plural única («las anteriores son enviadas»), no un proceso paso a paso.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre D08 y B2.
- **¿Necesita consulta a juez?** No para la no reversión; sí para el orden exacto entre salidas y disparadas.

---

### E. Cambio de controlador, dueño y referencia a «oponente»

---

#### MD-PA-E01 — Dos Armas de diferentes dueños en un Aliado ajeno [MD]

- **¿Es posible con cartas reales?** Parcialmente. El cambio de control temporal es real (#002/#030 Ángel Gabriel, #010/#055 Belcebú, #011/#049 Leviathan, #097 Pacto Sangriento, #224 Abu Simbel). La capacidad 2 y las dos Armas son supuesto sintético.
- **Cartas y textos exactos:** #002/#030 («Una vez por turno, puedes ganar el control de una carta en juego que no sea Oro...»); #010/#055; #011/#049; #097; #224. Para las Armas: ninguna real con capacidad 2. `FIC-MDPA-E01` — Aliado: «Este Aliado puede portar hasta dos Armas»; Arma A (dueño P0); Arma B (dueño P1).
- **Norma o aclaración aplicable:** R1; DAR 3.2 (el Arma la controla quien controla al portador); Glosario «Dueño» (`08_glosario.md:218-221`); Glosario «Controlador» (`08_glosario.md:123-134`); C1-56.
- **Cronología del evento:** 1) P1 controla temporalmente al Aliado de P0. 2) El Aliado porta A (dueño P0) y B (dueño P1). 3) Pierde capacidad. 4) R1: queda la última portada. 5) La otra Arma va al Cementerio de **su** dueño. 6) La salida la procesa el controlador del portador, pero el destino lo fija la propiedad.
- **Respuesta propuesta:** **No hay elección de jugador**: la regla fija la última portada. **No** se mantiene una regla «por orden de anexión del dueño» distinta: el orden es el de portación, con independencia de quién sea dueño. La Arma que sale va al **Cementerio de su dueño**, no al del controlador del portador, y la salida se ejecuta bajo el controlador del portador (que es quien controla el Arma, DAR 3.2). No se transfiere propiedad.
- **Interpretaciones alternativas:** Dar la elección al controlador del portador o al dueño de cada Arma. El DAR no atribuye esa elección a nadie: la regla es automática.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre E01 y B2 (dueño frente a controlador).
- **¿Necesita consulta a juez?** No para el destino; sí si se quisiera introducir una elección, que hoy no existe.

---

#### MD-PA-E02 — Cambio de control seguido de silencio [D]

- **¿Es posible con cartas reales?** Parcialmente: el cambio de control y el silencio son reales; la capacidad 2 es sintética.
- **Cartas y textos exactos:** #002/#030; #010/#055; #011/#049; #097; #224; #138 (silencio). Para la capacidad: ninguna carta real. `FIC-MDPA-E02` — Aliado: «Este Aliado puede portar hasta dos Armas»; dos Armas; cambio de control y silencio posterior.
- **Norma o aclaración aplicable:** DAR 3.2 (el Arma acompaña al portador); R1; DAR 7.4; C1-56.
- **Cronología del evento:** 1) El Aliado porta dos Armas y cambia de controlador. 2) Las Armas lo acompañan; no hay pérdida de capacidad por el solo cambio (salvo que la habilidad dependa de «tus Aliados»). 3) El nuevo controlador le aplica un silencio. 4) Cae la capacidad. 5) R1: sale la anterior; queda la última portada.
- **Respuesta propuesta:** **No se reevalúa primero la portación por el cambio de control** si la capacidad no dependía del controlador: el cambio no altera por sí mismo el número de Armas. La **segunda revisión** (tras el silencio) es la que produce la salida. Puede haber **una sola salida por capacidad**; el cambio de control no añade otra causa. Si la capacidad dependía de «tus Aliados» o del controlador, el cambio sí puede añadir una causa distinta y habría que evaluarlas por separado, sin duplicar la misma salida.
- **Interpretaciones alternativas:** Revalidar toda la portación al cambiar de control y expulsar Armas «por el cambio». Solo procede si la habilidad de capacidad está ligada al controlador.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre E02.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-E03 — «Efectos oponentes» con Arma de un tercer rol de propiedad [D]

- **¿Es posible con cartas reales?** **La premisa, tal como está escrita, no es alcanzable.** DAR 3.2 dice que el Arma «se considera que la controla quien controle al portador». Si el portador es un Aliado de P1, el Arma la controla P1, no P0, aunque P0 sea su dueño. «P0 controla un Arma de su propiedad que porta un Aliado de P1» exige una disociación que el DAR no permite para Armas anexadas.
- **Cartas y textos exactos:** #224 (Oro que protege a tus Aliados); #256/#294 (prevención de efectos oponentes); #026/#066; #262. Ninguna Arma real con esta estructura.
- **Norma o aclaración aplicable:** DAR 3.2; C1-56; C1-55; Glosario «Controlador»; Glosario «Dueño».
- **Cronología del evento:** Variante coherente: 1) P1 controla al portador y, por tanto, el Arma. 2) El Arma protege al portador de «efectos oponentes». 3) P0 (oponente de P1) juega un efecto que silencia al portador. 4) La protección se mide desde P1 y previene el efecto.
- **Respuesta propuesta:** **«Oponente» se mide respecto al controlador del portador**, que es también el controlador efectivo del Arma (DAR 3.2 + C1-56). La protección **se extiende** a los efectos de quien sea oponente de ese controlador, aunque sea el dueño del Arma. **No importa quién anexó** el Arma: importa quién controla al portador. Si el efecto proviniera del propio controlador del portador, no sería «oponente» y la protección no lo cubriría.
- **Interpretaciones alternativas:** Medir «oponente» desde el dueño del Arma. C1-56 lo rechaza para las referencias del Arma; además produciría el absurdo de que un Arma protege al portador de su propio controlador.
- **Confianza:** Muy Inseguro (por la premisa).
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre C1-55/C1-56. No hay contradicción si se acepta que la premisa debe corregirse.
- **¿Necesita consulta a juez?** Sí: la premisa mezcla dueño y controlador de un modo que el DAR no permite.

---

#### MD-PA-E04 — Arma restringida al cambiar control y otra que amplía capacidad [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético. El DAR no contiene un requisito de portador basado en la identidad del controlador, y ninguna carta lo usa.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-E04-A` — Arma: «Solo puede permanecer anexada si su portador es controlado por el dueño de esta Arma». `FIC-MDPA-E04-B` — Arma: «El portador puede portar dos Armas».
- **Norma o aclaración aplicable:** R1; DAR 3.2; Glosario «Controlador»; DAR 7.1.
- **Cronología del evento:** 1) A y B anexadas; A cumple su requisito de control. 2) El Aliado cambia de controlador. 3) A deja de cumplirlo. 4) Se revisa la validez de A y, a la vez, la capacidad que B concede. 5) A sale; B sigue válida si su requisito no dependía de A.
- **Respuesta propuesta:** **A sale al Cementerio de su dueño** por pérdida de portador válido. **La revisión es conjunta**: no se hace «primero A y luego B» como pasos reglamentarios, sino un chequeo del estado resultante. La salida de A **no invalida a B** salvo que B dependiera de A (por raza, Fuerza o capacidad). Si B concedía la capacidad que A necesitaba, ambas pueden caer; se resuelve en el mismo chequeo, sin bucle.
- **Interpretaciones alternativas:** Tratar el cambio de control como un evento de «pérdida de portador» que solo afecta a A y deja intacta la capacidad de B. Es lo mismo en resultado, pero no debe presentarse como dos pasos reglamentarios.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Vacío (no existe el requisito en el DAR).
- **Impacto sobre criterios previos:** Ninguno; E04 está marcado «No» en la auditoría y no hay criterio aceptado que lo cubra.
- **¿Necesita consulta a juez?** Sí. Sería una mecánica inventada.

---

#### MD-PA-E05 — Una resolución cambia control y silencia [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético en la combinación exacta. El cambio de control y el silencio existen por separado (#002/#030; #138), pero no en una sola resolución con Armas de dueños distintos.
- **Cartas y textos exactos:** Ninguna carta real con la secuencia exacta. `FIC-MDPA-E05` — Talismán: «Gana el control del Aliado objetivo, y luego ese Aliado pierde sus habilidades».
- **Norma o aclaración aplicable:** R9 («luego»); DAR 7.1 (resolver en medida de lo posible); DAR 3.2; R1; DAR 7.4.
- **Cronología del evento:** Versión con «y luego»: 1) Cambia el control; las Armas acompañan. 2) Se resuelve el segundo paso: pierde habilidades. 3) Cae la capacidad; R1. Versión sin «luego»: 1) El efecto se resuelve como una unidad. 2) Al terminar, se aplica el chequeo de estado una vez.
- **Respuesta propuesta:** **Sí se verifican cambios entre instrucciones cuando el texto usa «luego»**: cada paso se resuelve antes del siguiente y puede cambiar qué Armas quedan. **Sin «luego»**, el efecto se resuelve como una unidad y el chequeo de estado se aplica al final. **El orden inverso** (silenciar y luego cambiar control) **sí puede alterar el conjunto** si el silencio hace salir un Arma antes del cambio. **Ante un empate, no decide un jugador**: decide el orden de portación (R1); si el empate es de simultaneidad pura, se aplica A07.
- **Interpretaciones alternativas:** Revalidar después de cada instrucción incluso sin «luego». El DAR solo separa expresamente con «luego»; lo demás es una unidad de resolución.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre E05 y R9.
- **¿Necesita consulta a juez?** Sí: la atomicidad de una resolución con cambio de control y silencio no está regulada.

---

#### MD-PA-E06 — Arma que prohíbe perder control [D]

- **¿Es posible con cartas reales?** Sí. #187 Hacha Danesa («tus Aliados no pueden cambiar de controlador»); #056 Marca de la Bestia y #238 Brujas de Belial («no puede ser convertido ni cambiar de controlador»); #022/#044 El Arca («prevenir que una carta salga del juego o cambie de controlador»); #298 Paladín de la luz («tus Aliados no cambian de controlador»).
- **Cartas y textos exactos:** #187; #056; #238; #022/#044; #298. Silencio: #138/#181.
- **Norma o aclaración aplicable:** DAR 7.4 (negativo); C1-56; C4-58A por analogía (restricción sobre una salida); R2.
- **Cronología del evento:** 1) A impide el cambio de control. 2) El rival silencia A. 3) Cesa la restricción. 4) El rival intenta tomar el control: ahora puede. Si ambas instrucciones son simultáneas: se evalúa con el estado previo; la restricción prevalece y no hay cambio.
- **Respuesta propuesta:** **La protección se levanta inmediatamente** al silenciar A. **Si ambas instrucciones son simultáneas**, prevalece la restricción negativa y **no se cambia el control**. Bajo el nuevo controlador no hace falta «recomprobar la legalidad de A»: la restricción era sobre el **portador**, no un requisito del Arma; el Arma sigue a su portador (DAR 3.2). Si A cambia de controlador sin el portador, ese supuesto es E08 y no es posible mientras esté anexada.
- **Interpretaciones alternativas:** Mantener la restricción hasta el final del turno aunque A se silencie. No tiene base: la restricción es una continua de A.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C1-57 (que sigue abierto para el Arma que no puede cambiar de controlador, no para la restricción sobre el portador).
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-E07 — Fin del control temporal tras perder un Arma [D]

- **¿Es posible con cartas reales?** Parcialmente: el control temporal y la salida son reales; la capacidad 2 es sintética.
- **Cartas y textos exactos:** #002/#030; #010/#055; #011/#049; #097; #224. Para la capacidad: ninguna carta real. `FIC-MDPA-E07` — Aliado: «Este Aliado puede portar hasta dos Armas»; dos Armas; control temporal y pérdida de capacidad.
- **Norma o aclaración aplicable:** DAR 3.2; Glosario «Dueño»; R1; DAR 7.5.
- **Cronología del evento:** 1) P1 controla temporalmente al Aliado de P0. 2) Pierde capacidad; A sale al Cementerio de su dueño. 3) Termina el control temporal; el Aliado vuelve a P0. 4) P0 recupera la capacidad (si su fuente sigue). 5) A sigue en el Cementerio.
- **Respuesta propuesta:** **A permanece en el Cementerio**: el fin del control temporal no la reanexa. **Solo un efecto expreso** que ordene portar o reanexar podría devolverla. Los eventos que se registran son: cambio de control (P1), pérdida de capacidad y salida de A, y recuperación de control (P0). La capacidad recuperada no reanexa por sí sola.
- **Interpretaciones alternativas:** Sostener que la salida fue «temporal» porque el control lo era. La temporalidad afecta al control, no a la zona del Arma.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre E07.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-E08 — «Tus Aliados» en un Arma de controlador distinto [D]

- **¿Es posible con cartas reales?** Parcialmente. #187 Hacha Danesa usa «tus Aliados» desde un Arma. Pero **mientras está anexada no puede cambiar de controlador sin el portador** (DAR 3.2): el supuesto exacto es inalcanzable. Solo podría cambiar de controlador si estuviera en la Línea de Apoyo, sin portador.
- **Cartas y textos exactos:** #187 («No puede perder su habilidad y tus Aliados no pueden cambiar de controlador»); #298 («tus Aliados no cambian de controlador»); #224.
- **Norma o aclaración aplicable:** DAR 3.2; C1-56 (los pronombres se leen desde el controlador efectivo); Glosario «Controlador».
- **Cronología del evento:** Variante alcanzable: 1) A está en la Línea de Apoyo, sin portador. 2) Cambia de controlador. 3) «Tus Aliados» pasa a referirse a los Aliados del nuevo controlador. 4) Si esa concesión era la capacidad para otra Arma, los anexos que dependían de ella dejan de ser legales.
- **Respuesta propuesta:** **El alcance de «tus» cambia con el controlador efectivo** (C1-56). La habilidad **no se pierde**: se reevalúa desde el nuevo controlador. Si el Arma está **anexada**, el supuesto no se produce: cambia de controlador solo si cambia el portador. Si la concesión era la capacidad de otra Arma, al cambiar el alcance se revisa la validez de esa otra Arma conforme a R1.
- **Interpretaciones alternativas:** Mantener «tus» congelado al controlador original. C1-56 lo rechaza.
- **Confianza:** Muy Inseguro (por la premisa).
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre C1-56.
- **¿Necesita consulta a juez?** Sí: hay que aclarar si el Arma puede cambiar de controlador estando en Apoyo y cómo se revalida la otra Arma.

---

### F. Conversiones, cambios de tipo y salida/reentrada

---

#### MD-PA-F01 — Un Arma se convierte temporalmente en Aliado [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético para Arma→Aliado. Sí existen conversiones de cartas a Tótem (#288 Lucha Celestial, #289 Los Olvidados) y de Oros a Aliado (#074 Caos).
- **Cartas y textos exactos:** Ninguna carta real convierte un Arma en Aliado. `FIC-MDPA-F01` — Talismán: «Convierte un Arma en un Aliado de Fuerza 2 hasta tu próximo turno». Análogos: #288, #289.
- **Norma o aclaración aplicable:** R12 (Glosario «Convertir»: el nuevo tipo reemplaza a los anteriores; conserva la habilidad pero no puede usar las que exijan el tipo anterior); R1; Glosario «Portar».
- **Cronología del evento:** 1) A está anexada y concede capacidad 2. 2) A se convierte en Aliado: deja de ser Arma y se reubica como Aliado. 3) Cesa la relación de portar (no hay Arma que portar). 4) Cesa la referencia «el portador» de su texto: ya no tiene portador. 5) La capacidad se recalcula: solo B sigue siendo Arma. 6) Al revertir, A vuelve a ser Arma, pero no está anexada.
- **Respuesta propuesta:** **A se desprende al convertirse**, sin ir al Cementerio: deja de ser Arma y la regla de «Arma sin portador válido» ya no se le aplica; pasa a la zona propia de su nuevo tipo. **Su concesión cesa** porque el texto se refiere a «el portador» y ya no lo hay. **B no sale**, porque al dejar A de ser Arma el número de Armas baja a 1 y la capacidad 1 basta. **Al revertir no se reanexa automáticamente**: A queda como Arma en juego sin portador y necesita un efecto de portar o volver a jugarse.
- **Interpretaciones alternativas:** (i) Sostener que A sigue «anexada» aunque sea Aliado y que su continua sigue. Choca con el Glosario «Portar», que exige un Arma. (ii) Sostener que B sale por la pérdida de capacidad, sin descontar a A del número de Armas: es un doble cómputo.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre F01 (la auditoría dice que la anexión «sobrevive»; regulatoriamente no debería).
- **¿Necesita consulta a juez?** Sí, porque la auditoría y esta respuesta difieren en si la relación de anexión sobrevive a la conversión.

---

#### MD-PA-F02 — El portador se convierte en Oro [D]

- **¿Es posible con cartas reales?** Sí. #152 Azi del Abismo y #151 Azi Demoniaco convierten **a su propio portador** en Oro temporalmente. Si ese Aliado porta Armas, se plantea el caso.
- **Cartas y textos exactos:** #152 («puedes convertir este Aliado hasta tu próximo turno en un Oro...»); #151 («convierte este Aliado hasta tu próximo turno en un Oro... y ponlo en tu Oro Pagado»).
- **Norma o aclaración aplicable:** R1 (Arma sin portador válido → Cementerio); DAR 3.2 (el Arma sigue al portador solo cuando este **sale del juego**, no cuando cambia de tipo dentro del juego); R12.
- **Cronología del evento:** 1) El Aliado porta Armas. 2) Se convierte en Oro; deja de ser Aliado sin salir del juego. 3) Las Armas ya no tienen portador válido. 4) R1: van al Cementerio de sus dueños. 5) Al revertir a Aliado, las Armas siguen en el Cementerio.
- **Respuesta propuesta:** **Las Armas salen inmediatamente** por falta de portador válido y van al **Cementerio de sus dueños**, **sin ser destruidas** y sin disparar «cuando sea destruida» (sí «cuando salga» si la fuente puede disparar). **No recuperan la anexión** al volver a ser Aliado: no hay reanexión automática. **No es una salida del juego del portador** (sigue en juego como Oro), así que no se aplica el arrastre de 3.2; es **pérdida de vínculo** con destino Cementerio por R1.
- **Interpretaciones alternativas:** Aplicar el arrastre de 3.2 y mandar las Armas al Cementerio «con» el portador como si hubiera salido. El resultado de zona coincide, pero la causa es distinta: aquí el portador no sale del juego.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno; coincide con B.5 y con la auditoría.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-F03 — Sustitución por otro Aliado sin habilidades [D]

- **¿Es posible con cartas reales?** Sí. #132 Jared («convertir otro Aliado que controles en un Aliado sin habilidad y que no pueda salir del juego, hasta tu próximo turno»); #090 Juan de Patmos («convertir un Oro o carta de coste 2 o menos en una carta del mismo tipo, sin habilidad»); #042 Séptimo Sello.
- **Cartas y textos exactos:** #132; #090; #042. Para la capacidad 2: ninguna carta real.
- **Norma o aclaración aplicable:** R12; R2; R1; C2-60 (la conversión sin habilidad no se bloquea con protección); criterio del usuario 2026-11-07.
- **Cronología del evento:** 1) El Aliado porta dos Armas por su caja original. 2) Se convierte en «Aliado sin habilidad». 3) Su caja queda vacía: cesa la capacidad. 4) Capacidad 1. 5) R1: queda la última portada; la anterior va al Cementerio del dueño.
- **Respuesta propuesta:** **Se pierde inmediatamente la capacidad especial**, porque la conversión sustituye la caja por «sin habilidad». **Queda la última Arma portada** y la anterior sale. **La identidad y el orden de anexión se conservan**: la conversión se aplica sobre la misma copia, no crea una carta nueva ni reordena las Armas. Al terminar la conversión, vuelve la caja original, pero **la Arma que salió no regresa**.
- **Interpretaciones alternativas:** Tratar la conversión como una carta nueva y perder el orden de anexión. El Glosario «Convertir» habla de transformar la misma carta, no de reemplazarla por otra copia.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-F04 — Arma convertida en Tótem [MD]

- **¿Es posible con cartas reales?** Sí. #288 Lucha Celestial («Convierte hasta dos cartas que controles en Tótem...») y #289 Los Olvidados («Convierte una carta oponente de coste 2 o menos en un Tótem...»).
- **Cartas y textos exactos:** #288; #289.
- **Norma o aclaración aplicable:** R12; R1; Glosario «Portar» (solo un Arma puede estar anexada); DAR 7.2.
- **Cronología del evento:** 1) A está anexada y concede capacidad 2. 2) A se convierte en Tótem y se reubica en la Línea de Apoyo. 3) Deja de ser Arma: cesa la anexión. 4) Su texto «el portador» queda sin referente. 5) La capacidad se recalcula; B sigue siendo la única Arma. 6) Al revertir, A vuelve a ser Arma, pero no anexada.
- **Respuesta propuesta:** **No puede seguir anexada una carta que ya no es Arma**: la relación de portar se extingue sin pasar por el Cementerio, porque la regla de R1 habla de «un Arma» y A ya no lo es. **Sus continuas no se aplican desde la nueva zona/tipo** en la parte que dependa de «el portador»; las que no dependan del portador, si las hay, se evalúan según el nuevo tipo. **Al terminar la conversión**, A vuelve a ser Arma en la Línea de Apoyo y **no se reanexa automáticamente**.
- **Interpretaciones alternativas:** Mantener la anexión «colgada» y seguir aplicando «el portador» al antiguo portador. Choca con el Glosario «Portar» y con R12.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre F04 (la auditoría deja la anexión colgada; regulatoriamente no debería).
- **¿Necesita consulta a juez?** Sí, por la diferencia con el estado actual del motor y porque hay cartas reales que convierten Armas.

---

#### MD-PA-F05 — El Aliado sale al Destierro y vuelve [M]

- **¿Es posible con cartas reales?** Sí. Cualquier efecto que destierre al portador (#300, #269) y luego lo devuelva al juego; el retorno puede venir de efectos de reingreso.
- **Cartas y textos exactos:** #300 («Cuando entra en juego, Destierra todos los Aliados oponentes»); #269 («Destierra una carta que no sea Oro»); #141 (Arma con disparada de salida).
- **Norma o aclaración aplicable:** DAR 3.2 («cuando este sale del juego, el Arma que porta es enviada a la misma Zona de destino que ese Aliado, pero correspondiente al dueño del Arma»); Glosario «Desterrar»; Glosario «Copia».
- **Cronología del evento:** 1) El Aliado con A sale al Destierro. 2) A va al Destierro, en la zona de **su** dueño. 3) Más tarde el Aliado vuelve al juego. 4) A sigue en el Destierro. 5) El Aliado que vuelve es una copia nueva para efectos de habilidades y portación.
- **Respuesta propuesta:** **A queda donde fue movida**: en el Destierro, en la zona de su dueño. **No se reanexa automáticamente.** El Aliado que regresa es una **copia nueva** para fines de habilidades previas y de portación: puede volver a usar habilidades de «una vez por turno» y no conserva vínculos con A. Solo un efecto expreso de portar podría devolver A a un portador.
- **Interpretaciones alternativas:** Suponer que el Arma «espera» y se reanexa al volver. No hay texto que lo ordene; 3.2 solo regula la salida, no el regreso.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-F06 — Silenciar el requisito impreso en el Arma [D]

- **¿Es posible con cartas reales?** Sí. **#170 Daga del Bandido** («Solo puede ser portada por Aliados Bandido») + un silencio del Arma (#138, #181, #191, #263) plantean exactamente el caso.
- **Cartas y textos exactos:** #170; #138; #181; #191.
- **Norma o aclaración aplicable:** DAR 7.1 («Los efectos que hagan perder la habilidad a una carta se refieren a toda la caja de texto, incluyendo condiciones, costes y efectos»); R2; R1; R11 (solo el requisito de Fuerza tiene la regla de comprobación inicial).
- **Cronología del evento:** 1) A está anexada y su requisito se cumple. 2) A pierde habilidades: su caja, incluida la condición, deja de leerse. 3) Mientras dure el silencio, el requisito **no se exige**. 4) Al recuperar el texto, se reexamina la condición. 5) Si el portador ya no la cumple, A sale al Cementerio del dueño.
- **Respuesta propuesta:** **El requisito de anexión forma parte de la caja y se pierde con ella** (7.1). Por tanto, **el silencio vuelve legal una anexión que antes era inválida**, y al recuperar el texto **se reexamina**; si el portador ya no cumple, A sale. Esto **no** se aplica al requisito de **Fuerza**, que por aclaración oficial se comprueba solo al portar (R11) salvo texto continuo expreso.
- **Interpretaciones alternativas:** Tratar el requisito como una «regla de legalidad independiente» no silenciable. Es la práctica del motor, pero no tiene apoyo en 7.1, que incluye expresamente las condiciones.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre R11/F06. No contradice B1, que solo habla de Fuerza. Afecta a la carta real #170.
- **¿Necesita consulta a juez?** Sí: hay carta real y la práctica actual del motor difiere.

---

#### MD-PA-F07 — Conversión «sin habilidades» frente a protección del Arma [MD]

- **¿Es posible con cartas reales?** Sí. #132 Jared convierte a un Aliado en «Aliado sin habilidad»; #224 Abu Simbel le protege de perder habilidades. La combinación exacta es representable.
- **Cartas y textos exactos:** #132; #224; #262; #090; #042.
- **Norma o aclaración aplicable:** C2-60 («Una conversión o entrada “sin habilidad” no se revierte automáticamente por una protección contra perder habilidades»); criterio del usuario 2026-11-07 (la conversión sin habilidad es cambio de características, no pérdida); R12.
- **Cronología del evento:** 1) A protege al Aliado contra la pérdida. 2) Un efecto lo convierte en «sin habilidades». 3) La protección **no** se opone: no hay operación de «pérdida». 4) La caja del Aliado queda vacía. 5) A sigue anexada y sus concesiones externas se mantienen. 6) Al terminar la conversión, vuelve la caja original.
- **Respuesta propuesta:** **La protección no impide la conversión**: solo bloquearía una instrucción de «pérdida». La ausencia de habilidades es una **característica fijada del nuevo objeto**, no un efecto de pérdida. **A conserva su anexión** (el portador sigue siendo Aliado) y **sus concesiones externas siguen aplicándose**, porque no dependen de la caja del portador. Lo que se pierde es la caja propia del Aliado, no lo que otras fuentes le dan.
- **Interpretaciones alternativas:** Aplicar la protección y anular la conversión. Choca con C2-60 y con el criterio del usuario; además confundiría «perder» con «ser convertido».
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre C2-D4 (sigue abierto). No contradice C2-60.
- **¿Necesita consulta a juez?** Sí: C2-D4 está expresamente abierto y hay cartas reales implicadas.

---

#### MD-PA-F08 — Dos efectos vencen simultáneamente [D]

- **¿Es posible con cartas reales?** Parcialmente. El vencimiento de una conversión temporal es real (#151, #152). La capacidad extra temporal es sintética.
- **Cartas y textos exactos:** #151; #152. Para la capacidad: ninguna carta real. `FIC-MDPA-F08` — efecto: «Hasta tu próximo turno, el Aliado puede portar dos Armas».
- **Norma o aclaración aplicable:** DAR 5.A.1/5.B.1/5.D.c (conclusiones de efectos); R1; R12; DAR 7.5; DAR 7.4 (sin regla de APNAP para vencimientos).
- **Cronología del evento:** 1) A está convertida en Tótem y otra fuente concede capacidad 2. 2) Ambos efectos vencen en el mismo momento. 3) Se aplican los vencimientos. 4) A vuelve a ser Arma, sin reanexión automática. 5) Se recalcula la capacidad con lo que quede. 6) Chequeo de estado.
- **Respuesta propuesta:** **Los vencimientos se aplican como un lote** en el momento indicado y **después se hace una sola revisión** de estado. No se «recalcula primero el tipo y luego la capacidad» como pasos reglamentarios separados. **No hay reanexión automática** de A: si la relación se rompió al convertirse, no revive. La capacidad se calcula con las Armas que efectivamente estén anexadas. Si afecta a ambos jugadores, **no hay APNAP para vencimientos**: el DAR no lo prevé; se aplica el lote y luego el chequeo.
- **Interpretaciones alternativas:** Ordenar los vencimientos por jugador activo y luego oponente. Es una analogía con 7.4, pero 7.4 regula habilidades disparadas, no la conclusión de duraciones.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre F08 y D07.
- **¿Necesita consulta a juez?** Sí: el orden de vencimientos simultáneos no está regulado.

---

### G. Fuerza efectiva, requisitos de portación y habilidades

---

#### MD-PA-G01 — El Arma aporta la Fuerza necesaria para equiparse [M]

- **¿Es posible con cartas reales?** Solo supuesto sintético: ninguna Arma de *Vigilantes* exige un mínimo de Fuerza al portador. El requisito racial real es #170 Daga del Bandido.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-G01-A` — Arma: «Solo puede ser portada por un Aliado de Fuerza 5 o más. El portador gana 2 de Fuerza». `FIC-MDPA-G01-B` — fuente externa que da +2.
- **Norma o aclaración aplicable:** R11 (requisito de Fuerza comprobado al portar); Glosario «Fuerza» (la Fuerza efectiva es base + modificadores); DAR 6.A; DAR 7.2 (la continua de A empieza al entrar).
- **Cronología del evento:** 1) Aliado de Fuerza base 3. 2) Se anuncia A: en el Paso A, A no está en juego, así que su +2 no se cuenta. 3) Fuerza efectiva 3; requisito 5: **no se cumple**. 4) La jugada es ilegal. 5) Si otra fuente da +2, la Fuerza efectiva es 5 y la jugada es legal; ya anexada, A suma su +2 y la Fuerza pasa a 7.
- **Respuesta propuesta:** **El +2 propio no se considera antes de comprobar el requisito**, porque la continua de A solo actúa desde que entra (R4). Sí se considera cualquier **otra** fuente de +Fuerza ya vigente. El momento de validación es el **Paso A**, y es el mismo para **jugar** A y para **ponerla en juego** por un efecto: en ambos casos se comprueba antes de que A esté anexada. Si A se jugara con un efecto que la anexa y aplica su bonificación en el mismo acto, el orden interno del efecto decidiría; es un supuesto de laboratorio.
- **Interpretaciones alternativas:** Contar el +2 propio como si A ya estuviera anexada. Choca con 7.2 y con la secuencia A–E.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno; coincide con B1 y G01.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-G02 — El Arma invalida su propio requisito de Fuerza [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético (no hay Arma con requisito de Fuerza).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-G02` — Arma: «Solo puede ser portada por un Aliado de Fuerza 4 o más. El portador pierde 2 de Fuerza».
- **Norma o aclaración aplicable:** **R11 (aclaración oficial de Imperio, lote B1):** un requisito de Fuerza se comprueba al portar; una modificación posterior **no** deshace la anexión. DAR 7.2; R1.
- **Cronología del evento:** 1) Aliado de Fuerza 4. 2) Se anuncia A: requisito cumplido. 3) A entra y se anexa. 4) Su continua baja la Fuerza a 2. 5) No se reexamina el requisito inicial: A permanece. 6) La Fuerza efectiva es 2 mientras A esté anexada.
- **Respuesta propuesta:** **A no deja de estar legalmente anexada.** El requisito era **inicial** y se cumplió al portar; la bajada posterior es un cambio de característica que no reabre la anexión (R11). **No hay ciclo**: A no sale, la Fuerza no vuelve a 4 y no se repite la comprobación. La validez **no se revisa continuamente** para un umbral de Fuerza, salvo que el texto diga expresamente «mientras su Fuerza sea 4 o más»; en ese caso sí se reevalúa, A sale, la Fuerza vuelve a 4 y **no se reanexa**, de modo que tampoco hay bucle.
- **Interpretaciones alternativas:** Reevaluar todo requisito de Fuerza de forma continua. Contradice la aclaración oficial recogida en B1 y crearía un ciclo aparente en este caso.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial (aclaración de Imperio).
- **Impacto sobre criterios previos:** Ninguno; confirma B1. **Precisión** frente a la práctica de `requisitos_portador_continuos` si se aplica a umbrales de Fuerza sin texto continuo.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-G03 — Silencio elimina bonificación propia y baja de un umbral [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético (requiere Arma con requisito de Fuerza 5).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-G03` — Aliado con «+2 de Fuerza» impreso; Arma: «Solo puede ser portada por un Aliado de Fuerza 5 o más»; silencio del Aliado.
- **Norma o aclaración aplicable:** R11; R2; Glosario «Fuerza»; DAR 7.2.
- **Cronología del evento:** 1) Fuerza base 3 + 2 impreso = 5; A se anexa legalmente. 2) Un efecto hace perder al Aliado sus habilidades impresas. 3) La Fuerza efectiva cae a 3. 4) El requisito de A era inicial: no se reexamina. 5) A permanece.
- **Respuesta propuesta:** **La caída de Fuerza no vuelve ilegal A**: el requisito se cumplió al portar y el cambio posterior no lo reabre (R11). **A no va al Cementerio.** Si el texto de A dijera expresamente «mientras el portador tenga Fuerza 5 o más», entonces sí se reevaluaría: habría que calcular la Fuerza **con las concesiones de A incluidas** (si A también da Fuerza) antes de decidir su legalidad; si aun así no llega, A sale y no se reanexa.
- **Interpretaciones alternativas:** Tratar la pérdida del +2 como una recalificación continua del requisito. Solo procede con texto continuo expreso.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial (aclaración de Imperio).
- **Impacto sobre criterios previos:** Ninguno; confirma B1/G03.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-G04 — Raza concedida por Arma que permite otra Arma [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético. No hay Arma que conceda una raza. El cambio de raza real es #083 Canaán («Se considera Bandido en todas las Zonas»), que es una habilidad propia, y las conversiones a Tótem (#180, #288, #289), que no conceden raza.
- **Cartas y textos exactos:** Ninguna carta real con el texto exacto. `FIC-MDPA-G04-A` — Arma: «El portador se considera de raza Bandido». `FIC-MDPA-G04-B` — Arma: «Solo puede ser portada por Aliados Bandido».
- **Norma o aclaración aplicable:** R1; R11 (solo el umbral de Fuerza tiene comprobación inicial); DAR 7.1; DAR 3.2.
- **Cronología del evento:** 1) A convierte la raza del portador; B se anexa porque ahora es Bandido. 2) A pierde su habilidad de conversión. 3) El portador deja de ser Bandido. 4) Se reexamina el requisito racial de B. 5) B sale al Cementerio del dueño.
- **Respuesta propuesta:** **B deja de ser legal y sale.** La condición racial es una **restricción categórica** del texto de B («solo puede ser portada por Aliados Bandido») y se reexamina de forma continua; no le alcanza la regla de comprobación inicial, que la aclaración oficial limita a los **umbrales de Fuerza**. **La condición depende de la raza actual**, no de la raza que había al anexar. Si B también modificara la raza, se evalúa el estado conjunto: si el conjunto es autoconsistente, ambas pueden permanecer; si no, sale la que no pueda justificarse.
- **Interpretaciones alternativas:** Extender la regla de «requisito inicial» a la raza. No tiene apoyo: la aclaración de B1 habla de Fuerza y la condición racial es una prohibición estructural.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre B1/G04 (distinguir Fuerza de raza).
- **¿Necesita consulta a juez?** Sí: no hay carta real y la línea Fuerza/raza no está escrita.

---

#### MD-PA-G05 — Dos Armas validan mutuamente sus requisitos [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-G05-A` — Arma: «El portador se considera de raza X». `FIC-MDPA-G05-B` — Arma: «Solo puede ser portada por Aliados de raza X. El portador gana 2 de Fuerza». `FIC-MDPA-G05-A` requiere Fuerza 5.
- **Norma o aclaración aplicable:** R1; DAR 7.4; DAR 7.7 (solo para bucles reales); DAR 7.1 (resolver en medida de lo posible).
- **Cronología del evento:** 1) Un efecto coloca ambas Armas conjuntamente. 2) Se evalúa el estado conjunto: A da raza X a B; B da Fuerza a A. 3) El conjunto es autoconsistente: ambas quedan. 4) Una tercera carta silencia A o B. 5) Se reevalúa en cascada.
- **Respuesta propuesta:** **Se evalúa conjuntamente hasta un punto fijo.** Si el par es autoconsistente, **ambas pueden seguir legalmente anexadas** en estado estable: no hay una «primera» que validar. Al silenciar, por ejemplo, A: B pierde la raza y sale; al salir B, A pierde la Fuerza y también sale. **No hay bucle** porque nada reanexa; si un efecto reanexara automáticamente, se aplicaría DAR 7.7 y la última carta entrante no aplicaría la habilidad que genera el ciclo.
- **Interpretaciones alternativas:** Validar en el orden de la lista y detenerse en la primera que falle. Produciría resultados distintos según el orden y no respeta la dependencia mutua.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre G05 (la auditoría hace una sola pasada; la regla exige punto fijo).
- **¿Necesita consulta a juez?** Sí: es circularidad pura sin carta real.

---

#### MD-PA-G06 — Arma que impide cambios de Fuerza [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético. El DAR no tiene un verbo «la Fuerza no puede modificarse» y ninguna carta lo usa. El análogo más cercano es #196 Manipular Destino («afectar a tus Aliados cuesta un Oro adicional»), que no congela la Fuerza.
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-G06` — Arma: «La Fuerza del portador no puede ser modificada por efectos».
- **Norma o aclaración aplicable:** Glosario «Fuerza» (la Fuerza efectiva es base + modificadores y se recalcula); Glosario «Afectar»; DAR 7.4.
- **Cronología del evento:** 1) El Aliado tiene un +2 impreso y A impide modificar su Fuerza. 2) Pierde la habilidad que le daba el +2. 3) La Fuerza efectiva se **recalcula**: 3 en lugar de 5. 4) La protección contra «modificar» no se consulta, porque no hay un efecto que intente modificar la Fuerza.
- **Respuesta propuesta:** **La desaparición de un bono propio es una recomputación de la Fuerza efectiva, no un efecto que la modifique.** Por tanto, **la Fuerza baja** aunque exista la cláusula. La cláusula solo bloquearía un efecto que intentara aplicar un modificador (por ejemplo, «−2 de Fuerza»), no la ausencia de un bono. Si A se silencia simultáneamente, la protección cesa y el resultado es el mismo.
- **Interpretaciones alternativas:** Tratar la recomputación como una «modificación» y congelar la Fuerza en 5. No tiene apoyo: el Glosario define la Fuerza como suma, no como un valor que se «modifica» al perder un sumando.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Vacío (no existe el verbo en el DAR).
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** Sí: la distinción «recomputar» / «modificar» es una decisión interpretativa sin texto.

---

#### MD-PA-G07 — Fuerza llega a cero con protección contra destrucción [M]

- **¿Es posible con cartas reales?** Parcialmente. #085 Cam concede a dos Aliados «Indestructible» y «Fuerza 0» a la vez; #202 Xanadú hace que los Aliados de Fuerza 0 pierdan su habilidad; #107 Tercer Sello usa el umbral 0. Una carta que además ordene «si llega a cero, destrúyelo» no existe: ese tramo es sintético.
- **Cartas y textos exactos:** #085 («hasta dos Aliados cambian su habilidad por “Indestructible” y tienen Fuerza 0»); #202; #107. `FIC-MDPA-G07` — Talismán: «Un Aliado pierde 5 de Fuerza; si su Fuerza llega a 0, destrúyelo».
- **Norma o aclaración aplicable:** Glosario «Indestructible»; DAR 5.C4.1 (la Fuerza se usa en la asignación); DAR 7.1 (resolver en medida de lo posible); AMB-090 (Fuerza 0 + Indestructible es un estado previsto por una carta real).
- **Cronología del evento:** 1) El Aliado porta A, que le da Indestructible. 2) Un efecto reduce su Fuerza a 0 e incluye la orden de destruirlo. 3) Se consulta Indestructible al intentar la destrucción. 4) Se previene.
- **Respuesta propuesta:** **Indestructible evita la destrucción ordenada.** **No hay una regla independiente que destruya por Fuerza 0**: el DAR no la contiene; si el texto la ordena, es una destrucción normal y se le aplica Indestructible. **Cambiaría** si el efecto silencia A antes del intento: sin Indestructible, la destrucción procede. La Fuerza 0 por sí sola no mata.
- **Interpretaciones alternativas:** Sostener que la Fuerza 0 es un estado letal por regla general. No hay texto; #085 demuestra que el juego contempla Fuerza 0 con Indestructible.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-G08 — Requisito de raza/portación desaparece con silencio del Arma [D]

- **¿Es posible con cartas reales?** Parcialmente. #170 Daga del Bandido («Solo puede ser portada por Aliados Bandido») + un silencio del Arma (#138) reproduce la primera mitad. Que el portador deje de cumplir la condición racial no tiene carta real que lo haga (no hay efecto que quite una raza).
- **Cartas y textos exactos:** #170; #138. `FIC-MDPA-G08` — efecto: «El Aliado objetivo deja de ser Bandido».
- **Norma o aclaración aplicable:** DAR 7.1 (la pérdida alcanza la caja, incluidas las condiciones); R1; R11.
- **Cronología del evento:** 1) A está anexada a un Bandido. 2) A pierde habilidades: su requisito deja de leerse. 3) El portador deja de ser Bandido. 4) Mientras A esté silenciada, **no se exige** la condición. 5) Al recuperar el texto, se reexamina y A sale.
- **Respuesta propuesta:** **La condición no sigue exigible mientras A esté silenciada**, porque forma parte de su caja (7.1). **Al recuperar el texto, sí se reexamina** y, si el portador ya no cumple, **A se retira al Cementerio de su dueño**. La condición se examina **de forma continua** (no solo al anexar), porque es una restricción categórica de portador; esto la distingue del umbral de Fuerza (R11).
- **Interpretaciones alternativas:** Mantener la condición como regla de legalidad independiente y no silenciable. Es la práctica del motor, pero no tiene apoyo en 7.1 y produciría una asimetría con F06.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre B1/G08; afecta a la carta real #170.
- **¿Necesita consulta a juez?** Sí, por la misma razón que F06.

---

### H. Disparadas, retiradas y dependencias circulares

---

#### MD-PA-H01 — La fuente de silencio se expulsa a sí misma [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético (requiere capacidad 2 y un Arma que silencie).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-H01-B` — Arma: «El portador pierde todas sus habilidades»; Aliado con capacidad 2 y dos Armas.
- **Norma o aclaración aplicable:** R1; DAR 7.5; DAR 7.7; DAR 7.4.
- **Cronología del evento:** 1) Capacidad 2; A y B anexadas; B es la última. 2) B silencia al portador. 3) Cae la capacidad. 4) R1: B queda; A sale. 5) A sale con sus disparadas; B sigue silenciando.
- **Respuesta propuesta:** **La premisa «B sale por exceso» no se cumple si B es la última portada**: sale A. Si B saliera por **otra** causa, su salida **ya es irreversible**; al salir, el portador recupera habilidades y capacidad, pero **no se corrige la decisión inicial** ni se reanexa A. Se disparan las habilidades de **salida** de B (si su texto las tiene y no estaba silenciada) y las de **recuperación**, si alguna carta las observa. El nuevo estado no reabre el exceso: la capacidad recuperada no hace volver a A.
- **Interpretaciones alternativas:** Expulsar a la fuente del silencio por coherencia causal. No es la regla de R1.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre H01/B2.
- **¿Necesita consulta a juez?** Sí, solo si se quiere adoptar la variante causal.

---

#### MD-PA-H02 — Salir por anexo ilegal no es ser destruida [D]

- **¿Es posible con cartas reales?** Sí. #172 Garras de Demonio («Cuando salga del juego, tu oponente Bota cuatro cartas»); #141 Armadura Celestial («Cuando esta Arma salga del juego...»); #231 Espada del Orden («Cuando sea Destruida...»). La salida por anexo inválido puede producirse, por ejemplo, si el portador se convierte en Tótem (#180, #288) o si A pierde su requisito.
- **Cartas y textos exactos:** #172; #141; #231; #180; #288; #138.
- **Norma o aclaración aplicable:** R1; Glosario «Destruir»; C3-54 (fuente sin habilidad en la ventana de salida); C3-39A; C3-39B; B.5.
- **Cronología del evento:** 1) A queda sin portador válido. 2) Se envía al Cementerio del dueño: es **salida**, no destrucción. 3) Se prepara la disparada de salida. 4) Si A estaba silenciada en la ventana, no puede disparar.
- **Respuesta propuesta:** **Se genera «cuando esta Arma salga del juego» y no «cuando esta Arma sea destruida»**. Si A estaba **silenciada** en el momento reglamentario de la salida, **no dispara** su propia habilidad de salida (C3-54): no se crea retroactivamente por recuperar el texto en el Cementerio. **No se guarda información de un estado anterior** para inventar una disparada que la fuente no tenía habilitada; sí se conserva la identidad del último portador para una disparada válida (C3-39B).
- **Interpretaciones alternativas:** Tratar la salida al Cementerio como destrucción y disparar ambas. Choca con el Glosario y con B.5.
- **Confianza:** Seguro.
- **Naturaleza:** Regla oficial.
- **Impacto sobre criterios previos:** Ninguno; confirma C3-54 y B.5.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-H03 — Dos Armas invalidas con disparadas de salida [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético (dos Armas y capacidad).
- **Cartas y textos exactos:** Ninguna carta real con la combinación. `FIC-MDPA-H03-A` — Arma: «Cuando salga, el portador puede volver a portar dos Armas». `FIC-MDPA-H03-B` — Arma: «Cuando salga, el portador pierde todas sus habilidades».
- **Norma o aclaración aplicable:** R1; DAR 7.4 (orden de disparadas simultáneas: activo primero, luego oponente); C3-D4 (abierto: orden de varias disparadas de salida); C3-39A.
- **Cronología del evento:** 1) A y B se vuelven inválidas a la vez. 2) R1 las envía al Cementerio en el mismo chequeo. 3) Después se preparan y ordenan las disparadas de salida. 4) Resuelve primero el jugador activo y luego el oponente.
- **Respuesta propuesta:** **Ambas se mueven antes de procesar las disparadas**: la revisión de anexos no se intercala con las salidas. Luego se ordenan las disparadas conforme a 7.4. **Una de las salidas no puede evitar la otra**, porque la determinación ya se consumó; a lo sumo, una disparada posterior devuelve capacidad o concede habilidades, sin reanexar. Si las dos Armas pertenecen a controladores distintos, el orden de sus disparadas sigue 7.4; el orden exacto entre varias salidas de controladores distintos sigue abierto (C3-D4).
- **Interpretaciones alternativas:** Mover A, disparar, y solo después decidir sobre B. El Glosario describe una determinación plural única; además produciría resultados dependientes del orden de la lista.
- **Confianza:** Poco Seguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre H03/C3-D4.
- **¿Necesita consulta a juez?** Sí: C3-D4 está abierto.

---

#### MD-PA-H04 — La salida de Arma concede protección al antiguo portador [D]

- **¿Es posible con cartas reales?** Solo supuesto sintético: ninguna Arma real concede Indestructible al antiguo portador al salir. #141 devuelve el Arma a la mano; #172 hace botar al oponente; #231 y #235 devuelven o barajan.
- **Cartas y textos exactos:** Ninguna carta real con la concesión. `FIC-MDPA-H04` — Arma: «Cuando esta Arma salga del juego, el Aliado que la portaba gana Indestructible hasta el final del turno».
- **Norma o aclaración aplicable:** C3-39B (referencia al último portador legítimo); Glosario «Afectar» (solo cartas en juego, salvo indicación); C2-59; C2-P1; DAR 7.5.
- **Cronología del evento:** 1) A está anexada a B. 2) A sale. 3) La disparada identifica a B como último portador legítimo. 4) B está silenciado o cambió de controlador. 5) Se intenta conceder Indestructible.
- **Respuesta propuesta:** **Se identifica al último portador legítimo** (C3-39B), no a un `null`. **Puede recibir la concesión puntual aunque esté silenciado**: el silencio no impide ganar, solo borra la caja propia; la concesión es externa. **«No puede ganar habilidades» sí la bloquea** (C2-59). **Debe estar en juego** para recibirla (Glossario «Afectar»); si cambió de controlador, la recibe la carta, no un jugador. Si la concesión es una protección directa («no puede ser destruido»), C2-P1 permite aplicarla sin convertirla en una keyword.
- **Interpretaciones alternativas:** Negar la concesión por el silencio del portador. Confunde «no puede ganar» con «está silenciado».
- **Confianza:** Poco Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** **Precisión** sobre C3-39B.
- **¿Necesita consulta a juez?** Sí, por la combinación silencio + concesión puntual.

---

#### MD-PA-H05 — Capacidad y prevención en un mismo circuito de Armas [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético (requiere capacidad 2 y un Arma que proteja al portador).
- **Cartas y textos exactos:** Ninguna carta real. `FIC-MDPA-H05-A` — Arma: «El portador puede portar dos Armas y no puede perder habilidades». `FIC-MDPA-H05-B` — Arma: «Cuando entre en juego, A pierde sus habilidades».
- **Norma o aclaración aplicable:** DAR 7.4 (negativo); DAR 7.7 (solo bucles reales); R1; DAR 7.2.
- **Cronología del evento:** 1) A concede capacidad y protección. 2) B entra y silencia A. 3) Cesa la protección; el portador no pierde habilidades por ello (nadie se las quita), pero pierde la capacidad. 4) Capacidad 1. 5) R1: B, última portada, queda; A sale. 6) Al salir A, su protección ya no importa.
- **Respuesta propuesta:** **No hay dependencia circular autorreferente real**: B no necesita que A esté protegida para silenciarla, y la pérdida de capacidad no depende de una protección que B mismo conceda. Se aplica primero el silencio de B y después R1. **No hay bucle**: A sale, la protección desaparece con ella y nada reanexa. El orden normativo es el de 7.4 (negativo) y R1; solo si un efecto reanexara A se activaría 7.7.
- **Interpretaciones alternativas:** Suponer que la protección de A impide que B la silencie y que, por tanto, la capacidad nunca cae. La protección de A es contra **perder habilidades del portador**, no contra que A sea silenciada; si A protegiera también a las Armas, el caso sería otro y habría que leer el texto.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre H05.
- **¿Necesita consulta a juez?** Sí: la redacción exacta de la protección cambia el resultado.

---

#### MD-PA-H06 — Disparada anunciada y fuente silenciada antes de salir [D]

- **¿Es posible con cartas reales?** Sí. #287 Espada Divina («Cuando entra en juego o su portador ataque, Destruye...»), #141, #172 y un silencio (#138) permiten la secuencia.
- **Cartas y textos exactos:** #287; #141; #172; #138.
- **Norma o aclaración aplicable:** C3-50 (la disparada declarada sobrevive al silencio posterior); C3-54 (sin habilidad en la ventana de salida, no hay disparada de salida); DAR 7.3.
- **Cronología del evento:** 1) A dispara al atacar el portador; se declara. 2) Antes de resolver, A pierde habilidades. 3) La disparada declarada se resuelve (C3-50). 4) Luego A sale por invalidez del anexo. 5) Se evalúa la disparada de salida: A estaba silenciada en esa ventana → no se genera (C3-54).
- **Respuesta propuesta:** **La disparada ya generada y declarada se resuelve** aunque A se silencie después. **La disparada de salida no se genera** si A estaba silenciada en el momento reglamentario de la salida. La información que se conserva es la del evento ya declarado (objetivos, últimos portadores legítimos) y la identidad del último portador para la salida válida; **no** se inventa una habilitación retroactiva.
- **Interpretaciones alternativas:** Cancelar también la disparada ya declarada por el silencio. Contradice C3-50.
- **Confianza:** Seguro.
- **Naturaleza:** Deducción.
- **Impacto sobre criterios previos:** Ninguno; confirma C3-50 y C3-54.
- **¿Necesita consulta a juez?** No.

---

#### MD-PA-H07 — Cadena de revisión por pérdida de una fuente protectora [MD]

- **¿Es posible con cartas reales?** Parcialmente. La salida de un Arma que silencia o destruye a otra es representable con #141 (destruir el portador), #172 y #187; la capacidad 2 es sintética.
- **Cartas y textos exactos:** #141; #172; #187; #138; #224.
- **Norma o aclaración aplicable:** R1; DAR 7.4; DAR 7.7; C3-39A; C3-D4.
- **Cronología del evento:** 1) Se silencia al portador. 2) A queda inválida y sale. 3) La salida de A dispara y destruye o silencia a B. 4) B protegía al portador o concedía capacidad. 5) Se reevalúa el estado tras cada evento.
- **Respuesta propuesta:** **Cada cambio de estado abre una nueva revisión**: la salida de A puede invalidar a B, y la salida de B puede volver a invalidar otra Arma. Se procesa **hasta un punto fijo**, aplicando las salidas y después sus disparadas. **El riesgo de bucle** existe solo si alguna carta puede reanexarse o reentrar automáticamente; en ese caso se aplica DAR 7.7 (la última carta entrante no aplica la habilidad que genera el ciclo mientras las demás sigan en juego). Sin reentrada, la cascada termina.
- **Interpretaciones alternativas:** Hacer una sola pasada y dejar el estado parcialmente inválido. La regla de R1 dice «en algún momento», lo que obliga a reiterar hasta que no haya inválidos.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre H07 (la auditoría solo hace una pasada).
- **¿Necesita consulta a juez?** Sí: la cascada y el punto fijo no están regulados.

---

#### MD-PA-H08 — Máxima dependencia circular de capacidad, protección y silencio [MD]

- **¿Es posible con cartas reales?** Solo supuesto sintético (capacidad 2 + protección del portador por un Arma + supresión de esa Arma).
- **Cartas y textos exactos:** Ninguna carta real con la combinación. `FIC-MDPA-H08` — Aliado con capacidad 2 impresa; `FIC-MDPA-H08-A` — Arma: «El portador no puede perder habilidades»; `FIC-MDPA-H08-B` — Arma: «A pierde sus habilidades»; fuente externa que silencia al portador.
- **Norma o aclaración aplicable:** DAR 7.4; DAR 7.7; R1; R2; C2-60.
- **Cronología del evento:** 1) La capacidad viene de la caja impresa del Aliado. 2) A protege; B suprime a A. 3) Llega un silencio externo. 4) A ya está suprimida por B: no protege. 5) El silencio externo alcanza al portador: cae la capacidad. 6) Capacidad 1: sale la Arma más antigua. Si la que sale es B, cesa su supresión sobre A; si es A, B queda sin objetivo. 7) Si A sobrevive, recupera su protección, pero el silencio externo ya se resolvió.
- **Respuesta propuesta:** **No hay bucle**: la protección de A no se aplica porque A está suprimida por B; el silencio externo pasa; cae la capacidad y sale la Arma más antigua. Al salir esa Arma, si era B, A recupera su texto; si era A, B ya no tiene a quién suprimir. En ningún caso **la protección que vuelve deshace un silencio ya resuelto** (R7). La capacidad sigue en 1 mientras dure el silencio externo; al cesar, vuelve a 2, pero **la Arma que salió no regresa**. La regla que evita la circularidad es **7.4** (el negativo de B sobre A se aplica antes de contar la protección de A) y la **no retroactividad** de 7.5. Solo un ciclo de reentrada activaría 7.7.
- **Interpretaciones alternativas:** (i) Hacer que la protección de A se aplique «en el estado previo» y bloquee el silencio externo. Eso ignoraría que A está suprimida por B. (ii) Suponer que al volver A se recupera la capacidad y se reanexa la Arma salida. No hay reanexión.
- **Confianza:** Muy Inseguro.
- **Naturaleza:** Criterio provisional.
- **Impacto sobre criterios previos:** **Precisión** sobre H08.
- **¿Necesita consulta a juez?** Sí: es el caso más circular del lote y no tiene texto específico.

---

## 4. Cambios de motor propuestos

> Esta sección es **declarativa**: describe qué debería hacer el motor, no cómo programarlo. Ninguna propuesta se ha implementado. Cada `FIC-MDPA-…` es una carta ficticia de laboratorio, no una carta real. Las propuestas no autorizan a tocar `datos/`, `tests/` ni `myl/engine/`: son material para una decisión posterior.

### 4.1 Casos ya cubiertos — sin cambio

Los **19 casos con cobertura «Sí»** no requieren cambio de comportamiento: **A01, A10, B01, B02, B04, B06, C04, C08, D02, D05, D06, F02, F03, F05, G01, G02, G03, G07, H02**. En todos ellos la respuesta de la sección 3 coincide con lo que el motor ya hace, o la diferencia es solo de precisión documental. **Sin cambio.**

### 4.2 Casos No/Parcial — 47 propuestas

| Caso | Cobertura | Conducta declarativa esperada | Carta ficticia de prueba | Riesgo o regresión que evita |
|---|---|---|---|---|
| A02 | Parcial | Al caer la capacidad, conservar la última Arma **portada** y enviar las anteriores al Cementerio de su dueño en **una sola determinación**; una disparada de salida que devuelva capacidad **no reanexa**. | `FIC-MDPA-A02` | Evita que la fuente del silencio se autoexpulse «por coherencia» y que una segunda pasada revierta la salida. |
| A03 | Parcial | Calcular la capacidad **después** de aplicar el silencio del Arma; ordenar por **anexión real**, no por el vector ni por el orden de resolución; conservar la última aunque esté silenciada. | `FIC-MDPA-A03` | Evita conservar la Arma equivocada cuando la capacidad viene de un Arma silenciada. |
| A04 | No | Al **jugar** un Arma, validar con la capacidad vigente **antes** de anexar y no computar la continua de la propia Arma entrante. Al **poner en juego**, aplicar la continua desde la entrada y luego validar. | `FIC-MDPA-A04` | Evita la autohabilitación en el Paso A y permite la ruta legítima de puesta en juego. |
| A05 | No | Soportar una exclusión declarativa «esta Arma no cuenta para el límite»; al perderla, recomputar el límite y aplicar la regla de última portada. Si no hay carta real que lo exija, **no crear la primitiva**. | `FIC-MDPA-A05` | Evita un contador de capacidad que ignore exclusiones y una salida por orden incidental. |
| A06 | No | Igual que A05, más: al cesar el silencio de la Arma excluida, **no reanexar** la que salió. | `FIC-MDPA-A06` | Evita la reanexión automática y el doble cómputo. |
| A07 | Parcial | Cuando un efecto anexa dos Armas a la vez, fijar un **orden de entrada** (controlador del efecto; activo antes que oponente) y conservar la última de ese orden. No abrir una elección de cupo si la regla ya lo determina. | `FIC-MDPA-A07` | Evita el empate y la elección arbitraria de cupo. |
| A08 | Parcial | Usar **«última portada»** (orden de anexión), no «última jugada», para el desempate. | `FIC-MDPA-A08` | Evita conservar la Arma equivocada cuando una se puso en juego sin ser jugada. |
| A09 | Parcial | Permitir capacidad «sin límite» como valor declarativo; al perderla, recortar a **1** en una sola determinación y **no intercalar** disparadas. | `FIC-MDPA-A09` | Evita retiradas una a una y reacciones que salven sobrantes. |
| B03 | Parcial | No deduplicar keywords: conservar la **procedencia por fuente** y evaluar la keyword como existente si **alguna** fuente válida la concede. | `FIC-MDPA-B03` | Evita que silenciar una fuente borre la keyword aunque otra la conceda. |
| B05 | Parcial | Acumular silencios con duraciones independientes; recuperar solo al cesar **el último**; recalcular capacidad en el punto de cese. | `FIC-MDPA-B05` | Evita recuperar habilidades con un silencio aún activo y evita no revisar la capacidad. |
| B07 | Parcial | Modelar «entra sin habilidad» como **caja propia vacía**, no como «no puede ganar»; permitir concesiones externas y +Fuerza; restaurar la caja al cesar. | `FIC-MDPA-B07` | Evita la inconsistencia actual: bloquea keywords pero no Fuerza, y no hay flujo de anexión al entrar. |
| B08 | Parcial | Distinguir una instrucción **simultánea** (evaluar con el estado previo) de una **secuencia con «luego»** (aplicar por pasos). | `FIC-MDPA-B08` | Evita tratar todo «y» como atómico y evita que un silencio «simultáneo» abra pasos intermedios. |
| C01 | Parcial | Aplicar la restricción de pérdida como **negativa y prevalente**, incluso si la misma fuente ordena la pérdida. | `FIC-MDPA-C01` | Evita que el orden de las cláusulas de una misma carta decida el resultado. |
| C02 | Parcial | La protección **continua** prevalece sin importar antigüedad ni controlador; una **prevención puntual** solo actúa en su ventana y no frena una continua. | `FIC-MDPA-C02` | Evita aplicar timestamp donde hay negativo y evita que una prevención puntual frene una continua. |
| C03 | Parcial | Resolver en el **orden escrito**; «simultáneo» con el estado previo; no revertir una pérdida ya prevenida. | `FIC-MDPA-C03` | Evita proteger retroactivamente después de silenciar la fuente. |
| C05 | Parcial | Distinguir **autoprotección impresa** (puede ampararse) de **protección externa** (cesa si la fuente se silencia). | `FIC-MDPA-C05` | Evita que un Arma silenciada siga protegiendo y que una protección impresa se apague a sí misma. |
| C06 | Parcial | Separar «no ganar» de «no perder»; **no bloquear +Fuerza**; bloquear solo concesiones **nuevas**; conservar la capacidad **ya concedida**. | `FIC-MDPA-C06` | Evita borrar impresas o congelar la Fuerza por una cláusula que solo impide ganar. |
| C07 | Parcial | Medir «oponente» desde el **controlador del portador**; verificar la protección **al aplicar el efecto**, no solo al elegir objetivo. | `FIC-MDPA-C07` | Evita medir desde el dueño del Arma y evita proteger a otros Aliados por alcance demasiado amplio. |
| D01 | Parcial | Crear un evento de **portación/anexión** y resolverlo **después** de aplicar las continuas de la carta entrante; la disparada del portador ya silenciado no se genera. | `FIC-MDPA-D01` | Evita disparar para cualquier Arma entrante (hoy dispara a los dos Aliados) y evita el orden inverso. |
| D03 | Parcial | Al reanudar una activada pagada, **no cancelarla** por silencio posterior; resolver en medida de lo posible si la fuente ya no está anexada. | `FIC-MDPA-D03` | Evita que el silencio cancele una habilidad ya usada y evita resolver con una fuente colgada. |
| D04 | Parcial | Recalcular Fuerza y keywords **en vivo** durante la Guerra de Talismanes; aplicar la salida por capacidad como chequeo **sin ventana**; arrastrar Armas si el portador muere. | `FIC-MDPA-D04` | Evita fijar la Fuerza al declarar y evita Armas colgadas o daño calculado con bonos ya perdidos. |
| D07 | Parcial | Revalidar Armas **al vencer** una capacidad temporal, sin esperar a la siguiente acción. | `FIC-MDPA-D07` | Evita Armas sobrantes anexadas tras la expiración. |
| D08 | Parcial | No intercalar disparadas de salida antes de terminar la determinación; **no revertir** salidas. | `FIC-MDPA-D08` | Evita que una disparada salve a la segunda Arma y evita reabrir una salida consumada. |
| E01 | Parcial | Sin elección de jugador; **destino por dueño**; salida procesada por el controlador del portador. | `FIC-MDPA-E01` | Evita elección de cupo y destino por controlador. |
| E02 | Parcial | No revalidar por el cambio de control **salvo** que la capacidad dependa del controlador; revalidar tras el silencio. | `FIC-MDPA-E02` | Evita duplicar salidas y evita ignorar una capacidad ligada al controlador. |
| E03 | Parcial | Medir «oponente» desde el controlador del portador; **impedir** estados con un Arma controlada por un tercero mientras está anexada. | `FIC-MDPA-E03` | Evita una disociación dueño/controlador que DAR 3.2 no permite. |
| E04 | No | Soportar o **rechazar declarativamente** requisitos de portador por identidad de controlador; revisión **conjunta**, no por pasos. | `FIC-MDPA-E04` | Evita aceptar una clave inexistente y fallar cerrado sin explicación. |
| E05 | Parcial | Aplicar «luego» por pasos; sin «luego», resolver la unidad y revisar al final; desempate por **orden de portación**. | `FIC-MDPA-E05` | Evita revalidar entre instrucciones sin base y evita atribuir el empate a un jugador. |
| E06 | Parcial | Prohibición de cambio de control como **restricción negativa**; cesa al silenciar la fuente; si es simultáneo, prevalece. | `FIC-MDPA-E06` | Evita que el silencio no levante la prohibición o que la prohibición sobreviva a su fuente. |
| E07 | Parcial | Al devolver el control, **no reanexar**; registrar los eventos de control y de salida. | `FIC-MDPA-E07` | Evita resucitar Armas desde el Cementerio al recuperar el control. |
| E08 | Parcial | Leer «tus» desde el **controlador efectivo**; si el Arma no puede cambiar de controlador estando anexada, rechazar el supuesto y mantener la zona correcta. | `FIC-MDPA-E08` | Evita congelar el alcance y deja el Arma en la zona equivocada. |
| F01 | Parcial | Al convertir un Arma en Aliado, **romper la anexión sin Cementerio**; descontarla del conteo; no reanexar al revertir. | `FIC-MDPA-F01` | Evita mantener un anexo colgado y el doble cómputo de capacidad. |
| F04 | Parcial | Al convertir un Arma en Tótem, **romper la anexión sin Cementerio**; «el portador» queda sin referente; no reanexar. | `FIC-MDPA-F04` | Evita un Tótem anexado concediendo capacidad y un anexo que ya no es Arma. |
| F06 | Parcial | Leer los requisitos de portador desde la **caja efectiva** (silenciable) para las condiciones **categóricas**; mantener el umbral de Fuerza como **inicial**. | `FIC-MDPA-F06` | Evita que un requisito silenciado siga expulsando Armas. |
| F07 | Parcial | La conversión «sin habilidad» **no consulta** la protección contra pérdida; sí vacía la caja; las concesiones externas siguen. | `FIC-MDPA-F07` | Evita dos fuentes de verdad (silencio frente a conversión) y evita bloquear una conversión con una protección que no le corresponde. |
| F08 | Parcial | Aplicar vencimientos como **lote** y una sola revisión; **sin reanexión**. | `FIC-MDPA-F08` | Evita ordenar vencimientos por jugador y evita reanexar por el retorno del tipo. |
| G04 | Parcial | Reevaluar condiciones **raciales** de forma continua; distinguirlas del umbral de Fuerza. | `FIC-MDPA-G04` | Evita extender la regla de comprobación inicial a la raza. |
| G05 | Parcial | Evaluar requisitos mutuos **hasta punto fijo**; cascada sin bucle. | `FIC-MDPA-G05` | Evita una sola pasada que deje un estado inválido. |
| G06 | No | Distinguir **recomputación** de Fuerza de **modificación por efecto**; no congelar la Fuerza al perder un bono. | `FIC-MDPA-G06` | Evita tratar la pérdida de un bono como una modificación impedida. |
| G08 | No | Igual que F06 para «solo puede ser portada por…»; reexaminar al recuperar el texto. | `FIC-MDPA-G08` | Evita que el requisito silenciado siga aplicándose. |
| H01 | Parcial | No corregir la determinación inicial; **no reanexar**; disparar salida y recuperación. | `FIC-MDPA-H01` | Evita revertir una salida por causalidad. |
| H03 | Parcial | Mover **todas** las inválidas antes de disparar; orden 7.4. | `FIC-MDPA-H03` | Evita que una salida rescate a otra. |
| H04 | Parcial | Resolver «portador» al **último legítimo**; permitir la concesión pese al silencio; bloquear con «no ganar». | `FIC-MDPA-H04` | Evita conceder a `null` o negar la concesión por el silencio. |
| H05 | Parcial | No crear dependencia circular: aplicar el silencio de B y **luego** la capacidad; sin bucle. | `FIC-MDPA-H05` | Evita que la protección de A bloquee su propia supresión. |
| H06 | Parcial | Conservar la disparada **declarada**; suprimir la de **salida** si la fuente estaba silenciada. | `FIC-MDPA-H06` | Evita cancelar por silencio posterior o inventar una salida. |
| H07 | Parcial | Iterar **estado → salidas → disparadas** hasta punto fijo; guarda de reentrada. | `FIC-MDPA-H07` | Evita cascada incompleta o bucle. |
| H08 | Parcial | Orden: negativo de B sobre A → silencio externo → capacidad → salida; **no retroactividad**. | `FIC-MDPA-H08` | Evita una prioridad circular entre protección y capacidad. |

### 4.3 Notas de implementación declarativa

1. **No crear primitivas para cartas que no existen** (A05, A06, E04, G06). Si el catálogo no las exige, la propuesta es documental y debe quedar fuera de `datos/`.
2. **Separar siempre dueño, controlador y portador.** Es la fuente de la mitad de los errores de E01–E08.
3. **El chequeo de capacidad es de estado, no una acción.** No abre ventana de prioridad ni se somete a APNAP (D07, H03, H07).
4. **La salida por anexo inválido no es destrucción.** Debe emitir «sale», no «destruida» (C08, H02, B.5).
5. **La última Arma portada, no la última jugada** (A08). Es la precisión con mayor impacto práctico.
6. **La protección se evalúa por objetivo y en el momento de aplicar el efecto**, no solo al elegir el objetivo (C07).
7. **«No ganar» no borra lo ya concedido ni toca Fuerza** (C06).
8. **«No utilizar» no apaga continuas ni disparadas** (B06, AMB-155).
9. **Lo convertido «sin habilidad» no es una pérdida** (F07, C2-60).
10. **Los requisitos categóricos son silenciables; el umbral de Fuerza es inicial** (F06, G08, R11). Es la distinción más delicada del lote.

---

## 5. Anexo de contradicciones y vacíos

### 5.1 Casos Muy Inseguros (14)

| Caso | Motivo | Recomendación |
|---|---|---|
| **A05** | No existe en el DAR la operación «no cuenta para el límite»; no hay carta real. | **Dejar fuera** de la implementación. Si se implementa, hacerlo como criterio provisional explícito y con `FIC-MDPA-A05`. |
| **A06** | Misma carencia que A05; añade la reacción al fin del silencio. | **Dejar fuera** o implementar solo si A05 se aprueba. |
| **A07** | Simultaneidad de anexión sin regla de orden. | **Criterio provisional** (orden del controlador del efecto), marcado como tal. No presentarlo como oficial. |
| **E03** | La premisa contradice DAR 3.2 (dueño/controlador del Arma). | **Corregir la premisa** antes de implementar. No crear un estado con el Arma controlada por un tercero mientras está anexada. |
| **E04** | Requisito de portador por identidad de controlador inexistente en el DAR. | **Dejar fuera**; si el catálogo futuro lo exige, abrir una consulta específica. |
| **E05** | Orden de instrucciones de una misma resolución (control + silencio) no regulado. | **Criterio provisional**: «luego» separa; sin «luego», unidad. |
| **E08** | Premisa inalcanzable mientras el Arma esté anexada; «tus» y zona del Arma. | **Dejar fuera** hasta aclarar si el Arma puede cambiar de controlador en Apoyo. |
| **F07** | C2-D4 abierto: conversión sin habilidad + protección. | **Criterio provisional** alineado con C2-60 y con el criterio del usuario 2026-11-07. |
| **G04** | No hay Arma que conceda raza; la continuidad de la condición racial es una decisión. | **Criterio provisional**; no implementar sin carta real. |
| **G05** | Circularidad de requisitos mutuos. | **Criterio provisional** de punto fijo; no presentarlo como oficial. |
| **G06** | No existe el verbo «la Fuerza no puede modificarse». | **Dejar fuera**; es una primitiva inventada. |
| **H05** | Circuito capacidad/protección/silencio con redacción ambigua. | **Criterio provisional** condicionado al texto exacto de la protección. |
| **H07** | Cascada de salidas sin orden regulado. | **Criterio provisional** de punto fijo con guarda de reentrada. |
| **H08** | Máxima circularidad; depende de la redacción de la protección. | **Criterio provisional**; no implementar hasta fijar A07/A08 y C01/C02. |

**Total Muy Inseguro: 14.** De ellos, **4 son Vacío** (A05, A06, E04, G06) y **10 son Provisional** (A07, E03, E05, E08, F07, G04, G05, H05, H07, H08).

### 5.2 Puntos de detención (precisión o contradicción con criterios previos)

Estos puntos **no deben implementarse sin una decisión explícita**, aunque la respuesta reglamentaria sea clara:

1. **A07/A08 frente a B2.** El criterio B2 dice «permanece la última Arma **jugada**»; el DAR dice «la última Arma **portada**». La diferencia tiene efecto práctico cuando un Arma se **pone en juego** sin ser jugada (A08) y cuando dos se anexan a la vez (A07). **Recomendación: detenerse** y obtener validación del arquitecto antes de cambiar el criterio B2. No es una contradicción de resultado en los casos ya cerrados, pero sí una precisión con consecuencias.
2. **A10 y #051 Sariel.** Sostener que una prohibición de portar Armas desaloja las Armas ya anexadas afecta a una carta real. La lectura alternativa (solo prohíbe nuevas anexiones) es defendible. **Recomendación: detenerse** y consultar a juez antes de tocar el comportamiento de #051.
3. **C03/C07 y la atomicidad.** La respuesta depende de si una redacción es «simultánea» o «y luego». C4-D1 sigue abierto. **Recomendación:** implementar solo la parte literal («luego» secuencial; «simultáneo» con estado previo) y dejar el resto como provisional.
4. **E03 y C1-55/C1-56.** La premisa mezcla dueño y controlador. **Recomendación: detenerse** y corregir el escenario antes de extraer una regla.
5. **F01/F04 y la auditoría.** La auditoría describe que la anexión «sobrevive» a la conversión; este documento concluye que **no debería**. No es una contradicción con un criterio aceptado A/B/C, pero sí con el estado técnico. **Recomendación: detenerse** y decidir si se corrige el motor o se documenta la desviación.
6. **F06/G08 y #170 Daga del Bandido.** Sostener que el requisito impreso se pierde con el silencio afecta a una carta real y contradice la práctica actual (requisitos leídos como datos estáticos). **Recomendación: detenerse** y consultar a juez.
7. **G02/G03 y los «requisitos continuos».** La respuesta se apoya en la aclaración oficial de B1 (Fuerza inicial). Si el motor aplica `requisitos_portador_continuos` a umbrales de Fuerza sin texto continuo, habrá una divergencia. **Recomendación:** revisar los datos de las cartas antes de cambiar nada; no es una contradicción de la regla, sino de la clasificación del dato.
8. **H07 y la pasada única.** La regla exige punto fijo; la auditoría describe una sola pasada. **Recomendación:** tratar como mejora de mecanismo, no como cambio de regla, y probar la cascada con `FIC-MDPA-H07`.

### 5.3 Vacíos del DAR identificados

| Vacío | Casos | Estado |
|---|---|---|
| «Arma que no cuenta para el límite» | A05, A06 | Sin texto oficial. No implementar. |
| Orden de anexión simultánea | A07 | Sin texto. Provisional. |
| Requisito de portador por identidad de controlador | E04 | Sin texto. No implementar. |
| «La Fuerza no puede modificarse» | G06 | Sin texto. No implementar. |
| Atomicidad de «y» frente a «y luego» | B08, D05, C03 | C4-D1 abierto. Provisional. |
| Orden de varias disparadas de salida | H03 | C3-D4 abierto. Provisional. |
| Orden de vencimientos simultáneos | F08 | Sin texto. Provisional. |
| Evento de portación/anexión | D01 | Sin definición temporal propia. Provisional. |
| Conversión «sin habilidad» + protección | F07 | C2-D4 abierto. Provisional. |
| Requisitos mutuos (circularidad) | G05, H05, H07, H08 | Sin texto. Provisional con punto fijo. |

### 5.4 Qué se puede implementar como provisional y qué conviene dejar fuera

- **Implementables como provisional, con `FIC-MDPA` y sin tocar cartas reales:** A07, B07, B08, E05, F07, F08, G05, H03, H05, H07, H08 (H08 solo después de fijar A07/A08 y C01/C02).
- **Implementables solo después de una decisión explícita:** A08 (precisión B2), A09, D01, F01, F04, F06, G04, G08, C01, C05, C07.
- **No implementar:** A05, A06, E04, E08, G06.
- **Corregir la premisa antes de responder:** E03.

---

## 6. Cierre

1. **Casos respondidos:** los **66** (A01–A10, B01–B08, C01–C08, D01–D08, E01–E08, F01–F08, G01–G08, H01–H08).
2. **Distribución de confianza:** **22 Seguro**, **30 Poco Seguro**, **14 Muy Inseguro**.
3. **Distribución de naturaleza:** **11 Oficial**, **35 Deducción**, **16 Provisional**, **4 Vacío**.
4. **Cobertura del motor respetada:** se usó la auditoría solo para clasificar (19 Sí / 41 Parcial / 6 No) y para saber qué falta; **no** se usó como prueba reglamentaria.
5. **Fuentes citadas:** DAR Imperio abril 2026 (`docs/dar/`), aclaraciones A/B y criterios C, compendio y dictámenes del especialista, y antecedentes de cierre solo como contexto.
6. **Cartas ficticias:** todas las `FIC-MDPA-…` son ficción de laboratorio. **No** se ha inventado ninguna carta real ni número de carta. Cuando no hay carta real con ese texto, se dijo expresamente.
7. **Confirmación de alcance:** **no se modificó el motor, ni los tests, ni el catálogo, ni ningún documento compartido.** El único archivo creado es este documento de respuesta. **No se hizo ningún commit.**
8. **Recomendación final:** llevar a decisión explícita los ocho puntos de 5.2, en especial **A08 (última portada)** y **A10 (#051)**, antes de cualquier implementación. Los 14 casos Muy Inseguros no deben presentarse como sentencias oficiales.

---

*Fin del documento.*

