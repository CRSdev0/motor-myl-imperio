# Libertadores — Aclaraciones del FAQ

**Fuente:** `Fe de erratas y Aclaraciones/Libertadores/12. FAQ Libertadores.pdf`  
**Naturaleza:** aclaraciones de interacción, **no errata**. No cambian el texto
de las cartas; fijan cómo debe comportarse el programa y qué debe cubrir la
prueba.  
**Uso:** son normativas para la implementación y para los tests del lote.

Las cartas están agrupadas por tipo. El número de lote remite al plan
`LIBERTADORES_PLAN_IMPLEMENTACION.md`.

## Aliados

### Antonio Pincheira (2006, 2172) — lote 30

**Pregunta:** ¿Puede poner en juego un Oro de las cartas que bota con su
habilidad?

**Aclaración:** No. Los objetivos se declaran antes de resolver; el Oro debe
estar en el Cementerio antes del botar. No puede elegir un Oro que caiga por el
daño directo de la misma habilidad.

**Implicación:** el `poner_en_reserva` se declara antes del `botar`; los Oros
que caen por el botar no son candidatos.

**Test:** llenar el Cementerio rival, botar seis cartas, intentar elegir un Oro
botado (no ofrecido/ilegal) y uno previo (válido).

### Chilpilla (2008, 2174) — lote 27

**Pregunta:** ¿Se protege de ser anulada con su habilidad continua? ¿La última
habilidad de no recibir daño es disparada o continua?

**Aclaración:** Chilpilla **no se protege a sí misma de ser anulada mientras se
juega**; una vez en juego, su continua sí la protege de perder su habilidad y de
ser barajada. «No puedes recibir daño de combate» es una **continua separada**,
no una habilidad disparada.

**Implicación:** la protección solo aplica desde que está en juego; el no-daño
es una continua independiente.

**Test:** anular Chilpilla al jugarla (permitido); con Chilpilla en juego,
intentar anularla/barajarla (bloqueado); el no-daño funciona sin trigger.

### Trentren Vilu (2003, 2169) — lote 26

**Pregunta:** ¿Puede jugar un Aliado si lo bota con su coste?

**Aclaración:** No. Los objetivos se declaran antes de resolver; debe elegir un
Aliado que ya esté en el Cementerio.

**Implicación:** el Aliado a jugar se selecciona antes del `botar`; el botar no
crea el objetivo.

**Test:** botar llena el Cementerio, pero el Aliado elegido debe ser previo; el
botado no es candidato.

### Cénuku (2214) — lote 8

**Pregunta:** ¿Puedo no barajar y/o desterrar pero sí robar una carta?

**Aclaración:** Sí. El DAR define «HASTA»: si el efecto no exige una cantidad
específica, el jugador puede elegir 0 y la elección es válida.

**Implicación:** `hasta` debe permitir 0, parcial y máximo; el robo no depende
de barajar/desterrar.

**Test:** 0, 1 y máximo; el robo se resuelve en los tres casos.

### Recta Provincia (2026) — lote 17

**Pregunta:** ¿Dispara antes o después de la búsqueda?

**Aclaración:** Después de que se realizó la búsqueda; necesita que la acción de
buscar haya ocurrido.

**Implicación:** el trigger se despacha **después** de resolver la búsqueda, no
antes.

**Test:** buscar y comprobar que el destierro del tope ocurre después.

### Juan Mackenna (2091) — lote 14

**Pregunta:** ¿Mirar la mano y elegir un efecto es parte del efecto o una
condición?

**Aclaración:** Es parte del efecto; no hay condición ni coste previo. Mirar la
mano es parte de la resolución.

**Implicación:** `elegir_entre` dentro del efecto; no `condicion_jugar`; `mirar`
en la resolución.

**Test:** activar sin precondición y comprobar que la elección ocurre al
resolver.

### Paula Jaraquemada (2063) — lote 3

**Pregunta:** ¿Jugar Talismanes en la Vigilia del oponente cuesta dos Oros
adicionales si el oponente controla Paula?

**Aclaración:** No. La continua primero define qué cartas afecta y luego cuánto
es el coste adicional; jugar un Talismán en la Vigilia oponente cuesta **solo un
Oro adicional**.

**Implicación:** aplicar el recargo una sola vez; no duplicarlo por tratarse de
la Vigilia oponente.

