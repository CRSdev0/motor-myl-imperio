# 02 — Decisiones de diseño

Cada decisión dice **qué** se decidió y **por qué**. La parte del "por qué" es la
que no está en el código y la que se pierde. Las decisiones marcadas con ⚠️
corrigieron un error anterior.

---

## D1 — Un Oro nunca se juega, se pone en juego

**Decisión.** Poner un Oro de la mano en la Reserva es la primera acción del turno
de Vigilia, y es una acción propia (`CERRAR_VENTANA_ORO`). `_jugar_carta` rechaza
los Oros con un error explícito.

**Por qué.** El DAR lo dice en el glosario, pero hay una consecuencia que no es
obvia: **su "cuando entra en juego" dispara al ponerlo, no al jugarlo**, y esa es
una vía de entrada completamente distinta de la de un Aliado. Tetramorfo (#212) y
Libro de Enoc (#045) son Oros con ETB, y si el ETB viviera dentro de
`_jugar_carta` no dispararían nunca.

Por eso existe `_registrar_y_disparar_etb()`: **un único punto** por el que pasa
el ETB, usado tanto por `_jugar_carta` como por `_poner_oro`.

---

## D2 — "Indestructible" y "Indesterrable" son distintas ⚠️

**Decisión.** Dos keywords separados: `KW_INDESTRUCTIBLE` protege del
Cementerio, `KW_INDESTERRABLE` protege del Destierro. Nunca se mapean entre sí.

**Por qué.** El error original: el método `es_indesterrable()` comprobaba el flag
de *Indestructible*. El nombre mentía, el flag nunca se asignaba, y la cláusula
**estaba muerta**: cartas que debían ser indestructibles no lo eran, y cartas que
debían ser desterrables entraban en el Cementerio. Estuvo así toda la fase 7a.

El método se renombró a `es_indestructible()` y se dejó `es_indesterrable()` con su
flag propio. Los tests de mutación comprueban que el nombre correcto está en el
código, precisamente porque el nombre mentiro fue el bug.

---

## D3 — "Una vez por turno" es por instancia, y se reinicia al cambiar de zona

**Decisión.** El contador vive en `CardInst.habilidades_usadas`, y
`GameState.mover` lo limpia al cambiar de zona.

**Por qué.** Glosario, "Copia": *"al cambiar de zona se considera una copia
distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese
mismo turno"*. Sin limpiar, una carta que sube a la mano y vuelve a entrar
perdería su habilidad el resto del turno, que es incorrecto.

---

## ⚠️ D4 — "prohibe activar" NO es "prohíbe disparar"

**Decisión.** `Restriccion` lleva un campo `prohibe` con dos valores: `"activar"`
o `"disparar"`. Se comprueba en dos sitios distintos: `puede_activar_habilidad()`
para el primero, y el despacho `_disparar` para el segundo.

**Por qué.** Este fue el error más caro de los recientes. El dictamen 02 (D11.1)
dijo que El Bandido Egipcio (#127) silenciaba a los Oros, y se implementó como
"no disparan sus habilidades". **La transcripción de la carta dice otra cosa**:

> "Los jugadores **no pueden activar** habilidades de Oros que controlan."

Son dos reglas distintas. Con la lectura equivocada, el Bandido —un Aliado de
coste 1— silenciaba los ETB de **los 14 Oros con ETB del pool**, entre ellos
#224 Abu Simbel, cuyo ETB es *"cada jugador gana el control de todas las cartas de
las que sea dueño"*. Eso no lo dice ninguna carta.

El error vino de la base de datos, que tenía el texto equivocado. Al corregirlo
contra la imagen, la restricción pasó a prohibitir **activar**, y el campo
`prohibe` se volvió imprescindible.

---

## D5 — Las continuas se consultan al instante, no se recalculan

**Decisión.** `continuas.py` no guarda ningún estado. Cada vez que se necesita un
valor, se recalcula desde las cartas en juego. `fuerza_efectiva()` suma ahí.

**Por qué.** El DAR lo dice literalmente (Glosario "Fuerza",
`08_glosario.md:268-272`):

> *"se considera como 'Fuerza' de un Aliado en juego, **la suma de su Fuerza base
> […] y los modificadores de Fuerza** […] Esta suma total representa la Fuerza
> del Aliado en juego **y es la referencia** para resolver efectos"*

Y DAR 7.2 dice que las continuas *"comienzan a funcionar desde que la carta entra
en juego, incluso antes de que se disparen las habilidades de entrada"*.

Las dos frases dictan la arquitectura: **no hay paso de recálculo**. Un motor con
"refresh" se desincroniza en cuanto una carta entra o sale de juego en un sitio
que nadie refrescó, y el error aparece tres turnos después, cuando ya no se sabe
de dónde vino. Con cálculo bajo demanda no hay estado que pueda desincronizarse.

Consecuencia concreta: si un Oro Azi entra en juego a mitad de la resolución de un
efecto, la Fuerza de Dagon ya cuenta ese Oro para la siguiente instrucción de ese
mismo efecto.

---

## D6 — La suma de modificadores es conmutativa

**Decisión.** Varias fuentes de +1 suman +2. Nunca "el mayor valor", nunca "el
último aplicado".

**Por qué.** Glosario "Fuerza" (el mismo pasaje): *"la suma de su Fuerza base y los
modificadores de Fuerza, ya sean positivos o negativos"*. Dos Tronos del Dragón
dan +2 a tus Aliados. `test_continuas.py` lo comprueba con dos copias de la misma
carta en juego.

---

## ⚠️ D7 — "Tus Aliados" = los que controlas, no los que te pertenecen

**Decisión.** `auras_que_afectan()` filtra por `inst.controller`.

**Por qué.** El glosario es explícito: *"Las cartas en Zonas dentro del juego
tienen un controlador, que es el jugador dueño de esa Zona"*. Un Aliado tuyo en la
Línea de Defensa del rival lo controla **el rival**, no tú. Un aura de "tus Aliados
ganan 1 de Fuerza" no le aplica.

Y un ámbito aparte: **D7b — `solo_fuente`**. Dagon dice *"**Gana** 2 de Fuerza por
cada Oro Azi"*, no "tus Aliados". Son dos alcances distintos, y tratar el segundo
como el primero inflaría la Fuerza de todo el mazo con un efecto que solo se
refiere a la propia carta.

---

## ⚠️ D8 — Un filtro de raza se define en UN solo sitio

**Decisión.** `filtros.razas_de(d)` es la definición de qué es Azi, y `de_raza()`
está implementado en términos de ella.

**Por qué.** El error original: `de_raza()` miraba `raza_slug` y `texto_flags` por
su cuenta, y otro consumidor hacía lo mismo con su propia lógica. Dos definiciones
de la misma cosa que pueden discrepar, y Dagon sería Azi para su ETB y no lo sería
para su propia Fuerza — un fallo invisible, porque "ganar Fuerza" siempre parece
una mejora.

Se añadió además `RAZA_ADQUIRIDA`, porque **Azi, Bandido y Titán no son razas
impresas**: son keywords de texto. Un filtro que mirara solo el icono no
encontraría nada, que es exactamente lo que pasaba.

---

## ✅ D9 — Buscar en un Castillo lo baraja siempre, y la elección es del controlador

**Decisión.** `buscar_castillo()` baraja el Castillo en un `finally`, se encuentre
o no. Y si hay **más candidatas válidas de las que el efecto pide**, no coge las
primeras: **pregunta**. La elección es una acción legal (`ELEGIR_CARTAS`) y el turno
se para hasta que se conteste.

**Por qué.** Glosario "Buscar": *"Siempre que se busque una carta en un Castillo,
ese Castillo debe ser barajado posteriormente, **se haya encontrado o no** el objeto
de búsqueda"*, y *"Siempre que se busque una carta, esta va a la mano del
**controlador** del efecto"*.

**Cómo se resolvió.** Este punto estuvo mucho tiempo marcado como pendiente (§D9
abajo, histórico). La solución fue hacer que un efecto pueda **suspenderse**: el
paso devuelve una `EleccionPendiente` con los pasos que faltan, `aplicar_programa`
para ahí, y al elegir el motor ejecuta el resto. Dos detalles que costaron:

- Con una sola candidata válida **no** se pregunta. Preguntar cuando no hay nada
  entre lo que elegir convierte cada búsqueda en un turno de más.
- Las candidatas se capturan **antes** de barajar, así que al reanudar se busca
  por uid y no se barreja otra vez.

---

## 📜 D9-histórico — el default automático que se quitó

> Lo que decía este documento antes de implementar las elecciones, y por qué ya no
> vale: *"si no se pasa `seleccion`, coge las primeras válidas y lo registra en el
> log como elección automática. Honestidad: la selección automática **no es lo que
> dice el DAR**. Es un default declarado, y por eso se registra."*
>
> Estar escrito en el log no lo convertía en una decisión del jugador: no existía
> ninguna acción legal con la que elegir otra cosa, así que "el motor se llevó el
> primero" era indistinguible de "el jugador eligió el primero". Registrado, sí;
> respetado, no. Las dos mitades del D9 (barajar siempre, elegir) están ahora
> implementadas de verdad.

---

## ⚠️ D10 — Completitud de una carta: ETB y carta son cosas distintas

**Decisión.** El JSON de programas tiene dos campos: `completo` (el ETB está bien)
y `completo_carta` (la carta entera). El log propaga **los dos**.

**Por qué.** Se marcó `completo: true` a Tetramorfo teniendo una activada sin
implementar, y el log solo decía "completo". Un único campo hacía que una carta a
medio hacer pareciese terminada, y las métricas de playtest se apoyaban en ese dato
falso.

**Estado actual (29-09-2026).** El JSON tiene 20 entradas de carta, 17 con un
campo `programa` no vacío. **Dagon #073 es la única con `completo_carta: true`**;
las otras 19 no están completas como carta. `completo` califica el bloque
programado, no la carta entera: hay ETB completos y parciales. #121 Tanin tiene
conectado su ETB de `repartir`, pero Exhumar y sus otras cláusulas siguen
pendientes. #025 Trono del Cielo ya tiene completo el ETB de Mirar, pero sigue
parcial por la cláusula que lo hace contar como dos Oros al pagar una carta.
#046, #064 y #285 conectan las cláusulas de Mirar/Barajar cubiertas en esta
etapa, pero conservan otras habilidades pendientes. Hay que consultar el
`pendiente` de cada entrada en `datos/programas/*.json` antes de declarar una
carta lista.

Las continuas de Dagon **ya no son inertes**: hay tres Oros del arquetipo Azi
(#151, #152, #175), así que cuenta de verdad. La afirmación anterior —"ningún Oro
del pool es Azi"— era consecuencia de la premisa revocada del dictamen 02
(D10.2), no de un defecto del código.

---

## D11 — Un verbo desconocido se ignora, una condición desconocida no

**Decisión, dos mitades, y la diferencia importa.**

- Un **efecto** desconocido en el JSON se ignora en silencio. El programa se marca
  como incompleto, pero el motor puede ejecutar la parte que sí sabe.
- Una **condición** desconocida desactiva el aura y se registra en el log.

**Por qué.** Asumir que una condición desconocida es cierta fabricaría un efecto
que la carta no tiene: un fallo invisible que solo se ve en el balance. Ignorar un
efecto desconocido, en cambio, solo cuesta funcionalidad.

---

## ⚠️ D13 — El log guarda copias defensivas

**Decisión.** `EventLog.add()` copia los datos al registrar el evento, y las
proyecciones públicas o de jugador copian profundamente sus datos anidados al
leerlos. La traza cruda sigue disponible como herramienta interna de auditoría.

**Por qué.** El log se citaba como prueba después de que los hechos fueran
mutados. Un log retroactivo no vale como evidencia de nada, y una vista entregada
a un consumidor tampoco debe poder reescribir el historial ni otra vista.

---

## D14 — Las ambigüedades van al especialista, no al sentido común

**Decisión.** Ante una duda de reglas: consulta escrita al especialista de reglas
(`docs/dar/CONSULTA_*.md`), con las preguntas numeradas, el texto verbatim de las
cartas implicadas y **un caso de prueba por respuesta**.

**Por qué.** El prompt de consulta incluye la instrucción de responder
`NO DETERMINADO POR EL DAR` antes que una interpretación plausible. Y con razón:
cuando el especialista dio D7.2 (el alcance de "mientras atacan" en el Trono del
Dragón) como `NO DETERMINADO`, el default conservador quedó **declarado en los
datos y en un test**. El valor por defecto más conservador que pueda implementarse
sin inventar reglas es utilizable; uno silencioso, no.

---

## ⚠️ D15 — "Este tipo de restriction" se aplica a todos, salvo que diga lo contrario

**Decisión, y esta la puso el usuario, no yo:** si el texto de una carta no lleva
el calificador "oponentes", el efecto afecta a **todos**, en juego, de los dos
jugadores.

**Por qué.** Precedente en el propio pool: **Ragnarok (#198)** dice *"Baraja
todos los Aliados **en juego**"* a secas, mientras que **Semyazza (#031)** dice
*"Los Aliados **oponentes** pierden 2 de Fuerza"* cuando quiere limitarse al rival.
Si el texto no lo dice, es a todos.

**Y el aviso que viene con esta decisión:** no se ajusta el diseño por equilibrio.
Yo objeté que un Aliado de coste 1 silenciando 14 Oros *"no parece sensato"*, y
el usuario respondió que el juego tiene cartas deliberadamente desproporcionadas
y que el motor no tiene ese negocio. Tenía razón, y el motivo es de método, no de
opinión: si el motor "corrige" una carta, nadie puede distinguir después un efecto
del texto de un efecto que puso el programador.

---

## D16 — Los Escudos de Daño solo cortan y van al Destierro por daño, no por coste

**Decisión.** La interrupción y desvío a Destierro de los Escudos de Daño (#089 Abraham,
#194 Fantasma del Puente, #233 Miguel Grau, #281 Diadema Celestial) solo se dispara
cuando la carta sale del Castillo por daño (`es_dano=True`, tanto en combate como por
efectos directos). Si una de estas cartas sale del tope para pagar un coste de Botar
(ej. Azazel #133), va al Cementerio y el coste se cobra completo.

**Por qué.** El texto impreso de las cuatro cartas exige explícitamente la condición
*"por daño"*. En el DAR, pagar cartas del Castillo como coste de activación o alternativo
es una deducción voluntaria de recursos, no daño recibido. Tratar el pago de coste como daño
habría permitido que un jugador esquivara sus propios costes y destruyera la economía de jugadas.

---

## D17 — En «cada jugador Bota/Roba», la derrota del primero corta el efecto de inmediato

**Decisión.** Cuando un efecto afecta a ambos jugadores (`cada_jugador`), se resuelve
de forma estrictamente secuencial comenzando por el jugador del turno activo. Si el primer
jugador vacía su Castillo, la partida finaliza en ese instante exacto (`st.ganador is not None`)
y el bucle se corta (`break`), impidiendo que el rival resuelva su parte.

**Por qué.** DAR 2.1 establece que quedarse sin cartas en el Castillo provoca la derrota
inmediata en cualquier instante del juego. Continuar botando o robando cartas para el segundo
jugador en una partida que ya tiene ganador causaría mutaciones espurias en el cementerio o mano
de un juego concluido, alterando las métricas de auditoría y playtest.

---

## D18 — La prohibición de poner cartas en la mano no afecta al robo obligatorio de Fase Final

**Decisión.** La restricción de Jinete de la Peste (#266) que impide a los jugadores poner
cartas en su mano bloquea los efectos y habilidades de `robar` y búsqueda, pero no altera
el robo natural de fin de turno del DAR (`ROBAR_Y_LIMITE`), preservando el progreso de los turnos.

**Por qué.** En el DAR, el robo de la Fase Final es una regla estructural del turno, no un
efecto de carta. Silenciar el robo de turno habría congelado la partida en un estado muerto
sin consumo de mazos.

---

## D19 — Los costes adicionales de Buscar se declaran por pagador y origen

**Contrato de implementación para el alcance soportado.** Una imposición pasiva
de Buscar declara la acción, el pagador, los orígenes alcanzados y el coste. El
pagador soportado es el controlador del efecto que realiza Buscar; no cambia si
ese efecto elige el Castillo rival. El alcance de la restricción determina qué
jugadores quedan sujetos. Los orígenes deben declararse como claves concretas,
grupos (`castillo`, `cementerio`, `destierro`) o `*`; no se infiere uno omitido.
El estado y las condiciones pasivas se evalúan al realizar la búsqueda, después
de elegir el origen y antes de inspeccionarlo.

Solo se implementan costes fijos de Oro. Si más de una imposición de Oro aplica
al origen seleccionado, sus importes se suman y se cobran como un único pago
completo por `pagar_accion()`. Si no se puede pagar o se rechaza la decisión, no
se inicia Buscar, no se inspecciona ni se mezcla el origen, y los pasos
posteriores continúan. `n=0` no realiza acción y no genera coste.

**Fundamento.** El Glosario «Coste Adicional» del DAR fija que un coste añadido a
Buscar se paga en el Paso E al realizar la acción; el texto aportado indica que
si no se paga, la búsqueda no ocurre. La suma de varios importes de Oro es el
contrato explícito de esta etapa para que el pago sea indivisible; el material
consultado no trae un ejemplo de imposiciones simultáneas que establezca esa
composición como regla general.

**Pendiente de dictamen para ampliar el contrato.** No se presume un pagador
distinto del controlador, ni se implementan costes de acción como Descartar o
Desterrar. Si un texto real permite que otra persona pague, o varias
imposiciones de tipos/elecciones diferentes se solapan, hay que aclarar el caso
concreto antes de conectarlo. Una declaración aplicable que exceda el contrato
actual se registra como no soportada y no inicia la búsqueda.

---

## D20 — Luego espera y verifica la finalización observable de su primera parte

**Fundamento reglamentario.** El Glosario «Luego» exige resolver íntegramente la
parte anterior y prohíbe ejecutar la posterior cuando no pueda completarse.
Buscar puede abrir varias decisiones —origen, pago y selección— y por eso la
primera parte no está completa mientras alguna de ellas siga pendiente.

**Contrato de implementación.** La continuación interna de Luego corre después
del resultado real de la acción suspendida y antes de la segunda parte. Para
Buscar impagable, rechazado, no iniciado, una búsqueda obligatoria sin
candidatas que satisfagan la cantidad, con destino bloqueado o interrumpido por
derrota, la segunda parte no se ejecuta. En `hasta=True`, una búsqueda ya
realizada puede completarse con cero si no hay candidatas o ninguna pasa el
filtro; también cuenta la selección explícita vacía permitida por esa modalidad.
El resultado `movimiento_bloqueado` permanece incompleto: no se interpreta como
si el jugador hubiese elegido cero. Las acciones cuantificables que se
auditaron deben afectar exactamente la cantidad requerida. Los formatos
de resultado sin criterio implementado quedan indeterminados y no habilitan la
segunda parte; esto no declara Luego completo para todo verbo.

**Duda pendiente para el especialista.** El DAR permite fallar voluntariamente
una búsqueda privada, incluso cuando existen candidatas, pero no especifica si
ese cierre satisface la condición de cumplimiento íntegro cuando Buscar está
antes de un Luego. Hasta recibir dictamen, el motor registra el resultado como
indeterminado y omite la segunda parte. Esta conducta es conservadora y no se
presenta como interpretación reglamentaria definitiva.

---

## D21 — Buscar asigna Oro Pagado al controlador del efecto o destinatario declarado

**Fundamento.** El DAR define Oro Pagado como zona dentro del juego (2.3) y
establece que las cartas en zonas dentro del juego son controladas por el
jugador dueño de esa zona («Controlador»). También define al controlador del
efecto independientemente del dueño de la carta. La sección «Buscar» deja que
el destino Mano del controlador sea reemplazado por la instrucción impresa; el
Glosario «Mover» conserva el dueño al trasladar la carta.

**Contrato del motor.** `buscar(..., destino="oro_pagado")` usa
`GameState.mover()` y asigna el controlador de la zona receptora. Por defecto,
recibe el jugador que controla el efecto; solo el parámetro explícito
`destinatario="rival"` usa el Oro Pagado rival. Buscar en el Castillo,
Cementerio o Destierro rival no cambia por sí solo ese destinatario. `owner`
no se modifica. Mover a Oro Pagado no es pagar el coste impreso ni jugar la
carta; el verbo no filtra tipos de carta. Tras cada movimiento efectivo se
notifica la entrada mediante `_registrar_y_disparar_etb()`. Si el ETB abre una
elección, la continuación existente suspende Buscar hasta acabarla, antes del
resto de movimientos, el barajado de Castillo y el programa exterior. El veto
activo de poner cartas en juego por efectos se revalida al resolver cada UID.
La derrota por retirar la última carta del Castillo corta ETB y el resto de la
cadena.

**Límite explícito.** El destino no convierte una carta ni borra su habilidad.
Cuando el texto también exige una conversión, como «ponerla en Oro Pagado como
un Oro sin habilidad», esa mecánica debe resolverse aparte; no se infiere del
destino.

---

## D22 — Buscar/Jugar requiere autorización ligada al origen y separa la exención impresa

**Fundamento.** El DAR 6 define los pasos de jugar, el cálculo/pago de costes,
la resolución de permanentes y que la carta permanece en su origen mientras se
juega. Las excepciones de fase por efectos y las instrucciones impresas como
«juega desde cualquier zona» o «sin pagar su coste» son permisos expresos; no
se deducen de que una carta haya sido buscada desde una zona rival. El Paso B2
conserva los costes adicionales aunque el coste de carta esté exento.

**Contrato de implementación.** `destino="jugar"` usa la ruta común de
`Game._jugar_carta()`. La llamada debe declarar `autorizar_jugar_desde_origen`
para permitir exactamente la zona seleccionada por Buscar y `jugador_juega`
para indicar quién paga y controla la carta al entrar. `owner` no cambia.
`sin_pagar_coste_impreso=True` representa una autorización textual distinta:
exime solo el coste impreso/modificado, preserva costes adicionales y los
vetos/límites de jugada gratuita implementados. Sin esa bandera se paga el
coste efectivo normal. El permiso no anula prohibiciones activas del origen ni
convierte `permitir_mano_ajena` en permiso de jugar.

En la etapa de D22 el soporte se limitó a Aliados y Tótems. La integración de
Armas con Portador está delimitada por D24. Talismanes requieren resolución y
destino posterior; Oros usan una acción de puesta en Reserva. El motor no añade
una pila general de respuestas ni un dispatcher de todos los disparadores por
jugar: se conservan los notificadores existentes para jugadas sin coste
impreso y ETB. No se conectan cartas ni se altera la completitud del catálogo.

---

## D23 — Un pago rechazado no consume recursos ni declara una jugada

**Fundamento.** Los pasos B1/B2 del DAR 6 requieren pagar el coste de la carta
y sus costes adicionales para intentar jugarla; el glosario de Coste también
indica que el coste debe poder pagarse exitosamente antes del intento. La
exención del coste impreso no elimina los costes adicionales.

**Contrato de implementación.** La ruta de juego consulta el Oro utilizable
completo antes de emitir `carta_jugada_declarada`. `_pagar_coste()` vuelve a
comprobar la disponibilidad total antes de descontar Oro virtual o mover Oro
físico. Si la consulta falla, devuelve rechazo sin modificar recursos, sus
filtros, el log ni RNG; una búsqueda privada sin filtro conserva oculta la
identidad. Un filtro de Buscar que exige mostrar la carta conserva esa
revelación reglamentaria, separada de la declaración de juego. Una consulta de
pagabilidad es pura.

El Oro virtual condicionado se consulta y consume con la misma etiqueta exacta
de categoría de la carta jugada (`Aliados`, `Armas`, `Tótems`, `Talismanes` u
`Oros`). No se infieren filtros de raza ni condiciones compuestas que el motor
no representa. El coste adicional ya pagado para Buscar no se revierte si el
coste posterior de jugar resulta impagable.

---

## D24 — Buscar/Jugar Armas elige y revalida un Portador antes de completar la entrada

**Fundamento reglamentario.** La sección 3.2 indica que las Armas se juegan en
Aliados, que en general cada Aliado puede portar un Arma y que el control del
Arma corresponde a quien controla al Portador. La sección 2.5 clasifica la
Línea de Ataque como zona en juego; ni la sección 3.2 ni el Glosario «Portar»
excluyen de esa relación a un Aliado que esté atacando. El Glosario «Portar» (DAR,
abril 2026, líneas 945–960) define cuándo existe la relación, exige un
Portador válido al jugar o portar, y dispone que un Arma que esté o vaya a
entrar sin Portador válido vaya al Cementerio. El dueño no cambia al pasar el
Arma a otra zona.

**Contrato del motor.** `buscar(..., destino="jugar")` conserva la autorización
exacta de origen y `jugador_juega`. Para un Arma, el parámetro opcional
`portador` identifica un Aliado en la Línea de Defensa o de Ataque que
controle ese jugador y esté físicamente en la colección de esa zona bajo su
control. Si no se proporciona y hay varios Aliados elegibles, el motor crea
una `EleccionPendiente` cuyo decisor es `jugador_juega`; con un solo Aliado
legal no hace una elección redundante. La ruta ordinaria `Action.jugar`, la
enumeración de acciones y Buscar usan `_validar_portador_arma()` para mantener
las mismas condiciones de tipo, zona, control, capacidad representada y
prohibición declarada de Portar. El Arma puede ser de otro dueño: conserva
`owner` y entra bajo el control del Portador. No se admite un Aliado fuera de
juego ni se cambia la relación manualmente fuera de `GameState.mover()` y la
ruta común de entrada. Ampliar las zonas posibles del Portador no amplía las
ventanas de juego ordinario: la lista normal de acciones jugables se genera en
Vigilia Libre; Buscar conserva su autorización específica para jugar desde el
origen seleccionado.

Las elecciones de Portador ocurren antes de declarar y pagar la jugada. Al
confirmarlas, la legalidad se revalida. Si una elección de un disparador
suspende la jugada después de declarar y pagar y, antes de entrar, el Portador
deja de ser válido, la ruta común envía el Arma al Cementerio de su dueño,
según el Glosario. No genera entrada ni ETB y Buscar queda incumplido para
Luego; el coste legítimo de jugar (y cualquier coste de Buscar ya pagado) no
se devuelve. La cadena existente de continuaciones mantiene el orden: elección,
disparadores de jugar, entrada/ETB, cierre y barajado de Buscar, programa
exterior. Derrota o aborto corta los pasos posteriores.

**Límite del modelo.** El estado `CardInst.armas` documenta y el flujo normal
impone una sola Arma por Aliado. El condicional del Glosario sobre Aliados con
capacidad ampliada no introduce por sí solo esa capacidad; no hay una continua
de capacidad implementada en esta etapa, así que no se permite una segunda
Arma. Las restricciones de Portar solo se aplican si están declaradas en la
infraestructura consultada por el motor. Talismanes, Oros, respuestas generales
y las cartas del catálogo siguen fuera de este alcance.

---

## D25 — Buscar/Jugar Talismanes requiere una resolución directa declarada y acotada

**Fundamento reglamentario.** DAR 6 define la jugada, sus costes y resolución;
la sección de Talismanes indica que estos resuelven su efecto y luego van al
Cementerio de su dueño, salvo texto que establezca otra cosa. También establece
que la carta permanece en su origen hasta que se resuelve. No se encontró una
regla que autorice inferir la resolución desde el texto impreso ni que permita
tratar el Talismán como permanente/ETB.

**Contrato del motor.** Buscar/Jugar usa `Game._jugar_carta()` con la
autorización de origen existente, validación y pago común. El registro
`resolucion_talisman` ligado a la definición requiere `objetivos_declaracion: []`
y un `programa` no vacío de pasos directos con verbos registrados y parámetros
reconocidos. Se excluyen explícitamente constructores (incluyendo `op: "luego"` y
cualquier elemento de `CONSTRUCTORES`), objetivos previos a resolución y programas
vacíos o no declarados. La prevalidación comprueba estáticamente antes de declarar
o cobrar que las cantidades sean enteros válidos no negativos (rechazando booleanos
y tipos incompatibles), los booleanos estrictos requeridos, los parámetros
soportados para verbos con `**kwargs` (`robar` acepta solo `n, a`; `botar` acepta solo
`n, a, destino`) y el veto provisional a intervenir el mismo Castillo de origen.
La validación previa no simula efectos, no consume RNG ni revela cartas privadas.
La exención impresa, cuando se declara, no omite costes adicionales ni restricciones.
No se admite acción ordinaria de jugar Talismán ni Guerra de Talismanes general.

La carta mantiene su zona física durante el efecto marcada como `jugandose`; las
continuaciones existentes esperan elecciones y disparadores anidados.
Si ocurre un error de ejecución en cualquier paso (síncrono o tras reanudar una
elección), la resolución de pasos posteriores se detiene de inmediato, la carta
se finaliza físicamente a su `destino_final` (Cementerio o Destierro declarado)
sin quedar atrapada, registrando `talisman_resolucion_finalizada` con
`estado="error_de_efecto"` y los errores acumulados, y `carta_jugada` con
`resolucion_completa=False`. El error se propaga en el resultado exterior;
Buscar marca `completado=False`, no acredita el movimiento y detiene la cadena;
y `luego` no ejecuta su segunda parte.
Si la resolución es exitosa y la carta permanece en su origen, se mueve por el
flujo común a su `destino_final` (`estado="resuelto"`). Si su propio efecto ya la
movió, no se la mueve de nuevo. No hay ETB. El catálogo no se modifica ni se completa.

**Criterio del dictamen aplicado (DAR 6.34-36 y dictamen del especialista).** Si un Talismán se juega desde el Castillo y permanece allí mientras su efecto se resuelve, se aplica el criterio aportado por el especialista recibido del usuario:
1. La carta que está siendo jugada (`jugandose=True`) permanece físicamente en su zona de origen mientras resuelve.
2. Está protegida frente a interacciones ordinarias por su estado de «siendo jugada» (DAR 6.34-36).
3. Si está en el tope del Castillo y debe Robar: no se roba a sí misma, se omite y se toma la siguiente carta legal en orden sin extraer ni reordenar la protegida.
4. Una búsqueda ordinaria no puede encontrarla ni seleccionarla mientras se está jugando (excluida de candidatas, validación explícita y revalidación).
5. Sigue contando físicamente para comprobar si el Castillo está vacío. Si es la única carta, Robar obtiene cero cartas sin declarar derrota en ese momento; la derrota ocurre únicamente cuando finaliza la resolución y el Talismán es trasladado físicamente a su destino final (Cementerio/Destierro), dejando el Castillo en cero.
6. La protección es a nivel de instancia (`puede_interactuar()`): el movimiento ordinario genérico se bloquea salvo cierre reglamentario (`cierre_jugada=True`) o autorización expresa (`autorizar_siendo_jugada=True`).
7. Los demás verbos que intervienen directamente el Castillo (botar, mirar, mostrar, barajar, desterrar, mover_castillo) conservan su bloqueo preventivo en la prevalidación de Talismanes hasta contar con dictámenes reglamentarios específicos.
   - *Actualización 2026-10-06:* el veto se levanta para **Mostrar** por el dictamen específico [ECL-002](criterios_provisionales/especialista_claude/ECL-002_mostrar_recorrido_carta_protegida.md), canonizado como [CP-039](criterios_provisionales/CP-039_mostrar_omite_protegidas_baraja_en_huecos/caso.md): el recorrido omite la protegida y baraja en huecos. Los demás verbos conservan el veto.

**Alcance comprobado.** `tests/test_buscar_jugar_talismanes.py` (36 casos) verifica:
- Omisión de la carta protegida al robar desde el tope, sin reordenar y admitiendo múltiples protegidas.
- Robo de 0 cartas sin derrota cuando la protegida es la única carta, con derrota aplazada al cierre final.
- Exclusión de cartas protegidas en búsquedas ordinarias (candidatas, selecciones explícitas, elecciones interactivas y revalidación).
- Exclusión de cartas protegidas en consultas y pagos de costes.
- Bloqueo de movimientos ordinarios que intenten eludir la protección sin autorización expresa.
- Cierre reglamentario de la jugada y propagación de errores síncronos y reanudados.
- Preservación de la suite completa (55/55 suites verdes).

---

## D26 — Protección de cartas en resolución en todas las rutas de costes ⚠️

**Problema.** Anteriormente, `_candidatas_desterrar()`, `_candidatas_descartar()` y `_candidatas_destruir()` no filtraban coherentemente mediante `puede_interactuar()`:
1. En Desterrar con coste mixto (Oro + acción): una carta protegida en el tope del Castillo era considerada candidata válida, por lo que `puede_pagar_accion()` devolvía `True` y `pagar_accion()` cobraba el Oro antes de que `GameState.mover()` lanzara `ErrorDeInvariante`, dejando el Oro debitado y el estado inconsistente (DAR 7.1 violado).
2. En Descartar con selección explícita: `puede_pagar_accion()` consultaba `_candidatas_descartar()` (que incluía la carta protegida) devolviendo `True`, mientras que `pagar_accion()` ejecutaba una comprobación genérica posterior que la rechazaba, provocando discrepancia entre consulta pura y pago.

**Decisión.**
1. Unificar la elegibilidad de candidatas en todas las rutas de costes (`_candidatas_desterrar`, `_candidatas_descartar`, `_candidatas_destruir`, y las rutas genéricas de `barajar` y `botar`) exigiendo `puede_interactuar(carta)` antes de considerarlas elegibles.
2. Para Desterrar desde el Castillo, el tope físico de N cartas se filtra con `puede_interactuar()`. Si contiene cartas protegidas por estar siendo jugadas, no se sustituyen silenciosamente por cartas más profundas sin respaldo reglamentario, declarando el coste no pagable en su totalidad antes de cobrar ningún recurso.
3. Las selecciones explícitas que incluyan cartas protegidas son rechazadas tanto en `puede_pagar_accion()` como en `pagar_accion()`, asegurando paridad absoluta y pureza en la consulta.
4. El cobro de Oro en `pagar_accion()` se ejecuta únicamente después de haber validado con éxito la totalidad de las cartas y selecciones de la acción de coste.

**Verificación.** [`tests/test_costes.py`](file:///C:/Users/Zek/Desktop/Pruebas_Anonimo/tests/test_costes.py) ampliado de 51 a 97 aserciones cubriendo los dos fallos, selecciones mixtas, cartas ajenas en Mano, pureza de consultas, demostración de escasez y las 55/55 suites del proyecto.

---

## D27 — Validación estricta de selección en Barajar y contrato provisional de costes del tope del Castillo ⚠️

**Problemas detectados.**
1. **Selección ignorada y sustitución indebida en Barajar:** En `myl/engine/costes.py`, la acción `Coste(accion="barajar", ...)` no validaba `Coste.seleccion` en consulta ni en pago; en `pagar_accion()` utilizaba `game.rng.choice(elegibles)`. Si se enviaba una selección explícita que contenía una carta protegida por estar siendo jugada (`jugandose=True`) y existía otra carta legal en Mano, la consulta devolvía `True` y el pago cobraba el Oro, barajaba al azar la carta legal y dejaba la carta protegida en Mano, violando el principio de no sustituir selecciones inválidas por azar (D26 y DAR 7.1). Igualmente, si existían múltiples candidatas legales y el jugador enviaba una selección explícita válida, esta era ignorada en favor del RNG.
2. **Discrepancia de contrato en costes desde el tope del Castillo (`botar` vs `desterrar`):** Mientras que `desterrar` inspeccionaba el tope físico exacto (`castillo[:coste.n]`) y fallaba si contenía cartas protegidas, la ruta genérica previa de `botar` filtraba primero las cartas legales (`[c for c in castillo if puede_interactuar(c)]`), omitiendo silenciosamente la carta protegida en el tope y consumiendo la carta inmediatamente inferior. El dictamen recibido del especialista estableció que `robar` omite cartas protegidas en el tope, pero no extendió expresamente esa regla a los costes de `botar` o `desterrar`.

**Decisiones tomadas.**
1. **Alineación y validación compartida en Barajar:**
   - Se implementan `_candidatas_barajar()` y `_seleccionar_barajar()` con la misma rigurosidad que `descartar`.
   - Se valida la selección explícita antes de cualquier cobro de recursos o mutación de estado: cantidad exacta requerida, tipo entero de UID, ausencia de duplicados, presencia física en Mano, superación de filtros y estado no protegido (`puede_interactuar(c)`).
   - Si la selección contiene una carta protegida, inexistente o no conforme: rechazo íntegro con `CosteNoPagable`, sin sustitución, sin consumo de Oro virtual/físico, sin consumo de RNG y sin movimientos.
   - Si hay exactamente `coste.n` candidatas y se omite la selección (`seleccion is None`): auto-selección unívoca determinista tanto en consulta como en pago.
   - Si hay más candidatas que `coste.n` y se omite la selección: `puede_pagar_accion()` devuelve `(True, "el coste es pagable; el jugador debe elegir N UID")`; `pagar_accion()` síncrono rechaza con `CosteNoPagable` exigiendo selección explícita, erradicando la elección aleatoria con `game.rng.choice`.
   - `coste.n == 0` se valida como no-op legal sin cartas movidas.
   - Cartas ajenas en Mano se barajan hacia el Castillo de su dueño original (`c.owner`), mezclando dicho Castillo una sola vez.
2. **Dictamen del especialista aplicado a costes desde el tope del Castillo (DAR 6 y 8):**
   - Una carta que se está jugando desde el Castillo (`jugandose=True`) no es interactuable y no puede utilizarse como coste o recurso (DAR 6.34-36 y Glosario: «Interactuar»).
   - Sin embargo, su presencia física en el tope no actúa como una barrera ni congela el mazo como reserva de recursos (Glosario: «Coste»).
   - Análogamente a `robar`, los costes que operan sobre el tope (`botar` y `desterrar`) omiten la carta protegida y toman las siguientes $N$ cartas legales disponibles del Castillo.
   - Si el Castillo contiene $C$ cartas físicas (incluyendo la carta protegida), las cartas disponibles son $C - 1$.
   - Si $C - 1 \ge N$, el coste es pagable y consume las siguientes $N$ cartas legales del mazo, manteniendo la carta protegida intacta en el Castillo.
   - Si $C - 1 < N$, el coste es impagable en su totalidad; se rechaza en `puede_pagar_accion()` y `pagar_accion()` sin debitar Oro ni mover cartas.
   - Una selección explícita que intente apuntar a la carta protegida es rechazada de inmediato sin debitar Oro.
3. **Validación estricta y compartida de selección en Botar:**
   - Se extrae `_normalizar_seleccion_estricta()` como validador común para `descartar`, `barajar` y `botar`. Exige enteros estrictos (`type(uid) is int`), excluyendo booleanos, flotantes y cadenas sin aplicar coerción `int()`.
   - Se implementa `_seleccionar_botar()` compartida al 100% entre `puede_pagar_accion()` y `pagar_accion()`.
   - Si `coste.seleccion is None`, selecciona automáticamente las primeras $N$ cartas legales disponibles del Castillo, omitiendo cartas protegidas sin usar RNG.
   - Si se suministra `coste.seleccion`, exige cantidad exacta $N$, rechaza duplicados (`len(set(uids)) == len(uids)`), y verifica coincidencia exacta del conjunto (`set(uids) == set(uids_esperados)`) con las $N$ cartas del tope legal disponible. Cualquier UID omitido, duplicado, inexistente, de otra zona o protegido invalida íntegramente el pago.
   - El movimiento real de cartas preserva estrictamente el orden físico del Castillo, impidiendo reordenar las cartas consumidas según el orden del vector de selección recibido.
   - Para $N=0$, solo admite selección vacía o ausente (`None`, `()`, `[]`); una selección no vacía es rechazada antes de cobrar Oro si el paquete incluye coste de Oro.

**Verificación.** [`tests/test_costes.py`](file:///C:/Users/Zek/Desktop/Pruebas_Anonimo/tests/test_costes.py) ampliado a 194 aserciones con secciones C14, C15 y C16 (verificando selección duplicada rechazada, tipos no enteros, cantidad dispar, omisión de tope legal, orden físico preservado, cartas intercaladas protegidas, escasez, $N=0$ y pagos mixtos); suite general [`tests/run_all.py`](file:///C:/Users/Zek/Desktop/Pruebas_Anonimo/tests/run_all.py) pasando 55/55 suites limpias.

## D28 — Subir como coste usa un origen declarado y autorizado ⚠️

**Texto literal del DAR.** DAR 7.1 exige que los costes se cumplan en su totalidad. El Glosario «Coste» incluye, entre los posibles recursos, cartas en juego y cartas del Cementerio; el Glosario «Subir» define el movimiento desde una zona de juego o Cementerio a la Mano del dueño. Esas definiciones permiten modelar el verbo como recurso de coste, pero no describen una habilidad concreta que lo autorice desde Cementerio ni resuelven expresamente sus disparadores de salida.

**Criterio aportado por el usuario.** Para esta etapa, el alcance predeterminado de `Coste(accion="subir")` comprende solo cartas en las cinco zonas en juego controladas por el pagador. Se admite Cementerio únicamente cuando la declaración fija ese origen y representa autorización textual expresa. La carta debe estar en la colección física del Cementerio del pagador, termina en la Mano de su dueño y no dispara «cuando salga del juego» por estar ya fuera del juego. Este criterio se registra como contrato del proyecto; no se atribuye a un dictamen oficial independiente.

**Contrato de implementación.** La declaración de activación usa `zona: "cementerio"` junto con `autoriza_cementerio: true`; cualquiera de los dos por sí solo es insuficiente. No se ofrecen cartas de Cementerios rivales. La consulta y el pago comparten elegibilidad, filtros, protecciones y compatibilidad portador–Arma. El pago valida selección completa y Oro antes de cobrar. Si una selección incluye el Oro físico que consumirá el componente numérico del mismo coste, se rechaza para no contabilizar una carta en ambos componentes. Una resolución posterior pendiente, abortada, fallida o con derrota no devuelve recursos legítimamente pagados.

**Ambigüedad pendiente de confirmación normativa.** El Glosario «Subir» añade que una carta subida se considera que «Sale del juego», sin delimitar en esa misma frase los orígenes que ya estaban fuera del juego. Caso concreto: una habilidad autoriza pagar Subir una carta de un Cementerio; la implementación no dispara una habilidad de salida de juego para esa carta, según el criterio explícito del usuario. Si la frase del DAR se interpreta como disparador también desde Cementerio, haría falta una aclaración normativa; no se amplió ese comportamiento en esta etapa.

**Alcance.** No se conectaron cartas, no se cambió `completo_carta`, no se implementó un selector interactivo de costes ni la pila general de respuestas. La implementación de esta etapa queda pendiente de revisión independiente y no cierra el verbo Subir ni certifica alineación universal con el DAR.

## D29 — Generar Oro conserva créditos independientes y usa compatibilidad común ✅

**Texto literal del DAR.** El Glosario «Generar» (`08_glosario.md`, líneas 280–287) define el Oro generado como virtual y no físico; exige priorizarlo sobre Oro físico cuando pueda pagar el coste de una carta o habilidad; y fija su vencimiento al final del turno en que se generó, salvo texto que indique otra duración.

**Criterios interpretativos recibidos del especialista.** Los créditos virtuales compatibles que permiten alternativas de consumo son elegibles para que el jugador escoja cuáles usar. Una restricción «para jugar Aliados de coste 3 o más» se evalúa con el coste impreso, independiente del monto efectivo pagado. Se registran como criterios del usuario/especialista, sin atribuirles verificación oficial independiente.

**Contrato de representación.** `PlayerState.creditos_oro_virtual` es la única fuente de verdad. Cada lote mantiene identificador estable dentro del pagador, cantidad restante, objeto de restricción y datos de expiración propios; no es `CardInst` ni se asigna a zona. `oro_virtual` agrega cantidades solo como vista de compatibilidad y `oro_virtual_filtro` no sintetiza restricciones heterogéneas. Las asignaciones históricas usadas por fixtures se adaptan a un lote sintético y no se usan para pagos internos.

**Contrato de restricciones soportado.** `""` / `"libre"` es Oro libre. Las etiquetas históricas exactas `Aliados`, `Armas`, `Tótems`, `Talismanes` y `Oros` se adaptan a «para jugar ese tipo». La forma compuesta requiere `accion: "jugar_carta"` y al menos un selector (`tipo`, `tipos` o `cualquiera_de`) o límite de coste impreso. `tipo`, `tipos` y `cualquiera_de` son selectores excluyentes. `tipos` expresa OR entre tipos; `cualquiera_de` admite OR explícito entre alternativas singleton de tipo y raza impresa. `coste_impreso_min` y `coste_impreso_max` se combinan con AND tanto con el selector como entre sí. Los tipos y alternativas se normalizan en orden canónico, también en instancias tipadas; el orden inverso no crea ambigüedad. Etiqueta histórica, diccionario e instancia tipada equivalentes mantienen la misma firma semántica sin fusionar créditos o IDs. Los límites deben ser enteros estrictos no negativos y consistentes. Se rechazan claves, acciones, tipos, razas, etiquetas y formas desconocidas antes de cualquier mutación. La raza no se convierte en tipo; no se infiere «para jugar Aliados» como autorización para pagar habilidades de Aliados ni se hereda contexto desde la fuente.

**Validación y consumo.** Jugador válido, `n` entero estricto no negativo, restricción y duración se validan antes de consultar el veto de generación. `n=0` no-op valida sus parámetros, pero no consulta el veto, registra evento ni consume RNG. El bloqueo existente para solicitudes positivas válidas sigue registrándose sin crear crédito. Las consultas puras cuentan solo lotes compatibles con el contexto de pago; no sustituyen esa consulta por el saldo agregado. `puede_pagar_accion()` y `pagar_accion()` admiten el mismo contexto `filtro_oro` y `coste_impreso`; la consulta lo propaga a disponibilidad, pago mixto y cálculo de candidatas/planes de Subir. El coste impreso determina compatibilidad; el coste efectivo determina el importe. No se deduce contexto de jugar carta desde el tipo de la fuente de habilidad.

**Formato de selección y plan.** `Coste.seleccion_oro_virtual` contiene pares `(ID local al pagador, cantidad)` y es independiente de `Coste.seleccion`, que contiene UID de cartas. ID y cantidad son enteros estrictos; la cantidad es positiva; los IDs no se repiten; cada lote debe pertenecer al pagador, existir, ser compatible y tener saldo suficiente. La suma cubre exactamente `min(importe de Oro, Oro virtual compatible disponible)`. Para importe cero solo se acepta selección ausente o vacía. El plan guarda la asignación exacta y vuelve a validar todos sus componentes antes de descontar el primero. La validación cubre el paquete completo antes de cualquier movimiento/cobro; no hay pago parcial, sustitución ni azar. El Oro virtual compatible tiene prioridad sobre el físico, de modo que no se permite escoger Oro físico para conservarlo. Los créditos incompatibles quedan intactos.

**Consulta frente a pago.** La consulta confirma en forma pura que existe una asignación completa y no elige IDs, muta estado, log, elecciones o RNG. Cuando las alternativas son estratégicamente equivalentes (misma restricción y expiración), se conserva la autoselección determinista del grupo; IDs separados no crean diferencias. Alternativas reales por restricción o vencimiento exigen asignación explícita en el pago síncrono, que falla antes de cobrar si falta. Juego ordinario, Buscar → jugar, coste adicional de Buscar, activaciones y costes mixtos con Subir exponen una elección `OPCION` con asignaciones completas antes de declarar el juego, cobrar o comprometer «una vez por turno». La selección se transporta por la continuación y se revalida al reanudar. Un coste adicional de Buscar y el juego de la carta hallada son pagos separados. Para Subir, el plan conserva juntas las cartas elegidas y la asignación de Oro. Tras pagar legítimamente, un aborto, error o derrota del efecto posterior no revierte el pago. Una habilidad sin coste no admite una selección no vacía de Oro virtual.

**Duraciones y expiración (tercera etapa).** La API canónica admite `duracion="fin_turno"` y `duracion="comienzo_proximo_turno"`; alias, declaraciones desconocidas o tipos no textuales se rechazan antes de consultar prohibiciones o mutar. `fin_turno` conserva la regla implementada: al terminar el turno de generación vence el crédito para cualquier beneficiario. La duración especial se registra con `PlayerState.inicios_turno + 1` del beneficiario y vence al llegar ese ordinal en su turno siguiente. El turno inicial se cuenta en `_arrancar_juego()`; los siguientes, en `_avanzar_turno()`, que expira lotes antes de devolver control a las acciones. La expiración remueve solo los créditos vencidos, conserva IDs/saldos/restricciones ajenos y registra IDs y saldo restante perdido. La agrupación sucede después del límite de expiración; una generación que ocurra después dentro del procesamiento del inicio se asigna al siguiente comienzo y no vence retroactivamente. No se conectan habilidades de inicio de turno en esta etapa. El orden probado es un contrato temporal del motor, no un dictamen independiente del DAR.

**Texto local de referencia.** Sariel #051 contiene «Puedes usar ese Oro hasta el comienzo de tu próximo turno». Se usa como cláusula de una fixture genérica; no se conecta la carta ni se presenta ese texto impreso como texto del DAR. El único texto literal del DAR consultado para duración es el Glosario «Generar»: el vencimiento ordinario al final del turno salvo instrucción expresa.

**Equivalencia estratégica y límites.** La asignación de pago compara restricción normalizada y vencimiento efectivo: turno global para `fin_turno`, ordinal local del beneficiario para `comienzo_proximo_turno`. El momento/jugador de generación que no altere la expiración real no crea una elección artificial; vencimientos efectivos distintos conservan la elección. Los planes vuelven a validar el ID antes del débito y no sustituyen créditos expirados. Otras duraciones y relaciones no están soportadas. La auditoría de generadoras no conecta sus disparadores/programas. No se atribuyen los criterios de selección/coste impreso recibidos al usuario a una verificación oficial independiente.

**Verificación de tercera etapa (2026-10-02; corte anterior a la auditoría final).** La primera ejecución de la nueva suite reprodujo que la duración especial se rechazaba como pendiente; tras el cambio, `tests/test_generar_oro_expiracion.py` pasó 16/16 y `python tests/run_all.py` terminó 61/61 suites en 62.1 s. En ese corte no se cerraba el recurso; la auditoría final y el estado vigente se registran al final de esta decisión. No se conectaron cartas.

**Revisión de paridad y equivalencia (2026-10-02).** Las regresiones previas al cambio confirmaron que `puede_pagar_accion(..., coste_impreso=...)` fallaba con `TypeError` y que dos listas `tipos` inversas se trataban como créditos estratégicamente distintos. La consulta ahora recibe y propaga el mismo contexto que el cobro, incluso en componentes mixtos y candidatas/planes de Subir. Los tipos OR se normalizan sin fusionar créditos. `tests/test_generar_oro.py` pasó 26/26; `tests/test_costes.py`, 194 aserciones sin fallos; `tests/test_coste_subir.py`, 34/34; las suites de juego ordinario, Buscar/Jugar y costes alternativos pasaron; `tests/run_all.py` terminó 59/59 en 61.2 s. No se atribuyen los criterios del especialista a verificación oficial independiente.

**Segunda etapa: selección explícita.** Antes de implementar, las regresiones reprodujeron dos carencias: `Coste` rechazaba el parámetro `seleccion_oro_virtual`, y la ruta real `Game.aplicar(Action.jugar(...))` rechazaba el pago ambiguo como Oro insuficiente en vez de ofrecer una asignación. Durante la auditoría también se reprodujo que `puede_pagar_accion()` respondía verdadero ante Oro ambiguo aunque faltara una carta para completar un coste mixto; ahora valida todos los componentes antes de reportar existencia. Se añadieron planes por ID/cantidad, elecciones completas y continuaciones integradas. `tests/test_generar_oro_seleccion.py` pasó 13/13; `tests/test_generar_oro.py`, 26/26; `tests/test_costes.py`, 194 aserciones; `tests/test_coste_subir.py`, 35/35; `tests/test_buscar_jugar.py`, 35/35; activaciones, elecciones y sus suites relacionadas pasaron. `python tests/run_all.py` terminó 60/60 suites en 62.2 s. No se modifican reglas de expiración ni se conectan cartas.

**Corrección del orden de validación en activaciones Subir + Oro (2026-10-02).** La reproducción mediante `Game.aplicar(Action.habilidad(..., seleccion=(999999,)))` confirmó que la ruta abría una elección y registraba `seleccion_creditos_oro_pendiente` antes de validar la UID para Subir. Se ajustó la preparación interna para comprobar primero la selección concreta, presencia física, zona, control, filtro, protección/interacción, compatibilidad portador–Arma y Oro físico obligatorio. El plan puede señalar que las cartas están validadas y solo falta asignar créditos, pero ese estado no se paga ni consume «una vez por turno». Tras elegir, la continuación mantiene pagador y UID y reconstruye el plan completo antes de comprometer y cobrar. La regresión inicial falló porque no se levantó el rechazo esperado y después del arreglo pasó; las pruebas ampliadas comparan estado, créditos, eventos, elecciones y RNG en entradas rechazadas. `tests/test_coste_subir.py` pasó 41/41, `tests/test_costes.py` 194 aserciones y el runner `python tests/run_all.py` terminó 60/60 suites en 62.1 s. No se cambia D28 ni el criterio de Cementerio. En esa revisión, las duraciones especiales aún no estaban implementadas. Los criterios recibidos no se atribuyen a verificación oficial independiente.

**Auditoría final del recurso genérico (2026-10-02).** El inventario local agrupa 14 diseños generadores y el veto de #174; cada cláusula y su prueba figuran en [auditoria_generar_oro.md](auditoria_generar_oro.md). La carencia A confirmada era la ausencia de OR entre tipo y raza impresa, requerido por Clamor de los Justos #098. Se añadió `cualquiera_de` con alternativas singleton declarativas y se propagó el contexto de raza por consulta, elección, preparación y cobro. La consulta/plan detecta ambigüedad con hasta dos testigos; la interfaz interactiva conserva todas las alternativas legales. La conclusión cierra `generar_oro` como recurso genérico bajo la gramática y las dos duraciones soportadas. Las categorías B (ventanas y condiciones de activación) y C (programas concretos) permanecen pendientes; no se conectaron cartas ni se modificó `completo_carta`. `tests/test_generar_oro_auditoria_final.py` pasó 14/14; las cuatro suites de Oro pasaron (26, 13, 16 y 14 pruebas), `tests/test_costes.py` pasó 194 aserciones, `tests/test_coste_subir.py` pasó 41/41 y la suite general terminó 62/62 en 66.4 s. Las suites afectadas de juego, búsqueda, activación y continuaciones también pasaron. La interpretación de #098 usa el texto local y las razas impresas del catálogo, no un dictamen oficial independiente.

## D30 — Contrato de implementación de `poner_en_castillo` como coste de activación ✅ bajo el contrato auditado

**Texto literal del DAR consultado.** 7.1 exige pagar los costes por completo y 7.3 ubica el pago antes de los efectos posteriores. El Glosario «Coste» incluye cartas en juego entre los recursos posibles. Las fuentes locales no definen expresamente la acción `poner_en_castillo` como coste de activación ni especifican sus zonas o la secuencia de orden en ese uso.

**Contrato solicitado por el usuario.** Se admite `Coste(accion="poner_en_castillo")` con posición obligatoria `tope` o `fondo`. Por defecto, sus candidatas proceden de las cinco zonas en juego y están controladas por el pagador. Una declaración de origen puede restringir ese conjunto a esas mismas cinco zonas; no autoriza Mano, Castillo, Cementerio ni Destierro. En mesa se usa controlador para la elegibilidad y dueño para determinar el Castillo de destino. Este contrato implementa el alcance requerido por la tarea y no se atribuye a dictamen oficial independiente.

**Decisión técnica de consulta y pago.** La consulta pura comprueba que existe un paquete íntegro, sin elegir UID, ordenar, cobrar, mutar, abrir elecciones, escribir en log ni consumir RNG. El pago síncrono exige selección exacta y UID estrictas cuando hay alternativas; autoselecciona solo un conjunto completo único. Se reutilizan filtros/normalizadores y el grafo de compatibilidad de arrastre: portador y Arma arrastrada no son dos recursos. Una carta de Oro físico consumida por el componente Oro del mismo coste no puede contarse también como carta a poner. No se sustituye una selección inválida ni se paga parcialmente. `n=0` no mueve ni ordena; selección no vacía rechaza antes de cobrar, y Oro independiente conserva su componente.

**Compromiso y continuaciones.** El plan de coste reutiliza el plan conjunto posicional, las elecciones privadas de orden y la identidad de copia existentes. Mientras falte decidir orden, no cobra ni consume el límite «una vez por turno». Al confirmar, revalida todas las UID, copias, zonas, controladores, filtros, relaciones de Armas, fuente y recursos Oro; compromete la activación y después cobra Oro y mueve las cartas en un lote antes de despachar salidas. Las continuaciones de salida concluyen antes del efecto posterior, que corre una sola vez. Aborto, fallo o derrota posteriores cortan el efecto, sin devolver costes legítimamente pagados.

**Corrección de fuente durante una solicitud pendiente (2026-10-03).** La reproducción mediante `Game.aplicar(Action.habilidad(...))` abrió una elección de orden sin cobrar ni comprometer. Al sacar el Tótem fuente y completar después la elección, las cartas del coste se movían y el callback marcaba la referencia mutable de la fuente, incluso si seguía en Cementerio o había regresado con la misma UID como una copia nueva. Antes del arreglo, las regresiones de fuente ausente y reingresada fallaban porque el lote sí se movía. La activación conserva desde la solicitud la instancia `CardInst` exacta y cualquier token de copia existente. Si un coste Poner no tiene token, no lo materializa mientras valida UID y recursos: lo crea solo después de validar el paquete completo y antes de abrir elecciones de créditos u orden. Así, el rechazo inicial no altera la fuente. Referencia y token viajan juntos por las continuaciones. Cada reanudación previa al compromiso comprueba presencia física única y zona coherente, zona legal en juego, control del activador, autorización del jugador activo, declaración original, disponibilidad y límite, y vuelve a llamar la ruta común `puede_activar_habilidad()` para restricciones vigentes. Si falla, la operación pendiente se cierra sin pagar, mover objetivos del coste ni ejecutar el efecto; la acción de elección ya realizada se conserva según el contrato ordinario de elecciones. El rechazo no se trata como aborto automático de habilidades de salida. Una vez validados el paquete de cartas y Oro, la habilidad se compromete antes de mover Oro físico o cartas del lote. Regresiones adicionales confirmaron que el orden anterior marcaba la copia Oro ya movida y que ignorar la pérdida de autorización del jugador permitía mover el lote; ambas fallaron antes del cambio. El pago ocurre después del compromiso, por lo que un cambio de zona limpia la marca de la copia original y no se marca retrospectivamente la nueva. El mecanismo está acotado a la instancia y habilidad activadora y no bloquea otras habilidades o cartas.

La cobertura añade fuente que permanece fuera, reingreso de copia, cambio de control o autorización, veto adquirido, declaración retirada, límite consumido durante la espera, crédito seguido de orden, fuente como carta pagada, Oro físico fuente y `n=0` con Oro. En esta corrección pasaron `tests/test_coste_poner_en_castillo.py` (38/38), `tests/test_coste_subir.py` (41/41), `tests/test_limite_activacion.py` (54 aserciones), `tests/test_generar_oro_seleccion.py` (13/13), `tests/test_costes.py` (194 aserciones), `tests/test_poner_en_castillo_orden.py` (18/18), `tests/test_poner_en_castillo_selector.py` (37/37), `tests/test_poner_en_castillo.py` (56/56), `tests/test_elecciones.py` (53 aserciones) y `tests/test_continuas.py` (39 aserciones). `python -m py_compile` terminó sin errores. `python tests/run_all.py` pasó 66/66 suites en 66.1 s, con 640.000 operaciones de fuzz y 2.500 partidas de regresión.

**Corrección: validación completa del Oro físico antes del compromiso y débito (2026-10-03).** La regresión normal con un coste de dos Oros (un crédito virtual y un Oro físico) y dos Aliados esperó el orden, volvió `jugandose=True` el Oro físico y confirmó la elección. Antes del cambio, la ruta consumió el crédito y comprometió «una vez por turno» antes de que `GameState.mover()` rechazara el Oro físico con `ErrorDeInvariante`; los Aliados no se movieron. El defecto era que planes y consultas contaban el saldo bruto de Reserva y capturaban UID, pero no validaban la interactuabilidad de cada Oro que necesariamente se cobraría.

La selección física común ahora exige que cada recurso exista una sola vez en la colección física del pagador, declare `Zone.RESERVA_ORO`, esté bajo su control, sea tipo Oro y pase `puede_interactuar()`. `puede_pagar_accion()`, `Game.puede_pagar()`, `Game.estado_pago_oro()`, la validación previa a elecciones de créditos, la preparación y revalidación del coste Poner y `Game._pagar_coste()` comparten la regla. El paquete físico completo se valida antes del compromiso, cualquier débito virtual o el primer movimiento. Los planes suspendidos conservan UID e identidad de copia y rechazan el recurso previsto si cambia; no sustituyen con otro Oro aunque sea legal. Si los créditos virtuales compatibles pagan el importe íntegro, un Oro protegido que no participa queda fuera de la validación. La consulta sigue pura. El caso legítimo en que la propia fuente es el Oro físico mantiene el orden: paquete validado, compromiso y luego movimiento.

La ejecución roja anterior al arreglo terminó en el `ErrorDeInvariante` de `GameState.mover()` al intentar mover el Oro protegido tras el débito virtual. Después pasaron `tests/test_coste_poner_en_castillo.py` (**47 pruebas, 26 subcasos**), `tests/test_costes.py` (**194 aserciones**), `tests/test_coste_subir.py` (**41 pruebas, 23 subcasos**), las suites directas de Generar Oro (**39 pruebas, 44 subcasos**) y juego/Buscar/Jugar (**74 pruebas, 17 subcasos**). `python tests/run_all.py` pasó **66/66 suites en 72.1 s**, incluidas 640.000 operaciones de fuzz y 2.500 partidas. D30 no cambia D28; la etapa 5 y el verbo siguen pendientes de revisión independiente.

**Alcance.** No se cambia D28: su contrato específico de origen Cementerio para Subir es independiente. Tampoco se conectan cartas ni se modifica el catálogo. La auditoría final cierra `poner_en_castillo` como verbo genérico bajo el contrato documentado y probado; no certifica alineación universal con el DAR.

**Auditoría final (2026-10-03).** La matriz del proyecto registró PASS con evidencia ejecutada para sus 72 escenarios y no dejó defectos abiertos ni dudas que impidan resolver esas filas. La instantánea ampliada de un rechazo real encontró una mutación que no afectaba zonas ni eventos: una activación Poner inválida inicializaba la identidad de copia de la fuente antes de rechazar. La regresión falló antes del arreglo; tras diferir la materialización hasta validar el paquete concreto y antes de abrir decisiones, pasó. La verificación final terminó con `tests/run_all.py` 66/66 suites en 72.0 s (640.000 operaciones de fuzz y 2.500 partidas); los resultados enfocados y estados por escenario están en `Documentacion/auditoria_final_poner_en_castillo.md`. Este cierre es del contrato de implementación auditado, no una declaración de que el DAR enumere literalmente este coste.

**Corrección técnica D30: recursos físicos disjuntos (2026-10-03).** La repetición con `[P protegido por jugandose=True, G legal]` falló antes del arreglo: consulta Poner decía pagable y la activación real aceptaba usar G tanto para el Oro numérico como para `poner_en_castillo`. El mismo patrón se reprodujo al consultar Subir. `puede_interactuar()` hacía que el selector común eligiera G, mientras que los filtros de candidatas excluían `reserva_oro[:n]`, que en cambio señalaba P.

El plan interno `_PlanPagoOro` ahora reúne el plan de créditos con las instancias de Oro físico realmente seleccionadas. Esas UID son la fuente única para excluir cartas candidatas, revalidar un plan pendiente y limitar el movimiento de débito en `Game._pagar_coste()`; también se conservan identidades de copia. La preparación y consulta de Subir usan el mismo paquete que el pago. La regla es de disyunción: una carta física no puede ocupar ambos componentes del coste. Los créditos virtuales compatibles siguen consumiéndose primero; si cubren todo, el paquete físico no reserva cartas ajenas al pago y G puede ser carta de Poner/Subir si cumple los demás requisitos. La consulta sigue pura y el pago no sustituye UID de cartas ni Oro físico fijado por un plan.

Las regresiones de consulta Poner, activación normal Poner y consulta Subir fallaron antes del cambio (True donde se esperaba rechazo; la activación no lanzó `GameError`). Después pasaron Poner (50 pruebas), Subir (43), costes (194 aserciones), Oro virtual (69) y `tests/run_all.py` (66/66 suites en 75.0 s, con 640.000 operaciones de fuzz y 2.500 partidas). No se modifica el texto literal del DAR ni el contrato de Cementerio de D28. D30 y la etapa 5 siguen pendientes de revisión independiente.

### Corrección técnica: finalización coordinada de identidades perezosas (2026-10-03)

Una regresión posterior reprodujo una solicitud válida cuyo origen era un Oro con `identidad_copia=None`, pagado como Oro físico en el mismo coste Poner. El plan capturaba `None`; luego `_activar_habilidad()` inicializaba la fuente y el validador del Oro interpretaba esa inicialización como cambio de copia. Las pruebas rojas por la API normal cubrieron `n=0`, una carta, varios objetivos con orden y una mezcla virtual/física. Otra prueba halló que los Oros físicos no fuente también seguían sin token al suspender orden.

La solución deja intacta la semántica común de `GameState.identidad_copia()` y `GameState.mover()`. Tras validar en modo puro la fuente y todo el paquete, una finalización del plan fija tokens para la fuente y los recursos concretos y actualiza las expectativas guardadas. Si existe una elección de créditos, pasa referencias y tokens de los recursos ya seleccionados; al reanudar, exige esas mismas copias. Los planes que esperan orden exigen tokens capturados para cada objetivo y Oro físico. Una salida y reentrada real sigue invalidando la continuación. Consulta y rechazo inicial no materializan identidades ni cambian estado; `None` nunca funciona como comodín. Este refinamiento es técnico y no constituye criterio interpretativo del DAR.

La matriz reabrió las filas 54, 55, 56, 61, 62 y 71 y registró las pruebas rojas previas. La verificación final pasó Poner-coste (61/61), Subir-coste (43/43), `tests/test_costes.py` (194 aserciones), Oro virtual (26/13/16), límite (54 aserciones), elecciones (53), continuas (39), selector/auditoría Subir (25/43), movimiento/selector/orden Poner (57/40/18) y `python tests/run_all.py` (66/66 suites en 72.8 s; 640.000 operaciones de fuzz y 2.500 partidas). La matriz completa quedó en 72 PASS y ningún defecto abierto. D30 no cambia D28; esta coordinación técnica no se atribuye al DAR ni altera el contrato de cambio de copia.

La prueba confirma el defecto para la fuente Oro construida con `identidad_copia=None` en la ruta real de activación; no verifica su frecuencia en partidas normales.

## D31 — Las entradas capturan tareas simultáneas y reutilizan la continuación común

**Texto literal del DAR.** La sección 7.4 establece que el jugador activo declara y ordena sus habilidades simultáneas, y después lo hace el oponente; dentro de cada grupo el orden es directo. Las secciones 7.2–7.3 sustentan el inicio de continuas al entrar y la espera del efecto según sus reglas de resolución. El DAR consultado no define una interfaz técnica de elección de subconjunto para disparadores de `poner_en_juego` ni una frecuencia genérica de observación de una entrada múltiple.

**Criterio interpretativo recibido del usuario/especialista.** La declaración simultánea debe incluir todos los disparadores obligatorios y solo puede omitir los opcionales; omitir un disparador opcional no equivale a cancelarlo. El usuario decidió que el jugador declara el subconjunto y luego ordena las tareas aceptadas, incluso si hay una sola opcional. Una entrada múltiple mueve primero el lote permitido y procesa luego las entradas; continuas nuevas del lote no bloquean a sus compañeras, pero afectan colocaciones posteriores. Una tarea capturada conserva su copia, controlador y contexto si la fuente sale; condiciones expresas de presencia/control/interacción se validan donde la acción las necesita. También se adoptó que dos tareas inicialmente pagables pueden declararse aunque compartan recurso: no se reserva; la segunda se descarta sin uso ni pago si ya no puede pagar al llegar su Paso A. Son criterios recibidos/adoptados por el usuario, no verificación oficial independiente.

**Contrato técnico.** El coordinador `_registrar_y_disparar_etb_lote()` captura ETB propios y observadores declarativos `evento="entrada"`; los observadores requieren `frecuencia_entrada="por_carta"` o `"por_lote"` y pueden declarar tipos admitidos. Las tareas se agrupan APNAP usando `state.turno_de`. `opcional` es el único metadato admitido y debe ser booleano estricto; si falta, la tarea es obligatoria. Al iniciar el bloque de cada jugador se fija el universo que era legal y pagable en ese momento; luego la elección CARTAS común debe incluir todas las obligatorias y puede incluir cualquier subconjunto de opcionales. Después, las aceptadas usan la elección ORDEN existente; una única opcional también requiere declarar aceptar/omitir. La ausencia inicial de recursos no se remedia con lo producido por tareas previas del mismo bloque. Los costes declarados se consultan con la infraestructura común y el programa los paga en su Paso B mediante `op="pagar_coste_disparador"`; este perfil provisional admite Oro y Descartar. No se crean una pila general de respuestas ni una cola paralela.

Las continuaciones se encadenan con `EleccionPendiente.programa_restante`: el resto del programa de la tarea actual concluye antes de despachar la siguiente tarea del bloque, y el programa exterior corre después de los bloques. Una elección anidada no repite movimientos ni tareas. Las capturas guardan referencia, UID, identidad de copia, controlador y contexto de entrada; el estado actual de la copia no sustituye el disparador capturado.

**Defectos reproducidos y correcciones.** Las regresiones históricas `test_26_resto_del_etb_termina_antes_del_siguiente_disparador` y la omisión obligatoria siguen cubiertas: orden de programa `[4,8,16]` y suma 1+2+8 para ambos jugadores activos. En esta etapa, `test_30_opcional_unica_exige_decision_y_puede_aceptarse` falló primero al registrar la declaración porque `opcional` no estaba soportado; era capacidad nueva pendiente, no defecto previo. `test_34_modo_se_decide_antes_del_coste_y_pago_suspendido_reanuda_una_vez` encontró que el contexto reservado de coste se perdía al reanudar `elegir_entre`; se conservó en la elección existente y se restaura solo al reejecutar ese paso. También se aisló ese contexto de los verbos ordinarios para no pasarles argumentos ajenos. La regresión adicional `test_43_orden_solo_incluye_obligatorias_y_opcionales_aceptadas` falló porque ORDEN reconstruía candidatas desde todas las capturas e incluía una opcional omitida; el helper ahora recibe solo los tokens aceptados y la prueba pasa. `test_14_cambio_de_supresion_despues_de_capturar_no_cancela_tarea` conserva el contrato técnico anterior: la aptitud para que el evento dispare se fija en la captura; las condiciones y costes declarados sí se revalidan antes del Paso A. No se atribuye ninguno de estos contratos interpretativos a verificación oficial independiente.

**Corrección técnica de revisión independiente CP-001 (2026-10-04).** Primero, la revisión reprodujo por la entrada normal eludir el coste declarado al omitir `pagar_coste_disparador`, y cobrar dos veces al repetirlo. El recorrido de cada tarea ahora transporta su propio estado de pago por la continuación existente: el programa puede elegir modo antes de pagar, pero no ejecutar su beneficio ni finalizar la tarea sin el coste íntegro; un segundo paso de pago rechaza antes de otro débito. Las elecciones de crédito/carta y las tareas anidadas no comparten estado global. El motor etiqueta solo los parámetros de contexto que él inyecta al transportar el recorrido; así preserva parámetros legítimos del programa con nombres coincidentes, como `fuente_uid`. Segundo, la revisión reprodujo que el campo de uso en `CardInst` se limpiaba cuando salía la fuente, liberando una tarea ya capturada de la misma copia. El compromiso de `una_vez_por_turno` se registra ahora en un conjunto de Game por `(identidad de copia, clave de habilidad, turno)` antes de ejecutar la tarea. La cuota persiste para tareas capturadas aunque la fuente salga o reingrese; la marca antigua no se asigna a la copia nueva. Esto no altera la posibilidad de que tareas se declaren en común y la posterior sea descartada si pierde legalidad antes de empezar, según decisión expresa del usuario. Estas son soluciones técnicas del proyecto bajo el contrato CP-001 provisional, no nuevas reglas oficiales.

**Verificación.** Para esta corrección, `tests/test_poner_en_juego_disparadores.py`: 54/54; Poner unitario/selector/disparadores: 120/120; suites cruzadas de Oro Pagado, su selector, Buscar → Oro Pagado y Tablas del Juramento: 135/135, más 110 aserciones de `test_jugar_sin_coste.py`; `tests/test_costes.py`: 194 aserciones, 0 fallos; `test_triggers.py`: 44, `test_elecciones.py`: 53 y `test_programas.py`: 396 aserciones, todos con 0 fallos; `compileall` terminó sin errores. `python tests/run_all.py` pasó 71/71 suites en 79,1 s, incluidas 640.000 operaciones de fuzz y 2.500 partidas. La matriz CP-001 identifica evidencia por escenario. La implementación adopta el contrato provisional, no confirma oficialmente los criterios recibidos y no cierra `poner_en_juego`.


## Registro provisional CP-001 — Especialista C (2026-10-04)

El usuario aportó el criterio del **Especialista C** sobre Lamec #131 y Paladín del Fuego Blanco #150. Se conserva el informe original y el análisis de respaldo en [CP-001](criterios_provisionales/CP-001_opcionalidad_habilidades_simultaneas/caso.md); el [registro maestro](criterios_provisionales/README.md) separa criterio recibido, implementación y verificación normativa.

El criterio propone comprobar legalidad al declarar el bloque, no esperar recursos futuros, revalidar antes de pagar y no retractarse de una opcional aceptada que siga siendo legal. Es provisional; no se presenta como ruling oficial exacto. La etapa actual implementa opcionalidad explícita y pago revalidado con regresiones CP-001; el estado y resultados por escenario están en la matriz. No se modifica el catálogo ni se declara cerrado `poner_en_juego`.

## D32 — Entradas por efecto de Armas y Oros en `poner_en_juego`

**Texto literal consultado del DAR local.** DAR §3.2 y el Glosario Portar requieren que un Arma tenga un Aliado Portador válido; la capacidad actual del proyecto representa una Arma por Aliado. El Glosario manda al Cementerio del dueño el Arma que intenta entrar sin Portador válido. DAR §3.5 pone los Oros que entran en juego en Reserva y distingue esa colocación del pago en Oro Pagado. DAR §7.4 mantiene la declaración y orden APNAP con orden directo dentro de cada jugador. El DAR consultado no prescribe la interfaz técnica de esta habilidad genérica ni resuelve literalmente los dos casos competitivos/simultáneos descritos abajo.

**Criterios interpretativos recibidos/adoptados del usuario/especialista.** Sin Portador legal inicialmente, el Arma no inicia el intento y permanece en origen; si un Portador designado era legal y pierde legalidad durante la espera, el Arma va al Cementerio de su dueño, sin ETB; cambiar Defensa↔Ataque no invalida por sí mismo al Portador. Si varias Armas compiten por el único cupo de un Portador inicialmente legal, el controlador elige cuál entra y las restantes van al Cementerio de sus dueños, sin prioridad por el orden de selección (CP-002). Para P y W seleccionados desde Mano en el mismo lote, la rectificación CP-003 adoptada fija que P todavía no es Portador mientras está fuera del juego al validar: P entra y W permanece en Mano si el efecto admite resolución parcial, con o sin `portador=P.uid`. La designación no crea legalidad ni inicia un intento. La respuesta inicial que enviaba W al Cementerio quedó sustituida y se conserva solo como antecedente. El caso P+W no tiene ruling oficial específico localizado; es una interpretación provisional adoptada por el usuario, no confirmación oficial.

**Contrato técnico adoptado.** `poner_en_juego` conserva una ruta común y el coordinador común de entradas. Armas van a Apoyo y se anexan a un Aliado legal en Defensa/Ataque controlado por el destinatario; Oro genérico va a Reserva. Fuente causal, objetivo, Portador y destinatario se conservan por separado. El movimiento no llama `_jugar_carta()`, no paga coste impreso, no declara jugada, no dispara «cuando juegues» ni consume la cuota de Oro natural. Una entrada desde fuera del juego participa del lote y dispara continuas/ETB; Reserva→Oro Pagado usa `poner_en_oro_pagado` y no inventa otra entrada. Las referencias/capturas obsoletas se rechazan sin sustituciones; un Portador que pierde legalidad reglamentaria se trata según el criterio recibido.

**Corrección de implementación durante etapa 5.** La regresión `test_11_dos_armas_compiten_y_el_elector_decide_sin_prioridad_de_seleccion` abrió correctamente la elección, pero al confirmar falló porque cada Arma conservaba un diccionario distinto para el mismo UID de Portador. El fijador de identidad actualizaba solo el primer diccionario por UID; el segundo quedaba con token `None` y la revalidación lo interpretaba como transición no registrada. `_fijar_identidades_plan_portadores()` ahora captura una identidad por UID física y la copia junto al mismo cursor a cada captura independiente; referencias distintas con una misma UID se rechazan técnicamente. En esta corrección CP-003, la regresión ampliada de `test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro` reprodujo cuatro fallos: la designación explícita clasificaba falta inicial de Portador como pérdida posterior y enviaba W a Cementerio. El plan ya no crea `portador_futuro` para un Aliado que aún está fuera del juego; solamente los Portadores legalmente capturados al inicio pueden después perder legalidad y desviar el Arma. También se añadieron pruebas de ETB suspendido y otra entrada legal independiente. La suite P5 pasó 35/35; las suites cruzadas afectadas, 405/405; `tests/test_costes.py`, 194 aserciones; `py_compile` terminó sin errores y `tests/run_all.py` pasó 72/72 suites en 83,3 s. Esta etapa no cierra el verbo ni su auditoría independiente.

**Verificación específica de la corrección CP-003.** La matriz [matriz_correccion_etapa5.md](criterios_provisionales/CP-003_aliado_y_arma_entrada_simultanea/matriz_correccion_etapa5.md) registra los 15 escenarios: 15 PASS, 0 FAIL y 0 pendientes. La prueba roja previa falló en las cuatro variantes P0/P1 × P,W/W,P con `portador=P.uid`; después de corregir, P5 pasó 35/35, las suites cruzadas 405/405, `tests/test_costes.py` 194 aserciones, `py_compile` código 0 y la suite general 72/72 en 83,3 s. Los resultados verifican el contrato del proyecto; no confirman un ruling oficial ni cierran la auditoría etapa 6.
