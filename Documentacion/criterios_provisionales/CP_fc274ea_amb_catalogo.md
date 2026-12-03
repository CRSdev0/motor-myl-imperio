# Clasificación de las AMB citadas por cartas completas (fc274ea)

Fecha: 2026-11-06. Alcance: cada AMB citada en el `pendiente` de una carta con
`completo_carta: true` (302 entradas de catálogo, 287 completas).

Clasificación con el Especialista (**criterio de IA, sin verificación
oficial**), en tres clases:

* **Conforme al DAR o a un criterio adoptado:** la resolución se apoya en el
  texto del DAR, del glosario o en un CP ya adoptado. Se canoniza.
* **Default legítimo:** el texto impreso no determina el caso y la resolución
  es la interpretación conservadora ya implementada. Se canoniza como
  criterio provisional (CP).
* **Contradictoria:** no se canoniza; la carta debe quedar en `false` y se
  pregunta al usuario. **No hay ninguna en esta revisión.**

La columna *Fundamento* reproduce la fuente registrada en
`AMBIGUEDADES_Y_DEFAULTS.md` para esa AMB (líneas del DAR, del glosario, del
dictamen del Especialista o el criterio de proyecto que la sostiene).

Se han registrado además las AMB-096 y AMB-163..166, que estaban citadas por
cartas completas pero no tenían fila propia en el registro; su criterio es el
ya implementado y probado.

