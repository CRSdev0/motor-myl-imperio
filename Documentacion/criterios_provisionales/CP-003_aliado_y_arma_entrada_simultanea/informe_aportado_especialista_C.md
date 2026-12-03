# MyL — Dos Armas intentan entrar simultáneamente en un solo Portador

## Conclusión

Supuesto:

- un efecto intenta poner simultáneamente `W1` y `W2` desde el Cementerio en juego;
- ambas necesitarían entrar portadas por el mismo Aliado `P`;
- `P` no porta Armas y sólo puede portar **una**.

### Regla propuesta para este caso

**No es legal asignar conscientemente a P como Portador de W1 y W2 a la vez.**

Antes de mover las cartas debe existir una asignación de Portadores que pueda producir un estado de juego legal. Como P sólo tiene un cupo:

- el controlador del efecto decide cuál de las dos Armas intentará entrar portada por P;
- esa Arma entra;
- la otra no puede entrar por ese Portador y permanece/termina en el Cementerio;
- no se impide todo el lote si una parte del efecto todavía puede resolverse legalmente.

No corresponde poner primero ambas sobre P y luego decidir cuál enviar al Cementerio, porque el conflicto de capacidad **ya era conocido antes del movimiento**.

> **Nivel de certeza:** interpretación propuesta a partir del DAR. No encontré una aclaración oficial que presente exactamente el caso de dos Armas entrando simultáneamente sobre un Aliado con un solo cupo.

---

## Por qué

### 1. Un Arma traída desde fuera del juego necesita un Portador válido

El DAR vigente, en la definición de **Portar**, establece que los efectos que portan Armas desde fuera del juego no se consideran como jugar esas cartas, pero el Arma debe tener un **Portador válido** para intentar portarla.

También indica que si un Arma que está o fuera a entrar en juego queda sin Portador válido, esa Arma es enviada al Cementerio.

Por tanto, disponer de un Portador válido no es algo que pueda ignorarse hasta después de que el Arma entre.

En el estado planteado, `P` puede ser Portador de **una** de las Armas, pero no puede ser Portador legal de **las dos simultáneamente**.

---

## 2. El conflicto conocido antes del movimiento no es igual a perder el Portador después

### A. Conflicto conocido antes de mover

Antes de que `W1` y `W2` salgan del Cementerio ya sabemos que:

- P tiene capacidad 1;
- W1 necesita un Portador;
- W2 necesita un Portador;
- usar P para ambas produciría inmediatamente una situación incompatible con su capacidad.

La interpretación recomendada es comprobar esa legalidad **antes del movimiento** y no iniciar una asignación que ya se sabe imposible.

Por eso se asigna P únicamente a una de las Armas.

### B. Pérdida de Portador durante un intento ya iniciado

Esto es diferente.

Si un Arma tenía un Portador válido cuando comenzó su intento de entrar o portarse, pero durante ese proceso el estado cambia y el Portador deja de ser válido, se aplica directamente la regla expresa del DAR: el Arma es enviada al Cementerio.

Aquí sí existió primero un intento legal y luego apareció la invalidez.

---

## 3. Por qué no se mandan primero las dos al juego y después una al Cementerio

El DAR contiene una regla específica para otro escenario: si un Aliado podía portar más de un Arma y **después deja de tener esa capacidad**, la última Arma portada queda anexada y las anteriores van al Cementerio.

Existe además una aclaración oficial de **Levisterio** con esa misma lógica.

Ese precedente trata de:

1. un estado inicialmente legal;
2. seguido por una pérdida posterior de capacidad.

No es equivalente al escenario `W1 + W2`, porque P **nunca tuvo capacidad para dos Armas**. Además, si ambas entraran verdaderamente al mismo tiempo, no existiría de forma natural una «última Arma portada» con la cual aplicar ese desempate.

Por eso no es apropiado importar la solución de Levisterio al conflicto conocido desde el principio.