**Test:** Talismán en Vigilia oponente con Paula en juego → +1 Oro, no +2.

## Armas

### El Huáscar (2188) — lote 26

**Pregunta:** ¿Cómo se calcula la Fuerza que duplica al portador?

**Aclaración:** Los modificadores y establecedores se aplican en orden. Si hay
bonos fijos antes de El Huáscar, se suman primero y luego se duplica. Los bonos
que entren **después** no se duplican.

**Implicación:** la duplicación es un establecedor en el momento de entrada; los
modificadores posteriores se suman después.

**Test:** +1 antes → duplicado; +1 después → no duplicado.

### Cañón Naval (2200) — lote 13

**Pregunta:** ¿Puedo desterrar las cartas que botó la misma habilidad?

**Aclaración:** No. Los objetivos se declaran antes de resolver; no puede elegir
cartas que caigan por el botar de la misma habilidad.

**Implicación:** seleccionar los objetivos de destierro antes del `botar`.

**Test:** botar cinco, intentar desterrar una botada (no ofrecida) y una previa
(válida).

### Pistolas de Duelo (2031) — lote 10

**Pregunta:** ¿Puede disparar la habilidad de entrada de un Aliado que ya
disparó su habilidad este turno?

**Aclaración:** No. La carta cambia el momento del disparo, no la regla de una
vez por turno; si ya disparó, no puede volver a dispararse.

**Implicación:** respetar el límite de una vez por turno de la habilidad de
entrada.

**Test:** ETB ya disparada → no se ofrece/rechazado; ETB no disparada → funciona.

## Oros

### Tukuturi (2235) — lote 6

**Pregunta:** ¿La continua afecta Oros fuera del juego?

**Aclaración:** No. Si el efecto no indica zona, solo afecta cartas en juego.

**Implicación:** la pérdida de habilidad aplica solo a Oros en juego.

**Test:** Oros en Reserva, Castillo o Cementerio conservan su habilidad.

### Escarapela Nacional (2014, 2180) — lote 19

**Pregunta:** Con la nueva errata, ¿puedo poner en juego dos Escarapelas al
comienzo de la Vigilia oponente?

**Aclaración:** No. Se pueden disparar dos simultáneamente, pero al resolverse
la primera y entrar en juego, la segunda no puede resolverse; además, la regla
general impide bajar más de un Oro en tu Vigilia.

**Implicación:** el trigger de la errata tiene la restricción de un Oro por
Vigilia; los disparos simultáneos se ordenan y el primero invalida el segundo.

**Test:** dos disparos → solo uno entra; el segundo no resuelve.

## Talismanes

### Abrazo de Maipú (2030, 2177) — lote 28

**Pregunta:** Al resolver su efecto, ¿se queda en Destierro o se baraja?

**Aclaración:** Las cartas al jugarse permanecen en su zona hasta resolverse y
no se puede interactuar con ellas salvo que el efecto lo indique. Abrazo no
puede ser barajado por su propio efecto.

**Implicación:** la carta se destierra y no es objetivo de su propio barajar.

**Test:** resolver → va a Destierro; no se baraja a sí misma.

### ¡Aún tenemos patria! (2043) — lote 17

**Pregunta:** ¿La habilidad del Cementerio es continua o disparada? ¿Si barajo
o destierro en medio de la Vigilia oponente sigue funcionando?

**Aclaración:** Es una habilidad **disparada al comienzo del turno**; si ya
resolvió su efecto, no importa si la carta sigue o no en el Cementerio.

**Implicación:** trigger al comienzo del turno desde el Cementerio; no continua.

**Test:** trigger al comienzo; mover la carta después no revierte el efecto.

### Duelo Mágico (2076) — lote 2

**Pregunta:** ¿Qué pasa si hay empate en coste total? ¿Cuenta Duelo Mágico como
carta en tu mano para el total?

**Aclaración:** Sí cuenta: al mostrar la mano se muestra Duelo Mágico (regla de
oro). Si ambos jugadores empatan, ningún jugador se beneficia; el único cambio
es haber mostrado la mano.

**Implicación:** incluir la propia carta en el total; empate = sin efecto.

**Test:** empate → nadie recibe la restricción; la carta cuenta en el total.

### Ta Kona (2223) — lote 6

