# COMPENDIO DE REGLAS OFICIALES: IMPERIO — ÁNGELES Y DEMONIOS: VIGILANTES
**Rol:** Especialista Investigador de Reglas de Mitos y Leyendas  
**Destino:** Base de conocimiento técnico para desarrollo del simulador determinista  
**Vigencia:** Documento Actualizado de Reglas (DAR) Abril 2026 / Fe de Erratas Mayo 2026 / Edición AyD: Vigilantes Julio 2026  

---

## 1. JERARQUÍA DE FUENTES Y METODOLOGÍA

Todas las reglas e interpretaciones de este compendio se clasifican estrictamente según la siguiente jerarquía:
- **Nivel 1 (Máxima prioridad):** DAR Oficial Imperio (Abril 2026), Fe de Erratas Oficial (Mayo 2026), Texto canónico de cartas de *Ángeles y Demonios: Vigilantes* (Base de datos SQLite / JSON oficial de Torneo MyL).
- **Nivel 2 (Alta prioridad):** Artículos técnicos oficiales de Klu / Fénix en `blog.myl.cl` (diseño de razas y mecánicas de Vigilantes).
- **Nivel 3 (Prioridad secundaria):** Criterios documentados de jueces de Imperio y consensos técnicos de la comunidad competitiva actual.
- **Nivel 4 (Último recurso):** Precedentes históricos (Primera Era, Primer Bloque, Crónicas). *Todo precedente de este nivel se rotula explícitamente como "PRECEDENTE HISTÓRICO — NO CONFIRMADO PARA IMPERIO".*

### Estados de Certeza:
1. **[Confirmado por regla oficial]** (Texto explícito del DAR)
2. **[Confirmado por aclaración/ruling]** (Publicación oficial o errata)
3. **[Deducción directa de las reglas]** (Inferencia lógica directa sin supuestos adicionales)
4. **[Interpretación probable]** (Solución técnica coherente ante ambigüedades menores)
5. **[No resuelto]** (Vacío o conflicto abierto registrado en Ambigüedades)

---

## 2. REGISTRO FORMAL DE HALLAZGOS Y ARQUITECTURA DE REGLAS

### 2.1 ESTRUCTURA COMPLETA DEL TURNO Y MÁQUINA DE ESTADOS

```mermaid
flowchart TD
    A[A. Fase de Agrupación] -->|A1: Comienzo / A2: Triggers / A3: Jugar cartas| B[B. Fase de Vigilia]
    B -->|B1: Triggers / B2: Jugar cartas inicio| B3[B3: Poner 1 Oro de Mano]
    B3 -->|B4: Vigilia Libre| B4Check{¿Declara Ataque?}
    B4Check -- Sí --> C[C. Batalla Mitológica]
    B4Check -- No / Sin Atacantes --> D[D. Fase Final]
    C -->|C1: Ataque| C2[C2: Bloqueo]
    C2 -->|C3: Guerra de Talismanes| C4[C4: Asignación de Daño]
    C4 --> D
    D -->|D1: Triggers / D2: Expiración efectos / D3: Robar 1 / D4: Descarte límite 8| EndTurn[Fin del Turno]
```

#### FASE A: AGRUPACIÓN
- **Tema:** Agrupación y comienzo de turno
- **Regla:** En esta fase, los Aliados en Línea de Ataque vuelven a la Línea de Defensa y los Oros en la Zona de Oro Pagado vuelven a la Reserva de Oro de forma automática.
  1. *Paso 1 (Comienzo del turno):* Concluyen efectos "hasta el próximo turno" o "hasta la próxima Agrupación". Se agrupan cartas.
  2. *Paso 2:* Disparan y resuelven habilidades "Al comienzo del turno", "Al comienzo de la Agrupación" o "En la Agrupación".
  3. *Paso 3:* Ventana de juego para cartas que puedan jugarse "Al comienzo de la Agrupación" o "En la Agrupación".
- **Fuente:** DAR Sección 5.A.
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - En el primer turno de la partida (Turno 1), la Fase de Agrupación **se omite completamente** (DAR 4.3). El juego arranca en Vigilia.
  - La expiración de efectos temporales ocurre *antes* de los triggers de inicio de agrupación.