| CP-104 | AMB-008 | Conforme al DAR o a un criterio adoptado | EIM-001 Q1(2) + D15 + `08_glosario.md:15-16`: sin calificador, cualquier Aliado en juego | #0101 |
| CP-105 | AMB-021 | Default legítimo | D.FILTRO: el texto habla del coste de la carta; el proyecto usa el coste efectivo en juego (CP-044) y el impreso fuera | #0053 |
| CP-106 | AMB-053 | Default legítimo | Aplicar las dos operaciones a la MISMA carta es imposible (una vez barajada ya no está en el Cementerio); el texto deja elegir la operación | #0168 |
| CP-107 | AMB-055 | Default legítimo | DAR 08_glosario: un efecto que no especifica zona alcanza solo las cartas EN JUEGO; el contraste con «de tu mano» refuerza que aquí no es la Mano | #0240 |
| CP-108 | AMB-056 | Default legítimo | Lectura literal: sin poseedor, alcanza a los Talismanes de cualquier jugador; el controlador puede NO elegir ese modo si le perjudica, porque la carta es «elige efectos» | #0098 |
| CP-109 | AMB-060 | Default legítimo | Glosario «Copia»: el límite se compara por NOMBRE; el motor ya tiene `limites: controlar_copias` para «no puedes controlar más de N copias» | #0220 |
| CP-110 | AMB-078 | Conforme al DAR o a un criterio adoptado | 08_glosario.md:10-28 y 00_cambios_recientes.md:20-25 + 06_jugar_cartas.md:9-22 + 07_habilidades.md:30-56 | #0037 |
| CP-111 | AMB-079 | Default legítimo | ?Es? se refiere a la carta reci?n buscada, no a cualquier Monte que ya tuvieras; ?puedes? es opcional. Mostrar desde el tope se resuelve con la convenci?n del motor (revela hasta el requisito, mueve lo encontrado y baraja el resto) | #0111 |
| CP-112 | AMB-087 | Default legítimo | «Hasta» = 0..N; el texto no dice «que controles» ni «oponente», salvo en el fondo del Castillo, que está oculto | #0091 |
| CP-113 | AMB-089 | Default legítimo | El texto contrapone Mano a Exhumar; «genera un Oro» sin duración usa el `fin_turno` del glosario; «o» es una elección modal | #0111 |
| CP-114 | AMB-090 | Conforme al DAR o a un criterio adoptado | El texto sustituye la habilidad POR la palabra clave: la carta queda sin su texto **y** con Indestructible. Se eligi? el estado temporal independiente porque `conceder_keyword` mor?a con el silencio | #0085 |
| CP-115 | AMB-094 | Default legítimo | La linea es una frase aparte con su propio coste (Oro + descartarse), asi que no puede ser parte de la resolucion normal; el ?Roba dos cartas? va detras, en la misma frase, y no tiene otro disparador | #0106 |
| CP-116 | AMB-096 | Default legítimo | Criterio implementado y probado en `test_...`; se registra en esta revision para poder clasificarlo (criterio de IA, sin verificacion oficial). | #0084 |
| CP-117 | AMB-099 | Default legítimo | El ?puedes? ya se ejerce al elegir el modo de la respuesta; abrir otra ventana obligaria a un segundo paso por una carta que el jugador ya decidio jugar. | #0166 |
| CP-118 | AMB-102 | Default legítimo | El texto muestra UNA carta (n=1) y decide su destino despu?s de verla; elegir antes de revelar obligar?a a adivinar. El motor no ten?a destino ?a juego? en `mostrar` | #0203 |
| CP-119 | AMB-103 | Default legítimo | No exist?a mecanismo: las restricciones son declarativas por definici?n de carta y la fuente se destierra como coste, as? que no puede sostener la restricci?n. El precedente es `recargo_afectar` (estado de partida temporal) | #0157 |
| CP-120 | AMB-104 | Default legítimo | `conceder_keyword`/`conceder_estado` no cubren verbos; una restricci?n impresa en una carta auxiliar no alcanza a otra copia. Pero `restricciones_sobre` ya incluye las declaraciones CONCEDIDAS por una conversi?n (`declaraciones_concedidas`) | #0238 |
| CP-121 | AMB-105 | Default legítimo | `cancelar` solo marcaba el marco; los l?mites por turno de disparadas usan un contador por copia y las activadas `habilidades_usadas`, as? que hac?a falta comprometer ambos | #0207 |
| CP-122 | AMB-106 | Default legítimo | El motor no tiene costes de revelaci?n de Mano; improvisar uno en el pago obligar?a a tocar el subsistema de costes para una sola carta | #0195 |
| CP-123 | AMB-108 | Default legítimo | El motor ya prev? `CardInst.nombre_efectivo` y `nombre_de`/el filtro `nombre` lo consultan, pero nada lo escrib?a; no exist?a un par?metro en `convertir` | #0083 |
| CP-124 | AMB-109 | Default legítimo | La elecci?n por carta exigir?a una elecci?n anidada dentro de `buscar` que el motor no tiene; el ?y/o? admite leerlo como dos modos excluyentes | #0178 |
| CP-125 | AMB-110 | Default legítimo | Rastrear las copias concretas exigir?a marcar cada movimiento al Cementerio y una consulta por copia; el efecto observable (no poder usar sus habilidades de Cementerio) es el mismo con una regla temporal, y la alternativa estricta afectar?… | #0070 |
| CP-126 | AMB-113 | Default legítimo | Preguntar en cada iteracion exige suspender el bucle y reanudarlo con estado de iteracion; el texto ya acota el resultado (se detiene en la primera carta que no sea Aliado y como mucho tres veces), y la opcion de no repetir solo empeora el… | #0074, #0107, #0165 |
| CP-127 | AMB-120 | Default legítimo | El texto no califica el portador ni la carta; el coste es un recurso y el Arma se juega normalmente sobre un Aliado propio. «Salga del juego» incluye Cementerio, Destierro y Castillo; volver a la Mano ya cumple «ponerla en tu mano», así qu… | #0141 |
| CP-128 | AMB-125 | Default legítimo | «Todos los Aliados que controlas» presupone controlar alguno (mismo criterio que `solo_controlas_aliados`); el DAR trata la Raza como característica de la carta (impresa y adquirida) y una carta de varias Razas pertenece a todas (Dictamen … | #0198 |
| CP-129 | AMB-127 | Default legítimo | EIM-001 Q1(b) dejó constancia de que el DAR **no define ni cuantifica daño a Aliados**: el bloqueador se Destruye por comparación de Fuerzas y solo la diferencia va al Castillo (`05_fases.md:103-110`; `08_glosario.md:214-217`). Pero el mot… | #0086 |
| CP-130 | AMB-129 | Default legítimo | El texto no dice «una vez por turno» ni limita el número de pagos; «utilizar las habilidades» es la activación (DAR 7.3 y Glosario) y el pago es una condición de CADA uso, no un estado que se compre una vez. La carta conserva su caja de te… | #0018, #0135, #0160 |
| CP-131 | AMB-130 | Default legítimo | El texto no define «válido»; la lectura conservadora reutiliza la ranura que el efecto respondido fijó en su Paso A (misma zona y filtro) y exige que el nuevo objetivo sea otra carta EN JUEGO del mismo controlador que el original. «Tu opon… | #0251 |
| CP-132 | AMB-132 | Default legítimo | DAR 5.B.3 («la primera acción de juego de la Vigilia: poner un Oro de la mano») y Glosario «Oro»/«Jugar»; el texto no imprime una activada ni una ventana propia | #0219, #0253 |
| CP-133 | AMB-133 | Default legítimo | Glosario «Convertir»; CP-071 (convertir no es entrar en juego); AMB-021 (coste impreso fuera del juego); el filtro `oro_o_coste_2_o_menos` ya se usa en #090 Juan de Patmos | #0253, #0284 |
| CP-134 | AMB-134 | Default legítimo | Glosario «Barajar»; DAR 7.1 (coste de la habilidad) y 7.5 (una vez por turno); `D.COSTEDECL` ya distingue Mano y «que controles» | #0253 |
| CP-135 | AMB-135 | Default legítimo | El texto separa dos hechos (generar y poner en juego) y no dice «una vez»; el Oro virtual no es una carta y por tanto no pasa por la entrada en juego, mientras que el físico sí. «Su turno anterior» es el último turno propio del rival, no e… | #0025, #0065, #0268 |
| CP-136 | AMB-136 | Default legítimo | El texto dice «los DEMÁS Oros», así que excluye a la fuente; lo enmarca en «tu Reserva», así que el alcance conservador es el controlador de la carta, no los Oros del rival. «No pueden ser convertidos» es absoluto: no distingue el origen d… | #0046 |
| CP-137 | AMB-137 | Default legítimo | El motor ya tiene ventanas de fase (`VENTANA_POR_TP` + `MOMENTOS_DE_VENTANA`) cuyo vocabulario incluye `cualquier_fase`; no hace falta una prioridad nueva ni un punto de temporización ad hoc. «Cualquier Fase» se lee como «cualquiera de las… | #0174 |
| CP-138 | AMB-138 | Default legítimo | El dictamen ya fijó que «ser afectado» es el término más ancho (destruir, desterrar, barajar, anular, cancelar, cambiar de zona, modificar habilidades). La protección solo rige mientras la carta está EN JUEGO y solo frente al rival; un Oro… | #0174 |
| CP-139 | AMB-141 | Default legítimo | El texto impone el recargo a las ACCIONES Convertir y Barajar sobre Aliados HÃ©roe, no a un objetivo concreto de una carta; es el mismo modelo que #286 Angelus (Â«Anular o Desterrar tus Armas y TÃ³tem cuesta un Oro adicionalÂ»), ya adoptad… | #0087 |
| CP-140 | AMB-143 | Default legítimo | El texto no dice «un Aliado que controles»: dice «este Aliado» (la propia fuente) o «uno oponente». La reducción es del coste B1 (impreso + aumentos − reducciones, mínimo 1) y la jugada sigue pagando su coste. El motor ya elige el portador… | #0007, #0048 |
| CP-141 | AMB-144 | Default legítimo | «Pierde su Fuerza» no imprime un modificador temporal ni una duración: es una pérdida continua mientras el Arma esté anexada. «En su Fase Final» remite a la Fase Final del oponente del controlador del Arma (`turno: oponente`). «Un Cementer… | #0063 |
| CP-142 | AMB-145 | Default legítimo | «Más Oros que tú» es una comparación de cantidades, no de tipos ni de nombres; los Oros virtuales no son cartas y no deben contar. «Convertirlo» tiene como antecedente el propio Libro (la carta que activa), no un Oro cualquiera. «Un Oro op… | #0115 |
| CP-143 | AMB-146 | Default legítimo | El ETB usa `a: ambos` porque `desterrar` no tiene el modo de misma-zona de `barajar`; con `hasta 1` la elección es UNA carta y una carta no puede pertenecer a dos Cementerios, así que el resultado observable es idéntico a «un Cementerio». … | #0118 |
| CP-144 | AMB-147 | Default legítimo | El texto no define el coste comparado; CP-081 exige que la elección del Talismán se haga en el Paso A con `modos_declaracion`; AMB-021 fija que fuera del juego se usa el coste impreso. No hay dictamen específico. | #0096 |
| CP-145 | AMB-149 | Conforme al DAR o a un criterio adoptado | DAR 7.3/7.5; `Especialista/DICTAMEN_02_continuas_activadas.md` D11.1-D11.3; el motor separa `prohibe: activar` de `prohibe: disparar`. | #0127 |
| CP-146 | AMB-150 | Default legítimo | El texto no califica «un Aliado» (sin «que controles»), por lo que alcanza a los de cualquier jugador (mismo criterio que AMB-008); D.TRIGMOV y `desde_zonas` permiten observadores fuera del juego; el Glosario «Subir» mueve a la mano de su … | #0158 |
| CP-147 | AMB-155 | Default legítimo | AMB-129 ya fijó que «utilizar las habilidades» es la ACTIVACIÓN (DAR 7.3 y Glosario), no un silencio; el pending de la carta hablaba de D.KWTEMP sobre otra carta; CP-053/ECL-008 D11 fija la ventana de `hasta_proximo_turno_propio`; el Glosa… | #0108 |
| CP-148 | AMB-156 | Default legítimo | El texto encadena con «o» dos estados («controlas»/«jugaste») y dos sujetos («Armas»/«a Lucifer»), así que es una disyunción de cuatro ramas; «Lucifer» no es un arquetipo de `arquetipos.ARQUETIPOS` y el nombre impreso de #008 es exactament… | #0108, #0109 |
| CP-149 | AMB-158 | Default legítimo | DAR 5.B.1 fija «Al comienzo de la Vigilia» como ventana del jugador del turno; D.ACTFUERA/`desde_zonas` admite la fuente fuera del juego; «otra carta» excluye la propia copia, que comparte zona con el coste; el texto dice «puedes», así que… | #0109, #0191, #0210 |
| CP-150 | AMB-160 | Default legítimo | D.AUTOCOSTE (la propia fuente como recurso de su habilidad, como #239 «puedes pagarlo»); DAR 7.5 (sin duración expresa = por el turno); el texto no dice «tuyo» ni «que controles» (mismo criterio que AMB-008). | #0053 |
| CP-151 | AMB-163 | Default legítimo | Se declara en ETB y bloqueo con el mismo programa; criterio de IA sin verificacion oficial. | #0053 |
| CP-152 | AMB-164 | Default legítimo | Exhumar es keyword impresa; ?una Lilith por turno? es limite por NOMBRE; el observador de busqueda se limita por instancia. Criterio de IA sin verificacion oficial. | #0091 |
| CP-153 | AMB-165 | Default legítimo | La comprobacion usa el registro del paso de busqueda; criterio de IA sin verificacion oficial. | #0111 |
| CP-154 | AMB-166 | Default legítimo | Es una regla global temporal de la Batalla; criterio de IA sin verificacion oficial. | #0160 |
| CP-155 | AMB-167 | Default legítimo | (a) ECL-005 Q13 y el precedente de #112 Diadema: «no puede ser Anulado» se fija en el Paso A de la jugada; DAR 7.2/7.3 (continuas solo en juego); (b) D.CANT y `_calcular_distintos` ya cuentan valores distintos; (c) D.DANO 1B-2: «hace daño … | #0162 |
| CP-156 | AMB-169 | Default legítimo | D.TRIGMOV/`desde_zonas` ya permiten observadores fuera del juego (#158 Cush, #265 Incensario); CP-067 (jugar desde el Cementerio por instrucción no es Exhumar); DAR 7.1 (el «puedes» hace opcional la instrucción); el hecho de entrada del mo… | #0177 |
| CP-157 | AMB-170 | Default legítimo | D.MOSTRAR («muestra» = revelación pública) y D.BUSCAR (`destino: jugar` + `reduccion_coste` B1 ya existen, #071/#105); DAR 7.1 (el «puedes» hace opcional la jugada); CP-039 (las cartas `jugandose` se omiten); ECL-026 P3 (la reducción es B1… | #0182 |
| CP-158 | AMB-171 | Default legítimo | E.JUGAR2 (F4_inventario_catalogo §DUDAS) dej&oacute; abierta la lectura; el texto empareja las dos ramas por el coste de la carta permitida (1 frente a 2) y el&nbsp;&laquo;sin pagar su coste&raquo; de la primera rama se hereda en la elipsi… | #0019, #0038 |
| CP-159 | AMB-172 | Default legítimo | El calificador &laquo;oponente&raquo; solo aparece en la segunda carta; el Glosario lee sin calificador como cualquier jugador (AMB-008); convertir con : mismo_tipo conserva el tipo (CP-025/CP-071); CP-098 (palabra clave concedida sin dur… | #0042 |
| CP-160 | AMB-173 | Default legítimo | El texto usa DOS medidas distintas en la misma frase (coste o Fuerza / coste), se&ntilde;al de que la primera no es siempre el coste; D.FUERZA y CP-090 (fuera del juego vale la Fuerza impresa); E.COSTE0 (un Oro no tiene coste); Glosario si… | #0101 |
| CP-161 | AMB-174 | Default legítimo | El sujeto es el controlador («No puedes»); AMB-129 fija que «utilizar una habilidad» es ACTIVAR (las disparadas no se usan); DAR 7.5 y el cierre de la Fase Final (paso c, `expirar_efectos_fin_turno`) fijan «el resto del turno»; el preceden… | #0135 |
| CP-162 | AMB-176 | Default legítimo | D.MOMENTOS/ECL-020 (`cualquier_fase`), AMB-137 (ventanas de fase), AMB-021 (coste impreso), AMB-146 («un Cementerio» con una sola carta; aquí son hasta tres), CP-081/ECL-009 Q15 (elección de modo en el Paso A). No hay verbo previo para mov… | #0138 |
| CP-163 | AMB-181 | Default legítimo | El texto separa la Fuerza (continua general a «tus Aliados») de la protección («mientras atacan»). El Glosario y `02_zonas.md:12` consideran fuera del juego la Mano, el Castillo, el Cementerio y el Destierro; la Reserva de Oro es una zona … | #0026, #0066 |
| CP-164 | AMB-182 | Default legítimo | «Mira la mano de tu oponente» es información privada del controlador (no un Mostrar público). «Puedes poner un Oro desde tu mano o Cementerio» es opcional y unitario, y las dos zonas son alternativas de un mismo selector. «Tu Oro Pagado» n… | #0029 |
| CP-165 | AMB-183 | Default legítimo | «Los jugadores» es global y la condición es la zona de la FUENTE del Libro, no la del jugador afectado. «Utilizar» es ACTIVAR (DAR 7.3 y Glosario, mismo criterio que AMB-155), no las disparadas. «Jugar cartas que estén en su Cementerio o D… | #0045 |
| CP-166 | AMB-184 | Default legítimo | «Tu oponente convierte» asigna la decisión al oponente, no al controlador del Talismán. «Hasta tener la misma cantidad» fija la cantidad en el EXCESO de Aliados del rival respecto de los propios (si no hay exceso, cero). «Tres o menos cart… | #0097 |
| CP-167 | AMB-185 | Default legítimo | El anafórico «una... la otra» solo tiene dos antecedentes, así que la lectura literal de «dos por Castillo» dejaría dos cartas sin destino escrito. «En la mano» no dice «tu mano»: el Glosario y el precedente #147/#302 usan `mano_de_su_duen… | #0188 |
| CP-168 | AMB-188 | Default legítimo | Las decisiones por carta son independientes: elegir un subconjunto de las cartas descartadas produce exactamente el mismo conjunto de resultados que preguntar sí/no por cada una, sin exigir reanudar un bucle. El coste es «Desterrar cuatro»… | #0229 |
| CP-169 | AMB-189 | Default legítimo | D.AURA2 (ámbito `portador`), D.COMBATE (`elegir_bloqueador`), DAR 7.2/7.3 (las continuas solo rigen en juego) y CP-079/ECL-015 (el bloqueo se declara tras el ataque). | #0256, #0294 |
| CP-170 | AMB-190 | Default legítimo | Glosario 08:230-232 (sin sujeto, cada jugador por separado); AMB-129 («utilizar una habilidad» = ACTIVAR, no disparar); D.LIMITE y el punto único `Game.registrar_busqueda`/`registrar_activacion`. | #0262 |
| CP-171 | AMB-192 | Default legítimo | Mismo criterio y misma infraestructura que #254/#292 Fisión Nuclear (AMB-175): la protección es del JUGADOR y vive en `GameState.protecciones_jugador`; D.ACTFUERA/`zona` (Mano o Cementerio) y D.AUTOCOSTE (Oro + Desterrarla) para la activad… | #0274 |
| CP-172 | AMB-193 | Default legítimo | AMB-129 (utilizar = activar), D.LIMITE y el contador global de activaciones; `controlas_al_menos` con `filtro: {tipo: jinete}`. | #0268 |
| CP-173 | AMB-194 | Default legítimo | Glosario (sin sujeto = cada jugador), D.ACTFUERA/`jugable_desde` (permisos de origen), D7.4/`puede_ser_afectado` (término ancho: destruir, desterrar, barajar, anular, cancelar, cambiar de zona y modificar habilidades) y el precedente de #1… | #0282 |
| CP-174 | AMB-195 | Default legítimo | D.HIST (el ataque ya resuelto solo consta en el historial del turno), D.FUERZA (Fuerza efectiva), Glosario 08:211-212 (Destierro del Castillo desde el TOPE salvo excepción), D.CANT (cantidad dinámica) y CP-041 (revalidación de objetivos al… | #0297 |
| CP-175 | AMB-196 | Default legítimo | D.CTORTAL (por_cada con conteo_distintos por coste, calculado una vez), CP-081 (la elección de Castillo es del Paso A), Glosario 08:211-212 (tope = índice 0) y DAR 6.34-36 (la carta jugándose se omite), D.FUERZA (conjunto fijado al resolve… | #0024, #0060 |
| CP-176 | AMB-197 | Default legítimo | D.MOMENTOS (`agrupacion_propia`, M3), D.MOSTRAR (tope, «hasta», barajar el resto; CP-039/CP-040), D.AUTOCOSTE (`fuente_propia`), D.CANT (`resultado_paso` medida coste) y D.ORO/CP-044 (un Oro no tiene coste). El texto no dice «oponente» ni … | #0056 |
| CP-177 | AMB-198 | Default legítimo | D.AUTOCOSTE/D.COSTEDECL (pagar la fuente + Barajar), DAR 7.6 (la carta barajada se revela antes de mezclarse), D.FILTRO, Glosario «Copia» y AMB-060 (copias por NOMBRE normalizado), CP-039/CP-041 (protegidas y revalidación). | #0220 |


## Canonización

Las **CP-104 a CP-177** son criterio de IA **sin verificación oficial**. No
sustituyen al DAR: fijan la lectura adoptada para las cartas que citan la AMB.

## Recuento

- AMB distintas citadas por cartas completas: **74**.
- Cartas completas que citan alguna AMB: **75**.
- AMB contradictorias: **0**.
- Cartas completas que citan una AMB no canonizada: **0**.

Las únicas cartas fuera de `completo_carta: true` son las que dependen de una
decisión pendiente del usuario o de una cláusula impresa no implementada, y
están listadas en `PREGUNTAS_USUARIO.md` con su `pendiente` exacto en el
catálogo.
