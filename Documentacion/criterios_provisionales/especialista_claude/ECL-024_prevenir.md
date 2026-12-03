# ECL-024 — Prevenir: #268, Colapso Global, «un Oro» y revisión de CP-079/CP-080
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-19. Interpretación de IA; no ruling oficial.
Consulta origen: F3 etapa 8B, DUDAS 4, 5 y 6 (`Documentacion/jugabilidad/F3_etapa_8B.md:96-104`); revisión de CP-079 y CP-080.

## Pregunta

1. #268 Jinete del Hambre: «además tu oponente Descarta una carta», ¿solo con el modo Robar o con ambos modos?
2. #276/#291 Colapso Global: «busque cartas» sin zona, ¿qué zonas cubre? Relación con E.COLAPSO.
3. Prevenir «un Oro» cuando un mismo paso pone varios Oros en juego.
4. Revisión de CP-079 y CP-080 frente al DAR, ECL-009 y ECL-016.

## Fuentes consultadas (archivo:líneas; texto de carta con número)

- DAR: `05_fases.md:92-110` (C4 y C4.1); `06_jugar_cartas.md:8-11` (Paso A: se elige el efecto); `08_glosario.md:58-72` (Buscar), `:208-210` (Desterrar, sale del juego), `:214-217` (Destruir), `:289-295` (Hasta), `:339-348` (Luego), `:349-357` (Mirar), `:361-370` (Mostrar), `:412-415` (Prevenir), `:444-466` (Respuesta), `:492-494` (Subir, sale del juego).
- Cartas (`myl_vigilantes.sqlite`):
  - #268 Jinete del Hambre: «Exhumar. Indestructible. Una vez por turno, puedes Desterrar una carta de tu mano para prevenir que un Jinete salga del juego o Robar una carta. Si controlas otro Jinete, además tu oponente Descarta una carta. Si controlas cuatro Aliados Jinete, …» (texto verificado; coincide con la consulta).
  - #266 Jinete de la Peste: «Una vez por turno, busca en un Castillo dos cartas … y Destiérralas. Si controlas otro Jinete, además Roba una carta.»
  - #267 Jinete de la Guerra: «Una vez en tu turno, puedes Destruir hasta una carta de coste 1 o menos. Si controlas otro Jinete, además busca … un Jinete y ponlo en tu mano.»
  - #276/#291 Colapso Global: «En respuesta a que tu oponente fuera a mirar tu mano o buscar cartas en un Castillo, puedes Desterrar una carta de tu mano para jugarlo sin pagar su coste. Prevén que tu oponente mire tu mano o busque cartas y tú Robas una carta.»
  - #131 Lamec: «… para prevenir que un Oro sea puesto en juego por un efecto oponente.»
  - #243 Gehena (mira la mano rival y busca dos veces en un mismo efecto); #029 Gran Dragón (mira la mano rival y pone un Oro en el mismo ETB); #022/#044 El Arca y #232 (buscar un Oro y ponerlo en Oro Pagado); #278/#295 Duelo Espacial («no puede ser prevenido»).
- Criterios: ECL-009 D8, D8.1, D8.5, D9.1, D9.2, D9.4, D10, Q16 y su adopción (`F3_adopciones.md:132-142`); ECL-010 E.COLAPSO y E.BUSCAR_REEMPL (`ECL-010:308-365`) y su adopción (`F4_adopciones.md:15-18`); ECL-010 E.ADAN1 (excluye a la propia carta, condición en E); ECL-016 Q1, ECL-017 Q1 (`F3_adopciones.md:172-186`); CP-078, CP-079, CP-080; código: `myl/engine/game.py:11789-11819` (`_eventos_de_paso`, `_saldria_del_juego`), `myl/engine/efectos.py:12039-12056` (`_evento_prevenido`).

## DAR literal (citas breves)

