# Decisiones de implementación — Edición Drácula

Registro de ambigüedades y decisiones tomadas durante la implementación de las
240 cartas. Cada fila es **criterio del subagente especialista** (o del
implementador aplicando el criterio conservador), **no** una verificación
oficial independiente del DAR.

## Formato

```text
### #NNNN — NOMBRE
- Texto literal: «...»
- Pregunta: ...
- Respuesta del especialista: ...
- Decisión: ...
- Confianza: alta / media / baja
- Pruebas: test_cNNNN_...
- Fecha: AAAA-MM-DD
```

## Decisiones

### #1159 — BOLA DE FUEGO

- Texto literal: «Destruye una carta en juego que no sea un Oro.»
- Pregunta: ¿«en juego» incluye cartas propias y del oponente? ¿El objetivo se
  declara en el Paso A y sin candidata no se puede jugar?
- Respuesta del especialista: «en juego» son las cinco zonas dentro del juego
  de **los dos jugadores**; el filtro se aplica al tipo efectivo. El texto no
  dice «oponente» ni «que controles», a diferencia de #1160, #1161 o #0258. El
  objetivo es obligatorio en el Paso A y sin candidata legal el Talismán no se
  ofrece ni se puede jugar (DAR §6 y ejemplo de Goetia, 08:642-645). Una
  candidata Indestructible es elegible, pero si es la única el efecto resuelve
  0 % y la jugada no se ofrece (ECL-007 Q2).
- Decisión: ranura `de: "cualquiera"`, `zonas: ["en_juego"]`,
  `filtro: "no_oro"`, `n: 1`, `minimo: 1`; `destruir` con `carta: {ref}`.
- Confianza: alta.
- Pruebas: `test_c1159_destruye_carta_no_oro`,
  `test_c1159_en_juego_incluye_lo_propio`,
  `test_c1159_elige_entre_varias_cartas_en_el_paso_a`,
  `test_c1159_no_se_juega_sin_carta_legal`,
  `test_c1159_no_se_ofrece_si_el_unico_objetivo_es_indestructible`.
- Fecha: 2026-11-20.

### #1165 — GUILLATÍN

- Texto literal: «Única. Busca una carta en tu Castillo y ponla en tu mano.»
- Pregunta: el texto no dice «hasta»; ¿obliga a encontrar una carta o se
  mantiene el fallo voluntario de las búsquedas en zona privada?
- Respuesta del especialista: el fallo voluntario es **texto literal del DAR**
  (Glosario «Buscar», 08:67-70): buscar en una zona privada no hace objetivo y
  puede fallar voluntariamente. La ausencia de «hasta» no lo elimina. El
  Castillo se baraja una vez al cerrar la búsqueda, se encuentre o no.
  «Única» es un flag de construcción de mazo, sin efecto en partida.
- Decisión: `buscar` con `n: 1`, `destino: "mano"` y Castillo propio; se admite
  cerrar con 0 cartas. No se añade ninguna restricción no escrita.
- Confianza: alta.
- Pruebas: `test_c1165_busca_y_ponla_en_la_mano`,
  `test_c1165_permite_fallo_voluntario_en_zona_privada`,
  `test_c1165_unica_es_palabra_clave_impresa`.
- Fecha: 2026-11-20.

### #1161 — FAVOR DE LA CORTE

- Texto literal: «Sube una carta oponente en juego que no sea Oro a la Mano de
  su dueño.»
- Pregunta: «carta oponente» se determina por controlador o por dueño? ¿Qué
  pasa con una carta propia controlada por el oponente?