#### FASE B: VIGILIA
- **Tema:** Estructura de la Vigilia y colocación de Oro de turno
- **Regla:** 
  1. *Paso 1:* Concluyen efectos "Hasta tu próxima Vigilia". Se disparan y resuelven habilidades "Al comienzo de la Vigilia".
  2. *Paso 2:* Se juegan cartas que indiquen "Al comienzo de la Fase de Vigilia".
  3. *Paso 3 (Colocación de Oro):* El jugador activo puede poner 1 Oro de su mano en la Reserva de Oro. Si realiza otra acción (jugar carta o activar habilidad) antes de poner Oro, **pierde el derecho a poner Oro de la mano durante el resto del turno** (salvo por efectos de cartas).
  4. *Paso 4 (Vigilia Libre):* El jugador activo puede jugar Aliados, Armas, Tótems, Talismanes y activar habilidades. El oponente **no tiene prioridad abierta** en este paso; solo puede actuar en respuesta (Paso D del flujo de juego).
- **Fuente:** DAR Sección 5.B.
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - El motor debe exigir explícitamente la acción de "Poner Oro" o "Cerrar ventana de Oro" antes de habilitar `VIGILIA_LIBRE`.
  - El jugador inactivo no recibe acciones en Vigilia a menos que el jugador activo declare jugar una carta o habilidad.

#### FASE C: BATALLA MITOLÓGICA (OPCIONAL)
- **Tema:** Subfases y pasos de combate
- **Regla:** La Batalla Mitológica solo ocurre si el jugador activo decide atacar y declara al menos un atacante legal.
  - **C1. Paso de Ataque:**
    - a. Disparan y resuelven habilidades "Al comienzo del Ataque".
    - b. Ventana para jugar cartas "Al comienzo del Ataque" o "En el paso de Ataque".
    - c. Declaración de atacantes: Aliados en Línea de Defensa que hayan estado en juego desde la última Agrupación de su controlador actual, o con habilidad **Furia**. Se mueven a la Línea de Ataque. Si no se declara ninguno, la Batalla termina y pasa directo a Fase Final.
    - d. Disparan y resuelven habilidades que reaccionan a la declaración de ataque.
  - **C2. Paso de Bloqueo:**
    - a. Disparan y resuelven habilidades "Al comienzo del bloqueo".
    - b. Jugar cartas "Al comienzo del bloqueo".
    - c. Declaración de bloqueadores: El defensor elige qué Aliados en Línea de Defensa bloquean (asignación 1 a 1: un bloqueador bloquea exactamente a un atacante). No es obligatorio bloquear.
    - d. Disparan y resuelven habilidades que reaccionan a la declaración de bloqueo.
    - *Regla de preservación de daño:* Si un bloqueador sale del juego antes de la asignación de daño, el daño del Aliado atacante **pasará completo al Castillo como si no hubiera sido bloqueado**.
  - **C3. Guerra de Talismanes:**
    - a. Disparan y resuelven habilidades "Al comienzo de la Guerra de Talismanes".
    - b. Jugar cartas "Al comienzo de la Guerra de Talismanes".
    - c. Ventana abierta de prioridad para Talismanes y habilidades.
      - **Prioridad inicial:** Corresponde al jugador **DEFENSOR** (inactivo).
      - **Alternancia:** Tras cada acción o pase, la prioridad cambia al otro jugador.
      - **Cierre del paso (Regla Anti-Loop):** Se requiere que **ambos jugadores cedan la prioridad de manera consecutiva**. Si un jugador pasa y el rival juega algo, quien pasó recupera el derecho a actuar cuando le devuelvan la prioridad.
  - **C4. Asignación de Daño:**
    - a. Disparan y resuelven habilidades "Al comienzo de la Asignación de Daño" / "En la asignación de Daño".
    - b. Jugar cartas en ese instante.
    - c. Aplicación simultánea de reglas de daño de combate (C4.1).
    - d. Disparan y resuelven habilidades que reaccionan al daño de combate o a Aliados destruidos en batalla.
- **Fuente:** DAR Sección 5.C.
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - El motor debe implementar un contador de pases consecutivos en C3 (`pases_consecutivos == 2`).
  - El atacante cuyo bloqueador haya sido destruido/desterrado en C3 pasa a estado no bloqueado automáticamente.

