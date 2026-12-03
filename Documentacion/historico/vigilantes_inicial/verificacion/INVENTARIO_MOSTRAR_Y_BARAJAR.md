# Inventario: `mostrar`, `mirar` y `barajar` desde la mesa

Texto transcrito desde `myl_vigilantes.sqlite`, 302 cartas. Estado de codigo
comprobado el 2026-09-29.

Estado de ejecución verificado el 2026-09-29: ver la matriz actualizada de
`mostrar` en la sección 2 y la cobertura de `Mirar` en las secciones 3 y 5.
La etapa de Mirar quedó implementada y auditada; las cartas no cubiertas y las
cláusulas adicionales siguen pendientes.

Este documento inventaria casos. `Mostrar` y `Mirar` son verbos distintos, y
`Barajar` desde la mesa tiene 43 fragmentos de carta. La seccion 2 y las marcas
verificadas mas abajo sustituyen el estado historico que tenia este inventario.

---

## 1. Por dónde entra `barajar`

| # | Camino | Cartas | Verbo | Estado |
|---|---|---|---|---|
| 1 | De la **mano** al Castillo | 16 | `objetivo="mano"` | ✅ |
| 2 | Del **Cementerio** al Castillo | 21 | `objetivo="cementerio"`, mostrar antes de mover | ✅ |
| 3 | **Desde la mesa** ("Baraja un Aliado") | **43** | `objetivo="en_juego"` | ✅ |
| 4 | **Coste** ("puedes Barajarlo para…") | 23 | `costes.py` | ✅ |
| 5 | Del **Destierro** al Castillo | #269, #297 como textos de referencia | `objetivo="destierro"` | ✅ verbo y pruebas; habilidades de estas cartas sin conectar |
| 6 | Mezcla directa del **Castillo** | instrucción textual o setup | `objetivo="castillo"` | ✅ operación genérica |

Además, dos barajados **obligatorios** que no pasan por el verbo:
- Tras **buscar** en un Castillo: sí, baraja **el mazo que se ha mirado** (el del
  rival si buscas en el suyo), aunque no se encuentre nada. Implementado y con
  test (`test_robar_botar_barajar.py`, S5).
- Tras **mostrar**: se baraja una vez el Castillo intervenido, incluso si no se
  encuentra la condicion.

Aunque una edición concreta no incluya una orden aislada «Baraja tu Castillo»,
el motor admite la mezcla directa del mazo. El setup también mezcla ambos
Castillos después de retirar los Oros Iniciales y antes de la mano de ocho.
El mulligán vuelve a mezclar tras reincorporar cartas.

---

## 2. `mostrar` — revelacion publica y secuencial

Desde el tope del Castillo se revela una carta por vez hasta completar las
condiciones o agotar las cartas disponibles. Las cartas intermedias tambien
quedan reveladas. Al terminar se baraja una vez el Castillo intervenido, haya
o no hallazgos. Los grupos AND, las alternativas OR, costes distintos y los
destinos por requisito estan soportados por `EFECTOS["mostrar"]`.

| Carta | Clausula considerada | Estado verificado |
|---|---|---|
| #053 Noé | Mostrar dos Aliados al entrar | Solo esa parte; ETB marcado parcial. Falta el disparo al bloquear y jugar con coste reducido |
| #056 Marca de la Bestia | Mostrar un Oro | Verbo genérico listo; activadas de Talisman pendientes |
| #103 Ascenso de Enoc | Mostrar dos Aliados | Verbo genérico listo; resolucion y activadas de Talisman pendientes |
| #153 Sandalfón | Mostrar coste 4 o mas, tomarlo y barajar el resto | Verbo genérico listo; activacion y Botar pendiente |
| #215 Yelmo Jepresh | Mostrar carta del mismo tipo tras descartar | Verbo genérico listo; activacion y coste de descarte pendientes |
| #217 Flor de Lis | ETB: mostrar un Oro, llevarlo a la mano y barajar | ETB completo; la cancelacion de ataques sigue pendiente |
| #221 Was | ETB: mostrar dos cartas que no sean Talisman | ETB completo; la activada de Fase Final sigue pendiente |
| #234 Alicia en Wonderland | ETB: dos Aliados de distinto coste | Solo esa parte; ETB marcado parcial porque falta nombrar y silenciar una carta |
| #277 / #293 Acabar la esperanza | Hasta dos cartas del tipo elegido, a la mano; barajar el resto | El op admite eleccion 0..2 antes de revelar; la Guerra de Talismanes aun no lo invoca |
| #279 Activar Tenshi Z | Oro a Oro Pagado; Arma/Totem a la mano | El op admite requisitos compuestos y destinos distintos; la Guerra de Talismanes aun no lo invoca |
| #281 Diadema Celestial | ETB: un Aliado y un Talisman a la mano | ETB completo; otras habilidades de la carta pendientes |
| #284 Estrella de Kirin | ETB: un Oro y Arma o Totem a la mano | ETB completo; activada de conversion pendiente |
| #016 / #031 Semyazza | El oponente muestra toda su mano | Mostrar de mano listo y no baraja; activaciones de Aliado pendientes |
| #167 Rugido de Titan | Reducir por Aliados Titan controlados y/o mostrados | Solo cuenta UIDs realmente revelados para esa reduccion; jugar Talismanes sigue pendiente |

