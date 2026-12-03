# Análisis de reglas MyL — Lamec, Paladín y habilidades simultáneas

## Objetivo

Este documento resume y justifica la interpretación utilizada para resolver dos escenarios de **Mitos y Leyendas — formato Imperio** relacionados con:

- habilidades disparadas simultáneamente;
- declaración y orden de resolución;
- pago de costes;
- cambios en el estado de juego entre una habilidad y otra;
- habilidades opcionales con «puedes»;
- y el momento en que se elige entre efectos alternativos.

La base principal es el **Documento Actualizado de Reglas (DAR), revisión abril de 2026**, complementado con aclaraciones oficiales publicadas por Mitos y Leyendas.

---

## 1. Reglas relevantes

### 1.1. Condición, coste y efecto

El DAR 7.1 divide una habilidad en tres posibles componentes:

- **Condición**: requisito para poder utilizar la habilidad.
- **Coste**: recurso que debe pagarse para utilizarla.
- **Efecto**: resultado que intenta producir la habilidad al resolverse.

La regla importante para estos casos es que:

- **condiciones y costes deben poder cumplirse completamente** para utilizar una habilidad;
- en cambio, los **efectos** pueden en algunos casos resolverse parcialmente o «en la medida de lo posible».

Esto significa que no se debe tratar un coste como si fuera una parte opcional del efecto.

---

### 1.2. Pasos para utilizar una habilidad

El DAR 7.3 establece, de forma resumida:

**Paso A**
- se declara la utilización de la habilidad;
- se verifican las condiciones;
- se seleccionan los objetivos, si corresponde;
- y si la habilidad ofrece efectos alternativos, **se elige cuál de ellos se utilizará**.

**Paso B**
- se pagan los costes asociados.

**Pasos C y D**
- se procesan habilidades disparadas y respuestas que correspondan.

**Paso E**
- si la habilidad no fue cancelada, intenta resolverse sobre el estado de juego actual.

El DAR además indica que una habilidad se considera «siendo utilizada» desde el Paso A hasta el Paso E.

---

### 1.3. Habilidades simultáneas

El punto central es el DAR 7.4.

Cuando varias habilidades se disparan al mismo tiempo, el jugador activo debe:

1. declarar cuáles de esas habilidades utilizará;
2. hacerlo **sólo si el estado de juego es correcto para su posterior utilización**;
3. establecer el orden en que las utilizará;
4. y luego utilizarlas en ese orden.

Por lo tanto, la declaración del bloque de habilidades simultáneas no es simplemente una lista libre de intenciones: existe un **filtro inicial de legalidad**.

---

## 2. Escenario 1 — Lamec elimina el recurso de Paladín

### Situación

Un efecto pone simultáneamente a **Lamec** y a **Paladín** en juego bajo el control de A.

A tiene:

- exactamente **1 carta en Mano**;
- un **Arma de coste 1 en el Cementerio**.

A quiere resolver:

1. Lamec;
2. Paladín.

---

### Decisión

**A puede declarar ambas habilidades inicialmente**, porque al momento de formar el bloque:

- Lamec es utilizable;
- Paladín también es utilizable, ya que A todavía posee una carta en Mano con la que puede pagar el coste de Descartar.

El orden declarado puede ser:

1. Lamec;
2. Paladín.

Después se utiliza y resuelve Lamec.

Si Lamec destierra la única carta de la Mano de A, el estado de juego cambia:

- Mano de A: 0 cartas.

Cuando llega el momento de utilizar Paladín, el coste ya no puede pagarse.

### Resultado práctico

**Paladín ya no puede completar su utilización porque no puede pagar su coste.**

La razón es que los costes deben cumplirse totalmente; no pueden resolverse «en la medida de lo posible».

---

### ¿Consume el uso por turno?

Aquí conviene ser especialmente preciso.

El DAR establece que la utilización formal de una habilidad ocurre mediante los pasos A–E y que por regla general las habilidades se utilizan una vez por turno.

Sin embargo, el DAR no contiene una frase específica que describa literalmente este caso:

> «una habilidad fue incluida en el bloque de simultáneas, pero cuando llega su turno ya no puede pagar el coste».

Por ello, la conclusión aplicada es:

**si Paladín no puede siquiera completar los pasos necesarios para ser utilizado por falta de coste, no debería contarse como una utilización completada.**

Esto debe considerarse una **interpretación de implementación**, no un ruling oficial específico publicado para Paladín.

---

### ¿Puede A cambiar de opinión si todavía tiene cartas?

No.

Si A tenía suficientes cartas para que después de Lamec todavía quedara al menos una en Mano, Paladín seguiría siendo legalmente utilizable.

