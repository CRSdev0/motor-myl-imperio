# ECL-022 — Convertir: filtro «sin habilidad», protección, combate, ataque tras convertir y límites de copias
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-12. Interpretación de IA; no ruling oficial.
Consulta origen: F3 etapa 6, DUDAS 1, 2, 4, 5 y 6 (`Documentacion/jugabilidad/F3_etapa_6.md`).

## Pregunta
1. ¿«Sin habilidad» como filtro incluye una carta que perdió su habilidad, o solo la impresa sin texto?
2. «No puede perder su habilidad» frente a una conversión «sin habilidad»: ¿cambia de tipo y conserva la habilidad?
3. Atacante o bloqueador convertido en otro tipo durante la Batalla: ¿sale del combate?
4. Carta convertida en Aliado: ¿puede atacar ese turno? ¿Afecta a «cuando entre en juego»?
5. ¿Se comprueban límites de copias o unicidad al convertir?

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/08_glosario.md:85-105` (Copia), `:135-144` (Convertir), `:258-273` (Fuerza y daño), `:274-279` (Furia), `:312-318` (Imbloqueable), `:590-598` (ejemplo Bifrost).
- `07_habilidades.md:3-17` (7.1: efectos «en medida de lo posible»; perder la habilidad = caja completa), `:22-25` (Única es habilidad de construcción).
- `02_zonas.md:13-16` (Reserva; «Oro sin habilidad u Oro Inicial»), `:27-32` (Línea de Ataque), `:33-36` (Apoyo).
- `03_tipos_de_carta.md:3-8` (Aliados), `:20-23` (Tótems); `05_fases.md:48-53` (C1), `:64-71` (C2).
- Cartas: #063 Trompeta del Apocalipsis, #103 Ascenso de Enoc, #275 Aniquilar Titanes, #122 Valac, #046 Libro de Revelaciones, #064 El Abismo, #089 Abraham, #224 Abu Simbel, #262 Terminal P-12, #152 Azi del Abismo, #143 Puerta del Firmamento, #097 Pacto Sangriento, #114 Los Siete Sellos, #238 Brujas de Belial, #183 Herácles, #207, #208, #200, #121, #115.
- Motor (solo lectura, para «¿debe cambiar?»): `myl/engine/state.py:464-476` (`convertir`), `:996-1002` (`turno_entrada_juego` solo al entrar en Líneas), `myl/engine/zones.py:281-287`, `game.py:4799`.

## DAR literal (citas breves)
- Convertir «transforma el tipo de una carta u otra característica… permitiéndole comportarse como el nuevo tipo» (`08_glosario.md:136-138`); «no pierde su habilidad» (`:141`).
- Copia en juego = «cada carta con el mismo nombre» (`08_glosario.md:92-95`).
- Efectos «podrían cumplirse parcialmente… (en medida de lo posible)» (`07_habilidades.md:9-11`).
- Atacante: «debe haber permanecido en juego desde la última Fase de Agrupación de su actual controlador» (`05_fases.md:50-52`); «no pueden atacar el turno que entran en juego» (`03_tipos_de_carta.md:6-7`).
- Línea de Ataque: zona de «los Aliados declarados atacantes» (`02_zonas.md:28-29`). «Un Aliado bloquea a un Aliado» (`05_fases.md:66`); si el bloqueador «sale del juego», el daño «pasará completo» (`:68-71`).
- El DAR no define «sin habilidad» como filtro ni trata la conversión en plena Batalla.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- ECL-008 D4 / CP-071 (no entra ni sale; reubica por tipo; restricciones de estado sí): se respeta y se concreta.
- ECL-008 D5 / CP-072 / CP-025: no afectados.
- CP-048 y ECL-013 Q4 (negativo prevalece; sin efecto latente; silencios continuos se reevalúan): se aplican en Q1 y Q2.
- ECL-013 Q2 (anti-bucle: solo entradas desde fuera del juego): coherente con Q4.
- ECL-014 Q2 (activadas en Guerra de Talismanes): hace realista el caso Q3 (#152 Azi atacante se convierte en Oro).
- Ningún conflicto con criterios adoptados.

## Interpretación y razonamiento
**Q1.** El propio catálogo usa «sin habilidad» como estado alcanzable: #063 pone cartas «como un Aliado sin habilidad» y luego cuenta «Aliados sin habilidad controle tu oponente»; #275 y #103 «Baraja una carta sin habilidad que no sea Oro» conviven con conversores «sin habilidad» (#277, #284). El Glosario (Bifrost, `:596`) dice que una carta «se convierte en un Oro sin habilidad». La lectura «solo impresas» dejaría a #063 contando casi nada. Por tanto «sin habilidad» = caja de texto sin habilidad **en el estado actual**: impresa sin texto, convertida sin habilidad, o que perdió su habilidad por cualquier vía (instancia, continua o por nombre, como #212 o #181 modo 2). Una carta protegida que conserva su habilidad no cuenta. Fuera del juego vale el texto impreso. La construcción («Oros sin habilidad», `08_glosario.md:88`) es otro contexto.
**Q2.** «Convierte en X sin habilidad» tiene dos componentes: cambio de tipo (Convertir) y pérdida de habilidad (`:141` separa ambas). La protección solo impide el segundo; 7.1 permite cumplir el efecto parcialmente. La carta cambia de tipo y conserva la caja (CP-048, sin efecto latente). La protección condicional se evalúa sobre el estado **resultante** de la conversión, porque las continuas aplican siempre: Shango convierte un Aliado en Tótem sin habilidad con #064 en juego («Tus Tótem no pueden perder su habilidad»), y queda como Tótem con habilidad. #046 en Reserva convertido a otro tipo fuera de la Reserva deja de estar protegido (Oro→Aliado lo saca de la Reserva) (confianza baja). La parte «los demás Oros no pueden ser convertidos» de #046 es una prohibición de convertir (no se convierte nada) y es distinta.
**Q3.** La Línea de Ataque y el bloqueo son exclusivos de Aliados (`02_zonas.md:28-29`, `05_fases.md:66`). Por CP-071, quien deja de ser Aliado va a la zona de su nuevo tipo, así que deja de ser atacante o bloqueador. No se destruye ni sale del juego. Para el atacante bloqueado por un Aliado convertido se aplica por analogía `05_fases.md:68-71`: no hay Aliado que bloquee y el daño pasa completo. Se descarta la analogía de Imbloqueable (`:315-318`), que trata otro caso: el bloqueador sigue existiendo como Aliado. Un atacante convertido no hace daño y su bloqueador queda libre en Defensa sin combatir. Si una conversión «del mismo tipo» deja la carta como Aliado, no sale del combate. Si una carta se convierte en Aliado durante la Batalla, entra en Defensa sin ser atacante ni bloqueador, porque las declaraciones ya pasaron. Al expirar una conversión no se recupera el estado de combate.
**Q4.** El DAR mide la permanencia **en juego**, en cualquier zona, desde la última Agrupación del controlador actual (`05_fases.md:50-52`). No mide la permanencia como Aliado. Convertir no es entrar (CP-071). Por eso:
- un Oro que estaba en la Reserva desde antes de esa Agrupación y se convierte en Aliado **puede atacar** ese turno;
- un Oro puesto en juego este turno y convertido **no puede**, salvo que tenga Furia (#143 la concede);
- si cambió de controlador después de la última Agrupación del nuevo controlador, tampoco puede (`:51-52`; Furia `08_glosario.md:276-279`).

No hay ETB propio ni de terceros («cuando entre en juego un Aliado»), no se consume #193 «el próximo Aliado que entre» y no cuenta como poner un Oro ni para el anti-bucle (ECL-013 Q2). «Poner en juego como un Aliado…» (#067, #147, #166, #063) sí es entrar en juego (CP-049); no forma parte de esta duda.
**Q5.** Unicidad, «Única» y el máximo de tres copias son reglas de construcción (`07_habilidades.md:22-25`, `08_glosario.md:86-91`). No se comprueban en juego. «Solo puedes controlar una copia» (#046, #183, #207, #208, #200, #121, #115) cuenta copias por **nombre** (`08_glosario.md:92-95`). Convertir cambia el tipo u otras características, pero no el nombre: no puede crear una copia nueva ni hacer superar el límite. La restricción de estado de D4 sigue vigente, pero ninguna conversión del catálogo la activa. Si un efecto futuro convirtiera una carta en **copia** de otra (cambio de nombre, `:96-98`), habría que comprobar el límite en ese momento. Las prohibiciones reales al convertir son las de verbo: #114, #238 y #046 «los demás Oros».

## Respuesta
1. **Incluye** las cartas que hoy no tienen habilidad por cualquier causa: impresa sin texto, conversión, silencio de instancia, continuo o por nombre. Una carta protegida que conserva la habilidad no cuenta. Fuera del juego se mira el texto impreso.
2. **Sí**: cambia de tipo (y se reubica) y conserva su habilidad (CP-048, sin efecto latente). La protección se evalúa sobre el tipo y la zona resultantes.
3. **Sí, sale del combate** si deja de ser Aliado: no es destruido ni sale del juego y no hace ni recibe daño de combate. Si era bloqueador, su atacante hace el daño completo. Si era atacante, su bloqueador no combate.
4. **Puede atacar si estuvo en juego** (en cualquier zona) desde la última Agrupación de su controlador actual, o si tiene Furia. No cuenta como recién entrado ni dispara efectos «cuando entra en juego», propios ni ajenos.
5. **No.** La unicidad es de construcción y el límite de controlar copias va por nombre, que la conversión no cambia. Solo se comprueban las prohibiciones de convertir (#114, #238, #046).

## Confianza: Q1 media-alta (apoyo en #063 y el ejemplo Bifrost) | Q2 media (CP-048 + 7.1; baja en la evaluación sobre el estado resultante) | Q3 baja (sin texto; analogía con `05_fases.md:68-71`) | Q4 alta en ETB, media-alta en ataque | Q5 alta

## Alternativas descartadas y riesgo si fueran las correctas
- Q1 solo impresas: #063 y #275 casi no harían nada. Riesgo: un filtro más estrecho, cambio localizado en `filtros.py`.
- Q2 la protección bloquea toda la conversión: el texto protege la habilidad, no el tipo. Riesgo: #046 nunca se convertiría.
- Q3 queda en combate como no-Aliado, o el atacante sigue «bloqueado» (analogía de Imbloqueable). Riesgo: un daño distinto en un caso raro; es la decisión que queda para el usuario.
- Q4 cuenta como recién entrado (no podría atacar): contradice CP-071 y la letra de `05_fases.md:50-52`.

## Contrato técnico sugerido para el motor (no normativo)
- **¿Debe cambiar? Sí, en tres puntos:**
  1. **Q1:** el filtro `sin_habilidad` debe usar el estado derivado completo (`continuas.silenciada`, que incluye el silencio continuo y por nombre y respeta la protección). Hoy solo mira la conversión y el silencio de instancia.
  2. **Q3:** en `GameState.convertir`, si la carta deja de ser Aliado durante la Batalla, se la retira de los atacantes y los bloqueos. Su atacante queda «sin bloqueador» como en la salida del juego (reutilizar la ruta de ECL-016 / `05_fases.md:68-71`, sin disparar salida). Evento de auditoría y CP nuevo.
  3. **Q4:** `turno_entrada_juego` solo se fija al entrar en Líneas (`state.py:996-1002`). Un Oro puesto este turno en la Reserva queda con 0 y podría atacar al convertirse. Debe fijarse en **toda entrada desde fuera del juego**, también en la Reserva y el Oro Pagado. `convertir` debe seguir conservándolo. Verificar además que un cambio de controlador impide atacar sin Furia.
- **Sin cambios:** Q2 (el orden actual, conversión antes de silenciar, ya evalúa la protección sobre el tipo resultante; falta probarlo) y Q5.

## Casos de prueba sugeridos (entrada → resultado esperado)
1. #063 en un Aliado rival impreso con habilidad, más un Aliado puesto «como Aliado sin habilidad» → Fase Final: Botas 2 (cuentan ambos).
2. Aliado silenciado por #212 (continuo por nombre) → elegible para #275 «carta sin habilidad que no sea Oro»; al terminar el silencio, deja de serlo.
3. Aliado protegido por #224 y silenciado en vano → no es «sin habilidad».
4. #232 modo 1 sobre #046 en Reserva → sigue siendo Oro con habilidad; evento `perder_habilidad_omitida`; al salir de la Reserva más tarde no queda silenciado.
5. Shango convierte un Aliado en Tótem sin habilidad con #064 en juego → Tótem en Apoyo con su habilidad.
6. Azi #152 atacante bloqueado por B (Fuerza 3); en la Guerra, Azi se convierte en Oro → Azi en la Reserva y fuera del combate, B no se destruye y no hay daño.
7. Bloqueador B convertido en Tótem (Shango no puede en Guerra; usar un fixture) → el atacante hace el daño completo; B en Apoyo, no destruido.
8. Oro en la Reserva desde el turno anterior, convertido en Aliado en la Vigilia → puede ser declarado atacante.
9. Oro puesto en juego este turno, convertido en Aliado → no puede atacar; con Furia (#143), sí.
10. Convertir en Aliado → no se disparan ETB propios ni de terceros; #193 pendiente no se consume.
11. Dos Herácles imposibles; convertir #183 en Tótem → no se comprueba nada, se controla igual una copia. #114 objetivo de convertir → no es objetivo legal (umbral del 0 %).

## Preguntas que solo el usuario puede decidir (si las hay)
- **U1 (Q3):** el atacante cuyo bloqueador deja de ser Aliado, ¿hace el daño completo (analogía con la salida del juego, recomendado) o sigue «bloqueado» sin daño (analogía con Imbloqueable)?
- **U2 (Q4, motor):** corregir `turno_entrada_juego` para las entradas en la Reserva y el Oro Pagado es un cambio transversal (afecta a todo Oro). Se recomienda aplicarlo ya.

Especialista Claude
