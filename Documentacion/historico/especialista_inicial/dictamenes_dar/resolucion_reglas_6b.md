# Resolución de Reglas y Especificación de Habilidades (Fase 6b)

Fuente: **DAR (Documento Actualizado de Reglas) oficial, abril 2026** y **Fe de Erratas oficial, mayo 2026**.  
Alcance: **Pool canónico de 200 cartas reales** (*datos/habilidades_6b.json*) — *Ángeles y Demonios: Vigilantes*.

---

## Sección 1 — Resolución de las 6 Dudas Críticas

### 1.1 "Indestructible" vs "Indesterrable"
- **Definición y distinción oficial:** Son **dos keywords distintas e independientes**. No son sinónimos ni existe errata en la Fe de Erratas de Mayo 2026 que las unifique.
- **Cita textual DAR Sección 8 (Glosario, pág. 21–22):**
  > "Indesterrable.  
  > • Esta carta no puede ser Desterrada. Esta habilidad impide que una carta en juego sea Desterrada por efecto de cartas o habilidades.  
  > • Los efectos de cartas o habilidades que Destierran cartas “globalmente” como Bacanal (Talismán C:4 Cuando juegues este Talismán, Destiérralo. Destierra todos los Aliados y Tótem en juego.) Destierran en medida de lo posible todo lo que pueda ser Desterrado, las cartas con la habilidad de Indesterrable, no son afectados durante la resolución de estos efectos."

  > "Indestructible.  
  > • Esta carta no puede ser Destruida. Esta habilidad impide que una carta en juego sea Destruida por efecto de cartas o habilidades y en caso de los Aliados, ser Destruidos durante la Asignación de Daño.  
  > • Los efectos de cartas o habilidades que Destruyen cartas “globalmente”, Destruyen en medida de lo posible todo lo que pueda ser Destruido, las cartas con la habilidad de Indestructible, no son afectados durante la resolución de estos efectos."
