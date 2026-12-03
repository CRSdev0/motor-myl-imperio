import os

with open('tabla_140.txt', 'r', encoding='utf-8') as f:
    tabla_filas = f.read().strip()

contenido = f"""# Resolución de Reglas y Especificación de Habilidades (Fase 6b)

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
- **Cita textual DAR Sección 8 (Glosario, "Copia"):**
  > "Sin embargo, al cambiar de zona se considera una copia distinta por lo que podría volver a utilizar una habilidad que ya utilizó ese mismo turno."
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
{tabla_filas}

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
"""

# Guardar en docs/dar/resolucion_reglas_6b.md y en Especialista/RESOLUCION_REGLAS_6B.md
rutas = [
    r"C:\Users\Zek\Desktop\Pruebas_Anonimo\docs\dar\resolucion_reglas_6b.md",
    r"C:\Users\Zek\Desktop\Pruebas_Anonimo\Especialista\RESOLUCION_REGLAS_6B.md",
]

for r in rutas:
    with open(r, "w", encoding="utf-8") as out:
        out.write(contenido)
    print("Guardado en:", r)
