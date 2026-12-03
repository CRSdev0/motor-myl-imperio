# Dictamen de Reglas: Resolución de Destinos Mixtos y Habilidades ETB en «Activar Tenshi Z» (#279)

**Fecha:** 2026-10-06  
**Materia:** Interacción entre resolución de Talismán con destinos múltiples (#279 *Activar Tenshi Z*) y habilidad de entrada en juego ETB (#025 *Trono del Cielo*).  
**Formato:** Imperio (DAR Revisión Abril 2026).

---

## 1. Consulta y Escenario de Juego

### Texto de las cartas involucradas
* **#279 Activar Tenshi Z (Talismán, Coste 1):**
  > *«Muestra cartas del tope de tu Castillo hasta mostrar un Oro y un Arma o Tótem. Pon el Oro en tu Oro Pagado, la otra carta en tu mano y Baraja el resto. Puedes Desterrarlo de tu Cementerio para que una carta pierda su habilidad por el turno.»*
* **#025 Trono del Cielo (Oro):**
  > *«Única. Cuando entra en juego, mira tres cartas del tope de tu Castillo, pon una de ahí en tu mano, otra en el fondo de tu Castillo y ordena el resto. Si en su turno anterior tu oponente generó o puso en juego más de un Oro, cuenta como dos Oros para pagar el coste de una carta.»*
* **#043 Espada del Juicio (Arma).**

### Situación en el motor
Al resolver *Activar Tenshi Z*, el tope del Castillo contiene en orden: `#025`, `#043`, `#053`, `#234`, `#056`, `#277`.  
Se muestran `#025` (Oro) y `#043` (Arma).  
El motor mueve `#025` a *Oro Pagado* y de inmediato abre la solicitud de elección de su habilidad ETB (*«mira tres cartas del tope...»*), mientras `#043` permanece aún en el Castillo y antes de que se barajen las cartas restantes.

### Pregunta
¿Deben completarse obligatoriamente ambos destinos (`#025` a Oro Pagado y `#043` a Mano), así como el barajado de las cartas restantes, **antes** de procesar y abrir la elección del ETB de `#025`? ¿Depende esto del orden físico en que aparecieron en el Castillo?

---

## 2. Dictamen / Conclusión

**SÍ. Ambos destinos y el barajado del resto del Castillo deben completarse en su totalidad antes de abrir o procesar la habilidad disparada ETB de `#025` (*Trono del Cielo*).**

1. **Indivisibilidad de la resolución:** Un efecto o Talismán en resolución no se interrumpe a la mitad por habilidades disparadas generadas por sus propias acciones intermedias.
2. **Independencia del orden físico:** Da exactamente igual si el Oro apareció primero o si el Arma apareció primero durante la fase de revelación: todos los movimientos de zona instruidos por el texto del Talismán (`Oro a Oro Pagado`, `Arma/Tótem a Mano`) y su cláusula de cierre (`Baraja el resto`) se ejecutan como parte del mismo efecto contenedor.
3. **Momento del ETB:** El evento de entrada en juego de `#025` genera un disparo que queda en estado **pendiente/encolado**. Dicha habilidad disparada únicamente se anuncia, declara y resuelve una vez que el Talismán *Activar Tenshi Z* ha terminado íntegramente de resolver su texto y ha ido al Cementerio.

---

## 3. Justificación Reglamentaria y Fuentes Oficiales

### A. Atomicidad e Indivisibilidad de Efectos (DAR Sección 6)
En el DAR (*06_jugar_cartas.md*, líneas 29–33), el Paso E de la resolución de cartas establece:
> *«E. [...] Si es un Talismán, resuelve su efecto y es puesto en el Cementerio de su dueño a menos que indique lo contrario.»*

* En *Mitos y Leyendas*, la resolución del efecto de una carta es atómica. Una vez que un Talismán comienza a resolverse en el Paso E, ejecuta secuencialmente todas sus instrucciones de texto.
* Ningún jugador recibe prioridad, ni se abren ventanas de respuesta, ni se procesan elecciones de habilidades disparadas ajenas mientras un efecto está a medio camino de su resolución.

### B. Precedente Literal del DAR: Entrada en Juego durante un Efecto (DAR Sección 8 — Anexo 2)
El DAR aborda de manera explícita y categórica qué ocurre cuando una carta con habilidad de entrada entra en juego mientras se resuelve un efecto compuesto (*08_glosario.md*, líneas 591–599):
> *«Jugador 1 utiliza la habilidad de Bifrost para jugar Rugido Intimidador. Al resolver Bifrost primero se juega el Talismán completamente y luego se Roban dos cartas y se convierte el Oro por la habilidad de Bifrost. Rugido Intimidador juega un Seiryu (entrando en juego si no fue Anulado), **luego se intentan Desterrar cartas del juego por la segunda parte del efecto de Rugido Intimidador y cuando se haya resuelto completamente el Talismán se termina de resolver Bifrost**, Robando dos cartas y se convierte en un Oro sin habilidad [...] **Finalmente, se dispara la habilidad de Seiryu por haber entrado en juego.**»*

**Análisis de la cita:**
* Cuando *Seiryu* entra en juego a mitad del efecto, su habilidad de entrada **no se procesa de inmediato**.
* El efecto que lo puso en juego continúa ejecutando su segunda parte (*Desterrar cartas*).
* El efecto que inició la cadena (*Bifrost*) termina su resolución (*Robar 2 cartas y convertirse*).
* Solo al final de todo el proceso de resolución (*«Finalmente»*, línea 599) el juego procesa y dispara formalmente la habilidad ETB de la carta ingresada.

### C. Regla del Glosario: «Mostrar» y Barajado Posterior (DAR Sección 8)
El Glosario (*08_glosario.md*, líneas 368–370) prescribe:
> *«Una vez resuelto un efecto que intervino el Mazo Castillo para Mostrar, este se debe Barajar.»*

El barajado es la acción de clausura obligatoria del efecto que manipuló el Castillo. La carta *Activar Tenshi Z* reitera esto explícitamente en su propio texto (*«y Baraja el resto»*). Si un ETB se resolviera antes de ese barajado, estaría interviniendo un Castillo no cerrado ni barajado.

### D. Reducción al Absurdo Mecánico (Incompatibilidad de Estado)
Interrumpir la resolución de *Activar Tenshi Z* para pedir elecciones de *Trono del Cielo* generaría inconsistencias insalvables:
1. **Contaminación de zonas e información:** Si `#025` abre su habilidad ETB (*«mira tres cartas del tope de tu Castillo, pon una de ahí en tu mano...»*) mientras `#043` sigue en el Castillo, la carta `#043` podría ser vista, elegida o enviada al fondo por el efecto de *Trono del Cielo*, violando la instrucción expresa de *Activar Tenshi Z* de poner `#043` en la Mano.
2. **Destrucción de decisiones (Paradoja de barajado):** Si el jugador mira 3 cartas con *Trono del Cielo*, pone una en Mano, una al fondo y ordena el resto con esmero táctico, e inmediatamente después el motor reanuda *Activar Tenshi Z* y ejecuta su cláusula final *«y Baraja el resto»*, el mazo completo se barajaría, borrando y anulando la acción de ordenamiento que el jugador acaba de realizar.

---

## 4. Secuencia Oficial Paso a Paso

Para la jugada de `#279 Activar Tenshi Z` con tope `#025` (Oro) y `#043` (Arma):

```
[Inicio Paso E de #279 Activar Tenshi Z]
   │
   ├─ 1. Revelación: Se muestran cartas una a una hasta tener 1 Oro (#025) y 1 Arma/Tótem (#043).
   │
   ├─ 2. Destino 1: Se mueve #025 a Oro Pagado.
   │     └─ Evento ENTRA_EN_JUEGO(#025) ocurre -> ETB(#025) queda ENCOLADA / PENDIENTE.
   │
   ├─ 3. Destino 2: Se mueve #043 a la Mano.
   │
   ├─ 4. Cierre del Talismán: Se barajan las cartas restantes del Castillo.
   │
   └─ 5. Fin de resolución de #279: El Talismán va al Cementerio de su dueño.
[Fin de resolución de #279]
   │
   ▼
[Ventana de Habilidades Disparadas Pendientes (DAR 7.3 / 7.4)]
   │
   └─ Se procesa ETB(#025 Trono del Cielo):
         El jugador mira las 3 cartas superiores del Castillo YA BARAJADO,
         pone 1 en Mano, 1 al fondo del Castillo y ordena el resto.
```

---

## 5. Recomendación de Diseño para el Motor

1. **Desacoplar Disparo de Resolución:** Cuando una acción de movimiento cambia una carta a una zona de juego, el motor debe emitir internamente el evento de entrada y registrar la habilidad disparada correspondiente en una cola de pendientes (`pending_triggers`), **sin llamar inmediatamente a la interacción/elección del jugador**.
2. **Cierre de Acción/Programa:** La función que implementa `mostrar` debe completar todos sus destinos configurados (`requisitos`), barajar el Castillo remanente y finalizar su ejecución.
3. **Procesamiento de Cola:** Al retornar de la ejecución del efecto, el ciclo de control del juego verifica si hay tareas en `pending_triggers` y las despacha siguiendo el orden reglamentario (DAR 7.4).