**Pregunta:** ¿Se puede jugar en el ataque oponente?

**Aclaración:** Sí. Tus Aliados se agrupan al final de la Batalla Mitológica
oponente, pero no ganas una batalla adicional; el «adicional» solo aplica si la
juegas en tu propia Batalla Mitológica.

**Implicación:** el efecto de batalla adicional depende de si es tu batalla o la
del oponente.

**Test:** en batalla oponente → agrupa, no batalla extra; en tu batalla →
batalla extra.

### Héroes de la Concepción (2191) — lote 16

**Pregunta:** ¿Cómo funciona al cambiar objetivos de un efecto con más de una
carta?

**Aclaración:** Los nuevos objetivos deben respetar las condiciones del efecto
fuente (por ejemplo, mantener la calidad de carta oponente). Si hay múltiples
objetivos, solo se puede modificar **uno**; los demás quedan intactos.

**Implicación:** validar el nuevo objetivo contra los filtros del efecto fuente;
cambiar solo un objetivo.

**Test:** múltiples objetivos → uno cambia, los demás intactos; objetivo
inválido → no permitido.

### Haka Pei (2229) — lote 4

**Pregunta:** Si el oponente no tiene objetivos de coste 1 o menos, ¿puedo jugar
Haka Pei y cumplir el destierro/baraja y el robo?

**Aclaración:** No. Sin un objetivo válido no se puede resolver el Talismán.

**Implicación:** exigir al menos un objetivo legal; si no, no se puede jugar.

**Test:** sin objetivo → no ofrecida/ilegal; con objetivo → resuelve.

### Cancha Rayada (2029) — lote 5

**Pregunta:** ¿Puedo anular las Armas que se juegan por su efecto?

**Aclaración:** No. Las Armas se consideran jugadas del paso A al E; terminan de
resolver su entrada mientras siguen bajo la protección de Cancha (no jugar
Talismanes ni usar habilidades mientras se juega la carta). Sí puedes cancelar
las **habilidades** de las Armas ya jugadas, porque se usan después de resolver
Cancha.

**Implicación:** las Armas jugadas por el efecto no son anulables durante la
resolución; sus habilidades sí se pueden cancelar después.

**Test:** intentar anular el Arma durante el efecto → no; cancelar su habilidad
después → sí.

## Tótem

### Hiva (2234) — lote 11

**Pregunta:** ¿Los Oros fuera del juego tampoco pueden disparar?

**Aclaración:** No. Si el efecto no indica zona, solo afecta cartas en juego;
«sus Oros» son los que controla el jugador.

**Implicación:** la restricción aplica solo a Oros en juego controlados por el
jugador.

**Test:** Oros fuera del juego no se ven afectados; solo los controlados en
juego.

## Resumen por lote

| Lote | Cartas con FAQ | Test obligatorio |
|---:|---|---|
| 2 | Duelo Mágico | Empate y carta propia en el total |
| 3 | Paula Jaraquemada | +1 Oro en Vigilia oponente |
| 4 | Haka Pei | Sin objetivo válido no se juega |
| 5 | Cancha Rayada | Armas no anulables; habilidades sí después |
| 6 | Ta Kona, Tukuturi | Batalla oponente vs propia; Oros fuera del juego |
| 8 | Cénuku | «Hasta» 0/parcial/máximo |
| 10 | Pistolas de Duelo | No repetir ETB ya disparada |
| 11 | Hiva | Solo Oros en juego controlados |
| 13 | Cañón Naval | No desterrar cartas botadas por la misma habilidad |
| 14 | Juan Mackenna | Elección y mirar mano son efecto, no condición |
| 16 | Héroes de la Concepción | Respetar filtros del efecto fuente; un solo objetivo |
| 17 | Recta Provincia, ¡Aún tenemos patria! | Trigger después de buscar; trigger al comienzo del turno |
| 19 | Escarapela Nacional | Dos disparos, solo uno entra; un Oro por Vigilia |
| 26 | Trentren Vilu, El Huáscar | No elegir Aliado botado; bonos previos se duplican |
| 27 | Chilpilla | No se protege al jugarse; no-daño es continua |
| 28 | Abrazo de Maipú | No se baraja a sí misma; va a Destierro |
| 30 | Antonio Pincheira | No elegir Oro botado por su habilidad |
