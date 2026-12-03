# Decisiones de los Lotes 4 y 5 (Libertadores)

Fecha: 2026-11-26.

## Lote 4

### 2039 Hijo de la Tierra
- ETB: «Baraja todas las cartas oponentes de coste 3 o menos» se resuelve con
  `barajar` y `todas: true`, `controlador: "oponente"`, filtro
  `coste_3_o_menos`. Las cartas de coste 0 (Oros) no entran: el filtro exige
  coste impreso.
- Activada: coste de acción `desterrar 1` de la Mano; efecto `robar 1`.
- Continua: aura de Aliados propios con `raza: sacerdote` y `fuerza: 2`.

### 2058 Sirena Chilota
- `momentos_jugar: ["guerra"]` para la ventana extraordinaria de la Guerra de
  Talismanes (la Vigilia ordinaria no depende de esta clave).
- ETB: dos búsquedas independientes, un Aliado y un Oro, del Castillo propio.
- Continua: los Aliados oponentes pierden 1 de Fuerza.

### 2132 Mateo de Toro y Zambrano
- ETB: roba una carta.
- Activada en Vigilia propia, 1/turno: juega un Arma del Cementerio o del
  Destierro **pagando su coste**. El objetivo se declara en el Paso A con
  `jugable: {sin_coste: false}` y el programa usa `jugar` con la referencia.

### 2149 Luisa Recabarren
- ETB: una carta en juego (de cualquiera) pierde su habilidad hasta el próximo
  turno del controlador (`duracion: "proximo_turno"`).
- Activada en Vigilia propia, 1/turno, con dos opciones: desterrar una carta
  en juego de coste 1 o menos, o robar una carta. La opción de desterrar solo
  se ofrece si hay un objetivo legal.

### 2090 Manuel Bulnes
- ETB: roba una carta y baraja una carta de la Mano (elección del dueño).
- Continua: `fuerza_por` con el nuevo contador `armas_en_juego` (Armas en
  juego que controla el jugador).
- «Tus Aliados que porten Arma no pueden perder su habilidad» se declara como
  **restricción** `prohibe: "perder_habilidad"`, no como aura: el motor solo
  consulta `no_pierde_habilidad` en la propia carta o en su portador, y una
  aura de alcance `aliados_propios` no protege a terceros. La restricción con
  `filtro: {portando_arma: true}` sí lo hace.

### 2050 Capitán O'Brien
- ETB opcional: convierte un Oro o una carta de coste 2 o menos en una carta
  del mismo tipo sin habilidad (`convertir` con `a: mismo_tipo` y
  `sin_habilidad: true`).
- Fase Final: `repartir` con `n` dinámico igual a la Fuerza de la fuente
  (`fuerza_carta` con `carta: "fuente"`), sobre los Cementerios, con verbos
  Barajar y/o Desterrar.

## Lote 5

### 2037 Rey del Camino
- ETB y ataque: `destruir` con `todas: true`, `a: "rival"` y filtro
  `coste_1_o_menos`. El registro de movimientos cuenta las destruidas y
  `hasta` usa `resultado_paso * 2` como máximo de cartas a barajar de los
  Cementerios. La distribución por carta destruida se modela como un único
  presupuesto total equivalente (2 por carta), sin dos barridos.
- Activada 1/turno: roba una carta.

### 2048 Ramón Freire
- ETB: roba dos cartas.
- Activada 1/turno desde la Mano o en juego: se destierra a sí mismo como
  coste, con condición «controlas al menos un Aliado de coste 2 o más»
  (`controlas_al_menos` con `filtro: {coste_min: 2}`), y genera un Oro para
  Armas. `zona: ["en_juego", "mano"]` es la lista que admite el motor para
  activar desde ambas zonas.

### 2073 Oriflama
- Objetivo: hasta dos Aliados que porten Arma (`filtro: portando_arma`,
  `n: 2`, `minimo: 0`).
- Efectos sobre todos los capturados: Furia por el turno, +1 de Fuerza por
  cada Arma que controles (`conteo` de Armas propias) y estado temporal
  `no_sale` hasta el próximo turno.

### 2086 Princesa Tamaya
- ETB: busca un Aliado en el Castillo **o** Cementerio propio; el motor abre
  primero una elección de origen y después la de carta.
- La rama «si buscaste un Dinosaurio» queda conectada con el filtro
  `dinosaurio` y las opciones jugar con reducción de 1 (mínimo 0) o robar una.
  La edición no contiene Dinosaurios, así que la rama falla cerrada; se
  documenta como cláusula implementada pero inerte por el catálogo.