- Respuesta del especialista: «oponente» se determina por el **controlador**
  (DAR «Controlador», 08:123-134); el destino es la Mano del **dueño** (DAR
  «Dueño» 08:218-221 y «Subir» 08:492-494). Por tanto una carta propia
  controlada por el oponente **sí** es objetivo legal y vuelve a la mano de su
  dueño; una carta del oponente controlada por el jugador **no** es «carta
  oponente». Precedente en espejo: AMB-162 (#0244 Altar de Moloch) distingue
  `de: "rival"` (controlador) de `propietario: "propio"` (dueño); aquí no se
  añade `propietario` porque el texto no lo exige. Objetivo obligatorio en el
  Paso A; sin candidata no se juega.
- Decisión: ranura `de: "rival"`, `zonas: ["en_juego"]`, `filtro: "no_oro"`,
  `n: 1`, `minimo: 1`; `subir` con `carta: {ref}` (mueve a la mano del dueño).
- Confianza: alta en controlador y destino; alta-media en que la carta robada
  por el oponente sea objetivo legal.
- Pruebas: `test_c1161_sube_carta_oponente_a_la_mano_de_su_dueno`,
  `test_c1161_usa_el_dueno_para_la_mano_destino`,
  `test_c1161_no_elige_oro_ni_cartas_propias`,
  `test_c1161_carta_del_oponente_controlada_por_mi_no_es_candidata`,
  `test_c1161_sube_un_arma_portada_y_la_desanexa`.
- Fecha: 2026-11-20.

### #1149 / #1154 — SIR PERSIVAL / DRAGÓN DE MAGMA

- Texto literal: «Cuando entra en juego, Baraja un Aliado oponente en juego.» /
  «Cuando entra en juego, Destruye un Aliado oponente en juego.»
- Pregunta: ¿el Aliado se elige en el Paso A o al resolver? ¿Qué ocurre sin
  Aliado rival?
- Respuesta del especialista: son disparadas obligatorias; «oponente» se mide
  por el controlador. El Aliado se elige al resolver la disparada (`barajar` /
  `destruir` con alcance rival y filtro `aliado`), no son objetivos del Paso A
  de una jugada. Sin Aliado rival la disparada no hace nada (no hay objetivo
  que sustituir ni azar).
- Decisión: ETB con `barajar` (`objetivo: "en_juego"`, `controlador:
  "oponente"`, `filtro: "aliado"`) y ETB con `destruir` (`a: "rival"`,
  `filtro: "aliado"`). No se añade opcionalidad: el texto no dice «puedes».
- Confianza: alta.
- Pruebas: `test_c1149_*` (4) y `test_c1154_*` (4).
- Fecha: 2026-11-20.

### #1158 — DRACO CONJURADOR

- Texto literal: «Cuando entra en juego, puedes buscar un Oro en tu Castillo y
  ponerlo en tu Mano.»
- Pregunta: ¿cómo se modela el «puedes» y qué pasa si se declina?
- Respuesta del especialista: es una disparada opcional; la declaración se
  ofrece al entrar y, si se declina, no se busca nada. La búsqueda va al
  Castillo propio con destino Mano y filtro `oro`; el fallo voluntario de la
  búsqueda privada sigue siendo legal una vez aceptada la disparada.
- Decisión: `evento: "etb"` con `opcional: true` y `buscar` (`n: 1`,
  `destino: "mano"`, `filtro: "oro"`).
- Confianza: alta.
- Pruebas: `test_c1158_etb_opcional_busca_un_oro`,
  `test_c1158_etb_se_puede_declinar`, `test_c1158_solo_ofrece_oros`.
- Fecha: 2026-11-20.

### #1164 / #1162 — LLAMAR A LA MANADA / ESPADA LARGA

- Texto literal: «Única. Roba tres cartas de tu Castillo.» / «El portador gana
  1 de Fuerza. Cuando entra en juego, Roba dos cartas de tu Castillo.»
- Pregunta: ¿alguna ambigüedad de alcance o de duración?
- Respuesta del especialista: no hay ambigüedad relevante. «Roba N de tu
  Castillo» es un único robo de N. «El portador gana 1 de Fuerza» es una
  continua de ámbito portador, que se pierde al salir el Arma del juego.
  «Única» solo restringe la construcción del mazo.
- Decisión: `resolucion_talisman` con `robar n=3`; Arma con `continuas`
  (`ambito: "portador"`, `requiere_tipo: "arma"`, `fuerza +1`) y ETB
  `robar n=2`.
- Confianza: alta.
- Pruebas: `test_c1164_*` (3), `test_c1162_*` (4).
- Fecha: 2026-11-20.

### Política de reimpresiones (lotes 1-5)

Cuando el texto impreso de una carta de Drácula coincide **normalizado** con el
de una carta de Ángeles y Demonios ya implementada, se copia su declaración
completa (`programa`, `activadas`, `continuas`, `restricciones`,
`resolucion_talisman`, `coste_propio`, `modificadores_coste`, `limites`,
`destino_final`, `inmunidades`, `momentos_jugar` y `jugable_desde`). No se
copian `nombre`, `texto`, `codigo_coleccion` ni `pendiente`: la identidad, el
texto y la numeración son los de Drácula.

El fundamento es que el texto es idéntico y el programa ya estaba validado y
probado en AyD. Aun así, cada carta copiada recibe pruebas `test_cNNNN_*`
propias sobre `myl_dracula.sqlite` y el catálogo de Drácula; las cláusulas de
respuesta complejas (anular/cancelar/prevenir) validan su declaración
transplantada y remiten a la suite de AyD de la misma carta para el
comportamiento del motor. Es **criterio del implementador**, no verificación
oficial.

### #1134 — TETRAMORFO

- Texto literal: «Cuando entra en juego, Roba una carta. Una vez en tu turno,
  puedes Desterrar una carta de tu Cementerio para que una carta que no sea Oro
  y todas sus copias pierdan su habilidad hasta la Fase Final.»
- Decisión: ETB `robar 1`; activada una vez por turno con coste Desterrar una
  carta del Cementerio y objetivo no Oro en juego; `perder_habilidad` con
  `copias: true` y duración hasta la Fase Final. Ambas primitivas ya existían.
- Confianza: alta.
- Pruebas: `test_c1134_*` (4).
- Fecha: 2026-11-21.

### #1197 — DIADEMA CELESTIAL

- Texto literal: «Cuando entra en juego, muestra cartas del tope de tu Castillo
  hasta mostrar un Aliado y un Talismán y ponlos en tu mano. Tus Aliados
  bloqueadores ganan 1 de Fuerza y los Aliados oponentes pierden Imbloqueable.»
- Decisión: ETB con `mostrar` (requisitos Aliado y Talismán); continua de
  Aliados propios con filtro `{estado: "bloqueando"}` y Fuerza +1; continua de
  Aliados oponentes con `quita_keyword: imbloqueable`. Ambas primitivas existen.
- Confianza: alta.
- Pruebas: `test_c1197_*` (4).
- Fecha: 2026-11-21.

### Lote 6 — decisiones puntuales

- **#1082 RIFLE WINCHESTER.** La base lista «Indestructible» en
  `palabras_clave` aunque el campo `habilidad` no lo repite. Se declara una
  continua `solo_fuente` con la keyword para que la carta funcione como la
  impresa; no se inventa ninguna regla nueva. Confianza alta.
- **#1096 POETA DEL UPIR.** El verbo `subir` tiene alcance por defecto `rival`;
  la activada declara `a: "propio"` para subir un Tótem del Cementerio propio
  (texto literal). Confianza alta.
- **#1107 AGUA SAGRADA.** «Un Oro, Arma o Tótem» se modela con el filtro
  registrado `no_aliado_ni_talisman`, que en este catálogo equivale exactamente
  a esos tres tipos (los cinco tipos son Aliado, Talismán, Oro, Arma y Tótem).
  Confianza alta.
- **#1121 GUSANO VAMPIRO (parcial).** El Talismán queda completo con sus dos
  modos del Paso A (tope/fondo). La continua desde el Cementerio («los Aliados
  de coste 1 o menos con Furia pierden 1 de Fuerza») NO se declara: el filtro
  de aura `con_furia` llama a `keywords_con_auras`, que vuelve a evaluar la
  misma aura y produce `RecursionError`. Se deja `completo_carta: false` con el
  `pendiente` exacto en lugar de inventar una primitiva. Confianza alta en el
  diagnóstico; la cláusula queda pendiente de motor.
- **#1188 BAYOU ST. JOHN.** «Hasta dos Aliados» se declara con una ranura
  `n: 2, minimo: 0` y ambas opciones de coste (Descartar o Destruir) se
  ofrecen como opciones de la activada, cada una con su coste. Confianza alta.

### Lote 7 — decisiones puntuales

- **#1181 DHAMPIR FEROCE.** «Hasta dos Aliados» no lleva calificador, así que
  la ranura es `de: "cualquiera"` con `n: 2, minimo: 0`; la protección es
  `conceder_estado: inmune_oponentes` con `duracion: "turno"` (la Batalla
  Mitológica del turno). Confianza alta.
- **#1084 CEMENTERIO DE KINGSTEAD.** La conversión usa `mismo_tipo`,
  `sin_habilidad: true` y `duracion: "proximo_turno"`; el disparo de comienzo
  de turno paga «Destruir esta carta» con `pagar_coste_disparador`. Confianza
  alta.
- **#1220 PNYX.** Dos ranuras opcionales (`minimo: 0`): una carta en juego y
  otra del Cementerio o Destierro; ambas pierden la habilidad hasta el próximo
  turno. Confianza alta.
- **#1110 PATRULLA NOCTURNA.** «Puede portar un Arma adicional» se modela con
  la continua `capacidad_armas: 2` sobre tus Aliados; además +1 de Fuerza.
  Confianza alta.

### Lote 8 — decisiones puntuales

- **#1053 HÚSAR CAZADOR.** «Jugar un Arma de tu Cementerio pagando su coste» se
  modela con `buscar` (`origen: "cementerio_propio"`, `destino: "jugar"`,
  `autorizar_jugar_desde_origen: true`) sin `sin_pagar_coste`: la carta se paga
  por la ruta común. «Arma adicional» = `capacidad_armas: 2` sobre la fuente.
  Confianza alta.
- **#1200 CARMILLA.** El nombre se elige con `nombrar` y `excluir_tipo: "Oro"`;
  la copia se busca en la mano rival (`mirar` + `desterrar` con
  `nombre_nombrado: 0`) o en su Castillo (`buscar` con `nombre_nombrado: 0`),
  con una elección de zona al resolver. Confianza alta.
- **#1216 IANTHE.** `mirar` con `n: 3`, `destinos: ["mano"]` y
  `barajar_resto: false` pone una carta en la mano y deja el resto en el
  Castillo para ordenarlo; el aura quita Indestructible e Indesterrable además
  de -2 de Fuerza. Las restricciones `ser_barajado` y `ser_convertido` son
  sobre la propia carta. Confianza alta.
- **#1204 HATCHET.** El primer objetivo es un Oro de cualquier jugador; el
  segundo es una carta oponente distinta (`distinta_de: ["oro"]`), opcional. La
  duración de la pérdida de habilidad es `proximo_turno`. Confianza alta.

### Lote 9 — decisiones puntuales

- **#1152 DUQUE GODOFREDO.** Aura `aliados_propios` con `filtro: {raza:
  "caballero"}` y +1 de Fuerza; incluye al propio Duque porque es Caballero.
  Confianza alta.
- **#1190 DRACU.** El ETB elige entre buscar un Oro o un Aliado con el filtro
  registrado `otro_aliado` (excluye el nombre de la fuente y sus copias); el
  daño de combate al Destierro se declara como continua `solo_fuente` con
  `dano_combate` y `destino: "destierro"`. Confianza alta.

### Lote 10 — decisiones puntuales

- **#1239 SNAGOV.** El ETB da `n: 2` de Fuerza (la `n` del verbo es la
  cantidad, no el número de objetivos) a una ranura de hasta dos Aliados. La
  activada paga un Oro y silencia una carta por el turno. En la Fase Final, la
  condición «no tienes Oros en Reserva» se evalúa con `carta_en_zona` en
  Reserva: el propio Snagov, si está en la Reserva, cuenta como Oro; por eso
  el caso que dispara la habilidad es con Snagov en el Oro Pagado.
- **#1217 ATACAR AL VAMPIRO.** El objetivo de «gana el control» se declara
  `de: "rival"` porque ganar el control de una carta propia no tiene efecto;
  se documenta como lectura conservadora. La conversión es a `mismo_tipo` sin
  habilidad.
- **#1238 ORDEN DEL DRAGÓN.** La elección «Arma o Tótem» se modela con dos
  opciones de un `elegir_entre`; cada una ejecuta `mostrar` con el filtro del
  tipo. La conversión dura `fin_de_turno` (el alias `turno` no lo admite
  `convertir`).

### Lote 11 — reimpresiones con extensiones

Se detectó que el catálogo fusionado de AyD (base + `extensiones`) tiene nueve
cartas cuyo texto normalizado es idéntico al de Drácula y que ahora están
completas: **1132, 1139, 1145, 1173, 1177, 1178, 1213, 1222 y 1228**. Se copia
la entrada fusionada completa y se vuelve a probar sobre la base de Drácula.

La diferencia con lotes anteriores es que varias de estas cartas habían
quedado parciales en AyD y se completaron después mediante `extensiones`
(p. ej. #1222 con la disparada `movida` al ser Botada por daño, y #1173 con la
continua de daño al Destierro). El texto impreso no cambió; por eso se copia la
versión fusionada y no la entrada base antigua.

### #1175 — HACHA DE SETH

- Texto de Drácula: «... la otra en el mano o Destierro.» Texto de AyD:
  «... la otra en la mano o Destierro.» Es la misma carta con una errata de
  transcripción; el resto del texto es idéntico.
- Decisión: copiar la declaración completa de AyD #0188 y probarla sobre la
  base de Drácula. Confianza alta.
- Pruebas: `test_c1175_*` (4).

### Lote 13 — decisiones puntuales

- **#1073 LUCY WESTENRA.** El ETB convierte la carta en Aliado con
  `fuerza: 0`, `raza: "Sombra"` y `sin_habilidad: true`; luego `ganar_control`
  con la misma referencia. El aura quita Indesterrable a los Aliados oponentes.
  Confianza alta.
- **#1109 PLAGA DE RATAS.** La búsqueda de la copia usa el filtro registrado
  `mismo_nombre` (la referencia es la propia fuente), destino `jugar` y
  `sin_pagar_coste_impreso`. La activada se modela con dos opciones: barajar
  hasta dos de los Cementerios o dar +1 permanente a un Aliado. Confianza alta.

### #1198 — LA CATRINA

- Texto literal: «Cuando entra en juego, Baraja las cartas oponentes que no
  sean Oro y por cada Oro que controle tu oponente, él Destierra la primera
  carta del tope de su Castillo. Las cartas en el Cementerio y Destierro
  oponente pierden su habilidad.»
- Decisión: `barajar` con `todas: true`, alcance oponente y filtro `no_oro`;
  después `desterrar` con cantidad dinámica `conteo` de Oros rivales desde el
  tope del Castillo rival; continua `cartas_oponentes` en `cementerio` y
  `destierro` con efecto `silencia`. Confianza alta.
- Pruebas: `test_c1198_*` (4).

### Lote 15 — Daga Bebedora y parciales exactos

- **#1219 DAGA BEBEDORA.** Portador +1 e Imbloqueable; ETB opcional que
  Destierra las dos primeras del Castillo propio (coste/efecto del disparo) y
  busca otra copia con `mismo_nombre`, destino `jugar` y sin pagar. Confianza
  alta.
- **#1120 EFIGIE (completa).** Destierra el Aliado oponente de coste 2 o menos;
  la copia usa `de: {"ref": "enemigo"}`. Se amplió `_fuentes_para_copiar` para
  aceptar referencias de objetivo enriquecidas (`_objetivos`/`_decl`) y copiar
  exactamente la habilidad del Aliado desterrado. Cambio de motor con L4.
- **#1116 MONJAS DE BUDAPEST (parcial).** Se conecta la activada de `repartir`
  hasta tres de los Cementerios. Falta el ETB de jugar dos Tótems con suma de
  costes ≤3; `buscar` no admite esa restricción de suma.
- **#1226 FORTALEZA HOSHI (parcial).** Se conecta la activada de Destierro
  dinámico por Tótems. Falta el ETB de mostrar dos Tótems de distinto nombre y
  jugarlos; `mostrar` no admite `distinto: nombre` ni destino de jugada.

### Lote 17 — filtros de umbral de Fuerza

- Se añadieron en `myl/engine/filtros.py` los filtros `aliado_fuerza_1_o_menos`,
  `aliado_fuerza_2_o_menos`, `aliado_fuerza_3_o_menos`,
  `aliado_fuerza_4_o_menos`, `aliado_fuerza_3_o_mas` y
  `aliado_fuerza_4_o_mas`. Leen la Fuerza EFECTIVA y exigen tipo Aliado; fallan
  cerrado sin instancia/partida. Cambio de motor con L4.
- **#1157 DRAGÓN NIVAL.** ETB que destruye todos los Aliados en juego de Fuerza
  2 o menos, de ambos jugadores.
- **#1160 FLECHA ÁCIDA.** Talismán que destruye un Aliado oponente de Fuerza 2
  o menos y luego roba.
- **#1118 MURCIÉLAGOS DEL CAOS.** Coste -1 por Aliado de Fuerza 4 o más
  controlado (mínimo 1) y ETB que mira seis del Castillo, pone dos en la mano y
  deja el resto. Confianza alta.

### Lote 18 — cantidades y costes dinámicos

- **#1167 CAPTURAR CERBERO.** Se añadió la fórmula `hasta_mano_rival` a
  `_resolver_cantidad_dinamica`: roba la diferencia entre la mano rival y la
  propia, descontando la carta fuente que aún está en la Mano mientras se
  resuelve. La fórmula se trata como cantidad por destinatario, igual que
  `hasta_mano`, para que un resultado 0 no consulte el Castillo.
- **#1168 CARPA DRAGÓN.** Se añadió el contador de coste `aliados_en_juego`
  (Aliados en juego de ambos jugadores): reduce 1 por Aliado, mínimo 1, y
  después destruye todos los Aliados en juego. Cambio de motor con L4.
- La L4 inicial detectó que el `Equivalencia` de `paso_d` cambiaba por un
  descarte general de robos 0; se retiró ese cambio y se limitó el cero a la
  ruta `hasta_mano`/`hasta_mano_rival`, preservando las partidas de referencia.
  La L4 final quedó 337/337.

### #1176 — HY BRASIL

- Texto literal: «En tu Vigilia, una vez por turno, tu oponente Bota una carta
  por cada Tótem en juego. Luego, Destierra hasta tres cartas de un Cementerio.
  Una vez por turno, Destierra una carta de tu mano para Anular un Talismán o
  Tótem.»
- Decisión: primera activada con `botar` de cantidad dinámica (`conteo` de
  Tótems de ambos) y `desterrar` hasta tres de un Cementerio elegido; segunda
  activada de respuesta con dos opciones (Talismán/Tótem) y coste Desterrar una
  carta de la mano. Confianza alta.
- Pruebas: `test_c1176_*` (4).

### Lote 20 — #1179 FRUMOS EL PALADÍN

- Texto literal: «Cuando entra en juego, si controlas Armas, puedes Barajar
  hasta tres cartas de tu mano en tu Castillo y Robar esa misma cantidad de
  cartas. Los Aliados que porten Arma, ganan Imbloqueable y 1 de Fuerza.»
- Decisión: ETB opcional con condición `controlas_al_menos` de Arma; el número
  de cartas barajadas se mide con `registro_pasos` y el robo usa
  `resultado_paso`. El texto dice «Los Aliados» sin posesivo, y el precedente
  de AyD (#0240 Pozo Impuro, #0077 Moloch) usa `aliados_todos` para ese mismo
  giro; se aplica a los Aliados armados de ambos jugadores.
- Cambios de motor: `barajar` admite `hasta` con `objetivo="mano"` (elección de
  0 a N cartas de la Mano) y el constructor `si` propaga a sus ramas el contexto
  anotado del paso (`fuente`), necesario para que `resultado_paso` dentro de
  `entonces` encuentre el registro tras una elección.
- Pruebas: `test_c1179_*` (6). L4 339/339 (1347,8 s).

### Lote 21 — #1121 GUSANO VAMPIRO y #1017 CEMENTERIO MALDITO

- **#1121 GUSANO VAMPIRO.** Se cerró el parcial que bloqueaba el `RecursionError`
  del filtro `con_furia` dentro de un aura. El filtro ahora detecta la reentrada
  por `(partida, uid)` y, solo en ese caso, responde con las keywords de la
  copia sin volver a abrir auras. El texto literal es «Destierra dos cartas del
  fondo o del tope del Castillo oponente»: se modela como `modos_declaracion`
  con `elige: 1` (la elección se hace en el Paso A, CP-081). La cláusula del
  Cementerio es una continua con `zona: cementerio`, `ambito: aliados_todos` y
  filtro `{"tipo": "con_furia", "coste_max": 1}`. Confianza alta.
- **#1017 CEMENTERIO MALDITO.** Primera activada con `repartir` (Barajar y/o
  Desterrar hasta 4 de los Cementerios). Segunda activada con `elegir_entre`
  Aliado/Arma/Tótem y `conceder_keyword` Exhumar, `zona: cementerio`,
  `todas: true`, `duracion: turno`, usando los nuevos filtros
  `aliado_coste_1_o_mas`, `arma_coste_1_o_mas` y `totem_coste_1_o_mas`.
  Confianza alta.
- Nota de datos: `palabras_clave` de la base no siempre coincide con el texto
  literal (p. ej. #1179 figura con «Furia» sin tenerla impresa). Las decisiones
  siguen el texto literal del catálogo; «con Furia» lee `texto_flags`.
- Pruebas: `test_c1121_*` (5) y `test_c1017_*` (4) en
  `tests/test_lote_dracula_22.py`. L4 340/340 (1366,8 s).

### Lote 22 — #1071 LAS NOVIAS DE DRÁCULA

- Texto literal: «Cuando entra en juego o ataca, Destierra una carta del fondo
  de un Castillo. Cuando entra en juego, busca en tu Castillo una carta Drácula
  y ponla en tu mano. Si es Las Novias de Drácula, juégala sin pagar su coste.»
- Decisión: dos disparadores `etb` (uno para el Destierro del fondo y otro para
  la búsqueda) y uno `ataque` para el Destierro. El Castillo se elige entre
  propio y rival con `elegir_entre`, siguiendo #0092 Samael.
- «Una carta Drácula» se interpreta como carta cuyo NOMBRE contiene la raíz
  «Drácula» (El Conde, Castillo, Prisionero, Las Novias). No es una raza de la
  base ni un arquetipo de Ángeles y Demonios. Se registran `nombre_dracula`
  (subcadena) y `nombre_las_novias` (nombre exacto).
- La jugada gratuita replica el contrato de #0271 Eva: `registro_pasos` +
  `buscar` a la Mano + `carta_cumple` + `jugar` con `sin_coste`.
- Pruebas: `test_c1071_*` (6) en `tests/test_lote_dracula_23.py`. L4 341/341
  (1390,0 s).

### Lote 23 — #1047 REVÉLVER WEBLEY

- Texto literal: «El portador gana 2 de Fuerza y Furia. Cuando entra en juego,
  puedes jugar una carta de tu mano o Cementerio reduciendo su coste en un Oro,
  hasta un mínimo de 0 y el portador no puede ser afectado por efectos
  oponentes hasta tu próximo turno.»
- Continua `ambito: "portador"` con +2 Fuerza y Furia.
- ETB: `jugar` opcional con `origen: ["mano", "cementerio"]` y
  `reduccion_coste {cantidad: 1, minimo: 0}`; después
  `conceder_estado inmune_oponentes` con `duracion: "proximo_turno"` sobre
  `{"ref": "portador"}`. La protección se aplica aunque se declina la jugada:
  el «puedes» recae sobre el verbo jugar, no sobre la protección.
- Pruebas: `test_c1047_*` (7) en `tests/test_lote_dracula_24.py`. Sin cambios
  de motor; L3 341/341 (326,0 s).

### Lote 24 — #1226 FORTALEZA HOSHI

- Texto literal: «Única. Cuando entra en juego, muestra cartas del tope de tu
  Castillo hasta mostrar dos Tótems de coste 2 o menos de distinto nombre y
  juégalos sin pagar su coste. Una vez por turno, Destierra tantas cartas del
  tope de un Castillo como Tótems controles.»
- Cambios de motor en `myl/engine/efectos.py`:
  - `mostrar` admite `distinto: "nombre"` en `requisitos`.
  - `mostrar` admite `destino: "castillo"`: revela y deja las cartas en su
    sitio; el cierre baraja el Castillo como cualquier Mostrar.
  - `buscar` admite `de_mostradas: true`: restringe las candidatas al conjunto
    que dejó `mostrar(deja_referencia_conjunto=True)`, exige un único origen de
    Castillo y, sin selección explícita, juega exactamente esas cartas (sin
    elección, porque el texto dice «juégalos»).
- Programa: `mostrar` con `requisitos` de 2 Tótems de coste ≤ 2, `distinto:
  nombre`, `destino: castillo` y referencia de conjunto; después `buscar` con
  `destino: "jugar"` y `sin_pagar_coste_impreso`, de modo que las cartas se
  juegan **desde el Castillo** y disparan sus ETB.
- La activada ya existente se conserva: elige Castillo propio o rival y
  Destierra N del tope, con N = Tótems que controlas (incluida la propia
  Fortaleza).
- Pruebas: `test_c1226_*` (6) en `tests/test_lote_dracula_25.py`. L4 343/343
  (1370,5 s).

### Lote 25 — #1116 MONJAS DE BUDAPEST

- Texto literal: «Cuando entra en juego, juega hasta dos Tótems de tu
  Cementerio, cuyos costes sumen 3 o menos, sin pagar su coste. En tu Vigilia,
  una vez por turno, Baraja y/o Destierra hasta tres cartas de los
  Cementerios.»
- Cambio de motor en `myl/engine/efectos.py`: `buscar` admite
  `suma_coste_max`. La cota se aplica a la selección explícita y a la
  acumulativa de la elección; el máximo de cartas se acota con las más baratas
  y cada selección se valida por la suma de costes impresos (Oro = 0).
- ETB: `buscar` con `origen: "cementerio_propio"`, `destino: "jugar"`,
  `filtro: "totem"`, `hasta: true`, `suma_coste_max: 3`,
  `autorizar_jugar_desde_origen` y `sin_pagar_coste_impreso`. Los Tótems se
  juegan desde el Cementerio con el pipeline común (no es Exhumar).
- La activada de Vigilia `repartir` se conserva.
- Pruebas: `test_c1116_*` (7) en `tests/test_lote_dracula_26.py`. L4 344/344
  (1372,8 s).

### Lote 26 — #1014 SARCÓFAGO

- Texto literal: «Cuando entra en juego, Roba una carta. Una vez por turno,
  puedes Descartar una carta para Barajar hasta tres cartas de los Cementerios
  y subir hasta un Aliado de coste 2 o menos de tu Cementerio a tu mano. Tu
  oponente no puede Desterrar Aliados con Exhumar de tu Cementerio.»
- ETB: `robar` 1. Activada: coste Descartar 1, `barajar` hasta 3 de los
  Cementerios (`de: cualquiera`) y `subir` hasta 1 Aliado de coste ≤ 2 del
  Cementerio propio a la mano (`a: "propio"`).
- Restricción `ser_desterrado` con `objetivo_zona: cementerio`, `alcance:
  controlador`, `fuentes_bloqueadas: "oponente"` y filtro
  `{"tipo": "con_exhumar"}`.
- Cambios de motor: `continuas.prohibido_por_verbo` acepta `fuente` y
  `controlador` y aplica `fuentes_bloqueadas` a cartas fuera del juego;
  `fuente_bloqueada` acepta un controlador explícito para costes sin carta
  fuente; `game._estado_destierro` propaga ambos; nuevo filtro `con_exhumar`.
- Pruebas: `test_c1014_*` (6) en `tests/test_lote_dracula_27.py`. L4 345/345
  (1322,3 s).

### Lote 27 — #1013 CARRUAJE INFERNAL

- Texto literal: «No puedes controlar más copias de esta carta. El portador
  gana 1 de Fuerza y tu oponente no puede ganar su control. En tu Vigilia o al
  comienzo de tu Fase Final, puedes Desterrar una carta de un Cementerio. En la
  Fase Final oponente, él Bota dos cartas o tú Barajas hasta dos cartas de tu
  Cementerio.»
- `limites: [{"tipo": "controlar_copias"}]` (mismo contrato que #0115).
- Continua `ambito: "portador"` con +1 Fuerza.
- Restricción `objetivo: "portador"`, `prohibe: "ganar_control"`: en
  `prohibe_ganar_control` se añade la comprobación de restricciones de carta
  con ese verbo, bloqueando a cualquier ganador distinto del controlador de la
  fuente. Es más precisa que `cambiar_control` (que impediría también un cambio
  voluntario del propio controlador).
- Activada con `momentos: ["vigilia_propia", "fase_final_propia"]` y
  `una_vez_por_turno`; elige Cementerio propio/rival y Destierra 1.
- Disparada `fase_final` con `turno: "oponente"`; `elegir_entre` entre
  `botar` 2 al rival y `barajar` hasta 2 del Cementerio propio.
- Pruebas: `test_c1013_*` (7) en `tests/test_lote_dracula_28.py`. L4 346/346
  (1371,6 s).

### Lote 28 — #1057 ZMEOAICA

- Texto literal: «No puedes controlar más copias de esta carta. Cuando entra en
  juego, muestra un Aliado de coste 3 de tu mano para Robar dos cartas. Tus
  Aliados de coste 3 o más reducen su coste en un Oro al jugarlos y no pueden
  ser Desterrados en juego.»
- `limites: [{"tipo": "controlar_copias"}]`.
- ETB condicional: `carta_en_zona` comprueba un Aliado de coste 3 en la Mano
  (`filtro` dict `{"tipo": "aliado", "coste_igual": 3}`); si existe, `mostrar`
  con `filtro: "aliado_coste_3"` y `elegir_de_mano`, y `robar` 2.
- Cambio de motor: `modificadores_coste` con `aplica: "jugar"` y `efecto:
  "reducir"` ahora se aplica como reducción B1. `_ajuste_continuas` suma la
  reducción y su `minimo`; `coste_efectivo` combina la reducción continua con
  `coste_propio` tomando el MENOR suelo.
- Restricción `ser_desterrado` sobre Aliados propios de coste ≥ 3 **en juego**
  (`filtro: {"tipo": "aliado_coste_3_o_mas"}`); no protege en el Cementerio.
- Nuevo filtro `aliado_coste_3` (exacto).
- Pruebas: `test_c1057_*` (6) en `tests/test_lote_dracula_29.py`. L4 347/347
  (1365,5 s); aviso de tiempos en `jugar_cartas` (+21 %), sin fallo.

### Lote 29 — #1019 CÁLIZ DE SANGRE

- Texto literal: «En tu Vigilia, una vez por turno, puedes Barajar un Oro de tu
  Reserva. Si lo haces, pon un Oro desde tu mano en tu Reserva. En tu Fase
  Final, puedes Barajar hasta dos cartas de tu Cementerio o Desterrar una carta
  de un Cementerio.»
- Nuevo verbo `poner_en_reserva`: mueve Oro(s) de la Mano a la Reserva del
  jugador, sin consumir la cuota de la acción de turno ni disparar ETB.
- `barajar` como coste admite `zona: "reserva_oro"`: se habilita en
  `_candidatas_barajar` y en el pago, conservando el caso Mano.
- Activada de Vigilia con coste Barajar 1 Oro de la Reserva y programa
  `poner_en_reserva` 1 desde la Mano.
- Activada de Fase Final con `elegir_entre`: barajar hasta 2 del Cementerio
  propio, desterrar 1 del propio o desterrar 1 del rival. Se añade un tercer
  modo para elegir el Cementerio de Destierro, porque el texto dice «un
  Cementerio» sin posesivo.
- Pruebas: `test_c1019_*` (6) en `tests/test_lote_dracula_30.py`. L4 348/348
  (1334,8 s).

### Lote 30 — #1094 BANDIDOS SZGANY

- Texto literal: «Furia. Cuando entra en juego o ataca, tu oponente Bota tres
  cartas. Cuando tu oponente fuera a Botar sólo una carta, en vez de eso Bota
  dos cartas. Tus Aliados Bandido ganan 1 de Fuerza.»
- ETB y ataque: `botar` 3 al rival.
- Reemplazo de Botar: restricción de jugador `prohibe: "botar_uno"`,
  `alcance: "oponente"`, `n: 2`. `efectos.botar` consulta
  `restricciones_sobre_jugador` por cada destinatario y, si la cantidad es
  exactamente 1, la sustituye por 2 (sin acumular).
- Aura `aliados_propios` con `filtro: {"tipo": "nombre_bandido"}` para +1 de
  Fuerza. Se añade #1094 al arquetipo `bandido` de `arquetipos.py` (la lista
  solo tenía cartas de Ángeles y Demonios).
- Pruebas: `test_c1094_*` (7) en `tests/test_lote_dracula_31.py`. L4 349/349
  (1377,1 s).

### Lote 31 — #1115 ILEANA

- Texto literal: «Indestructible. En Guerra de Talismanes, una vez por turno, tu
  oponente Bota una carta por cada Aliado en tu Línea de Defensa. En tu Fase
  Final, puedes Desterrar hasta dos cartas de los Cementerios.»
- Activada de Guerra (`momentos: ["guerra"]`) con `botar` de cantidad dinámica
  `conteo` filtrada por el nuevo `aliado_en_linea_defensa`; incluye a Ileana si
  está en Defensa.
- Activada de Fase Final con `desterrar` n=2, `hasta: true`, `a: "ambos"`
  (Cementerios de los dos jugadores).
- Nuevo filtro `aliado_en_linea_defensa` (tipo Aliado y zona Línea de Defensa).
- Pruebas: `test_c1115_*` (3) en `tests/test_lote_dracula_32.py`. L4 350/350
  (1367,3 s). La primera L4 falló solo por el orden de importación del test
  (antes de `plantilla_dracula`); corregido sin retirar pruebas.

### Lote 32 — #1103 MARTILLO SACRO

- Texto literal: «Exhumar. El portador gana 1 de Fuerza e Indestructible. En tu
  Vigilia, una vez por turno, Destruye un Aliado oponente de coste 2 o menos. Si
  tiene Exhumar, en vez de eso, Destiérralo.»
- Dos activadas de Vigilia que comparten `grupo_limite` (una vez por turno
  entre ambas): la primera solo declara Aliados oponentes de coste ≤ 2 **con**
  Exhumar y los Destierra; la segunda solo **sin** Exhumar y los Destruye. La
  separación evita referencias de objetivo dentro de un constructor `si`, que
  el validador rechaza.
- Nuevos filtros `aliado_coste_2_o_menos_con_exhumar` y
  `aliado_coste_2_o_menos_sin_exhumar`.
- Continua `ambito: "portador"` con +1 Fuerza e Indestructible.
- Pruebas: `test_c1103_*` (6) en `tests/test_lote_dracula_33.py`. L4 351/351
  (1534,3 s); avisos de tiempos en varias suites largas, sin fallos.

### Lote 33 — #1018 ARMAS CAMPESINAS

- Texto literal: «Puedes jugarla en Guerra de Talismanes. El portador gana 2 de
  Fuerza e Indestructible. Cuando entra en juego, un Aliado oponente tiene
  Fuerza 0 por el turno, tu oponente Bota tantas cartas como Fuerza haya perdido
  de esta forma y tú Robas dos cartas.»
- `momentos_jugar: ["guerra"]`; continua de portador +2 Fuerza e Indestructible.
- ETB en dos disparadores: uno con objetivo Aliado oponente que primero Bota su
  Fuerza actual (equivalente al valor perdido) y luego la fija a 0 por el turno;
  otro independiente que Roba dos. Si no hay Aliado oponente, el primero no se
  utiliza y el robo sigue (Anexo 2).
- Pruebas: `test_c1018_*` (4) en `tests/test_lote_dracula_34.py`. Sin cambios
  de motor; L3 351/351 (346,6 s).

### Lote 34 — #1117 FALSO INFANTE y palabras clave de la base

- Texto literal: «Exhumar. Reduce su coste en un Oro por cada carta con Exhumar
  que controles, hasta un mínimo de 1. En tu Fase Final, Destierra una carta
  del fondo de un Castillo y hasta una carta de un Cementerio.»
- Coste propio `reducir` con `por_cada: {"contar": "controladas_filtro",
  "filtro": "con_exhumar"}`, mínimo 1.
- Disparada `fase_final` con `turno: "propio"`: elige Castillo propio/rival y
  Destierra el fondo; después `desterrar` hasta 1 de los Cementerios
  (`a: "ambos"`).
- Cambio de motor en `myl/engine/cards.py`: las palabras clave declaradas en
  la columna `palabras_clave` se suman al bitmask `texto_flags`. La base a
  veces no repite la keyword al inicio de `habilidad` (Exhumar en #1117,
  Furia en #1050/#1179); sin esta fusión esas cartas perdían keywords que la
  propia base declara de forma estructurada.
- Pruebas: `test_c1117_*` (5) en `tests/test_lote_dracula_35.py`. L4 353/353
  (1370,6 s).

### Lote 35 — #1150, #1151 y #1153: «Puede atacar cuando entra en juego»

- Nueva keyword `Ataque al entrar` (`keywords.py`) a partir de la frase
  «Puede atacar cuando entra en juego». `PlayerState.puede_atacar` la acepta
  junto a Furia, pero `Game.es_ataque_al_entrar` la mantiene separada: no
  cuenta como Furia para efectos que la consultan.
- **#1150 Jaques de Molay:** al atacar, `buscar` 2 Talismanes en el Castillo
  rival y los envía al Cementerio rival.
- **#1151 Sir Galahad:** al hacer daño de combate, `descartar` 1 carta al azar
  de la mano rival (`al_azar: true`).
- **#1153 Guardia Real:** disparada de Fase Final con `historial` `fuente: true`
  y `max: 0`; si no atacó, se Destruye (`a: "controlador"`).
- Pruebas: `test_lote_dracula_36.py` (6). L4 354/354 (1358,5 s); se añadió
  `Ataque al entrar` a `REGLAS_IMPLEMENTADAS` de `test_keywords_exhaustivo`.


### Lote 36 - #1155, #1083, #1199, #1041, #1113 y #1180

- **#1155 Draig Ifang.** La condicion ?solo controlabas Aliados de raza
  Dragon? se evalua al disparar la salida, cuando la propia carta ya no esta en
  juego. Se cubren los dos casos conservadores con dos ramas excluyentes:
  `no_controlas` Aliados (la unica aliada era Draig, que es Dragon) o
  `solo_controlas_aliados` con `raza: dragon`. Si queda un Aliado que no es
  Dragon, no se busca nada. El robo del ETB es opcional.
- **#1083 Bistritz.** ?La primera carta de un Castillo? deja elegir Castillo
  propio o rival (`elegir_entre`). La conversion usa `poner_en_juego` desde el
  tope con `conversion: {a: aliado, fuerza: 4, sin_habilidad: true,
  habilidad: {keywords: [Furia]}}`: la caja de texto queda vacia y la keyword
  Furia se concede como sustitucion, igual que el patron ya admitido para
  ?cambia su habilidad por Furia?.
- **#1199 Baron Vordenburg.** ?Un Aliado que controles? se interpreta como el
  Aliado que elige el controlador; Baron mismo es candidato porque ya esta en
  juego al resolver el ETB. El Botar se parte en dos pasos (Fuerza del elegido
  y una por Arma) cuya suma es la cantidad pedida. La proteccion ?su ataque no
  puede ser cancelado? se modela como continua nueva `no_cancelar_ataque`; no
  se usa el estado temporal de #274 porque el texto no tiene duracion.
- **#1041 Abraham Van Helsing.** La respuesta `prevenir` declara la ranura
  `accion_prevenible` con `excluir_fuente: true`; es la primera carta que
  necesita distinguir ?otro Aliado? del propio Abraham. Se amplia el validador
  de ranuras para admitir el campo, ya consumido por
  `_candidatas_accion_prevenible`.
- **#1113 Keshalyi.** ?Cuando juegues un Talisman? se conecta al evento
  `jugada` con `cuando.tipos: [talisman]` y `veces_por_turno: 2` (no a
  `talisman_resuelto`, que seria al resolver el efecto). En la Fase Final,
  ?si jugaste otro Aliado? se resuelve en dos ramas: si Keshalyi no se jugo
  este turno basta un Aliado jugado; si se jugo este turno hacen falta dos.
- **#1180 Rugiaevit.** El oponente elige la carta con `quien_elige: rival`;
  `control_si_hasta: 1` con `n: 1` expresa que el controlador de Rugiaevit
  gana el control de la carta convertida. La activada desde el Cementerio usa
  el coste `destruir` con `filtro: totem`.
- **Motor: `elegir_entre`.** Al reanudar la opcion elegida, el parametro
  interno `elige` ya no se propaga al programa de la opcion. Antes rompia los
  verbos estrictos (`poner_en_juego` lo rechazaba como parametro desconocido)
  y podia confundir a un `hasta` anidado. Es una correccion de alcance general,
  cubierta por las pruebas de #1083.
- Pruebas: `tests/test_lote_dracula_37.py` (29). L3 354/354 (344,2 s).


### Lote 37 - #1038, #1051, #1036, #1205, #1010 y #1100

- **#1038 Angel Barachiel.** La reduccion de coste exige un Totem de coste 1 o
  mas (`filtro: {tipo: totem_coste_1_o_mas}`) y ningun Aliado. El ETB elige
  Castillo propio o rival y usa `poner_en_juego` desde el tope con
  `conversion: {a: oro, sin_habilidad: true, zona: oro_pagado}`: la carta entra
  ya convertida en el Oro Pagado del controlador, sin ETB propio.
- **#1051 Pricolici.** El ETB es opcional mediante una ranura con `minimo: 0`
  (puede jugar cero Aliados). El Cementerio oponente se silencia con una
  continua `cartas_oponentes` + `zonas: [cementerio]` + efecto `silencia`
  (mismo patron que #1198 La Catrina); la prohibicion de Barajar es una
  restriccion `ser_barajado` con `objetivo_zona: cementerio` y `alcance:
  oponente`.
- **#1036 Dr. Jack Seward.** ?Controlas Armas o jugaste Armas en tu turno
  anterior? se declara con la condicion existente `alguna`. El ETB aplica
  `perder_habilidad` y `destruir` en masa a los Aliados oponentes. La activada
  usa dos opciones: Oro restringido a Armas o `repartir` 4 cartas de los
  Cementerios y robar una.
- **#1205 Castillo de Karnstein.** El observador `entrada` no dispara por la
  propia entrada; se anade un `etb` con la MISMA `clave` para que ambas vias
  compartan el contador de ?una vez por turno?. ?Destierra hasta una carta que
  no sea Oro? no limita a las propias, asi que se declara `a: ambos`. La
  activada de Anular exige la condicion `turno_propio` y usa el patron ya
  probado de `respuesta: anular` + `jugada_en_curso`.
- **#1010 Alucard.** La primera activada tiene dos opciones: cinco cartas del
  tope rival o hasta dos cartas en juego con `suma_coste_max: 3` (`minimo: 0`).
  La segunda reutiliza el patron de #0008 Lucifer: objetivo en `destierro` de
  `rival` con `jugable.reduccion_coste` y `jugar` con la misma reduccion, minimo
  1.
- **#1100 Mortaja.** La resolucion es `barajar_todas` con filtro Aliado. La
  activada desde la Mano sube primero hasta dos cartas y despues mueve la
  propia Mortaja al fondo: si la fuente sale de la Mano antes, el motor corta el
  resto del programa. El estado final es el que pide el texto (Mortaja al fondo
  y las cartas elegidas en la Mano) y no hay disparadas entre ambos pasos.
- Sin cambios en `myl/engine/*`: el lote usa primitivas existentes. Pruebas:
  `tests/test_lote_dracula_38.py` (26). L3 355/355.


### Lote 38 - #1105, #1236, #1192, #1171, #1080 y #1124

- **#1105 Templo Gotico.** El ETB usa `modos_declaracion`: el modo que no
  declara objetivos omite la clave `objetivos_declaracion` (una lista vacia es
  rechazada por el validador). El modo ?Baraja hasta dos? captura hasta dos
  cartas del Cementerio propio con `suma_coste_max: 4` y las baraja por `ref`;
  el modo ?busca dos? no declara ranuras. La activada usa una cantidad
  `conteo` de Oros propios y `barajar ... de: cualquiera`.
- **#1236 Frederick Ransom.** Nueva condicion `aliados_no_mas_que`: compara
  Aliados en juego por control y se cumple con cero en ambos lados. La carta
  se convierte al entrar en Aliado de Fuerza 2 sin habilidad con la keyword
  `Ataque al entrar`; se reutiliza la clave concedible admitida en el lote 35.
- **#1192 Upir.** El paso `botar` no admite el marcador `registro` de otros
  verbos: se abre y cierra `registro_pasos` alrededor. `resultado_paso` admite
  ahora un `filtro` de carta (aqui `aliado`) sobre los movimientos
  registrados. El aura de Exhumar usa `filtro: {tipo: con_exhumar}`.
- **#1171 Mala Flecha.** `resolucion_talisman` con dos modos mixtos (uno de
  respuesta `anular` y uno normal de mirar/descartar), patron ya admitido por
  #0199. Se anade `quien_elige` a `descartar` (`controlador`/`destinatario`)
  para que el jugador del Talisman elija la carta de la mano rival.
- **#1080 Kukri.** Se anade `quien_elige` a `barajar` (`controlador`/`dueno`):
  el due?o de la mano rival elige la carta. La eleccion conserva
  `jugador_programa` del controlador para que la reanudacion no cambie el
  jugador del efecto (sin esto, el ?si es el turno oponente? se evaluaba desde
  el rival y el robo salia de su Castillo). El ETB usa `si`/`si_no` con
  `turno_propio`.
- **#1124 Vieja Snaphance.** Nueva duracion `dos_turnos` para
  `perder_habilidad`: se guarda `EXP_TURNO_ORDINAL` con
  `hasta_turno = turno + 1`. **Semantica confirmada por el usuario
  (2026-11-21):** ?por este turno y el proximo? significa el turno global
  actual y el siguiente turno global; si se concede en tu turno, el segundo es
  el turno del rival, y vence al final de ese turno. NO son dos turnos propios.
  Para ?hasta tu proximo turno? se usa `proximo_turno` (vence al comenzar tu
  siguiente turno); para ?este turno y tu proximo turno? haria falta otra
  duracion que saltase el turno rival, que `dos_turnos` no representa.
  ?No cuenta para el Limite de Armas? se modela con `peso_armas: 0` y
  `ambito: fuente`; el portador recibe +1 de Fuerza y la restriccion
  `cambiar_control` con objetivo `portador`.
- Pruebas: `tests/test_lote_dracula_39.py` (23). L3 356/356 (315,5 s).


### Lote 39 - #1032, #1221 y #1079

- **#1032 Estaca y Martillo.** Se amplia `fuente_bloqueada` con el modo
  `aliado_oponente`: la restriccion `ser_afectado` del portador solo bloquea
  efectos cuya FUENTE sea un Aliado controlado por el rival; no bloquea
  Aliados propios ni Talismanes. La carta usa `momentos_jugar:
  [cualquier_fase, guerra]` y una activada con dos opciones (barajar un Aliado
  de coste 2 o menos o buscar una carta no Talisman).
- **#1221 Baston de la Bestia.** `carta_en_zona` admite `negar: true` para ?si
  no tienes Oros en tu Reserva? (mira solo la Reserva, no el Oro Pagado ni el
  Oro virtual). Se anade `cancelar_ataque` a los verbos que aceptan una
  referencia de objetivo del Paso A. La activada de Guerra tiene dos opciones:
  cancelar el ataque del Aliado elegido o dar +1 a hasta tres Aliados.
- **#1079 Miedo en Whitby.** Se anaden las formulas `coste_max_mostradas` y
  `coste_min_mostradas`, que leen `game._referencia_mostradas` y consideran
  solo Aliados. Se anade la condicion `mostradas_cumplen`
  (`filtro`, `n`, `distinto`) para no Botar ni Robar si `mostrar` no consiguio
  dos Aliados de distinto coste: `mostrar` devuelve las cartas al Castillo,
  pero la referencia permite comprobar el grupo.
- Incidencia corregida antes de L3: el import local de `CardType` dentro de
  `_resolver_cantidad_dinamica` convertia el nombre en local y rompia formulas
  anteriores (`coste_carta`). Se uso un alias local (`_CardTypeMaxMin`). La
  primera L3 fallo por eso (341/357); la segunda quedo 357/357.
- Pruebas: `tests/test_lote_dracula_40.py` (12). L3 357/357 (321,6 s).


### Lote 40 - #1044 y #1106

- **#1044 Prisionero de Dracula.** La conversion y el cambio de control se
  hacen en UN SOLO paso `convertir` con `control_si_hasta: 1`: separar
  `convertir` y `ganar_control` no funciona porque el objetivo cambia de zona
  (Defensa -> Apoyo) y la referencia del Paso A deja de ser vigente. Se anade
  `control_si_hasta` a las claves admitidas de `convertir` con referencia y se
  pasa a `_convertir_cartas`.
- **Restricciones por dueno y por zona.** `Restriccion` admite `propietario`
  (`propio`/`rival`) y `objetivo_zona: "todas"`. `propietario` compara el
  `owner` de la carta alcanzada con el controlador de la fuente; asi «las
  cartas sin habilidad de las que seas dueno» no protege cartas ajenas aunque
  las controles. `todas` permite que la restriccion alcance cartas fuera de
  juego en cualquier zona.
- **#1106 Isla de Poveglia.** «Bota tres para jugarlo desde tu Cementerio
  pagando su coste» se modela como activada con `zona: cementerio`, coste
  `botar 3` y `jugar` con `origen: cementerio` y `carta: fuente`; el coste
  impreso se paga por la via normal. Al entrar o salir, el tope del Castillo
  elegido se convierte en Aliado de Fuerza 2 sin habilidad; la conversion a
  Aliado lo coloca en la Linea de Defensa (no en Apoyo).
- Pruebas: `tests/test_lote_dracula_41.py` (9). L3 358/358 (320,7 s).


### Lote 41 - #1065 y #1090

- **Continua `permite_jugar`.** `Aura.permite_jugar` guarda ventanas extra para
  jugar un tipo de carta desde la Mano. El efecto usa
  `{"tipo": "permite_jugar", "carta_tipo": "aliado|arma|...", "ventana":
  "guerra|bloqueo_defensor|fase_final_propia|fase_final_oponente"}`. Se usa
  `carta_tipo` como clave separada para no duplicar la clave `tipo` del efecto.
- **#1065 Viajero Jonathan Harker.** La continua concede a los Aliados la
  ventana `bloqueo_defensor`; `_momentos_jugar_de` la suma a las del texto y
  `_acciones_jugar` la aplica al defensor. El Arma de la Vigilia se juega con
  `jugar` y `reduccion_coste` 1/minimo 0. Furia es impresa.
- **#1090 Sir Peter Hawkins.** La continua concede a las Armas la ventana
  `guerra`; el ETB elige entre robar dos y descartar una, o buscar un Arma del
  Castillo. Furia es impresa.
- Pruebas: `tests/test_lote_dracula_42.py` (9). L3 359/359 (359,0 s).


### Lote 42 - #1052 Blajini

- **«Un jugador Bota tres cartas» (AMB-199).** Criterio aportado por el
  especialista, no ruling oficial: el controlador elige entre propio y rival
  con `elegir_entre`; el jugador elegido Bota tres de SU Castillo. Fundamento:
  el texto no dice «cada jugador» (#1053) ni «tu oponente» (#1181); el DAR
  incluye a los jugadores entre los elementos elegibles y AMB-052/071/118 ya
  resuelven «un jugador»/«un Castillo» como elección propio/rival. Se aplica el
  mismo criterio a #1035 y #1235 cuando se implementen.
- **Entrada desde el Cementerio.** La cláusula «Roba dos y Descarta hasta una»
  exige `fuente_entro_desde` con `zonas: ["cementerio"]`: entrar desde la Mano
  no la dispara.
- **«Descarta hasta una».** Se usa `descartar` con `hasta: true` (idioma ya
  usado por #0259 Golpe Solar) en lugar de `op: hasta`, que abre una elección
  de cantidad adicional.
- **«Sube una carta que no sea Talismán».** `subir` con
  `origen: ["cementerio"]`, `filtro: "no_talisman"` y `a: "propio"`. Si el
  Cementerio solo tiene Talismanes, no se mueve nada.
- Pruebas: `tests/test_lote_dracula_43.py` (7). Sin cambios de motor; L3
  360/360.


### Lote 43 - #1011 y #1210

- **#1011 Jonathan Harker.** La primera activada usa el coste `barajar` con
  `solo_en_juego: true` y filtro `arma_coste_1_o_mas`; el efecto `jugar`
  admite `origen: ["mano", "cementerio"]` con `reduccion_coste` 1/mínimo 0.
  La segunda activada usa `destruir` un Aliado propio como coste y dos
  opciones con `respuesta: {categoria: "anular"}` (Arma o Tótem).
- **«Un Aliado que controles» incluye a la propia fuente.** El coste puede
  destruir a Jonathan Harker. Es la lectura literal; no se añade una exclusión
  que el texto no dice.
- **Activada sin objetivo del efecto.** Si no hay Arma en Mano/Cementerio, la
  activada sigue siendo legal porque el coste es pagable; el verbo `jugar`
  registra `jugar_sin_candidatas` y no pone nada en juego (DAR 7.1: se exige
  poder pagar el coste, no que el efecto tenga objetivo).
- **#1210 Daga Ritual.** El aura del portador concede Fuerza, Furia y
  `dano_combate` con destino Destierro. La disparada de `dano_combate` es
  obligatoria (el texto no dice «puedes») y elige entre Oro del Destierro rival
  a Oro Pagado o buscar Aliado + Arma del Castillo. El evento `dano_combate`
  incluye las Armas del portador, así que la Daga ve el daño de su Aliado.
- Pruebas: `tests/test_lote_dracula_44.py` (17). Sin cambios de motor.


### Lote 43 - analisis de #1005/#1024 (no implementadas)

- Dictamen aportado por el especialista, no ruling oficial: ?en la Fase Final
  puedes subirlo? se refiere al Aliado concreto jugado por esa misma habilidad
  (confianza alta), no a cualquier Aliado de coste 1 que controles. Si no se
  jugo ninguno, la devolucion no hace nada.
- ?En la Fase Final? no dice ?tu?: es la Fase Final del turno en que se activo
  (puede ser la del rival si se activo en su Guerra), no necesariamente la
  propia.
- Bloqueo tecnico: `jugar` desde la Mano elige la carta al resolver y no la
  declara en el Paso A, asi que hoy no puede ligarse un `retardar`/`subir` a esa
  copia con las primitivas existentes. #1005 y #1024 permanecen pendientes.


### Lote 44 - #1240, #1067 y #1060

- **Bloquear Aliados Imbloqueables.** Se modela como una continua con
  `bloquea_imbloqueables`, consultada en `_validar_bloqueo`, en la oferta de
  bloqueos y en el bloqueo forzado. No se crea una keyword impresa: #1067 la
  tiene como habilidad y #1240 la concede a sus Aliados bajo condición.
- **«Deben atacar si pueden».** Se modela como continua con `debe_atacar` y se
  suma en `Game.atacantes_obligados` al estado temporal del mismo nombre. Solo
  muerde en el turno del controlador, y `atacantes_posibles` ya excluye a quien
  no puede atacar (recién llegado sin Furia, «no puede atacar», etc.).
- **#1240 «si no tienes Oros en tu Reserva».** La propia Espada es un Oro en la
  Reserva; se aplica `carta_en_zona` con `negar` y `excluir_fuente` para no
  contarse a sí misma. Es el mismo criterio que necesita #1221 Bastón de la
  Bestia, cuya condición era inerte: se corrige su JSON y su prueba.
- **#1060 «Roba una y Baraja hasta una».** El `hasta` de `barajar` con
  `objetivo: "mano"` abre una elección de cantidad 0/1 y luego la carta; se
  prueba el límite 0 y el 1.
- Sin dictamen interpretativo pendiente: las tres cartas respetan el texto
  literal con las primitivas anteriores.


### Lote 45 - #1111, #1056, #1125 y #1093

- **«Sólo puede ponerse en juego si se pagó su coste impreso».** Se reutiliza
  `solo_coste_impreso` y se amplía su consumo: veta jugar gratis por efecto,
  ignora reducciones (propias, continuas y de efecto) y bloquea la entrada
  directa por `poner_en_juego` y por `mostrar` con destino `juego`. Los aumentos
  y costes adicionales siguen aplicándose. Es la lectura literal: el coste
  impreso se paga entero; no se prohíbe la carta, se prohíbe entrar sin pagarlo.
- **#1056 «convierte un Oro ... y gana su control».** `convertir` con
  `control_si_hasta: 1` (precedente #1044) convierte exactamente un Oro y gana
  su control de forma permanente; el Oro conserva su zona y queda sin
  habilidad. Si no hay Oro, el ETB opcional no hace nada.
- **#1125 «los Aliados de coste 1 o menos no disparan sus habilidades al
  entrar».** Restricción `prohibe: "disparar"`, `solo_evento: "etb"`,
  `alcance: "ambos"` y `filtro: {coste_max: 1}`; sin alcance expreso se aplica
  a los Aliados de ambos jugadores (AMB-008).
- **#1093 «cuando esta u otra carta de coste 1 o más entre en juego».** Se usa
  el observador `entrada` con `cuando.filtro: "coste_1_o_mas"` (precedente
  #1205), `frecuencia_entrada: "por_carta"` y `una_vez_por_turno`. El propio
  Zâna dispara su entrada (comprobado). La opcionalidad cubre la habilidad
  completa; dentro, el robo y el barajado de manos son obligatorios y el
  barajado del Cementerio es «hasta dos».
- **#1119 No Más Magia** queda pendiente: la restricción «sólo desde tu mano»
  es por jugador y el recargo permanente desde el Destierro no existe.


### Lote 46 - #1127 Craneo de Cristal

- **«Si no pusiste Oros en juego este turno».** Se evalua con `historial` de
  `entrada` de tipo `oro` y `max: 0` (precedente #0176 Tesoro de Bandido). La
  entrada del propio Craneo cuenta si se jugo ese turno, como dice el texto.
- **«Un Oro de tu mano o Cementerio».** Si solo hay Oro en una zona se usa esa;
  si hay en ambas, `elegir_entre` lo pregunta; si no hay, no se mueve nada. No
  se sustituye por azar ni se elige una zona vacia automaticamente.
- **«Entra en juego sin habilidad hasta tu proximo turno».** `conversion` a Oro
  con `sin_habilidad: true` y `duracion: "proximo_turno"`.
- **«Tu oponente debe atacar» y «los Aliados en juego pierden 1».** Continuas
  `aliados_oponentes` + `debe_atacar` y `aliados_todos` + Fuerza −1.
- Pruebas: `tests/test_lote_dracula_47.py` (8). Sin cambios de motor.


### Lote 47 - #1095 Valerious

- **«Si pagaste su coste» (`fuente_pago_coste`).** Criterio conservador: se
  exige un evento `coste_pagado` de la propia copia en el turno actual y que no
  este marcada como `jugada_sin_coste_impreso`. Asi una entrada directa por
  efecto (que no paga coste) no cumple la condicion; una jugada con reduccion
  si la cumple, porque paga un coste. El evento se registra antes de la entrada
  en juego, por lo que la condicion ya es visible al resolver el ETB.
- **Disparada desde Mano o en juego.** `desde_zonas: ["Mano"]` habilita la
  carta fuera de juego; las cartas en juego siguen disparando por la via
  ordinaria. El coste `desterrar: fuente` mueve la copia desde cualquiera de
  las dos zonas.
- **«Un Aliado oponente debe atacar».** `objetivos_declaracion` elige un
  Aliado oponente y `conceder_estado` le da `debe_atacar` por el turno. Sin
  Aliado legal, la disparada no se ofrece.
- Pruebas: `tests/test_lote_dracula_48.py` (8).


### Lote 48 - #1102 Hija del Caos

- **«Baraja tu Castillo».** Se añade el verbo `barajar_castillo` (reordena sin
  mover cartas). Es distinto de `barajar`, que mueve cartas de una zona al
  Castillo.
- **«Muestra la primera carta y ponla en tu mano».** `mostrar` con `n: 1`,
  destino Mano, `deja_referencia` y `deja_referencia_conjunto`. La rama de
  Castillo ahora fija `_referencia_mostrada` igual que la de Mano, para que
  `coste_mostrada` funcione.
- **«Si es un Oro, ponlo en tu Oro Pagado».** `poner_en_oro_pagado` con
  `desde: "mostradas"` limita las candidatas a la referencia del `mostrar`
  anterior, ya en la Mano; mueve exactamente esa carta.
- **Coste ≤2 / ≥3.** `mostradas_cumplen` con `coste_2_o_menos` o
  `coste_3_o_mas`; las cantidades salen de `coste_mostrada`. Si es Oro, no se
  ejecutan las ramas de robo/ destierro.
- Pruebas: `tests/test_lote_dracula_49.py` (6).


### Lote 49 - #1123 Zweihander Brutal

- **«Afectarlo cuesta un Oro adicional mientras esté en la Línea de Ataque».**
  «Afectarlo» se refiere al portador (el Arma esta en la Linea de Apoyo y el
  texto habla de la Linea de Ataque). Se modela con un `recargo_afectar` cuyo
  alcance se limita al portador de la fuente (`solo_portador`) y a la zona
  `linea_ataque`. El portador se resuelve en cada consulta, de modo que el
  recargo sigue al Arma si cambia de portador y cesa al salir de esa zona.
- **Reduccion por Aliado.** `coste_propio` con
  `por_cada: {contar: "aliados_controlados"}` y minimo 1, igual que #0148.
- Pruebas: `tests/test_lote_dracula_50.py` (7).


### Lote 50 - #1040 Cochero de Sombras

- **«Y a qué Aliado bloquea» (criterio del especialista, no ruling oficial).**
  Se adopta la lectura amplia: el controlador del Cochero elige el Aliado
  oponente que bloquea y **cuál de sus Aliados atacantes declarados** es
  bloqueado, no necesariamente el Cochero. Fundamento: el contraste con #1063
  («para que lo bloquee») y con #1074 («a qué Aliados bloquean», donde no hay
  fuente atacante). Confianza media-alta (~75 %); la alternativa estrecha
  (~25 %) queda descartada por redundante.
- **Legalidad del bloqueo forzado.** Se mantienen todas las comprobaciones de
  `elegir_bloqueador`: el bloqueador debe poder bloquear y el atacante no debe
  estar ya bloqueado; si no, no se sustituye y se registra
  `bloqueo_forzado_omitido`.
- **«Cuando haga daño».** Se usa `dano_combate`, como en Gog, Beleth, Nimrod y
  Caos: es el único daño de un Aliado que el motor modela.
- **Modos.** `modos_declaracion` para no pagar «Barajar el Cochero» si el modo
  no tiene candidatas; el modo «jugar» exige una carta de coste 1 en Mano o
  Cementerio. Filtro nuevo `aliado_o_arma_coste_1`.
- Pruebas: `tests/test_lote_dracula_51.py` (7).


### Lote 51 - #1191 Ursitoare

- **«Una carta oponente de igual o menor coste».** Se modela con la nueva
  restricción de ranura `coste_no_mayor_que: "aliado"`: el coste impreso de la
  segunda carta no puede superar el del Aliado elegido. Se aplica al ofrecer
  candidatas, al declarar y al resolver; si no existe pareja legal, la
  habilidad no se ofrece.
- **Barajar la pareja.** `barajar` con `carta: {"ref": ...}` mueve cada carta a
  su propio Castillo; después se roba dos y cada jugador baraja una de su mano
  (`quien_elige: "dueno"`).
- **Opcionalidad.** El ETB es opcional; declinarlo no mueve cartas ni roba.
- Pruebas: `tests/test_lote_dracula_52.py` (7).


### Lote 52 - #1101 Hiemal (dados)

- **Dados deterministas.** El verbo `tirar_dados` usa `game.rng.dice`, guarda
  el ultimo resultado en `game._dados_ultimo` y lo registra. Las cantidades
  `dados_pares`/`dados_unos` y la condicion `dados_con_valor` leen ese
  resultado, de modo que cada rama del texto es verificable.
- **«Por cada resultado par, tu oponente Bota tres cartas».** `botar` con
  `n: {"tipo": "dados_pares", "por": 3}`.
- **«Si el resultado de uno o mas dados es 1».** Condicion
  `dados_con_valor` con `valor: 1`, `n: 1`; genera un Oro restringido a
  Aliados/Talismanes por el turno.
- **Inmunidad a Anular.** `inmunidades: ["anular"]` a nivel de carta (mecanismo
  ya usado por otros Talismanes).
- Pruebas: `tests/test_lote_dracula_53.py` (7), con RNG sustituido para fijar
  los dados.


### Lote 53 - #1043 Strigoi

- **«Destruye otra de tus cartas».** Se amplía `excluye_fuente` a los costes de
  Destruir (antes solo Desterrar): el pago no puede elegir la propia fuente.
  Con solo Strigoi en juego, la opcion de Destruir no se ofrece.
- **«Salga del juego por un efecto oponente».** Se usa `salida` con
  `cuando: {causante: "rival"}`; una salida causada por un efecto propio no
  dispara la habilidad (comprobado).
- **«Dos cartas de distinto nombre en un Castillo».** `buscar` con
  `distinto_nombre_entre_ellas`, `hasta: true` y eleccion propio/rival del
  Castillo. La pareja no puede repetir nombre.
- Pruebas: `tests/test_lote_dracula_54.py` (10).


### Lote 54 - #1087 Ajo Protector

- **«Baraja tu Castillo y Bota una carta; si esa carta tiene coste 1 o mas,
  Bota tantas como su coste».** `barajar_castillo` + `registro_pasos` alrededor
  de un `botar 1`; el registro permite medir el coste de la carta botada
  (`resultado_paso`, `medida: "coste"`) y repetir `botar` esa cantidad. Una
  carta de coste 0 no genera Botar adicional.
- **«Las cartas en tu Cementerio no pierden su habilidad».** Se amplía
  `_protegida_fuera_de_juego` para consultar restricciones activas con
  `prohibe: "perder_habilidad"` y `objetivo_zona` (Cementerio/Destierro), además
  de las declaraciones propias. La condición «si controlas Bestias, Dragones o
  Sombras» se evalua en la restriccion; la proteccion cesa al perder esas razas
  o al salir la fuente.
- Pruebas: `tests/test_lote_dracula_55.py` (9).


### Lote 55 - #1098 Toque Helado

- **«Pierde su habilidad y no puede atacar ni bloquear mientras este en
  juego».** La perdida de habilidad se modela con `convertir` a `mismo_tipo`
  con `sin_habilidad` y duracion `permanente` (se purga al cambiar de zona).
  «No puede atacar/bloquear» se modela con los nuevos estados `no_ataque` y
  `no_bloquea`, que NO dependen de la caja de texto: las keywords se anulan al
  perder la habilidad, el estado no.
- **«No se puede atacar hasta tu proximo turno».** Nuevo verbo
  `limitar_atacantes` con `n: 0`, `a: "ambos"` y duracion `proximo_turno`;
  vive en `state.limites_atacantes` y lo consulta `Game.limite_atacantes`.
- **«Elige hasta dos efectos».** Se modela con seis modos de Talisman (tres
  simples y las tres parejas); cada modo declara sus propios objetivos y
  programa. No se permite un modo con los tres efectos.
- Pruebas: `tests/test_lote_dracula_56.py` (8).


### Lote 56 - #1128 Nocturlabio de Llull

- **«Pon una carta de ahí en tu mano o paga un Oro para poner las tres».** El
  ETB se modela con cuatro modos: `oro`, `aliado` y `totem` (una carta de ese
  tipo va a la Mano y las otras dos quedan en el Castillo) y `todas`, que paga
  la propia carta (es un Oro) y mueve las tres a la Mano. El Castillo se baraja
  tras mostrar.
- **Coste de «todas».** `coste: {tipo: "accion", accion: "pagar", fuente: true}`
  paga el propio Nocturlabio, que acaba de entrar en la Reserva. Es la lectura
  de «paga un Oro» usando esta carta como el Oro pagado.
- Pruebas: `tests/test_lote_dracula_57.py` (6). Sin cambios de motor.

### Lote 58 - #1234 Niebla de Muerte

- **?Las cartas que sean puestas en el Cementerio este turno pierden su
  habilidad por el turno?.** Se reutiliza la regla temporal
  `sin_habilidad_en_cementerio` (creada para #070 Danel, AMB-110): vive en
  `state.cementerio_sin_habilidad`, alcanza a las copias que estan en un
  Cementerio durante el turno y caduca al cambiar de turno. Se anade el filtro
  comodin `cualquier_carta`, porque #1234 no limita el tipo. Igual que en #070,
  la primitiva no distingue por si sola el instante de entrada: silencia las
  copias presentes en el Cementerio durante ese turno.
- **?Destruye hasta una carta de coste 3 o menos?.** Se usa `destruir` con
  `hasta: true` y `a: "todos"`, siguiendo el mismo literal y la misma lectura
  que #0106 Cuarto Sello (?Destruye hasta una carta de coste 4 o menos?), que
  emplea `a: "todos"`. La carta puede ser propia o rival.
- **?Tu oponente Bota siete cartas de su Castillo?.** `botar` con `n: 7` y
  `a: "rival"`.
- **?Si es Descartada por un efecto oponente, puedes pagar un Oro para jugarla
  sin pagar su coste?.** Nueva metadata de disparador
  `requiere_fuente_controlador` (`propio`/`rival`), capturada junto a
  `fuente_controlador` en `disparar_descarte`. Solo dispara si la carta causal
  pertenece al rival de la copia descartada; un descarte causado por el propio
  jugador, por tamano de mano o sin carta causal no la activa. El coste
  declarado es `{tipo: "oro", n: 1}` y el programa paga con
  `pagar_coste_disparador` antes de `jugar` con `carta: "fuente"`,
  `origen: "cementerio"` y `sin_coste: true`.
- **Forma de la disparada.** El programa se declara como
  `op: "secuencia"` + `pasos` dentro del paso con `evento`; las claves anidadas
  tipo `programa` no son la forma que consume el coordinador de disparadas.
- Pruebas: `tests/test_lote_dracula_58.py` (11). Cambios de motor acotados a
  `filtros.py` (filtro comodin) y `game.py` (metadata y filtro del disparador).

### Lote 59 - #1070 Adivina Szgany

- **?Muestra ... hasta mostrar dos Totem de distinto nombre?.** `mostrar` con
  un requisito `n: 2`, `filtro: "totem"` y `distinto: "nombre"`; deja el
  conjunto mostrado como referencia y baraja el resto.
- **?Juega uno ... y Baraja el resto o pon los dos en tu mano?.** Dos modos de
  ETB. En `mano`, los dos Totems mostrados van a la Mano. En `jugar`, `buscar`
  con `de_mostradas: true` juega uno con `reduccion_coste: {cantidad: 1,
  minimo: 1}` y baraja el resto del Castillo.
- **Eleccion de cual se juega.** El motor antes auto-elegia las primeras
  `n` cartas mostradas. Se ajusta `buscar_castillo` para abrir la eleccion
  comun cuando `mostrar` dejo MAS cartas que `n` (y mantener el auto-consumo
  cuando dej? exactamente `n` o menos). Asi ?juega uno? lo elige el jugador y
  no el motor; #1226 Fortaleza Hoshi conserva su comportamiento (`n: 2` sobre
  dos mostradas).
- **?Puedes jugar Totem en Guerra de Talismanes?.** Continua con
  `permite_jugar`, `ventana: "guerra"` y `carta_tipo: "totem"` (mismo contrato
  que #1090 Hawkins para Armas).
- Pruebas: `tests/test_lote_dracula_59.py` (11). Cambio de motor acotado a
  `efectos.buscar_castillo`.

### Lote 60 - #1092 V?lva Apei

- **?Una vez por turno, si controlas dos o m?s T?tem?.** Activada con
  `una_vez_por_turno` y condici?n `controlas_al_menos {de: "totem", n: 2}`.
  V?lva es Aliado y no cuenta para su propia condici?n.
- **?convierte una carta de coste 2 o menos ... y gana su control?.** Dictamen
  del especialista (criterio interpretativo, no confirmaci?n oficial del DAR):
  el objetivo es cualquier carta EN JUEGO de cualquier jugador con coste
  efectivo <= 2; los Oros no son candidatos porque no tienen coste. Se usa
  `convertir` con `filtro: "coste_2_o_menos"`, `de: "cualquiera"`,
  `a: "totem"`, `sin_habilidad: true`, `duracion: "permanente"` y
  `control_si_hasta: 1`. La conversi?n reubica la carta en la L?nea de Apoyo de
  su nuevo controlador; el due?o no cambia.
- **?Cuando salga del juego, cada jugador recupera el control de las cartas de
  las que sea due?o que no sean Oro?.** Se ampl?a `ganar_control(todas=True)`
  con `filtro` y con resoluci?n del portador legal de las Armas. El programa de
  salida usa `{"todas": true, "de": "cualquiera", "a": "dueno",
  "filtro": "no_oro"}`. Los Oros robados permanecen bajo el control actual; las
  Armas vuelven al due?o solo si hay un Aliado legal que las porte.
- Pruebas: `tests/test_lote_dracula_60.py` (9). Cambio de motor acotado a
  `efectos.ganar_control` (filtro y portador en `todas`).

### Lote 61 - #1008 Dr. Van Helsing

- **?puedes jugar un T?tem de tu mano o Cementerio?.** Las ranuras de objetivo
  del motor no admiten zonas privadas (Mano), as? que el disparador se modela
  con dos modos: `mano` usa `jugar` con elecci?n privada al resolver;
  `cementerio` usa una ranura p?blica con `zonas: ["cementerio"]` y `jugar` por
  referencia. Cada modo lleva una condici?n `carta_en_zona` para no ofrecerse
  sin candidatas.
- **?reduciendo su coste en un Oro, hasta un m?nimo de 0 y no puede ser
  Anulado?.** `reduccion_coste: {cantidad: 1, minimo: 0}` en el modo y en el
  `jugar`; `no_anulable: true` fija la inmunidad de Anular en el Paso A.
- **?Cuando salga del juego, tu oponente Bota una carta por cada T?tem en
  juego y en tu Destierro?.** Dos `botar` con cantidad din?mica `conteo`: uno
  sobre `zona: "en_juego"` y otro sobre `zona: "destierro"`, ambos con
  `filtro: "totem"` y `a: "propio"`.
- **?No puede perder su habilidad ni ser Destruido?.** Restricciones
  `objetivo: "propia"` con `prohibe: "perder_habilidad"` y
  `prohibe: "ser_destruido"`.
- **Motor:** `efectos._calcular_conteo` acepta `zona` para Mano, Cementerio y
  Destierro (antes siempre contaba en juego); `game._VERBOS_REF_HABILIDAD`
  admite `no_anulable` en un `jugar` con referencia de objetivo.
- Pruebas: `tests/test_lote_dracula_61.py` (9).

### Lote 62 - #1184 Milena

- **?Si ya ten?a Furia, en vez de eso gana Imbloqueable?.** Dictamen del
  especialista (criterio interpretativo, no confirmaci?n oficial del DAR):
  ?ya ten?a Furia? incluye Furia impresa, temporal, de otra aura o de un Arma
  portada. Se mide sin la propia concesi?n de Milena y con las continuas
  anteriores en el orden de entrada (DAR 7.4: la primera en juego manda).
  Se a?ade el filtro de aura `furia_ajena` (`true`/`false`) y el contexto
  temporal `_furia_ajena_orden` en `auras_que_afectan`, que descarta la propia
  aura y las posteriores antes de evaluar su filtro. Dos Milenas se resuelven
  por orden: la primera concede Furia y la segunda Imbloqueable.
- **Dos auras complementarias.** `portando_arma` + `furia_ajena: false` ?
  Furia; `portando_arma` + `furia_ajena: true` ? Imbloqueable.
- **Activada.** Una vez por turno, `jugar` un Arma de Mano o Cementerio con
  `reduccion_coste: {cantidad: 1, minimo: 0}`. Se reutiliza el patr?n de
  #1011 (origen lista), sin modos.
- **Fixtures.** Si una copia no pas? por la entrada de juego y no tiene
  `orden_entrada`, el filtro usa el UID como orden de creaci?n; en partidas
  reales manda `orden_entrada`.
- Pruebas: `tests/test_lote_dracula_62.py` (10).

### Lote 63 - #1062 Los Szgany y #1114 Ghul Leal

- **?cuando un Aliado que controles salga del juego?.** Se a?ade el evento
  observador `salida_aliado` y se despacha desde `_preparar_salidas_lote` a las
  cartas EN JUEGO, incluida la propia carta que sale (?este u otro de tus
  Aliados?). El filtro `cuando` admite `jugador` (`propio`/`rival`),
  `tipos` (`aliado`, etc.) y `excluir_fuente`. Participa del mismo coordinador
  APNAP que el resto de disparadas y admite `una_vez_por_turno` /
  `veces_por_turno`.
- **#1062 Los Szgany.** Furia impresa; al atacar, dos objetivos
  (`bloqueador` rival en Defensa y `atacante` propio en Ataque) y
  `elegir_bloqueador` con ambos; salida de Aliado propio una vez por turno que
  hace Botar 3 al oponente.
- **#1114 Ghul Leal.** Furia impresa; salida de Aliado propio hasta tres veces
  por turno que hace Botar 1; restricciones `ser_convertido` y `ganar_control`
  sobre tus Aliados con `con_furia`.
- **#1006/#1025 Vlad el Empalador.** Permanecen pendientes: falta dictamen
  sobre la zona de ?Baraja hasta una carta de coste 3 o menos? (el texto no la
  especifica) y sobre ?una vez en tu turno?. Se registra el bloqueo preciso.
- Pruebas: `tests/test_lote_dracula_63.py` (12).

### Lote 64 - #1006/#1025 Vlad el Empalador

- **Dictamen adoptado por el usuario (2026-11-22).** Se registra como criterio
  interpretativo aportado por el usuario, NO como confirmaci?n arbitral
  definitiva. Fundamento citado: DAR de Furia Extendido (julio 2024): si un
  efecto no especifica zonas, alcanza solo a cartas en el campo de batalla.
  1. **Zona de Barajar:** campo de batalla, propia o rival.
  2. **Frecuencia:** una vez por turno, exclusivamente durante el turno propio.
  3. **Salida de Vlad:** su propia salida dispara la habilidad.
  4. **Barajado opcional:** ?hasta una carta? permite cero; el oponente Bota
     tres igualmente.
- **Implementaci?n.** ETB y ataque usan `mostrar` + `buscar de_mostradas` para
  jugar gratis un Aliado de coste 1. La salida usa `salida_aliado` con
  `cuando: {jugador: propio, tipos: [aliado]}`, `condiciones: [turno_propio]`,
  `una_vez_por_turno` y `barajar` con `objetivo: "en_juego"`,
  `controlador: "cualquiera"`, `hasta: true` y filtro `coste_3_o_menos`;
  despu?s `botar 3` al rival. La primitiva `_barajar_en_juego` ya documentaba
  exactamente ese caso (?Baraja hasta una carta de coste 3 o menos?) y admite
  cero cartas sin impedir el resto del programa.
- **#1025** es la reimpresi?n: mismo programa con claves propias y pruebas
  espec?ficas.
- Pruebas: `tests/test_lote_dracula_64.py` (11).

### Lote 65 - #1119 No M?s Magia y #1183 Zhong Kui

- **Dictamen del especialista (criterio interpretativo, no confirmaci?n
  oficial).** Las condiciones de una misma cl?usula son alternativas OR y suman
  **+1 una sola vez**; dos fuentes distintas s? se acumulan (CP-070). Un
  Talism?n jugado sin pagar cuesta +1, no +2. ?Coste 0? se toma como coste
  impreso 0: una reducci?n B1 que deje el coste en 0 **no** convierte la carta
  en ?de coste 0? (CP-088); si la carta es Talism?n o se juega sin pagar, s?
  recibe el recargo.
- **#1119.** `condicion_jugar: fuente_en_zona ["mano"]` y
  `solo_coste_impreso`; `destino_final: "destierro"`; al resolver crea un
  recargo `permanente`, `ambito: "ambos"`, `jugada:
  "talisman_o_sin_pagar_coste"`. Alcanza a ambos jugadores y sobrevive al
  destierro de la propia carta.
- **#1183.** El ETB aplica primero el recargo (`proximo_turno_propio`,
  `ambito: "ambos"`, `jugada:
  "sin_pagar_coste_o_coste_0_o_talisman"`) y despu?s busca y juega un Arma o
  T?tem con `-1 Oro` (m?nimo 0). El recargo alcanza tambi?n a la carta buscada
  si es de coste 0 o Talism?n, y caduca al comenzar el pr?ximo turno propio.
- **Motor.** `modificar_coste` admite `duracion` `turno`,
  `proximo_turno_propio` y `permanente`, y el predicado `jugada`;
  `_coste_adicional_temporal` respeta vencimiento y predicado;
  `coste_adicional_total` propaga `sin_pagar_coste`. Solo afecta a ?jugar?,
  tambi?n a las jugadas gratuitas por efecto; no a `poner_en_juego`.
- Pruebas: `tests/test_lote_dracula_65.py` (13).

### Lote 66 - #1050 Lobos de los C?rpatos

- **?Descartar o Destruir una carta que controles?.** Se reutiliza el patr?n
  probado de #1188 Bayou St. John: dos modos de ETB con coste `descartar` o
  `destruir`. El coste `destruir` lleva `excluye_fuente: true` para que Lobos
  no se destruya a s? mismo. El `descartar` se resuelve por la v?a com?n de la
  Mano, igual que en #1188.
- **?Roba dos cartas y este Aliado gana 1 de Fuerza permanentemente?.** Tras
  pagar el coste, `robar 2` y `modificar_fuerza` con `carta: "fuente"`,
  `duracion: "permanente"`.
- **?Los jugadores s?lo pueden Barajar hasta tres cartas de los Cementerios por
  turno?.** Nueva restricci?n de jugador `limite_barajadas_cementerio`
  (`alcance: ambos`, `n: 3`) y contador
  `PlayerState.barajadas_cementerio_este_turno`, que se reinicia al comenzar el
  turno de cada jugador. `barajar` con origen Cementerio recorta `n` al cupo
  restante y `_barajar_al_dueno` vuelve a comprobarlo como red de seguridad.
  Solo cuenta el origen Cementerio; Barajar desde Destierro, Mano, Castillo o
  cartas en juego no consume el cupo.
- Pruebas: `tests/test_lote_dracula_66.py` (9).

### Lote 67 - #1037 White Worm

- **Dictamen del especialista (criterio interpretativo).** ?Una carta que no
  sea Oro? = cualquier carta EN JUEGO de cualquier jugador, no solo propia; el
  destino ?tu Oro Pagado? implica ganar su control. El coste se mide ANTES de
  convertir. Las dos habilidades son contadores separados. El segundo efecto
  reparte un ?nico presupuesto 0-3 entre Barajar y/o Destierro de los dos
  Cementerios, y Roba una aunque se elijan cero.
- **Implementaci?n.** Primera activada: objetivo `de: "cualquiera"` con filtro
  `no_oro`; `convertir` a Oro sin habilidad, `zona: "oro_pagado"` y
  `control_si_hasta: 1`. La condici?n de coste 3+ se mide con
  `registro_pasos` + `resultado_paso` `medida: "coste_impreso"` (coste impreso
  antes de convertir; decisi?n conservadora, documentada frente al coste en
  juego con modificadores continuos). Si se cumple, `barajar` un Oro propio.
  Segunda activada: `repartir` n=3 sobre Cementerios con verbos Barajar y
  Desterrar, despu?s `robar 1`.
- **Motivo del motor.** Se a?ade `medida: "coste_impreso"` a `resultado_paso` y
  a la cantidad din?mica: tras convertir, la carta ya es un Oro y su coste
  efectivo es `None`, pero el `def_id` conserva el impreso. No se usan
  referencias dentro de `si` (el validador las rechaza).
- **#1046 Sombra Et?rea** queda pendiente con bloqueo preciso: exige una
  restricci?n global temporal por nombre para ?no se pueden utilizar
  habilidades? y un filtro `tipo_nombrado` para `mostrar`; `nombrar` con
  silencio no es equivalente (silencia disparadas/continuas y no caduca igual).
- Pruebas: `tests/test_lote_dracula_67.py` (9).

### Lote 68 - #1046 Sombra Et?rea

- **Dictamen del especialista (criterio interpretativo).** ?No se pueden
  utilizar habilidades? alcanza solo a las habilidades **activadas**, no a las
  disparadas ni a las continuas. No sirve `nombrar` con `efecto="silencio"`
  porque silencia toda la caja y en todas las zonas. Se a?ade
  `nombrar(prohibe_activar=True)`, que registra una regla GLOBAL temporal en
  `GameState.activaciones_prohibidas_por_nombre` (nombre EFECTIVO, ambos
  jugadores, `hasta_turno`), consultada en `_evaluar_activacion`.
- **?una carta del mismo tipo que la carta nombrada?.** El nombre se elige
  antes de mostrar. Se a?ade el filtro de `mostrar` `tipo_nombrado`: lee el
  nombre dejado por `nombrar` en la resoluci?n en curso, exige que ese nombre
  tenga un ?nico tipo en la base y compara el tipo del candidato. Si no hay
  nombre o hay reimpresiones de tipos distintos, falla cerrado.
- **Carta.** `momentos_jugar: ["cualquier_fase"]`; resoluci?n: `nombrar` con
  `duracion: "turno"` y `prohibe_activar`, luego `mostrar` n=1 desde tu
  Castillo con `filtro: "tipo_nombrado"`, destino Mano y barajar el resto.
- Pruebas: `tests/test_lote_dracula_68.py` (8). Se registra tambi?n
  `test_lote_dracula_67.py` en `run_all.py` (hab?a quedado fuera del runner).

### Lote 69 - #1235 Cr?neos Vivos

- **?un jugador muestra ... hasta mostrar dos cartas de distinto tipo?.** El
  controlador elige Castillo propio o rival (`elegir_entre`). `mostrar` admite
  ahora `distinto: "tipo"`: mientras une el grupo, descarta una carta si ya hay
  otra del mismo tipo elegida. Las dos cartas van al Destierro de su due?o y el
  resto del Castillo se baraja. Si solo hay un tipo, se Destierra una y el
  efecto resuelve en la medida de lo posible.
- **?Puedes pagarlo y convertirlo en un Oro sin habilidad?.** Activada desde la
  Reserva con coste `pagar` la propia carta (`fuente: true`), despu?s
  `convertir` la fuente a Oro sin habilidad. La carta queda en el Oro Pagado y
  pierde sus habilidades.
- **?que tu oponente Bote tantas cartas como cartas de distinto tipo haya en
  los Destierros?.** `botar` con cantidad `conteo_distintos` (`por: "tipo"`,
  `zona: "destierro"`, `a: "ambos"`), por lo que cuenta los dos Destierros.
- **#1012 Locura de Renfield** sigue pendiente con bloqueo preciso: requiere
  ampliar `mirar` con destino Destierro y reparto libre por carta; adem?s falta
  fijar si ?su ?ltimo turno? incluye el turno rival en curso.
- Pruebas: `tests/test_lote_dracula_69.py` (7).

### Lote 70 - #1218 Vampiro Eterno

- **?Bota la mitad de su Castillo, redondeado hacia arriba?.** Se ampl?a
  `conteo` para aceptar `zona: "castillo"` y los campos `dividir` y
  `redondeo: "arriba"`. La cantidad se calcula como
  `(cartas + divisor - 1) // divisor`.
- **?Si Bota menos de diez cartas, genera un Oro por el turno?.** El Botar se
  envuelve en `registro_pasos`; `resultado_paso` gana `sin_movimientos` para
  que el caso de cero cartas Botadas tambi?n cumpla la comparaci?n (sin esa
  opci?n fallaba cerrado y no generaba Oro con el Castillo vac?o).
- **Resto.** `solo_coste_impreso: true`, `inmunidades: ["anular"]`, Exhumar
  impreso. ??nica? es una regla de construcci?n de mazo y no se modela como
  l?mite de juego, igual que en las dem?s cartas ?nicas.
- Pruebas: `tests/test_lote_dracula_70.py` (6).

### Lote 71 - #1227 Mu?eco Vud?

- **?puedes pagarlo?.** Se interpreta como pagar la propia carta (Oro) desde
  la Reserva al Oro Pagado, con `coste: {"tipo":"accion","accion":"pagar",
  "fuente":true}`. Es el mismo criterio de #1235 Cr?neos Vivos y #1138 Legi?n
  de Honor. Al quedar en el Oro Pagado no vuelve a ofrecerse hasta que regrese
  a la Reserva, por lo que no se declara `una_vez_por_turno` en esa habilidad.
- **?mirar la mano de tu oponente?.** Es informaci?n privada del controlador:
  `mirar` con `zona: "mano"`, `de: "rival"`, `todas: true`, registrada con
  `publica: false` y destinatarios `[controlador]`.
- **?Elige un Talism?n o T?tem de ah? y Bar?jalo?.** Se usa
  `barajar` con `objetivo: "mano_rival"` y el nuevo filtro
  `talisman_o_totem` (uni?n de tipos) y `revelar_seleccion_filtrada: false`
  para que la carta barajada y la Mano no se publiquen (precedente de El
  Abismo). La carta va al Castillo de su due?o (el rival) y ese Castillo se
  baraja. Sin candidatas, la habilidad puede activarse solo para mirar y no se
  revela la Mano.
- **?Esta habilidad no puede ser cancelada ni prevenida?.** Se declara
  `inmunidades: ["cancelar", "prevenir"]` en la propia activada, que el motor
  fija en el marco desde el Paso A.
- **?un Aliado gana 2 de Fuerza permanentemente?.** Activada separada, en tu
  Vigilia, `una_vez_por_turno`, sin coste. Sin posesivo, ?un Aliado? alcanza a
  cualquier Aliado en juego (`de: "cualquiera"`), igual que #1067 Elijah. La
  duraci?n es `permanente`.
- Pruebas: `tests/test_lote_dracula_71.py` (9).

### Lote 72 - #1061 Reina Ana

- **?Cuando sea Barajado de tu mano, puedes jugarlo reduciendo su coste en un
  Oro?.** La carta ya est? en el Castillo cuando el disparo resuelve. Siguiendo
  CP-097 y el precedente de Arakiel, ?jugarlo? es jugar una copia del Castillo:
  `buscar` con `origen: "castillo_propio"`, `destino: "jugar"`, filtro
  `copia_de_reina_ana` y `reduccion_coste: {"cantidad": 1, "minimo": 0}`. Si no
  hay Oro para el coste reducido, la copia no se juega y permanece en el
  Castillo.
- **?Cuando entre o salga del juego, Roba una carta?.** El robo es solo del
  controlador, no de ambos jugadores.
- **?los jugadores Barajan una carta de su mano?.** Dos pasos `barajar`: la
  Mano propia y la Mano rival con `quien_elige: "dueno"`, de modo que el rival
  elige cu?l de sus cartas baraja. Sin cartas en Mano el paso no hace nada.
- **?un Aliado no hace da?o este turno?.** `modificar_dano_combate` con
  `modo: "anula"` sobre un Aliado de cualquier lado elegido en el Paso A.
- **?Los Aliados oponentes pierden 1 de Fuerza?.** Continua con
  `ambito: "aliados_oponentes"` y efecto `fuerza: -1`.
- Pruebas: `tests/test_lote_dracula_72.py` (8).

### Lote 73 - #1231 Guada?a de Santa Muerte

- **?No puede portarse en Aliados de Fuerza 2 o 3?.** Se ampl?a
  `_cumple_requisitos_portador` con la clave `fuerza_prohibida` (lista de
  Fuerzas vetadas) y la carta declara `requisitos_portador: {"fuerza_prohibida":
  [2, 3]}`. Se comprueba al elegir portador y en las revalidaciones continuas.
  As? se admiten Aliados de Fuerza 1 o 4 o m?s.
- **?El portador gana 2 de Fuerza e Indestructible?.** Continua con
  `ambito: "portador"`, efectos `fuerza: 2` y `keyword: "indestructible"`
  (mismo patr?n que #1018 Armas Campesinas).
- **?Cuando entra en juego, puedes Destruir un Aliado?.** ETB opcional con
  objetivo Aliado de cualquier lado; si no hay objetivo legal no se utiliza
  (CP-060).
- **?En tu Fase Final, si no controlas Aliados con Furia o Imbloqueable...?**
  Condici?n `no_controlas` de Aliado con el nuevo filtro
  `con_furia_o_imbloqueable` (uni?n de ambas palabras clave efectivas). El
  disparo agrupa un Oro (Oro Pagado a la Reserva) y muestra del tope hasta un
  Talism?n, que va a la mano; el resto se baraja conforme a `mostrar`.
- Pruebas: `tests/test_lote_dracula_73.py` (8).

### Lote 74 - #1002/#1021 Palad?n Harker

- **?nombrar una carta por cada Arma que controles, hasta un m?ximo de tres?.**
  `conteo` admite ahora `tope`, y el disparo usa `por_cada` con
  `cantidad: {"tipo":"conteo","filtro":"arma","a":"propio","tope":3}`. Se
  ejecuta `nombrar` una vez por Arma (0 a 3). El texto no exige nombres
  distintos, as? que se permiten repeticiones; cada `nombrar` crea su propio
  efecto.
- **?Esas cartas no pueden ser jugadas hasta tu pr?ximo turno?.** El texto no
  lleva sujeto y el DAR lee lo no calificado como de cualquier jugador, as? que
  la prohibici?n alcanza a ambos: `nombrar(prohibe_jugar=True,
  prohibe_jugar_ambos=True, prohibe_jugar_persistente=True,
  duracion="proximo_turno_propio")`. La entrada global nueva
  `prohibiciones_jugar_por_nombre` conserva el nombre aunque Harker salga del
  juego, porque la duraci?n es fija hasta tu pr?ximo turno y no ?mientras est?
  en juego?. Caduca al alcanzar `hasta_turno`.
- **?Una vez por turno, genera un Oro para Armas?.** `generar_oro` con
  `restriccion: {"accion":"jugar_carta","tipo":"Armas"}`.
- **?y Destierra hasta una carta de coste 3 o menos?.** Sin zona expresa, rige
  el default del DAR: solo cartas en juego. Se usa `desterrar` con
  `hasta: true`, `filtro: "coste_3_o_menos"` y `a: "ambos"` para alcanzar las
  cartas en juego de los dos jugadores. La propia fuente es una candidata legal
  (coste 2).
- **#1021** es reimpresi?n con texto id?ntico: comparte programa y pruebas
  `test_c1021_*`.
- Pruebas: `tests/test_lote_dracula_74.py` (12).

### Lote 75 - #1034 Sarc?fago Imp?o

- **?mira cuatro cartas del fondo de tu Castillo?.** Se ampl?a `mirar` con
  `extremo: "fondo"`: toma las ?ltimas `n` cartas interactuables del deque y
  captura el contexto con `extremo`. La mirada sigue siendo privada.
- **?pon una en tu mano, otra en tu Cementerio y ordena el resto?.** El plan
  `destinos: ["mano", "cementerio"]` permite elegir una carta para cada
  destino; el resto se ordena mediante la elecci?n de orden existente. Con
  `extremo: "fondo"` el resto vuelve al **tope** en el orden elegido (Glosario
  08:358-360), no al fondo. Se rechazan `barajar_resto`, `reparto_tope_fondo` y
  el destino `fondo` cuando se mira el fondo.
- **?Un Aliado gana Indestructible, Indesterrable o No puede ser Barajado?.** Activada
  con tres `opciones` que comparten `una_vez_por_turno`. Las dos primeras usan
  `conceder_keyword` con `duracion: "proximo_turno"`. ?No puede ser Barajado? se
  modela como restricci?n temporal mediante `convertir(a: "mismo_tipo",
  duracion: "proximo_turno", habilidad: {restricciones: [...]})`, siguiendo el
  precedente de #238 Brujas de Belial.
- **?Los Aliados oponentes pierden 1 de Fuerza?.** Continua con
  `ambito: "aliados_oponentes"` y `fuerza: -1`.
- **Tipo de carta:** Sarc?fago Imp?o es un **Oro**, no un T?tem: su ETB se
  dispara al ponerse en la Reserva y la activada se ofrece desde all?.
- Pruebas: `tests/test_lote_dracula_75.py` (12).

### Lote 76 - #1108 Relicario de San Pancracio

- **Tipo.** Es un **Oro** (no un T?tem): el ETB se dispara al entrar en la
  Reserva y la habilidad de Vigilia oponente es una disparada del Oro en juego.
- **Destierro en `mirar`.** Se a?ade `destierro` como destino y el destino
  compuesto `cementerio_o_destierro`. La elecci?n del destino se hace **despu?s
  de elegir la carta** (no antes de mirar): al seleccionar la carta de la ranura
  compuesta se abre una elecci?n `OPCION` entre Cementerio y Destierro. Para
  ello, `_resolver_eleccion_en_contexto` ejecuta `al_resolver` tambi?n en las
  elecciones de tipo `OPCION`; el callback recibe la opci?n en
  `eleccion_uids[0]`.
- **Orden del resto.** Las cartas no enviadas a Mano/Cementerio/Destierro
  vuelven al tope en el orden elegido, tambi?n cuando se mira el fondo.
- **ETB.** `mirar` 4 del tope con `destinos: ["mano",
  "cementerio_o_destierro"]`; con 0/1/2/3 cartas se resuelve en la medida de lo
  posible; con 1 solo va a la Mano.
- **Vigilia oponente.** Disparada opcional con `evento: "comienzo_vigilia"`,
  `turno: "oponente"`; `de: "elegir"` permite Castillo propio o rival;
  `mirar` 3 del fondo con `destinos: ["destierro"]` y el resto al tope.
  Aceptar obliga a Desterrar una si hay al menos una carta; declinar no mira.
- Pruebas: `tests/test_lote_dracula_76.py` (10).

### Lote 77 - #1012 Locura de Renfield

- **?Mira tres cartas del tope de un Castillo y ponlas en la mano o Destierro
  de su due?o?.** Se a?ade el compuesto `mano_o_destierro` a `mirar`: cada una
  de las tres cartas se asigna, tras verla, a la Mano o al Destierro del
  **due?o** del Castillo. El plan usa tres ranuras compuestas, as? que se
  permiten todos los repartos 3/0, 2/1, 1/2 y 0/3. La mirada es privada; el
  Destierro es p?blico; la Mano del rival no se revela. `de: "elegir"` permite
  Castillo propio o rival.
- **?Si tu oponente puso en juego m?s de un Oro en su ?ltimo turno?.** Se usa
  `historial` con `turno: "anterior_propio"`, `jugador: "rival"`,
  `evento: "entrada"`, `tipo_carta: "oro"` y `min: 2`; no cuenta ?gener?? ni
  Oros virtuales. La habilidad se ofrece en tu Vigilia o Guerra (turno propio),
  de modo que ?su ?ltimo turno? es el turno global anterior del rival. La
  lectura en el turno del rival queda registrada como ambig?edad residual, sin
  efecto en las ventanas ordinarias de esta activada.
- **?puedes pagar un Oro y Desterrarlo de tu Cementerio?.** Coste
  `{"tipo":"accion","accion":"desterrar","fuente":true,"oro":1}` con
  `zona: "cementerio"`.
- **?Barajar un Oro oponente?.** `barajar` con `objetivo: "en_juego"`,
  `controlador: "oponente"`, `filtro: "oro"` y `n: 1`; la carta va al Castillo
  de su due?o.
- **Condici?n de Oro rival.** `controlas_al_menos` con `de: "oro"`,
  `jugador: "rival"` y `filtro: {"tipo": "oro"}` para forzar la ruta
  declarativa (la ruta legada de `controlas_al_menos` no lee `jugador`). Sin
  Oro rival no se ofrece la activada.
- Pruebas: `tests/test_lote_dracula_77.py` (8).

### Lote 78 - #1203 Seducci?n

- **?Cuando lo juegues, elige un efecto y Desti?rralo?.** Talism?n con
  `destino_final: "destierro"` y dos `modos_declaracion`.
- **Modo 1.** Cada jugador roba tres cartas (?hasta tres? se resuelve como el
  m?ximo, 3, coherente con el robo ordinario). El robo del oponente se rodea de
  `registro_pasos`; `resultado_paso` con `medida: "cartas"` y
  `multiplicador: 2` da las cartas a Desterrar del tope de su Castillo. Se
  a?ade soporte de `multiplicador` a la f?rmula `resultado_paso`.
- **Modo 2.** Cada jugador pone un Oro de su Mano en su Oro Pagado:
  `poner_en_oro_pagado` propio y `desde: "mano_rival"`,
  `quien_elige: "tenedor"` para el rival. El Oro rival se referencia con
  `{"paso": "seduccion_oro_rival"}` desde el registro y pierde su habilidad por
  el turno. Se a?ade a `perder_habilidad` y a su validador el soporte de
  referencias `{"paso": clave}`. El Oro propio no se silencia.
- **Ambig?edad registrada:** ?Roba hasta tres? se implementa como robar 3
  (m?ximo ordinario); no se abre una elecci?n 0..3 porque el texto no lo pide
  y el robo de MyL no es opcional.
- Pruebas: `tests/test_lote_dracula_78.py` (5).

### Lote 79 - #1033 Castillo Dr?cula

- **?Baraja y/o Destierra hasta dos cartas cuyos costes sumen 3 o menos?.**
  Sin zona expresa, el default del DAR alcanza cartas **en juego** de cualquier
  jugador. El coste es el efectivo en juego (Oro = 0). Se a?ade el constructor
  `repartir_unico`: una ?nica selecci?n de 0 a 2 cartas con la suma validada
  antes de mover; despu?s se elige **Barajar o Destierro por carta** y solo
  entonces se ejecutan todos los movimientos. As? se evita el movimiento
  parcial del `repartir` en dos fases. Barajar va al Castillo del due?o y
  Destierro al Destierro del due?o.
- **?Roba dos cartas?.** Tras el reparto.
- **Activada de tres modos.** Coste `{"tipo":"oro","n":1}` y
  `una_vez_por_turno`: no da?o de combate hasta el pr?ximo turno
  (`suprimir_dano` combate/inicio_turno_propio), protecci?n del jugador
  (`proteger_jugador` pr?ximo_turno) o el oponente Bota cinco (`botar`).
  La protecci?n alcanza al jugador, no a sus cartas, y no se extiende a los
  Aliados.
- Pruebas: `tests/test_lote_dracula_79.py` (11).

### Lote 80 - #1049 El D?meter

- **Tipo.** Es un **Oro**; el ETB se dispara al entrar en la Reserva y la
  continua de ?si est? en tu Reserva? se consulta mientras siga all?.
- **ETB.** `mostrar` del tope con requisito `aliado_coste_2_o_menos` a la Mano;
  si no aparece ninguno, no sube carta.
- **?un Aliado para que bloquee este turno si puede?.** El objetivo se acota a
  Aliados en **L?nea de Defensa** (solo ellos pueden bloquear). Se a?ade el
  estado temporal `debe_bloquear` y se valida en `_declarar_bloqueo`: los
  Aliados marcados deben cubrir tantos atacantes legales como puedan, sin
  exigir m?s bloques que atacantes disponibles. Si no hay atacante legal, no
  obliga. `_acciones_inactivo` filtra las acciones ofrecidas para que ninguna
  omita a un obligado cuando hay atacante legal.
- **?Si est? en tu Reserva, el ataque de tus Aliados no puede ser cancelado?.**
  Continua `aliados_propios` con condici?n `en_zona: reserva_oro` y efecto
  `no_cancelar_ataque`; deja de aplicar al salir de la Reserva.
- Pruebas: `tests/test_lote_dracula_80.py` (8).

### Lote 81 - #1001/#1020 El Lobo

- **?tres o m?s Aliados con distinta Fuerza?.** Nueva condici?n
  `aliados_fuerzas_distintas` que cuenta Fuerzas EFECTIVAS distintas entre los
  Aliados controlados. La reducci?n es plana de 1 Oro (`coste_propio`,
  `reducir 1`, m?nimo 0). Con dos Fuerzas distintas o con solo dos Aliados no
  reduce.
- **?Roba hasta dos cartas?.** Se roban 2 (m?ximo ordinario); si el Castillo
  tiene menos, roba lo posible.
- **?dos Aliados ganan 2 de Fuerza por el turno?.** ETB con
  `objetivos_declaracion` de 0 a 2 Aliados de cualquier lado y
  `modificar_fuerza` sobre cada objetivo; con uno o ninguno resuelve en la
  medida de lo posible.
- **#1020** es reimpresi?n con texto id?ntico: comparte programa y pruebas.
- Pruebas: `tests/test_lote_dracula_81.py` (7).

### Lote 82 - #1122 Legua Muerta

- **?Solo puedes jugarlo pagando su coste?.** Se usa la marca
  `no_jugar_sin_coste`, comprobada en `puede_jugar_por_efecto` cuando una
  autorizaci?n intenta jugarlo sin pagar el coste impreso. No se usa
  `solo_coste_impreso` porque esa marca tambi?n bloquea la reducci?n impresa
  de la propia carta.
- **?Reduce su coste en un Oro por cada Oro con habilidad que controles,
  hasta un m?nimo de 1?.** Nuevo filtro `oro_con_habilidad` (Oro con caja de
  texto impresa) y `coste_propio` con `reducir 1`, m?nimo 1 y `por_cada`.
- **?Baraja todos los Aliados en juego?.** `barajar_todas` admite ahora `de`
  (`propio`/`rival`/`ambos`). Se ejecuta primero sobre los Aliados rivales y
  luego sobre los propios, con registros separados.
- **?Por cada Aliado oponente Barajado, tu oponente Bota una carta?.** Botar
  con cantidad `resultado_paso` sobre el registro de los Aliados rivales.
- Pruebas: `tests/test_lote_dracula_82.py` (7).

### Lote 83 - #1202 Linaje Maldito

- **«Lanza una dado de seis caras. Si sale par... si sale impar...».** Se usa
  el verbo `tirar_dados` (1d6) y el constructor `si` con una condición nueva,
  `dados_paridad` (`paridad`: `par`/`impar`), que lee el último resultado de
  `tirar_dados` de la misma resolución. Sin tirada previa falla cerrada.
- **Rama par: «no puedes recibir daño de combate hasta tu próximo turno»**.
  `suprimir_dano` con `via="combate"` y `vigencia="inicio_turno_propio"`: la
  supresión cubre el turno del rival y vence al comenzar la Agrupación del
  controlador. No suprime daño directo.
- **Rama par: «tu oponente Destierra cuatro cartas del tope de su Castillo»**.
  `desterrar` con `n=4`, `zonas=["tope_castillo"]` y `a="rival"`. Si el
  Castillo tiene menos de cuatro, Destierra las que haya (criterio
  conservador: no se inventan cartas ni se sanciona la resolución parcial).
- **Rama impar: «no recibes daño directo hasta tu próximo turno»**.
  `suprimir_dano` con `via="directo"` y la misma vigencia; no suprime daño de
  combate.
- **Rama impar: «hasta dos Aliados ganan 2 de Fuerza y Furia»**. Ranura de 0 a
  2 Aliados de cualquier lado (`de: "cualquiera"`): «hasta dos Aliados» sin
  «tus» ni «que controles» alcanza a los Aliados en juego de cualquier jugador
  (criterio consolidado, AMB-008/AMB-062), y los elige el controlador del
  Talismán. El +2 de Fuerza es `duracion="turno"`; la Furia es
  `duracion="permanente"` (indefinida mientras el Aliado siga en juego).
- **Dictamen del especialista (consultado para #1202, 2026-11-23):** el texto
  no fija duración para la Furia; conforme al DAR 7.5 la keyword sin duración
  expresa es indefinida y solo la Fuerza es siempre «por el turno» (mismo
  criterio que D.KWTEMP y CP-098/AMB-122). Se corrigió la primera versión, que
  ponía Furia «por el turno», y se añadió prueba de que la Furia sobrevive al
  final del turno y al comienzo del turno propio mientras la Fuerza caduca.
- **«Daño directo»** se modela con `suprimir_dano` `via="directo"`, que en este
  motor es el Botar causado por un efecto; es la única vía de daño directo
  existente hoy. La supresión no impide la destrucción por comparación de
  Fuerzas ni el otro tipo de daño. El criterio es del especialista.
- **Duda registrada (limitación del motor, no del texto).** En un
  `resolucion_talisman` los objetivos se capturan en el Paso A, antes de
  resolver el programa; el motor no tiene un constructor de selección de
  objetivos durante la resolución. Por eso la ranura del buff se declara con
  `minimo: 0` y se ofrece también cuando la tirada acaba siendo par; si sale
  par simplemente no se aplica. El efecto observable (que solo se buffe en
  impar) es correcto; la diferencia es que la elección de Aliados se pide
  antes de conocer la paridad. Se aplica el criterio conservador de no
  inventar un mecanismo nuevo de selección diferida.
- Pruebas: `tests/test_lote_dracula_83.py` (11).

### Lote 84 - #1005/#1024 Muma Padurii

- **«Una vez por turno, juega un Aliado de coste 1 de tu mano o Cementerio sin
  pagar su coste».** Activada con `una_vez_por_turno` y el verbo `jugar`
  (`origen: ["mano", "cementerio"]`, `filtro: "aliado_coste_1"`,
  `sin_coste: true`). Se ofrece solo si existe al menos un Aliado de coste 1 en
  la Mano o el Cementerio (condicion `alguna` con dos `carta_en_zona` y
  `filtro: {"coste_igual": 1}`, que coincide exactamente con el filtro del
  verbo; con `coste_max` un Aliado de coste 0 habria ofrecido una activada sin
  candidata). Una vez activada la instruccion es obligatoria: `jugar` va sin
  `opcional` (dictamen del especialista, 2026-11-23). Jugar desde el Cementerio
  por esta via no es Exhumar (ECL-009 D7.2), pero el texto lo autoriza.
- **«En la Fase Final puedes subirlo a tu mano».** Disparada `fase_final`
  (`turno: "propio"`, `opcional`) con `subir` (`n: 1`, `hasta: true`,
  `origen: "en_juego"`, `filtro: "aliado_coste_1"`) y una puerta `historial`
  (`turno: "este"`, `evento: "jugada"`, `tipo_carta: "aliado"`,
  `filtro: "aliado_coste_1"`): solo se ofrece si ese turno se jugo un Aliado de
  coste 1 (el de la primera habilidad u otro). **Duda registrada:** el texto
  dice «subirlo» (el Aliado jugado por la primera habilidad) y el motor no
  marca esa carta sin inventar un estado nuevo; se aplica el criterio
  conservador de permitir subir cualquier Aliado de coste 1 que controles,
  incluido el jugado por la habilidad. La puerta de historial acota la
  desviacion sin impedir el uso legitimo.
- **«Una vez por turno, Roba hasta dos cartas y no puedes ser afectado por
  efectos oponentes hasta tu próximo turno».** Activada independiente
  (`una_vez_por_turno`) con `robar` 2 (si el Castillo tiene menos, roba lo que
  haya; criterio de #1001/#1020) y `proteger_jugador` con
  `duracion: "proximo_turno"`, la misma frase y mecanismo que #1033 Castillo
  Drácula. Protege al JUGADOR (Botar, Descartar, Robar forzado, Mirar
  Mano/Castillo), no a sus cartas en juego (AMB-175).
- **«Los Aliados oponentes pierden 2 de Fuerza».** Continua de ambito
  `aliados_oponentes` con efecto `fuerza` valor -2.
- **Dictamen del especialista (2026-11-23):** valido el programa y pidio tres
  correcciones, ya aplicadas: filtro `coste_igual` en las condiciones, quitar
  `opcional` del `jugar` y anadir la puerta `historial` a la Fase Final.
  Confirmo que la ventana `fase_final` con `turno: "propio"` es la convencion
  del repo, que las dos activadas tienen contadores independientes, que el ETB
  del Aliado jugado dispara y que no hay destierro por Exhumar.
- **#1024** es reimpresion con texto identico: comparte programa, aura y
  pruebas.
- Pruebas: `tests/test_lote_dracula_84.py` (18: 14 de #1005 y 4 de #1024).

### Lote 85 - #1215 Lord Ruthven

- **«Exhumar».** Es una palabra clave impresa en la carta (la DB la expone en
  `keywords_de`); no necesita declaracion adicional: el motor ya permite
  jugarla desde el Cementerio pagando su coste por la via de Exhumar.
- **«Cuando entra en juego o haga dano, puedes poner un Oro de tu mano en tu
  Oro Pagado».** Dos disparadas opcionales (`etb` y `dano_combate`, el evento
  que usa el motor para «haga dano» de un Aliado) con el verbo
  `poner_en_oro_pagado` (`desde: "mano"`, `filtro: "oro"`, `n: 1`). Ambas
  llevan la guarda `carta_en_zona` (`de: "oro"`, `zona: "mano"`, `n: 1`) para
  no ofrecerse cuando no hay ningun Oro en la Mano, y el disparador sigue
  siendo `opcional` («puedes»); no se usa `hasta`, porque aceptado el
  disparador se pone exactamente un Oro (dictamen del especialista,
  2026-11-23).
- **«Una vez por turno, busca hasta dos cartas de distinto tipo en cada
  Castillo y ponlas en el Cementerio y/o Destierro de su dueno».** Activada
  con `una_vez_por_turno`; dos `buscar` secuenciales por resolucion (Castillo
  propio y Castillo rival), `n: 2`, `hasta: true`, filtro
  `distinto_tipo_entre_ellas` (hasta dos tipos distintos entre si). El destino
  `cementerio`/`destierro` mueve a la zona del DUENO de la carta, verificado
  con el Castillo rival.
- **Duda registrada (limitacion del motor).** `buscar` admite un unico
  `destino` y no tiene destino compuesto: no se puede mandar una carta al
  Cementerio y otra al Destierro dentro de la misma busqueda. Ademas, se
  verifico empiricamente que una eleccion de destino por Castillo
  (`elegir_entre` + `buscar` interactivo) pierde la continuacion del segundo
  Castillo, aunque el especialista la consideraba viable. Por eso se ofrecen
  las CUATRO combinaciones de destino por Castillo (propio
  cementerio/destierro x rival cementerio/destierro), cada una con dos
  busquedas. Se conserva la eleccion de destino por Castillo; lo que no se
  ofrece es mezclar destinos ENTRE las dos cartas de un mismo Castillo. Se
  aplica el criterio conservador de ofrecer un subconjunto legal de las
  opciones del texto antes que inventar un destino compuesto en `buscar` o un
  mecanismo de continuacion nuevo.
- **Dictamen del especialista (2026-11-23):** confirmo `dano_combate` como el
  evento de «haga dano», ambos Castillos con hasta dos cartas cada uno, el
  filtro `distinto_tipo_entre_ellas`, el destino al dueno, Exhumar sin
  declaracion extra y las dos disparadas con contadores independientes. Pidido
  y aplicado: guarda `carta_en_zona`, quitar `hasta` del Oro y corregir la nota
  sobre elecciones anidadas.
- Pruebas: `tests/test_lote_dracula_85.py` (8).

### Lote 86 - #1088 Carro Szgany

- **«Oro Inicial».** Es una palabra clave impresa; el motor la reconoce
  (`CardDef.es_oro_inicial`) y no necesita declaracion en el programa.
- **«En tu Fase Final, Destierra hasta dos cartas de un Cementerio».** Disparada
  `fase_final` (`turno: "propio"`) con `elegir_entre` (Cementerio propio/rival)
  y `desterrar` (`n: 2`, `hasta: true`, `zonas: ["cementerio"]`, `a` = el
  Cementerio elegido). El destino es el Destierro del dueno de las cartas.
- **«Mira tantas cartas del tope de tu Castillo como Aliados controles y
  ordenalas».** Verbo `mirar` con cantidad dinamica
  `{"tipo": "conteo", "filtro": "aliado", "a": "propio"}` (Aliados en juego por
  control) y sin `destinos`: las cartas vueltas se ordenan al tope con el orden
  elegido por el jugador. Se resuelve despues del destierro, como el texto.
- **«Si controlas Caballeros, Guerreros o Heroes, tu Aliado de mayor coste
  puede portar un Arma adicional».** Continua de ambito `aliados_propios` con
  condicion `alguna` de tres `controlas_al_menos` (`filtro: {"raza": ...}`) y
  efecto `capacidad_armas` valor 2 (precedentes #1110 y #1053). Se anyade la
  clave de filtro `mayor_coste` a `continuas.cumple_filtro`: compara el coste
  IMPRESO entre los Aliados en juego que controla el controlador de la carta
  (AMB-201) y, con empate, pasan todos los empatados al maximo (AMB-200).
  `mayor_coste` falla cerrado con valores distintos de `true`/`"unico"`.
- **Registro canonico.** Las dos decisiones quedan en
  `AMBIGUEDADES_Y_DEFAULTS.md` como AMB-200 (empate) y AMB-201 (coste impreso),
  a peticion del especialista (AGENTS 1.3).
- **Duda registrada (menor).** Con los dos Cementerios vacios la Fase Final
  sigue ofreciendo «elige un Cementerio» y luego una eleccion de 0 cartas: no
  existe una condicion de «hay alguna carta en algun Cementerio». Se acepta y
  se documenta (el especialista lo considera aceptable en este lote).
- **Dictamen del especialista (2026-11-23):** validó el programa y pidió:
  registrar AMB-200/201, fallar cerrado en `mayor_coste` ante valores no
  previstos y cubrir con pruebas la caida dinamica de la capacidad y la
  herencia del siguiente mayor coste. Todo aplicado.
- Pruebas: `tests/test_lote_dracula_86.py` (13).

### Lote 87 - #1027 Dr. Van Helsing

- **Reimpresion exacta de #1008.** Texto identico; el programa, las
  restricciones y las decisiones son los de #1008 (lote 61), sin reinterpretar
  nada: dos modos (`mano` con eleccion privada al resolver y `cementerio` con
  ranura publica), `jugar` con `reduccion_coste: {cantidad: 1, minimo: 0}` y
  `no_anulable`, dos `botar` con cantidad `conteo` (Totems en juego y en tu
  Destierro) y las restricciones `prohibe: "perder_habilidad"` y
  `prohibe: "ser_destruido"` con `objetivo: "propia"`.
- **Sin decisiones nuevas.** Cualquier duda de la carta ya esta registrada en
  el lote 61 de este mismo documento; se mantiene la coherencia entre las dos
  impresiones.
- Pruebas: `tests/test_lote_dracula_87.py` (9), incluida la comprobacion de que
  programa y restricciones son identicos a #1008.

### Lote 88 - #1029 Hijos de la Noche

- **«Busca hasta una carta de cada tipo en el Castillo oponente y
  Destierralas».** UN solo `buscar` (`castillo: "rival"`,
  `destino: "destierro"`, `n: 5`, `hasta: true`) con el filtro
  `distinto_tipo_entre_ellas`, que reparte por grupos de tipo y limita el
  maximo legal (dictamen del especialista). Se evita asi multiplicar
  observadores de busqueda, barajados y consumos de RNG con cinco busquedas.
- **«Si Desterraste tres o menos cartas de esta forma».** Condicion
  `resultado_paso` sobre el registro (`cmp: "<="`, `n: 3`,
  `sin_movimientos: 0`).
- **«poner un Oro de ahi en tu Oro Pagado».** El registro acota la carta:
  `poner_en_oro_pagado` acepta ahora `carta: {"paso": clave, "filtro": "oro",
  "de_zona": "Castillo", "a_zona": "Destierro"}` (misma excepcion que
  `perder_habilidad`, resuelta con `_carta_de_referencia`), y `desde` admite
  `destierro`/`destierro_rival`. Con una sola busqueda hay como maximo un Oro,
  asi que la referencia es exacta y no puede elegirse un Oro exiliado antes
  (prueba dirigida). Sin Oro movido, la parte del Oro no hace nada.
- **Robo de dos cartas.** Dentro del modo `oro_y_robar` se roban 2 aunque no se
  haya movido ningun Oro (criterio conservador «resolver en la medida de lo
  posible», Anexo 2). Registrado.
- **Bonus «jugar una carta que no sea Talisman del Destierro oponente».** Aqui
  la lectura amplia ES literal: cualquier carta no Talisman del Destierro
  rival, con `buscar` a `jugar`, `reduccion_coste: {cantidad: 1, minimo: 0}` y
  `autorizar_jugar_desde_origen`; entra bajo el control de quien resuelve.
- **Duda registrada (modos).** El motor no admite `elegir_entre` dentro de un
  Talisman (CP-081). La eleccion del bonus se declara al jugar con tres modos
  (`solo_buscar`, `oro_y_robar`, `jugar`) y `elige: 1`. Desviacion: el jugador
  se precompromete antes de ver cuantas cartas Destierra; los modos no
  conceden nada de mas porque la condicion se evalua despues.
- **Caso limite probado.** Si la busqueda vacia el Castillo rival, la derrota
  es inmediata y el bonus no se resuelve (el Talisman queda jugandose).
- **Riesgo residual documentado.** El registro anota todo movimiento mientras
  esta abierto; un observador de busqueda que mueva cartas (p. ej. #091 Lilith)
  podria inflar el conteo. Se acepta y se deja anotado.
- **Dictamen del especialista (2026-11-23):** pidio la busqueda unica, la
  referencia exacta del Oro via `{"paso": ...}` (con cambio minimo de nucleo),
  y registrar el precompromiso y el robo sin Oro. Todo aplicado.
- Pruebas: `tests/test_lote_dracula_88.py` (9).

### Lote 89 - #1074 Regresa Lucy

- **«Puedes jugarlo al comienzo de cualquier Fase».** En un Talisman el
  momento se declara en `resolucion_talisman.momentos` (no en el
  `momentos_jugar` de nivel de carta, que el motor solo lee para Aliados,
  Totems y Armas): `["cualquier_fase", "bloqueo_defensor"]`. `cualquier_fase`
  cubre Vigilia, Guerra y las ventanas de inicio de fase del jugador del
  turno; `bloqueo_defensor` permite al DEFENSOR usarlo al comienzo del
  Bloqueo (necesario para la rama de bloqueo). Limitacion conocida (AMB-025):
  el resto de ventanas del turno rival y el paso b de la Fase Final no se
  abren para esta carta.
- **«Elige uno o mas Aliados para que ataquen o bloqueen este turno si
  pueden».** Modo `ataque_bloqueo`: ranura de Aliados en **Linea de Defensa**
  (desde ahi se declara el ataque y se bloquea; Apoyo/Ataque serian no-ops),
  `de: "cualquiera"` (el texto no dice «tus»), `minimo: 1`, y dos
  `conceder_estado` (`debe_atacar` y `debe_bloquear`) por el turno sobre todos
  los UID capturados. Cada Aliado hace lo que puede; el estado que no muerde
  en ese turno caduca sin efecto.
- **Duda registrada (a que Aliados bloquean).** El motor no permite elegir
  parejas bloqueador→atacante con objetivos dentro de un Talisman (las `ref`
  no se admiten en constructores) y `elegir_bloqueador` exige que el atacante
  ya este declarado y fija un unico par por paso. El par concreto lo elige el
  DEFENSOR al declarar el bloqueo; la carta solo garantiza la cobertura
  forzada (`debe_bloquear`, lote 80). Criterio conservador.
- **«Destruye una carta de coste 2 o menos».** Modo `destruir`: ranura en las
  cinco zonas de juego, `filtro: "coste_2_o_menos"` y `destruir`. Los Oros no
  tienen coste y no pasan el filtro; una carta Indestructible sigue siendo
  elegible pero `destruir` la respeta.
- **Observacion (fuera de alcance).** #1046 Sombra Eterea declara
  `momentos_jugar` en la entrada de un Talisman; el motor lee
  `resolucion_talisman.momentos` para Talismanes. No se modifica en este lote.
- **Dictamen del especialista (2026-11-23):** confirmo el enfoque, el
  `de: "cualquiera"` (AMB-008), `minimo: 1`, los estados y la desviacion del
  par de bloqueo; pidio anadir `bloqueo_defensor`, restringir la ranura a
  Linea de Defensa y probar el multiobjetivo. Todo aplicado.
- Pruebas: `tests/test_lote_dracula_89.py` (8).

### Lote 90 - #1169 Trempulcahue

- **«Unica».** Es una palabra clave impresa (`KW_UNICA`); no necesita
  declaracion en el programa. Su unico efecto es el tope de una copia en la
  construccion del mazo.
- **«Para jugar este Talisman, Baraja una carta de tu mano».** El motor no
  admite costes adicionales en `resolucion_talisman` (el contrato no incluye
  `coste`), asi que el pago se modela como PRIMER paso del programa de la
  respuesta (`barajar` con `objetivo: "mano"`, `n: 1`), antes del `anular`.
  **Desviacion registrada (mismo criterio que AMB-106 / #195):** el pago
  ocurre en el Paso E de la respuesta y no en el Paso B de la jugada; con la
  Mano vacia el paso no mueve nada y el Anular se resuelve igual. Si la
  respuesta fuese anulada, el barajado no llega a pagarse. Se elige esta
  lectura conservadora sin tocar el nucleo; la lectura estricta exigiria
  `condicion_jugar: {"tipo": "cartas_en_mano", "n": 2}` (no aplicada).
- **«Anula una carta de coste 2 o menos».** Respuesta `anular` con ranura
  `jugada_en_curso` de cualquier lado y filtro `coste_2_o_menos` (el filtro
  mira el coste B1 pagado, criterio ECL-005/ECL-009; una jugada sin pagar
  cuenta como 0). La carta anulada va al Cementerio de su dueno (destino por
  defecto). **La carta es Anulable:** no declara `inmunidades`; si la anulan,
  no se paga el barajado (misma desviacion que AMB-106).
- **Sin `momentos`:** es excluyente con `respuesta`; la carta solo se juega en
  el Paso D.
- **Dictamen del especialista (2026-11-23):** confirmo el pago como primer
  paso (precedente AMB-106), `barajar` objetivo Mano sin `quien_elige`, la
  ranura con B1, el destino por defecto y que «Unica» no requiere nada; pidio
  el test con dos candidatas para ejercitar la eleccion dentro de la
  respuesta y aclarar la anulabilidad. Todo aplicado.
- **Pruebas:** `tests/test_lote_dracula_90.py` (7).

### Lote 91 - #1045 Aniquilar a la Bestia

- **«Hasta tres cartas cuyos costes sumen 4 o menos pierden su habilidad y son
  Destruidas».** Ranura `cartas` en las cinco zonas de juego, `n: 3`,
  `minimo: 0` (hasta), `suma_coste_max: 4` (coste efectivo en juego) y programa
  `perder_habilidad` + `destruir` sobre la misma referencia. El orden importa:
  DAR 7.1, perder la habilidad quita la caja de texto, asi que una carta con
  Indestructible impreso tambien es Destruida (se prueba con #1004). El
  silencio sin `duracion` dura hasta fin de turno (irrelevante si se destruye;
  si la destruccion se previene, queda hasta la Fase Final).
- **«Si esta en tu Cementerio, los Aliados pierden 1 de Fuerza».** Continua con
  `zona: "cementerio"`, `ambito: "aliados_todos"` (sin «tus» alcanza a los dos
  jugadores) y efecto `fuerza` -1; deja de aplicar al salir del Cementerio.
- **«Para Desterrar esta carta de tu Cementerio tu oponente debe Barajar una
  carta de su mano».** Restriccion `ser_desterrado` con `zona` y
  `objetivo_zona` `cementerio` y `escape: {accion: "barajar", desde: "mano",
  n: 1}`. **Cambios de motor:**
  1. `continuas.restriccion_alcanza_carta`: un `objetivo: "propia"` con
     `objetivo_zona` ya NO alcanza a todas las cartas de la zona; exige el
     mismo UID (antes la clausula protegia todo el Cementerio).
  2. `Game._estado_destierro` permite el destierro si el actor
     (`controlador`) puede pagar el «a menos que»
     (`_escape_ser_desterrado_disponible`); `puede_desterrar` acepta
     `controlador` y los costes lo pasan, de modo que el dueño puede usar su
     propia carta como coste sin pagar.
  3. `desterrar_varias` prechequea el total y cobra el peaje antes de mover
     (`_cobrar_escape_ser_desterrado`), barajando n cartas de la Mano del
     actor con la eleccion determinista de AMB-183; excluye cartas protegidas
     contra «ser Barajadas» y valida que el escape sea barajar-desde-Mano
     (cualquier otro declarado falla cerrado). Si no alcanza, se recorta el
     lote (o se cancela con `exigir_todas`).
- **Duda registrada (menor).** La ruta `_prevalidado` de `desterrar_varias`
  cobra el peaje si conoce al actor, pero no revalida la disponibilidad antes
  de seleccionar; en un coste con varias cartas protegidas podria omitir
  alguna. No afecta a efectos ordinarios.
- **Dictamen del especialista (2026-11-23):** detecto el overreach de
  `objetivo_zona` y el bloqueo del dueño en costes, y pidio prechequeo atomico,
  validacion del escape y filtro de «ser Barajado». Todo aplicado; pidio
  ademas pruebas de dueño, otra carta no protegida, oponente sin cartas,
  `puede_desterrar` puro y seleccion 0. Incluidas.
- **Pruebas:** `tests/test_lote_dracula_91.py` (11).

### Lote 92 - #1016 Transformacion de Lucy

- **«Cuando lo juegues, Destiérralo».** `destino_final: "destierro"`. Si la
  carta es Anulada, va al Cementerio (no se declara `destino_si_anulado`: el
  texto no lo respalda).
- **Modo «control»: «Gana el control de un Aliado o Totem del que seas dueño y
  Descarta tantas cartas de tu mano como su coste».** Ranura `carta` con
  `de: "rival"` (lo controla el rival), `propietario: "propio"` (es tuyo) y
  filtro `aliado_o_totem`. Programa: `descartar` con cantidad
  `{"tipo": "coste_carta", "carta": {"ref": "carta"}}` y despues
  `ganar_control`. **Desviacion tecnica (orden):** se descarta ANTES de ganar
  el control porque `ganar_control` renueva `identidad_copia` y el motor
  revalida los objetivos del Paso A (CP-041); el coste leido es el mismo antes
  y despues. El coste es el coste EN JUEGO (impreso + modificadores
  continuos). Si la Mano tiene menos cartas, se descarta lo que haya (Anexo 2)
  y el control se resuelve igual.
- **Modo «fuerza»: «Al final del turno, un Aliado gana 2 de Fuerza
  permanentemente e Indesterrable».** `retardar` (`evento: "fase_final"`,
  `cuando: "este_turno"`, `carta: {"ref": "aliado"}`) con un programa interno
  que, bajo `fuente_en_zona` (sigue en juego), aplica
  `modificar_fuerza(n=2, duracion="permanente")` y
  `conceder_keyword(indesterrable, duracion="permanente")` con
  `carta: "fuente"`.
- **Cambios de motor (minimos):** el validador de Talismanes admite `retardar`
  con `carta: {ref}` (lista de extras propia, sin añadirlo a
  `VERBOS_CON_REF_OBJETIVO` para no enrutarlo a `_aplicar_paso_con_objetivo`),
  y `_inmunidad_ante_verbo("retardar")` devuelve True para que el umbral del
  0 % reconozca el efecto diferido. `descartar` NO se toca: la cantidad
  dinamica con `ref` se resuelve antes de llamar al verbo.
- **Duda registrada (borde).** La ranura no filtra `prohibe_ganar_control`: si
  se elige una carta protegida contra ganar el control, el descarte ya se pudo
  hacer y el control no cambia. Se documenta y se prueba el caso normal.
- **Dictamen del especialista (2026-11-23):** confirmo la ranura, `de: "rival"`
  (no «cualquiera»), `coste_carta`, el orden descarte→control, el descarte
  parcial y el uso de `retardar` con el guard; descarto aplicar el buff de
  inmediato por ser una desviacion material. Todo aplicado.
- **Pruebas:** `tests/test_lote_dracula_92.py` (6).

### Lote 93 - #1081 Diabolista de Ebano

- **Lectura del texto impreso.** «Cuando entra en juego, tu oponente elige un
  Aliado que **controle**»: el verbo esta en tercera persona, asi que el
  oponente elige entre **sus propios** Aliados (no entre los del controlador).
  Es la misma construccion ya fijada en AMB-184 (#097 Pacto Sangriento: «el
  rival elige entre sus Aliados» con `quien_elige: rival`) y el precedente de
  #1180 Rugiaevit (`de: "rival"` + `quien_elige: "rival"`). El `pendiente`
  anterior decia «que controles» y contradecia al `texto` del mismo registro;
  corregido.
- **«Puedes jugarla en Guerra de Talismanes o en la Fase Final oponente».**
  `momentos_jugar: ["guerra", "fase_final_oponente"]` (mismo patron que KUKRI
  #1080). La Vigilia ordinaria sigue disponible; en la Fase Final propia la
  jugada se rechaza.
- **«El portador gana 2 de Fuerza e Indesterrable».** Continua de ambito
  `portador` con `fuerza: 2` y `keyword: "indesterrable"`.
- **«Tu oponente elige un Aliado que controle para que pierda su habilidad y
  sea Destruido».** Ranura `carta` con `de: "rival"` (lo controla el rival),
  `quien_elige: "rival"` (lo elige el rival), filtro `aliado`, `n: 1`,
  `minimo: 1`. Programa: `perder_habilidad` y despues `destruir`, ambos por
  `carta: {"ref": "aliado"}`. El orden es relevante: perder la habilidad quita
  Indestructible impreso antes de Destruir (DAR 7.1).
- **«Si es el turno oponente, ademas el oponente Bota cuatro cartas».** `si`
  con `condicion: {"tipo": "turno_propio"}` y, en `si_no`, `botar` con
  `n: 4` y `a: "rival"`. «El» es el oponente (contrasta con el «tu» de KUKRI).
- **Dos entradas `etb` independientes (desviacion tecnica).** El «Bota cuatro»
  va en su propia disparada. Con una sola entrada, si el rival no controla
  ningun Aliado la ranura obligatoria no es satisfacible y
  `_disparada_no_utilizable` suprime el disparo COMPLETO, perdiendo el Botar 4
  (parte independiente introducida por «ademas»). Separadas, el primer
  disparador se omite y el segundo se resuelve igual. Cuando ambas son
  utilizables el motor abre la eleccion de orden de disparadas del mismo
  controlador (APNAP), que es correcta.
- **Cambio de motor (minimo): `quien_elige` en ranuras de objetivo.**
  - `_CAMPOS_RANURA` admite `quien_elige` (solo en la clase `carta`).
  - `_normalizar_ranura` lo valida (`"controlador"` o `"rival"`) y lo conserva.
  - `_avanzar_declaracion_habilidad` y `_declarar_objetivos_talisman` crean la
    eleccion a nombre del rival cuando la ranura lo pide
    (`habilidad_objetivo:{elector}` / `talisman_objetivo:{elector}`). El
    elector NO altera `jugador_programa`, las candidatas ni la validacion:
    todo lo demas sigue siendo relativo al controlador del efecto.
  - Sin `quien_elige`, el comportamiento previo no cambia (por defecto
    `"controlador"`).
- **Dudas registradas (bordes).**
  - «Pierda su habilidad» sin duracion expresa usa el valor por defecto
    `fin_de_turno`. Como el Aliado se Destruye inmediatamente, el resultado
    observable es el mismo; si la Destruccion fuera prevenida, la habilidad
    volveria al final del turno (lectura literal sin «permanentemente»).
  - Si el Aliado elegido fuera inmune a `perder_habilidad` o a `destruir`, se
    omite la parte correspondiente (Anexo 2). El `perder_habilidad` no quita
    protecciones externas, solo la caja de texto de la carta.
  - Con un solo Aliado rival la eleccion es forzada (el motor la resuelve sin
    abrir ventana); con cero, se omite el primer disparador y se conserva el
    Botar 4.
- **Dictamen del especialista (2026-11-23):** corrigio la lectura inicial
  (`de: "propio"`), confirmo `momentos_jugar`, el orden
  `perder_habilidad`→`destruir`, el `botar` en el turno oponente y la
  necesidad de separar el Botar en una segunda entrada `etb`. Todo aplicado.
- **Pruebas:** `tests/test_lote_dracula_93.py` (9).

### Lote 94 - #1072 Renfield, el Heraldo

- **Furia** es palabra clave impresa (`texto_flags`).
- **«Cuando entra en juego o haga dano, busca en tu Castillo o Cementerio una
  carta Dracula y ponla en tu mano».** Dos disparadas (`etb` y `dano_combate`)
  con el mismo programa: `buscar` n=1, destino Mano, `origenes` alternativos
  `castillo_propio`/`cementerio_propio` y filtro `nombre_dracula` (nombre que
  contiene la raiz «Dracula», F5 #1071/#1072). `buscar` con varios origenes
  abre DOS elecciones: primero la zona (`origen`) y despues la carta de esa
  zona. El Castillo es privado y no se poda: si el Cementerio tiene candidatas
  se ofrecen las dos zonas aunque el Castillo este vacio, y elegir el Castillo
  permite fallar (modelo CP-045). Si el Cementerio no tiene candidatas, el
  origen Castillo se resuelve sin ventana. No se usa `hasta`.
- **«Tu Aliado de menor Fuerza hace dano de combate al Destierro».** Continua
  normal (desaparece si Renfield sale del juego o pierde su habilidad) con
  `ambito: "aliado_menor_fuerza"` y efecto `dano_combate` con `destino:
  "destierro"`. La Fuerza que se compara es la **efectiva** (base +
  modificadores + auras), no la impresa. Alcanza a los Aliados que controlas
  que estan EN JUEGO, incluido Renfield si es el de menor Fuerza. Con empate,
  alcanza a TODOS los empatados: una continua es un predicado puro y no puede
  elegir invisiblemente; mismo criterio que AMB-200 (#1088 «de mayor coste»).
  Se registra como criterio interpretativo en AMB-203.
- **Cambio de motor (minimo):** nuevo ambito `aliado_menor_fuerza` en
  `continuas.alcanza_aura`. Exige estar en juego de forma INCONDICIONAL
  (aunque una declaracion traiga `zonas`), corta la reentrada con
  `_menor_fuerza_en_curso` mientras calcula el minimo (tambien en los caminos
  nested de filtros/condiciones de Fuerza), y usa `excluir_ambito` keyword-only
  en `Game.fuerza_efectiva`/`continuas.auras_que_afectan` para la via directa.
  El minimo se memoiza en `_memo_consulta` durante `acciones_legales`
  (rendimiento: sin memo, cada lectura de Fuerza barre todos los Aliados).
- **Duda / limitacion registrada.** «Haga dano» se implementa con el evento
  `dano_combate`: es el criterio ya usado por el proyecto para textos sin «de
  combate» (#1040 Cochero, #1215 Lord Ruthven, #52/#82/#84) y el unico evento de
  dano del motor. Un dano directo causado por un efecto no dispara la busqueda
  (no hay evento generico de dano); el dano propio de este Aliado es de combate.
- **Dictamen del especialista (2026-11-23):** confirmo `dano_combate`,
  `nombre_dracula`, la Fuerza efectiva y los empates «todos» (precedente
  AMB-200); corrigio el modelo de `buscar` (son dos elecciones y el Castillo
  vacio no se poda), exigio la guarda de reentrada y la comprobacion de «en
  juego» incondicional, y pidio pruebas de combate real y negativas. Todo
  aplicado.
- **Pruebas:** `tests/test_lote_dracula_94.py` (18).

### Lote 95 - #1229 Tamales

- **Oro Inicial.** Se detecta por el texto impreso (`CardDef.es_oro_inicial`,
  `cards.py`); no necesita campo de datos.
- **«No puede ser afectado por Aliados».** Restriccion propia (`objetivo:
  "propia"`, `prohibe: "ser_afectado"`) con `fuentes_bloqueadas: "aliado"`.
  El texto no dice «oponentes», asi que alcanza a cualquier Aliado (propio o
  rival): lectura literal y conservadora, confirmada por contraste con #1032
  («Aliados oponentes» -> `aliado_oponente`). Un Talisman o un Arma no quedan
  cubiertos. Rige solo mientras Tamales esta en juego y se comprueba en el
  paraguas `puede_ser_afectado` (verbos reales: `desterrar`/`destruir`).
- **«Tu oponente solo puede utilizar las habilidades de Oros y cartas de
  coste 2 o mas si no controla otra copia de esa carta».** Restriccion
  `objetivo: "carta"`, `prohibe: "activar"`, `alcance: "oponente"`, filtro
  `{"tipo": "oro_o_coste_2_o_mas"}` y campo nuevo `otra_copia: true`.
  «Utilizar» es ACTIVAR (AMB-129), no las disparadas. «Otra copia» se mide por
  el NOMBRE canonico (`filtros.clave_nombre`, mismo criterio que
  `desterrar_copias`: sin tildes ni diferencias de espaciado), solo cartas EN
  JUEGO bajo el control del jugador que activa (incluye Oros en Reserva/Oro
  Pagado). Si la carta que se activa esta fuera del juego (Cementerio), una
  copia en juego del mismo nombre cuenta; dos copias en el Cementerio no. Con
  dos o mas copias se prohiben todas; con una sola se permite. Alcanza a Oros
  y a cartas de coste IMPRESO >= 2 de cualquier tipo (Aliados, Armas, Totems,
  Talismanes en juego). El alcance es relativo al CONTROLADOR de Tamales.
- **Cambio de motor: `otra_copia` en restricciones de activacion.** Se anade a
  `_Declaracion`/`Restriccion`, se valida solo con `prohibe="activar"` y
  `puede_activar_habilidades` omite la restriccion si el jugador no controla
  otra copia (`_controla_otra_copia`, con guarda para `def_id < 0`). Sin el
  campo, la restriccion sigue siendo incondicional.
- **Cambio de motor: `ser_afectado` propio con `fuentes_bloqueadas` de
  Aliados.** La rama de restricciones propias de `puede_ser_afectado` solo
  trataba `arma`/`oro_oponente` y luego aplicaba las reglas de Mar de Azufre.
  Se anade `aliado`/`aliado_oponente` con `continue` + `fuente_bloqueada`: si la
  fuente no es Aliado se sigue con las demas restricciones propias (no se cae
  en Mar de Azufre) y si lo es, bloquea (o solo si es del rival en el modo
  `_oponente`). Solo afecta a restricciones propias con esos modos; no habia
  ninguna antes de esta carta. `cumple_filtro` devuelve False para `def_id < 0`
  (Oro de prueba) para no lanzar `KeyError`.
- **«En tu Fase Final, puedes Barajar hasta tres cartas de los
  Cementerios».** Disparada `fase_final` opcional (`turno: "propio"`) con
  `barajar` n=3, `objetivo: "cementerio"`, `de: "cualquiera"` y `hasta: true`.
  «Los Cementerios» = ambos; cada carta vuelve al Castillo de su dueno. Se
  puede elegir 0..3 y declinar la disparada. Sigue al CONTROLADOR de Tamales;
  si Tamales esta fuera del juego no se ofrece. Con dos copias hay dos
  disparadas (no es «Unica»).
- **Dictamen del especialista (2026-11-23):** confirmo la proteccion literal
  (`aliado`), «utilizar» = activar, copias por nombre, solo en juego y el
  alcance `oponente`, la Fase Final opcional con ambos Cementerios y el uso de
  `otra_copia` como campo (no condicion). Recomendo `clave_nombre` y la guarda
  `def_id < 0`, y la rama con `continue`/`fuente_bloqueada`; aplicado. Anadio
  los bordes de prueba (Aliado propio, Talisman de coste 1, verbos reales,
  copia en Cementerio, reimpresiones, Oros en Reserva/Oro Pagado,
  `acciones_legales`, maximo 3/0 y control del rival).
- **Pruebas:** `tests/test_lote_dracula_95.py` (25).

### Lote 96 - #1206 Retrato de la Condesa (parcial)

- **Estado: PARCIAL.** La clausula «para afectarte tu oponente debe Desterrar
  una carta del tope de su Castillo» no esta implementada en su rama de pago:
  hoy se aplica como proteccion plena del jugador (desviacion conservadora).
  Es la misma situacion que #254/#292, que estan `completo_carta: false`; por
  coherencia, #1206 queda `completo: true` + `completo_carta: false` y el
  `pendiente` lo declara. Reversible cuando exista el punto de cobro del
  «a menos que».
- **Oro** (sin coste): «Cuando entra en juego» se dispara al ponerlo en la
  Reserva, no al jugarlo desde la Mano. El ETB busca un Oro en tu Castillo y lo
  pone en tu Mano (`buscar` n=1, `castillo: propio`, `destino: mano`, filtro
  `oro`). Como el Castillo es privado, la busqueda admite fallar
  voluntariamente (regla general de `buscar`, no especifica de la carta).
- **«Los jugadores no pueden ganar el control de cartas de las que no sean
  dueno».** Restriccion de jugador copiada de #1146 Abu Simbel
  (`objetivo: "jugador"`, `prohibe: "ganar_control"`, `alcance: "ambos"`).
  `prohibe_ganar_control` la consulta en `ganar_control`, `intercambiar_control`
  y el control por conversion; recuperar una carta propia sigue permitido.
  Cesan al salir el Retrato. Poner una carta en juego bajo tu control desde el
  Castillo/Cementerio no es «ganar el control» y no se bloquea (glosario).
- **«Para afectarte tu oponente debe Desterrar una carta del tope de su
  Castillo».** Restriccion de jugador (`objetivo: "jugador"`, `prohibe:
  "ser_afectado"`, `alcance: "controlador"`). Se aplica como **proteccion plena
  del jugador** mientras el Retrato este en juego, dentro de la superficie que
  modela `_proteccion_jugador_omite`: Botar, Descartar, Robar forzado,
  Desterrar de Mano, Mirar Mano/Castillo rival, Mostrar Mano rival, Poner en
  Castillo desde Mano y Buscar en Castillo rival. **No** cubre restricciones
  continuas de accion impuestas por el oponente (#1213), `mirar` con
  `de: "elegir"` (#1108) ni busquedas con Castillo elegido al resolver; se
  registra como limitacion. No protege al oponente, no cubre las cartas en
  juego del controlador y no bloquea sus efectos propios.
- **Cambio de motor: proteccion continua del jugador en
  `_proteccion_jugador_omite`.** Ademas de `state.protecciones_jugador`
  (#254/#274), se consulta `continuas.restricciones_sobre_jugador(...,
  "ser_afectado")`. El controlador del efecto se toma en este orden:
  `controlador_fuente_capturado` (disparadas), `controlador_previo`,
  `en_curso[-1].controlador` y, por ultimo, `fuente.jugador_de_juego`. La
  precedencia importa: una disparada de salida resuelta dentro del efecto de
  otro jugador se atribuia al marco exterior y la proteccion omitia lo que no
  debia (regresion Dhampir #1181 cubierta). `desterrar` con
  `cada_jugador: true` sin `a` tambien se trata como `objetivos={0,1}` (forma
  de Lamec #131): el jugador protegido no Destierra, el controlador si.
- **Hallazgo de mantenimiento.** `game.py` tenia DOS definiciones de
  `_proteccion_jugador_omite` (la segunda, mas moderna, es la activa; la
  primera era codigo muerto). Se elimino la primera (cuerpo identico salvo la
  docstring) y se conserva la segunda. `jugador_protegido` sigue reflejando
  solo `state.protecciones_jugador`; se documenta como inconsistencia de API
  (no se usa para decisiones de juego).
- **Dictamen del especialista (2026-11-23):** confirmo la lectura de proteccion
  del JUGADOR y el default de proteccion plena (AMB-175), pero exigio el
  estado PARCIAL por coherencia con #254/#292, corregir la precedencia del
  controlador, tratar `desterrar cada_jugador` y ampliar pruebas (descartar,
  robar, mirar, Lamec-like, Dhampir, dos Retratos, Oro Pagado/Mano, cartas no
  protegidas, control propio). Todo aplicado; queda pendiente el pago
  alternativo y, como mejora, pasar el controlador de forma explicita desde
  `_aplicar_paso`.
- **Pruebas:** `tests/test_lote_dracula_96.py` (23).

### Lote 97 - #1042 Los Altos Solomonari (parcial)

- **Estado: PARCIAL.** El ETB genera un Oro virtual restringido a **JUGAR**
  Aliados o Totems (`accion: "jugar_carta"`, `tipos: ["Aliados","Totems"]`).
  Falta la parte «o utilizar habilidades» de esos mismos tipos: exige una
  accion de Oro `jugar_o_activar` y cablear el tipo/accion de la activacion en
  la ruta de pago (consulta, oferta, eleccion de creditos, cobro y
  revalidacion de planes Subir/Poner). El especialista estimo ~16 firmas y
  ~16 puntos de llamada en `oro_virtual.py`, `zones.py`, `costes.py` y
  `game.py`; se difiere a un sub-lote de nucleo dedicado para no mezclarlo con
  una carta de datos. `completo_carta: false` y el `pendiente` lo declara.
- **Cuando salga del juego, busca un Totem en tu Castillo y ponlo en tu Mano o
  Destierro.** Disparada `salida` con `elegir_entre` (mano/destierro) y dos
  `buscar` n=1, `castillo: propio`, `filtro: "totem"`. La eleccion es del
  controlador; el Castillo es privado, asi que la busqueda admite fallo
  voluntario. Si no hay Totem, el paso no mueve nada.
- **Tus demas Aliados y Totem no pueden ser convertidos ni cambiar de
  controlador.** Cuatro restricciones: `objetivo: "aliado"` y `"totem"` x
  `prohibe: "ser_convertido"` y `"ganar_control"`, todas con `alcance:
  "controlador"` y `excluye_fuente: true`. No alcanzan al propio Solomonari ni
  a las cartas del rival; cesan al salir o al perder la habilidad. La
  restriccion de control se consulta en `ganar_control`, `intercambiar_control`
  y el control por conversion; la de conversion en `_puede_convertirse`.
- **Diseno aplazado para el Oro de activaciones (registrado).** Valor
  `accion="jugar_o_activar"` en `RestriccionOroVirtual`, con
  `compatible(..., accion)`; los creditos `jugar_carta` existentes siguen
  rechazados en activaciones (no se amplia #1002/#1021/#1101). En las
  activaciones se pasaria `filtro_oro = _filtro_oro_para_jugar(definicion de la
  fuente)` y `accion_oro="activar"`, propagado por `planificar_consumo_oro_virtual`,
  `iterar/enumerar`, `_preparar_plan_oro`, `pagar_accion`, `puede_pagar_accion`,
  `estado_pago_oro`, `_validar_o_pedir_seleccion_oro_virtual` y los planes
  Subir/Poner. Pruebas minimas: Oro declarado, coste con accion no-Oro, Subir,
  Poner, recargo sin coste, activacion desde Cementerio/Destierro, respuesta,
  Fase Final y la regresion «credito jugar_carta no paga activacion».
- **Dictamen del especialista (2026-11-23):** confirmo que el cambio completo
  es viable pero de riesgo no bajo y recomendó no meterlo en este lote; dejar
  #1042 parcial con el Oro de jugar y anotar el diseno. Aplicado.
- **Cerrada por el lote 98** (accion de Oro `jugar_o_activar`).
- **Pruebas:** `tests/test_lote_dracula_97.py` (12 tras el lote 98).

### Lote 98 - Nucleo: accion de Oro `jugar_o_activar` (cierra #1042)

- **Motivo.** #1042 pide «genera un Oro para jugar o utilizar habilidades de
  Aliados o Totem». El motor solo modelaba creditos `jugar_carta` y la ruta de
  activacion pasaba `filtro_oro=""`, de modo que ningun credito restringido por
  tipo podia pagar una activacion. Se conecta la accion sin ampliar los
  creditos `jugar_carta` existentes (#1002/#1021/#1101 siguen siendo solo para
  jugar).
- **Modelo.** `RestriccionOroVirtual.accion` admite `"jugar_carta"` y
  `"jugar_o_activar"`. `compatible(..., accion="jugar_carta")`:
  `jugar_carta` solo vale para `jugar_carta`; `jugar_o_activar` vale para
  `jugar_carta` y `activar`; el credito libre vale siempre. El tipo/coste se
  sigue comprobando igual. `serializar_restriccion_oro` emite la accion real.
- **Propagacion.** `accion` viaja por `planificar_consumo_oro_virtual`,
  `iterar/enumerar/_primeras`, `PlayerState.planificar_consumo_oro_virtual`,
  `_preparar_plan_oro`, `_preparar_pago_subir/poner_en_castillo`, sus planes
  (`accion_oro` en `_PlanPagoSubir`/`_PlanPagoPonerEnCastillo`),
  `_validar_plan_pago_*`, `puede_pagar_accion`, `pagar_accion`,
  `estado_pago_oro`, `_validar_o_pedir_seleccion_oro_virtual` y `_pagar_coste`.
- **Activaciones.** Helper `_contexto_oro_activacion(inst)`:
  `filtro_oro = _filtro_oro_para_jugar(definicion_efectiva(inst))` y
  `accion="activar"`. Se pasa en `_evaluar_activacion`,
  `_activar_habilidad_en_marco` (consulta, oferta, eleccion de creditos,
  Subir/Poner, cobro y recargo) y `_acciones_habilidad_activada`
  (`estado_pago_oro`, `_preparar_plan_oro` y `_coste_objetivo_pagable`). La
  reanudacion reentra por `_activar_habilidad`, que vuelve a derivar el
  contexto: no se pierde en la eleccion de creditos.
- **Sin contexto (limitacion consciente).** Los costes genericos de efectos
  (`pagar_coste_y_jugar`, `_pagar_coste` fuera de activaciones) y las jugadas
  siguen con `accion="jugar_carta"` y filtro vacio: un credito
  `jugar_o_activar` no los paga. Es deliberado; el texto de #1042 solo alcanza
  jugar y activar Aliados/Totems.
- **Cierre de #1042.** El ETB declara `{"accion":"jugar_o_activar",
  "tipos":["Aliados","Totems"]}`; `completo_carta: true`. Un Aliado/Totem
  puede jugarse con el credito y activar su habilidad con el mismo credito; no
  paga Armas/Talismanes ni otro tipo, y un credito `jugar_carta` no paga
  activaciones (regresion cubierta).
- **Pruebas.** `tests/test_oro_jugar_o_activar.py` (6, nucleo) y
  `tests/test_lote_dracula_97.py` (12, incluye jugar y activar un Totem con el
  credito, tipos ajenos y credito `jugar_carta`).

### Lote 99 - #1066 Quincery Morris

- **Indestructible** es palabra clave impresa (`texto_flags`); no necesita
  programa. Protege de Destruir, no de Desterrar/Barajar/Subir. Si pierde la
  habilidad, deja de ser Indestructible (comportamiento normal).
- **«Puedes jugarlo al comienzo del bloqueo».** `momentos_jugar:
  ["bloqueo_defensor"]` (mismo criterio que #1067 Elijah/AMB-127): solo el
  DEFENSOR en la ventana de bloqueo; el jugador del turno ya puede jugarlo en
  su Vigilia normal, que no se restringe.
- **«No puedes controlar mas copias de este Aliado».** `limites: [{"tipo":
  "controlar_copias"}]` (mismo criterio que #1057): por nombre canonico y por
  jugador, solo copias EN JUEGO; impide jugarlo y ponerlo como Oro de turno.
  **Limitacion global registrada (AMB-060/AMB-207):** el limite es puerta de
  ENTRADA; no filtra `poner_en_juego` por efecto ni `ganar_control`. Es el
  pendiente ya documentado en `F4_oleada1_turno.md`; se mantiene el criterio de
  #1057 (completa) y se anota en el `pendiente`.
- **ETB obligatoria: Oro -> Robar -> Descartar.** `generar_oro` n=1 con
  `restriccion: {"accion":"jugar_o_activar","tipos":["Aliados"]}` (duracion
  `fin_turno` = «por el turno»); `robar` n=1; `descartar` n=1. El descarte es
  exacto 1 (no `hasta`) y lo elige el controlador; con Mano vacia registra
  `descarte_sin_cartas` y sigue. El robo que vaciara el Castillo es derrota
  antes del descarte (regla general). El credito no paga Armas/Talismanes ni
  Oros, y no lo puede usar el rival; no se excluye la fuente (el texto no dice
  «otro»).
- **Dictamen del especialista (2026-11-23):** confirmo el Oro unico
  `jugar_o_activar` Aliados, la duracion fin de turno, el orden obligatorio del
  ETB, la ventana `bloqueo_defensor`, el descarte exacto y la Indestructible
  impresa. Señalo el gap sistemico de `controlar_copias` (efecto/control) y
  pidio pruebas P0 (Indestructible funcional, sin carta que descartar, credito
  que no paga jugar Armas, cantidad/duracion, descarte obligatorio) y P1
  (Vigilia, control positivo de la activacion de Arma, rival). Todas
  incorporadas; el gap queda documentado.
- **Pruebas:** `tests/test_lote_dracula_99.py` (18).

### Lote 100 - #1069 Monjes Ortodoxos

- **Verbo de nucleo nuevo `usar_etb`.** «Utiliza la habilidad de un Totem ...
  como si estuviera entrando en juego» se modela volviendo a disparar el ETB
  PROPIO de una carta EN JUEGO. Se apoya en `Game.disparar_evento_lote("etb",
  (inst,))` y NO en `_registrar_y_disparar_etb`: la segunda ruta trata la carta
  como una entrada real, vuelve a registrar sus habilidades y abre los
  observadores `entrada` de otras cartas (#1205 Karnstein, #1093 Zana), que no
  deben reaccionar porque nadie esta entrando. El verbo tampoco mueve la carta.
- **La habilidad utilizable es el `etb`, no el `entrada`.** El `entrada` es un
  observador de OTROS hechos («cuando esta u otra carta entre»), no la
  habilidad propia de la carta que entra. La ranura exige un ETB propio
  registrado y que el Totem pueda dispararlo ahora (silencio, Fuerza 0,
  restricciones `disparar`): filtro `totem_coste_2_o_menos_con_etb`. Asi no se
  gasta la eleccion en un Totem sin ETB (#1017, #1176, #1177...) o silenciado.
- **Limite por defecto de DAR 7.5.** El coordinador marca el uso de la
  habilidad: si el ETB del Totem ya se uso este turno, el segundo uso se
  descarta y no hay resolucion doble. Usar el ETB por Monjes no dispara el
  `entrada` de Karnstein ni vuelve a registrarlo.
- **V1 conservadora: Totem PROPIO y EN JUEGO.** El texto literal dice «un
  Totem», sin «que controles», pero permitir el rival obliga a decidir bajo que
  jugador se resuelve el ETB y a auditar las restricciones atadas al
  controlador de la fuente. Se adopta `de: "propio"` (subconjunto fiel del
  literal) y se registra en AMB-208.
- **ETB modal opcional.** `opcional: true` + `modos_declaracion` (dos modos,
  como #1105/#1008): `usar_totem` (ranura `n=1, minimo=1` + `usar_etb`) o
  `oro_totem` (`generar_oro` n=1 con `restriccion: {"accion": "jugar_carta",
  "tipos": ["Totems"]}`). No se usa `jugar_o_activar`: el texto dice «para
  jugar Totem», no «jugar o activar», asi que el credito no paga activaciones
  (si paga jugar un Totem de la Mano o con Exhumar). Duracion por defecto
  `fin_turno` = «por el turno».
- **Segunda clausula.** Activada una vez por turno con ranura `n=1, minimo=0`
  (`hasta un Totem de tu Cementerio`): `conceder_keyword` Exhumar con duracion
  `turno` + `robar 2`. Con 0 elegidos no concede nada y roba igual (la ranura
  `minimo: 0` se resuelve al 100 % sin elegir). Solo Cementerio PROPIO y
  efectos medidos sobre el tipo efectivo. Por defecto la activada se ofrece en
  la Vigilia propia y en la Guerra de Talismanes; no en el turno rival.
- **Dictamen del especialista (2026-11-23).** Confirmo que el ETB propio se
  reutiliza con `disparar_evento_lote`, que no debe usarse
  `_registrar_y_disparar_etb`, que la V1 de Totem propio evita la ambiguedad de
  control, que el Oro es `jugar_carta` y que la segunda clausula es data-only.
  Recomendo el filtro de ranura con ETB y silencio y las pruebas P0 (no mover
  el Totem, ETB con elecciones, no disparar observadores, limite DAR 7.5, los
  dos modos y la activada 0..1). Todas incorporadas.
- **Pruebas:** `tests/test_lote_dracula_100.py` (18) y
  `tests/test_usar_etb.py` (5 de nucleo).

### Lote 101 - #1208 Culto a la Muerte

- **«Unica»** es palabra clave impresa (`texto_flags & KW_UNICA`): el
  validador de mazos limita a una copia por nombre. No requiere `limites` (el
  texto no dice «no puedes controlar mas copias»).
- **Modo 1 (data-only): Anula y Destierra.** La ranura es `jugada_en_curso`
  con `respuesta: {categoria: anular}` y filtro `no_aliado_coste_2_o_menos`.
  El «y Destierra esa carta» se modela con `anular` + `destino: "destierro"`
  (precedente #0096 Expulsar el Mal, CP-084): el destino prevalece en el Paso
  E de la carta anulada. NO se usa un `desterrar` posterior: tras anular, la
  captura deja de estar vigente (`ya_anulada`) y, si el `anular` falla por
  inmunidad/prevencion, se desterraria una carta que no fue anulada. El coste
  se mide con el coste B1 del marco, no con el impreso (una carta de coste 3
  jugada por 2 si es objetivo; una de coste 2 con recargo B1=3 no lo es).
- **Modo 2 (cambio de nucleo): Cancela y prohibe el nombre al oponente.**
  `cancelar` gana `prohibe_activar_nombre` y `prohibe_activar_alcance`
  (`rival` por defecto; `ambos` conserva el comportamiento global). La regla
  se registra SOLO en la rama en la que `_marcar_habilidad_cancelada` se
  aplico: si la cancelacion falla por inmunidad, prevencion o revalidacion,
  no se prohibe nada. Usa el nombre EFECTIVO de la fuente cancelada y caduca
  al final del turno (`hasta_turno = turno + 1`). Con `alcance="rival"`
  `Game.activacion_prohibida_por_nombre` excluye al jugador que lanzo el
  efecto; las reglas sin `alcance` (formato historico de #1046 Sombra Eterea)
  siguen siendo globales. La respuesta `cancelar` se ofrece solo contra una
  habilidad en curso (`habilidad_en_curso`, `zonas_fuente: cualquiera`), no
  contra una jugada; y el modo `anular` solo contra una jugada. El motor
  autoselecciona el modo aplicable al tipo de marco, como #1209.
- **Dictamen del especialista (2026-11-23).** Confirmo el modo 1 data-only con
  `destino: destierro`; que el modo 2 no era completo sin derivar el nombre de
  la habilidad cancelada y acotar la prohibicion al oponente; y recomendo
  extender `cancelar` (no `nombrar`) para registrar la regla en el mismo punto
  de exito. Senalo el ambito `rival` via `inst.jugador_de_juego`, la caducidad
  por `hasta_turno`, y la necesidad de no romper #1046. Todo incorporado.
- **Pruebas:** `tests/test_lote_dracula_101.py` (11) y
  `tests/test_cancelar_prohibir_nombre.py` (5 de nucleo), mas la regresion de
  #1046 en `tests/test_lote_dracula_68.py`.

### Lote 102 - #1009/#1028 El Conde Dracula (reimpresion)

- **Dos activadas, no tres.** La tercera frase («Destierra dos cartas del fondo
  de un Castillo») es el **efecto final obligatorio de la segunda activada**,
  no un coste ni una activada independiente. No tiene ventana propia; el repo
  ya trata asi las frases imperativas sueltas que siguen a una habilidad
  (#1191 Ursitoare, #1182 Cazador Zungaro), mientras que los costes se
  imprimen antes o con «para». Queda registrado en AMB-210.
- **Contadores separados.** A («Una vez por turno») usa
  `una_vez_por_turno: true` y las ventanas por defecto (Vigilia propia +
  Guerra de cualquier turno): puede usarse en la Guerra del turno rival. B
  («Una vez en tu turno») usa `una_vez_por_turno: true` + `limite:
  "en_tu_turno"` (precedente #1192 Upir): solo en el turno del controlador.
  Las tres opciones de B comparten `clave` y, por tanto, contador.
- **A: buscar y jugar gratis.** `buscar` n=1, `origen: castillo_propio`,
  `destino: "jugar"`, `filtro: "aliado_coste_1"`,
  `autorizar_jugar_desde_origen: true` y `sin_pagar_coste_impreso: true`
  (precedente #1097 Moroi). No se usa `sin_coste` (ese paga el coste
  alternativo). La jugada es ordinaria: dispara ETB, abre Paso D y puede ser
  Anulada. Si no hay Aliado de coste 1, la activada se ofrece igual (zona
  privada) y falla voluntariamente barajando el Castillo.
- **B: opciones mixtas.** `opciones` con `anular` (`respuesta: {categoria:
  "anular", filtro: "talisman"}`, ranura `jugada_en_curso`), `robar` n=2 y
  `furia` (`conceder_keyword duracion: "turno"` sobre un Aliado en juego de
  cualquiera). La opcion `anular` solo se ofrece en el Paso D y solo en el
  turno propio por el `limite`; en Vigilia/Guerra solo aparecen `robar` y
  `furia`. Precedentes #0250 La Ultima Bestia y #0258 Ciudad de los Cesares.
- **Destierro del fondo.** `elegir_entre` propio/rival + `desterrar` n=2 con
  `zonas: ["fondo_castillo"]` y `a: "controlador"`/`"rival"` (precedentes
  #0092 Samael, #1071 Novias, #1192 Upir). Toma las DOS ULTIMAS del Castillo
  elegido; el jugador elige el Castillo, no las cartas. Con 0/1 cartas
  destierra lo que haya (la lectura como coste haria la activada no
  disponible con menos de 2; se descarta por AMB-210).
- **Reimpresion #1028.** Mismo texto y mismas `activadas` que #1009 (patron
  #1008/#1027): el motor indexa habilidades por `def_id` y no comparte
  programas. Cada numero tiene sus propios `test_cNNNN_*`; el manifiesto las
  cuenta como dos cartas completas.
- **Palabras clave impresas:** Exhumar e Indestructible desde la base
  (`palabras_clave`), sin programa.
- **Dictamen del especialista (2026-11-23).** Confirmo las dos activadas, la
  tercera frase como efecto final, los contadores separados, el `buscar` de
  #1097, las `opciones` mixtas con respuesta, el `elegir_entre` del fondo y
  que todo es data-only. Recomendo implementar las dos cartas en el mismo
  lote. Todo incorporado.
- **Pruebas:** `tests/test_lote_dracula_102.py` (15 de #1009 + 4 de #1028).

### Lote 103 - #1193 Zagovornik

- **Dos bloques**: una activada (clausulas 1 y 2) y una continua (clausula 3).
  La tercera frase es una continua de la carta en juego, sin ETB ni activada
  (precedente literal #0016/#0031 Semyazza).
- **Buscar en el Castillo privado.** `buscar` n=1, `origen:
  castillo_propio`, `destino: "cementerio"`, `filtro: "talisman"`, `hasta:
  true`. La eleccion es 0..1 (el Castillo es zona privada; el minimo exigible
  es 0), baraja siempre el resto y **revela publicamente** la carta elegida
  (`revelar_busqueda_filtrada`, porque hay que demostrar la cualidad). Si no
  hay Talismanes, no hay eleccion: registra `buscar_resuelto` con
  `sin_candidatas` y baraja; no es error.
- **Sobre ESA copia.** `registro_pasos` abierto alrededor del `buscar`; los
  verbos `conceder_keyword` y `reducir_coste_jugar` reciben `carta: {"paso":
  "talisman_buscado", "de_zona": ["Castillo"], "a_zona": ["Cementerio"]}`. Se
  revalida que la copia sigue siendo la que se movio; si no, no se concede
  nada (CP-041). No se usa `por_cada_elegida`: el registro se pierde al
  reanudar tras la eleccion (limitacion general registrada).
- **Exhumar por el turno.** `conceder_keyword` Exhumar `duracion: "turno"`
  sobre la copia; se pierde al cambiar de zona y caduca en la Fase Final.
- **Reduccion B1 por copia (cambio de nucleo).** Verbo nuevo
  `reducir_coste_jugar`: instala `cards.EFECTO_REDUCCION_JUGAR` en la copia
  (n=1, minimo=1, duracion turno) y `Game.coste_efectivo` la suma a las demas
  reducciones B1. El suelo es el MENOR de los minimos concurrentes (CP-088),
  no sube nunca el coste y no alcanza a `solo_coste_impreso` ni a
  `prohibe_reducir_costes`. `conceder_keyword` acepta `carta: {"paso": ...}`
  igual que `perder_habilidad` (mismo `_carta_de_referencia`).
- **Continua.** `ambito: "aliados_oponentes"` y `efectos: [{tipo: "fuerza",
  valor: -2}]`; solo rige mientras Zagovornik esta en juego y la Fuerza no
  baja de 0.
- **Ventana.** `una_vez_por_turno` sin `momentos` (CP-055): Vigilia propia y
  Guerra de cualquier turno. El texto no dice «en tu turno».
- **Aviso de datos (no se toca CardDb, AGENTS 1.1).** La base trae
  `palabras_clave = "Exhumar"` para #1193 por su propio texto; no condiciona
  la implementacion, pero un test no debe afirmar lo contrario.
- **Dictamen del especialista (2026-11-24).** Confirmo la continua, el
  `buscar` 0..1 con revelacion, que el descuento por copia no era data-only y
  el plan minimo de nucleo (efecto en la copia, lectura en `coste_efectivo`,
  `{"paso": ...}` en `conceder_keyword`). Recomendo L4 por tocar costes. Todo
  incorporado.
- **Pruebas:** `tests/test_lote_dracula_103.py` (20) y
  `tests/test_reduccion_coste_carta.py` (8 de nucleo).

### Lote 104 - #1233 Chestnut Hill

- **Es una respuesta de una carta EN JUEGO**, no un disparador. El motor no
  tiene evento «va a salir del juego» (los disparadores `salida` son
  posteriores); el modelo es `respuesta: {categoria: "prevenir", evento:
  "salir_del_juego"}` en el Paso D, con ranura `accion_prevenible` (precedente
  #1041 Abraham Van Helsing y #268 Jinete del Hambre).
- **«Efecto oponente»** se modela con `origen: "oponente"` (el motor no
  distingue efectos con marco de la destruccion de combate del rival; CP-079).
  Se adopta la lectura amplia y se registra en AMB-212.
- **«Hasta dos veces por turno»**: `veces_por_turno: 2` (mecanismo existente,
  #1113). Es por copia fisica y por clave, y como maximo UNA respuesta por
  ventana (ECL-004 Q1): los dos usos exigen dos ventanas distintas.
- **Dado al resolver, nunca al ofrecer.** `tirar_dados` n=1 caras=6 y `si` con
  `dados_paridad: par`; la oferta (`respuestas_legales`/`acciones_legales`) es
  pura y no consume RNG. La rama `si_no` (`desterrar` n=2 del tope del Castillo
  rival) se ejecuta aunque la prevencion quede sin efecto (criterio de #268).
- **Cambio de nucleo minimo y acotado.** `Game._pasos_planos_habilidad` gana
  `ramas_si=False`; con `True` desciende por `entonces`/`si_no`. Solo lo usa
  `_ranuras_de_habilidad` (validacion de `ref` de activadas): antes una `ref`
  dentro de `si` no se validaba como paso y el total no cuadraba. Las rutas de
  `acciones_previstas` y del umbral siguen con `ramas_si=False` (no deben
  prever ramas condicionales inciertas). Las `ref` dentro de `elegir_entre` y
  demas constructores siguen rechazadas.
- **Dictamen del especialista (2026-11-24).** Confirmo la respuesta
  `prevenir`/`salir_del_juego`, `veces_por_turno: 2`, el dado con
  `dados_paridad`, el orden `tirar_dados` -> `si` y que la rama impar resuelve
  aunque la prevencion falle. Recomendo el cambio acotado de validador y L4.
  Todo incorporado.
- **Pruebas:** `tests/test_lote_dracula_104.py` (11) y
  `tests/test_refs_en_si_activadas.py` (2 de nucleo).

### Lote 105 - #1063 Amo de las Cadenas

- **Cuatro clausulas**: limite de copias, disparada al buscar un Aliado, disparada
  al atacar y restriccion de no portar Armas.
- **Limite de copias**: `limites: [{"tipo": "controlar_copias"}]`, igual que
  #1057/#1066. Es puerta de ENTRADA (AMB-060/AMB-207): impide jugarlo y ponerlo
  como Oro de turno; no filtra `poner_en_juego` ni `ganar_control`.
- **«Cuando busques un Aliado»**: el evento `buscar` no llevaba el filtro de la
  busqueda. Se anade un `hecho` al evento con `tipo` (aliado o no) y el jugador
  que busca; el disparador declara `cuando: {jugador: "propio", tipos:
  ["aliado"]}` y `desde_zonas: ["Mano"]`. `_preparar_evento_lote` consulta los
  disparadores DECLARADOS para cartas fuera de juego (la Mano) y evalua
  `cuando` por observador (`_relativo_a`). Criterio de «busqueda de Aliado»:
  **el filtro no admite ninguna carta que no sea Aliado y admite al menos un
  Aliado** (helper `_busqueda_solo_aliados`). Las busquedas sin filtro o mixtas
  no disparan (AMB-213).
- **Jugar desde la Mano sin coste**: `jugar` con `carta: "fuente"`, `origen:
  "mano"` y `sin_coste: true` (el parametro de `buscar` es
  `sin_pagar_coste_impreso`; `sin_coste` es el de `jugar`). Se pagan los
  recargos B2 y se respetan los limites de jugadas sin coste (AMB-124). La
  condicion `fuente_en_zona: ["mano"]` evita ofrecerlo cuando ya esta en juego.
- **«Cuando ataca»**: disparada `ataque` opcional con ranura `de: "rival"`,
  `zonas: ["linea_defensa"]`, `filtro: "aliado"`, `n: 1, minimo: 0` y
  `elegir_bloqueador` con `carta: {ref}`. El atacante por defecto es la fuente
  (Aliado), sin declarar `atacante` (a diferencia de #1040). Si no puede
  bloquear, registra `bloqueo_forzado_omitido`.
- **No puede portar Armas**: `restricciones` con `objetivo: "propia"` y
  `prohibe: "portar_arma"` (precedente #129 Los Senalados).
- **Dictamen del especialista (2026-11-24).** Confirmo que 3 de 4 clausulas
  eran data-only, que el `jugar` gratis usa `sin_coste`, que
  `elegir_bloqueador` funciona sobre el Aliado atacante y que «no portar Armas»
  es la restriccion `propia/portar_arma`. Recomendo el cambio acotado del
  evento `buscar` (hecho + `cuando` + disparadores declarados desde la Mano) y
  L4. Todo incorporado.
- **Pruebas:** `tests/test_lote_dracula_105.py` (13).

### Lote 106 - #1004/#1023 Angel Jeremiel (reimpresion)

- **Dos clausulas**: ETB del rival eligiendo 2 cartas de su Mano y activada
  una vez por turno de destruir un Totem para ganar el control.
- **ETB data-only**: `poner_en_juego` con `n: 2`, `desde: "mano_rival"`,
  `quien_elige: "rival"`, `destinatario: "controlador"` y `conversion: {a:
  "totem", sin_habilidad: true, entrada_como: "convertido"}`. Las cartas
  entran bajo tu control, **conservan su dueno**, se convierten en Totems sin
  habilidad permanentes y **no disparan su ETB impreso**. La eleccion es
  privada del rival (sin `mostrar_carta`); las elegidas se revelan al entrar.
- **Zona**: el texto dice «Linea de Defensa», pero el DAR fija que los Totems
  entran en la **Linea de Apoyo**; el motor mapea `TOTEM -> LINEA_APOYO` y la
  conversion reubica. Se registra en AMB-214.
- **Activada**: dos ranuras (`totem` propio en Apoyo, `rival` en juego de
  coste impreso <= el del Totem via `coste_no_mayor_que`). El programa
  `destruir` el Totem y, **solo si se destruyo** (`hecho_previo`), `ganar_control`
  del objetivo. Es la variante efecto, no coste: el motor no liga hoy un coste
  `destruir` a una ranura del tope; se documenta en AMB-215. Si el Totem no se
  destruye (Indestructible sobrevenido, prevencion), no hay control.
- **Coste impreso**: `coste_no_mayor_que` mide el coste IMPRESO (precedente
  #1191 Ursitoare), no el coste en juego ni el B1. Un Oro no tiene coste y no
  es candidato.
- **Control permanente**; si el objetivo estaba en la Linea de Ataque, pasa a
  la Linea de Defensa del nuevo controlador. Un Arma sin portador no puede
  tomarse (limitacion documentada; no se inventa ranura de portador).
- **Reimpresion #1023**: cuerpo y `activadas` identicos; tests propios.
- **Dictamen del especialista (2026-11-24).** Confirmo que el ETB era
  data-only (incluido `destinatario: "controlador"` y la conversion), el tope
  `coste_no_mayor_que` con coste impreso, y que la variante coste exigia un
  cambio de nucleo amplio (costes + activacion + umbral + uso de ranura).
  Recomendo la variante efecto con `hecho_previo` y registrar AMB-214/215.
  Todo incorporado.
- **Pruebas:** `tests/test_lote_dracula_106.py` (17).

### Lote 107 - #1232 Maldicion Vudu

- **Talisman normal** (coste 0) que se resuelve, va al Cementerio y conserva
  alli su disparada de Fase Final y su activada. Todo data-only.
- **Solo en tu turno**: `condicion_jugar: {tipo: "turno_propio"}`. No se usa
  `momentos` comun porque el Talisman tiene un modo de respuesta y el motor
  prohibe `respuesta` + `momentos` en la misma declaracion.
- **Dos modos** (`elige: 1`): `cancelar_habilidad` como respuesta
  (`categoria: "cancelar"`, ranura `habilidad_en_curso`, `zonas_fuente:
  cualquiera`) y `perder_habilidad` libre sobre una carta en juego por el
  turno. Es el patron mixto de #1171 Mala Flecha; el motor ofrece el modo de
  respuesta solo en el Paso D y el libre solo en juego normal.
- **Fase Final desde el Cementerio**: disparada `evento: "fase_final"`,
  `turno: "propio"`, `desde_zonas: ["Cementerio"]` (precedente #191 Malleus),
  con `poner_en_oro_pagado` desde la Reserva. El verbo no tiene `todas`: se da
  una cantidad que cubre todas las candidatas (`conteo` de Oros propios); el
  selector mueve las de la Reserva y deja intactas las ya pagadas. No es un
  `retardar` (ese se ejecutaria una sola vez y sobreviviria al destierro).
- **Activada desde el Cementerio**: `zona: "cementerio"`, coste
  `{tipo: "accion", accion: "desterrar", fuente: true}` y dos `opciones`:
  `barajar` (`objetivo: "cementerio"`, `de: "elegir"`) o `desterrar`
  (`zonas: ["cementerio"]`, `a: "ambos"`). La fuente se destierra como coste y
  no es candidata del propio efecto.
- **Criterio de «todos los Oros»**: cantidad superior al numero de candidatas;
  no es un cambio de comportamiento. Los Oros de prueba (`def_id < 0`) no
  cuentan para `conteo`; los tests usan Oros reales. Se registra en AMB-216.
- **Dictamen del especialista (2026-11-24).** Confirmo las cinco piezas como
  data-only: `condicion_jugar`, modos mixtos respuesta/libre, `fase_final`
  desde Cementerio, `poner_en_oro_pagado` con cantidad superior y activada
  modal desde Cementerio. Recomendo implementarla ya (la mas barata frente a
  #1076/#1201/#1214/#1237). Todo incorporado.
- **Pruebas:** `tests/test_lote_dracula_107.py` (13).

### Lote 108 - #1068 Mina Murray

- **Limite de copias**: `limites: [{"tipo": "controlar_copias"}]` (puerta de
  ENTRADA; AMB-060/AMB-207).
- **ETB y salida**: dos disparadas (`evento: "etb"` y `"salida"`) con dos
  `modos_declaracion` (`indestructible` / `indesterrable`), cada uno con una
  ranura `aliado_o_totem` propia y `conceder_keyword` con `duracion:
  "permanente"`. El efecto se purga al cambiar de zona, que es exactamente
  «mientras esté en juego». La eleccion del objetivo es del controlador.
- **Alcance del objetivo**: «un Aliado o Totem» se interpreta como **propio**
  (V1 conservadora): es un efecto de apoyo y no dice «oponente»; se permite
  elegir a la propia Mina (no lleva `excluir_fuente`). Se registra en AMB-217.
- **Dano directo de tus Totems +2**: nueva aura continua con
  `Aura.bonus_dano_directo`, `ambito: "cartas_propias"` y `filtro: {"tipo":
  "totem"}`. La lee `Game.bonus_dano_fuente` al resolver el `botar` de una
  fuente alcanzada; es continua mientras Mina esta en juego, a diferencia del
  incremento puntual `bonus_dano_sello` (#140). Sin `zonas`, solo alcanza
  Totems en juego.
- **Dictamen del especialista (2026-11-24).** No hubo consulta especifica de
  esta carta: se verifico que las tres piezas estaban soportadas salvo el
  aumento del dano directo por Totems. Se generalizo el mecanismo existente
  (`bonus_dano_sello`) con un campo de aura, sin tocar costes, combate ni
  ventanas.
- **Pruebas:** `tests/test_lote_dracula_108.py` (10).

### Lote 109 - #1187 Romualdito

- **Clausula 1 (Vigilia)**: disparador `comienzo_vigilia` con `turno: "propio"`
  y condicion `carta_en_zona` (`reserva_oro`, `de: "oro"`, `negar: true`,
  `excluir_fuente: true`). Si se cumple, `elegir_entre` propio/rival y
  `desterrar` 2 del `tope_castillo`; despues `desterrar` 1 de `cementerio`
  con `a: "ambos"` y `hasta: true` (0..1). Es **data-only**: reutiliza el
  idioma de #1226 (elegir Castillo), #1121 (tope) y #1115/#1117 (cementerio
  `hasta`). El `excluir_fuente` es imprescindible: Romualdito esta en la
  Reserva y no debe contar como «otro Oro».
- **Clausula 2 (prevencion)**: activada de respuesta `prevenir` con ranura
  `accion_prevenible` (`de: "cualquiera"`, `filtro: "aliado"`) y el nuevo
  campo **`verbos`** = `["destruir", "convertir", "ganar_control",
  "intercambiar_control"]`. El programa convierte la fuente a Oro sin
  habilidad (`convertir` permanente) y luego `prevenir` al Aliado elegido.
- **Nucleo (F5, acotado)**: `ganar_control` e `intercambiar_control` se
  anaden a `Game._VERBOS_AFECTAN_CARTA` (la aplicacion ya consultaba
  `puede_ser_afectado`; faltaba la prevision del Paso D) y la ranura
  `accion_prevenible` admite `verbos` para acotar la oferta a los verbos que
  el texto protege. Sin `verbos` el comportamiento previo no cambia.
- **Conversion como efecto, no como coste**: el motor no tiene coste
  `convertir`; se modela como primer paso del programa, con el precedente
  exacto #0301 Escritura Sagrada. Desviacion documentada en AMB-218: si la
  respuesta fuera Anulada, la conversion no se paga.
- **Dictamen del especialista (2026-11-24)**: recomendacion de #1187 por ser
  la de menor nucleo (2 puntos puros) frente a #1035 (reparto de Fuerza),
  #1076 (3 primitivas) y #1126 (regla global con cupo por tipo). Verificado
  end-to-end que `ganar_control` ya se previene en la aplicacion y que el
  unico hueco era la oferta del Paso D.
- **Pruebas:** `tests/test_lote_dracula_109.py` (18).

### Lote 110 - #1085 Manicomio

- **Clausula 1 (mostrar)**: activada `una_vez_por_turno` con `mostrar`
  (`objetivo: "castillo"`, `de: "propio"`,
  `requisitos: [{"filtro": "aliado_coste_2_o_menos", "destino": "mano"}]`).
  Es **data-only** y replica el patron ya probado de #1049 El Demeter.
- **Clausula 2 (dado)**: nueva regla continua `dado_sin_etb` en el aura
  (`ambito: "aliados_todos"`, `filtro: {"tipo": "aliado", "coste_max": 2}`).
  La lee `continuas.dado_sin_etb_que_afecta` y la aplica
  `Game._resolver_entrada_jugada`: al JUGAR un Aliado alcanzado se lanza
  `game.rng.dice(6)` (log `tirar_dados`, motivo `manicomio_entrada`); con
  impar se llama a `_registrar_y_disparar_etb(..., con_etb_propio=False)`,
  que suprime solo el ETB propio y conserva continuas, activadas y
  observadores externos.
- **No afecta a `poner_en_juego`** (no es «jugar») ni a Tótems/Armas/Oros.
  Aplica a ambos jugadores y usa el coste IMPRESO. Varias copias no acumulan
  tiradas (`dado_sin_etb_que_afecta` devuelve la primera regla).
- **Dictamen del especialista (2026-11-24)**: recomendacion de #1085 como la
  carta pendiente de menor nucleo real con el texto impreso (un unico gancho
  localizado en la entrada; sin evento nuevo, sin APNAP, sin costes), frente a
  #1237 (evento global de Cementerio), #1055/#1007 (varios cambios) y #1048
  (recargo de mirar sin punto de pago).
- **Pruebas:** `tests/test_lote_dracula_110.py` (15).

### Lote 111 - #1189 Vukodlak

- **Disparadores**: `etb` y `comienzo_turno` con `turno: "ambos"`. Ambos
  abren un `elegir_entre` con `registrar: "vukodlak_efecto"` y dos opciones
  (`furia` / `defensa`) condicionadas por `opcion_elegida` con
  `turno: "anterior"` y `negar: true`: no se ofrece la elegida en el turno
  ordinal anterior. La memoria se guarda en la copia
  (`EfectoTemporal` con clave `opcion_elegida`), se reemplaza al elegir y se
  purga al salir de juego, de modo que una copia nueva no recuerda nada.
- **Opcion Furia**: `modificar_fuerza` +2 por el turno, `conceder_keyword`
  Furia e Imbloqueable por el turno y `descartar` 1 de la Mano. Furia NO es
  palabra clave impresa en esta carta: solo se concede al elegir esta opcion.
- **Opcion Defensa**: `modificar_fuerza` -1 por el turno, Indestructible e
  Indesterrable por el turno.
- **Nucleo (F5, aditivo)**: constante `EFECTO_OPCION_ELEGIDA`; condicion
  declarativa `opcion_elegida` (validacion + evaluador puro); en
  `efectos.elegir_entre`, filtrado de opciones por `condicion`, no-op si no
  queda ninguna, eleccion de una sola opcion cuando el filtro la deja sola y
  `registrar` de la opcion elegida en la fuente. Se corrige ademas la
  resolucion de `carta: "fuente"` en `_aplicar_paso` para que use el contexto
  completo (necesario tras una eleccion). Sin `condicion` ni `registrar`, el
  comportamiento de `elegir_entre` es el historico.
- **Dictamen del especialista (2026-11-24)**: no queda ninguna carta data-only
  pura en Dracula; #1189 es la de menor nucleo (memoria de opcion, sin
  movimiento/APNAP/RNG/costes), por delante de #1104 (invariantes de Armas) y
  #1015 (conteo por nombre).
- **Pruebas:** `tests/test_lote_dracula_111.py` (13).

### Lote 112 - #1031 Vínculo de Sangre

- **Al jugarlo se destierra**: `destino_final: "destierro"` en la resolucion
  del Talisman (precedente #1171/#1016/#1203).
- **Elige dos cartas propias que no sean Oro**: ranura de Paso A `n: 2`,
  `minimo: 2`, `de: "propio"`, `filtro: "no_oro"`, zonas de las tres lineas.
  Sin dos candidatas legales el Talisman no puede jugarse.
- **Recargo B2 del par**: nuevo verbo `recargo_afectar_pareja` y estado
  `state.recargos_afectar` con `objetivo_uids` (tupla). Mientras las dos
  cartas sigan en juego, una jugada/activacion del oponente que declare como
  objetivo a cualquiera de ellas cuesta +1 Oro, UNA sola vez por
  jugada/activacion (modelo AMB-078). Si el par se rompe, el recargo queda
  inerte y se purga al cierre del turno. Solo alcanza a las cartas mientras
  las controle quien resolvio el Vinculo.
- **Baraja hasta tres de los Cementerios y Roba dos**: `barajar`
  (`objetivo: "cementerio"`, `de: "cualquiera"`, `hasta: true`) y `robar 2`.
  Data-only.
- **Nucleo (F5, aditivo)**: `_recargos_afectar_vigentes`, `recargo_por_afectar`
  y `recargo_afectar_max` aceptan el par (`objetivo_uids`); nuevo
  `Game.conceder_recargo_afectar_pareja`; purga del par en el cierre del
  turno; verbo `recargo_afectar_pareja` en `efectos.py` (dispatcher,
  inmunidad y tabla `EFECTOS`). Los caminos de #037 (temporal), #183
  (continua con filtro) y #1123 (continua de portador) no cambian.
- **Dictamen del especialista (2026-11-24)**: #1104 se descarta (categoria de
  respuesta nueva + filtro de portador + verbo de reasignacion) y #1015
  (busqueda por el nombre de una carta movida + conteo por nombre + 3 AMB).
  #1031 es la de menor riesgo real: una sola mecanica acotada, sin tocar
  `elegir_entre`, condiciones, movimiento, APNAP ni RNG.
- **Pruebas:** `tests/test_lote_dracula_112.py` (11).

### Lote 113 - #1003 Balaur

- **Oro al atacar, entrar o salir**: tres disparadores (`etb`, `ataque`,
  `salida`) con `poner_en_oro_pagado` (`n: 1`, `filtro: "oro"`,
  `desde: "mano_o_cementerio"`). Obligatorio en la medida de lo posible: sin
  Oro no abre eleccion.
- **Recargo al oponente por jugar coste 0**: `modificadores_coste` con
  `aplica: "jugar"`, `objetivo: {"quien": "oponentes", "filtro": "coste_0"}`.
  Data-only (el motor ya lo soportaba para jugar).
- **Recargo al oponente por habilidades de cartas fuera del juego o de coste
  0**: `modificadores_coste` con `aplica: "habilidades"` y el filtro nuevo
  `fuera_del_juego_o_coste_0`. Nucleo: `coste_adicional_continuo` acepta
  `aplica`; `Game._coste_adicional_temporal` suma el termino declarativo para
  `aplica != "jugar"`; y la ruta de pago de una activada SIN coste declarado
  cobra `_coste_adicional_temporal(..., "habilidades")` (antes solo se
  comprobaba al ofrecer y no se pagaba).
- **Dano de combate al Destierro**: continua `ambito: "solo_fuente"` con
  `{"tipo": "dano_combate", "destino": "destierro"}`. Data-only.
- **Eficiencia #1003/#1022**: el texto impreso de #1022 Balaur es identico;
  el lote 114 reutiliza el mismo JSON cambiando solo `codigo_coleccion` y
  `numero_archivo`, sin tocar el motor.
- **Dictamen del especialista (2026-11-24)**: #1003 es la pendiente de menor
  riesgo real (+32/-4 lineas, solo costes) y forma par casi gratis con #1022;
  se descartan para este lote #1104 (categoria de respuesta nueva) y #1015
  (busqueda/conteo por nombre y 3 AMB).
- **Pruebas:** `tests/test_lote_dracula_113.py` (15).

### Lote 114 - #1022 Balaur (reimpresión)

- **Misma carta que #1003**: el texto impreso de #1022 es idéntico al de
  #1003. Se reutiliza el JSON completo (tres disparadores de Oro, continua de
  daño al Destierro y los dos `modificadores_coste`) cambiando solo
  `codigo_coleccion` (`DRAC 003-109 U`) y `numero_archivo` (22).
- **Sin cambios de motor**: las primitivas ya entraron en el lote 113
  (`fuera_del_juego_o_coste_0`, `aplica: "habilidades"` y el cobro del
  recargo en activadas sin coste declarado).
- **Decisiones interpretativas**: las mismas que #1003, AMB-227…AMB-232.
- **Pruebas:** `tests/test_lote_dracula_114.py` (15), espejo de las de #1003
  más la comprobación de que ambos textos son iguales.

### Lote 115 - #1015 Mordida de Vampiro

- **Al jugarlo se destierra**: `destino_final: "destierro"`.
- **Baraja o Destierra una carta de coste 2 o menos**: el controlador elige en
  el Paso A (`modos_declaracion`); un Talisman no admite `elegir_entre` del
  controlador (CP-081). Cuatro modos combinan Barajar/Destierra con el Castillo
  del fondo (propio/rival). La carta es de cualquier jugador y de cualquier
  zona en juego (`a: "ambos"` / `controlador: "cualquiera"`).
- **Busca una copia de esa carta en un Castillo y la destierra**: nuevo
  parametro `nombre_de_paso` de `buscar_castillo` (`{"paso": "mordida_carta"}`),
  que toma el nombre de la carta movida por el paso registrado y excluye la
  propia carta. La busqueda cubre los dos Castillos (`origenes`). Nucleo
  pequeno y hoja (sin efectos laterales).
- **Destierra una carta del fondo de un Castillo mas una por cada otra
  Mordida de Vampiro en tu Destierro**: `desterrar` con
  `n: {"tipo": "conteo", "zona": "destierro", "a": "propio", "filtro":
  "copia_de_mordida_de_vampiro", "sumar": 1}` y `zonas: ["fondo_castillo"]`.
  El filtro nuevo `copia_de_mordida_de_vampiro` compara por NOMBRE (AMB-060).
  La Mordida jugada aun no esta en el Destierro (`destino_final` se aplica al
  cierre), de ahi el `+1`.
- **Dictamen del especialista (2026-11-24)**: #1015 es la pendiente de menor
  nucleo real (un parametro opcional + un filtro), por delante de #1039
  (coste one-shot y «no Anulado») y #1112 (conversion desde Cementerio con
  coste fijado). 17 pruebas propias y 186 de regresion validadas en copia.
- **Pruebas:** `tests/test_lote_dracula_115.py` (17).

### Lote 116 - #1039 Rey de los Loçolicos

- **Al comienzo de cualquier Fase**: `momentos_jugar: ["cualquier_fase"]`
  (D.MOMENTOS, precedentes #1032/#1046). Data-only.
- **Proximo Talisman -1 Oro (min. 1) y no Anulable**: nuevo estado
  `state.bonos_proximo_talisman` (bono de UN SOLO USO; el Talisman futuro no
  existe al resolver el ETB). `Game.coste_efectivo` lo suma a B1 con suelo
  concurrente por el MENOR (CP-088, lectura pura) y `Game._jugar_carta` fija
  `"anular"` en las inmunidades del marco antes del pago (CP-042) y consume el
  bono tras pagar. Caduca en el paso c.
- **Roba una y los jugadores Barajan una de su Mano**: `robar` 1 y dos
  `barajar` (`objetivo: "mano"` / `"mano_rival"`, `quien_elige: "dueno"`,
  precedente #1191 Ursitoare). Data-only.
- **Aliados oponentes -1 de Fuerza**: continua `ambito:
  "aliados_oponentes"` con `fuerza: -1` (mismo precedente). Data-only.
- **Dictamen del especialista (2026-11-24)**: #1039 es mas barata que #1059
  (reduccion dependiente de destruir Totems al pagar + historial de salidas) y
  #1112 (conversion desde Cementerios con coste fijado); el unico nucleo nuevo
  es el bono one-shot leido en B1. 18 pruebas propias y 300 de regresion
  validadas en copia.
- **Pruebas:** `tests/test_lote_dracula_116.py` (18).

### Lote 117 - #1007 Lady Mina Harker

- **Busca al entrar y al salir**: `buscar` 1 del Castillo propio a la Mano
  (0..1 en zona privada). Data-only.
- **Al declarar un ataque con UN solo Aliado, nombrar una carta que no sea
  Oro**: nuevo evento observador `ataque_declarado` (registrado en
  `movimientos.EVENTOS_CON_CUANDO`/`CLAVES_CUANDO` y en las listas de
  `game.py`), despachado SOLO en `_declarar_ataque` (no en el movimiento) a
  las cartas en juego de ambos jugadores. `cuando: {"jugador": "propio",
  "n_atacantes": 1}` y `opcional: true`.
- **Jugar y/o utilizar habilidades cuesta +1 Oro hasta tu proximo turno**:
  `nombrar` con `coste_extra_ambito: "ambos"` (se amplia la validacion y el
  lector `coste_extra_por_nombre`). El recargo alcanza a todas las copias de
  ese nombre (AMB-244).
- **Tu oponente juega con su mano descubierta**: continua informativa
  `mano_publica` (`Aura.mano_publica` + `Game.mano_publica_de`). No altera
  reglas ni el coste de Mirar; el motor no oculta Manos en el estado.
- **Eficiencia #1007/#1026**: mismo texto; #1026 sera el lote 118 sin nucleo.
  `ataque_declarado` sirve tambien para la primera clausula de #1214 Aubrey.
- **Dictamen del especialista (2026-11-24)**: es la pendiente de menor riesgo
  real; el observador se despacha en el punto mas estrecho (declaracion de
  ataque) y no toca pago, movimiento central, dano ni combate. 15 pruebas
  propias y ~637 de regresion validadas en copia.
- **Pruebas:** `tests/test_lote_dracula_117.py` (15).

### Lote 118 - #1026 Lady Mina Harker (reimpresión)

- **Misma carta que #1007**: texto impreso idéntico. Se reutiliza su JSON
  (programa de ETB/salida, observador `ataque_declarado` y continua
  `mano_publica`) cambiando solo `codigo_coleccion` (`DRAC 007-109 U`) y
  `numero_archivo` (26).
- **Sin cambios de motor**: las primitivas entraron en el lote 117
  (`ataque_declarado`, `nombrar` con `"ambos"`, `mano_publica`).
- **Decisiones interpretativas**: las mismas que #1007, AMB-243…AMB-248.
- **Pruebas:** `tests/test_lote_dracula_118.py` (15), espejo de las de #1007.

### Lote 119 - #1214 Aubrey

- **Furia**: impresa (`texto_flags`), sin cambios.
- **Al atacar con UN solo Aliado, busca un Aliado o Arma de coste 2 o menos y
  lo juega gratis**: reutiliza el observador `ataque_declarado` (lote 117) y
  el `buscar` con `destino: "jugar"`,
  `autorizar_jugar_desde_origen: true` y `sin_pagar_coste_impreso: true`.
  Filtro nuevo `aliado_o_arma_coste_2_o_menos`.
- **Si es un Aliado, entra en juego atacando**: nuevo verbo
  `entrar_en_ataque`, que suma el Aliado a `Game.atacantes` ya declarados, lo
  mueve a la Linea de Ataque, registra historial y dispara sus «cuando ataca».
- **En Guerra de Talismanes**: `permite_jugar` de Armas con
  `ventana: "guerra"` (data) y `recargo_afectar` con `fases: ["BATALLA"]`
  (campo nuevo del aura, filtrado por `FASE_DE_TP` en
  `_recargos_afectar_vigentes`).
- **Dictamen del especialista (2026-11-24)**: #1214 es mas barata que #1048
  (el peaje de `mirar` no tiene punto de pago); reutiliza `ataque_declarado`
  del lote 117 y el Buscar/Jugar ya existente. 15 pruebas propias y ~647 de
  regresion validadas en copia.
- **Pruebas:** `tests/test_lote_dracula_119.py` (15).

### Lote 120 - #1048 Abadía de Carfax

- **Roba 2 y Baraja o Destierra una de tu Mano** al entrar o salir:
  `robar 2` + `elegir_entre` (`barajar` de Mano / `desterrar` de Mano). Data.
- **No puede ser afectado por cartas de coste 1**: `restricciones` con
  `fuentes_bloqueadas: "coste_1"`; nuevo modo `coste_N` en
  `continuas.fuente_bloqueada` (coste efectivo exacto; un Oro sin coste no
  coincide).
- **Tus Aliados +1 de Fuerza**: continua `aliados_propios` (data).
- **Sin Oros en la Reserva el oponente no mira tu Mano/Castillo**: lectura
  CONSERVADORA (AMB-255): prohibición plena de Mirar condicionada por
  `reserva_oro_vacia` (precedente #1206/AMB-205). Nueva condición
  `reserva_oro_vacia` (Oros físicos en la Reserva) y evaluación de
  `restriccion.condiciones` en `prohibicion_mirar` (esto además activa la
  condición pendiente de Terminal P-12).
- **Rendimiento (lote 117)**: se añade `Registro.tiene_evento` y un camino
  rápido en `disparar_ataque_declarado` para no recorrer la mesa cuando
  ninguna carta observa `ataque_declarado`; objetivo: devolver `regresion` a
  su baseline.
- **Dictamen del especialista (2026-11-24)**: #1048 es la pendiente más barata
  (+32 líneas de lectura) al no existir punto de pago limpio para Mirar; el
  pago alternativo de 1 Oro se documenta como desviación conservadora.
- **Pruebas:** `tests/test_lote_dracula_120.py` (14).

### Lote 121 - #1075 Comer Insectos

- **Exhumar** impreso (texto_flags); **Destruye hasta dos cartas con
  habilidad de coste 1 o mas** con `destruir` (`n:2`, `hasta:true`,
  `a:"propio"`, filtro `con_habilidad_coste_1_o_mas`) y **Fuerza permanente
  por cada destruida** con `resultado_paso` + `modificar_fuerza`. Data, salvo
  los dos filtros nuevos (`con_habilidad`, `con_habilidad_coste_1_o_mas`).
- **Su dano no puede ser prevenido**: estado nuevo `dano_no_prevenible`
  concedido a los Aliados propios. Lo leen `dano_recibido` (porcion exenta
  frente a `suprimir_dano` y restricciones `recibir_dano`) y `_aporte` (ignora
  la prevencion de la ventana `dano_combate`). En `_asignar_dano`, si el
  receptor suprime el dano y solo pasa la porcion exenta, el historial de
  dano hecho y «cuando haga dano de combate» quedan solo para los Aliados
  marcados. El Botar directo pasa la porcion exenta desde `efectos.botar`.
- **Las reducciones numericas siguen aplicandose** (Azi): «prevenido» no es
  «reducido» (AMB-260). Los Escudos de Dano/`prevenir_proximo_dano` no
  existen en Dracula.
- **Dictamen del especialista (2026-11-24)**: #1075 es la pendiente mas barata
  (exencion localizada en el receptor del dano), frente a #1237 (movimiento
  central), #1099/#1212 (tope por Castillo + movimiento + dano) y #1089
  (tope por efecto). 12 pruebas propias y ~600 de regresion validadas en
  copia.
- **Pruebas:** `tests/test_lote_dracula_121.py` (12).

### Lote 122 - #1054 Capitán del Demeter

- **Furia** impresa. **Reducción de coste** con `coste_propio` (`reducir 1`,
  `minimo 1`) y condición `alguna`: controlas un Arma, o jugaste un Arma este
  turno, en el anterior propio o en el global anterior (nuevo scope
  `historial: "anterior"`).
- **Muestra dos cartas al azar de la Mano del oponente y no puede jugarlas
  hasta tu próximo turno**: `mostrar` con `al_azar: true` (nuevo parámetro;
  RNG determinista, sin reemplazo) y el verbo nuevo
  `prohibir_jugar_mostradas`, que registra la prohibición por NOMBRE en
  `state.prohibiciones_jugar_por_nombre` con `hasta_turno` (sobrevive a que la
  fuente salga). Prohibición conservadora por nombre (AMB-266).
- **Dictamen del especialista (2026-11-24)**: #1054 es la pendiente de menor
  riesgo (solo toca `mostrar`/historial, no movimiento/APNAP/daño) frente a
  #1237 (observador global de Cementerio), #1099/#1212 (tope por Castillo +
  movimiento + daño) y #1089/#1035. 14 pruebas propias y ~530 de regresión
  validadas en copia.
- **Pruebas:** `tests/test_lote_dracula_122.py` (14).

### Lote 123 - #1237 Escudo de Vlad III

- **ETB**: `mostrar` del tope propio con `requisitos` un Aliado y un Oro y
  `modos_declaracion` (`aliado`/`oro`) para elegir cual va a la Mano
  (`barajar_resto`). Patron de #1128 Nocturlabio. Data.
- **Aliados en juego -1 de Fuerza**: continua `aliados_todos` ligada a la
  fuente. Data.
- **«Cuando una carta sea puesta en un Cementerio»**: evento global nuevo
  `carta_a_cementerio`. Se captura en `_anotar_movimiento_en_registros` (el
  callback unico por el que pasan `mover`, Botar/Danar Castillo, robos y
  agrupaciones) y se despacha al cerrar la accion (`Game.aplicar`), nunca
  dentro de `mover`. Referencia por UID de la copia movida (`carta: "evento"`),
  APNAP por el coordinador comun y `una_vez_por_turno` por copia. El Destierro
  no dispara. Nucleo concentrado en `game.py`, con una rama aditiva en
  `efectos.py` para `carta: "evento"` y `a: "ambos"` en el modo puntual de
  `desterrar` (permite desterrar tambien del Cementerio rival).
- **Dictamen del especialista (2026-11-24)**: #1237 es el siguiente por coste;
  el callback de movimientos evita tocar `state.mover`/`botar_castillo` y deja
  un unico punto de captura. 20 pruebas propias y ~2.400 de regresion
  validadas en copia. Limitacion declarada en AMB-275: el bloque de Cementerio
  se resuelve al cerrar la accion y no se fusiona con el bloque APNAP de
  `salida`/`descarte`.
- **Pruebas:** `tests/test_lote_dracula_123.py` (20).

### Lote 124 - #1099 Señal de la Bestia y #1212 Pan de Muerto

- **Lote conjunto**: la única primitiva compartida es el tope de
  Botar/Desterrar por Castillo y turno. El resto es data.
- **#1099**: `resolucion_talisman` con dos modos. Modo 1: un Aliado de
  cualquier jugador pierde 3, `debe_bloquear` y Robas 1. Modo 2: Aliados
  actuales ganan Furia y `limitar_botar_desterrar_castillo(10)`.
- **#1212**: activada en Vigilia que paga la propia carta y busca un
  Talismán/Tótem de coste 2+ para jugarlo con -1 (filtro
  `talisman_o_totem_coste_2_o_mas`); restricción continua
  `limite_botar_desterrar_castillo: 15`; continua de Indestructible mientras
  bloquea.
- **Tope compartido**: contador `botadas_desterradas_castillo_este_turno` por
  Castillo; suma Botar + Desterrar; se reinicia al empezar cada turno. Se
  aplica en `state.botar_castillo`, `state.danar_castillo`,
  `Game.desterrar_varias` y en los costes de Botar/Desterrar de Castillo; el
  valor efectivo lo calcula `continuas.limite_botar_desterrar_castillo`
  (restricciones + topes temporales, el más estricto). No se toca
  `GameState.mover`.
- **Dictamen del especialista (2026-11-24)**: el lote conjunto cierra dos
  cartas con una sola L4; #1089 y #1035 no comparten esta primitiva y cada una
  exigiría su propio núcleo. 27 pruebas propias y L4 445/445 en copia.
- **Pruebas:** `tests/test_lote_dracula_124.py` (27).

### Lote 125 - #1089 Plaga Inmunda

- **(a) ETB data-only**: `poner_en_juego` con `desde:"cementerio"`,
  `alcance:"propio"`, `hasta:true`, `n:2` y `conversion` a Aliado Fuerza 1 sin
  habilidad. No dispara el ETB impreso de las cartas convertidas (AMB-293).
- **(b) Restriccion continua** `limite_salidas_aliados_por_efecto: 2` sobre el
  controlador. Se aplica en los cinco verbos que producen una salida real
  (Destruir, Desterrar, Subir, Barajar y poner en el Castillo), **no** en
  `puede_salir_del_juego` (predicado puro de consulta, sin motivo).
- **Identidad de efecto**: `(fuente, marco en curso o accion, controlador
  protegido, turno)`. Varias sub-habilidades de una misma accion comparten
  cupo (protege de mas, nunca de menos; AMB-286/294).
- **Que dos salen**: los dos primeros del lote, en el orden del efecto; no se
  abre eleccion (AMB-287).
- **Dictamen del especialista (2026-11-24)**: coste medido +140/-0 en 3
  ficheros (`continuas.py`, `game.py`, `efectos.py`); no toca `state.py`,
  `mover`, `costes.py` ni combate. 24 pruebas propias y L3 445/445 en copia.
  Si se exigiera tope fiel por resolucion individual, cobertura de toda ruta
  de `mover` o eleccion de que dos salen, la clausula (b) seria parcial
  (AMB-288); la lectura conservadora implementada es la mas probable.
- **Pruebas:** `tests/test_lote_dracula_125.py` (24).

### Lote 126 - #1086 Hostias Consagradas y #1126 Perugia

- **Primitiva compartida**: ambas cartas giran en torno a «cartas jugadas de
  cada tipo en el turno». No se crea contador nuevo: se reutiliza
  `state.contar_historial(jugador, "este", "jugada", tipos=(tipo,))`, que ya
  registra cada jugada con su tipo efectivo.
- **#1086**: Oro Inicial por texto impreso; `perder_habilidad` sobre la propia
  carta; restriccion `jugar_mismo_tipo` (n=2) con escape «Barajar una carta de
  tu Mano». El peaje se comprueba en `puede_jugar_carta` (puro) y se cobra en
  el Paso B antes del coste principal. Continua `debe_atacar` para los Aliados
  oponentes si controlas Eternos, Faeries o Sacerdotes.
- **#1126**: ETB `limitar_jugadas_por_tipo(n=1, duracion="dos_turnos")`; el
  tope es global (ambos jugadores), por tipo efectivo y turno, y expira al
  comenzar el segundo turno siguiente. Salida opcional al ser Desterrado por un
  Aliado: paga 1 Oro y busca un Aliado en cada Castillo (a Destierro del dueno)
  y roba una.
- **Cobro del peaje**: se elige de forma determinista la ultima carta
  interactuable de la Mano (excluida la que se juega) y se paga con
  `pagar_accion`; si no hay Mano suficiente, la jugada es ilegal. Varias copias
  con la misma clave cobran una sola vez (AMB-295/296).
- **Dictamen del especialista (2026-11-25)**: +205 lineas de nucleo en
  `state.py`, `continuas.py`, `game.py` y `efectos.py`, reutilizando historial,
  `debe_atacar`, `buscar`, `desterrar` y el mecanismo de `escape`; 24 pruebas
  propias y suites dirigidas en verde. AMB-295...301.
- **Pruebas:** `tests/test_lote_dracula_126.py` (24).

### Lote 127 - #1206 Retrato de la Condesa y #1201 Baobhan-Sith

- **Cierre de #1206**: el pago alternativo «tu oponente debe Desterrar una
  carta del tope de su Castillo» ya esta modelado. Se cobra en el punto de
  proteccion del jugador (`_proteccion_jugador_omite`) mediante un COSTE de
  `desterrar` desde `Zone.CASTILLO` (primera carta del `deque` = tope). No se
  usa `botar_castillo`: ese verbo es dano y activa Escudos. El pago es
  obligatorio y automatico; si no hay carta desterrable, no se puede afectar.
  Se cobra por cada paso que afecte al jugador (AMB-302...304).
- **#1201 Baobhan-Sith**: `nombrar_tipo` (Oro/Totem/Arma/Talisman, sin Aliado)
  guarda un peaje temporal en `state.peajes_jugar_por_tipo`; al jugar una carta
  de ese tipo se exige Desterrar una carta de la Mano (determinista, ambos
  jugadores, hasta el proximo turno). Restriccion `activar` sobre Aliados
  oponentes con Fuerza efectiva **estrictamente** menor (`fuerza_menor_que_fuente`).
- **Primitiva compartida**: `Game._escape_de` normaliza los escapes de peaje
  (`barajar`/`desterrar` desde Mano; `desterrar` desde el tope del Castillo) y
  la reutilizan el peaje de jugar (#1086/#1201) y el de proteccion de jugador
  (#1206).
- **Correccion de integracion (arquitecto)**: `puede_jugar_carta` validaba por
  separado los peajes de #1086 y #1201, pero el cobro del Paso B los ejecuta
  juntos. Con una sola carta en Mano, la legalidad podia declarar jugable una
  carta que el cobro no podia completar (pago parcial antes de fallar). Ahora
  se validan en una sola lista y `_escape_jugar_disponible` simula exactamente
  la asignacion determinista del cobro. Dos pruebas de regresion
  (`test_c1201_con_hostias_un_solo_recambio_no_basta` y
  `..._dos_recambios_pagan_dos_cartas`).
- **Pruebas:** `tests/test_lote_dracula_127.py` (26: 24 del especialista + 2 de
  la interaccion #1086/#1201).

### Lote 128 - #1055 Paladin Arthur Holmwood y #1112 Valva Bailor

- **#1055**: ETB con `mostrar` (n=1, `mano_rival`, `al_azar`) y
  `prohibir_jugar_mostradas` hasta el proximo turno propio; la prohibicion es
  por NOMBRE, igual que #1054 (AMB-308). La segunda clausula reutiliza el
  observador `salida_aliado` con `tipos:["arma"]`, `causa:"destruida"` y
  `desde_zonas:["cementerio"]`: Arthur puede estar en juego o en tu Cementerio,
  es opcional, maximo 2/turno y `subir` mueve la carta del evento
  (`carta:"evento"`). No dispara por Desterrar, Barajar, Botar, Aliados ni
  Armas ajenas (AMB-309).
- **#1112**: Indestructible impresa. ETB `poner_en_juego` n=2 `hasta` con
  origenes en juego y ambos Cementerios y `conversion` a Totem sin habilidad de
  coste 5 (override temporal), `entrada_como:"convertido"`, a tu Linea de
  Apoyo. Lectura conservadora: cartas EN JUEGO de cualquier controlador con
  coste impreso <=2 **o** cartas de CUALQUIERA de los dos Cementerios con
  cualquier coste; no Mano, Destierro, Reserva ni Oro Pagado (AMB-310/311).
- **Nucleo minimo**: `salida_aliado` admite `causa`; el recolector de
  observadores admite fuentes fuera de juego con `desde_zonas`; `subir` acepta
  `carta` (UID del evento); `poner_en_juego` admite origenes en juego; la
  conversion admite `coste`; nuevo filtro `coste_2_o_menos_o_cementerio`;
  contexto de filtro de `subir` con game/instancia.
- **Dictamen del especialista (2026-11-25)**: +76 lineas de nucleo en 6
  ficheros, reutilizando mostrar/prohibir, conversion y `subir`; 19 pruebas
  propias y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_128.py` (19).

### Lote 129 - #1059 Valva Albe y #1076 Tripulacion Maldita

- **#1059**: `reduccion_por_destruir` (minimo 1, 3 Oro por Totem, filtro
  `totem_coste_1_o_mas`). El jugador elige cuantos Totems propios destruye
  (0..maximo aprovechable) antes de declarar y validar; la destruccion se paga
  al reanudar como COSTE con `destruir_varias(razon="coste_destruir")`, que
  respeta Indestructible e inmunidades, y el descuento entra como B1 con el
  suelo menor compartido. No hay segunda eleccion de cuales: primeras elegibles
  en orden Defensa->Ataque->Apoyo (AMB-312).
- **#1059 ETB**: `descartar` con cantidad dinamica `totems_salidos_apoyo`
  (tope 2). El contador `totems_salidos_apoyo_este_turno` se incrementa en
  `GameState.mover` (punto unico) y se reinicia al empezar cada turno; cuenta
  cualquier salida de un Totem de la Linea de Apoyo de su controlador durante
  el turno, incluidos los destruidos como coste de la propia carta (AMB-313).
- **#1076**: `condicion_jugar` con `carta_en_zona` `de:"cualquiera"`,
  `jugador:"rival"`, `n:7` (AMB-314). Al resolver: `nombrar`, luego
  `revelar_al_azar` (una sola tirada de `rng.choice`, revela sin mover y deja
  la referencia) y, si la revelada coincide por nombre, el lanzador la juega
  desde el Cementerio rival con -2 (minimo 0) mediante `jugar_mostradas` con
  `origen:"cementerio_rival"`; si no coincide, roba dos (AMB-315). El
  imperativo «juégala» se atribuye al controlador de la carta.
- **Nucleo**: `_reduccion_destruir_*`, `_ofrecer_destruir_para_reducir`,
  `jugar_destruir_reanudar`, contador de Totems en `mover`, `descartar` con N
  dinamico, formula `totems_salidos_apoyo`, `revelar_al_azar`, `jugar_mostradas`
  con `origen`, filtros `totem_coste_1_o_mas`/`nombre_nombrado`,
  `carta_en_zona` con tipo `cualquiera`.
- **Dictamen del especialista (2026-11-25)**: 31 pruebas propias, suites
  dirigidas en verde y `paso_d` verificado por el arquitecto (73/73).
- **Pruebas:** `tests/test_lote_dracula_129.py` (31).

### Lote 130 - #1064 Urias y #1230 Ofrenda a los Abuelos

- **#1064 Urias**: observador GLOBAL `dano_aliado` que cubre el dano de combate
  (un solo evento por paso, C4.1) y el Botar de un efecto cuyo origen sea una
  copia en juego de tipo Aliado; no dispara el dano rival, el de una fuente que
  no sea Aliado, el suprimido ni el Botar de un coste. Sin limite impreso, se
  aplica el limite por defecto del DAR 7.5 (1/turno y copia); declinar no
  consume el uso (AMB-316). Coste opcional «Barajar un Aliado que controles»
  (`solo_en_juego`, filtro aliado) y conversion de UNA carta propia en juego de
  coste impreso <=2 y UNA de cualquiera de los dos Cementerios a Aliado 2 sin
  habilidad bajo tu control (AMB-317). Furia impresa.
- **#1230 Ofrenda**: observador `buscar` desde la Mano que dispara cuando el
  rival va a buscar en TU Castillo o por SEGUNDA vez en el SUYO en el turno
  (`busqueda_en` sobre `busquedas_este_turno`, anotado antes del despacho); se
  juega sin pagar su coste (AMB-318). Resuelve en tres modos (CP-081): buscar 2
  cartas con nombres distintos en Castillo propio o rival y desterrarlas, o
  `prevenir_busqueda`, prevencion de UN SOLO USO sobre tu Castillo consumida
  por el gancho central de `buscar` (incluida la busqueda en curso) y caducada
  al final del turno (AMB-319).
- **Nucleo**: `dano_aliado` (evento, indice rapido, despacho en `_asignar_dano`
  y en `botar`), `busquedas_este_turno`/`prevenciones_busqueda`,
  `registrar_busqueda_efectuada`, `consumir_prevencion_busqueda`,
  `prevenir_busqueda` y la condicion `busqueda_en`.
- **Dictamen del especialista (2026-11-25)**: 27 pruebas propias, `paso_d`
  73/73 verificado por el arquitecto y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_130.py` (27).

### Lote 131 - #1186 Psicofonia y #1196 El Caleuche

- **#1186 Psicofonia**: `pago_extra_sin_respuesta: {oro: 1}` (el texto «si
  pagaste dos Oros» = coste base + 1 adicional). Se ofrece al declarar solo si
  el total es pagable; el Oro extra va en B2 (no altera `coste_b1`). Si se paga,
  `MarcoJugada.sin_respuesta` hace que `respuestas_legales` devuelva lista vacia
  (ni cartas ni habilidades en respuesta; la ventana `solo_si_hay_respuesta`
  ni se abre). Dos modos: carta en juego de coste impreso <=2 que pierde su
  habilidad, es desterrada y roba 1; o modo con `coste: {oro: 1}` que hace lo
  mismo con un Aliado y roba 2 (AMB-320/321).
- **#1196 El Caleuche**: «No puede ser Anulado» impreso. Respuesta con
  `respuesta.jugada: sin_coste_o_no_anulable` que alcanza jugadas que no
  pagaron su coste o son inmunes a Anular (no es Anular: usa
  `ignora_inmunidad`). Sobre un permanente, `anular` con
  `destino {a: juego, controlador: dueno, conversion}` lo hace entrar sin
  habilidad hasta el final del turno en la zona de su tipo (Arma sobre el
  portador recordado en el marco), bajo el control de quien lo jugo y sin
  disparar ETB ni «Si es Anulado» (AMB-322). Sobre un Talisman, `sin_efecto`
  vacia el programa y cierra la jugada con su destino normal, sin marcarla
  anulada (AMB-323). El tercer modo baraja una carta en juego de coste <=2 y
  roba dos.
- **Riesgo controlado**: el unico cambio en la ventana de respuesta es la
  lista vacia cuando el marco pago el extra (flag por defecto `False`);
  `ignora_inmunidad` solo lo activa el programa de #1196; `sin_efecto` no toca
  «Si es Anulado»; el coste extra y el coste de modo se validan antes de cobrar
  y van en B2.
- **Dictamen del especialista (2026-11-25)**: 18 pruebas propias, `paso_d`
  73/73 verificado por el arquitecto y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_131.py` (18).

### Lote 132 - #1030 Estaca en el Corazon y #1104 Pedrenyal

- **#1030**: «No puede ser Anulado» impreso y limite de UNA copia por turno al
  jugarla (`limites` `jugar_por_turno`, por nombre). `permitir_activar_fuera`
  arma un permiso de UN SOLO USO para activar una habilidad ACTIVADA de una
  carta de coste IMPRESO <=2 en Cementerio o Destierro de CUALQUIER jugador,
  resuelta bajo quien activa (pagos, condiciones, objetivos y recuentos se
  miden sobre el; los limites «por nombre»/«en tu turno» tambien; el «una vez
  por turno» se apunta a la copia). El permiso no relaja ventanas, condiciones
  ni pagos, se agota al declarar una activacion valida y nunca permite jugar la
  carta (AMB-324). La devolucion de control usa `ganar_control` con
  `todas/de:cualquiera/a:dueno/filtro:no_oro`: devuelve a su dueno toda carta
  en juego que no sea Oro (AMB-325).
- **#1104**: continua de portador +2 de Fuerza e Indestructible (la palabra
  clave tambien esta impresa en el Arma). La activada de respuesta usa el
  evento `afectar_carta` (efecto oponente vigente que preve afectar alguna
  carta) mas las condiciones puras `portador_afectado` y
  `hay_portador_alternativo`; coste «Descartar una carta»; efecto
  `cambiar_portador` (validacion atomica del nuevo portador, eleccion entre los
  legales si hay varios, sin preguntar con uno) y robar una (AMB-326/327).
- **Dictamen del especialista (2026-11-25)**: 24 pruebas propias, `paso_d`
  73/73 verificado por el arquitecto y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_132.py` (24).

### Lote 133 - #1035 Murcielago

- **Reparto de Fuerza sin UI libre**: `repartir_fuerza` pide una cantidad por
  Aliado (`TipoEleccion.OPCION`, `0..restante`) y el ultimo recibe el resto,
  de modo que la suma es exacta; cada parte se aplica con `modificar_fuerza`
  (`permanente`). Los Aliados se fijan al resolver. AMB-328.
- **«Aliados de distinta Fuerza en juego»**: nuevo conteo
  `{"distintos": "fuerza"}` sobre la Fuerza EFECTIVA de los Aliados en juego de
  ambos jugadores. AMB-329.
- **«Un jugador Bota»**: el controlador elige propio o rival, con el precedente
  de #1052 Blajini. Se resuelve como JSON puro junto al robo de dos.
- **#1078 y #1194 quedan pendientes** (no se marcan completas): #1078 necesita
  un registro del ultimo efecto resuelto para «repetir ese efecto»; #1194
  necesita un evento posterior «sea afectado» y un historial por carta de
  bloqueadores. Se documentan con su medicion y propuesta conservadora.
- **Dictamen del especialista (2026-11-25)**: 17 pruebas propias, `paso_d`
  73/73 verificado por el arquitecto y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_133.py` (17).

### Lote 134 - #1194 Bathory

- **Evento posterior `afectado`**: se despacha DESPUES del verbo que alcanza a
  la copia (no es la ventana de respuesta, que resuelve antes y es opcional).
  Se toma una instantanea de controladores ANTES del verbo (last known
  information si la copia sale del juego), solo para copias EN JUEGO que
  declaran el evento, y solo si el efecto es de un OPONENTE. El disparo se
  entrega unicamente a la copia afectada, con deduplicacion por
  `(marco mas exterior, copia, "afectado")` y guarda de reentrada (AMB-330).
- **«Ataco este turno o el anterior»**: `historial` por carta con
  `fuente: true`, `turno: este`/`anterior` (turno global actual o
  inmediatamente anterior); ya se anotaba al declarar (AMB-331).
- **«Un Aliado que lo haya bloqueado este turno o el anterior»**: al declarar
  bloqueo se anota la pareja (bloqueador, atacante) en el historial del
  controlador del ataque; sobrevive al cierre del combate.
  `desterrar_bloqueador` filtra por la copia atacante y los dos turnos, omite
  bloqueadores que ya salieron, elige si hay varios y Destierra por la ruta
  comun (AMB-332).
- **«Dos cartas del fondo de un Castillo»**: eleccion propio/rival +
  `desterrar` con `zonas:["fondo_castillo"]` (patron #1009, AMB-333).
- **Dictamen del especialista (2026-11-25)**: 20 pruebas propias, `paso_d`
  73/73 verificado por el arquitecto y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_134.py` (20).

### Lote 135 - #1078 Llamada Sombria

- **Clausula 1**: `condicion_jugar` con `controlas_al_menos` de 3 Oros; con 2
  no se ofrece y la jugada se rechaza sin cobrar.
- **Clausula 2**: `buscar` con Castillo elegido (`castillo_propio` o
  `castillo_rival`), filtro `arma_coste_1`, destino jugar y sin pagar el coste
  impreso; la autorizacion desde el origen cubre ambos Castillos y el ETB del
  Arma buscada se resuelve despues de que la Llamada vaya al Cementerio.
- **Clausula 3**: evento `habilidad_arma1_resuelta`, capturado en el punto
  unico de cierre (`_cerrar_marco`) solo si el Paso E llego a ejecutarse, no
  hubo cancelacion, la partida sigue viva y la fuente impresa es un Arma de
  coste 1. El programa efectivo del Paso E (con capturas del Paso A) se guarda
  como instantanea autocontenida (`MarcoHabilidad.programa_efecto`). El
  observador esta en el Cementerio, paga `{accion: desterrar, fuente: true,
  oro: 1}` y usa `repetir_efecto_arma1` con el CONTROLADOR ORIGINAL, la misma
  fuente si existe, objetivos revalidados y sin re-eleccion ni azar (AMB-334).
  Los objetivos ya ilegales se omiten (AMB-335); las decisiones internas que no
  formaban parte de la declaracion se vuelven a pedir (AMB-336). Si el efecto
  depende del coste/declaracion o pierde referencias, no se ofrece. Marcador
  anti-reentrada y el efecto repetido no se vuelve a registrar.
- **Cierre del catalogo**: con este lote se alcanzan **240/240 cartas
  completas**, 0 parciales y 0 pendientes.
- **Dictamen del especialista (2026-11-25)**: 17 pruebas propias, `paso_d`
  73/73 verificado por el arquitecto y suites dirigidas en verde.
- **Pruebas:** `tests/test_lote_dracula_135.py` (17).
