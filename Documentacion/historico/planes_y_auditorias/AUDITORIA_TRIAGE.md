# Triage de la auditoría externa (4b7af04)

Fecha: 2026-11-04. Fuente: `C:\Users\Zek\Desktop\Auditoria_Motor_Copia`.
Estado: **revision 2026-11-05**. CP-102 y CP-103 estan retirados y no son
criterios vigentes; ver `PREGUNTAS_USUARIO.md`. El detalle de commits, cartas
corregidas, incompletas justificadas y verificaci?n est? en
`Documentacion/jugabilidad/INFORME_FINAL_AUDITORIA_4B7AF04.md`.

## Ya corregido y verificado

| # | Defecto | Estado |
|---|---|---|
| §2.1 | Oferta/pago del recargo «afectar» (#078 Chamuel, semilla 275) | Corregido; `auditar_partidas` 600/600, 0 hallazgos |
| §2.2 | Ventana de inicio de Fase con modos/objetivos (#138, #260) | Corregido (`ventana_declarada`) |
| §2.3 | #282 ofrece jugar desde el Castillo y lanza `GameError` | Corregido (`prohibicion_jugar_desde_zona` al ofrecer) |
| — | #277/#293 falla si el objetivo es inmune | Corregido (tipo efectivo de la captura) |
| AMB-129 | «Utilizar» = activar (solo activadas); CP-102, que ampliaba a disparadas, está retirado | Sin cambio; decisión del usuario pendiente |
| AMB-004/065 | Orden del daño de combate (calcular, duplicar, reemplazar) | Implementado; CP-103 está retirado y la confirmación es del usuario |

## Grupo 1 — Respuesta / Anular (prioridad alta)

| # | Problema | Acción |
|---|---|---|
| #021/#040 Gran Diluvio | El modo «Anula» no anula: destierra una carta en juego; el segundo Destierro fija Castillo rival | Añadir ranura `jugada_en_curso` + verbo `anular` (como #195/#272); dos modos de Castillo (propio/rival) |
| #166 Canto de los Serafines | Se ofrece a la propia jugada (`de: cualquiera`) | `de: "rival"` en las tres ramas |
| #255 Colmillo de Vampiro | Falta Desterrar y el recargo por afectar está como otro efecto | Revisar entrada contra texto; mover al recargo B2 y añadir el Destierro |
| #048 Zadquiel / #007 | `opcional: true` en un efecto que el texto impone | Quitar la opcionalidad |

## Grupo 2 — Destruir / buscar / «hasta» (prioridad alta)

| # | Problema | Acción |
|---|---|---|
| #012/#069 Mammon | `destruir_en` con `zona: Linea de Defensa` no alcanza la Línea de Ataque | Quitar `zona` (todas las líneas), como #033 |
| #122 Valac | Destruye el máximo sin elección | `hasta: true` (0..N) |
| #178 Arturo | Buscar 2 Armas sin `hasta` en zona pública | `hasta: true` |
| #157 Los Marcados | Subir Aliado + Arma sin `hasta` | `hasta: true` en ambos |
| #196 Manipular Destino | Barajar con `hasta` y sin objetivo del Paso A | Objetivo en Paso A; sin `hasta` |
| #108 Lanza del Juramento | Filtro `aliado_coste_2_o_menos`; el texto dice «una carta» | Filtro `coste_2_o_menos` (Aliado/Tótem/Arma/Talismán) |
| #082 Gog | Falta buscar Aliado + Arma al hacer daño | Añadir los dos `buscar` al disparador |
| #075 Valefor | Falta la rama «mirar tres cartas» | `modos_declaracion` con las dos ramas; quitar opcionalidad de la Fase Final |
| #062 Quinto Sello | Falta «o un Sello pagando su coste» y el tope de cinco Aliados/turno | Añadir modo y restricción `poner_en_juego_por_turno` n=5 |
| #046 Libro de Revelaciones | No limita a una copia | `limites: [{tipo: controlar_copias, n: 1}]` |
| #091 Lilith | `jugar_por_turno` no cubre poner por efecto | `poner_en_juego_por_turno` |
| #170 Daga del Bandido | El Oro botado del rival no puede ir a tu Oro Pagado | Permitir `desde: botados` de ambos Castillos |

## Grupo 3 — Duraciones y condicionales

| # | Problema | Acción |
|---|---|---|
| #053 Noé, #070 Danel | Palabras clave con `duracion: turno`; el DAR 7.5 las hace indefinidas | `permanente` (CP-098 ya lo fija para #095) |
| #130 Sem | `momentos_jugar: bloqueo` sin la condición del rival | Condición en el permiso de ventana, no solo en el coste |
| #198 Ragnarok | El reparto de ambos jugadores queda dentro del `si` de «misma Raza» | Sacar el reparto del condicional (la segunda oración es incondicional) |
| #139 Rito del Bandido | El recargo no alcanza activadas sin coste ni disparadas | Cobrar el recargo en la rama sin coste y al usar disparadas |

## Grupo 4 — Solo lectura del informe (sin verificar aún)

#048, #053, #067, #070, #091, #108, #117, #130, #139, #157, #170, #178,
#183, #196, #198, #245, #254/#292, #260, #264, #274.

Se revisarán contra el texto y, si procede, se convierten en fila de este
triage. Varias ya aparecen arriba porque el informe las verificó.

## Grupo 5 — Deuda de pruebas y contadores (auditoría §4)

1. Quitar la lista `rechazadas` de `test_regresion.py` cuando §2.1 esté cerrado.
2. Revisar el tope de 12 000 pasos y las «TABLAS» tras 700 turnos: mantenerlos
   solo con diagnóstico, no como green.
3. Restaurar el invariante del perdedor sin la condición «si hubo ganador».
4. `construir_mazo` deja de excluir las 14 cartas con «Reduce su coste».
5. Alinear `entrada.texto` con el impreso en las 19 cartas detectadas.
6. `metricas_catalogo` debe comparar con el texto impreso, no solo con el JSON.
7. Regenerar `paso_d_referencia` solo con justificación por huella.
8. Registro AMB: se registraron las filas que faltaban (096, 163..166) y se
   completaron las truncadas (172, 173); las AMB citadas por cartas completas
   se clasificaron y canonizaron como CP-104..CP-177
   (`criterios_provisionales/CP_fc274ea_amb_catalogo.md`).

## Prioridad recomendada

1. Grupo 1 y 2 (cartas comprobadas por el auditor).
2. Grupo 3 (condicionales y duraciones).
3. Grupo 4 (lectura) y Grupo 5 (pruebas).
4. #167 según el dictamen (`DICTAMEN_167_RUGIDO.md`).

## Hallazgos nuevos al retirar la red de `rechazadas` (§2.1 residual)

Al quitar la lista `rechazadas` de `test_regresion` aparecen **7/300 semillas**
(49, 82, 106, 147, 155, 199, 249) con acciones ofrecidas y rechazadas al
aplicarlas. El caso reproducido es **#056 Marca de la Bestia**:

- coste declarado `oro=1` + `pagar_coste_de="carta"`;
- la oferta no conoce el coste impreso del objetivo (se elige en el Paso A) y
  ofrece aunque no haya Oro suficiente para la suma;
- al pagar, `pagar_accion` rechaza («requiere 1 unidad y hay 0»).

Arreglo pendiente (núcleo): al ofrecer, filtrar las candidatas del objetivo por
pagabilidad (o usar el coste máximo/mínimo de las candidatas) y, en la ranura,
ofrecer solo objetivos pagables. Mientras tanto la regresión conserva
`rechazadas` como deuda declarada; no se ha retirado el test ni la semilla.

## Correcciones que necesitan motor o dictamen (no aplicadas aún)

| Carta | Bloqueo |
|---|---|
| #021/#040 Gran Diluvio | El validador de Talismanes prohíbe `respuesta` por modo dentro de un grupo `elige`; mezclar el modo Anular con los modos normales exige cambiar el contrato. Revertido a la lectura conservadora anterior para no romper la carta. |
| #075 Valefor | La rama «mirar tres cartas» dentro de un `elegir_entre` anidado pierde el contexto `fuente` y el `convertir` no se ejecuta. Necesita propagar contexto a las opciones anidadas. |
| #062 Quinto Sello | El tope global de cinco Aliados/turno desde el Cementerio no es un `limites` por nombre; requiere un límite global temporal. |
| #170 Daga del Bandido | `poner_en_oro_pagado(desde="botados")` solo admite Oros propios; el texto dice «uno de ellos» (también del rival). |
| #255 Colmillo de Vampiro | El recargo es por *afectar* Oros/Aliados atacantes con efectos de Aliados u Oros; `recargo_afectar` no filtra por fuente y hoy está modelado como coste de jugar Aliados. |
| #130 Sem | La condición del rival debe gatear el permiso de la ventana `bloqueo`, no solo el descuento; hay que evaluar condiciones en `momentos_jugar`. |
| #139 Rito del Bandido | El recargo debe alcanzar activadas sin coste y disparadas; el cobro actual solo cubre activadas con coste declarado. |
| #167 Rugido | Pendiente de la decisión del usuario sobre `DICTAMEN_167_RUGIDO.md`. |

## Cierre de la pasada final (2026-11-04/05)

Adem?s de los defectos de ?2, la b?squeda completa encontr? dos defectos
nuevos, corregidos con prueba roja y commit propio:

- **Oferta de Talismanes con modos:** no sumaba el recargo ?afectar? (#037) ni
  el recargo por ACCI?N (#286) que el pago cobra tras declarar modo y
  objetivos. Semillas 672/1812 (acci?n ofrecida y rechazada) y 473/1843
  (`GameError` del recargo). Commit `f829f07`.
- **#091 Lilith:** dos copias disparando una b?squeda abren la elecci?n de
  ORDEN y `_abrir_orden_bloque_entrada` no ten?a la clave `buscar`
  (`KeyError`). Commit `b3208d1`.

Los fixtures de equivalencia del Paso D congelan el pool de mazos previo
(`7ea6fbb`): la referencia de `c5b4d58` no se regenera y la equivalencia sigue
midiendo el motor, no la composici?n de mazos.

## Revision 2026-11-05

Se corrigieron con prueba roja y commit propio:

- **#117 La Bestia:** filtro `aliado_coste_1` (coste exacto 1), no ?1 o menos? (`56d7a59`).
- **#067 Behemot Colosal:** ETB opcional (`7bd5e9a`).
- **#264 Lanza de Exorcista:** Robar obligatorio; solo el reparto es omisible (`e94c088`).
- **#183 Heracles:** el ETB alcanza Heroes del oponente, sin ?que controles? (`5f350a7`).
- **#274 Jugando con el Demonio:** sin `limite: en_tu_turno` (`5798318`).

En la revision `fc274ea` se implementaron con prueba roja #088, #301, #146,
#083, #147, #199 y #061/`al_ser_anulado` (E.MATUSALEN, E.ESCRITURA, DAR
07:79-81, ECL-009 D2 / CP-101, ECL-004/005 y E.ANULADO).

Quedan en `completo_carta: false` con `pendiente` exacto y pregunta con
recomendacion: #021/#040, #062, #075, #092, #130, #139, #170, #204, #221,
#254/#292, #255 y #286, por una clausula impresa no implementada o por un
extremo que el texto no fija. Las 74 AMB citadas por las cartas completas estan
canonizadas como CP-104..CP-177
(`Documentacion/criterios_provisionales/CP_fc274ea_amb_catalogo.md`); **ninguna
carta completa cita una AMB sin canonizar**. Total en esa revision: **290/302**.

`tools/partidas_forzadas.py` es la fuente de verdad de las partidas con cada
carta. Las semillas del encargo (721902, 714205, 719003, 721002 y 722300) no
reprodujeron fallo con su arnes en las variantes probadas; se documenta en el
informe final.


## Revision 2026-11-07

- **#239 Don de Belial completada.** La fuente pagada se convierte en Oro sin
  habilidad mediante una conversion C (no un silencio A); una proteccion contra
  perder la habilidad no la bloquea. El ?si lo haces? se modela con
  `registro_pasos` + `resultado_paso`: sin Subir no se pone un Oro de la Mano en
  el Oro Pagado. Pruebas: `tests/test_cartas_A1.py` (`DonDeBelial239`).
  Catalogo: **294/302**.
