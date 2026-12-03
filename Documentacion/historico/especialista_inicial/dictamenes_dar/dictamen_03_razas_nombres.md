# DICTAMEN 03 — Razas, "de nombre X" y Construcción de Filtros por Nombre

**Destinatario:** Equipo de desarrollo del simulador *Mitos y Leyendas*  
**Especialista:** Reglas Oficiales de *Mitos y Leyendas: Ángeles y Demonios (Vigilantes)*  
**Fecha:** 2026-09-28  
**Documentos previos vinculados:** `docs/dar/resolucion_reglas_6b.md` (D1–D6), `docs/dar/dictamen_02_continuas_activadas.md` (D7–D16)  
**Documentos normativos de referencia:**  
- *DAR General* (Abril 2026): Secciones 1 (Elementos), 3 (Tipos de Carta), 8 (Glosario).  
- *DAR Furia Extendido* (Enero 2023): Sección 4.9 (*Concordancias de nombre*), Sección 5.1.  
- *Fe de Erratas Oficial* (Mayo 2026): Rulings sobre cartas de arquetipo (ej. *Colaborador Titán*).  
- *Corpus de 302 cartas físicas transcritas* (`C:\Users\Zek\Desktop\Escritura\datos\verificacion\texto\`).  

---

## 1. Resoluciones Detalladas (D17 a D22)

### D17.1 — BLOQUEANTE
**Veredicto:** "una carta de nombre Azi" significa cualquier carta cuyo nombre **contiene** "Azi" como palabra o raíz (concordancia de nombre). No exige coincidencia exacta de la totalidad del nombre.  
**Cita DAR:** `docs/dar/DAR_Furia_Extendido_2023-01.pdf`:p.15-16, Sección 4.9 — *"Las de concordancia de nombre, son un tipo de condición que existe para efectos de juego, para cumplir estas condiciones debe coincidir la raíz del nombre de la carta, la cuál está destacada en las Habilidades de las cartas porque está escrita en Letra Cursiva sin importar el resto del nombre de la carta."* En concordancia con `docs/dar/secciones/01_elementos.md`:4-7.  
**Consecuencia para el motor:** El selector del efecto ETB de #073 *Dagon* debe evaluar concordancia léxica de nombre (`"Azi" in card.name` o tokenización de palabra completa), y no igualdad estricta (`card.name == "Azi"`). En el pool de 302 cartas, encuentra legítimamente a #151 (*Azi Demoniaco*), #152 (*Azi del Abismo*) y #175 (*Escamas de Azi*).  
**Caso de prueba:** Jugador A dispara el ETB de #073 *Dagon*. En su Castillo se encuentran #151 *Azi Demoniaco*, #152 *Azi del Abismo*, #175 *Escamas de Azi* y #001 *Caballero Templario*. El motor debe ofrecer como objetivos válidos a #151, #152 y #175.

---

### D17.2 — BLOQUEANTE
**Veredicto:** **SÍ, #167 Rugido de Titán se auto-protege.** Al tener la raíz "Titán" en su propio nombre, califica formalmente como "una carta Titán" y su cláusula de prevención impide que sea Anulada, cancelada o afectada por efectos oponentes mientras se encuentra en la Pila de resolución.  
**Cita DAR:** `docs/dar/DAR_Furia_Extendido_2023-01.pdf`:p.15-16, Sección 4.9 — *"Las de concordancia de nombre... debe coincidir la raíz del nombre de la carta... sin importar el resto del nombre de la carta."* Rugido de Titán posee la raíz "Titán" en su nombre impreso.  
**Consecuencia para el motor:** En el ciclo de vida de la Pila/resolución de cartas, cuando se declara jugar #167 *Rugido de Titán*, ninguna respuesta oponente de tipo "Anula un Talismán" o "Cancela" puede tomarla como blanco válido ni resolver anulación sobre ella. El Talismán es auto-protegido.  
**Caso de prueba:** Jugador A declara el juego de #167 *Rugido de Titán*. Jugador B intenta responder con una carta de anulación (ej. *Fe sin Límite*). El motor bloquea la acción o determina que la anulación queda prevenida sin efecto, completando la resolución de *Rugido de Titán*.

---

### D17.3 — BLOQUEANTE
**Veredicto:** #075 Valefor **pasa a llamarse "Azi"** (su nombre de juego se sustituye por "Azi") además de transformarse en tipo Oro, ganar la habilidad descrita y moverse a la zona de Oro Pagado hasta el próximo turno.  
**Cita DAR:** `docs/dar/secciones/08_glosario.md`:136-140 — *"Convertir es un efecto de habilidades que transforma el tipo de una carta u otra característica... permitiéndole comportarse como el nuevo tipo de carta. Cuando una carta se convierte en otro tipo de carta, el nuevo tipo reemplaza a todos los otros tipos anteriores (a menos que se especifique lo contrario)."*  
**Consecuencia para el motor:** Mientras dure la conversión temporal de #075: `card.tipo = CardType.ORO`, `card.nombre = "Azi"`, pierde su Fuerza y Raza, y obtiene la habilidad indicada. Para el conteo de Oros Azi de Dagon (#073), aporta el nombre único "Azi".  
**Caso de prueba:** Jugador A inflige daño con #075 *Valefor* y activa su habilidad de conversión. La carta pasa al Oro Pagado con tipo Oro y nombre "Azi". Al chequear condiciones de Oros Azi, el motor reconoce a esta carta como un Oro de nombre "Azi".

---

### D18.1 — BLOQUEANTE
**Veredicto:** **Es una referencia por concordancia de nombre / arquetipo.** NO constituye un tipo de carta ni una categoría reglamentaria formal del DAR, sino una elipsis de diseño propia de *Mitos y Leyendas* para abreviar "carta [de nombre] X".  
**Cita DAR:** `docs/dar/DAR_Furia_Extendido_2023-01.pdf`:p.15-16, Sección 4.9 ("Concordancias de nombre") y `docs/dar/secciones/01_elementos.md`:14-16, 23-25. El DAR fija estrictamente 5 tipos de carta (Aliado, Arma, Tótem, Talismán, Oro). Frases como "un Azi", "un Bandido", "una carta Titán" o "un Sello" son formas abreviadas equivalentes a "una carta cuyo nombre contiene [Azi / Bandido / Titán / Sello]".  
**Consecuencia para el motor:** No crear nuevos enums de `CardType`. Cualquier término en un filtro que no coincida con los 5 tipos de carta ni con las 9 razas canónicas debe enrutarse a un filtro de concordancia de nombre: `NameContainsFilter(arquetipo)`.  
**Caso de prueba:** Jugador A activa el efecto de #175 *Escamas de Azi* ("buscar un Oro o un Azi"). El filtro evalúa `card.is_oro() or "Azi" in card.name`. El motor muestra tanto cartas Oro como a los Aliados #151 *Azi Demoniaco* y #152 *Azi del Abismo*.

---

### D18.2 — BLOQUEANTE
**Veredicto:** No es una categoría vacía: **es un arquetipo por concordancia de nombre plenamente poblado en la edición**.  
**Cita DAR:** `docs/dar/DAR_Furia_Extendido_2023-01.pdf`:p.15-16, Sección 4.9. Los arquetipos operan buscando la subcadena en el nombre de la carta (`card.name.contains(arquetipo)`).  
**Consecuencia para el motor:** Se establece la correspondencia directa de arquetipos de *Ángeles y Demonios: Vigilantes*:  
- **Azi:** #151 *Azi Demoniaco*, #152 *Azi del Abismo*, #175 *Escamas de Azi* (más conversiones de #075 *Valefor*).  
- **Titán:** #146 *Cuerno de Titán*, #164 *Titán Abismal*, #167 *Rugido de Titán*.  
- **Bandido:** #140 *Bandido del Desierto*, #170 *Bandido del Abismo*, #176 *Daga del Bandido*.  
- **Sello:** #063 *Sello de la Plaga*, #118 *Sello de Sombras*, #119 *Sello de Fuego*, #120 *Sello del Abismo*, #171 *Sello Celestial*, #172 *Sello de la Luz*, etc.  
**Caso de prueba:** Se juega #176 *Daga del Bandido* ("Tus Aliados Bandido ganan 1 de Fuerza"). El motor otorga +1 de Fuerza automáticamente a #140 *Bandido del Desierto* y #170 *Bandido del Abismo*.

---

### D18.3 — BLOQUEANTE
**Veredicto:** **SÍ, cuenta como "un Azi" y como "de nombre Azi".** Al haber adoptado el nombre "Azi" por conversión, satisface simultáneamente cualquier filtro abreviado ("un Azi") o formal ("de nombre Azi").  
**Cita DAR:** `docs/dar/secciones/08_glosario.md`:136-140 ("Convertir") y `docs/dar/DAR_Furia_Extendido_2023-01.pdf`:p.15-16 ("Concordancias de nombre").  
**Consecuencia para el motor:** La comprobación de arquetipo consulta la característica actual `card.name`. No se requiere lógica bifurcada: si la carta se llama "Azi", califica para todas las referencias léxicas a Azi.  
**Caso de prueba:** #075 *Valefor* está convertido como "Oro de nombre Azi". Un efecto pide "destruye un Azi" o "busca un Azi". Valefor es objetivo legal y válido para dicho efecto.

---

### D19.1 — BLOQUEANTE
**Veredicto:** "de distinto nombre" significa **distinto nombre entre sí** dentro del conjunto de Oros Azi que controles. No significa distinto respecto a Dagon.  
**Cita DAR:** Ninguna expresa: es la sintaxis universal y unívoca de redacción en *Mitos y Leyendas* (concordante con `docs/dar/secciones/08_glosario.md`:86-94 "Copia"). La fórmula "por cada [Filtro] de distinto nombre que controles" cuantifica la cardinalidad del conjunto de nombres únicos: `len({oro.name for oro in oros_azi_controlados})`.  
**Consecuencia para el motor:** El cálculo de bonificación de #073 *Dagon* debe implementarse como:  
`bono = 2 * len(set(oro.name for oro in oros_controlados if is_oro_azi(oro)))`.  
Nunca debe compararse contra el nombre "Dagon".  
**Caso de prueba:** Jugador A controla a #073 *Dagon* y 3 copias de #175 *Escamas de Azi* en su reserva de Oros. El conjunto de nombres es `{"Escamas de Azi"}` (tamaño 1). Dagon gana exactamente +2 de Fuerza (Fuerza final: 4), no +6.

---

### D19.2 — BLOQUEANTE
**Veredicto:** **SÍ, existe una diferencia crítica en partidas reales.** Permite evitar que copias duplicadas del mismo Oro Azi inflen artificialmente la bonificación de Dagon.  
**Cita DAR:** Ninguna: es deducción directa de la mecánica de conteo de nombres únicos frente a conteo simple de instancias.  
**Consecuencia para el motor:** Es estrictamente mandatorio implementar la reducción por nombres únicos (`set()`).  
**Caso de prueba:**  
- **Caso A (Copias repetidas):** Controlas 3 *Escamas de Azi*. Con lectura "entre sí" (CORRECTA) -> bono = +2. Con lectura "distinto a Dagon" (INCORRECTA) -> bono = +6 (error de reglas).  
- **Caso B (Nombres variados):** Controlas 1 *Escamas de Azi* (#175) + 1 *Azi Demoniaco* (#151 convertido en Oro) + 1 *Valefor* (#075 convertido en Oro de nombre "Azi"). Nombres únicos: {"Escamas de Azi", "Azi Demoniaco", "Azi"} = 3 nombres -> bono = +6 en ambas lecturas.

---

### D20.1 — BLOQUEANTE
**Veredicto:** **SÍ, cuenta como Caballero, como Guerrero y como Héroe a la vez.** Por ende, 2 Aliados puramente Caballeros + #245 Custodios totalizan 3 Aliados de la misma Raza (Caballero) y cumplen la condición de #026 *Trono del Dragón*.  
**Cita DAR:** `docs/dar/secciones/01_elementos.md`:23-25 — *"Sólo las cartas de Aliado tienen una Raza asignada... También pueden existir Aliados sin Raza o con más de una Raza."* Pertenecer a múltiples razas implica ser miembro simultáneo de cada conjunto racial sin exclusión mutua.  
**Consecuencia para el motor:** Modelar la raza de un Aliado como una colección `Set[Raza]`. La condición "tres o más Aliados de la misma Raza" evalúa si existe al menos una raza cuya frecuencia en tus Aliados sea $\ge 3$:  
`any(sum(1 for a in mis_aliados if r in a.razas) >= 3 for r in TODAS_LAS_RAZAS)`.  
**Caso de prueba:** Jugador A controla #026 *Trono del Dragón*, 2 Aliados Caballero comunes y #245 *Custodios* (Caballero/Guerrero/Héroe). El conteo para Caballero es 3. La habilidad de *Trono del Dragón* se activa satisfactoriamente.

---

### D20.2 — BLOQUEANTE
**Veredicto:** **Es un conjunto matemático no ordenado.** El orden en que aparecen impresas las razas no otorga ninguna precedencia reglamentaria.  
**Cita DAR:** `docs/dar/secciones/01_elementos.md`:23-25. El reglamento no establece ninguna jerarquía entre razas concurrentes.  
**Consecuencia para el motor:** Usar colecciones de tipo `frozenset` o `set` (ej. `{"Caballero", "Guerrero", "Héroe"}`). Las consultas `r in card.razas` son conmutativas e independientes del orden textual.  
**Caso de prueba:** Un efecto afecta a "Guerreros" y otro a "Héroes". Ambos efectos se aplican con total validez sobre #245 *Custodios*, con independencia de que "Caballero" figure primero en la tarjeta física.

---

### D20.3 — BLOQUEANTE
**Veredicto:** Las 9 cartas multiraza (#245 a #250, y conceptuales #298 a #300) actúan como **enlaces o puentes raciales cruzados**, flexibilizando notablemente la activación de #026 Trono del Dragón.  
**Cita DAR:** `docs/dar/secciones/01_elementos.md`:23-25 y texto oficial de #026 *Trono del Dragón*.  
**Consecuencia para el motor:** Los 3 tríos de Aliados tri-raza de la edición:  
1. *Caballero / Guerrero / Héroe:* #245 *Custodios*, #248 *Paladín David*, #298 *Paladín de la luz*.  
2. *Eterno / Faerie / Sacerdote:* #246 *Arcanistas*, #249 *Ángel Samyaza*, #299 *Ángel Miguel*.  
3. *Bestia / Dragón / Sombra:* #247 *Nefandos*, #250 *La Última Bestia*, #300 *Lucifer el Caído*.  
Cualquier combinación de 3 cartas del mismo trío satisface automáticamente *Trono del Dragón* (aportan 3 de las 3 razas a la vez). Dos cartas del mismo trío más cualquier Aliado monoproductor de cualquiera de esas 3 razas también lo activan.  
**Caso de prueba:** Jugador A controla #245 *Custodios*, #248 *Paladín David* y 1 *Héroe* cualquiera. El conteo de Héroes es 3. *Trono del Dragón* se dispara.

---

### D21.1 — BLOQUEANTE
**Veredicto:** **CONFIRMADO AL 100%. Ninguna carta de las 302 contiene la frase "Se considera X en todas las Zonas".** Dicha cláusula fue una invención o ruido de la API pública raspada. D10.2 del Dictamen 02 queda formalmente **REVOCADO Y SUSTITUIDO**.  
**Cita DAR:** `docs/dar/secciones/01_elementos.md`:23-25. Cotejo exhaustivo contra las 302 transcripciones directas de cartas físicas en `C:\Users\Zek\Desktop\Escritura\datos\verificacion\texto\`. Las cartas #073 (*Dagon*), #083 (*Canaán*), #158 (*Cush*) y #133 (*Azazel*) poseen exclusivamente las razas impresas bajo su coste/fuerza (Dragón, Guerrero, Guerrero y Sombra, respectivamente).  
**Consecuencia para el motor:** Suprimir del motor el concepto de "raza adquirida fuera de juego" y cualquier filtro que busque texto relativo a "Se considera X en todas las Zonas". Dagon no es de Raza Azi; Dagon es de Raza Dragón y busca cartas por coincidencia léxica de nombre.  
**Caso de prueba:** En la inicialización de cartas, verificar que `#073 Dagon` tiene `razas == [Raza.DRAGON]`. No debe existir ninguna bandera ni atributo de `Raza.AZI`.

---

### D21.2 — BLOQUEANTE
**Veredicto:** **La cláusula no existe en la edición Ángeles y Demonios: Vigilantes.** Si bien en bloques históricos de MyL existieron habilidades similares para razas reales (ej. "Se considera Dragón en todas las zonas"), en esta edición el set de 302 cartas está cerrado y no contiene dicha mecánica.  
**Cita DAR:** `docs/dar/secciones/00_cambios_recientes.md` y `docs/dar/secciones/01_elementos.md`.  
**Consecuencia para el motor:** No implementar parsers ni estados latentes de cambio de raza global en zonas privadas. El pool de 302 cartas es autosuficiente y opera bajo las 9 razas canónicas y concordancia de nombre.  
**Caso de prueba:** Comprobar que en el motor ninguna carta activa reglas especiales de mutación racial en Castillo, Mano o Cementerio.

---

### D22.1 — SECUNDARIA
**Veredicto:** Las 9 razas identificadas (**Sombra, Caballero, Eterno, Bestia, Sacerdote, Dragón, Faerie, Guerrero, Héroe**) representan la **lista exhaustiva y oficial de Razas para el formato Imperio / Ángeles y Demonios: Vigilantes**.  
**Cita DAR:** `docs/dar/secciones/01_elementos.md`:23-25 y `docs/dar/DAR_General_2026-04.txt`:80-82, 198-201.  
**Consecuencia para el motor:** El enum `Raza` debe definirse con exactamente esos 9 miembros canónicos. Todo otro descriptor temático (Azi, Titán, Bandido, Sello, Draco, etc.) es un arquetipo por nombre y debe resolverse por filtrado de nombres, jamás como valor de `Raza`.  
**Caso de prueba:** Validación de integridad en tests: `assert set(Raza) == {"Sombra", "Caballero", "Eterno", "Bestia", "Sacerdote", "Dragon", "Faerie", "Guerrero", "Heroe"}`.

---

### D22.2 — SECUNDARIA
**Veredicto:** **CORRECTO. Un Tótem con Fuerza jamás cuenta para "tres Aliados de la misma Raza".** Un Tótem no es un Aliado y carece por completo de Raza según las reglas del juego.  
**Cita DAR:** `docs/dar/secciones/01_elementos.md`:23-25 (*"Sólo las cartas de Aliado tienen una Raza asignada"*), `docs/dar/secciones/03_tipos_de_carta.md`:20-23 (*"3.4 Tótems... no sirven para atacar o defender, sólo aportan con sus habilidades al estar en juego"*) y `docs/dar/secciones/08_glosario.md`:136-140 (*"Convertir"*).  
**Consecuencia para el motor:** La condición de #026 *Trono del Dragón* exige explícitamente `card.is_aliado()`. Cualquier otra carta en juego (Oros, Tótems, Armas), independientemente de sus modificadores o habilidades, se ignora en el cómputo de Aliados de la misma Raza a menos que haya sido explícitamente convertida en Aliado por un efecto.  
**Caso de prueba:** Jugador A controla 2 Aliados Dragón y 1 Tótem en juego. El motor evalúa que solo hay 2 Aliados Dragón; la condición de Trono del Dragón resulta falsa.

---

## 2. Tabla Resumen de Resoluciones

| Pregunta | Veredicto Sintético | Carácter | Cartas Clave / Pool Afectado |
|---|---|---|---|
| **D17.1** | Coincidencia de subcadena/raíz, no exacta | BLOQUEANTE | #073 Dagon, #151, #152, #175 |
| **D17.2** | Sí, Rugido de Titán se auto-protege | BLOQUEANTE | #167 Rugido de Titán |
| **D17.3** | Valefor pasa a llamarse "Azi" y es Oro | BLOQUEANTE | #075 Valefor, #073 Dagon |
| **D18.1** | Concordancia de nombre/arquetipo, no tipo | BLOQUEANTE | #175 Escamas de Azi, #167, #176 |
| **D18.2** | Arquetipo léxico poblado en la edición | BLOQUEANTE | Azi (4), Titán (3), Bandido (3), Sello (6+) |
| **D18.3** | Convertida cuenta como "un Azi" y "de nombre" | BLOQUEANTE | #075 Valefor, #151, #152 |
| **D19.1** | Distinto nombre entre sí (nombres únicos) | BLOQUEANTE | #073 Dagon, #175 |
| **D19.2** | Sí difiere con copias repetidas de #175 | BLOQUEANTE | #073 Dagon |
| **D20.1** | Sí, cuenta en sus 3 razas concurrentemente | BLOQUEANTE | #026 Trono del Dragón, #245 Custodios |
| **D20.2** | Conjunto no ordenado (sin jerarquía) | BLOQUEANTE | Las 9 cartas tri-raza (#245-#250, #298-#300) |
| **D20.3** | Actúan como comodines multirraciales | BLOQUEANTE | #026 Trono del Dragón |
| **D21.1** | Cláusula API inexistente; D10.2 anulado | BLOQUEANTE | #073, #083, #158, #133 |
| **D21.2** | No existe en Vigilantes; pool cerrado | BLOQUEANTE | Todo el pool de 302 cartas |
| **D22.1** | 9 razas oficiales canónicas y cerradas | SECUNDARIA | 116 Aliados de la edición |
| **D22.2** | Correcto: Tótems nunca cuentan para raza | SECUNDARIA | #026 Trono del Dragón, Tótems |

---

## 3. Lo que esto corrige formalmente

1. **Anulación formal de D10.2 del Dictamen 02:**
   - *Declaración previa viciada:* D10.2 asumió la veracidad de la frase *"Se considera Azi en todas las Zonas"* proveniente de los datos corruptos de la API.
   - *Rectificación definitiva:* Dicha cláusula **NO EXISTE** en ninguna carta física del juego. Dagon (#073) es puramente Dragón; Canaán (#083) y Cush (#158) son puramente Guerreros; Azazel (#133) es puramente Sombra. Queda revocada cualquier suposición de "raza adquirida globalmente".

2. **Reemplazo del Filtro de Razas Adquiridas por Concordancia de Nombre:**
   - Debe removerse del motor cualquier intento de parsear "raza adquirida en texto" para Azi, Bandido o Titán.
   - La arquitectura debe emplear un filtro léxico de subcadena/raíz sobre `card.name` para identificar arquetipos (`DAR Furia Extendido 4.9`), dejando el atributo `card.razas` reservado de forma pura para las 9 razas canónicas.

3. **Plena operatividad de Dagon (#073):**
   - Se disipa el temor de que la continua de Dagon sea "inerte":
     - #175 *Escamas de Azi* es un Oro impreso con "Azi" en su nombre.
     - #075 *Valefor* se convierte expresamente en un Oro llamado "Azi".
     - #151 *Azi Demoniaco* y #152 *Azi del Abismo* se convierten en Oro preservando su nombre con "Azi".
     - Dagon gana bonificación real y funcional en partidas ordinarias.

4. **Algoritmo de Conteo para Dagon:**
   - Debe calcularse mediante el tamaño del conjunto de nombres únicos (`len(set(...))`) de los Oros Azi controlados, impidiendo el cómputo múltiple de copias idénticas de *Escamas de Azi*.

5. **Estructura de Datos para Razas:**
   - La representación de razas en cartas debe ser `Set[Raza]`. Esto habilita de inmediato el soporte para las 9 cartas tri-raza en interacción con cartas de umbral racial como #026 *Trono del Dragón*.