- **Diferencia exacta de reglas:**
  - `Destruir` envía la carta desde una línea o reserva al **Cementerio** (DAR Glosario *"Destruir"*). `Indestructible` previene que la carta vaya al Cementerio por daño de combate o por efectos de destrucción. **Sí puede ser Desterrada**.
  - `Desterrar` envía la carta a la **Zona de Destierro** (DAR Glosario *"Desterrar"*). `Indesterrable` previene que la carta vaya a la Zona de Destierro. **Sí puede ser Destruida por combate o por efectos de destrucción**.
  - Caso reproducible del bug en motor: En `myl/engine/keywords.py:77` la equivalencia `"Indesterrable": KW_INDESTRUCTIBLE` provoca que cartas como *Jinete de la Muerte* (#269) o *Lucifer, el Caído* (#300) sobrevivan incorrectamente a la asignación de daño de combate y a la destrucción, mientras que son enviadas al destierro sin protección. Debe asignarse un flag separado `KW_INDESTERRABLE = 1 << 10`.

---

### 1.2 Límite de "una vez por turno"
- **Alcance del límite:** El límite por defecto de una habilidad activada es **por instancia/copia de carta en juego**, no un bloqueo global al jugador (salvo que la carta lo declare nominativamente).
- **Cita textual DAR Sección 7.5:**
  > "Todas las habilidades por regla general se pueden utilizar una vez por turno, a menos que se especifique lo contrario."
- **Cita textual DAR Sección 8 (Glosario, "Copia", tercer punto, pág. 18; `docs/dar/secciones/08_glosario.md:99-105` y `DAR_General_2026-04.txt:651-657`):**
  > "• Cuando una carta entra o sale del juego, para disparar las habilidades de entrada o salida se consideran las características que tenía la carta en su zona de origen (habilidad, fuerza, coste, etc). **Sin embargo, al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese mismo turno.** Una carta en una zona privada se considera cualquier copia de la misma, no se diferencian ni se puede rastrear o identificar, todas las copias se consideran una copia cualquiera de la misma carta para efectos del juego."
- **Cita textual DAR Sección 8 (Glosario, "Restricción"):**
  > "Una restricción se considera un efecto que limita las acciones que puede realizar cada jugador. Por ejemplo, sólo se puede jugar un Talismán por turno significa que cada jugador sólo puede jugar un Talismán por turno."
- **Aplicación:** Si una carta cambia de zona (ej. sale a la mano y vuelve a entrar en juego), al ser una copia distinta según el Glosario, puede volver a utilizar su habilidad de turno. Si una carta busca restringir a todas las copias o al jugador, utiliza una restricción nominativa (ej. *Manipular Destino*: "Sólo puedes jugar un Manipular Destino por turno", o la errata de *Gusano Blanco*: "Sólo puedes utilizar esta habilidad de Gusano Blanco una vez por turno"). Cartas como *Tablas del Juramento* imponen una Restricción a una acción de juego que limita a cada jugador por separado.

---

### 1.3 Elección del Objetivo y Pérdida de Validez
- **Momento de declaración:** Los objetivos se seleccionan obligatoriamente en el **Paso A (Declaración)**, antes de pagar costes y antes de la ventana de respuestas.
- **Cita textual DAR Sección 6.A (Jugar cartas):**
  > "A. Declarar que se jugará la carta, se seleccionan los objetivos en caso de ser necesarios, se verifican y cumplen las condiciones para jugar la carta (excepto aquellas que la cambien de zona) y se elige el efecto que vas a realizar en caso de ser necesario."
- **Cita textual DAR Sección 7.3.A (Habilidades):**
  > "A. Se debe declarar la utilización de la habilidad, seleccionar los objetivos en caso de ser necesarios, se verifican y cumplen las condiciones para utilizar la habilidad y se selecciona el efecto que se quiere utilizar en caso de que la habilidad te permita elegir."
- **Pérdida de objetivo entre declaración y resolución:** Si el objetivo deja de ser legal o cambia de zona antes del Paso E, **falla únicamente la parte del efecto que afecta a ese objetivo**, resolviéndose el resto **en la medida de lo posible**.
- **Cita textual DAR Anexo 2 ("Secuencia de habilidades disparadas"):**
  > "Jugador 1 tiene Jaculus con Gran Khophesh portada mientras que el Jugador 2 sólo controla Minamoto Yoritomo. Jaculus intenta utilizar su habilidad para anular un Talismán, pero antes de resolver (en el paso C de utilizar la habilidad de Jaculus) se dispara la habilidad de Gran Khopesh para intentar Desterrar el Minamoto Yoritomo. Minamoto Yoritomo también puede utilizar su habilidad en este momento para intentar subirse a la mano antes de que Gran Khophesh se resuelva (y por supuesto también antes que la habilidad de Jaculus se resuelva, ya que seguimos en el paso C de utilizar Jaculus). **Finalmente, Minamoto Yoritomo se sube a la mano, Gran Khopesh se resuelve sin efecto y Jaculus anula el Talismán si su habilidad no fue cancelada.**"
- **Cita textual DAR Anexo 2 ("Resolver en la medida de lo posible"):**
  > "A la hora de resolver un efecto, no siempre podremos resolverlo en su totalidad. Puede ocurrir que un efecto se resuelva parcialmente, siempre y cuando se hayan cumplido todas las condiciones, los objetivos, y pagado los costes asociados. Otra cosa que se debe cumplir para que un efecto se resuelva parcialmente es que se resuelva en alguna medida mayor a un 0%, de lo contrario no se puede intentar usar ese efecto."

---

### 1.4 Menú de Efectos ("Elige dos", "Elige según las Razas")
- **Momento de la elección:** La elección del modo o efectos se realiza en el **Paso A (Declaración)** de manera indivisible.
- **Citas textuales DAR 6.A y 7.3.A:**
  > "...y se elige el efecto que vas a realizar en caso de ser necesario." (DAR 6.A)  
  > "...y se selecciona el efecto que se quiere utilizar en caso de que la habilidad te permita elegir." (DAR 7.3.A)
- **Cita textual DAR Sección 8 (Glosario, "Efecto"):**
  > "En general una habilidad o Talismán tiene un solo efecto, pero existen cartas que especifican más de un efecto, ya sea eligiendo uno o más efectos o de forma acumulativa según la cantidad de condiciones que se cumplan. En el caso de los múltiples efectos, se paga un coste por jugar la carta y los costes asociados a cada efecto si los hubiera, todo en el paso B de jugar una carta o utilizar una habilidad."
- **Timing e influencia del adversario:** No existe fragmentación temporal para elegir un efecto después de otro (salvo que medie el conector "Luego", que posterga la resolución de la segunda parte hasta que la primera se cumpla al 100%, DAR Glosario *"Luego"*). El oponente no puede cambiar el modo elegido por el jugador; solo puede actuar en el Paso D respondiendo, anulando o redirigiendo un objetivo válido sin tomar el control del efecto (DAR Glosario *"Redirigir"*).

---

### 1.5 "Exhumar"
- **Timing exacto:**
  > "Para jugar una carta con Exhumar, se deben respetar todos los tiempos normales para jugar una carta de ese tipo (Fase de vigilia para Aliados, etc.)." (DAR Sección 8, Glosario "Exhumar").
- **Pago de costes:**
  > "Puedes jugar esta carta desde tu Cementerio pagando su coste. Si es un Talismán, destiérralo. No se aplican los costes Alternativos al momento de pagar el coste de una carta con Exhumar... Puedes al momento de pagar los costes para jugar una carta utilizando su habilidad de Exhumar reducir su coste por alguna condición de juego que se lo permita." (DAR Sección 8, Glosario "Exhumar").
- **Si el Talismán es Anulado:**
  > "Los Talismanes jugados con Exhumar, se Destierran incluso si son Anulados." (DAR Sección 8, Glosario "Exhumar").
- **Imposibilidad de pago:**
  > "Los costes y condiciones deben poder cumplirse en su totalidad para utilizar una habilidad... Si no se puede cumplir una condición, no se puede intentar jugar esa carta o utilizar esa habilidad ya que el estado de juego no lo permite." (DAR Sección 7.1 y Glosario "Condición", "Coste"). La jugada es ilegal y no puede ser declarada.

---

### 1.6 Reducción de Coste: Mínimo 1 vs 0
- **Validez de la excepción a 0:** Es una **excepción de regla plenamente legítima** documentada explícitamente en el DAR.
- **Cita textual DAR Sección 8 (Glosario, "Coste", pág. 19):**
  > "Por regla general las cartas sólo pueden reducir su coste hasta un mínimo de 1 si el efecto o condición que la reduce no indica nada, sin embargo, puede indicar un coste mínimo distinto en su reducción. Por ejemplo, reduce su coste en un Oro por cada carta en tu mano, hasta un mínimo de 2. **O reduce su coste en un Oro hasta un mínimo de 0.** En los casos en los que se suman reducciones y alguna de ellas es hasta un mínimo y otra hasta otro, se toma el menor valor entre ellos como coste mínimo que puede tener la carta."
- **Cita textual DAR Anexo 2:**
  > "La reducción de coste es hasta un mínimo de un Oro, a menos que indique otro número como coste mínimo (hasta un mínimo de 2, o hasta un mínimo de 0, por ejemplo)..."
- **Cita textual DAR 7.1 (Regla de Oro):**
  > "Si una habilidad contradice explícitamente una regla, la habilidad tiene prioridad por sobre la regla (Regla de Oro)."
- **Lista exhaustiva de cartas con "hasta un mínimo de 0" en el pool real de 200 (*datos/habilidades_6b.json*):**
  1. `#028 Miguel` [Aliado C:3]
  2. `#062 Quinto Sello` [Talismán C:1]
  3. `#069 Mammon` [Aliado C:3]
  4. `#121 Tanin` [Aliado C:3]
  5. `#155 Yehadiel` [Aliado C:4]
  6. `#166 Canto de los Serafin` [Talismán C:2]
  7. `#182 Príncipe Ur Nammu` [Aliado C:2]

---

## Sección 2 — Catálogo de las 140 Cartas de 6b (Máquina Necesaria)

Pool de 140 cartas operativas de `datos/habilidades_6b.json` correspondientes a las categorías `etb` (70), `activada` (51), `ventana_fase` (12) y `reaccion` (7):

| # | Nombre | Disparador | Verbos | ¿Continuo? | ¿Menú? | Duda pendiente | Artículo DAR |
|---|---|---|---|---|---|---|---|
| 022 | El Arca | etb, ventana_final | barajar, buscar, devolver_mano, mover_castillo, poner_oro_pagado, preventiva, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 025 | Trono del Cielo | etb | mirar_castillo, multiplicar_coste | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 026 | Trono del Dragón | etb, condicional | barajar, cambiar_fuerza, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 027 | Satanás | es_destruido, 1_por_turno, pago_especifico | devolver_mano, exhumar, generar_oro, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 028 | Miguel | etb, 1_por_turno | forzar_descarte, otorgar_imbloq, robar | Sí | No | Inmunidad a cancelación en Paso D (DAR 6.D) | DAR 7.2 (ETB) / DAR 6.C |
| 029 | Gran Dragón | etb, 1_por_turno | barajar, fuerza_dinamica, poner_oro_pagado | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 030 | Ángel Gabriel | 1_por_turno, al_comienzo_de, al_comienzo_turno | anular, barajar, ganar_control, perder_habilidad, robar | No | No | Cambio de controlador; zona de salida = dueño (DAR 8) | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 031 | Semyazza | 1_por_turno, ventana_vigilia | barajar, buscar, cambiar_fuerza, mover_castillo, revelar_mano | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 032 | Cain | etb, hace_dano, descartar_para_jugar | barajar, buscar, mover_castillo, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 033 | Enoc | etb, 1_por_turno, condicional | cambiar_coste, destruir, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 034 | Rafael | etb, condicional | auto_retirar, barajar, mover_destierro, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 035 | Lucifer | 1_por_turno, pago_especifico | exhumar, generar_oro, mover_destierro, preventiva, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 043 | Espada del Juicio | etb | agrupar, auto_retirar, cambiar_fuerza, mover_destierro, otorgar_imbloq, permanente, robar | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 045 | Libro de Enoc | etb | barajar, cambiar_fuerza, mover_destierro, poner_oro_pagado, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 046 | Libro de Revelaciones | 1_por_turno, ventana_vigilia, condicional | cambiar_fuerza, mirar_castillo, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 047 | Belfegor | 1_por_turno, ventana_vigilia | buscar, cambiar_fuerza, mover_castillo, otorgar_furia, robar | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 048 | Zadquiel | ataque, 1_por_turno | devolver_mano, nombrar, otorgar_imbloq, preventiva | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 049 | Leviathan | etb, 1_por_turno, ventana_final | barajar, ganar_control, mover_destierro, robar | No | No | Cambio de controlador; zona de salida = dueño (DAR 8) | DAR 7.2 (ETB) / DAR 6.C |
| 050 | Ángel Jofiel | 1_por_turno | forzar_descarte, mirar_castillo, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 051 | Sariel | 1_por_turno, pago_especifico | cambiar_fuerza, generar_oro, no_portar_arma | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 052 | Beleth | hace_dano, descartar_para_jugar | auto_retirar, barajar, buscar, cambiar_fuerza, mover_castillo | No | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 053 | Noé | etb, bloqueo, 1_por_turno | mirar_castillo, otorgar_furia | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 054 | Uriel | es_destruido, 1_por_turno | barajar, mover_destierro, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 055 | Belcebú | 1_por_turno, ventana_final | barajar, exhumar, ganar_control, mover_destierro, robar | No | No | Cambio de controlador; zona de salida = dueño (DAR 8) | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 064 | El Abismo | 1_por_turno | barajar, mover_destierro, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 067 | Behemot Colosal | etb, 1_por_turno | perder_habilidad, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 068 | Baphomet | etb | exhumar, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 069 | Mammon | etb, 1_por_turno | destruir | No | No | Excepción de coste mínimo 0 (DAR 8 Coste) | DAR 7.2 (ETB) / DAR 6.C |
| 070 | Danel | etb, condicional | otorgar_furia, robar | Sí | No | Pérdida de texto total vs inmunidades (DAR 7.1 / 7.4) | DAR 7.2 (ETB) / DAR 6.C |
| 071 | Camael | etb, descartar_para_jugar | barajar, buscar, forzar_descarte, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 072 | Remiel | ataque, 1_por_turno | buscar, forzar_descarte, mover_castillo, otorgar_imbloq | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 073 | Dagon | etb | buscar, cambiar_fuerza, cambiar_raza, convertir_en, fuerza_dinamica, mover_castillo | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 074 | Caos | hace_dano, 1_por_turno | cambiar_coste, crear_carta | No | No | Cambio de tipo y zona efectiva (DAR 8 Convertir) | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 075 | Valefor | hace_dano, ventana_final | barajar, crear_carta, mirar_castillo | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 076 | Metatrón | 1_por_turno, ventana_vigilia | buscar, cambiar_coste, mover_castillo, no_atacar | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 077 | Moloch | ventana_vigilia | barajar, imponer_regla | Sí | No | Obligación condicionada por restricciones (DAR 7.4) | DAR 5 (Fases) / 7.2 |
| 078 | Chamuel | 1_por_turno, ventana_vigilia, ventana_final, pago_especifico | barajar, generar_oro, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 079 | Gadriel | etb | buscar, fuerza_a_cero, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 080 | Armaros | etb, condicional | barajar, cambiar_coste, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 081 | Ezequiel | 1_por_turno | buscar, cambiar_fuerza, forzar_descarte, mover_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 082 | Gog | etb, hace_dano | agrupar, auto_retirar, barajar, buscar, cambiar_fuerza, mover_castillo, permanente | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 083 | Canaán | etb | buscar, cambiar_raza, convertir_en, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 084 | Nimrod | hace_dano | barajar, bloquear_habilidades, mover_castillo, multiplicar_coste | No | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 085 | Cam | etb, al_comienzo_de | fuerza_a_cero, preventiva | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 086 | Elías | bloqueo | dano_reducido, no_atacar, robar | Sí | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 087 | Abel | 1_por_turno, ventana_vigilia | barajar, bloquear_habilidades, fuerza_dinamica, multiplicar_coste | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 088 | Matusalen | etb, al_comienzo_de | barajar, preventiva | No | No | Inmunidad a cancelación en Paso D (DAR 6.D) | DAR 7.2 (ETB) / DAR 6.C |
| 089 | Abraham | al_comienzo_de, condicional | mirar_castillo, mover_destierro, robar | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 090 | Juan de Patmos | etb, 1_por_turno, ventana_vigilia | auto_retirar, buscar, convertir_en, mover_castillo, perder_habilidad | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 091 | Lilith | etb | buscar, exhumar, mover_destierro, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 092 | Samael | etb | exhumar, mover_destierro | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 093 | Asmodeus | etb, 1_por_turno, pago_especifico | generar_oro, mover_destierro | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 108 | Lanza del Juramento | etb, descartar_para_jugar | otorgar_furia | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 109 | Cetro Demoniaco | 1_por_turno, pago_especifico, condicional | cambiar_coste, cambiar_fuerza, generar_oro, mover_destierro | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 110 | Monte Hermón | etb, 1_por_turno | buscar, cambiar_fuerza, mirar_castillo, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 111 | Monte Meguido | etb, 1_por_turno | buscar, cambiar_fuerza, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 112 | Diadema Angelical | etb | anular, auto_retirar, barajar, mover_destierro, preventiva, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 113 | Corona de la Bestia | 1_por_turno | anular, barajar, otorgar_furia, preventiva, robar | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 114 | Los Siete Sellos | se_resuelva | robar | No | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 115 | Libro de las Obras | etb, 1_por_turno | barajar, convertir_en, devolver_mano, perder_habilidad, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 116 | Tablas del Juramento | 1_por_turno, descartar_para_jugar | poner_oro_pagado | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 118 | Furfur | etb | mover_destierro, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 119 | Paladín de la Esperanza | etb | buscar, mover_castillo, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 120 | Raguel | etb | buscar, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 121 | Tanin | etb | barajar, cambiar_coste, exhumar, mover_destierro | No | No | Excepción de coste mínimo 0 (DAR 8 Coste) | DAR 7.2 (ETB) / DAR 6.C |
| 122 | Valac | etb | cambiar_coste, destruir | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 123 | Ángel Raziel | 1_por_turno, pago_especifico, condicional | buscar, cambiar_coste, generar_oro, mover_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 124 | Castiel | sale_del_juego, ventana_final | agrupar, barajar | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 125 | Turiel | etb, ventana_final, al_comienzo_de, es_jugable_toda_fase | barajar, fuerza_a_cero | No | No | Ventana de inicio de fase 5.A-D | DAR 7.2 (ETB) / DAR 6.C |
| 126 | Arakiel | es_destruido, 1_por_turno, descartar_para_jugar | barajar, permanente | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 127 | El Bandido Egipcio | etb | buscar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 129 | Los Señalados | ventana_final | dano_si_castillo, no_portar_arma, permanente | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 130 | Sem | al_comienzo_de | dano_reducido | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 131 | Lamec | etb | auto_retirar, mover_destierro, preventiva | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 133 | Azazel | etb, descartar_para_jugar | cambiar_raza, convertir_en, mover_destierro, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 134 | Azrael | etb | buscar, otorgar_imbloq, perder_habilidad, preventiva | Sí | No | Pérdida de texto total vs inmunidades (DAR 7.1 / 7.4) | DAR 7.2 (ETB) / DAR 6.C |
| 142 | Cadenas del Abismo | 1_por_turno, ventana_vigilia, ventana_final | barajar, buscar, cambiar_fuerza, mover_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 143 | Puerta del Firmamento | 1_por_turno, ventana_vigilia, pago_especifico | buscar, convertir_en, generar_oro, mover_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 144 | Magog | 1_por_turno, ventana_vigilia | robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 145 | Llave del Abismo | 1_por_turno | cambiar_fuerza, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 146 | Cuerno de Titán | 1_por_turno | buscar, cambiar_fuerza, mover_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 147 | Marchosias | sale_del_juego, ventana_vigilia | robar | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 148 | Demonios del Abismo | hace_dano, condicional | cambiar_coste, otorgar_imbloq | Sí | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 149 | Guardián del Tiempo | etb, 1_por_turno | dano_reducido, forzar_descarte | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 150 | Paladín del Fuego Blanco | etb | buscar, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 151 | Azi Demoniaco | 1_por_turno, ventana_final | barajar, crear_carta, mover_destierro, poner_oro_pagado, preventiva | No | No | Cambio de tipo y zona efectiva (DAR 8 Convertir) | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 152 | Azi del Abismo | 1_por_turno | cambiar_fuerza, convertir_en, dano_reducido | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 153 | Sandalfón | 1_por_turno | barajar, cambiar_coste, mirar_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 154 | Abadón | etb, 1_por_turno | devolver_mano, mover_destierro | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 155 | Yehadiel | ventana_final | barajar, cambiar_coste, mover_destierro | No | No | Excepción de coste mínimo 0 (DAR 8 Coste) | DAR 5 (Fases) / 7.2 |
| 156 | Yomiel | etb, es_destruido | barajar, buscar, mover_castillo, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 157 | Los Marcados | etb | auto_retirar, devolver_mano | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 158 | Cush | 1_por_turno | cambiar_raza, convertir_en, devolver_mano, mover_destierro, otorgar_imbloq | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 159 | Jafet | etb | auto_retirar, barajar, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 160 | Mártires  | ventana_final | bloquear_habilidades | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 161 | Cuatro Esposas | 1_por_turno, ventana_vigilia, ventana_final, condicional | barajar, no_atacar, robar | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 163 | Nephilim Titánico | 1_por_turno | exhumar, mover_destierro, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 164 | Titán Abismal | etb, descartar_para_jugar | cambiar_coste, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 170 | Daga del Bandido | etb, ventana_vigilia | bloquear_habilidades, cambiar_fuerza, multiplicar_coste, poner_oro_pagado, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 171 | Alas de Angel | etb, condicional | otorgar_imbloq, otorgar_indestr, robar | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 172 | Garras de Demonio | etb, ventana_final | barajar, buscar, mover_castillo, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 173 | Altar del Juramento | etb | auto_retirar, devolver_mano, permanente | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 174 | Mar de Azufre | al_comienzo_de, es_jugable_toda_fase, descartar_para_jugar | preventiva | No | No | Ventana de inicio de fase 5.A-D | DAR 5 (Fases) / 7.2 |
| 175 | Escamas de Azi | 1_por_turno, ventana_final | barajar, buscar, mover_castillo, mover_destierro, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 176 | Tesoro de Bandido | etb, ventana_vigilia, condicional | buscar, cambiar_fuerza, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 177 | Lahmu Inmortal | hace_dano, descartar_para_jugar | mover_destierro | No | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 178 | Arturo de Bretaña | etb, 1_por_turno | buscar, exhumar, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 179 | Wyrm de la Plaga | etb, 1_por_turno, condicional | robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 180 | Shango | 1_por_turno, ventana_vigilia, al_comienzo_de | convertir_en, perder_habilidad, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 182 | Príncipe Ur Nammu | 1_por_turno, ventana_vigilia | barajar, robar | No | No | Excepción de coste mínimo 0 (DAR 8 Coste) | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 183 | Herácles | etb | bloquear_habilidades, cambiar_fuerza | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 184 | Saltigue | etb | barajar, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 185 | Morgana | etb, ventana_vigilia | exhumar, mover_destierro, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 186 | Carro Egipcio | etb | buscar, cambiar_fuerza, mover_castillo, mover_destierro, otorgar_imbloq | Sí | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 187 | Hacha Danesa | 1_por_turno, ventana_vigilia | barajar, cambiar_fuerza, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 188 | Hacha de Seth | 1_por_turno, ventana_vigilia | barajar, buscar, cambiar_fuerza, mover_destierro | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 189 | Spada da Lato | etb | cambiar_fuerza, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 190 | Laboratorio Maldito | 1_por_turno, ventana_vigilia | auto_retirar, buscar, exhumar, mover_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 191 | Malleus Maleficarum | etb, al_comienzo_de | devolver_mano, nombrar | No | No | Pérdida de texto total vs inmunidades (DAR 7.1 / 7.4) | DAR 7.2 (ETB) / DAR 6.C |
| 200 | Stonehenge | 1_por_turno, ventana_vigilia | devolver_mano, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 201 | Karakórum | 1_por_turno | barajar, cambiar_fuerza, mirar_castillo | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 202 | Xanadú | 1_por_turno, condicional | fuerza_a_cero, robar | No | No | Pérdida de texto total vs inmunidades (DAR 7.1 / 7.4) | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 203 | Arco del Triunfo | sale_del_juego | barajar, cambiar_fuerza, mover_destierro | No | No | ninguna | DAR 6.D / 8 (Respuesta) |
| 204 | Túnel de Madriguera | 1_por_turno, ventana_vigilia, ventana_final, condicional | buscar, mover_castillo, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 205 | Laboratorio siniestro | 1_por_turno, ventana_vigilia | buscar, mover_castillo, mover_destierro, otorgar_furia | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 206 | Tumba de la Esperanza | 1_por_turno, ventana_final | agrupar, anular, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 210 | Compendium Maleficarum | al_comienzo_de | nombrar | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 212 | Tetramorfo | etb, 1_por_turno | robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 213 | Salmón del Saber | al_comienzo_de | preventiva, robar | No | No | ninguna | DAR 5 (Fases) / 7.2 |
| 214 | Carro de Sol | 1_por_turno | auto_retirar, otorgar_imbloq | Sí | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 215 | Yelmo Jepresh | 1_por_turno | auto_retirar, barajar, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 216 | Legión de Honor | 1_por_turno, ventana_vigilia | cambiar_fuerza | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 217 | Flor de Lis | etb | barajar, mirar_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 219 | Directorium Inquisitorum | etb | buscar, mover_castillo, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 221 | Was | etb, ventana_final, condicional | mirar_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 222 | Udjat | 1_por_turno, ventana_final | barajar, cambiar_fuerza, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 223 | Hem Hem Real | 1_por_turno | devolver_mano, robar | No | No | ninguna | DAR 7.2 / 7.3 / 7.5 (1/turno) |
| 224 | Abu Simbel | etb | cambiar_fuerza, ganar_control | No | No | Cambio de controlador; zona de salida = dueño (DAR 8) | DAR 7.2 (ETB) / DAR 6.C |
| 225 | Onsen | etb | auto_retirar, barajar, buscar, mover_castillo | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |
| 226 | Hidromiel | etb | barajar, robar | No | No | ninguna | DAR 7.2 (ETB) / DAR 6.C |

---

## Sección 3 — Reglas y Sistemas que el Motor Necesita y No Tiene

### 3.1 Sistema de Prevención, Anulación y Cancelación (37 cartas)
- **Cartas que lo demandan:**
  #021 Gran Diluvio, #022 El Arca, #028 Miguel, #030 Ángel Gabriel, #034 Rafael, #035 Lucifer, #037 Juicio de Vigilantes, #041 Visión de Enoc, #042 Séptimo Sello, #056 Marca de la Bestia, #058 El Dragón Emerge, #061 Sexto Sello, #083 Canaán, #088 Matusalén, #095 Orden Restaurado, #096 Expulsar el Mal, #101 Juicio de Metatrón, #102 Dos de cada uno, #112 Diadema Angelical, #113 Corona de la Bestia, #128 Hijo de la bestia, #131 Lamec, #135 Despertar de Behemot, #136 Fin de Travesía, #140 Segundo Sello, #141 Armadura Celestial, #154 Abadón, #162 Antipas, #166 Canto de los Serafin, #167 Rugido de Titán, #195 Invocar Anfibios, #199 Voces de Hielo, #206 Tumba de la Esperanza, #207 Huitzilin, #211 Santa Diestra, #217 Flor de Lis, #221 Was.
- **Citas DAR:**
  > "Anular. Es la acción de evitar que un Talismán se resuelva o que un Aliado, Arma o Tótem entre en juego. Sólo se puede Anular una carta en el momento que es jugada y luego de que se hayan pagado todos sus costes. Esa carta va directamente al Cementerio de su dueño sin efecto... Las cartas de Oro no se juegan, por lo tanto, nunca pueden ser Anulados." (DAR Sección 8, Glosario).
  
  > "Cancelar. Las habilidades Disparadas o Activadas, pueden ser canceladas, lo que implica que no se resolverá y quedará sin efecto. Todos los costos pagados para la utilización de dicha habilidad no se recuperarán y la habilidad se considera utilizada. La cancelación no afecta ni hace objetivo a la carta que es fuente de esa habilidad sino al efecto." (DAR Sección 8, Glosario).
  
  > "Prevenir. Prevenir o evitar se entiende como impedir que se realice una acción de juego en particular. En general la prevención se juega en respuesta a que fuera a ocurrir la acción, pero también puede darse como una habilidad continua de prevención." (DAR Sección 8, Glosario).

### 3.2 Sistema de Revelación y Visualización de Zonas Privadas (17 cartas)
- **Cartas que lo demandan:**
  #025 Trono del Cielo, #029 Gran Dragón, #031 Semyazza, #048 Zadquiel, #053 Noé, #064 El Abismo, #075 Valefor, #103 Ascenso de Enoc, #137 Corromper, #153 Sandalfón, #165 Falso Profeta, #195 Invocar Anfibios, #198 Ragnarok, #201 Karakórum, #203 Arco del Triunfo, #217 Flor de Lis, #221 Was.
- **Citas DAR:**
  > "Mostrar. Es la acción realizada por un jugador de proporcionar información de una zona de juego privada a otros jugadores... Mostrar es una acción que entrega información pública, por lo que ambos, el controlador del efecto o habilidad tanto como su oponente pueden tener acceso a esta información." (DAR Sección 8, Glosario).
  
  > "Mirar. Es la acción que realiza el propio jugador observando información de una zona de juego privada sin que haya intervención de su oponente... Mirar es una acción que entrega información no pública, por lo que sólo el controlador del efecto o habilidad puede tener acceso a esta información." (DAR Sección 8, Glosario).

### 3.3 Sistema de Transferencia y Retención de Control (5 cartas)
- **Cartas que lo demandan:**
  #030 Ángel Gabriel, #049 Leviathan, #055 Belcebú, #193 Expulsar del Edén, #224 Abu Simbel.
- **Citas DAR:**
  > "Controlador. Las cartas en Zonas dentro del juego tienen un controlador, que es el jugador dueño de esa Zona... Al jugar una carta, esa carta entra bajo el control de quien la jugó (excepto tal vez las Armas), a la Zona dentro del juego correspondiente a su tipo de carta." (DAR Sección 8, Glosario).
  
  > "Dueño. El dueño de una carta es el jugador que comenzó con esa carta en su Castillo. Las cartas sólo pueden ir a una Zona fuera del juego de su dueño, independiente de quién la controlaba antes de salir del juego." (DAR Sección 8, Glosario).

### 3.4 Sistema de Selección Aleatoria (Azar) (4 cartas)
- **Cartas que lo demandan:**
  #019 El Gran Descenso, #154 Abadón, #173 Altar del Juramento, #198 Ragnarok.
- **Citas DAR:**
  > "Afectar. Cambiar la Zona de una carta afecta a esa carta excepto en dos situaciones: 1- Las cartas que por efectos aleatorios cambien desde una zona privada a otra pública o privada, no se consideran afectadas. Esto incluye robar, desterrar del tope, descartar al azar, o mostrar cartas hasta mostrar algo." (DAR Sección 0 #5 y Sección 8, Glosario).

### 3.5 Sistema de Efectos Continuos (`continuo: true`) (27 cartas)
- **Cartas que lo demandan:**
  #028 Miguel, #029 Gran Dragón, #042 Séptimo Sello, #043 Espada del Juicio, #047 Belfegor, #048 Zadquiel, #053 Noé, #056 Marca de la Bestia, #070 Danel, #072 Remiel, #073 Dagon, #076 Metatrón, #077 Moloch, #086 Elías, #087 Abel, #099 Legión Demoniaca, #108 Lanza del Juramento, #113 Corona de la Bestia, #134 Azrael, #148 Demonios del Abismo, #158 Cush, #161 Cuatro Esposas, #162 Antipas, #171 Alas de Angel, #186 Carro Egipcio, #205 Laboratorio siniestro, #214 Carro de Sol.
- **Citas DAR:**
  > "A las habilidades continuas no se les puede responder (cancelación prevención, etc.) ni aplicar costes adicionales ya que no se utilizan en un instante particular sino que comienzan a funcionar desde que la carta entra en juego, incluso antes de que se disparen las habilidades de entrada de esa carta u otras." (DAR Sección 7.2).
  
  > "Superposición de habilidades continuas que se contradicen: en cuyo caso, siempre tendrá prioridad el efecto en negativo (por ejemplo entre ganar una habilidad y perder esa habilidad, el negativo es perderla, entre realizar una acción y una restricción sobre esa acción el negativo es la restricción, etc). Si no hay un efecto en negativo, prevalece la habilidad continua que primero se encontraba en juego con habilidad por sobre las que vayan entrando." (DAR Sección 7.4).

---

## Sección 4 — Dictamen Oficial para Dudas Bloqueantes ETB (D1 a D5)

### D1 — Agotamiento del Castillo al Botar
- **Caso analizado:** Daga del Bandido ("Cuando entra en juego, cada jugador Bota cuatro cartas") con un jugador que posee 2 cartas en su Castillo.
- **Dictamen oficial:**
  1. **Resolución parcial:** El efecto se resuelve "en la medida de lo posible" conforme a DAR 7.1 y Glosario "Botar" (`08_glosario.md:55-57`):
     > "Las cartas se 'Botan' del tope del Mazo Castillo de una en una, por lo que si un efecto de carta o habilidad permite Botar más cartas de las que tiene ese Mazo Castillo, se resuelve en medida de lo posible."
  2. **Derrota inmediata por Castillo vacío:** Al botar las 2 cartas restantes una a una hacia el Cementerio, el Castillo llega a 0 cartas. En ese instante exacto se aplica taxativamente DAR Sección 2.1 "Castillo" (`02_zonas.md:11`):
     > "Si en algún momento del juego, no tienes cartas en el Mazo Castillos, pierdes el juego."
     La derrota es instantánea, sin esperar el final de la fase ni del turno.
  3. **Selección de cartas:** El jugador afectado **NO** elige qué cartas caen. Las cartas van estrictamente del tope del Castillo al Cementerio de una en una (`08_glosario.md:55`).
  4. **Efectos simultáneos a ambos jugadores:** Según DAR Glosario "Botar" (`08_glosario.md:53-54`):
     > "Los efectos que hacen Botar cartas a ambos jugadores al mismo tiempo, deben resolver completamente cada parte de su habilidad."
     Si un jugador se queda sin cartas en el proceso, pierde inmediatamente. Si ambos vaciaran su Castillo simultáneamente, ambos pierden en ese instante.

### D2 — "Botar" como Coste y Pagos Parciales
- **Caso analizado:** Belfegor, Azazel, Marchosias, Escamas de Azi, Stonehenge.
- **Dictamen oficial:**
  1. **Destino del daño al pagar coste:** **SÍ, va al propio Castillo.**
     > "Botar. Los efectos de cartas que hacen referencia a 'Botar' implican hacer daño al Castillo del jugador afectado." (DAR Sección 8, Glosario, `08_glosario.md:51-52`).
     > "Coste: Es un requerimiento de recursos (cartas del Mazo, cartas de la Mano, Oros, etc)." (DAR Sección 7.1, `07_habilidades.md:6-7`).
     El jugador que activa la habilidad es el sujeto obligado a pagar el recurso de su propio Mazo Castillo.
  2. **Legalidad si no hay cartas suficientes:** **ES ILEGAL (no se puede utilizar la habilidad).**
     A diferencia de los efectos (que admiten resolución parcial "en la medida de lo posible"), los costes y condiciones son de cumplimiento binario y obligatorio al 100%:
     > "Los costes y condiciones deben poder cumplirse en su totalidad para utilizar una habilidad, mientras que los efectos podrían cumplirse parcialmente si el estado de juego no permite resolver completo (en medida de lo posible)." (DAR Sección 7.1, `07_habilidades.md:8-11`).
     > "Los costes deben poder pagarse exitosamente para intentar jugar una carta o utilizar una habilidad, si un efecto de reemplazo o una prevención se aplica al coste de una carta o la utilización de una habilidad, esa carta no puede jugarse o esa habilidad no puede utilizarse." (DAR Sección 8, Glosario, `08_glosario.md:168-171`).
     Si la carta exige "Bota 3 cartas" como coste y el jugador tiene 2 cartas en el Castillo, la habilidad no puede ser declarada ni activada.
  3. **Escamas de Azi ("Descarta una carta o Bota tres cartas"):**
     La conjunción disyuntiva "o" en el coste define una **elección libre del jugador controlador** entre dos costes alternativos al momento de declarar la habilidad (Paso A):
     > "Paso A: Se debe declarar la utilización de la habilidad... se verifican y cumplen las condiciones... y se selecciona el efecto que se quiere utilizar en caso de que la habilidad te permita elegir." (DAR Sección 7.3, `07_habilidades.md:50-53`).
     > "Coste Alternativo: Corresponde a una alternativa a pagar del coste... se requiere realizar una acción específica en reemplazo del pago..." (DAR Sección 8, Glosario, `08_glosario.md:154-159`).
     El jugador elige cuál coste pagar, con la restricción legal de que la opción seleccionada debe poder pagarse al 100%. Si tiene 0 cartas en mano, no puede elegir descartar; si tiene 2 cartas en Castillo, no puede elegir botar 3.

### D3 — Conteo de Cartas para Daño Variable
- **Baphomet (#068) ("...tantas cartas como Aliados controles..."):**
  - **SÍ se cuenta a sí mismo.**
  - **Cita y fundamentación:** Las habilidades de entrada ("Cuando entra en juego...") se disparan una vez que la carta ya entró exitosamente a la zona de juego en el Paso E de Jugar una Carta (`06_jugar_cartas.md:29-31`). Al momento de dispararse y resolver su efecto en el Paso E de la habilidad (`07_habilidades.md:63-64`), Baphomet ya reside físicamente en la Línea de Defensa bajo el control de su jugador (`08_glosario.md:124-130`). Dado que el texto no especifica "otros Aliados", Baphomet es un Aliado bajo tu control y se suma al conteo.
- **Wyrm de la Plaga (#179) ("...por cada Oro en juego"):**
  - **SÍ incluye Reserva de Oro y Oro Pagado (de ambos jugadores).**
  - **Cita y fundamentación:** El DAR clasifica formalmente las zonas en "Zonas dentro del juego" y "Zonas fuera del juego" (`02_zonas.md:5-6`).
    Tanto la Reserva de Oro (`02_zonas.md:17`: *"La Reserva de Oro es una zona dentro del juego"*) como la Zona de Oro Pagado (`02_zonas.md:21`: *"La Zona de Oro Pagado es una zona dentro del juego"*) son zonas dentro del juego. El texto de la carta dice "en juego" sin acotar a un jugador ni a una subzona, por lo que abarca todos los Oros (Reserva y Pagado) de ambos jugadores (incluyendo el Oro Inicial).
- **Shango (#180) ("...por cada Tótem en juego"):**
  - **SÍ incluye la Línea de Apoyo y cartas convertidas en Tótem.**
  - **Cita y fundamentación:** La Línea de Apoyo es la zona dentro del juego designada para los Tótems (`02_zonas.md:33-36`). Además, según DAR Glosario "Convertir" (`08_glosario.md:136-140`):
    > "Convertir es un efecto de habilidades que transforma el tipo de una carta u otra característica, por ejemplo, convertir un Tótem en un Aliado, permitiéndole comportarse como el nuevo tipo de carta. Cuando una carta se convierte en otro tipo de carta, el nuevo tipo reemplaza a todos los otros tipos anteriores (a menos que se especifique lo contrario)."
    Cualquier Aliado u Oro convertido en Tótem adquiere el tipo Tótem a todos los efectos y cuenta para el cálculo de Shango. De forma análoga, un Tótem convertido en otro tipo dejaría de contar.

### D4 — Timing del ETB y Ventana de Respuesta (Prioridad Crítica)
- **Timing del disparo:**
  - El Aliado se juega siguiendo los pasos de Jugar una Carta (DAR Sección 6, A a E).
  - En el Paso D de jugar la carta, el oponente puede responder únicamente con **Anulación** o prevención sobre la carta que se está jugando.
  - En el Paso E de jugar la carta, si no fue anulada, entra a la Línea de Defensa.
  - **Recién al entrar a la Línea de Defensa** se produce el evento desencadenante que dispara la habilidad ETB.
  - La habilidad ETB es una **Habilidad Disparada independiente** que inicia su propio ciclo completo de 5 pasos (DAR Sección 7.3, A a E).
- **¿Se puede Anular el ETB? ¿Vuelve a la mano?:**
  - **Diferencia conceptual estricta (DAR Glosario):**
    - **Anular (`08_glosario.md:29-33`):** Aplica exclusivamente a **cartas que se están jugando**. Si se anula la carta en el Paso D de jugarla, va al Cementerio y su ETB nunca se dispara.
    - **Cancelar (`08_glosario.md:74-77`):** Aplica a **habilidades disparadas o activadas**.
      > "Las habilidades Disparadas o Activadas, pueden ser canceladas, lo que implica que no se resolverá y quedará sin efecto... La cancelación no afecta ni hace objetivo a la carta que es fuente de esa habilidad sino al efecto."
  - **Permanencia del Aliado:** Si la carta ya entró en juego y en el Paso D de su habilidad ETB el oponente usa un efecto de cancelación de habilidad, **el Aliado PERMANECE en la Línea de Defensa**. En ningún caso vuelve a la mano ni va al Cementerio, ya que la cancelación afecta estrictamente al efecto de la habilidad, no a la carta fuente.
- **El Bandido Egipcio (#127) ("...busca dos Oros en el Castillo oponente..."):**
  - **Quién busca y quién elige:** El **controlador del efecto** (quien jugó a El Bandido Egipcio).
  - **Cita DAR Glosario "Buscar" (`08_glosario.md:59-72`):**
    > "• Siempre que se busque una carta, esta va a la mano del controlador del efecto, a menos que se especifique lo contrario...
    > • Buscar una carta en una Zona privada es una acción que no hace objetivo, y por esto puede iniciarse una búsqueda en una Zona de información reservada y fallar voluntariamente la búsqueda...
    > • Siempre que se busque una carta en un Castillo, ese Castillo debe ser barajado posteriormente, se haya encontrado o no el objeto de búsqueda."
  - El controlador de El Bandido Egipcio revisa el Castillo del oponente, selecciona él mismo los dos Oros, los envía a la zona de destino y luego se baraja el Castillo oponente.

### D5 — "Genera un Oro" / "Genera un Oro para Jugar" (Prioridad Crítica)
- **¿Qué carta aparece?:**
  - **NINGUNA carta física.**
  - **Cita DAR Glosario "Generar" (`08_glosario.md:280-284`):**
    > "Existen cartas que generan Oros por efectos. **Estos Oros no son cartas físicas sino Oros virtuales** y son el primer Oro que se debe utilizar a la hora de pagar el coste de una carta o habilidad, no se puede elegir pagar un coste moviendo un Oro desde la Reserva al Oro pagado si se podría haber pagado ese coste con un Oro generado."
  - En la arquitectura del simulador, esto debe representarse como un contador o pool de maná/oro virtual temporal (`virtual_gold_pool`), nunca instanciando una entidad `Card` ni modificando el mazo.
- **Clamor de los Justos (#098) ("...Genera un Oro para jugar Armas y/o Caballeros..."):**
  1. **Consumo prioritario obligatorio:** Según DAR Glosario "Generar" (`08_glosario.md:282-284`), si se va a pagar el coste de un Arma o Caballero, es mandatorio gastar el Oro virtual antes de poder mover Oros físicos de la Reserva a la Zona de Oro Pagado.
  2. **Restricción de uso / Filtro:** El Oro generado está etiquetado con la restricción especificada en su texto (`Armas | Caballeros`). No puede utilizarse para pagar otras cartas ni habilidades no contempladas.
  3. **Duración y Expiración:** DAR Glosario "Generar" (`08_glosario.md:285-287`):
    > "Los Oros generados duran sólo por el turno en el que fueron generados a menos que se especifique lo contrario, por lo que de no utilizarse esos Oros se pierden al final del turno."
    Si el Oro generado no se consume durante el turno en curso, se disipa automáticamente en la Fase Final sin generar ningún efecto residual.
