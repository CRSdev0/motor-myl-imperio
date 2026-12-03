# CONSULTA 02 — Habilidades continuas, activadas y ventana de respuesta

**Destinatario:** especialista de reglas de *Ángeles y Demonios: Vigilantes*
**Solicitante:** equipo de desarrollo del simulador (`C:\Users\Zek\Desktop\Pruebas_Anonimo`)
**Fecha:** 2026-09-26
**Documento previo relacionado:** `docs/dar/resolucion_reglas_6b.md` (dictamen D1–D6)
**Motivo de la consulta:** el pool de 200 cartas está clasificado al 100% y el motor ejecuta
correctamente los 6 primeros programas de carta, pero **no puede avanzar** porque las
habilidades continuas y activadas no tienen dictamen escrito. Resolverlas por sentido común
es exactamente el error que este proyecto existe para evitar.

---

## 1. Fuentes autorizadas

En este orden de preferencia:

1. `docs/dar/secciones/` — DAR oficial por secciones, abril 2026 (incluye `08_glosario.md`).
2. `Especialista/fe_de_erratas_extracted.txt` — Fe de Erratas oficial, mayo 2026.
3. `Especialista/COMPENDIO_REGLAS_IMPERIO_VIGILANTES.md` — solo como apoyo; si discrepa del
   DAR, **manda el DAR**.

Citar siempre **archivo y línea**, entrecomillando el pasaje. Una afirmación sin cita se
considerará no respondida.

## 2. Reglas de fondo (obligatorias)

1. **No completes lo que el DAR no dice.** Si la respuesta no está en el DAR ni en la Fe de
   Erratas, responde literalmente `NO DETERMINADO POR EL DAR`, explica qué tendría que decir
   la Fe de Erratas para cerrarlo, y proposes el **valor por defecto más conservador** que
   pueda implementarse sin inventar reglas. Esto es lo más importante de toda la consulta:
   preferimos un default declarado a una interpretación disfrazada de norma.
2. **Separa "el texto dice X" de "el motor hace Y".** Si el comportamiento actual del motor
   contradice al DAR, dilo explícitamente, aunque obligue a decir que el código está mal.
3. **Cita el término del glosario que aplica.** Buena parte de estas dudas se resuelven notando
   que el DAR ya define "afectado", "Cancelar", "Barajar" o "habilidad" de un modo concreto.
4. **No escribas código de motor.** Documento y casos de prueba, nada más.
5. Marca cada pregunta como **BLOQUEANTE** (no se puede seguir sin ella) o **SECUNDARIA**
   (se puede posponer con un default declarado).

## 3. Qué hace el motor hoy (para que valides o corrijas)

Verificado con tests, no es teorico::

- Un Oro **nunca se juega**: se pone en juego en la Reserva. Su "Cuando entra en juego"
  dispara al ponerlo, no al jugarlo.
- El ETB dispara **después** de que la carta entre en su zona, y ve la carta ya colocada.
- "Una vez por turno" se lleva por **instancia en juego**, y se reinicia si la carta cambia
  de zona (Glosario, "Copia").
- "Indestructible" y "Indesterrable" son keywords distintas, con efectos distintos.
- Al **buscar** en un Castillo, ese Castillo se baraja siempre después, se encuentre o no.
  La elección de qué carta se lleva la hace el controlador del efecto; hoy, si no se le pasa
  una selección explícita, el motor coge la primera carta válida y **lo registra en el log**
  como elección automática.
- El "hasta N" se aplica hoy con el máximo, sin ofrecer la elección de tomar menos.
- La destrucción en masa respeta Indestructible.

## 4. Cartas implicadas (textos verbatim de la base de datos)