- Prevenir (`08:413-414`): «impedir que se realice una acción de juego en particular».
- Paso A (`06:10-11`): «se elige el efecto que vas a realizar en caso de ser necesario».
- Buscar (`08:60-62`): «Si una carta no indica en que Zona … se debe realizar en el Castillo del controlador del efecto». `08:63-64`: va a la mano «a menos que se especifique lo contrario». `08:71-72`: buscar en un Castillo obliga a barajarlo «se haya encontrado o no».
- Mirar (`08:350-353`): mirar es observar por acciones del propio jugador; si el oponente muestra, no es mirar.
- Sale del juego: Destruida (`08:217`), Desterrada desde Líneas, Reserva u Oro Pagado (`08:209-210`), Subida a la mano (`08:494`).
- Luego (`08:341-343`): si lo anterior no se resuelve en su totalidad, no se hace lo posterior.
- C4 (`05:96-101`): b) se juegan cartas «En la Asignación de Daño»; c) reglas de daño; d) disparadas. C4.1 (`05:103-106`): el atacante con más Fuerza destruye al bloqueador y la diferencia es el daño; la suma «pasará al Castillo oponente como un solo daño total».
- El DAR no regula el alcance de «además» ni de «un X» en una prevención: los puntos 1 y 3 son interpretación.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)

- **ECL-009 D8/D8.1** (adoptado): prevención en el Paso D del marco; ventana de evento solo para acciones sin marco. Se respeta.
- **ECL-009 D9.1/D9.2** (adoptado): se omite solo lo prevenido; la prevención de «una carta» protege frente a todas las acciones de ese marco, y solo de ese marco. Se aplica por analogía en los puntos 3 y 4.
- **ECL-009 D9.4** (adoptado, media): prevenir el daño de un Aliado elimina su aportación; no impide la destrucción. Se respeta.
- **ECL-009 D10** y **E.COLAPSO** (adoptados): Colapso no se ofrece contra #278. Se respeta.
- **ECL-010 E.COLAPSO** (adoptado, `F4_adopciones.md:18`, y su texto `ECL-010:342-343`): la vía gratuita solo frente a mirar tu Mano o buscar en un Castillo; pagando 1, la prevención «cubre además las búsquedas en otras zonas». **Responde ya al punto 2**; se aplica.
- **ECL-010 E.ADAN1** (adoptado): «otro» excluye a la propia carta; la condición se evalúa en E al llegar a la frase. Se aplica al punto 1.
- **ECL-016 Q1 / ECL-017 Q1** (usuario): daño y destrucciones de C4.c en un solo bloque; disparadas nacidas durante un efecto, al terminar el efecto. Se respetan.
- **CP-080, último punto** («un paso con varios Oros se omite entero») y su contrato «cada prevención se gasta con la primera acción»: es una elección conservadora del implementador, no de un ECL. **Conflicto parcial** con D9.2 (ver puntos 3 y 4). No lo sustituyo; lo elevo.

## Interpretación y razonamiento

### 1. #268: alcance de «además»

- (a) DAR literal: nada sobre «además». El Paso A elige el efecto (`06:10-11`).
- (b) Interpretación: la habilidad es una sola cláusula con un coste («Desterrar una carta de tu mano para …») y dos modos unidos por «o». La frase siguiente es independiente y empieza por una condición propia («Si controlas otro Jinete»). «Además» añade al **efecto de la habilidad**, sea cual sea el modo elegido. Tres apoyos:
  1. La plantilla del ciclo: #266 y #267 usan la misma frase («Si controlas otro Jinete, además …») como bonificación de **cada uso** de la habilidad de la frase anterior.
  2. Si el bono solo siguiera al último modo, el texto lo habría integrado en ese modo («o Robar una carta y tu oponente Descarta …»); separarlo en otra oración con su condición lo vincula a la habilidad entera.
  3. La lectura «solo Robar» descansa en la proximidad sintáctica, que no basta frente a la plantilla del ciclo.