#### FASE D: FASE FINAL
- **Tema:** Cierre de turno, robo y descarte por límite
- **Regla:**
  1. *Paso a:* Disparan y resuelven habilidades "Al comienzo de la Fase Final" o "En la Fase Final".
  2. *Paso b:* Jugar cartas de Fase Final.
  3. *Paso c (Término del turno):* Concluyen efectos "hasta la Fase Final", "durante el resto del turno", "este turno", "hasta el final del turno". Se resetean contadores de acciones por turno (ej. límite de robo por turno).
  4. *Paso d (Robo de turno):* El jugador activo roba 1 carta de su Castillo. **Excepción canónica:** En el Turno 1 de la partida, el jugador que comienza **NO roba** (DAR 5.D.d).
  5. *Paso e (Límite de mano):* Si la mano excede 8 cartas, el jugador activo descarta hasta tener exactamente 8.
  6. *Paso f:* Se disparan y resuelven habilidades que reaccionan al descarte por límite hasta que no queden acciones pendientes. Concluye el turno y el control pasa al rival.
- **Fuente:** DAR Sección 5.D.
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - El robo del turno ocurre en la Fase Final (Paso d), NO al inicio del turno.
  - El chequeo de límite de 8 cartas ocurre después del robo de turno.

---

### 2.2 REGLAS DE DAÑO DE COMBATE Y DAÑO DIRECTO

- **Tema:** Cálculo de daño y resolución simultánea
- **Regla:**
  - **Fuerza Atacante > Fuerza Bloqueador:** El bloqueador es **Destruido** (va al Cementerio). La diferencia `Fuerza_Atacante - Fuerza_Bloqueador` se asigna al Castillo del defensor.
  - **Fuerza Atacante == Fuerza Bloqueador:** Ambos Aliados son **Destruidos**. El Castillo defensor recibe 0 daño.
  - **Fuerza Bloqueador > Fuerza Atacante:** El atacante es **Destruido**. Ningún Castillo recibe daño.
  - **Atacante No Bloqueado:** Toda su Fuerza se asigna como daño al Castillo.
  - **Suma de daño:** El daño asignado por todos los atacantes no bloqueados o vencedores **se suma y pasa al Castillo como un solo daño total**.
  - **Resolución simultánea:** Las comparaciones de fuerza ocurren en un único instante algebraico.
  - **Mecánica de daño al Castillo (Botar):** Cada punto de daño recibido implica mover la carta superior del Castillo al Cementerio, de una en una. Si un efecto reemplaza el destino (ej. daño al Destierro), las cartas van directo al Destierro sin tocar el Cementerio.
  - **Derrota:** Si en cualquier momento el Mazo Castillo queda con 0 cartas, su dueño pierde el juego inmediatamente.
  - **Reducción de daño:** El jugador defensor decide de qué Aliados o fuentes se reduce el daño sobre el total.
- **Fuente:** DAR Sección 5.C4.1, 7.1, 8 (Glosario: "Botar", "Daño", "Reducción de Daño").
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - Destrucción por combate no es un efecto de carta, sino una regla intrínseca de la fase. Cartas con `Indestructible` sobreviven a la asignación de daño independientemente de la fuerza rival.

---

### 2.3 FLUJO CANÓNICO PARA JUGAR UNA CARTA O UTILIZAR UNA HABILIDAD

El DAR (Secciones 6 y 7.3) establece un protocolo universal y determinista en 5 pasos (A - E):

