# Informe final de la auditoría 4b7af04

Revisión 2026-11-05. Punto de partida: `4b7af04` y la carpeta
`C:\Users\Zek\Desktop\Auditoria_Motor_Copia` (informe y evidencia).

Se lee junto con `Documentacion/jugabilidad/AUDITORIA_TRIAGE.md`,
`PREGUNTAS_USUARIO.md` y `Documentacion/jugabilidad/DICTAMEN_167_RUGIDO.md`.

## 1. Defectos de motor corregidos

| Defecto | Corrección | Commit |
|---|---|---|
| §2.1 oferta/pago del recargo «afectar» (#037/#078, semilla 275) | La oferta incluye el recargo y el pago cobra lo mismo | `77fdc32` |
| §2.1 residual: #056 ofrecía activar sin poder pagar el coste impreso del objetivo | La oferta suma recargos y exige un objetivo pagable | `51710ce` |
| §2.2 ventana de inicio de Fase con modos/objetivos (#138/#260) | `ventana_declarada` sobrevive al Paso A | `77fdc32` |
| §2.3 #282 ofrecía jugar desde el Castillo y lanzaba `GameError` | `prohibicion_jugar_desde_zona` al ofrecer | `77fdc32` / `3cf57eb` |
| #277/#293 con objetivo inmune | Tipo efectivo de la captura | `0b6a658` |
| #045: el descarte opcional consumía la carta que pagaba el peaje | `_cartas_para_peaje_desde_zona` reserva el peaje | `51710ce` |
| Semilla 227: Botar consumía la propia carta que se jugaba | Se excluye y se protege sólo durante el pago (D27) | `079e70c` |
| §2.1 residual: Talismanes con modos no contaban «afectar» (#037) ni ACCIÓN (#286) | La oferta suma los máximos de todos los modos | `f829f07` |
| #091 Lilith: `KeyError: 'buscar'` al ordenar dos disparadores | Clave `buscar` en el mapa de orden | `b3208d1` |
| #056 Marca de la Bestia: la elecci?n de objetivo no inclu?a el recargo por ACCI?N que cobra el pago (semilla 714609) | La base de la elecci?n replica el tope de la oferta | `a7ee4c6` |
| #135 Despertar de Behemot v?a #028 Miguel: la oferta no inclu?a el recargo ?afectar? del objetivo (semilla 713410) | `puede_jugar_por_efecto` suma los recargos m?ximos del Talism?n | `89d3ab4` |
| #109 Cetro Demoniaco v?a #068 Baphomet: la elecci?n de Oro virtual perd?a el descuento por descarte ya pagado (semilla 710803) | `paso_creditos`/reanudaci?n conservan descarte, Botar y Mostrar decididos | `a3936fc` |
| #056 Marca de la Bestia: la oferta de la activada no replicaba la base del objetivo del pago (semilla 705402) | `_evaluar_activacion` usa la misma f?rmula que el Paso A antes de comprobar las ranuras | `017d86c` |

`tests/test_regresion.py` no tiene la lista `rechazadas`: una acción ofrecida y
luego rechazada es un fallo. Tampoco tiene ya los topes de 700 turnos ni
12 000 pasos; el invariante del perdedor se aplica sin la condición de ganador.

## 2. Cartas corregidas en esta revisión

- **#117 La Bestia:** el filtro era «coste 1 o menos»; el texto dice «un Aliado
  de coste 1». Pasa a `aliado_coste_1` (`56d7a59`).
- **#067 Behemot Colosal:** el ETB «puedes Descartar o Destruir...» no era
  opcional; ahora abre `entrada:declarar_entrada` y se puede declinar
  (`7bd5e9a`).
- **#264 Lanza de Exorcista:** el disparador de la Fase Final era opcional
  sobre toda la secuencia; solo el reparto es omisible y Robar una carta es
  obligatorio (`e94c088`).
- **#183 Heracles:** el ETB «hasta dos Héroes» no dice «que controles»; alcanza
  también a los del oponente (`5f350a7`).
- **#274 Jugando con el Demonio:** se retira `limite: en_tu_turno`; la
  protección se puede comprar en el turno del oponente (`5798318`).

## 3. Cartas que siguen incompletas (290/302)

Todas llevan `completo_carta: false` y un `pendiente` exacto. Las preguntas,
con su recomendación, están en `PREGUNTAS_USUARIO.md`.

| Carta | Qué falta / decisión |
|---|---|
| #021/#040 Gran Diluvio | «Anula una carta que no sea Aliado» se aproxima con Destierro (AMB-118); falta decidir si se abre un modo de respuesta |
| #062 Quinto Sello | Rama «o un Sello pagando su coste» y límite de cinco Aliados por turno |
| #075 Valefor | Rama «mirar tres cartas» (contexto anidado) |
| #130 Sem | Falta el reemplazo del daño de combate por 5 después del cálculo (Sem + Enoc = 5, no 10) |
| #139 Rito del Bandido | El recargo no alcanza disparadas ni activadas sin coste |
| #170 Daga del Bandido | «Uno de ellos» y los Oros botados del rival (AMB-168) |
| #239 Don de Belial | **Completada 2026-11-07:** conversión C de la fuente pagada (no silencio A), «otro Oro» sin la fuente y condicional «Si lo haces» |
| #254/#292 Fisión Nuclear | Falta el pago alternativo «Desterrar una carta de su mano» |
| #255 Colmillo de Vampiro | El recargo por afectar no filtra por fuente (AMB-107) |
| #286 Angelus | Modo tras mostrar (AMB-116) y recargo por ACCIÓN (AMB-117) |

El dictamen del 2026-11-06 fija las decisiones de #086 Elías, #167 Rugido de
Titán y «utilizar» (activadas + disparadas); esas piezas quedan pendientes de
**implementación**, no de decisión. #086 ya se comporta como fija el dictamen y
solo necesita sus pruebas.

Las 74 AMB citadas por las 75 cartas completas están clasificadas y
canonizadas como CP-104..CP-177 en
`Documentacion/criterios_provisionales/CP_fc274ea_amb_catalogo.md`. **Ninguna
carta completa cita una AMB sin canonizar.**

## 4. Hallazgos revisados sin cambio (falsos o cubiertos por el texto)

- **#018 Guerra Celestial:** en el Paso D responde siempre el rival del jugador
  de la carta; `de: rival` no excluye ningún caso legal. El único
  «auto-respuesta» no existe como ventana.
- **#143 Puerta del Firmamento:** «con la habilidad Furia» conserva la caja de
  texto y añade Furia (`08_glosario.md:141`; CP-071/072/075). El hallazgo es
  falso.
- **#061 Sexto Sello:** «Si es Anulado agrupa dos Oros» se resuelve con
  `al_ser_anulado` y, desde `b3d60f1`, se despacha como **disparada con su
  propio Paso D** (E.ANULADO), igual que #037, #277 y #293; el resto del
  programa coincide con el texto. `test_sexto_sello` lo cubre.
- **#146 Cuerno de Titán y #083 Canaán:** un efecto sin duración impresa es
  **indefinido** (DAR 07:79-81; solo la Fuerza caduca al fin de turno). El
  ajuste de coste en juego de #146 y la habilidad copiada de #083 usan
  `permanente` (`1502f5d`, `1089a56`), con prueba de que sobreviven a
  `expirar_efectos_fin_turno`. Las AMB-080 y AMB-122 quedan superadas por ese
  criterio.
- **#147 Marchosias:** «Botar dos cartas para jugarlo desde tu Cementerio
  pagando su coste» es **Exhumar con coste adicional** pagado en el Paso B
  (ECL-009 D2 y CP-101), no una activada (`9ec1b68`). La AMB-097 queda
  superada.
- **#301 Escritura Sagrada:** permiso **dinámico** de las dos primeras cartas
  interactuables del Castillo (E.ESCRITURA), revelación al cambiar el tope,
  Oros al fondo en cada actualización y barajado al terminar el turno
  (`2109e2d`).
- **#204 Túnel de Madriguera y #286 Angelus:** siguen en `false` porque el texto
  no fija extremos que hoy resuelve una AMB: cuándo se comprueba la condición
  de #204 (AMB-187) y el momento del modo y el alcance del recargo de #286
  (AMB-116/AMB-117). Preguntas con recomendación en `PREGUNTAS_USUARIO.md`.

## 5. Herramientas

- `tools/partidas_forzadas.py` (nuevo, commit `2713691`): cada definición se
  inyecta en el mazo (hasta 3 copias o 1 si es Única), con bot que prioriza esa
  carta. Semilla `7 + índice(3) + variante(2)`; opciones de mazo/mano/reserva,
  `--bot`, `--ambos` y `--seed`. Comprueba excepciones, acciones ofrecidas y
  rechazadas, 50 cartas por dueño y elecciones colgadas.
- `tools/metricas_catalogo.py --estricto`: compara `entrada.texto` con el texto
  impreso y falla si divergen.
- `myl/bot/deckbuilder.py`: `construir_mazo` ya no excluye las 14 cartas con
  «Reduce su coste».
- `tools/auditar_partidas.py`: reconoce `reduccion_por_descarte/botar/mostrar`.
- `tools/generar_reimpresiones.py`: compara el texto normalizado.

## 6. Semillas de la verificación externa

Los scripts del auditor (`evidencia/verificacion_fc274ea`: `rep.py`, `tr2.py`
y `forzado.py`) reproducen las semillas del encargo sobre el motor anterior:

- **721902 (#220 Grimorio):** `EXC` al jugar Invocar Anfibios «cuesta 2 y P0
  tiene 1 Oro utilizable». La oferta de la respuesta no sumaba el recargo
  «afectar» (#037) que el pago cobra al declarar el objetivo.
- **721002 (#211 Santa Diestra) y 900802 (#009 Satanás):** `jugada_no_realizada`
  por el mismo recargo con La Ira de Dios.
- **925103 (#252 Torre de Babel):** mismo `EXC` con Visión de Enoc.
- **714205 (#143 Puerta del Firmamento) y 722300 (#224 Abu Simbel):**
  `jugada_no_realizada`: la ranura `objeto` de #251 ofrecía una carta que no
  tenía alternativa válida para `nuevo`.

Corregido en `58e01ea`: la oferta de una respuesta suma el recargo «afectar» y
los verbos de ACCIÓN de todos sus modos, y la ranura `objeto` solo ofrece
cartas con un `nuevo` legal. `tests/test_verificacion_fc274ea.py` reproduce las
seis semillas con el mismo arnés (3 copias en ambos mazos y bot aleatorio) y
estaba rojo en `fc274ea`.

## 7. Verificación final

Ejecutada sobre el commit `93a71f0` (árbol limpio; motor idéntico al de
`a595fc4`, con el arnés ya corregido para cubrir las 302 cartas):

- `python tools/auditar_partidas.py` (600 partidas, bot real): **600/600
  terminadas, 0 hallazgos** (turnos: mínimo 5, mediana 16, máximo 50).
- `python tests/run_all.py --perfil completo --jobs 10`: **306/306 suites en
  verde** (2 555,3 s), incluidas `partidas_forzadas` (con la prueba de
  cobertura 302×6), `verificacion_fc274ea`, `test_costes`, el fuzz, el
  determinismo y las 2 500 partidas de regresión.
- `python tests/test_regresion.py --partidas 1500 --jobs 10`: **1500/1500
  partidas limpias**, 0 excepciones y 0 acciones ofrecidas y rechazadas
  (turnos: mínimo 7, mediana 16, máximo 79), **sin topes de turnos ni pasos**.
- `python tests/test_costes.py`: **242 aserciones, 0 fallos**.
- `python tools/metricas_catalogo.py --estricto`: **exit 0**; 302 entradas,
  **290 con `completo_carta: true`** y 0 divergencias con el texto impreso.
- `tools/partidas_forzadas.py`, 6 semillas por carta, en **cuatro tandas**
  (bot objetivo y `--bot aleatorio`, variantes 0–5 y 6–11):
  **1812 + 1812 + 1812 + 1812 = 7 248 partidas, 0 fallos, 0 excepciones
  y 0 acciones ofrecidas y rechazadas** (302 cartas × 6 semillas por tanda).
  Cubre las semillas del encargo y las que destaparon defectos (`713410,
  710803, 705402, 714609, 701100, 710010`).
- Scripts del auditor sobre el motor final: `rep.py` sin fallos, `tr2.py`
  **4/4 `res ok []`** y `forzado.py` **1812/1812 ok**, con `EXC []`, `ERR []` y
  `RECH []`.
- **Cartas completas que citan una AMB no canonizada: 0** (74 AMB → CP-104..
  CP-177, `CP_fc274ea_amb_catalogo.md`).

## 8. Revision fc274ea (2026-11-05)

- **Defectos reproducidos con la verificacion externa** (`evidencia/verificacion_fc274ea`):
  la oferta de una respuesta no sumaba el recargo ?afectar? (721902, 721002,
  925103, 900802) y la ranura `objeto` de #251 ofrecia cartas sin alternativa
  para `nuevo` (714205, 722300). Corregidos en `58e01ea`; el arnes externo
  `forzado.py` pasa de 1 EXC + rechazos a 1812/1812 limpias.
- **#146 y #083:** duracion indefinida por DAR 07:79-81 (solo la Fuerza
  caduca). `1502f5d` y `1089a56`.
- **#147:** Exhumar con coste adicional de Botar dos (ECL-009 D2 / CP-101).
  `9ec1b68`.
- **#088:** E.MATUSALEN: conjunto fijado al resolver y revalidado al aplicar.
  `a3193a6`.
- **#199:** ?Anula un Totem? es un modo de RESPUESTA (ECL-004/ECL-005 Q13); el
  contrato admite modos mixtos. `882a1d5`.
- **#301** implementada (permiso dinamico, Oros al fondo y barajado final) en `2109e2d`; **#061/al_ser_anulado** pasa a disparada con Paso D en `b3d60f1`.
- **Clasificacion de AMB:** `Documentacion/criterios_provisionales/CP_fc274ea_amb_catalogo.md` clasifica las 74 AMB citadas por 75 cartas completas y las canoniza como CP-104..CP-177 (criterio de IA, sin verificacion oficial). AMB no canonizadas citadas por completas: **0**.
- **Regresiones del bot aleatorio:** #220 Grimorio no cobra dos veces su
  propio Oro y las Armas convertidas se desanexan al mover el portador
  (`87b19c3`); el Talismán exhumado anulado va al Destierro (`a595fc4`).
- **AMB superadas por criterio adoptado:** 080 (DAR 07:79-81), 095 (ECL-005
  Q13), 097 (ECL-009 D2 / CP-101), 119 (E.MATUSALEN), 122 (DAR 07:79-81) y 128
  (E.ESCRITURA) se corrigen en el registro para no contradecir lo implementado.
- Cifra actual: **290/302** completas tras cerrar #204, #221 y #092 con el dictamen del 2026-11-06; `metricas --estricto` exit 0.