Como Paladín fue declarado dentro del bloque de simultáneas, A ya había decidido utilizarlo.

Por lo tanto:

- no puede simplemente arrepentirse;
- debe continuar con la utilización de Paladín;
- y pagar su coste si todavía puede hacerlo.

---

## 3. Escenario 2 — una habilidad anterior proporciona el recurso

### Situación

Paladín entra en juego simultáneamente con otra carta cuya habilidad hipotética es:

> «Cuando entre en juego, Roba una carta».

A comienza con:

- **0 cartas en Mano**;
- un Arma de coste 1 en el Cementerio.

A quiere:

1. resolver primero «Roba una carta»;
2. después utilizar Paladín pagando con la carta que acaba de Robar.

---

### Decisión

La interpretación más sólida del DAR es que **no puede incluir a Paladín en la declaración inicial**.

¿Por qué?

Porque el DAR 7.4 exige que las habilidades simultáneas se declaren:

> «sólo si el estado de juego es el correcto para su posterior utilización».

En el momento en que se forma el bloque:

- A tiene 0 cartas en Mano;
- Paladín requiere Descartar una carta como coste;
- ese coste todavía no puede pagarse.

La carta que A espera Robar **todavía no existe en la Mano en el estado de juego actual**.

Por tanto, A puede declarar la habilidad de Robo, pero no Paladín.

---

### Resolución

La secuencia sería:

1. ambas habilidades se disparan;
2. se comprueba cuáles son utilizables con el estado actual;
3. la habilidad de Robo es declarable;
4. Paladín no lo es porque A no puede pagar su coste;
5. se resuelve el Robo;
6. A obtiene una carta;
7. pero ya pasó el momento de declarar las habilidades simultáneas originales;
8. Paladín no puede añadirse retroactivamente.

### Resultado práctico

**La carta Robada no puede usarse para habilitar retroactivamente a Paladín dentro de ese mismo bloque de habilidades simultáneas.**

---

## 4. Diferencia esencial entre ambos escenarios

La diferencia es el estado de juego **al momento de declarar las habilidades simultáneas**.

### Escenario 1

Paladín **sí era legal inicialmente**.

- había una carta en Mano;
- por eso podía ser incluido en el bloque;
- después una habilidad anterior elimina el recurso.

Resultado:

> Paladín fue declarable inicialmente, pero cuando llega su turno el coste ya no está disponible.

---

### Escenario 2

Paladín **no era legal inicialmente**.

- no había cartas en Mano;
- el jugador espera obtener una más tarde.

Resultado:

> Paladín no entra en el bloque porque el recurso necesario todavía no existe.

---

## 5. Interpretación del «puedes» de Lamec

Cuando una habilidad disparada usa una redacción como:

> «Cuando ocurra X, puedes hacer Y»

la lectura aplicada es:

**el «puedes» decide si se utiliza o no la habilidad.**

No significa:

1. declarar que la habilidad se utilizará;
2. avanzar por sus pasos;
3. y recién al resolver decidir no hacer nada.

El DAR 7.2 usa explícitamente como ejemplo de habilidad disparada una estructura del tipo:

> «Cuando juegues una carta o utilices una habilidad puedes Robar una carta».

Eso apoya la lectura de que «puedes» forma parte de la decisión de **utilizar o no** esa habilidad disparada.

Además, en aclaraciones oficiales recientes se utiliza expresamente la fórmula «declarar no utilizarla» para describir una habilidad de entrada opcional.

### Consecuencia

Si A rechaza el «puedes» de Lamec:

- la habilidad se disparó;
- pero A decide **no utilizarla**;
- por lo tanto no pasa por los pasos A–E.

---

## 6. Paladín — Descartar como coste

La conclusión utilizada es que, cuando el texto de Paladín presenta una estructura del tipo:

> «puedes Descartar una carta para ...»

el **Descartar** corresponde a un **coste**.

La base es:

- DAR 7.1: definición de coste como recurso necesario para utilizar una habilidad;
- DAR 7.3: los costes se pagan en el Paso B;
- aclaraciones oficiales donde MyL explica que construcciones con «para» separan el coste del efecto.

### Secuencia de Paladín

**Paso A**
- declarar Paladín;
- verificar condiciones;
- escoger cuál de sus alternativas se utilizará.

**Paso B**
- pagar el coste: Descartar una carta.

**Paso E**
- resolver el efecto elegido.

---

## 7. ¿Cuándo se elige entre generar Oro y buscar el Arma?

El DAR 7.3 responde directamente:

> en el Paso A se selecciona el efecto que se quiere utilizar cuando una habilidad permite elegir.

Por tanto:

