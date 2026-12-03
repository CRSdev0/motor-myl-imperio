# ECL-020 — Paso b de la Fase Final: quién actúa, ventanas, activadas y tipos jugables
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-12. Interpretación de IA; no ruling oficial.
Consulta origen: dudas 1–5 de `Documentacion/jugabilidad/F3_paso_b_fase_final.md`.

## Pregunta
1. ¿Puede actuar el rival en el paso b (5.D.b)? ¿Con qué orden?
2. ¿«Al comienzo de la Fase Final» y «En la Fase Final» son la misma ventana? Barrido del catálogo.
3. ¿Se pueden activar habilidades en el paso b?
4. ¿Aliados, Tótems, Armas o Exhumar en el paso b si un texto lo permite?

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/05_fases.md:20-26` (Agrupación), `:28-39` (Vigilia), `:77-82` (Bloqueo), `:90-91` (Guerra), `:111-128` (Fase Final).
- `docs/dar/secciones/06_jugar_cartas.md:23-26` (Pasos C y D); `07_habilidades.md:17-18` (Regla de Oro), `:20-23` y `:37-44` (activadas vs. disparadas), `:66-71` (7.4).
- `docs/dar/secciones/08_glosario.md:233-255` (Exhumar).
- Cartas (`myl_vigilantes.sqlite`): #197 Marcha sobre Versalles («Puedes jugarlo al comienzo de la Fase Final oponente.»), #103, #106, #138, #260 (Talismanes «al comienzo de cualquier Fase»), #125 Turiel (Aliado), #174 Mar de Azufre (Tótem), #077 Moloch y el resto del barrido de la Q2.
- Criterios: F1_adopciones (ECL-004 Q2 y Q4), F3_adopciones (ECL-013 U2, ECL-014 Q2 = CP-055), `Especialista/COMPENDIO_REGLAS_IMPERIO_VIGILANTES.md:286-288`.

## DAR literal (citas breves)
- 05:114-115, paso a: «Se disparan y resuelven todas las habilidades que digan "Al comienzo de la Fase Final" o "En la Fase Final"».
- 05:116-117, paso b: «Se pueden jugar cartas que puedan jugarse "Al comienzo de la Fase Final" o "En la Fase Final"». Es impersonal; compárese con 05:38-39, «El jugador activo puede…».
- 05:90-91 (Guerra): «El jugador inactivo tiene la primera prioridad y esta se alterna…». 05:77-79 (Bloqueo): empieza el defensor y se alterna. **El DAR no fija prioridad para 5.D.b.**
- 05:31-33: Armas, Tótems, Talismanes y Aliados «por regla básica sólo pueden jugarse en esta fase (excepto por efectos de cartas o habilidades)».
- 07:17-18: la habilidad tiene prioridad sobre la regla (Regla de Oro). 07:37-40: una activada es la que se usa «en el momento en el que tú quieras dentro de la Vigilia o Guerra de Talismanes».
- 08:243-244 (Exhumar): «se deben respetar todos los tiempos normales para jugar una carta de ese tipo».

## Criterios del proyecto relacionados
- **CP-055 / ECL-014 Q2 (usuario):** las activadas sin indicación nunca se usan en la Fase Final. Se respeta.
- **ECL-013 U2 (usuario):** las expiraciones ocurren en el paso c. Se respeta.
- **ECL-004 Q2:** modelo de prioridad alternada con dos pases consecutivos. Se reutiliza por analogía, pero cambia quién empieza: ver Q1.
- **ECL-004 Q4:** el jugador sin turno solo actúa en la Vigilia rival mediante el Paso D o disparadas. No se aplica a la Fase Final, así que no hay conflicto.
- **Compendio de Especialista (no adoptado como CP):** las cartas «cualquier Fase» se pueden jugar en el turno de cualquier jugador «si son Talismanes». Es compatible con esta respuesta.

## Interpretación y razonamiento
- **Q1.** El paso b es impersonal y #197 exige expresamente jugar en la Fase Final del oponente. Si el rival no pudiera actuar en b, la carta no tendría ninguna ventana. Por tanto el rival actúa en b, pero solo con cartas cuyo texto lo habilite. Sobre el orden, el DAR calla: hay tres precedentes, que no coinciden:
  - los Pasos C y 7.4 empiezan por el jugador activo;
  - la Guerra empieza por el inactivo;
  - el Bloqueo empieza por el defensor.
  Elijo el activo primero: la fase es suya, y así se sigue el patrón de 7.4 para «momentos de la fase». La alternancia con cierre por dos pases consecutivos (como ECL-004 Q2) impide que un jugador cierre la ventana antes de que el otro pueda responder. Con #197 esto importa: el activo puede jugar algo y el rival responde después.
- **Q2.** El DAR asigna las dos fórmulas a la misma ventana, distinguiendo solo el tipo de cosa:
  - una **habilidad** con esa fórmula es una disparada del paso a;
  - un **permiso de jugar una carta** con esa fórmula es una jugada del paso b.
  «Al comienzo» no es un paso previo al a. El patrón es idéntico en la Agrupación (05:23-26) y en el resto de las fases. Por tanto, «al comienzo de la Fase Final» en #197 equivale a todo el paso b, no solo a la primera acción.
- **Q3.** 5.D.b solo habla de jugar cartas. Además, toda habilidad que diga «En/Al comienzo de la Fase Final» es por 5.D.a una disparada del paso a, de modo que **no existe** una activada de Fase Final con base en el DAR. La Regla de Oro solo la abriría si un texto lo dijera expresamente, y ninguna carta del catálogo lo dice. #077 Moloch («En tu Vigilia o Fase Final, puedes…») es mixta: en la Vigilia funciona como activada («En tu Vigilia», CP-055) y en la Fase Final como disparada opcional del paso a.
- **Q4.** Sí, cuando el texto de la carta da la ventana: 05:31-33 admite «efectos de cartas» como excepción, 5.D.b dice «cartas» sin restringir el tipo y la Regla de Oro lo respalda. Hay casos reales: #125 Turiel (Aliado) y #174 Mar de Azufre (Tótem); no hay ningún Arma. Exhumar no abre por sí solo el paso b: obliga a respetar los «tiempos normales» del tipo (08:243-244). Si la carta tiene su propio permiso de momento, ese permiso forma parte de sus tiempos, y entonces sí se puede exhumar en b. Hoy ninguna carta combina Exhumar con un timing de Fase Final.

## Respuesta
1. **Sí actúa el rival**, pero solo con cartas que lo permitan expresamente (#197; las «cualquier Fase» que sean Talismanes). Orden: **empieza el jugador activo**, la prioridad se alterna (una acción o un pase por turno) y el paso se cierra con dos pases consecutivos; jugar algo pone el contador a 0. Si ninguno de los dos tiene ofertas, el paso se salta como hasta ahora.
2. **Es la misma ventana.** En las habilidades, las dos fórmulas van al paso a; en los permisos de jugar, al paso b. Barrido del catálogo:
   - **Paso a, «(Al comienzo de) tu Fase Final»:** #005/#078, #022/#044, #077 (parte de Fase Final), #124, #125 (cláusula 3), #142, #155, #161, #172, #175, #180, #191 (desde el Cementerio), #204, #206, #221, #222, #243, #283, #296. Habilidad otorgada a otra carta: #075 (Azi), #151.
   - **Paso a, sin posesivo («En la / cada Fase Final»):** #010/#055 y #011/#049 (efecto diferido del propio turno), #129, #160, #248 («cada»: los dos turnos), #264 (lectura literal: cualquier Fase Final).
   - **Paso a en el turno rival:** #254/#292 («próxima Fase Final oponente»; la disparada es del jugador no activo), #063 («En su Fase Final»: el referente de «su» es ambiguo).
   - **Paso b, permiso de jugar:** #197 (Fase Final oponente); #103, #106, #138 y #260 (Talismanes «cualquier Fase»); #125 Turiel (Aliado) y #174 Mar de Azufre (Tótem).
   - **No son ventanas sino expiraciones en el paso c:** #183 y #212 («hasta la Fase Final»).
3. **No se activan habilidades en b por defecto** (CP-055), ni tampoco por momento explícito, porque los textos de Fase Final son disparadas del paso a. El momento `fase_final_propia` de `MOMENTOS_ACTIVACION` no tiene base en el DAR ni ninguna carta lo usa.
4. **Sí, si el texto de la carta da la ventana:** se pueden jugar Aliados (#125), Tótems (#174) y Armas (si existiera alguna con permiso) como si fueran Talismanes. Exhumar en b solo vale cuando la propia carta exhumada tiene permiso de Fase Final; Exhumar por sí solo no lo da.

## Confianza
- **Q2: alta**, por el texto literal paralelo de 05:114-117.
- **Q1, que el rival actúa: media-alta**, porque #197 lo exige.
- **Q1, el orden: baja**, porque el DAR calla y los precedentes chocan.
- **Q3: alta.**
- **Q4: media.** Los Aliados y Tótems tienen base en la Regla de Oro y en 05:31-33; Exhumar se apoya en una inferencia sobre «tiempos normales».

## Alternativas descartadas y riesgo si fueran las correctas
- **Solo actúa el activo** (lo implementado hoy): #197 quedaría injugable. Descartada.
- **Empieza el inactivo**, como en la Guerra: es igualmente plausible. Si fuera la correcta, solo cambia quién elige primero; el riesgo es bajo, porque basta un parámetro.
- **«Al comienzo» = primera acción del paso b:** limitaría #197 a jugarse antes que cualquier acción del activo. Si fuera la correcta, habría que añadir una subventana; el riesgo es bajo.
- **Activadas con `fase_final_propia`:** sería una regla inventada. Si una carta futura la necesitara, debería indicarlo su texto.

## Contrato técnico sugerido para el motor (no normativo)
- **¿Debe cambiar el motor? Sí:**
  - (a) `_ofertas_fase_final(j)` debe evaluarse para los dos jugadores;
  - (b) `FASE_FINAL_LIBRE` debe usar una prioridad alternada propia: `st.prioridad` empieza en `turno_de`, cada acción o pase la pasa al rival, dos pases consecutivos cierran el paso y `CERRAR_FASE_FINAL` actúa como «pasar»;
  - (c) se añade el momento `fase_final_oponente` (y luego «cualquier Fase» con su mapeo a todos los pasos «jugar cartas» de 05:25, :37, :45, :56, :70, :87, :97, :116);
  - (d) se retira `fase_final_propia` de `MOMENTOS_ACTIVACION`, o se deja sin uso y documentado como no reglamentario (lo decide el director);
  - (e) cuando se conecten #125 y #174, la jugada del paso b se generaliza a todos los tipos, según su `momentos`;
  - (f) Exhumar se ofrece en b solo si la carta exhumada tiene un momento que incluya b.
- El salto rápido sin decisión se mantiene si las ofertas de los dos jugadores están vacías (las huellas no cambian).
- El paso b se abre después de resolver todo el paso a, incluidas las disparadas del no activo (#254).
- Como la elección del orden de prioridad es interpretativa, conviene canonizarla como CP al aplicarse.

## Casos de prueba sugeridos (entrada → resultado esperado)
1. Turno de A; B tiene #197 en mano y Oro suficiente; A no tiene ofertas. → Se abre el paso b; A solo puede pasar; B juega #197; dos pases consecutivos lo cierran; el paso c ocurre después.
2. Las mismas condiciones, pero en el turno de B. → #197 no se ofrece a B (es su propia Fase Final).
3. A juega un Talismán «cualquier Fase» y B pasa. → A recupera la prioridad; el paso b solo se cierra tras dos pases consecutivos.
4. Ninguno de los dos tiene ofertas. → No hay decisión, como hoy.
5. Una disparada «En tu Fase Final, puedes…» (#124). → Se ofrece en el paso a, nunca como acción del paso b.
6. Activada sin indicación en el paso b. → No se ofrece.
7. #125 Turiel en mano en el paso b (cuando se conecte). → Se puede jugar; un Aliado sin permiso se rechaza.
8. Un Aliado con Exhumar y sin momento de Fase Final en el Cementerio durante el paso b. → No se ofrece.
9. Efecto «hasta la Fase Final» activo durante el paso b. → Sigue vigente y expira en el paso c (U2).
10. Consulta de ofertas del rival en el paso b. → Pura (no cambia estado, log ni RNG).

## Preguntas que solo el usuario puede decidir
- **U-a:** orden de prioridad en el paso b: empieza el activo (recomendado) o el inactivo, como en la Guerra.
- **U-b:** ¿pueden el Aliado #125 y el Tótem #174 («cualquier Fase», sin posesivo) jugarse en fases del turno rival? El compendio de Especialista lo limita a Talismanes; el texto literal no distingue. Recomendación conservadora: solo en el turno propio.
- **U-c:** ¿el «En la Fase Final» sin posesivo (#264) y el «cada» de #248 se disparan también en el turno rival? La lectura literal dice que sí. Está fuera de la consulta, pero afecta al paso a.
- **Conflicto a vigilar (no con un criterio adoptado):** la implementación actual (solo el jugador del turno y `fase_final_propia` en las activadas) no es un criterio adoptado. Se corrige sin elevarlo, salvo la parte de U-a.
