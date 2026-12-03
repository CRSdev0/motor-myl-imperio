# MyL — «Busca dos Oros en tu Castillo y ponlos en tu Oro Pagado»

## Conclusión

Para:

> **«Busca dos Oros en tu Castillo y ponlos en tu Oro Pagado».**

el criterio recomendado es que **A y B se determinan dentro de una misma búsqueda y luego se ponen juntos en Oro Pagado como un lote**.

Por tanto:

- si A tiene una habilidad de entrada, **B ya está en Oro Pagado** cuando esa habilidad vaya a resolverse;
- si A tiene una continua que impide poner más cartas en juego por efectos, **B entra junto con A**, porque no existe un estado intermedio obligatorio en el que A ya haya entrado y B aún no.

Esto es una **interpretación derivada**. No encontré una frase del DAR que diga literalmente que toda instrucción plural de «poner cartas en juego» sea atómica.

---

## Texto expreso del DAR

### Buscar

El DAR de abril de 2026 indica que:

- se busca normalmente en Castillo, Cementerio o Mazo Soporte;
- una carta buscada va a la Mano salvo que el efecto indique otro destino;
- buscar en una zona privada no hace objetivo y puede fallarse voluntariamente;
- después de buscar en un Castillo, éste se baraja.

Importante: **Buscar no está definido como una acción «una a una».**

En cambio, el DAR sí dice expresamente que:

- las cartas se **Roban una a una**;
- se **Botan una a una**;
- se **Miran una a una**;
- se **Muestran una a una**.

Por ello, no hay una regla que convierta automáticamente:

> «Busca dos Oros»

en:

> «Busca uno, muévelo, procesa sus consecuencias y después busca el otro».

---

## Estructura de la frase

La redacción tiene dos acciones en orden:

1. **Busca dos Oros**.
2. **Ponlos en tu Oro Pagado**.

El plural «los» se refiere al conjunto encontrado.

Contrato recomendado:

```text
buscar {A, B}
poner {A, B} -> Oro Pagado
```

No:

```text
buscar A
poner A
procesar A
buscar B
poner B
```

---

## Escenario 1 — ETB de A

Si A y B entran por la misma instrucción plural:

```text
Castillo: A, B
       ↓ mismo movimiento
Oro Pagado: A, B
```

cuando el ETB de A genere una elección o respuesta, **B ya debe estar en Oro Pagado**.

---

## Escenario 2 — continua de A que impide poner más cartas por efectos

Si A y B forman el mismo lote, **B entra junto con A**.

La continua de A comienza a aplicar cuando A ya está en juego, pero no existe un paso intermedio obligatorio:

```text
A entra
-> aplicar continua
-> intentar B
```

Por eso la continua no bloquea retroactivamente a B.

---

## Aclaraciones oficiales útiles

### Zmaj Moonshadow

MyL aclara que una habilidad con varias acciones puede seguir siendo **un solo efecto completo**. Eso desaconseja fragmentar una misma instrucción en mini-resoluciones independientes sin una regla que lo ordene.

### Parche Pirata

MyL aclara que:

> los efectos de una misma habilidad se resuelven en el orden que están escritos.

Para «Roba dos cartas y Descarta una», primero se completa el Robo y luego el Descarte.

Aplicado aquí, respalda leer:

1. buscar los dos Oros;
2. después poner **los dos**.

No respalda separar internamente el plural «ponlos» en dos movimientos.

### Napoleón / Yelmo de Mambrino

Existe una aclaración específica donde, si un efecto hace **jugar** dos Armas al mismo tiempo, el jugador activo declara el orden en que se juegan.

Ese ruling se refiere a **jugar cartas**, que tiene su propio procedimiento. No encontré una regla equivalente para **poner directamente varias cartas en juego por un efecto**.

Por eso no lo considero una razón para romper el lote de «ponlos».

---

## ¿Buscar cambia el criterio respecto de «Pon dos Oros de tu Mano en tu Oro Pagado»?

**No encontré ninguna regla que los distinga en la fase de puesta en juego.**

La diferencia está sólo en cómo se obtienen las cartas:

- desde Mano: ya están identificadas;
- desde Castillo: primero se buscan.

Una vez determinados A y B, «ponlos» sigue siendo una instrucción plural.

---

## Si el texto fuera expresamente secuencial

Texto:

> **«Busca un Oro y ponlo en tu Oro Pagado. Luego, busca otro Oro y ponlo en tu Oro Pagado».**

Aquí sí cambia el resultado.

El DAR define **Luego** como una separación secuencial: debe resolverse la primera parte antes de ejecutar la segunda.

La secuencia sería:

```text
buscar A
poner A
Luego:
buscar B
intentar poner B
```

Al comenzar la segunda parte, **A ya está en juego**.

Por tanto, si A tiene una continua que desde ese momento impide poner más cartas en juego por efectos, **B queda bloqueado**.

Que exista «Luego» no significa por sí solo que se abra una nueva prioridad entre ambas cláusulas; lo relevante aquí es que los dos movimientos ya no pertenecen al mismo lote.

---

## Contrato recomendado para el simulador

```text
"Busca N cartas [criterio] y ponlas en Z"

1. Determinar el conjunto S mediante una sola búsqueda.
2. Completar la búsqueda.
3. Ejecutar PUT_BATCH(S, Z).
4. Actualizar continuas.
5. Procesar las habilidades disparadas por la entrada.
```

Usar movimientos separados sólo cuando:

- el texto diga «Luego»;
- diga «una a una»;
- una regla específica del tipo de acción lo imponga;
- o exista una aclaración oficial que ordene individualizar las entradas.

---

# Fuentes

## Documento Actualizado de Reglas — revisión abril de 2026

Apartados relevantes:

- **Buscar**
- **Luego**
- **Robar**
- **Botar**
- **Mirar**
- **Mostrar**

https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view

## Últimas aclaraciones de interacciones para el formato Imperio

Casos relevantes:

- **Zmaj Moonshadow**
- **Parche Pirata**
- **Napoleón / Yelmo de Mambrino**

https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/

---

## Nivel de respaldo

| Punto | Respaldo |
|---|---|
| Buscar no está definido «una a una» | **DAR expreso** |
| Robar/Mirar/Mostrar/Botar sí | **DAR expreso** |
| «Luego» crea secuencia | **DAR expreso** |
| Las acciones se resuelven en orden escrito | **Aclaración oficial** |
| «Busca dos… y ponlos» mueve ambos como lote | **Interpretación derivada** |
| B ya está en juego al procesar el ETB de A | **Interpretación derivada** |
| La continua de A no bloquea B dentro del mismo lote | **Interpretación derivada** |
| Con «Luego», la continua de A sí puede bloquear la segunda puesta | **Derivación fuerte** |