---

## 4. Por qué no falla todo el efecto

El DAR establece como principio general que un efecto puede resolverse parcialmente o **en la medida de lo posible**, siempre que se hayan cumplido las condiciones, costes y objetivos exigidos y que el efecto pueda producir algún cambio real en el estado de juego.

En este escenario existe una resolución legal mayor que 0 %:

- una de las dos Armas sí puede entrar correctamente sobre P.

Por ello, la interpretación recomendada es que **entra una**, en vez de impedir el lote completo.

La otra ya se encuentra en el Cementerio, por lo que no llega a entrar en juego.

> Si el texto específico del efecto estableciera una condición indivisible del tipo «si pones ambas...» o exigiera expresamente que las dos entren para producir el resultado, habría que revisar ese texto concreto.

---

## 5. Quién elige cuál entra

### Interpretación para implementación

**El controlador del efecto** debe elegir cuál de `W1` o `W2` utilizará el único cupo de P.

La elección debe realizarse **antes de efectuar el movimiento simultáneo**, al determinar la asignación legal de Portadores.

El DAR define al controlador de un efecto como el jugador que utilizó la habilidad o jugó el Talismán del que procede dicho efecto.

Sin embargo:

- el DAR sí define quién controla el efecto;
- el DAR sí exige Portador válido;
- **no encontré una regla publicada que diga literalmente «si dos Armas simultáneas compiten por un único cupo, el controlador escoge cuál entra»**.

Por ello, este desempate debe registrarse como **interpretación propuesta**, no como ruling oficial textual.

---

# Regla recomendada para el simulador

```text
Antes de ejecutar un movimiento simultáneo de Armas:

1. Determinar qué Armas intentarán entrar.
2. Determinar un Portador válido para cada Arma.
3. Comprobar la capacidad resultante de cada Portador.
4. No permitir dos asignaciones simultáneas que excedan una capacidad ya conocida.
5. Si varias Armas compiten por menos cupos de los disponibles,
   el controlador del efecto elige cuáles ocupan esos cupos.
6. Mover simultáneamente sólo las Armas con una asignación legal.
7. Las restantes no entran y permanecen/terminan en el Cementerio.
```

Separadamente:

```text
Si una asignación era legal cuando comenzó el intento
y posteriormente el Portador deja de ser válido,
aplicar la regla del DAR:
el Arma es enviada al Cementerio.
```

---

# Fuentes

## Documento Actualizado de Reglas — Imperio, revisión abril de 2026

Apartados utilizados:

- definición de **Portar**;
- obligación de tener un Portador válido para portar Armas desde fuera del juego;
- regla para un Arma que queda sin Portador válido;
- definición de **Controlador de un efecto**;
- reglas generales de resolución de efectos «en la medida de lo posible».

https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view

## Mitos y Leyendas — Últimas aclaraciones de interacciones para el formato Imperio

Aclaraciones relevantes:

- **Levisterio**: si un Aliado podía portar más de un Arma y luego pierde esa capacidad, se elimina el exceso.
- **Abu Simbel**: confirma que un Arma que queda sin Portador debe ir al Cementerio.

https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/

---

## Grado de respaldo

| Punto | Estado |
|---|---|
| Un Arma traída desde fuera necesita Portador válido | **DAR expreso** |
| Arma que queda sin Portador válido va al Cementerio | **DAR expreso** |
| Un Aliado normalmente sólo porta una Arma | **DAR expreso** |
| Pérdida posterior de capacidad: se elimina el exceso | **DAR + aclaración oficial Levisterio** |
| No asignar desde el inicio dos Armas a un solo cupo | **Interpretación propuesta** |
| Resolver el lote poniendo sólo una si es posible | **Interpretación basada en resolución parcial** |
| El controlador del efecto elige cuál ocupa el cupo | **Interpretación necesaria para desempate; no encontré ruling literal** |
