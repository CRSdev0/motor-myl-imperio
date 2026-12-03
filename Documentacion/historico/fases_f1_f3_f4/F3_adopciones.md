# F3 — Adopciones de dictámenes del Especialista Claude

Adoptados por el director, por delegación del usuario. Cuando terminen los agentes en curso hay que trasladar estas filas al índice `criterios_provisionales/especialista_claude/README.md`.

## ECL-008 (D1, D4, D5, D6, D11), adoptado provisionalmente el 2026-10-07

### P1: cambio de zona dentro del juego

**Contexto.** El conflicto viene del motor, no de un criterio adoptado. Hoy `mover()` y `agrupar()` renuevan la identidad de copia y reinician «una vez por turno» en cualquier cambio de zona, también dentro del juego. Si esa renovación borrara los efectos con duración, rompería Tetramorfo (#212), Magog/Gog/Lanza (#144, #082) y Azi (#151).

**Adoptado (premisa A1).**
- Los efectos con duración se conservan mientras la carta se mueve dentro del juego y se purgan solo cuando sale del juego. Son los `efectos_temporales` de F3 etapa 0: silencio, conversión, «no agrupable» y Fuerza permanente.
- **D3 no cambia.** Mover una carta dentro del juego sigue reiniciando «una vez por turno».
- **ECL-006 no cambia.** Ese mismo movimiento sigue invalidando la carta como objetivo, porque `identidad_copia` se renueva.

**Revisable.** Si alguna vez se decide que D3 no debe aplicarse a los movimientos internos, se reabre.

### Respuestas adoptadas

| Duda | Criterio adoptado |
|---|---|
| D1 | Perder la habilidad no revierte nada ya resuelto. Mientras dure, la carta deja de tener continuas, usos futuros, palabras clave y habilidades concedidas. Una habilidad ya declarada termina de resolverse. |
| D4 | Convertir con cambio de zona no es entrar ni salir del juego: no hay ETB ni salida y no aplican las restricciones de entrada (las de estado sí). Si el texto no indica zona, la carta va a la zona de su nuevo tipo y vuelve a la de su tipo impreso al expirar (P2: se adopta). En #136, «convertidas» se refiere al tipo actual. |
| D5 | Tótem convertido en Aliado: Fuerza 0, salvo que el texto la fije. En #143 la Fuerza se fija al resolver y dura el turno (P3: se adopta). Aliado→Oro→Aliado recupera su Fuerza impresa; los bonos permanentes quedan en pausa y vuelven (confianza baja). |
| D6 | Perder y recuperar la habilidad sin moverse no restituye el uso «una vez por turno». |
| D11 | Agrupar no crea copia de entrada o salida. Una carta que ya está en su zona de destino no cuenta como agrupada. «No puede ser agrupado» también bloquea la Agrupación natural. |

## ECL-009 (D2, D3, D7–D10; F1 Q14–Q16): adoptado provisionalmente el 2026-10-07

Se adoptan todas las respuestas del dictamen. Sobre sus preguntas:

1. **Ventana de evento para acciones sin marco** (combate, efectos diferidos, acciones de regla): **se adopta**, con las reglas del Paso D. En combate se sitúa entre C4.b y C4.c y empieza el defensor. La confianza del dictamen es baja-media y la regla amplía ECL-004 Q3, así que es revisable; se informará al usuario en el próximo resumen.
2. **#280 y #245:** se aplica el alcance mínimo.
3. **#014, #047 y #147 tienen Exhumar** (plantilla autorreferente, D2).
4. **Una respuesta de prevención con «hasta N»** exige elegir al menos un objeto.
5. **#116 (cupo compartido o separado):** prevalece lo que ya fija `tests/test_jugar_sin_coste.py`. El implementador lo verifica.
6. **#276/#291 Colapso Global** podría ser un coste alternativo. Queda anotado para revisarlo en F4 antes de conectarlas.
7. **Aplicación (F3 etapa 5, 2026-10-12):** D7.4 (Azazel por coste alternativo = jugada sin pagar su coste) canonizado como CP-066 y D7.2 (jugar desde el Cementerio por un efecto no es Exhumar) como CP-067; el cupo de #116 es por jugador y por turno, ya fijado por `tests/test_jugar_sin_coste.py` (punto 5). Registro y dudas en [F3_etapa_5](F3_etapa_5.md).

- **Aplicación D4/D5 (F3 etapa 6, 2026-10-12):** convertir en juego (sin ETB ni salida, reubicación por tipo, Armas al Cementerio, conservar el turno de entrada) como CP-071 y la Fuerza de la carta convertida (expresa, impresa o 0; concreta CP-025) como CP-072. Registro y dudas en [F3_etapa_6](F3_etapa_6.md). La conversión temporal, la habilidad concedida y la conversión al resolver (D4 expiración, #143, #151…) quedan para la etapa 7.

## Adopciones de ECL-013 (silenciar), 2026-10-08

Adoptado por el director por delegación; U1 y U2 decididos por el usuario el 2026-10-08.
- **Q1 / U1 (usuario):** en activadas y disparadas el objetivo se elige en el Paso A y es visible para el rival en el Paso D. Se implementa ahora como cambio estructural; #212 y #134 quedan parciales hasta entonces. **Aplicado el 2026-10-12** ([F3_u1_objetivos](F3_u1_objetivos.md)): #212 y #134 completas de nuevo; CP-060 para el caso límite de la disparada sin candidatas.
- **Q2:** para el anti-bucle (DAR 7.7) cuenta solo la entrada en juego desde fuera del juego; moverse dentro del juego no. Contador de orden de entrada propio, no `identidad_copia`.
- **Q3 (#193):** no caduca; afecta a la próxima carta que entre, una sola; dos #193 pendientes los consume la misma carta; cuenta el tipo con que entra; si la carta es inmune, el efecto se agota sin silenciarla.
- **Q4:** CP-048 confirmado; los silencios por nombre o continuos se reevalúan.
- **Q5:** #191 Malleus solo silencia cartas en juego. CP-047.4 / U3: se protegen solo las disparadas ya declaradas; el silencio se comprueba en el Paso A de cada una.
- **U2 (usuario):** «hasta la Fase Final», «por el turno» y el Oro virtual terminan en el paso c de la Fase Final (`05_fases.md:118-119`).

## Adopciones de ECL-014 (agrupar y exhumar), 2026-10-09

Adoptado por el director por delegación; Q1 y Q2 decididos por el usuario el 2026-10-09.
- **Q1 (usuario):** «agrupar un Oro» admite un Oro propio o rival. Se reescribe CP-051.2. El choque entre ECL-005 («cualesquiera») y ECL-010 E.ANULADO («de su Oro Pagado») se resuelve así: cada uno vale para la carta cuyo texto lo dice; sin indicación, propio o rival.
- **Q2 (usuario):** momentos por defecto de las activadas (ECL-004 Q4): sin indicación, en la Vigilia propia y en la Guerra de Talismanes de cualquier turno, con prioridad; «En tu Vigilia» solo en la Vigilia propia; «(una vez) en tu turno», en la Vigilia propia y la Guerra del turno propio; nunca en la Agrupación, en ataque/bloqueo/daño ni en la Fase Final; en el Paso D solo los modos de respuesta.
- **Q3:** las disparadas de salida reciben la misma declaración opcional que el ETB; Castiel #124 pasa a `opcional`.
- **Q4:** Exhumar usa los tiempos normales de la carta; los objetivos de declaración se eligen en el Paso A también para una carta exhumada (quitar la limitación a la Mano).
- **Q5:** CP-052 correcto; corregir las citas de CP-053 y CP-054 (no literales); CP-051.2 se reescribe por Q1.

## Adopciones de ECL-015 (disparadas de salida), 2026-10-09

Q1 y Q2 decididos por el usuario el 2026-10-09; Q3 adoptado por el director.
- **Q1 (usuario):** toda disparada, sea obligatoria u opcional y de cualquier evento (salida, entrada, comienzo de turno o fase, ataque, descarte…), se declara, se ordena por APNAP y abre su propio Paso D (F1 Q12). Que sea opcional solo decide si se declara. La elección de orden aparece solo si un jugador tiene dos o más disparadas en su bloque.
- **Q2 (usuario):** la disparada de salida la controla en todo quien controlaba la carta al salir: declaración, orden, condiciones, costes, Paso D y efecto, incluido el sentido de «tu oponente». La regla del dueño solo fija el destino de la carta. Se canoniza como CP al aplicarse.
- **Q3:** se mantiene el modo de declarar la mezcla obligatoria + opcional, con las salvaguardas del dictamen: una obligatoria inutilizable no bloquea; omitir una utilizable se rechaza sin mutar estado, log ni RNG; reenviar no duplica ni reordena.

## Adopciones de ECL-016 (disparadas surgidas en combate), 2026-10-11

Q1 y Q2 decididos por el usuario el 2026-10-11.
- **Q1 (usuario):** el daño de combate se aplica completo en el paso c (destrucciones y daño al Castillo como un solo daño). Las disparadas que surgen en c (salidas de Aliados destruidos, Botar por daño, entradas al Cementerio, «hacer daño») se declaran todas en el paso d, en un único bloque APNAP (atacante primero) con un Paso D por disparada. El orden no depende de la configuración de la ventana. Si un Castillo se vacía en c, la partida termina y no hay paso d. Los Escudos de Daño no son disparadas y actúan dentro de c (D16). Se elimina la exclusión de semillas de `test_paso_d`.
- **Q2 (usuario):** fuera del combate, una disparada que nace durante un efecto se declara al terminar ese efecto (nunca entre una carta y otra), y se usa antes que las disparadas que ya estaban pendientes del bloque (Anexo 2, Bifrost/Seiryu).

## Adopciones de ECL-017 (disparadas durante efectos y costes), 2026-10-12

Q1 y Q2 decididos por el usuario el 2026-10-12; Q3 y Q4 adoptados por el director.
- **Q1 (usuario):** una disparada nacida durante un efecto se declara al terminar el efecto completo más externo (todo el Paso E de la carta o habilidad, con el cierre del Talismán), no el verbo concreto (Anexo 2, Seiryu). Se cambia el contrato técnico de CP-057; se mantiene que la nacida se usa antes que las pendientes. Coherente con CP-037/038.
- **Q2 (usuario):** las disparadas que nacen al pagar un coste se declaran en el paso C de esa jugada o habilidad, tras el pago completo (paso B), en el mismo bloque APNAP que las disparadas por uso; nunca en mitad del pago.
- **Q3:** dos disparadas del mismo evento en una carta forman un bloque que su controlador ordena (sin cambios).
- **Q4:** el orden daño → salida del combate no tiene implicaciones reglamentarias adicionales.
- **Abierto (cerrado por ECL-018, ver más abajo):** «Descartado por un Aliado» (#009/#027 Satanás) y el coste.
- **Aplicación (2026-10-12):** Q1 y Q2 implementados; Q2 canonizado como CP-058 y el contrato de CP-057 revisado sin CP nuevo. Registro y dudas en [F3_ecl017.md](F3_ecl017.md).

## Adopciones de ECL-018 («Descartado por un Aliado»), 2026-10-12

P1 y P2 decididos por el usuario el 2026-10-12; el resto adoptado por el director.
- **R1:** «por un X» (sin «efecto») cubre el coste (paso B) y el efecto (paso E) de una habilidad de una carta de tipo X, y el coste impreso al jugar esa carta X. **P2 (usuario):** el coste impreso al jugar el propio Aliado (#068 Baphomet) cuenta.
- **R2:** «por efecto(s) de X» y «por efectos oponentes» cubren solo el efecto (#213, #255, #262, #089, #266).
- **R3:** las acciones de regla (exceso de Mano, etc.) no tienen carta fuente.
- **Casos:** coste de habilidad de un Oro o Arma (aunque la porte un Aliado): no cuenta; efecto de un Talismán: no cuenta; efecto de un Aliado que hace descartar al rival (#154, #072): cuenta.
- **P1 (usuario):** un coste adicional impuesto por otra carta (#254/#292, #045) sobre la acción de un Aliado tiene como fuente al Aliado.
- **Contrato:** el tipo de la fuente es el que tiene la carta en ese momento (conversiones); el coste impreso al jugar o exhumar un Aliado pasa esa carta como fuente; Uriel (#004/#054) y Yomiel (#156) usan el mismo filtro al conectarse.
- **Aplicación (2026-10-12):** CP-059; registro en [F3_ecl018.md](F3_ecl018.md).

## Adopciones de ECL-019 (objetivos en el Paso A), 2026-10-12

Q1 y Q2 decididos por el usuario el 2026-10-12; Q3 adoptado por el director.
- **Q1 (usuario):** una habilidad cuya cláusula incluye una parte con objetivo no puede utilizarse si no existe un objetivo legal (07:46-49; ejemplo de Goetia, 08:642-645), aunque el resto no tenga objetivo. Excepciones: la parte dice «hasta», su «puedes» la abarca solo a ella, o el objetivo está fuera del juego (08:646-651). Un objetivo con inmunidad parcial (Indestructible) es elegible si el resto supera el 0 %. #144 Magog pasa a declarar su objetivo en el Paso A.
- **Q2 (usuario):** una disparada obligatoria sin objetivo legal en el Paso A **no se utiliza**: no abre Paso D, no aplica el resto ni cuenta como usada. Se reescribe CP-060 en este sentido (sustituye la versión provisional del implementador).
- **Q3:** una carta no puede ser objetivo de su propia habilidad cuando el coste de esa misma habilidad la mueve (umbral del 0 %, 07:46-48, ECL-007 Q2); se excluye en el Paso A (#233 Miguel Grau).
- **Aplicación (2026-10-12):** Q1, Q2 y Q3 implementados; CP-060 reescrito (sin CP nuevo). Registro y dudas en [F3_ecl019.md](F3_ecl019.md).
- **Complemento de ECL-019 (director, 2026-10-12):** (a) una disparada opcional sin objetivo legal no se ofrece en la declaración opcional (coherencia con Q2); (b) el umbral del 0 % de 07:46-48 (ECL-007 Q2) se aplica también a las disparadas: si ninguna parte de la habilidad tendría efecto real, no se utiliza. Ambos son recomendación del dictamen ECL-019 no marcada para el usuario.
- **Aplicación del complemento (2026-10-12):** (a) y (b) implementados, más el modo elegido en el Paso A para disparadas (`modos_declaracion`, #032 Cain) y activadas con `opciones` (#246 Arcanistas); ver [F3_ecl019b.md](F3_ecl019b.md).

## Adopciones de ECL-020 (paso b de la Fase Final), 2026-10-12

U-a, U-b y U-c decididos por el usuario el 2026-10-12; el resto adoptado por el director.
- **Q1 / U-a (usuario):** en el paso b actúan ambos jugadores, solo con cartas cuyo texto lo permita (05_fases.md:116-117; #197). Empieza el jugador activo, se alterna y se cierra con dos pases consecutivos (como ECL-004 Q2).
- **Q2:** «Al comienzo de la Fase Final» y «En la Fase Final» son la misma ventana: paso a si son habilidades (disparadas), paso b si son permisos de jugar una carta. Cartas con permiso de paso b: #197, #103, #106, #138, #260, #125, #174.
- **Q3:** en el paso b no se activan habilidades (ni por defecto ni con momento explícito); el momento `fase_final_propia` de activadas se retira o queda sin uso. #077 Moloch: activada en Vigilia y disparada opcional del paso a.
- **Q4:** Aliados, Tótems y Armas pueden jugarse en el paso b si su texto da la ventana; Exhumar por sí solo no abre el paso b. **U-b (usuario):** #125 y #174 solo en la Fase Final propia.
- **U-c (usuario):** «En la Fase Final» sin posesivo (#264) y «En cada Fase Final» (#248) se disparan en la Fase Final de ambos jugadores.
- **Aplicación (2026-10-12):** implementado (CP-061 = prioridad desde el activo); `fase_final_propia` retirado de las activadas, `fase_final_oponente` y `momentos_jugar` añadidos; ninguna carta conectada (#197 no expresable). Registro y dudas en [F3_ecl020.md](F3_ecl020.md).

## Adopciones de ECL-021 (jugar sin coste), 2026-10-12

Q1, la rama de #001 y el recargo doble de #208 decididos por el usuario el 2026-10-12; Q2–Q4 adoptados por el director.
- **Q1 (usuario):** la carta que un efecto juega desde zona pública (Cementerio, Destierro, propio o rival) es un objetivo: se elige en el Paso A de la fuente, el rival la ve en el Paso D y se revalida en el Paso E (CP-041). Desde la Mano se elige en el Paso E (ECL-007 Q1). Aplica el umbral del 0 % y la excepción «fuera del juego» de ECL-019 Q1.
- **Rama (usuario):** «de tu mano o de un Cementerio» (#001/#015/#028): la rama se declara en el Paso A (y su objetivo si es Cementerio).
- **Q2:** #094 «Desterrarlo» = el propio Juramento (estructura «Puedes [coste] para [efecto]»).
- **Q3:** el recargo de #208 afecta a ambos jugadores. **Usuario:** dos #208 en juego acumulan el recargo (+2).
- **Q4:** #094 «un Cementerio» = cualquiera de los dos, una sola carta (ECL-011 P1).
- **Aplicación (2026-10-12):** Q1, rama y recargo implementados; CP-068, CP-069 y CP-070. #094, #247 y #245 migradas; #001/#015/#028 sin conectar (falta la reducción de coste). Registro y dudas en [F3_ecl021.md](F3_ecl021.md).

## Adopciones de ECL-022 (convertir), 2026-10-13

U1 y U2 decididos por el usuario el 2026-10-13; el resto adoptado por el director.
- **Q1:** el filtro «sin habilidad» incluye toda carta que hoy no tiene habilidad (impresa sin texto, convertida sin habilidad, silenciada por cualquier vía, también continua o por nombre); no la protegida. Debe usar `continuas.silenciada`.
- **Q2:** con «no puede perder su habilidad», la carta cambia de tipo y conserva su habilidad (CP-048, 7.1); la protección se evalúa sobre el tipo resultante.
- **Q3 / U1 (usuario):** un atacante o bloqueador que deja de ser Aliado sale del combate sin destruirse ni hacer daño; si era bloqueador, su atacante hace el daño completo.
- **Q4:** un Oro convertido en Aliado puede atacar si está en juego desde la última Agrupación de su controlador o tiene Furia; no dispara «cuando entra en juego» ni consume #193. **U2 (usuario):** `turno_entrada_juego` se registra en toda entrada en juego desde fuera (Líneas, Reserva, Oro Pagado).
- **Q5:** no se comprueban límites de copias al convertir; solo las prohibiciones de convertir (#114, #238, #046).
- **Nota del director (2026-10-18):** la aplicación de Q1–Q5 está registrada en el registro de etapa, no en este archivo de adopciones; CP-048 se aplica sobre el tipo/zona resultante, CP-071 y CP-072 se conservan, y Q3/U1 se canoniza como CP-073. Evidencia y pendientes en [F3_ecl022](F3_ecl022.md). No se inicia la etapa 7.

## Adopciones de ECL-023 (conversión avanzada, etapa 7), 2026-10-18

U1, U2 y U3 decididos por el usuario el 2026-10-18; el resto adoptado por el director.
- **7A:** al expirar no se comprueban copias ni «Única»; la reubicación reinicia «una vez por turno» (D3, P1). Se rechaza una conversión temporal de una carta cuyo tipo impreso no tiene zona en juego propia (Talismán; Arma sin portador).
- **7B:** (a) conversiones sucesivas reemplazan el tipo; las concesiones coexisten, cada una con su duración. (b) Sobre carta silenciada se concede pero queda suprimida mientras dure el silencio; sobre protegida, se concede y queda protegida según el tipo resultante. (c) **U3 (usuario):** «su coste» (#143) = coste en juego de CP-044 (impreso + modificadores continuos, sin reducciones B1 ni recargos B2; sin coste impreso, 0); se corrige CP-076. (d) «Tu» en un texto concedido = controlador actual de la carta.
- **7C:** (a) **U2 (usuario):** tras un aborto reglamentario se convierte igual; no se convierte si es anulado o hay derrota; tras un error técnico, Cementerio. (b) **U1 (usuario):** convertirse al resolver es una entrada en juego: cuenta para «un X por turno» y para `turno_entrada_juego`; las disparadas de entrada leen las características de origen (Talismán). Se reescribe CP-077. (c) Exhumado: Destierro (ECL-009). (d) #114, #238 y #046 no le afectan. (e) «Tu zona» = la de quien lo jugó; al salir del juego va a la de su dueño.

## Adopciones de ECL-024 (prevenir), 2026-10-19

Decisiones 1–4 del usuario el 2026-10-19; el resto adoptado por el director.
- **1 (usuario):** #268: «además tu oponente Descarta» vale para ambos modos (prevenir y Robar); en el modo prevenir se resuelve aunque la prevención quede sin efecto y no cuenta para el umbral. «Otro Jinete» excluye a la propia carta y se comprueba en el Paso E.
- **2:** #276/#291 Colapso Global: según E.COLAPSO (ECL-010), la prevención cubre búsquedas del oponente en cualquier zona; la vía gratuita solo si mira tu Mano o busca en un Castillo, con la zona conocida en el Paso D; mostrar la Mano no es mirarla; una búsqueda prevenida no baraja. Añadir la vía gratuita a `datos/costes_alternativos.json`. **4 (usuario):** Colapso previene **todas** las miradas de tu Mano y **todas** las búsquedas de ese marco (corrige CP-080).
- **3 (usuario):** prevenir «un Oro» omite un solo Oro; el resto del paso entra (si se previene parte de lo previo a un «Luego», se pierde lo posterior) — corrige CP-080. **Lamec (usuario):** contra «buscar un Oro y ponerlo en Oro Pagado», solo impide la entrada; la búsqueda y el barajado ocurren y el Oro queda donde estaba.
- **CP-079:** conforme; ampliar la ventana de «prevenir que salga del juego» a subir a la Mano (08:494); test de bloqueador protegido con daño completo al Castillo.
- **Director:** en el modo de ventana `siempre`, la ventana de daño de combate se abre siempre (no revela si alguien tiene respuesta).

## Adopciones de ECL-025 (prevenir, etapa 8C), 2026-10-23

Decisiones U1–U5 del usuario el 2026-10-23; el resto adoptado por el director. Dictamen: `criterios_provisionales/especialista_claude/ECL-025_prevenir_8c.md`.
- **U1 (usuario), #278/#295 y CP-087:** se adopta el DAR literal (08:99-101) y se mantiene ECL-023 U1: las disparadas de entrada de **otras** cartas ven la carta buscada con sus características de origen; su ETB propio **no** se dispara (entra como Oro sin habilidad). Se reescribe CP-087.
- **U2 (usuario):** el límite «una vez por turno» de la activada concedida en el Cementerio de Duelo Espacial es por jugador y por nombre (compartido entre copias).
- **U3 (usuario), #280 modo 2 (CP-083):** «afectarte» se amplía: además de Botar, Descartar, Robar obligados y mirar tu Mano, mirar o buscar en tu Castillo, otras acciones que te obligan sobre tu Mano, y restricciones o costes adicionales que el efecto te impone.
- **U4 (usuario), #192:** el destino (mano o Destierro, del dueño) se sigue eligiendo en el Paso A.
- **U5 (usuario), #023/#059:** sin ampliación: la vía gratuita solo con objetos ciertos en el Paso D (objetivos del Paso A o pasos globales).
- **U6 (usuario), coste de una carta no Oro convertida en Oro:** mientras sea Oro no tiene coste (CP-044).
- **Director (sin cambio):** modo único aplicable elegido sin preguntar (sin información oculta); #041 «tu Castillo» = el del dueño, se baraja tras aborto reglamentario y con prevención sin efecto, anulado va al Cementerio; #136 «declaraste un atacante» y no jugable sin cartas convertidas; #192 escudo hasta usarse (07:78-80) contando Botar por efecto, daño al Destierro y daño de combate (no costes).
- **Director (cambios del motor, sin decisión nueva):** #136 jugado en el turno rival debe leer el último turno propio del jugador (defecto de `ataco_turno_anterior`); #228 aplica ECL-005 Q13.2: las partes del anulador ligadas a la anulación fallan, y la cancelación solo cubre Aliados o Tótems en juego; `poner_en_castillo` de una carta en juego es salir del juego (prevenible por CP-079); Subir elegido en el Paso E y mirar/buscar tras un «Luego» no se previenen (08:347-348), salvo el escudo diferido de #192.

## Adopciones de ECL-026 (cierre de F3), 2026-10-24

Decisiones del usuario el 2026-10-24 (puntos 1–9 del dictamen, todos según la recomendación); el resto adoptado por el director. Dictamen: `criterios_provisionales/especialista_claude/ECL-026_cierre_f3.md`.
- **P1 (#151/#152, usuario 1–2):** una habilidad «requiere tipo» solo si nombra a la propia carta por su tipo («este Aliado», «esta Arma») o por un papel exclusivo de ese tipo («el portador», «cuando ataque»); convertida en otro tipo no puede usarse (08:141-142, umbral 07:45-48). Las demás, incluidas las continuas que no nombran el tipo, se conservan. Marca `requiere_tipo` comprobada en consulta, Paso A y Paso E.
- **P2 («no puede salir del juego» concedido, usuario 3):** restricción absoluta frente a toda salida (Barajar, Desterrar, Destruir, Subir, poner en Castillo o Mano, combate); no es candidata a costes ni puede pagar un coste que la saque; los globales la omiten; desaparece si pierde la habilidad (no el marcador `no_puede_salir_hasta_turno`). Un bloqueador así no evita que la diferencia de Fuerza llegue al Castillo (como Indestructible).
- **P3 (#001/#015/#028 Miguel, usuario 4–6):** **cambio estructural autorizado**: jugar un Talismán (no de respuesta) desde la Mano por efecto, con su propio Paso A dentro del Paso E de Miguel y su propio Paso D; `reduccion_coste` en `jugar` (B1, nunca sube ni baja de 0; el coste reducido es el que cuenta para anular). Reducido a 0 no es «sin pagar su coste» (no aplica #208). #229 queda fuera del alcance de Miguel.
- **P4 (director):** Exhumar en el Paso D ya estaba adoptado (ECL-014 Q4): hueco de implementación sin urgencia (ninguna carta lo necesita hoy).
- **P5 (director):** #245 «que controles» = cualquier zona en juego; un Arma ajena se baraja en el Castillo de su dueño. Sin cambio.
- **P6 (usuario 7–8):** el Arma enviada al Cementerio por conversión sale del juego y dispara «cuando salga del juego» (#141, #172); no cuenta como «Destruida» (#231); #235 solo si va al Cementerio de quien la controlaba.
- **P7 (usuario 9):** **revisa ECL-025** (#228): la prevención de cancelar cubre toda habilidad cuya fuente fuera Aliado o Tótem al usarla (tipo fijado en el Paso A de la habilidad cancelada), desde cualquier zona y aunque la fuente haya salido del juego. Se revisa CP-084.