**la elección entre generar Oro o buscar el Arma debe realizarse en el Paso A, antes de pagar el coste.**

No se debe pagar primero y decidir después.

---

## 8. Qué es texto expreso, qué es aclaración oficial y qué es interpretación

### Texto expreso del DAR

Está expresamente establecido que:

- condiciones y costes deben cumplirse completamente;
- los costes se pagan en el Paso B;
- la elección entre efectos alternativos ocurre en el Paso A;
- las habilidades simultáneas deben declararse antes de utilizarlas;
- y sólo pueden declararse si el estado de juego es correcto para su posterior utilización.

---

### Aclaraciones oficiales verificables

Las aclaraciones oficiales consultadas refuerzan que:

- no puede declararse una jugada esperando que un recurso o estado necesario aparezca posteriormente;
- un coste no es una parte opcional del efecto;
- y las habilidades opcionales pueden ser «no utilizadas» cuando el jugador rechaza el «puedes».

---

### Interpretaciones propuestas

No se encontró una aclaración oficial que reproduzca exactamente alguno de estos dos escenarios con Lamec y Paladín.

Por eso son **interpretaciones propuestas**, aunque apoyadas en el DAR:

1. En el Escenario 1, si Paladín fue legal al declarar pero pierde su recurso antes de llegar a su utilización, no puede continuar por falta de coste.
2. En el Escenario 2, Paladín no puede ser declarado si el coste sólo será posible gracias a una habilidad anterior del mismo bloque.
3. Si Paladín nunca consigue iniciar correctamente su utilización por falta de coste, no debería consumirse su uso por turno.

La segunda interpretación es especialmente fuerte porque encaja directamente con la frase de 7.4:

> «sólo si el estado de juego es el correcto para su posterior utilización».

---

## 9. Regla recomendada para implementar en el simulador

Una implementación coherente sería:

```text
1. Detectar todas las habilidades que se dispararon simultáneamente.

2. Con el estado de juego actual, filtrar cuáles son legalmente utilizables.

3. El controlador elige cuáles utilizará y establece su orden.

4. Procesar cada habilidad individualmente mediante los pasos A–E.

5. Antes y durante la utilización de cada habilidad, respetar las condiciones,
   costes, objetivos y restricciones que correspondan al estado de juego actual.

6. Una habilidad que no era legal en el filtro inicial no puede añadirse
   retroactivamente aunque una habilidad anterior genere el recurso necesario.
```

Esta lógica produce correctamente:

```text
Escenario 1
Mano = 1
→ Paladín es declarable
→ Lamec elimina la carta
→ Paladín ya no puede pagar

Escenario 2
Mano = 0
→ Paladín no es declarable
→ otra habilidad Roba una carta
→ la carta llega demasiado tarde para añadir Paladín al bloque original
```

---

# Fuentes consultadas

## 1. Documento Actualizado de Reglas — revisión abril de 2026

Fuente principal para:

- 7.1 Composición de una habilidad;
- 7.2 Tipos de habilidades;
- 7.3 Pasos para utilizar una habilidad;
- 7.4 Habilidades simultáneas;
- reglas sobre costes, condiciones y efectos;
- resolución «en la medida de lo posible».

**Enlace:**

https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view

---

## 2. Mitos y Leyendas — «Últimas aclaraciones de interacciones para el formato Imperio»

Consultada para ejemplos oficiales sobre:

- legalidad de una jugada antes del Paso A;
- imposibilidad de declarar ciertas habilidades cuando el estado actual no permite una utilización válida;
- identificación de costes;
- y diferencias entre coste y efecto.

**Enlace:**

https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/

---

## 3. Mitos y Leyendas — «El Temple del Acero: primer vistazo a los nuevos Caballeros de Drácula»

Consultada como ejemplo oficial de una habilidad de entrada opcional descrita por MyL mediante la idea de **«declarar no utilizarla»**.

**Enlace:**

https://blog.myl.cl/el-temple-del-acero-primer-vistazo-a-los-nuevos-caballeros-de-dracula/

---

## 4. Mitos y Leyendas — «Cómo jugar Imperio»

Consultada para confirmar la referencia actual al reglamento de Imperio.

**Enlace:**

https://blog.myl.cl/como-jugar-imperio/

---

## Nota final

Este documento distingue deliberadamente entre:

- **regla escrita**;
- **aclaración oficial**;
- e **interpretación necesaria para cubrir un caso no resuelto literalmente por una fuente publicada**.

Para un simulador, conviene conservar esa distinción dentro de la documentación del motor de reglas, de modo que una futura aclaración oficial pueda reemplazar únicamente la interpretación afectada sin alterar el resto del sistema.