| Paso | Nombre | Acciones obligatorias en el motor |
|---|---|---|
| **A** | **Declaración y Objetivos** | Declarar la carta o habilidad. Seleccionar **objetivos legales** (si requiere). Verificar y chequear condiciones legales (excepto aquellas que cambien de zona a la carta). Elegir modo/efecto si es un menú ("Elige un efecto"). La carta permanece en su zona de origen. |
| **B** | **Cálculo y Pago de Costes** | **B1:** Modificadores de coste de carta (aumentos / reducciones hasta mínimo 1 por defecto, o mínimo explícito como 0). Este resultado es el coste legal interactuable.<br>**B2:** Sumar costes adicionales y restar "Oros menos a pagar". Pagar costes físicos (mover Oros a Oro Pagado, botar, descartar, desterrar). Gastar primero Oros virtuales generados. |
| **C** | **Triggers de Activación / Juego** | Se disparan y resuelven habilidades disparadas generadas por el juego/pago:<br>1. **Primero:** Todas las habilidades disparadas del jugador **ACTIVO** (en el orden que elija).<br>2. **Segundo:** Todas las habilidades disparadas del jugador **OPONENTE** (en el orden que elija). |
| **D** | **Ventana de Respuestas** | Comenzando por el **OPONENTE** y de manera alternada intercalada, cada jugador puede jugar **solo una carta o habilidad "En respuesta", anulación o prevención**. Solo legal si la acción puede ser respondida según el estado de juego. |
| **E** | **Resolución** | Si fue **Anulada / Cancelada**: va al Cementerio (o Destierro si aplica) sin efecto. Los costes pagados en B **no se devuelven**.<br>Si **NO fue anulada/cancelada**: resuelve sobre el estado del juego. Aliado/Tótem entra en juego; Arma se anexa al portador; Talismán resuelve efecto y va al Cementerio de su dueño. |

- **Fuente:** DAR Sección 6 y 7.3.
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - Durante todo el proceso (A hasta E), la carta que se está jugando **permanece en su zona de origen** (Mano, Cementerio, etc.) y no puede ser manipulada por efectos generales, salvo que un efecto mencione explícitamente cartas "que se están jugando".
  - Si una carta dice "Juega un Aliado y Roba una carta", el robo ocurre estrictamente tras completarse el Paso E del Aliado, haya sido anulado o no.

---

### 2.4 SISTEMA DE RESOLUCIÓN Y SECUENCIAS ANIDADAS (NO ES PILA LIFO TIPO MAGIC)

- **Tema:** Resolución de habilidades simultáneas y secuencias de cartas
- **Regla:**
  1. **Habilidades Simultáneas (APNAP de Mitos y Leyendas):**
     - Si varias habilidades se disparan al mismo tiempo: el jugador activo declara y resuelve todas sus habilidades en el orden que decida.
     - Posteriormente, el jugador oponente declara y resuelve todas las suyas en el orden que decida.
     - *Diferencia crítica con MTG:* No se colocan en una pila inversa donde el inactivo resuelve primero; en MyL Imperio, el activo resuelve sus triggers primero.
  2. **Secuencias de Habilidades y Cartas Jugadas (Anexo 2 DAR):**
     - Si al resolver una habilidad o jugar una carta se dispara otra habilidad o se juega otra carta (ej. Bifrost juega Rugido Intimidador, que juega Seiryu): la jugada hija ejecuta su ciclo completo (A-E) y se resuelve **antes** de continuar con la resolución restante de la carta madre.
  3. **Superposición de Habilidades Continuas (Conflictos):**
     - **Regla del Negativo:** Siempre tiene prioridad el efecto prohibitivo o en negativo (ej. entre ganar una habilidad y perderla, prevalece perderla; entre poder atacar y una restricción de ataque, prevalece la restricción).
     - **Timestamp / Orden de Entrada:** Si no hay efecto en negativo, prevalece la habilidad continua que primero se encontraba en juego.
- **Fuente:** DAR Sección 6.C, 7.4, Anexo 2.
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - El motor debe implementar llamadas recursivas reentrantes o una estructura de marco de ejecución (`ExecutionContext`) donde una acción invocada dentro del Paso E pause a la madre, resuelva su propio pipeline A-E, y devuelva el control.

---

### 2.5 OBJETIVOS, CONDICIONES Y PÉRDIDA DE VALIDEZ

