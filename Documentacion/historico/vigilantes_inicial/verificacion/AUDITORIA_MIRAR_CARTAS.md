# Auditoría de Mirar con cartas reales — 29-09-2026

Pruebas: `tests/auditoria_mirar_cartas.py`.
Ejecutar desde la raíz: `python tests/auditoria_mirar_cartas.py`.

Resultado verificado el 29-09-2026: **10 pruebas; 10 correctas y 0 fallidas**.
La auditoría se ejecuta aparte de `tests/run_all.py` para detallar la
integración de cartas reales. Las cláusulas implementadas no declaran completas
las cartas que aún tienen otras habilidades pendientes.

## #025 Trono del Cielo: ETB conectado y verificado

El programa se dispara al poner #025 desde la Mano en Reserva mediante
`Action.oro()`. Mira privadamente las primeras tres cartas disponibles; deja
elegir una distinta para la Mano y otra para el fondo del mismo Castillo; las
restantes miradas quedan arriba. Con más de tres cartas, el sufijo no mirado
conserva su orden y queda delante de la carta enviada al fondo. No hay mezcla,
consumo de RNG, pérdida, duplicación ni cambio de dueño. La prueba comprueba la
resolución completa, no solo que se inicie el verbo.

Los movimientos y elecciones quedan privados para el controlador del ETB. Las
cartas miradas permanecen en el Castillo mientras se eligen todos los destinos;
una elección pendiente bloquea otras acciones. La transferencia a Mano usa el
mecanismo normal de movimiento. Las cartas reordenadas dentro del Castillo no
reinician el estado de copia.

## Resolución oficial para Castillo corto

Texto exacto de #025:

> “Cuando entra en juego, mira tres cartas del tope de tu Castillo, pon una de ahí en tu mano, otra en el fondo de tu Castillo y ordena el resto.”

El Glosario del DAR, sección **Mirar** (`docs/dar/secciones/08_glosario.md`,
líneas 349–360), indica que las cartas se miran una a una, que Mirar se resuelve
en la medida de lo posible, que la información es privada y que las cartas
vuelven al tope salvo que el efecto indique otro destino. La regla de cambios
entre zonas fuera del juego también permite resolver esos movimientos en la
medida de lo posible (`docs/dar/secciones/00_cambios_recientes.md`, líneas
6–10; `docs/dar/secciones/07_habilidades.md`, líneas 8–14).

Para este proyecto, la resolución oficial confirmada es secuencial y en el
orden exacto del texto cuando no hay una disyunción «o» que ofrezca modos
alternativos. Con **una sola carta en el Castillo**, se mira esa carta y la
primera instrucción obligatoria («pon una de ahí en tu mano») la mueve a la
Mano. «Otra» exige una carta distinta, que ya no existe; «el resto» es vacío.
Al salir del Castillo la última carta, el jugador pierde inmediatamente por
Castillo vacío. No puede redirigirla al fondo para evitar la derrota. Con cero,
no se mueve ninguna carta; con dos, se elige una para la Mano y la otra va al
fondo; con tres o más, se miran tres, se eligen dos distintas para esos
destinos y se ordena el resto arriba. El motor registra esta derrota en el
reparto genérico de Mirar cuando el movimiento a Mano vacía ese Castillo.

## Evento privado

La clasificación está corregida: `tipo` conserva `mirar_carta` y el tipo
impreso de la definición se exporta como `tipo_carta`. La prueba verifica tanto
la vista del jugador autorizado como `to_json_para()`. UID, nombre, atributos,
destinos y elecciones no aparecen en la vista pública ni en la del oponente; se
mantienen el filtrado, los ticks locales y las copias defensivas.

## Fragmentos genéricos que pasan

- #025: ETB real completo de Mirar, asignación a Mano/fondo/tope, Castillos
  cortos, derrota inmediata con una carta, sufijo, privacidad y ausencia de
  barajado.
- #046 Libro de Revelaciones: ETB real; mira hasta tres, asigna una carta a la
  Mano y baraja el Castillo superviviente con el RNG. El Castillo vacío tras
  mover la última carta causa derrota inmediata y no se baraja. La identidad de
  las cartas barajadas no aparece en eventos públicos.
- #285 Infernum vox: ETB real de Robar 1 y activada real una vez por turno; elige
  Castillo propio o rival, mira hasta seis y reparte cualquier subconjunto entre
  Fondo y Tope con orden independiente. No mueve cartas, no baraja y no consume
  RNG.
- #064 El Abismo: activada real una vez por turno; mira en privado toda la Mano
  rival y Baraja una carta que cumpla el filtro impreso. Las cartas ocultas que
  siguen en Mano o Castillo no se exponen en eventos públicos.
- #262 Terminal P-12: mientras está en Reserva, bloquea al oponente que intenta
  mirar la Mano o el Castillo de su controlador; registra el bloqueo sin emitir
  eventos privados de cartas ni abrir elecciones.
- Cantidad superior a las cartas disponibles: se miran las disponibles, sin
  pérdida, movimientos implícitos ni mezcla.

## Alcance que aún queda pendiente

La implementación cubre estas cláusulas de #046, #064 y #285, pero no declara
completas las cartas: sus otras habilidades permanecen pendientes y sus
entradas conservan `completo_carta: false`. También quedan pendientes otras
cartas que usan Mirar y la ventana de respuesta de #276/#291. #262 implementa la
prohibición de Mirar; sus demás restricciones continúan pendientes. #025 tiene
su ETB completo, pero sigue pendiente la cláusula que lo hace contar como dos
Oros al pagar una carta.
