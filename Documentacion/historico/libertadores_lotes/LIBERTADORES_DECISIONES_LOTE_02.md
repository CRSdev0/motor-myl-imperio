# Decisiones del Lote 2 y reimpresiones (Libertadores)

Fecha: 2026-11-26.

## Alcance

El plan original agrupaba en su Lote 2 cartas de complejidad alta
(2066 Huenchur, 2076 Duelo Mágico, 2116 Magia de Serpientes y 2042 Desafiar la
Autoridad). Para no mezclar en el mismo cierre cartas data-only con cartas que
exigen motores nuevos, el lote se re-curó y se separó así:

- **Lote 2 (implementado):** 2159 Lanza de Madera, 2104 San Bruno, 2183 Duelo
  a Siete Pasos - SP, 2147 Ignacio de la Carrera, 2163 Reni, 2154 Chivateo del
  Mandinga, 2118 Bajo el Traiguén y 2205 Cruz de Borgoña.
- **Reimpresiones (implementadas):** 2010 y 2176 El Caleuche, 2198 Miguel
  Grau, 2013 Ciudad de los Césares, 2035 Tesoro de los Césares y 2245 Carcosa.
- Las cuatro cartas complejas del plan original quedan para un lote posterior.

## Decisiones por carta

### 2183 Duelo a Siete Pasos - SP

Es una respuesta que Anula un Talismán de coste 2 o menos. El objetivo se
declara en el Paso A con la ranura `jugada_en_curso`; el programa solo ejecuta
`anular` con `destino: destierro` (la carta anulada se Destierra) y `robar 1`.
El propio Talismán usa `destino_final: destierro`.

Incertidumbre: ninguna relevante. La validación del motor rechaza referenciar
la ranura `jugada_en_curso` desde verbos distintos de `anular`; por eso el
destierro del objetivo se expresa como destino del `anular`, no como un
`desterrar` posterior.

### 2147 Ignacio de la Carrera

«Si buscaste un Carrera» se interpreta como la familia de nombres que contienen
«Carrera» (José Miguel, Juan José, Luis, Javiera, Ignacio, Ignacio Carrera
Pinto). No es una Raza impresa. Se añadió el filtro `nombre_carrera`.

El Oro generado se declara con `generar_oro` y restricción
`{accion: jugar_carta, tipo: Aliados, coste_impreso_min: 2}`, duración
`fin_turno`. La duración `turno` no es válida en el motor; «por el turno» se
mapea a `fin_turno`.

### 2163 Reni

La continua cuenta **costes impresos distintos** entre los Aliados que controla
el jugador. Se añadió el contador `costes_distintos_aliados` a
`CONTADORES2`. El Tótem Reni no se cuenta a sí mismo porque no es Aliado.

El ETB usa `subir` con `a: propio`; el valor por defecto de `subir` es `rival`
y sin `a` no encontraba las cartas propias del Cementerio.

### 2154 Chivateo del Mandinga

«Destruye todos los Aliados de Fuerza 3 o más» se resuelve con `destruir` y
`todas: true`, `a: todos`, filtro `aliado_fuerza_3_o_mas` (Fuerza efectiva).
Después, cada controlador roba por sus Aliados destruidos: el registro de
movimientos guarda el dueño y `resultado_paso` acepta ahora `dueno`
(`propio`/`rival`).

Incertidumbre: ninguna. La destrucción es un único barrido; los robos se
calculan del registro, no de dos barridos separados.

### 2118 Bajo el Traiguén

El objetivo es una carta oponente **en juego** de coste 2 o menos; se baraja al
Castillo de su dueño. El propio Talismán se baraja a su Castillo con
`destino_final: barajar_castillo`. La cláusula «Si Botas esta carta por daño,
dejas de Botar cartas y Destierra este Talismán» la cubre el Escudo de daño del
motor, que detecta el texto impreso «dejas de botar».

### 2205 Cruz de Borgoña

El ETB está completo: busca un Aliado de Fuerza efectiva 2 o menos en el
Castillo propio y lo pone en la Mano. Para que el filtro de Fuerza efectiva
funcione en una búsqueda, el contexto de `buscar` ahora incluye la partida.

**Parcial:** falta la restricción «Para Barajar cartas que controles tu
oponente debe Barajar una carta de su mano». El motor tiene prohibiciones e
inmunidades por verbo (`ser_barajado`) pero no un peaje de Barajar que exija
elegir y barajar una carta de la mano del actor. Se registra como hueco de
motor, no como duda de carta.

### Reimpresiones

Los programas de 2010/2176, 2198, 2013, 2035 y 2245 se reutilizan de sus
entradas ya implementadas en Ángeles y Demonios o Drácula. Se conservaron los
textos y la identidad de la edición Libertadores; solo se copiaron los campos
de comportamiento. La cláusula de Botar de Miguel Grau la resuelve el Escudo de
daño del motor, por lo que la carta pasa a completa con prueba propia.

## Cambios de motor de este lote

1. `buscar` construye su `Contexto` con `game` cuando no recibe uno; antes los
   filtros de Fuerza efectiva fallaban cerrados en las búsquedas.
2. `_movimientos_de_registro` acepta `dueno` y `_resultado_paso` lo propaga.
3. Filtro `nombre_carrera`.
4. Contador `costes_distintos_aliados`.

Estos cambios tocan `myl/engine/*`: la L4 es obligatoria antes de commitear.