Los programas ETB no declaran completa una carta con otras clausulas sin
implementar. #053 y #234 tienen `completo: false`; los ETB implementados de
#217, #221, #281 y #284 pueden marcarse completos por separado de
`completo_carta: false`.

`Buscar` conserva su propia regla: el Castillo se baraja incluso si falla. Si
lleva filtro, la carta encontrada se revela antes del movimiento; buscar sin
filtro no crea por si mismo un evento `mostrar`. Mostrar una mano o demostrar
un coste con una carta de mano no baraja por si solo ningun Castillo. Al
reciclar desde Cementerio, las cartas se revelan antes de entrar al Castillo.

La eleccion de #277/#293 fue aclarada el 2026-09-29: elegir 0, 1 o 2 antes de
mostrar. Con cero cartas, el texto impreso "Baraja el resto" aun causa un unico
barajado y no una revelacion silenciosa.

## 3. `mirar` — información privada (inventario de cláusulas)

**No es lo mismo que `mostrar`.** El DAR los trata por separado, y se nota en las
consecuencias: "mostrar" es público, "mirar" no. Y algunas cartas de `mirar`
**imprimen "Baraja el resto"** y otras no.

### 3.1 Mirar el Castillo propio
| Carta | Cuántas | Qué hace con ellas | Baraja impreso |
|---|---|---|---|
| #025 / #065 Trono del Cielo | 3 | una a la mano, otra **al fondo**, **ordena el resto** | no (ordena) |
| #046 Libro de Revelaciones | 3 | una a la mano | **sí** |
| #201 Karakórum | tantas como Aliados controles | dos a la mano | **sí** |
| #230 Trono divino | la primera | a la mano **o** devolverla | no |
| #261 Tesoro de los Césares | tantas como Oros controles | — | no |

### 3.2 Mirar el Castillo **ajeno**
| Carta | Cuántas | Qué hace | Baraja impreso |
|---|---|---|---|
| #285 Infernum vox | 6 de "un Castillo" | **devolverlas en cualquier orden en el tope y/o fondo** | **no** |

### 3.3 Mirar la mano del rival
#007/#048 Zadquiel, #029 Gran Dragón, #064 El Abismo, #243 Gehena, #257 Carcosa,
#276/#291 Colapso Global. Zona distinta (mano), y sin barajado: la mano no se
baraja nunca.

### 3.4 Protección contra mirar (1 carta)
**#262 Terminal P-12**: *"…y él no puede mirar tu mazo"*. Restringe el acceso a
información privada; **no implica barajar**. El Glosario distingue Mirar de
Mostrar: Mirar no interviene públicamente el Castillo ni obliga a mezclarlo.
Implementado mientras #262 está en la Reserva: bloquea Mirar al Castillo o la
Mano de su controlador, registra el intento y no abre elecciones ni revela
eventos privados.

### 3.5 Estado de integración de las cláusulas cubiertas
- **#046 Libro de Revelaciones:** el ETB mira hasta tres, asigna una a la Mano y
  baraja el Castillo restante. Si la última carta sale a la Mano, se pierde
  inmediatamente y no se baraja.
