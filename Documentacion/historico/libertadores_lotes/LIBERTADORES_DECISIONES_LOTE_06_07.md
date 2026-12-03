# Decisiones de los Lotes 6 y 7 (Libertadores)

Fecha: 2026-11-26.

## Lote 6

### 2056 Kuyen
- Activada 1/turno con `hasta` 3 sobre el Cementerio propio y `robar 2`.
- Continua de quita de keywords a Aliados oponentes (`imbloqueable` e
  `indestructible`).
- «Cancelar la habilidad de tus cartas que no sea Oro cuesta un Oro
  adicional» se declara con `recargo_accion` (`verbos: ["cancelar"]`,
  `tipos: [Aliado, Arma, Tótem, Talismán]`). La lista enumera los tipos no-Oro:
  el motor no admite una negación de tipo en ese campo.

### 2070 El Mandinga
- Activada 1/turno: una búsqueda en el Castillo propio y otra en el rival,
  ambas con destino Cementerio y filtro `no_talisman`.
- La continua de -1 a los Aliados oponentes se condiciona con
  `controlas_otro` y el filtro `con_exhumar`.

### 2074 Paso del Camahueto
- Talismán con dos modos. Modo A: convierte un Aliado oponente de coste 2 o
  menos en Aliado sin habilidad (mismo tipo) y gana su control. Modo B: la
  carta pierde su habilidad (por el turno) y es Desterrada.
- `perder_habilidad` no admite `duracion: permanente`; se usa `turno`, que es
  suficiente porque la carta sale del juego acto seguido.

### 2079 Cueva de Salamanca
- Reducción de coste con `alguna` de dos condiciones: Aliado o Tótem de coste
  1 o más.
- Activada: `poner_en_castillo` con `hasta: true` desde la Mano, registro de
  movimientos y `robar` por la misma cantidad. La cantidad es libre (0..mano).

### 2083 Levisterio
- ETB: roba 1, muestra la Mano y, si hay menos de dos Talismanes, genera un
  Oro para Armas y roba otra.
- Continua: `capacidad_armas: 2` sobre los Aliados propios.

### 2089 Tuyango
- ETB: `poner_en_juego` desde el Cementerio con `conversion` a Aliado sin
  habilidad.
- Activada desde el Cementerio con autocoste Destierro: `mostrar` hasta un
  Aliado de Fuerza efectiva 5 o más y ponerlo en el Cementerio.
- El verbo `poner_en_juego` rechaza parámetros extra (como la `clave` del
  disparador); por eso el ETB se envuelve en `op: secuencia`.

## Lote 7

### 2097 Wayra Tata
- ETB busca un Tótem; salida roba 1.
- «Los Oros oponentes pierden su habilidad» se declara como continua con
  `ambito: "oros_oponentes"` y efecto `silencia`.
- La prueba de salida usa Destierro, no Destruir: Wayra Tata es Indestructible.

### 2098 Ángel del Desierto
- `reduccion_por_destruir` con `minimo: 0`, `por_carta: 2` y filtro
  `cualquier_carta`.
- ETB busca un Ángel por **nombre impreso**. Se añadió
  `nombre_angel_impreso`, porque `nombre_angel` usa la lista de arquetipos y no
  incluía a esta carta. El único Ángel de la edición es la propia carta; la
  prueba usa una segunda copia en el Castillo.
- 1/turno baraja una carta en juego que no sea Oro.

### 2102 Rosa Pincheira
- ETB busca un Pincheira por nombre impreso (`nombre_pincheira`).
- Activada en Vigilia con coste Desterrar 1 del Cementerio: el oponente Bota 4.

### 2103 Bandido Liberona
- ETB mira 4 del tope, pone 1 en la Mano y ordena el resto; si controla dos o
  más Bandido, pone 2. Se usa `controlas_al_menos` con el filtro
  `nombre_bandido_impreso` (el arquetipo `nombre_bandido` no incluía a esta
  carta).

### 2120 Mosquete Charleville
- Portador +2.
- ETB: `poner_en_castillo` libre desde la Mano y `robar` la misma cantidad más
  una. Las cartas puestas en el tope son las primeras que se roban, así que la
  prueba comprueba que vuelven a la Mano junto con la adicional.

### 2122 Virreinato del Perú
- ETB: roba 2 y el oponente Bota 4.
- Activada: se Destruye a sí mismo para robar 2 y Descartar 1.
- Continua: Aliados propios +2 de Fuerza.

## Cambios de motor de este bloque

- `_nombre_contiene` pasa a ignorar tildes (usado por `nombre_dracula`,
  `nombre_pincheira`, `nombre_angel_impreso` y `nombre_bandido_impreso`).
- Nuevos filtros `nombre_pincheira`, `nombre_angel_impreso`,
  `nombre_bandido_impreso` y `aliado_fuerza_5_o_mas`.

Todos tocan `myl/engine/*`: la L4 sigue pendiente antes de commitear.