- **Tema:** Selección, comprobación y pérdida de objetivos
- **Regla:**
  1. **Momento de Selección:** Los objetivos se declaran en el **Paso A**. Un elemento elegido es objetivo formal si la carta permitía seleccionar entre opciones, incluso si solo había un objetivo válido disponible.
  2. **Pérdida de Objetivo antes de Resolver:** Si un objetivo deja de existir o cambia de zona antes del Paso E, el efecto dirigido a él **se resuelve sin efecto**.
  3. **Resolución en Medida de lo Posible:** Si una carta afecta a varios objetivos y uno se vuelve inválido, o si un efecto tiene múltiples partes independientes, **se resuelve todo lo que sea legalmente posible**. Para poder iniciarse, el efecto debe poder resolver **más de un 0%** en el Paso A.
  4. **Excepción — Conector "Luego":** 
     - Los efectos situados después de la palabra "Luego" **NO hacen objetivo en el Paso A**, sino que se evalúan al llegar a ese punto en la resolución.
     - Si la parte anterior al "Luego" no se cumple en su totalidad, la parte posterior no se ejecuta. No se puede responder a lo que está tras un "Luego".
  5. **Búsquedas en Zonas Privadas:** Buscar en Castillo o Mano es una acción que **no hace objetivo** y permite "fallar voluntariamente" la búsqueda (encontrar 0 cartas). Buscar en zonas públicas (Cementerio, juego) sí requiere objetivo y no se puede fallar si existen cartas legales.
- **Fuente:** DAR Sección 7.1, 8 (Glosario: "Objetivo", "Luego", "Buscar", "Resolver en la medida de lo posible").
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - Validar targets dos veces: al inicio (Paso A) y al aplicar (Paso E). Si el target de una sub-acción ya no está en la zona requerida, se anula solo esa sub-acción.

---

### 2.6 CAMBIOS DE ZONA, CONTROL Y PROPIEDAD

- **Tema:** Zonas dentro/fuera de juego, control y dueño
- **Regla:**
  - **Zonas dentro del juego:** Reserva de Oro, Oro Pagado, Línea de Defensa, Línea de Ataque, Línea de Apoyo. Tienen controlador.
  - **Zonas fuera del juego:** Castillo, Mano, Cementerio, Destierro. No tienen controlador activo; sus cartas pertenecen siempre a su dueño.
  - **Regla de Salida:** Cuando una carta sale del juego (destruida, desterrada, barajada o subida a la mano), **siempre va a la zona correspondiente de su DUEÑO ORIGINAL** (quien empezó la partida con ella en el mazo), sin importar quién la controlaba en juego.
  - **Armas al salir el Aliado:** Si un Aliado sale del juego, las Armas que portaba van a la misma zona de destino que el Aliado, pero a la zona de su respectivo dueño.
  - **Copia al cambiar de zona:** Al cambiar de zona, la carta se considera una nueva instancia/copia para efectos del juego (puede volver a usar habilidades de "una vez por turno" si reingresa).
- **Fuente:** DAR Sección 2, 3.2, 8 (Glosario: "Controlador", "Dueño", "Copia", "Subir", "Destruir", "Desterrar").
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - `CardInst` debe separar `controller` (jugador actual en juego) de `owner` (jugador dueño del mazo). Todo cambio de zona hacia fuera de juego debe redirigir a `owner`.

---

### 2.7 PREVENCIÓN, REEMPLAZO, CANCELACIÓN Y ANULACIÓN

- **Tema:** Modificadores e interceptores de eventos
- **Regla:**
  - **Anular:** Intercepta una carta que se está jugando en el Paso D. La envía al Cementerio sin resolver. La carta **se considera jugada**. Los Oros nunca se juegan, por lo que **jamás pueden ser Anulados**.
  - **Cancelar:** Intercepta una habilidad disparada o activada en el Paso D. La deja sin efecto. Los costes pagados no se recuperan. No afecta a la carta fuente, solo al efecto.
  - **Prevenir:** Impide que ocurra una acción de juego o daño. Se juega en respuesta (Paso D) o actúa de forma continua.
  - **Reemplazo ("en vez de"):** Sustituye un evento por otro.
    - **No acumulables:** Los reemplazos no son acumulables ni pueden derivar en cadenas de reemplazos (DAR Glosario: si A se reemplaza por B, una regla que reemplace B no se aplica a este suceso).
    - **Costes y condiciones no reemplazables:** Un coste o condición no puede ser alterado por un efecto de reemplazo. Si un reemplazo obligatorio impide pagar el coste exacto, la acción no puede realizarse.
- **Fuente:** DAR Sección 8 (Glosario: "Anular", "Cancelar", "Prevenir", "Reemplazo").
- **Formato:** Imperio.
- **Fecha:** Abril 2026.
- **Estado:** [Confirmado por regla oficial]
- **Implicación para el simulador:**
  - Implementar los reemplazos con un flag `ya_reemplazado` por evento para evitar bucles o acumulaciones no permitidas.