- **#064 El Abismo:** su activada mira la Mano rival y Baraja una carta que
  cumpla el filtro impreso; se ofrece una vez por turno.
- **#285 Infernum vox:** su ETB roba una carta y su activada mira hasta seis de
  un Castillo elegido, repartiendo libremente entre Tope y Fondo con orden para
  cada grupo; no baraja.

Estas conexiones no declaran completas las cartas: sus cláusulas adicionales
siguen pendientes.

### 3.6 Reacción a que te miren (1 carta)
**#276/#291 Colapso Global**: *"En respuesta a que tu oponente fuera a mirar tu
mano o buscar cartas en un Castillo, puedes Desterrar…"*. Requiere la **ventana
de respuesta**, que no existe. No es un verbo: es un hook.

---

## 4. `barajar` desde la mesa (43 fragmentos)

El codigo acepta `objetivo="en_juego"`: considera las cinco zonas de juego y
cartas de ambos jugadores, respeta las restricciones de salida y manda cada
carta al Castillo de su dueño. Al salir un Aliado con Armas, estas lo siguen a
la zona y Castillo de sus respectivos dueños. `GameState.mover` registra los
cambios y revuelve una vez cada Castillo afectado. Casos cubiertos en
`test_barajar_en_juego.py` y `test_arrastre_armas.py`.

| Forma | Ejemplo | Estado |
|---|---|---|
| La propia carta ("puedes Barajarlo") | #003 Rafael, #022 El Arca | El verbo funciona; activaciones siguen dependiendo de soporte de programas |
| Otra carta en juego | #099 Legion Demoniaca, #094 Juramento | Origen y objetivo abiertos implementados |
| Con "hasta" | #003, hasta una carta de coste 3 o menos | Eleccion de cantidad implementada |
| Dentro de un "o" | #003 Baraja o Roba | `elegir_entre` implementado |
| Como efecto de Talisman | #099, #105, #094 | El verbo esta listo; la Guerra de Talismanes sigue pendiente |

---

## 5. Estado de las preguntas de reglas

### P1 — `mostrar`: RESUELTA el 2026-09-29

- La regla general es revelar secuencialmente hasta satisfacer la condicion o
  agotar el Castillo; las cartas intermedias tambien se muestran.
- Para #277/#293 el jugador elige 0, 1 o 2 antes de empezar a revelar. Con cero,
  no se muestran cartas, pero el impreso "Baraja el resto" provoca un barajado.
- Todo efecto que muestra desde el Castillo baraja ese Castillo una vez al
  terminar, incluso si no encontro la condicion.

### P2 — `mirar` un Castillo ajeno

#285 mira hasta seis cartas de "un Castillo" y permite devolverlas en cualquier
orden en el tope y/o fondo. Está implementado mediante una activada una vez por
turno, con elección del Castillo, privacidad estricta, subconjuntos libres y
órdenes independientes. No imprime "Baraja" y la resolución no consume RNG.

### P3 — `mirar` no obliga a barajar

Mirar por sí mismo no baraja. Una instrucción impresa de Barajar posterior sí
se ejecuta. El verbo y las cláusulas #025/#046/#064/#285 incluidas en esta
etapa están implementados y cubiertos por `tests/auditoria_mirar_cartas.py`.

### P4 — `barajar` desde la mesa: RESUELTA EN CODIGO

El origen `en_juego` permite los permanentes de ambos jugadores, incluye las
cinco zonas y manda las cartas a los Castillos de sus dueños. Las Armas arrastran
la zona del portador y regresan al Castillo de su dueño.

### P5 — ¿Barajar cuenta como salir del juego?: RESUELTA EN CODIGO

Si una carta no puede salir del juego, no se baraja. Barajar desde la mesa
registra la salida y dispara sus habilidades de salida.

---

## 6. Cobertura verificada

- [x] Busquedas de Castillo barajan el Castillo intervenido, con exito o fallo.
- [x] Barajar cero cartas no revuelve el Castillo.
- [x] Barajar manda cartas al Castillo de sus dueños y arrastra las Armas.
- [x] Mostrar del Castillo revela secuencialmente y baraja una vez, con exito,
      agotamiento y multiples requisitos.