```
#026 Trono del Dragón [Oro, coste 0]
Cuando entra en juego, Baraja dos cartas de tu mano y Roba tres cartas. Si controlas tres o
más Aliados de la misma Raza, tus Aliados ganan 1 de Fuerza y no pueden ser afectados por
habilidades de cartas fuera del juego mientras atacan.

#045 Libro de Enoc [Oro, coste 0]
Cuando entra en juego, Roba una carta. Si está en tu Reserva, los jugadores no pueden jugar
cartas o utilizar habilidades de cartas que estén en su Cementerio o Destierro, a menos que
Barajen una carta de su mano. Si está en tu Oro pagado, tus Aliados ganan 1 de Fuerza e
Indestructible.

#069 Mammon [Aliado, coste 3, Bestia]
Furia. Cuando entra en juego, Destruye todos los Aliados oponentes de coste 2 o menos. Una
vez en tu turno, puedes jugar un Aliado Bestia de tu mano o Cementerio reduciendo su coste
en un Oro, hasta un mínimo de 0.

#073 Dagon [Aliado, coste 1, Dragón]
Furia. Se considera Azi en todas las Zonas. Cuando entra en juego, busca una carta Azi en tu
Castillo y ponla en tu mano. Gana 2 de Fuerza por cada Oro Azi que controles.

#127 El Bandido Egipcio [Aliado, coste 1, Guerrero]
Furia. Cuando entra en juego o ataque, busca dos Oros en el Castillo oponente y ponlos en su
Cementerio. Los Oros no disparan sus habilidades al entrar en juego.

#212 Tetramorfo [Oro, coste 0]
Cuando entra en juego, Roba una carta. Una vez en tu turno, puedes Desterrar una carta de tu
Cementerio para que una carta que no sea Oro y todas sus copias pierdan su habilidad hasta la
Fase Final.
```

## 5. Preguntas

### D7 — Trono del Dragón #026: alcance de "de la misma Raza" y de "mientras atacan"

- **D7.1 [BLOQUEANTE]** "tres o más Aliados de la misma Raza": ¿significa tres o más Aliados
  que compartan **una misma raza entre sí** (cualquiera que sea), o tres o más Aliados de
  **una raza concreta**? Caso límite: 2 Humanos + 2 Azi, ¿cumple la condición?
- **D7.2 [BLOQUEANTE]** "mientras atacan" está al final de una frase con dos efectos unidos
  por "y". ¿Ese modificador alcanza a **los dos** (el +1 de Fuerza solo a los Aliados que
  atacan) o solo al **segundo** (+1 de Fuerza a todos tus Aliados, y la protección solo
  mientras atacan)? La puntuación de la frase admite las dos lecturas.
- **D7.3** "tus Aliados": ¿los que **controlas** o los que te **pertenecen**? (importa si un
  Aliado propio lo controla el rival).
- **D7.4** "no pueden ser afectados por habilidades de cartas fuera del juego": ¿bloquea
  también las habilidades de cartas del Mazo Castillo (que en este juego es el "exterior")?
  ¿"afectado" es el término técnico del glosario y qué excluye exactamente?

### D8 — Libro de Enoc #045: la restricción de la Reserva

> "Si está en tu Reserva, los jugadores no pueden jugar cartas o utilizar habilidades de
> cartas que estén en su Cementerio o Destierro, a menos que Barajen una carta de su mano."

- **D8.1 [BLOQUEANTE]** "a menos que Barajen una carta de su mano" ¿es un **coste** que el
  oponente puede pagar opcionalmente, o una **habilidad activada** que el oponente decide
  usar? Esto cambia si genera una acción legal nueva en el turno del rival.
- **D8.2 [BLOQUEANTE]** ¿En qué momento se ofrece y se paga? ¿Antes de declarar la acción
  (DAR 6.A / 7.3.A), después de declarar, antes de pagar el coste normal, o después?
- **D8.3** ¿Puede negarse? Si se niega, ¿la acción es **ilegal** o es **legal y sin efecto**?
- **D8.4** Si el oponente no tiene cartas en la mano, ¿la acción es ilegal, o la restricción
  queda vacía porque no hay nada que pagar?
- **D8.5** ¿La restricción cubre las **dos** cosas listadas —jugar cartas *y* utilizar
  habilidades—? En concreto, ¿impide activar la habilidad de una carta que está en el
  Cementerio del propio oponente?
- **D8.6** "los jugadores" en plural: ¿se aplica a **ambos** jugadores, o solo al rival del
  dueño del Libro de Enoc? El Libro de Enoc no es una carta de un jugador concreto, así que
  puede estar en la Reserva de cualquiera.
- **D8.7** Al Barajar para pagar, ¿la carta va al Mazo Castillo del que paga (sentido normal
  de "Barajar" según el glosario)?

### D9 — Libro de Enoc #045: la cláusula del Oro Pagado

> "Si está en tu Oro pagado, tus Aliados ganan 1 de Fuerza e Indestructible."

- **D9.1 [BLOQUEANTE]** ¿La Indestructible otorgada funciona **exactamente igual** que la
  keyword impresa para prevenir la destrucción?