- Consecuencias:
  - Modo prevenir: el Descarte es una parte unida a la prevención, como «y». No cuenta para el umbral de la respuesta (ECL-009 Q16.3). Si la prevención acaba sin efecto (Q16.6), el Descarte se resuelve igual.
  - La condición se evalúa en E al llegar a la frase. «Otro Jinete» = un Jinete distinto de este #268, propio («controlas»); vale el Jinete protegido si sigue bajo su control.
  - Disparadas nacidas por el Descarte (p. ej., «descartado por un Aliado», ECL-018): se declaran al terminar el efecto de #268 (ECL-017 Q1). Dentro de la ventana de C4 eso ocurre antes de C4.c.
  - El rival elige qué descarta (lo hace el jugador que Descarta), en E.
- (c) Contrato: añadir al programa de #268, después del bloque de modos y fuera de él, el paso condicional `si_controlas{filtro: jinete, excluir_fuente: true}` → `descartar{jugador: rival, n: 1}`, aplicable a ambos modos.
- **Confianza: media.** **Motor:** sí, al conectar el modo Robar y la cláusula condicional (hoy #268 está parcial). No cambia lo ya implementado.

### 2. Colapso Global: «busque cartas»

- (a) DAR literal: `08:60-62` fija dónde **busca un efecto** que no indica zona (el Castillo de su controlador). No regula el alcance de una prevención que **describe** una búsqueda ajena.
- (b) Interpretación: el criterio ya adoptado (ECL-010 E.COLAPSO) decide: la prevención cubre las búsquedas del oponente **en cualquier zona** (cualquier Castillo, Cementerio o zona donde busque), y la vía gratuita solo existe frente a mirar tu Mano o buscar en **un** Castillo (propio o rival). `08:60-62` no lo contradice: es una regla de ejecución de la búsqueda, no de alcance de otra carta. Precisiones:
  - «Tu oponente» es el controlador del efecto que busca o mira (CP-080 y ECL-015 Q2). No cubre efectos propios ni búsquedas que el oponente te haga hacer a ti.
  - «Mire tu mano» es `mirar` de tu Mano (`08:350-353`). Que te obliguen a **mostrar** la Mano no es mirar (`08:351-353`, `08:362`): no se cubre.
  - Vía gratuita: hace falta certeza en el Paso D de que la búsqueda será en un Castillo (zona fijada en el texto o elegida en el Paso A). Si la zona se elige en E entre Castillo y Cementerio, solo se ofrece la vía pagando 1 (conservador, Q16.2).
  - Una búsqueda prevenida no se realiza; por tanto tampoco hay barajado por `08:71-72`, ni la carta se muestra. Lilith (#091) ya disparada no se deshace (E.BUSCAR_REEMPL).
  - E.COLAPSO: la vía gratuita es coste alternativo y «sin pagar su coste» (#174, #116, #208, #211/#272); su condición de ventana es `mirar_mano | buscar_castillo`. Sigue pendiente añadirla a `costes_alternativos.json` (ya autorizado en F4).
- (c) Contrato: el evento `buscar` del marco lleva la zona (`buscar{zona}`); la vía gratuita exige `zona ∈ castillos` certera en D; la prevención cubre `buscar` en cualquier zona. El modelado actual de 8B («cualquier zona») es correcto para la prevención.
- **Confianza: alta** en la prevención (criterio adoptado); media en «zona elegida en E».
- **Motor:** no en la prevención; sí al conectar #276/#291 (vía gratuita condicionada a Castillo, `costes_alternativos.json`, `jugada_sin_pagar_coste`).

### 3. «Un Oro» con varios Oros en un paso

- (a) DAR literal: prevenir impide «una acción de juego en particular» (`08:413`). El texto de #131 dice «un Oro».
- (b) Interpretación: «un Oro» es un objeto, como «una carta» en D9.2 y como «hasta dos Aliados» en D9.2. Se previene la entrada de **un solo Oro**; los demás Oros del mismo paso entran. Omitir el paso entero previene más de lo que el texto dice.
  - Qué Oro: si los Oros son objetos identificados en D (objetivos de una zona pública fijados en el Paso A), el controlador de #131 elige uno en el Paso A de su respuesta. Si no están identificados (zona oculta o elección en E), se previene el **primero** que ese marco vaya a poner en juego en el orden de ejecución.
  - Luego: si el paso prevenido parcialmente va antes de un Luego, lo anterior no se resolvió en su totalidad y lo posterior no se hace (`08:341-343`; D9.1).
  - Paso «buscar un Oro y ponerlo en tu Oro Pagado» (#022/#044, #232) frente a #131: Lamec previene la **entrada en juego**, no la búsqueda. La búsqueda ocurre (y el barajado de `08:71-72`), y el Oro encontrado se queda en su zona de origen: no va a la Mano, porque el destino especificado era el Oro Pagado (`08:63-64`) y la entrada está prevenida. Confianza media-baja.
  - En el catálogo actual ningún paso pone más de un Oro a la vez (#170 «pon uno de ellos»). La diferencia hoy es casi teórica.
- (c) Contrato: `Prevencion(evento="oro_puesto_en_juego", cupo=1)`. El hook consume la prevención con el primer Oro que entraría y deja entrar al resto; en `buscar` con destino Oro Pagado, se ejecuta la búsqueda y se omite solo el movimiento al Oro Pagado (la carta queda en su zona).
- **Confianza: media** (un Oro); media-baja (buscar + poner).
- **Motor:** sí, cambio pequeño. Conflicta con el último punto de CP-080 (decisión conservadora del implementador; ver Decisiones).

### 4. Revisión de CP-079 y CP-080

**CP-079: sin contradicción con el DAR ni con ECL-009/ECL-016.** Ubicación entre C4.b y C4.c, defensor primero, reglas del Paso D: es exactamente ECL-009 D8 adoptado. Prevención por Aliado sin impedir la destrucción: D9.4. Daño y destrucciones en un solo bloque en C4.c y disparadas en C4.d: ECL-016 Q1. Observaciones:
- **Daño de un atacante cuyo bloqueador se protege (#268):** si se previene que el bloqueador salga del juego, la diferencia de Fuerzas sigue siendo daño al Castillo (`05:103-106`). Prevenir la salida no quita daño. Conviene un test.
- **Fuerzas iguales:** prevenir la salida de uno no salva al otro; ambos siguen comparándose y solo se omite la destrucción del protegido.
- **Fuerzas que cambian en la ventana:** el plan de daño debe recalcularse en `dano_combate_resolver` tras las respuestas, y los objetos de las prevenciones se revalidan (Q16.6). Si una respuesta de la ventana cambia Fuerzas (cartas de C4.b, si las hubiera), la prevención de «daño» de un Aliado que ya no aporta daño queda sin efecto.
- **Hueco (no duda):** `salir_del_juego` frente a efectos cubre destruir, desterrar y barajar (`game.py`, `_saldria_del_juego`), pero no **subir a la mano** (`08:494`, «Sale del juego»). Hay que añadir `subir` (y cualquier verbo que mueva una carta en juego fuera del juego).
- **Modo `siempre`** (duda 7 de 8B): abrir la ventana solo cuando alguien puede responder revela al rival que un jugador tiene una respuesta. No contradice el DAR. Es una decisión técnica del director, en coherencia con lo que el modo `siempre` hace en el Paso D ordinario.

**CP-080: coherente con D8.1 en la ubicación** (Paso D del marco, sin ventana propia; el Oro bajado por regla no abre ventana). Dos desviaciones respecto de D9.2:
- **Alcance dentro del marco.** CP-080 gasta cada prevención con la primera acción cubierta. Es correcto para #131 («un Oro», punto 3). Para Colapso, «Prevén que tu oponente mire tu mano o busque cartas» describe la actividad, no una acción contable. Como en D9.2 («todas las acciones de ese efecto»), debería cubrir **todas** las miradas de tu Mano y **todas** las búsquedas del oponente en ese marco, y solo en ese marco.
- **«o» en Colapso.** Prevenir que el oponente «mire tu mano o busque cartas» es impedir ambas cosas. Si el marco hace las dos (#243 Gehena, que además busca dos veces; #029 Gran Dragón mira y pone un Oro), Colapso debe prevenir todas las miradas de la Mano y todas las búsquedas de ese marco. Hoy la respuesta declara un único `respuesta.evento` y cubre una sola acción. Para el umbral basta con que exista una de las dos.
- Lo demás de CP-080 se respeta: «efecto oponente», nada tras un Luego, omisión parcial sin anulación ni devolución de costes, #278 inmune (D10).
- **Confianza:** media (alcance de Colapso); alta en que CP-079 respeta ECL-009/ECL-016.
- **Motor:** sí. Colapso necesita `eventos: {mirar_mano, buscar}` con cupo ilimitado dentro del marco; #131 con cupo 1 por Oro; `subir` en `salir_del_juego`.

## Respuesta

1. **#268:** «además tu oponente Descarta una carta» se aplica a **ambos modos** (prevenir y Robar), si al llegar a la frase en E controlas otro Jinete distinto de este. En el modo prevenir es una parte independiente: no cuenta para el umbral y se resuelve aunque la prevención quede sin efecto.
2. **Colapso:** ya decidido por E.COLAPSO (adoptado). La prevención cubre las búsquedas del oponente en cualquier zona y las miradas de tu Mano. La vía gratuita (coste alternativo, «sin pagar su coste») solo frente a mirar tu Mano o buscar en un Castillo con certeza en D. Mostrar no es mirar. Una búsqueda prevenida no baraja.
3. **«Un Oro»:** se previene **un** Oro; el resto del paso entra. Si los Oros están identificados, el controlador de #131 elige uno en el Paso A; si no, el primero. En «buscar un Oro y ponerlo en Oro Pagado» solo se impide la entrada: la búsqueda (y el barajado) ocurren y la carta se queda en su origen.
4. **CP-079:** conforme. Falta el hueco de `subir` y conviene probar «bloqueador protegido, daño igual al Castillo». **CP-080:** conforme en la ubicación. Colapso debe prevenir todas las miradas de tu Mano y todas las búsquedas del marco (ambos eventos), no la primera acción de un solo evento. El último punto de CP-080 cambia según el punto 3.

## Confianza: media — por pregunta: 1 media; 2 alta (adoptado) / media («zona elegida en E»); 3 media / media-baja (buscar + poner); 4 alta (CP-079) / media (alcance de Colapso).

## Alternativas descartadas y riesgo si fueran las correctas

| Alternativa | Por qué se descarta | Riesgo |
|---|---|---|
| #268: «además» solo con Robar | Contradice la plantilla de #266/#267; separa el bono en otra oración | Bajo: el modo prevenir daría un Descarte de más |
| Colapso: «busque cartas» = solo Castillo (`08:60-62`) | La regla trata dónde busca un efecto, no el alcance de otra carta; ECL-010 adoptado | Bajo: Colapso pagando 1 cubriría de más |
| «Un Oro» = el paso entero (CP-080 actual) | Previene más de un objeto; contradice «un» y D9.2 | Bajo en el catálogo actual (no hay pasos de varios Oros) |
| Lamec impide también la búsqueda | Lamec habla de entrar en juego, no de buscar | Medio: la búsqueda no barajaría ni mostraría |
| Colapso: un solo evento y una sola acción | Contradice «o» en contexto negativo y D9.2 | Medio contra Gehena y Gran Dragón |

## Contrato técnico sugerido para el motor (no normativo)

1. `Prevencion` sin objeto: `eventos: frozenset` y `cupo: int | None` (None = todas las acciones del marco). #131: `{oro_puesto_en_juego}`, cupo 1. #276/#291: `{mirar_mano, buscar}`, cupo None. `_evento_prevenido` descuenta cupo por acción.
2. Paso con varios Oros: el hook filtra las cartas que entrarían y omite solo la primera (o la elegida en el Paso A si son objetivos).
3. `buscar` con destino Oro Pagado frente a `oro_puesto_en_juego`: ejecuta la búsqueda y el barajado y omite el movimiento (la carta queda en su zona). Frente a `buscar`: omite el paso entero (sin barajado).
4. `_saldria_del_juego`: añadir `subir` (y los verbos que saquen del juego).
5. #268: paso condicional fuera de los modos, `si_controlas{jinete, excluir_fuente}` → el rival descarta 1, en ambos modos.
6. #276/#291: `costes_alternativos.json` con `condicion_ventana: mirar_mano | buscar_castillo`, zona certera en D; `jugada_sin_pagar_coste=True`.

## Casos de prueba sugeridos (entrada → resultado esperado)

1. P0 con #268 y otro Jinete usa el modo Robar → roba 1 y P1 descarta 1.
2. P0 con #268 y otro Jinete previene, en la ventana de C4, la destrucción de ese Jinete → el Jinete sigue en juego y P1 descarta 1 antes de C4.c.
3. Igual que 2, pero el Jinete protegido sale del juego por otra respuesta antes del E de #268 → la prevención queda sin efecto; P1 descarta 1 solo si P0 sigue controlando otro Jinete.
4. P0 controla solo #268 y usa cualquier modo → no hay Descarte.
5. P1 juega Gehena contra P0, que juega Colapso → no mira la Mano ni hace ninguna de las dos búsquedas; no se baraja ningún Castillo; P0 roba 1; el resto (nombrar) se resuelve.
6. P1 juega un efecto que busca en un Cementerio; P0 tiene Colapso → solo se ofrece pagando 1; si se juega, la búsqueda no ocurre.
7. P1 obliga a P0 a mostrar su Mano → Colapso no se ofrece.
8. P1 busca un Oro en su Castillo y lo pone en Oro Pagado (El Arca); P0 responde con #131 → el Castillo se baraja, el Oro se queda en el Castillo y no va a la Mano ni al Oro Pagado.
9. Fixture: un paso pone dos Oros; P0 responde con #131 → entra uno solo, el otro no; con un Luego después, lo posterior no se hace.
10. Bloqueador Jinete (Fuerza 2) frente a un atacante de Fuerza 4; se previene la salida del Jinete → el Jinete sigue en juego y el Castillo defensor recibe 2.
11. Efecto de P1 que sube a la Mano a un Jinete de P0 → #268 se ofrece (`salir_del_juego`).
12. Colapso frente a #278 (no puede ser prevenido) → no se ofrece por ninguna vía (regresión, D10).

## Preguntas que solo el usuario puede decidir (si las hay)

1. **#268:** ¿el Descarte condicional se aplica a ambos modos (propuesta) o solo a Robar?
2. **«Un Oro» (CP-080):** ¿prevenir un solo Oro y dejar entrar el resto (propuesta) o mantener la omisión del paso entero?
3. **Lamec frente a «buscar un Oro y ponerlo en Oro Pagado»:** ¿la búsqueda y el barajado ocurren y el Oro se queda en su origen (propuesta), o se omite todo el paso como ahora?
4. **Colapso:** ¿previene todas las miradas de tu Mano y todas las búsquedas del oponente en ese marco (propuesta), o una sola acción de un solo evento como ahora?
5. (Director, técnica) Modo `siempre` en la ventana de C4: ¿abrirla siempre para no revelar que alguien tiene respuesta?