- [x] Mostrar mano y demostrar filtros de Buscar/costes no barajan por si solos.
- [x] Reciclar del Cementerio revela las cartas antes de ocultarlas en el Castillo.
- [x] El mulligan gratuito muestra la mano completa antes de devolverla.
- [x] Determinar que Mirar no baraja por sí mismo conforme al DAR.
- [x] Implementar `Mirar`, privacidad, destinos a Mano/Cementerio/fondo,
      distribución Tope/Fondo y barajado explícito del resto.
- [x] Conectar y auditar las cláusulas de Mirar de #025, #046, #064, #262 y #285.
- [x] Implementar el origen Destierro del verbo Barajar y probarlo.
- [ ] Conectar las habilidades de #269 y #297 que usan ese origen.
- [x] Conectar el ETB `repartir` de #121 Tanin, manteniendo incompleta la carta.
- [ ] Conectar las demás cartas con `repartir` y sus variantes propias.
- [ ] Conectar activaciones de Aliados y la Guerra de Talismanes con programas.
      Los verbos parciales no marcan esas cartas como completas.

---

## 7. La lección de este bloque

Tres veces seguidas, un comportamiento que ya era correcto **funcionaba sin
ningún test que lo protegiera**: el barajado del mazo rival tras buscar, el
barajado con 0 cartas, y el mazo del dueño. Los tres se habrían roto con un
cambio razonable en otra parte del motor, y ningún suite se habría enterado.

Un test en verde no significa que el comportamiento esté fijado. Significa que
nadie miró.


---

## Conflictos de transcripcion resueltos (2026-09-28)

Estos dos no son dudas de reglas: son el especialista recordando un texto de
memoria, y las dos veces se equivoco en la MISMA direccion. La transcripcion en
`C:\Users\Zek\Desktop\Escritura\datos\verificacion\texto` es la fuente de
verdad, y el impreso lo confirma.

### #061 Sexto Sello — el texto NUESTRO es el correcto

El especialista escribio: "No puede ser Anulado. ... Destruye o Destierra
todas las cartas que no sean Oro. ... por cada Sello que se haya Botado de esta
forma". Leido del impreso:

> Si es Anulado agrupa dos Oros.
> Busca un Sello en tu Castillo y ponlo en tu mano.
> Destruye todas las cartas que no sean Oro.
> Cada jugador Bota seis cartas y por cada otro Sello que hayas jugado este
> turno, tu oponente Bota una carta adicional.

Diferencias: (1) "Si es Anulado" en vez de "No puede ser Anulado", que son
efectos OPUESTOS; (2) falta el "o Destierra"; (3) "por cada otro Sello que
hayas JUGADO" en vez de "por cada Sello que se haya BOTADO". No es una falta de
ortografia: la primera frase invierte el sentido de la carta.

Lo que si resulto correcto del dictamen: #061 es un **Talisman** (confirmado:
los siete Sellos lo son, y "Los Siete Sellos" es un Oro), asi que nunca se
destruye a si mismo. Y la regla general de que un barrido con "todas" incluye al
emisor si es un permanente, y el resto del efecto sigue resolviendo, es
correcta y aplicable a otras cartas.

### #156 Yomiel — el texto NUESTRO es el correcto

El specialisteydiso: "Cuando sea Barajado desde tu mano, puedes buscar un
Talisman de coste 1 o mas...". Leido del impreso:

> Cuando entra en juego, Roba dos cartas. Cuando sea Barajado desde tu mano por
> un Aliado, puedes buscar un Talisman de coste 1 o mas en tu Castillo, jugarlo
> pagando su coste y Barajar una carta de tu mano.

La frase **"por un Aliado"** si existe. Y no es menor: cambia quien puede
dispararla. Un **Oro** como Trono del Dragon (#026) baraja dos cartas de tu
mano, y al ser un Oro NO califica, asi que no la dispara. Solo una carta de tipo
Aliado lo hace. Es la misma regla general que el especialista dio para el
supuesto, y aqui es real.

### Conclusion de proceso

El especialista es autoridad en REGLAS, no en TRANSCRIPCION. Dos veces ha
recordado mal un texto impreso, y las dos veces la transcripcion local tenia
razon. Protocolo: cuando el texto del especialista no coincida con
`transcripcion_*.md`, gana la transcripcion y se verifica con la imagen, sin
modificar los datos por su cuenta.