- **D9.2 [BLOQUEANTE]** ¿El +1 de Fuerza alcanza a un Aliado que **ya está atacando**? Es
  decir: si el Aliado atacó con Fuerza 3 y en mitad del combate el Libro de Enoc pasa al Oro
  Pagado, ¿ataca con 3 o con 4? De esta respuesta depende si el motor tiene que recalcular
  la Fuerza dinámica en la asignación de daño o basta con fijarla al declarar el ataque.
- **D9.3** "tus Aliados": ¿controlados o de tu propiedad?

### D10 — Dagon #073: Fuerza dinámica y "Oro Azi"

> "Se considera Azi en todas las Zonas." / "Gana 2 de Fuerza por cada Oro Azi que controles."

- **D10.1 [BLOQUEANTE]** ¿La Fuerza se recalcula continuamente, y qué valor se usa: el del
  **momento de la comprobación** (declarar ataque, asignar daño, resolver combate) o el que
  tenía cuando empezó a aplicarse?
- **D10.2 [BLOQUEANTE]** "Oro Azi": Dagon es Azi **adquirido** y los Oros no tienen raza
  impresa. ¿"Oro Azi" significa (a) un Oro cuya **raza adquirida** es Azi, o (b) un Oro que
 que controls tú y que queda "Azi" por el hecho de que Dagon, que es Azi, lo controla? Las dos
  lecturas dan **recuentos distintos**, y con (b) el efecto se realimenta a sí mismo.
- **D10.3** Si un Oro que cuenta sale del juego, ¿el bonus desaparece de inmediato?
- **D10.4** ¿Se cuentan los Oros de **todo** el Castillo, o solo los de la Línea de Defensa?

### D11 — El Bandido Egipcio #127: el inciso sobre los Oros

> "Los Oros no disparan sus habilidades al entrar en juego."

- **D11.1** ¿Se aplica solo a los **dos Oros** que esta habilidad mueve, o a **todos** los
  Oros mientras el efecto se resuelve?
- **D11.2** Esos Oros, ¿disparan habilidades de **"sale del juego"** al ir al Cementerio?
- **D11.3** Su entrada en juego, ¿cuenta como "habilidad usada" a efectos del límite de una
  vez por turno?

### D12 — Mammon #069: jugar desde el Cementerio con coste reducido

> "Una vez en tu turno, puedes jugar un Aliado Bestia de tu mano o Cementerio reduciendo su
> coste en un Oro, hasta un mínimo de 0."

- **D12.1 [BLOQUEANTE]** Jugar desde el Cementerio, ¿sigue el proceso completo de jugar
  carta del DAR 6 (A declarar, B objetivos, C costes, D anulación, E entrada en juego), o es
  un proceso simplificado? En particular, ¿la carta pagada entra con su ETB disparando?
- **D12.2 [BLOQUEANTE]** La reducción de 1 Oro, ¿se aplica **antes** o **después** de otros
  modificadores de coste?
- **D12.3** ¿La reducción es **opcional**? (Es decir, ¿puede el jugador no usarla?)
- **D12.4** Si la carta ya cuesta 0, ¿la habilidad **es utilizable** y simplemente se
  desperdicia, o es ilegal por no tener nada que reducir?
- **D12.5** "Una vez en tu turno": ¿por **instancia de Mammon** o por jugador?
- **D12.6** El Aliado Bestia jugado así, ¿puede usar su **propio ETB**?

### D13 — Tetramorfo #212: Desterrar y "perder su habilidad"

> "Una vez en tu turno, puedes Desterrar una carta de tu Cementerio para que una carta que no
> sea Oro y todas sus copias pierdan su habilidad hasta la Fase Final."

- **D13.1 [BLOQUEANTE]** El referente de "una carta que no sea Oro" es **ambiguo**: ¿es la
  misma carta que se Destierra, o una carta **distinta** que el jugador elige aparte?
  La lectura natural es la primera, pero la redacción lo permite todo.
- **D13.2 [BLOQUEANTE]** "todas sus copias": ¿todas las copias de esa carta en **todas** las
  zonas, **incluido el Mazo Castillo**? En este pool hay cartas con reimpresiones, así que
  puede haber varias copias físicas de la misma carta.
- **D13.3** "pierdan su habilidad": ¿se pierde **solo** la habilidad impresa, o también las
  otorgadas y las continuas? Y si la "habilidad" de la carta es una keyword, ¿se pierde la
  keyword?
- **D13.4** "hasta la Fase Final": ¿la Fase Final **del turno en curso**? Si la habilidad se
  usó en el turno propio y la carta affected vuelve a entrar en juego antes de esa Fase
  Final, ¿recupera su habilidad?
