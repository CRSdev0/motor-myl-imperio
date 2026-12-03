# 05 — Trabajo pendiente

Estado al 30 de septiembre de 2026. Prioridades de integración y cumplimiento del DAR; no confundir suites verdes con catálogo completo.

## Verbos completados en Motor y Catálogo Nivel 1

Los cuatro verbos base del motor están cerrados y auditados:
1. **`barajar`:** 5 zonas, mezcla de mazo de dueños, arrastre de armas, revelación desde Cementerio.
2. **`mirar`:** Privacidad de Castillo/Mano, destinos Mano/fondo/tope, distribución sin RNG, veto #262.
3. **`robar`:** Destinatarios, dinamismo, veto Jinete (#266), Nivel 1 (8 cartas) y Nivel 2 (Xanadú #202, Incensario #265).
4. **`botar`:** Daño de a una carta, corte y desvío por Escudos de Daño (#089, #194, #233, #281), corte terminal en `cada_jugador`, dinamismo, y conexiones de #009/#027 Satanás, #170 Daga, #172 Garras, #182 Ur Nammu y #257 Carcosa.

## Prioridad inmediata

1. **Auditoría y formalización de los siguientes verbos base:** Abordar `desterrar`, `destruir`, `descartar` y `buscar` bajo la misma disciplina en dos fases (Fase 1: motor, invariantes y auditoría semántica; Fase 2: catálogo JSON Nivel 1 y Nivel 2).
2. **Conectar cartas que usan `Barajar` ya disponible:** El origen Destierro está implementado y probado como verbo, pero #269 y #297 no tienen habilidades conectadas. El constructor `repartir` ya funciona y #121 Tanin lo ejecuta en un ETB real; faltan las cláusulas correspondientes de #054, #100, #155, #175 y #194. #168 requiere «todas las cartas del tipo elegido» y #090/#101/#151 son alternativas distintas.
3. **Completar integración de habilidades activadas y Talismanes:** Muchas operaciones existen como verbos pero aún no son acciones utilizables de la carta real. Revisar costes, declaración de objetivos, ventana de respuesta, suspensión de elecciones y estado de completitud por carta.
4. **Auditar cobertura del catálogo:** El JSON actual tiene 36 entradas declarativas entre 302 definiciones; solo #073 Dagon se declara completo como carta. Las 37/37 suites prueban lo codificado, no las cartas sin programa.

## Reglas transversales que merecen seguimiento

- **Resolución secuencial de Mirar en #025:** criterio oficial confirmado para este proyecto. Con una carta disponible, la primera instrucción la asigna a la Mano; al vaciar el Castillo, se registra derrota inmediata. «Otra» necesita otra carta física y no se puede redirigir la primera elección al fondo.

- **Demostración de escasez en Mano:** ya se implementó para cantidades obligatorias filtradas de Desterrar, Descartar y Barajar. Se muestra la mano restante antes del movimiento. Confirmar por separado cualquier efecto compuesto o reparto por jugador que tenga presupuesto especial; `cada_jugador` de Desterrar ya usa cuotas independientes.
- **Zonas y dueño:** preservar la invariante de que las salidas se dirigen al dueño y limpian el controlador; el Arma acompaña al Aliado a la clase de zona correspondiente a su dueño. Las pruebas de regresión deben cubrir cartas de dueño y controlador distintos.
- **Ventana de respuesta y silenciamiento:** las restricciones estáticas no sustituyen todos los hooks reactivos; «pierde su habilidad» debe abarcar las partes correctas de la caja de texto. Validar cada carta conectada con el DAR.
- **Datos impresos:** las 302 fichas fueron transcritas e importadas, pero la comprobación manual de cada una contra imagen no está completa. La columna de cursiva tiene cobertura limitada y #227 debe revisarse contra el impreso antes de afirmar que su texto es definitivo.
- **Privacidad de observación:** los eventos y elecciones nuevos de Mirar tienen vistas públicas y por jugador. El log crudo sigue siendo interno; la arquitectura de observación de eventos anteriores no se ha auditado en toda la partida y no debe exponerse directamente a clientes.

## Cómo cerrar una tarea

Comprobar el texto de la carta y el DAR; crear o corregir el programa de la carta; probar el caso real a través de `Game`, incluidas elecciones, zonas, dueño, log e intervención del Castillo; ejecutar las suites pertinentes y `python tests/run_all.py`; actualizar `pendiente`, `completo` y `completo_carta` sin declarar más alcance del demostrado. Para los datos declarativos, ejecutar también `python tools/validar_habilidades.py`.

Historial y decisiones de diseño: [02_decisiones.md](02_decisiones.md). Arquitectura y estado de verbos: [01_arquitectura.md](01_arquitectura.md) y [07_verbos.md](07_verbos.md).