---

## 3. HALLAZGO CRÍTICO EN EL MOTOR DEL SIMULADOR EXISTENTE

> [!CAUTION]
> **BUG CRÍTICO DETECTADO EN `myl/engine/keywords.py`:**
> En el código actual del proyecto (`myl/engine/keywords.py`, líneas 10-12 y línea 77), el equipo de desarrollo documentó e implementó:
> ```python
> # ERROR DETECTADO EN EL MOTOR:
> KEYWORDS_TYPO: dict[str, int] = {
>     ...
>     "Indesterrable": KW_INDESTRUCTIBLE,  # variante de Indestructible, no es error
> }
> ```
> **DICTAMEN DE REGLAS OFICIAL:**
> Esto es una **asunción incorrecta y un bug de reglas mayor**.
> El DAR Oficial de Imperio (Abril 2026, Sección 8, pág. 21-22) define explícitamente ambas palabras clave como **conceptos totalmente distintos e independientes**:
> 1. **`Indestructible`:** *Esta carta no puede ser Destruida.* Impide que la carta vaya al Cementerio por daño de combate o efectos de destrucción. **Sí puede ser Desterrada**.
> 2. **`Indesterrable`:** *Esta carta no puede ser Desterrada.* Impide que la carta vaya a la Zona de Destierro. **Sí puede ser Destruida en combate o por efectos**.
>
> *Consecuencia en el simulador:* Cartas como *Jinete de la Muerte* (#269) o *Lucifer el Caído* (#300), que son `Indesterrable`, actualmente en el motor se comportan como inmunes al daño de combate y a la destrucción, mientras que no quedan protegidas contra el destierro. Debe crearse un flag separado `KW_INDESTERRABLE = 1 << 10`.

---

## 4. ANÁLISIS EXHAUSTIVO DE MECÁNICAS: ÁNGELES Y DEMONIOS: VIGILANTES

De las 302 cartas que componen la edición, se han catalogado todos los patrones especiales que el motor debe reproducir:

### 4.1 PALABRAS CLAVE Y FRECUENCIAS EN VIGILANTES
- **Furia (53 cartas):** Permite atacar el turno en que entra en juego sin haber pasado por Agrupación. Si cambia de controlador en Vigilia, puede atacar ese turno.
- **Exhumar (33 cartas):** Condición continua que permite jugar la carta desde el Cementerio pagando su coste en su fase legal.
  - No admite Costes Alternativos.
  - Admite reducciones de coste.
  - Los Talismanes jugados con Exhumar **se destierran siempre**, incluso si son Anulados.
  - Los Aliados jugados con Exhumar que son Anulados van al Cementerio (pudiendo volver a jugarse si hay recursos).
- **Indestructible (27 cartas):** Inmune a destrucción por combate y efectos.
- **Imbloqueable (20 cartas):** No puede ser bloqueado en C2. Si gana Imbloqueable *después* de haber sido bloqueado (en C3), el combate se mantiene bloqueado.
- **Indesterrable (16 cartas):** Inmune a efectos que envíen al Destierro.
- **Única (13 cartas):** Solo se puede incluir 1 copia entre mazo y side, y solo se puede controlar 1 copia en juego.
- **Oro Inicial (3 cartas):** Puede ser elegido en el setup para arrancar en juego en la Reserva.

### 4.2 CARTAS "AL COMIENZO DE CUALQUIER FASE" (6 CARTAS)
- Cartas: *Ascenso de Enoc* (#103), *Cuarto Sello* (#106), *Turiel* (#125), *Intervención Divina* (#138), *Mar de Azufre* (#174), *Supremacía Kaiju* (#260).
- **Mecánica:** Abren una ventana de juego especial al inicio de cualquiera de las 4 fases del turno (Paso A3 en Agrupación, B2 en Vigilia, C0 en Batalla, D1 en Fase Final). Pueden jugarse en el turno de cualquier jugador si son Talismanes.

### 4.3 TALISMANES "EN RESPUESTA" (7 CARTAS)
- Cartas: *Guerra Celestial* (#018/#036), *Fuego Purificador* (#023/#059), *Colapso Global* (#276/#291), *Transformación* (#280).
- **Mecánica en el simulador:** Solo pueden ser activados en el **Paso D** de jugar una carta o habilidad. Exigen que la condición a la que responden esté ocurriendo activamente. Si la acción objetivo no puede ser prevenida/cancelada, la respuesta es **ilegal** y no se puede emitir.

### 4.4 SISTEMA DE CONVERSIÓN DE CARTAS (26 CARTAS)
- Cartas destacadas: *Septimo Sello* (#042), *Caos* (#074), *Pacto Sangriento* (#097), *Azi Demoniaco* (#151), *Azi del Abismo* (#152), *Puerta del Firmamento* (#143), *Marchosias* (#147), *Shango* (#180).
- **Regla del motor:**
  - Convertir una carta altera su tipo y atributos base (un Tótem pasa a ser Aliado, un Aliado pasa a ser Oro, etc.).
  - El nuevo tipo **reemplaza a los tipos anteriores**.
  - Si un Oro se convierte en Aliado sin especificar Fuerza, tiene **Fuerza 0**.
  - No pierde su texto de habilidad a menos que el efecto diga explícitamente "sin habilidad".
  - *Fin de Travesía* (#136): Baraja todas las cartas convertidas al Castillo de su dueño.

### 4.5 PERDER HABILIDADES (13 CARTAS)
- Cartas: *Ángel Gabriel* (#002/#030), *Danel* (#070), *Azrael* (#134), *Sibila Saint Germain* (#181), *Malleus Maleficarum* (#191), *Mano de Destrucción* (#232), *Jinete de la Muerte* (#269), *Lucifer el Caído* (#300), *Tentaciones Divinas* (#302).
- **Efecto:** Anula toda la caja de texto (habilidades continuas, activadas, disparadas, costes y condiciones).
- **Conflicto:** Cartas como *Abu Simbel* (#224) y *Ascenso de Enoc* (#103) declaran que tus cartas "no pueden perder la habilidad". Por la Regla del Negativo/Restricción, la inmunidad prevalece sobre la pérdida.

### 4.6 MENÚ DE EFECTOS MÚLTIPLES (11 CARTAS)
- Cartas: *Gran Diluvio* (#021/#040), *Clamor de los Justos* (#098), *Legión Demoniaca* (#099), *Legión Celestial* (#100), *Intervención Divina* (#138), *Amanecer Oscuro* (#192), *Ardor Celestial* (#241), *Hijo Mortal* (#242), *Transformación* (#280), *Tentaciones Divinas* (#302).
- **Regla del motor:** Los modos se eligen irrevocablemente en el **Paso A**. Los objetivos asociados al modo elegido deben seleccionarse en ese mismo instante.

### 4.7 MODIFICACIÓN DE COSTES Y OROS MENOS (15 CARTAS)
- Cartas: *Enoc* (#033), *Caos* (#074), *Metatrón* (#076), *Armaros* (#080), *Tanin* (#121), *Valac* (#122), *Yehadiel* (#155), *Rito del Bandido* (#139), *Manipular Destino* (#196).
- **Regla del motor:**
  - Reducciones de coste estándar: hasta mínimo de 1.
  - Reducciones explícitas (*Miguel*, *Tanin*, *Yehadiel*): hasta mínimo de 0.
  - Costes adicionales (*Rito del Bandido*, *Manipular Destino*): aumentan el valor a pagar en Paso B2, no el coste impreso de la carta.

### 4.8 CAMBIO DE CONTROL (9 CARTAS)
- Cartas: *Ángel Gabriel* (#002/#030), *Belcebú* (#010/#055), *Leviathan* (#011/#049), *Pacto Sangriento* (#097), *Abu Simbel* (#224).
- **Regla del motor:** La carta pasa a la zona equivalente del nuevo controlador (Línea de Defensa o Reserva). Al salir del juego, va a la zona del **Dueño original**. *Abu Simbel* (#224) impide por completo que los jugadores ganen el control de cartas ajenas.

---

## 5. ESTADO DE ERRATAS OFICIALES (VIGILANTES)

- **Documento consultado:** *Fe de Erratas Oficial Imperio — Mayo 2026* (Nivel 1).
- **Fecha de lanzamiento de Vigilantes:** 3 de Julio de 2026.
- **Resultado de la investigación:** Ninguna de las 43 cartas listadas en la Fe de Erratas de Mayo 2026 pertenece a *Ángeles y Demonios: Vigilantes*, dado que la expansión fue publicada con posterioridad a dicho documento.
- **Estado en la base de datos de cartas:** El campo `errata` en todas las fichas de `myl_vigilantes_cards.json` se encuentra vacío. El texto impreso / canónico digital es la versión legal vigente sin alteraciones oficiales posteriores documentadas hasta la fecha.

---

## 6. REGISTRO DE AMBIGÜEDADES PENDIENTES

Las siguientes situaciones presentan sutilezas que requerirán definiciones de diseño en el motor si no existe ruling explícito adicional:

1. **Ambigüedad A1: Zona física de cartas convertidas entre tipos incompatibles**
   - *Caso:* Un Aliado se convierte en Oro (*Caos* #074, *Azi Demoniaco* #151) o un Tótem se convierte en Aliado (*Puerta del Firmamento* #143).
   - *Pregunta:* ¿En qué zona física reside la carta convertida?
   - *Deducción lógica:* Un Aliado convertido en Oro se mueve o se considera en la Reserva de Oro / Oro Pagado. Un Tótem convertido en Aliado opera en la Línea de Defensa para efectos de ataque/bloqueo. Si el efecto expira, regresa a su zona natural si sigue en juego.
   - *Estado:* [Interpretación probable]

2. **Ambigüedad A2: Aliados con "Debe atacar este turno" bajo bloqueo o restricciones**
   - *Caso:* *Marca de la Bestia* (#056) u *Moloch* (#077) imponen "debe atacar este turno si puede".
   - *Conflicto:* ¿Qué ocurre si el Aliado tiene una restricción opuesta (ej. "no puede atacar") o el jugador no tiene suficientes oros para pagar costes de ataque?
   - *Deducción lógica:* Prevalece la restricción en negativo ("no puede atacar") según DAR 7.4. Si no puede atacar legalmente, la obligación queda sin efecto sin sanción.
   - *Estado:* [Deducción directa de las reglas]

3. **Ambigüedad A3: Interacción de "No puede ser cancelada" vs pérdida de habilidad**
   - *Caso:* *Miguel* (#001) entra en juego ("Esta habilidad no puede ser cancelada"). ¿Puede un efecto continuo o disparado quitarle la habilidad antes de resolver?
   - *Deducción:* En DAR 6 y 7.3, las condiciones se fijan en el Paso A. "No puede ser cancelada" impide el uso de efectos de cancelación en el Paso D. Sin embargo, no previene que un reemplazo modifique el resultado si existiera.
   - *Estado:* [Confirmado por regla oficial]

4. **Ambigüedad A4: Destierro e Indesterrable con cartas Exhumar**
   - *Caso:* Un Talismán con Exhumar que es jugado desde el Cementerio mientras está en juego un efecto que dice que las cartas no pueden ser desterradas, o si el Talismán fuera Indesterrable.
   - *Regla DAR:* El Talismán con Exhumar se destierra como condición de resolución/reemplazo a ir al Cementerio. Si es Indesterrable, no puede ser desterrado, por lo que iría al Cementerio.
   - *Estado:* [Interpretación probable]

---

## 7. ESPECIFICACIÓN DETERMINISTA PARA EL MOTOR DIGITAL

Para que los agentes de software implementen el simulador sin inconsistencias:
1. **Separar `KW_INDESTRUCTIBLE` y `KW_INDESTERRABLE`** en `keywords.py`.
2. **Modelo de Prioridad de 2 Fases:**
   - Vigilia: Activo juega en bucle hasta pasar. Inactivo solo responde en Paso D.
   - Guerra de Talismanes: Defensor inicia. Bucle alternado hasta 2 pases consecutivos.
3. **Flujo de Ejecución Reentrante:** Cada carta o habilidad que se juegue debe empujar un `ActionContext(fase, actor, paso_A_a_E)` que preserve las referencias a la zona original hasta el Paso E.
4. **Validación Dual de Objetivos:** Comprobar existencia y validez en Paso A (declaración) y en Paso E (resolución individual en la medida de lo posible).
5. **Simultaneidad de Daño:** Evaluar todos los combates en una sola pasada matricial antes de aplicar cambios a las zonas de Cementerio y Castillo.
