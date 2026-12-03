# F4 — Adopciones del dictamen ECL-010 (dudas del catálogo)

**Adopción.** El director adoptó ECL-010 de forma provisional el 2026-10-07, por delegación del usuario. Se adoptan todas sus respuestas, con su nivel de confianza. Falta añadir la fila de ECL-010 al índice `especialista_claude/README.md` cuando el agente de F1 deje de editarlo.

**Qué se adopta, por duda.**
- **E.ADAN1:** se excluye a la propia carta. En #270/#271 la condición se evalúa en el Paso E, al llegar a la frase; en #033 es una condición de juego del Paso A.
- **E.RAZAS:** se puede elegir un subconjunto no vacío de los efectos cuya Raza se controla. Basta un Aliado y cuenta la Raza actual. La elección queda fijada en el Paso A.
- **E.CONTROL:**
  - la carta va a la zona equivalente del nuevo controlador; un atacante o bloqueador robado sale del combate y un bloqueo robado deja pasar el daño completo (respuesta a la pregunta 4);
  - las Armas siguen al portador y la carta es una copia nueva (usos reiniciados);
  - el control es indefinido salvo que el texto diga otra cosa;
  - Abu Simbel bloquea ganar el control de cartas ajenas.
- **E.MATUSALEN:** el conjunto queda fijado al resolver, y cada carta se revalida al aplicar el efecto.
- **E.MARCAJUSTOS:** toda ganancia de Fuerza por efecto pasa a ser `min(2X, 4)` y cualquier otra modificación por efecto queda prohibida. Las continuas no se ven afectadas (pregunta 1; confianza baja, revisable).
- **E.ANULADO:** se trata como una disparada controlada por quien jugó la carta. Se resuelve justo después del marco anulador y tiene su propio Paso D (opción (a), pregunta 2).
- **E.REDIR:** el nuevo objetivo debe tener el mismo controlador que el objetivo inicial. Elige quien juega #251 y solo cambia una ranura.
- **E.BUSCAR_REEMPL:** Lilith es una disparada en el Paso C, una vez por marco, con el límite «dos veces por turno» por instancia (pregunta 3).
- **E.COLAPSO:** es un coste alternativo y además «sin pagar su coste». Se autoriza corregir `datos/costes_alternativos.json` dentro de F4 para incluir #276/#291 (pregunta 6).
- **E.JUGAR2:** sustituye el filtro de coste impreso. Si no se desterró nada, ninguna rama se aplica (pregunta 5).
- **E.COSTE0:** un Oro no tiene coste. Para anular se usa el coste B1; en juego, el impreso más los modificadores continuos.
- **E.ALTAR:** la carta es una carta propia que controla el rival. Se paga su coste impreso más los modificadores continuos y luego se juega sin pagar.
- **E.ESCRITURA:** las dos primeras cartas interactuables se muestran de forma dinámica durante el turno y se juegan pagando su coste (coste ≥ 1). El Castillo se baraja al terminar el efecto.

**Pendiente.** Cuando cada criterio se aplique en el motor, se canoniza como CP. **E.COSTE0 implementado y canonizado como CP-044 (2026-10-07, [F4_ecl012](F4_ecl012.md)).** El resto de ECL-010 sigue pendiente.

# Adopciones del dictamen ECL-011 (límite de DAR 7.5 y Cementerios)