- **D13.5** ¿Se puede elegir como carta afectada una que esté en el **Mazo Castillo**?

### D14 — Ventana de respuesta: alcance real en este pool

Un barrido del pool de 200 cartas encuentra **19** que mencionan Cancelar, Anular o Prevenir:

```
#022 El Arca            #030 Ángel Gabriel     #034 Rafael
#035 Lucifer            #056 Marca de la Bestia #058 El Dragón Emerge
#083 Canaán             #088 Matusalen          #102 Dos de cada uno
#128 Hijo de la bestia   #131 Lamec              #141 Armadura Celestial
#154 Abadón             #162 Antipas            #167 Rugido de Titán
#195 Invocar Anfibios    #206 Tumba de la Esperanza #207 Huitzilin
#211 Santa Diestra       #217 Flor de Lis        #221 Was
```

- **D14.1** ¿La lista está completa? Si falta alguna, indícala.
- **D14.2 [BLOQUEANTE]** Las cartas que dicen "no puede ser cancelada" / "sus habilidades no
  pueden ser canceladas" (#028, #058, #083, #162, #221) y las que **previenen** la
  cancelación (#167), ¿se comprueban en el momento de la cancelación? ¿Protegen tanto
  habilidades disparadas como activadas y de ventana?
- **D14.3** ¿Existe algún caso en que una habilidad disparada se resuelva **sin** ventana de
  respuesta? El DAR 7.2 dice que a las continuas no se les puede responder, pero ¿hay alguna
  disparada exenta?
- **D14.4 [BLOQUEANTE]** Dado que son 19 de 200 cartas (~10% del pool), ¿cuál es el
  **subconjunto mínimo** que hay que implementar hoy para no falsear el pool, y cuál puede
  posponerse declarándolo así en el JSON de datos?

### D15 — Momento de recálculo de las continuas

- **D15.1 [BLOQUEANTE]** El DAR 7.2 dice que las continuas empiezan a funcionar "incluso antes
  de que se disparen las habilidades de entrada". ¿Eso significa que el ETB de una carta ve
  **ya aplicada** su propia habilidad continua, o que la continua se aplica después de que
  terminen los ETB de todas las cartas que entran a la vez?
- **D15.2** En qué momento exacto se recalcula una continua, respecto de: declarar un ataque,
  asignar daño, resolver un ETB, y el comienzo de cada fase.
- **D15.3** Si una continua depende de un estado que cambia **durante** la resolución de un
  efecto (por ejemplo, un ETB que robo un Oro Azi), ¿se recalcula en mitad de la resolución
  o al final?

### D16 — Acumulación de continuas y reglas contradictorias

- **D16.1** Dos Tronos del Dragón, o un Trono del Dragón más un Libro de Enoc: ¿los +1 de
  Fuerza **se acumulan**? El DAR 7.4 solo regula contradicciones (positivo contra negativo),
  no dos efectos idénticos positivos.
- **D16.2** Si se acumulan, ¿el orden de aplicación importa, o el resultado es el mismo?
- **D16.3** Un Aliado que gana +1 de Fuerza por dos fuentes distintas: ¿la Fuerza es una
  **suma** o el juego toma el **mayor** valor?

## 6. Formato de respuesta

Por cada pregunta, exactamente este bloque:

```
### D7.1 — <BLOQUEANTE|SECUNDARIA>
**Veredicto:** <una o dos frases, sin matices>
**Cita DAR:** <archivo>:<línea> — "<texto entrecomillado>"
**Consecuencia para el motor:** <qué cambia o qué queda fijado>
**Caso de prueba:** <escenario concreto y comprobable, con resultado esperado>
```

Si la respuesta es `NO DETERMINADO POR EL DAR`, substitutes la cita por:

```
**NO DETERMINADO POR EL DAR.**
**Qué haría falta:** <texto que debería decir la Fe de Erratas>
**Default conservador propuesto:** <valor, y por qué es el que menos inventa>
```

Al final, añade una tabla resumen con las columnas `pregunta | veredicto | bloqueante | cartão
del pool afectado`, y una lista final titled **"Lo que desbloquea esto"** ordenando el trabajo
de implementación resultante.

## 7. Criterio de calidad

La respuesta será juzgada por lo contrario de lo habitual: **un "NO DETERMINADO" bien
argumentado vale más que una interpretación segura en apariencia**. Un default conservador
declarado es útil; un default silencioso que el motor aplica sin que nadie lo sepa es el
error que este proyecto ha pagado caro en años de simuladores.