**Adopción.** El director adoptó ECL-011 de forma provisional el 2026-10-07, por delegación del usuario.
- **P1:** «un Cementerio» = el de cualquier jugador, todas las cartas del mismo (lectura estricta, confianza media); «de los Cementerios» permite mezclar. Elige el controlador en el Paso A; puede elegir 0. Cada carta va al Castillo de su dueño y solo se barajan los Castillos que reciben cartas.
- **P2:** el límite por defecto de una vez por turno se aplica también a las disparadas. No se aplica a continuas, palabras clave, costes alternativos ni condiciones de juego. Cada copia tiene su propio uso. Se implementa tras integrar la oleada 1 (invertir el defecto de las disparadas: solo `una_vez_por_turno: false` explícito las deja ilimitadas).
- **P3:** el contador va por habilidad y por copia física; una copia nueva lo reinicia; los modos de una misma habilidad comparten el contador.
- **P4:** ilimitadas: #145, #179; dos por turno: #091, #300, #114; tres por turno: #273. «Una vez en tu turno» solo vale en el turno del controlador (ECL-004 Q4).
- **P5 (#150):** el Oro generado dura hasta el fin de turno; el Descartar queda pagado aunque la búsqueda falle. La rama «Castillo» se puede elegir sin Arma; la rama «Cementerio» exige un Arma de coste 1 al declarar.

# Adopciones del dictamen ECL-012 (dudas de la oleada 1)

**Adopción.** El director adoptó ECL-012 de forma provisional el 2026-10-07, por delegación del usuario.
- **Q1:** Barajar/Destruir/Desterrar «una carta» sin zona = solo cartas en juego, de ambos jugadores salvo «oponente»/«que controles»; la fuente es elegible salvo «otra»; las cartas `jugandose` no. Confirma la lectura de #257 Carcosa.
- **Q2:** #051 Sariel bloquea activadas y disparadas (añadir la restricción `disparar`), no continuas ni palabras clave.
- **Q3:** «Ángel» = Aliado cuyo nombre contiene «Ángel» (#002, #030, #006, #050, #123, #249, #299), como arquetipo por nombre.
- **Q4:** «Sólo controlas X» con cero Aliados no se cumple (ya implementado).
- **Q5:** «Al comienzo del turno» no se dispara en el turno 1; «comienzo del juego» y «comienzo de la Vigilia» sí.
- **Q6:** #072 Remiel: una sola búsqueda en una zona elegida (Castillo o Cementerio) para ambas cartas. Se adopta: se reabre #072 (`completo_carta: false` hasta corregir programa y tests).
- **Q7:** en activadas con `elegir_entre`, la opción se elige en el Paso A y su coste se paga en el Paso B; una opción impagable o sin efecto no se ofrece; todas las opciones comparten el límite por turno.
- **Q8:** E.COSTE0 se canoniza como CP-044; se emite solo en una resolución efectiva cuando el criterio cambia el resultado, nunca desde consultas.
- **Estado (2026-10-07, [F4_ecl012](F4_ecl012.md)):** implementados Q1 (donde desbloquea cartas), Q2, Q3, Q5, Q6 (CP-045), Q7 (CP-046), Q8 (CP-044) y de Q9 el Yelmo #215; pendientes Asmodeus (#013/#093) y Belial.
- **Q9:** Asmodeus ETB según CP-013; su activada alcanza cualquier Castillo, de 0 a 2 cartas; Yelmo #215 usa el tipo de la carta descartada; «sólo puedes poner en juego un X por turno» cubre cualquier entrada en juego; quitar una palabra clave prevalece sobre concederla. Belial: se mantiene el límite por copia (ECL-011 P3).
- **Actualización (2026-10-12, [F3_ecl019b](F3_ecl019b.md)):** Q7 también para disparadas (`modos_declaracion`, #032 Cain) y #246 Arcanistas migrada a `opciones`.

## Adopciones de ECL-027 (oleada 3 de F4 y Miguel), 2026-10-31

Dictamen: `criterios_provisionales/especialista_claude/ECL-027_oleada3_f4.md`. Único punto «para el usuario» (P12) decidido por el usuario el 2026-10-31 según la recomendación; el resto adoptado por el director por delegación. No se reabren #229 (ECL-026 P3), #231/#235 (ECL-026 P6), la Fase Final como disparada (ECL-020) ni el momento por defecto de #201 (ECL-004 Q4 / ECL-014).
- **Sin cambio (coincide con lo implementado):** P1 #119 (`hasta` de 0 a N); P4 parte 1 (#005: objetivo no vigente en el Paso E cuenta 0); P5 #184 (cartas realmente movidas; condición en el Paso A); P6 #142/#189 (sin portador = 0; la Fuerza del portador incluye el +1 de la propia Arma); P7 #153 (coste impreso en la Mano); P10 suelo de Fuerza `max(0, suma)` (base literal `01:12`); P13 #173; P14 #222.
- **P12 #087 Abel (usuario):** «Héroes que controles o Aliados que controle tu oponente» = elegir una de las dos cuentas en el Paso A; un modo con cuenta 0 no puede elegirse.
- **Cambios a aplicar:**
  - **P2 #201:** con 0 Aliados no es usable (resolvería un 0 %); sin resto no se baraja (`08:45-49`).
  - **P3:** la Fuerza de un Aliado fuera del juego es su Fuerza impresa, no 0 (Satanás #009/#027). CP nuevo.
  - **P4 parte 2 #005:** un Oro o una carta de coste 0 no puede elegirse como objetivo.
  - **P9 #259 Golpe Solar:** la reducción son las cartas realmente descartadas, aplicada en el Paso B del Aliado (B1, mínimo 0; ejemplo literal `08:624-629`); en la rama Cementerio el Paso A valida con la reducción máxima posible y el Paso E revalida. Revisa CP-088.
  - **P11 #043:** «de un Castillo» se elige en el Paso A (ECL-012 Q9); el disparo en el paso 2 de la Agrupación propia y no en el turno 1 ya coincide.
  - **P16:** la salida opcional de un Arma al expirar una conversión la elige el controlador previo en ese momento, en bloque APNAP, al cerrar el paso c de la Fase Final o el paso 1 de la Agrupación, antes del Robo y de «Al comienzo del turno»; falta la prueba con #141. Revisión menor de CP-071.
- **O1 (desvío de implementación, no duda):** las cartas de Cementerio elegidas con «hasta» en `repartir` / `op: hasta` (#142, #005, #184, #222) deben elegirse en el Paso A (`08:294-295`, ECL-011 P1). Corregir cuando se toque `repartir`.

## Adopciones de ECL-028 (D.HIST y aplicación de ECL-027), 2026-11-01

Dictamen: `criterios_provisionales/especialista_claude/ECL-028_hist_y_ecl027.md`. Puntos «para el usuario» H1 y H7(a) decididos por el usuario el 2026-11-01 según la recomendación; el resto adoptado por el director por delegación. No se reabren H6 (#230: ECL-005 Q9 y Q13.5) ni H8 («en la Fase Final» sin «tu» = ambas: ECL-020 U-c).
- **Sin cambio:** H2 (coste B1 en «de coste N o más», `06:76-78`; el impreso solo para restricciones, `08:472-474`); H4 («no has puesto Oros» = cualquier entrada de un Oro; ECL-012 Q9(e)); H5 (#176: Aliado cualquiera o carta con «Bandido» en el nombre); S1 (Satanás: una activada con dos modos en el Paso A, ofrecida sin Aliado que subir; probar que con Aliado en el Cementerio no se declara la ranura vacía); S3 (la cota del Paso A de #259 no reserva el Oro del Talismán).
- **H1 #120 Raguel (usuario):** dos límites a la vez: como máximo un Oro puesto en juego por turno, por cualquier vía, y solo en el turno propio (impide p. ej. #265 en turno ajeno). Requiere un punto único de control de entrada de Oros. CP nuevo.
- **H3 #161:** «Barajaste cartas» cuenta también el «Barájalo» de un Talismán al resolverse (#041) y el «Baraja el resto» con al menos una carta (`08:45-49`).
- **H7 #129/#089 (usuario en (a)):** «daño» sin especificar abarca combate y directo (`08:197-198`): registrar el daño por Botar de efectos. #089 solo cuenta daño a un Castillo ajeno; #129 el de esa misma carta; Botar como coste no cuenta; el Botar que tu efecto hace a tu propio Castillo no cuenta. CP nuevo (puede incluir H3).
- **S2 #259:** el modo Cementerio solo se ofrece si hay al menos un Aliado que cumpla la cota (CP-069); con candidata, el objetivo es obligatorio. Revisión menor de CP-069.

## Adopciones de ECL-029 (D.TRIGMOV), 2026-11-01

Dictamen: `criterios_provisionales/especialista_claude/ECL-029_trigmov.md`. Puntos «para el usuario» 2 y 3 decididos por el usuario el 2026-11-01 según la recomendación; el resto adoptado por el director por delegación. No se reabren los puntos 4 (Botar como coste no es «por daño»: D16, ECL-028 H7(b), ECL-025) ni 6 («por un Aliado»/«efecto oponente»: ECL-018 R1–R3, P1).
- **P1 #004 Uriel (cambio estructural pequeño):** «jugarlo de tu Destierro» es un permiso de jugar desde el Destierro, como Exhumar (`08:240-251`), no una activada: no se cancela, no abre Paso D propio, no consume límite por turno; no se ofrece si no se puede pagar (`08:168-169`).
- **P2 (usuario):** «Cuando sea…» sin zona (#004, #235, #112, #296) solo se dispara si la carta sale del juego, salvo verbos que solo ocurren fuera del juego (Descartar, Botar) o texto que nombra la zona. Coincide con lo implementado.
- **P3 #126 Arakiel (usuario):** «jugarlo sin pagar su coste» = jugar una copia de Arakiel de tu Castillo (`08:102-105`): buscarla por nombre, jugarla sin pagar su coste y barajar; el modo se elige en el Paso A y el Descarte es el coste. Conectar la rama.
- **P5 #089/#233:** «dejas de Botar o Desterrar» detiene solo esa acción y lo que sigue tras «Luego» tampoco se aplica; la cláusula entera funciona como Escudo de Daño en línea (D16, ECL-016 Q1). La rama de #089 «Desterrar del tope por efecto oponente» no es disparada con Paso D. «Oponente» califica solo a «efecto»; se mide por el controlador del efecto (`08:133-134`); prueba de que un coste no activa #089.
- **P7 #300 Lucifer:** rama del Cementerio: cualquier Cementerio, objetivo en el Paso A, el silencio dura mientras la carta siga allí. Completar.
- **P8c #114 Los Siete Sellos:** exime solo los costes adicionales (B2) que otras cartas imponen al jugar o usar un Sello; no el impreso, ni los costes propios de la habilidad, ni los aumentos B1. Completar.
- **P8a #071, P8b #112:** sin duda reglamentaria; solo falta la parte técnica.

## Adopciones de ECL-030 (dudas de ECL-028, ECL-029 y D.KWTEMP), 2026-11-02

Dictamen: `criterios_provisionales/especialista_claude/ECL-030_dudas_ecl028_ecl029_kwtemp.md`. Punto «para el usuario» C1 decidido por el usuario el 2026-11-02 según la recomendación; el resto adoptado por el director por delegación.
- **Sin cambio (coincide con lo implementado):** A1 (aviso CP-091 al registrar el hecho, solo si alguna carta lo lee; técnico); A2 (el veto de Raguel se evalúa para quien pone el Oro; hoy coincide con el futuro controlador; anotarlo en CP-092); A4 («Barájalo» de un Talismán abortado cuenta como Barajar; coincide con ECL-023 U2); B1 (aviso CP-097 al elegir el modo en el Paso A); C2 Belfegor (ECL-009 D2: Exhumar con coste adicional de Botar 3 en el Paso B; ese Botar no es daño; solo falta la parte técnica); C3 #113 (condición del pago fijada en el Paso B, ECL-005 Q13.4; no es disparada); C5 (`debe_atacar` obliga si puede; con tope, el jugador elige qué obligados llenan las plazas); C6 («un Aliado» sin calificador = en juego de cualquier jugador; DAR 08:15-16, ECL-012 Q1).
- **C1 #095 Orden Restaurado (usuario):** Indestructible es indefinido (DAR 7.5); «este turno» acota solo la inmunidad a efectos oponentes. CP nuevo.
- **A3 Raguel:** con varios Oros y un solo hueco elige quien hace la puesta; tomar el primero solo vale si ese orden lo eligió él libremente. Revisión menor de CP-092.
- **B2 #071 Camael (corrección):** la rama Cementerio es objetivo del Paso A (DAR 08:69-70, CP-068, ECL-029 P8a); #071 no cuenta como completa hasta corregirlo. Raguel #120 y Remiel #072 tienen el mismo desvío de bajo impacto: corregir cuando se toque `buscar`.
- **C4 #024/060 Estirpe Maldita:** valores de coste distintos entre tus Aliados contados en el Paso E; un solo Castillo elegido en el Paso A; cada carta entra como Aliado de Fuerza 2 sin habilidad y cuenta como entrada en juego (un Oro impreso no consume el cupo de Raguel); el +1 permanente alcanza a los recién puestos. CP nuevo.
- **CP sugeridos:** CP-098 (#095), CP-099 (#113), CP-100 (Estirpe Maldita), CP-101 (canonizar ECL-009 D2); revisión de CP-092 (A2, A3).

## Adopciones de EIM-001 (daño y su modificación, pieza `D.DANO`), 2026-11-02

Dictamen: `criterios_provisionales/especialista_imperio/EIM-001_dano_de_combate.md` (Especialista Imperio, serie nueva). Los seis puntos «para el usuario» los decidió el usuario el 2026-11-02 **aprobando íntegramente los defaults conservadores** propuestos; el resto del dictamen lo adopta el director por delegación. No se reabren CP-079, CP-085, CP-091, CP-094, CP-053, CP-074, CP-101, D15 ni D16: el dictamen los respeta y se apoya en ellos.

- **(1) Q1(b) #033 Enoc — modelo de daño al bloqueador: NO se adopta.** El DAR no define ni cuantifica daño a los Aliados en el combate: el bloqueador se Destruye por comparación de Fuerzas y solo la diferencia es daño al Castillo. Enoc duplica únicamente el daño al Castillo (exceso sobre el bloqueador, o Fuerza completa si no fue bloqueado). **#086 Elías queda bloqueada**: su texto presupone un daño al bloqueador que el DAR no cuantifica; no se conecta hasta que se decida un modelo, y no se decide ahora por no inventar reglas.
- **(2) Q1 «un Aliado»: literal, cualquier Aliado en juego** (propio o del oponente). El texto no dice «tus» ni «que controles» y D15 no aplica aquí porque la carta sí elige un objetivo concreto.
- **(3) Q2 #077 Moloch: la cláusula «no hacen daño» suprime solo el daño de combate**, no el Botar de una habilidad del Aliado bloqueado. Queda como duda abierta declarada (no bloquea la pieza).
- **(4) Q3 #218: «todo el Daño» incluye cualquier evento de daño al jugador, tenga o no carta fuente.** No se añade una restricción de fuente que la carta no tiene.
- **(5) Q3 ventana: la Guitarra NO se ofrece en el Paso D.** Se usa en la Vigilia propia o en la Guerra de Talismanes (CP-055 / ECL-014 Q2); para cubrir el combate del oponente hay que activarla en su Guerra, antes de C4.
- **(6) Q4 #297: «este y el siguiente turno» son dos turnos globales** (el actual y el ordinal siguiente completo, CP-053.1), uno de cada jugador; no dos turnos de cada jugador.

**Sin cambio (coincide con lo ya adoptado o es DAR literal):** Q1(a) solo se duplica el daño al Castillo; el Aliado de Enoc se elige en el Paso A y es visible en el D (ECL-013 U1); la duplicación se purga si la copia sale del juego o cambia de identidad y no se transfiere a una reentrada; Q2 «bloqueados» = atacantes bloqueados, alcance a ambos jugadores (D15) y tope de 3 atacantes por jugador; Q2 el bloqueador se Destruye igual y el atacante cuyo bloqueador salió del juego hace daño completo; Q3 no cubre el Botar pagado como coste (CP-091, CP-101, D16) y sí el daño enviado al Destierro; Q3 expira en el paso c de la Fase Final; Q4 «hasta tu próximo turno» termina en el paso 1 de la Agrupación del controlador (CP-053.3, CP-074, ECL-008); la supresión de #149/#297 no impide la Destrucción por comparación ni afecta al daño directo, y sobrevive a la salida de su fuente.

**Siguiente:** implementar `D.DANO` en tres encargos (1A refactor puro con huellas `paso_d_referencia.json` idénticas; 1B modificadores del que hace el daño; 1C supresiones del que lo recibe). Los CP que salgan serán **CP-102** en adelante; CP-100 sigue reservado para Estirpe Maldita.
